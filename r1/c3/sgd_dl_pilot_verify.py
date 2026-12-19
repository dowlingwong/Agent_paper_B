"""Post-run verifier for the C SGD-DL 64-root development pilot (compute/20261219-77 addendum 8).

Independent of ``sgd_dl_pilot.summarize_trace_directory``: a kill between writes
cannot turn a partial root into a complete one.  A root is **complete** only when
its ``root_record.json`` parses and agrees with the -77 trace requirements and its
``complete.json`` matches:

* every listed prefix/action/epoch trace exists, parses and agrees with the
  root/action record (epoch, order fingerprint, failure record, timing);
* the SHA-256 of every trace file is computed for the published trace manifest;
* the checkpoint manifest matches the checkpoint blob SHA-256 and the record
  checkpoint digests; checkpoint SHA-256 / state fingerprint and action counts
  are consistent across the three restored actions;
* eligible roots have five clean prefix epochs, a checkpoint, three action
  directories and the expected epoch counts;
* scientifically empty roots (prefix failure before the fork) are valid when
  their prefix-failure record validates; they are exempt from checkpoint and
  fork completeness;
* everything else with a root directory is **interrupted** (preserved, listed
  with reasons, unscored); IDs with no directory are **unstarted**;
* a ``STOP_WRAPPER.json`` written by the launch wrapper is validated and
  included; ``STOP.json`` is parsed if present.

Stdlib only.  Exit 0 when a consistent classification was produced (complete
or a valid interruption with at most one interrupted root), 2 on malformed
input/classification error.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import re
from pathlib import Path
from typing import Any, Mapping, Sequence

SCHEMA_CLASSIFICATION = "paperc_sgd_dl_pilot_classification/v1"
SCHEMA_MANIFEST = "paperc_sgd_dl_pilot_trace_manifest/v1"
SCHEMA_ROOT = "paperc_sgd_dl_pilot_root/v1"
SCHEMA_POINT = "paperc_sgd_dl_pilot_point_manifest/v1"
MAX_ROOTS = 64
PREFIX_EPOCHS = 5
BRANCH_EPOCHS = 5
RATES = (0.001, 0.01, 0.05)
PREFIX_RATES = {0: 0.001, 1: 0.01}
PLANNED_EPOCH_UNITS_PER_ROOT = PREFIX_EPOCHS + 3 * BRANCH_EPOCHS
DIVERGENCE_CEILING = 20.0
DIVERGENCE_TRIGGERS = (
    "nonfinite_training_loss", "nonfinite_gradient", "nonfinite_weight",
    "nonfinite_optimizer_buffer", "nonfinite_epoch_train_loss",
    "nonfinite_validation", "divergence_ceiling",
)
SPLIT = "fit"
ROOT_RE = re.compile(r"^root-(\d+)$")


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _encode(obj: Any) -> bytes:
    return json.dumps(obj, sort_keys=True, allow_nan=False, separators=(",", ":")).encode()


def _finite(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(float(value))


def _load_json(path: Path) -> tuple[Any, str | None, str | None]:
    """Return (obj, error, sha256) without raising on malformed input."""
    try:
        raw = path.read_bytes()
    except OSError as exc:
        return None, f"unreadable: {exc}", None
    digest = _sha(raw)
    try:
        return json.loads(raw.decode("utf-8")), None, digest
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        return None, f"json_parse_error: {exc}", digest


def _seed(root: int, stream: str, step: int = 0) -> int:
    key = f"dac-v11/C/sgd/{SPLIT}/0/{root}/0/{stream}/{step}"
    return int.from_bytes(hashlib.sha256(key.encode()).digest()[:8], "big") & ((1 << 63) - 1)


def _expected_seeds(root: int) -> dict[str, Any]:
    return {"init": _seed(root, "initialization", 0),
            "orders": [_seed(root, "epoch-order", i) for i in range(10)]}


class _RootCheck:
    """Per-root validation with deterministic file-hash manifest entries."""

    def __init__(self, root_dir: Path, root: int):
        self.root_dir = root_dir
        self.root = root
        self.reasons: list[str] = []
        self.manifest: list[dict[str, Any]] = []
        self.kind: str | None = None  # "eligible" | "empty"

    def reason(self, msg: str) -> None:
        self.reasons.append(msg)

    def record_trace(self, path: Path, expected_sha: str | None = None) -> str | None:
        try:
            raw = path.read_bytes()
        except OSError as exc:
            self.reason(f"trace_missing:{path.name}:{exc}")
            return None
        digest = _sha(raw)
        if expected_sha is not None and digest != expected_sha:
            self.reason(f"trace_sha256_mismatch:{path.name}")
        rel = str(path.relative_to(self.root_dir))
        self.manifest.append({"path": str(self.root_dir.name / path.relative_to(self.root_dir)),
                              "root": self.root, "kind": "trace", "sha256": digest,
                              "bytes": len(raw)})
        return digest

    def parse_trace(self, path: Path) -> tuple[dict[str, Any] | None, bool]:
        obj, err, digest = _load_json(path)
        if err is not None:
            self.reason(f"{path.name}:{err}")
            return None, False
        if not isinstance(obj, Mapping) or "trace" not in obj:
            self.reason(f"{path.name}:payload_not_trace_object")
            return None, False
        if digest is not None:
            self.manifest.append({"path": str(self.root_dir.name / path.relative_to(self.root_dir)),
                                  "root": self.root, "kind": "trace", "sha256": digest,
                                  "bytes": path.stat().st_size})
        return dict(obj), True

    def require(self, ok: bool, msg: str) -> bool:
        if not ok:
            self.reason(msg)
        return bool(ok)

    def run(self) -> dict[str, Any]:
        root_path = self.root_dir / "root_record.json"
        record_obj, err, _ = _load_json(root_path)
        if err is not None:
            self.reason(f"root_record:{err}")
            return self.result()
        if not isinstance(record_obj, Mapping):
            self.reason("root_record:not_object")
            return self.result()
        record = dict(record_obj)
        self.require(record.get("schema") == SCHEMA_ROOT,
                     f"root_record:schema:{record.get('schema')}")
        self.require(record.get("split") == SPLIT, f"root_record:split:{record.get('split')}")
        self.require(record.get("root") == self.root, f"root_record:root:{record.get('root')}")
        p = self.root % 2
        self.require(record.get("p") == p, f"root_record:p:{record.get('p')}")
        self.require(record.get("prefix") == PREFIX_RATES[p],
                     f"root_record:prefix:{record.get('prefix')}")
        device = record.get("device")
        self.require(isinstance(device, str) and bool(device), "root_record:device")
        self.require(_finite(record.get("elapsed_s")) and float(record["elapsed_s"]) >= 0,
                     "root_record:elapsed_s")

        # complete.json must be present and byte-identical to root_record.json
        complete_path = self.root_dir / "complete.json"
        try:
            root_raw = root_path.read_bytes()
            complete_raw = complete_path.read_bytes()
        except OSError as exc:
            self.reason(f"complete_json_missing_or_unreadable:{exc}")
            complete_raw = None
            root_raw = None
        if complete_raw is not None and root_raw is not None:
            self.require(complete_raw == root_raw, "complete_json_bytes_differ_from_root_record")
            self.manifest.append({"path": f"{self.root_dir.name}/root_record.json",
                                  "root": self.root, "kind": "record",
                                  "sha256": _sha(root_raw), "bytes": len(root_raw)})
            self.manifest.append({"path": f"{self.root_dir.name}/complete.json",
                                  "root": self.root, "kind": "record",
                                  "sha256": _sha(complete_raw), "bytes": len(complete_raw)})

        status = record.get("status")
        if status == "EMPTY_PREFIX_FAILURE":
            self._check_empty(record)
        elif status == "ELIGIBLE":
            self._check_eligible(record)
        else:
            self.reason(f"root_record:unknown_status:{status}")
        return self.result()

    def _check_prefix(self, record: Mapping[str, Any], expected_epochs: int,
                      expect_clean: bool) -> dict[int, dict[str, Any]]:
        """Validate prefix-1..expected_epochs; return epoch -> payload."""
        out: dict[int, dict[str, Any]] = {}
        for epoch in range(1, expected_epochs + 1):
            path = self.root_dir / f"prefix-{epoch}.json"
            if not path.is_file():
                self.reason(f"prefix_missing:prefix-{epoch}.json")
                continue
            payload, ok = self.parse_trace(path)
            if not ok or payload is None:
                continue
            trace = payload.get("trace")
            failure = payload.get("failure")
            if not isinstance(trace, Mapping):
                self.reason(f"prefix-{epoch}:trace_not_object")
                continue
            if trace.get("epoch") != epoch:
                self.reason(f"prefix-{epoch}:trace_epoch:{trace.get('epoch')}")
            if expect_clean and failure is not None:
                self.reason(f"prefix-{epoch}:unexpected_failure")
            if not expect_clean and failure is None and epoch == expected_epochs:
                self.reason(f"prefix-{epoch}:missing_failure_on_final_prefix_epoch")
            out[epoch] = payload
        return out

    def _check_empty(self, record: Mapping[str, Any]) -> None:
        self.kind = "empty"
        if self.root_dir.exists():
            for idx in range(len(RATES)):
                if (self.root_dir / f"action-{idx}").exists():
                    self.reason(f"empty_root_has_action_dir:action-{idx}")
        if record.get("eligible") is not False:
            self.reason("empty_root:eligible_not_false")
        if record.get("actions") != {}:
            self.reason("empty_root:actions_not_empty")
        if record.get("checkpoint") is not None:
            self.reason("empty_root:checkpoint_not_null")
        pf = record.get("prefix_failure")
        if not isinstance(pf, Mapping):
            self.reason("empty_root:prefix_failure_missing")
            pf = None
        epochs = record.get("prefix_epoch_units")
        if type(epochs) is not int or not 1 <= epochs <= PREFIX_EPOCHS:
            self.reason(f"empty_root:prefix_epoch_units:{epochs}")
            epochs = None
        if type(record.get("actual_epoch_units")) is not int or epochs is None or \
                record.get("actual_epoch_units") != epochs:
            self.reason("empty_root:actual_epoch_units_mismatch")
        if epochs is None:
            return
        if pf is not None:
            if pf.get("trigger") not in DIVERGENCE_TRIGGERS:
                self.reason(f"empty_root:unknown_trigger:{pf.get('trigger')}")
            if pf.get("epoch") != epochs:
                self.reason(f"empty_root:failure_epoch:{pf.get('epoch')}!=prefix:{epochs}")
            if pf.get("rate") != PREFIX_RATES[self.root % 2]:
                self.reason(f"empty_root:failure_rate:{pf.get('rate')}")
        prefix = self._check_prefix(record, epochs, expect_clean=False)
        if epochs in prefix and pf is not None:
            last = prefix[epochs]
            if last.get("failure") != dict(pf):
                self.reason("empty_root:final_prefix_failure_differs_from_record")
            if not isinstance(last.get("trace"), Mapping) or last["trace"].get("failed") is not True:
                self.reason("empty_root:final_prefix_trace_not_marked_failed")
        for epoch in range(1, epochs):
            if epoch in prefix and prefix[epoch].get("failure") is not None:
                self.reason(f"empty_root:earlier_prefix_failure_at_{epoch}")
        # timings consistency
        timings = record.get("timings")
        if isinstance(timings, Mapping):
            pes = timings.get("prefix_epoch_s")
            if not isinstance(pes, list) or len(pes) != epochs:
                self.reason("empty_root:prefix_timings_length")
            else:
                total = 0.0
                for epoch in range(1, epochs + 1):
                    p = prefix.get(epoch)
                    if p is not None and isinstance(p.get("trace"), Mapping):
                        e = p["trace"].get("elapsed_s")
                        if isinstance(e, (int, float)) and not isinstance(e, bool) and \
                                abs(float(e) - float(pes[epoch - 1])) > 1e-6:
                            self.reason(f"empty_root:prefix_timing_mismatch:{epoch}")
                        if isinstance(e, (int, float)) and not isinstance(e, bool):
                            total += float(e)
                et = timings.get("epoch_s_total")
                if _finite(et) and abs(float(et) - total) > 1e-5:
                    self.reason("empty_root:epoch_s_total_mismatch")
            if timings.get("branch_epoch_s") not in ({}, None):
                self.reason("empty_root:branch_timings_not_empty")

    def _check_eligible(self, record: Mapping[str, Any]) -> None:
        self.kind = "eligible"
        if record.get("eligible") is not True:
            self.reason("eligible_root:eligible_not_true")
        if record.get("prefix_failure") is not None:
            self.reason("eligible_root:prefix_failure_not_null")
        features = record.get("features")
        if not isinstance(features, Mapping) or features.get("p") != self.root % 2 or \
                not _finite(features.get("z")):
            self.reason("eligible_root:bad_features")
            features = {}
        if record.get("prefix_epoch_units") != PREFIX_EPOCHS:
            self.reason(f"eligible_root:prefix_epoch_units:{record.get('prefix_epoch_units')}")
        prefix = self._check_prefix(record, PREFIX_EPOCHS, expect_clean=True)
        if len(prefix) != PREFIX_EPOCHS:
            self.reason("eligible_root:incomplete_prefix_traces")
        elif _finite(features.get("z")):
            last_val = prefix[PREFIX_EPOCHS]["trace"].get("val")
            if not _finite(last_val) or abs(float(last_val) - float(features["z"])) > 1e-9:
                self.reason("eligible_root:feature_z_differs_from_prefix5_val")

        # Checkpoint manifest and blob
        receipt: dict[str, Any] | None = None
        checkpoint = record.get("checkpoint")
        if not isinstance(checkpoint, Mapping):
            self.reason("eligible_root:checkpoint_missing")
            checkpoint = {}
        for name in ("manifest.json", "checkpoint.pt"):
            p = self.root_dir / name
            if not p.is_file():
                self.reason(f"checkpoint_file_missing:{name}")
        manifest_path = self.root_dir / "manifest.json"
        blob_path = self.root_dir / "checkpoint.pt"
        if manifest_path.is_file() and blob_path.is_file():
            mobj, merr, msha = _load_json(manifest_path)
            if merr is not None or not isinstance(mobj, Mapping):
                self.reason(f"checkpoint_manifest_invalid:{merr}")
            else:
                receipt = dict(mobj)
                blob_raw = blob_path.read_bytes()
                blob_sha = _sha(blob_raw)
                self.require(receipt.get("sha256") == blob_sha,
                             "checkpoint_blob_sha256_mismatch")
                self.require(checkpoint.get("manifest_sha") == _sha(_encode(receipt)),
                             "checkpoint_manifest_sha_mismatch")
                self.require(checkpoint.get("state_fingerprint") == receipt.get("state"),
                             "checkpoint_state_fingerprint_mismatch")
                self.require(receipt.get("root") == self.root, "checkpoint_manifest_root_mismatch")
                self.require(receipt.get("prefix") == PREFIX_RATES[self.root % 2],
                             "checkpoint_manifest_prefix_mismatch")
                self.require(receipt.get("seeds") == _expected_seeds(self.root),
                             "checkpoint_manifest_seeds_mismatch")
                self.manifest.append({"path": f"{self.root_dir.name}/manifest.json",
                                      "root": self.root, "kind": "checkpoint",
                                      "sha256": _sha(manifest_path.read_bytes()),
                                      "bytes": manifest_path.stat().st_size})
                self.manifest.append({"path": f"{self.root_dir.name}/checkpoint.pt",
                                      "root": self.root, "kind": "checkpoint",
                                      "sha256": blob_sha, "bytes": len(blob_raw)})
        actions = record.get("actions")
        if not isinstance(actions, Mapping) or set(actions) != {"0", "1", "2"}:
            self.reason("eligible_root:actions_must_be_0_1_2")
            actions = actions if isinstance(actions, Mapping) else {}
        checkpoint_sha_values: list[Any] = []
        checkpoint_state_values: list[Any] = []
        suffix_values: list[list[Any]] = []
        total_action_epochs = 0
        for idx, rate in enumerate(RATES):
            doc = actions.get(str(idx))
            adir = self.root_dir / f"action-{idx}"
            aj = adir / "action.json"
            if not adir.is_dir():
                self.reason(f"action_dir_missing:action-{idx}")
                continue
            if not isinstance(doc, Mapping):
                self.reason(f"action_record_missing:{idx}")
                doc = {}
            if not aj.is_file():
                self.reason(f"action_json_missing:action-{idx}")
                continue
            adoc, aerr, asha = _load_json(aj)
            if aerr is not None or not isinstance(adoc, Mapping):
                self.reason(f"action_json_invalid:action-{idx}:{aerr}")
                continue
            adoc = dict(adoc)
            self.manifest.append({"path": f"{self.root_dir.name}/action-{idx}/action.json",
                                  "root": self.root, "kind": "record",
                                  "sha256": _sha(aj.read_bytes()), "bytes": aj.stat().st_size})
            self.require(adoc == doc, f"action_record_differs_from_root_record:{idx}")
            self.require(adoc.get("action") == idx, f"action_index_mismatch:{idx}")
            self.require(adoc.get("rate") == rate, f"action_rate_mismatch:{idx}")
            cp_sha = adoc.get("checkpoint_sha256")
            cp_state = adoc.get("checkpoint_state_fingerprint")
            pre_state = adoc.get("pre_action_state_fingerprint")
            checkpoint_sha_values.append(cp_sha)
            checkpoint_state_values.append(cp_state)
            if receipt is not None:
                self.require(cp_sha == receipt.get("sha256"), f"action_checkpoint_sha_mismatch:{idx}")
                self.require(cp_state == receipt.get("state"),
                             f"action_checkpoint_state_mismatch:{idx}")
                self.require(pre_state == receipt.get("state"),
                             f"action_pre_action_state_mismatch:{idx}")
            suffix = adoc.get("suffix_order_fingerprints")
            if not isinstance(suffix, list) or len(suffix) != BRANCH_EPOCHS or \
                    not all(isinstance(s, str) and s for s in suffix):
                self.reason(f"action_suffix_fingerprints_invalid:{idx}")
                suffix = []
            else:
                suffix_values.append(list(suffix))
            status = adoc.get("status")
            failure = adoc.get("failure")
            trace_epochs = adoc.get("trace_epochs")
            traces_listed = adoc.get("traces")
            epochs_run = adoc.get("epochs_run")
            if status not in ("COMPLETE", "FAILED"):
                self.reason(f"action_status_invalid:{idx}:{status}")
            if not isinstance(trace_epochs, list) or not trace_epochs:
                self.reason(f"action_trace_epochs_missing:{idx}")
                trace_epochs = []
            if not isinstance(traces_listed, list) or len(traces_listed) != len(trace_epochs):
                self.reason(f"action_listed_traces_length_mismatch:{idx}")
                traces_listed = traces_listed if isinstance(traces_listed, list) else []
            if type(epochs_run) is not int or epochs_run != len(trace_epochs):
                self.reason(f"action_epochs_run_mismatch:{idx}")
            total_action_epochs += len(trace_epochs)
            if status == "COMPLETE":
                self.require(failure is None, f"complete_action_has_failure:{idx}")
                self.require(trace_epochs == [6, 7, 8, 9, 10],
                             f"complete_action_trace_epochs_mismatch:{idx}:{trace_epochs}")
                self.require(_finite(adoc.get("epoch6_loss")) and _finite(adoc.get("terminal_loss")),
                             f"complete_action_losses_not_finite:{idx}")
            elif status == "FAILED":
                if not isinstance(failure, Mapping):
                    self.reason(f"failed_action_failure_missing:{idx}")
                    failure = {}
                fe = failure.get("epoch")
                if failure.get("trigger") not in DIVERGENCE_TRIGGERS:
                    self.reason(f"failed_action_unknown_trigger:{idx}:{failure.get('trigger')}")
                if type(fe) is not int or not 6 <= fe <= 10:
                    self.reason(f"failed_action_bad_epoch:{idx}:{fe}")
                expected_epochs = list(range(6, 6 + len(trace_epochs)))
                self.require(trace_epochs == expected_epochs,
                             f"failed_action_trace_epochs_gap:{idx}:{trace_epochs}")
                if trace_epochs and type(fe) is int and fe != trace_epochs[-1]:
                    self.reason(f"failed_action_epoch_not_last_trace:{idx}")
                if type(fe) is int:
                    if fe <= 6:
                        self.require(adoc.get("epoch6_loss") == DIVERGENCE_CEILING,
                                     f"failed_action_epoch6_loss_not_20:{idx}")
                    else:
                        self.require(adoc.get("epoch6_loss") == adoc.get("epoch6_raw"),
                                     f"failed_action_earlier_epoch6_target_not_kept:{idx}")
                    self.require(adoc.get("terminal_loss") == DIVERGENCE_CEILING,
                                 f"failed_action_terminal_loss_not_20:{idx}")
            # every listed trace exists and agrees with its record entry
            listed_by_epoch = {}
            for entry in traces_listed:
                if isinstance(entry, Mapping) and type(entry.get("epoch")) is int:
                    listed_by_epoch[entry["epoch"]] = dict(entry)
            for epoch in trace_epochs:
                if type(epoch) is not int:
                    self.reason(f"action_trace_epoch_not_int:{idx}")
                    continue
                efile = adir / f"epoch-{epoch}.json"
                if not efile.is_file():
                    self.reason(f"action_trace_missing:{idx}:epoch-{epoch}")
                    continue
                payload, ok = self.parse_trace(efile)
                if not ok or payload is None:
                    continue
                trace = payload.get("trace")
                payload_failure = payload.get("failure")
                if not isinstance(trace, Mapping):
                    self.reason(f"action_trace_not_object:{idx}:epoch-{epoch}")
                    continue
                if trace.get("epoch") != epoch:
                    self.reason(f"action_trace_epoch_mismatch:{idx}:epoch-{epoch}")
                entry = listed_by_epoch.get(epoch)
                if entry is None:
                    self.reason(f"action_trace_not_listed:{idx}:epoch-{epoch}")
                else:
                    for key in ("failed", "failure", "order", "elapsed_s"):
                        if entry.get(key) != (trace.get(key) if key != "failure" else payload_failure):
                            # action doc 'traces' records failure under failure key
                            if key == "failure":
                                if entry.get("failure") != payload_failure:
                                    self.reason(f"action_trace_failure_mismatch:{idx}:epoch-{epoch}")
                            else:
                                self.reason(f"action_trace_{key}_mismatch:{idx}:epoch-{epoch}")
                is_failed_trace = payload_failure is not None
                if trace.get("failed") is not bool(is_failed_trace):
                    self.reason(f"action_trace_failed_flag_mismatch:{idx}:epoch-{epoch}")
                if status == "COMPLETE" and payload_failure is not None:
                    self.reason(f"complete_action_trace_has_failure:{idx}:epoch-{epoch}")
                if status == "FAILED" and isinstance(failure, Mapping) and \
                        type(failure.get("epoch")) is int and epoch == failure.get("epoch"):
                    if payload_failure != dict(failure):
                        self.reason(f"action_last_trace_failure_differs:{idx}")
                if not is_failed_trace:
                    # Successful epoch traces carry the order fingerprint listed for that epoch.
                    suf_index = epoch - 6
                    if isinstance(suffix, list) and 0 <= suf_index < len(suffix):
                        if trace.get("order") != suffix[suf_index]:
                            self.reason(f"action_trace_order_not_suffix_fingerprint:{idx}:epoch-{epoch}")
                # unexpected extra epoch files are caught below
            # no unlisted epoch files in action dir
            try:
                names = {p.name for p in adir.iterdir() if p.is_file()}
            except OSError:
                names = set()
            expected_names = {"action.json"} | {f"epoch-{e}.json" for e in trace_epochs if type(e) is int}
            extra = sorted(names - expected_names)
            if extra:
                self.reason(f"action_unexpected_files:{idx}:{extra}")
        if checkpoint_sha_values and len(set(json.dumps(v, sort_keys=True) for v in checkpoint_sha_values)) != 1:
            self.reason("action_checkpoint_sha256_not_consistent_across_actions")
        if checkpoint_state_values and len(set(json.dumps(v, sort_keys=True) for v in checkpoint_state_values)) != 1:
            self.reason("action_checkpoint_state_not_consistent_across_actions")
        if suffix_values and len({tuple(v) for v in suffix_values}) != 1:
            self.reason("action_suffix_fingerprints_not_identical_across_actions")
        actual = record.get("actual_epoch_units")
        expected_actual = PREFIX_EPOCHS + total_action_epochs
        self.require(actual == expected_actual,
                     f"root_actual_epoch_units_mismatch:{actual}!={expected_actual}")
        # timings consistency
        timings = record.get("timings")
        if isinstance(timings, Mapping):
            pes = timings.get("prefix_epoch_s")
            if not isinstance(pes, list) or len(pes) != PREFIX_EPOCHS:
                self.reason("eligible_root:prefix_timings_length")
            else:
                for epoch in range(1, PREFIX_EPOCHS + 1):
                    p = prefix.get(epoch)
                    if p is not None and isinstance(p.get("trace"), Mapping):
                        e = p["trace"].get("elapsed_s")
                        if isinstance(e, (int, float)) and not isinstance(e, bool) and \
                                abs(float(e) - float(pes[epoch - 1])) > 1e-6:
                            self.reason(f"eligible_root:prefix_timing_mismatch:{epoch}")
            bes = timings.get("branch_epoch_s")
            if not isinstance(bes, Mapping) or set(bes) != {"0", "1", "2"}:
                self.reason("eligible_root:branch_timings_keys")
        # unexpected top-level files in an eligible root
        expected_root_files = {"root_record.json", "complete.json", "manifest.json", "checkpoint.pt"} | \
            {f"prefix-{e}.json" for e in range(1, PREFIX_EPOCHS + 1)} | \
            {f"action-{i}" for i in range(3)}
        try:
            entries = {p.name for p in self.root_dir.iterdir()}
        except OSError:
            entries = set()
        extra = sorted(entries - expected_root_files)
        if extra:
            self.reason(f"eligible_root_unexpected_entries:{extra}")

    def result(self) -> dict[str, Any]:
        complete = (not self.reasons) and self.kind in ("eligible", "empty")
        return {
            "root": self.root,
            "root_dir": str(self.root_dir),
            "status": "complete" if complete else "interrupted",
            "kind": self.kind if complete else None,
            "empty": bool(complete and self.kind == "empty"),
            "scored": bool(complete),
            "reasons": list(self.reasons),
            "manifest_entries": self.manifest,
        }


def _read_stop(out_dir: Path, name: str) -> tuple[dict[str, Any] | None, list[str]]:
    path = out_dir / name
    if not path.is_file():
        return None, []
    obj, err, _ = _load_json(path)
    if err is not None or not isinstance(obj, Mapping):
        return None, [f"{name}_invalid:{err or 'not_object'}"]
    return dict(obj), []


def _last_root_dir(out_dir: Path) -> tuple[str | None, int | None, str | None]:
    best: tuple[int, Path] | None = None
    try:
        entries = list(out_dir.iterdir())
    except OSError:
        entries = []
    for p in entries:
        if p.is_dir():
            m = ROOT_RE.match(p.name)
            if m:
                idx = int(m.group(1))
                if best is None or idx > best[0]:
                    best = (idx, p)
    if best is None:
        return None, None, None
    return str(best[1]), best[0], best[1].name


def classify(out_dir: str | Path, planned_roots: int,
             *, expected_stop_wrapper: bool | None = None) -> dict[str, Any]:
    """Classify roots of one pilot run.  Pure local file inspection; no writes."""
    out_dir = Path(out_dir)
    errors: list[str] = []
    if not out_dir.is_dir():
        return {
            "schema": SCHEMA_CLASSIFICATION, "out_dir": str(out_dir),
            "planned_roots": planned_roots, "classification_ok": False,
            "errors": [f"out_dir_missing:{out_dir}"], "complete_roots": [],
            "interrupted_roots": [], "unstarted_roots": list(range(planned_roots)),
            "complete_eligible_roots": [], "complete_empty_roots": [],
            "interrupted_scored": False, "trace_manifest": [],
        }
    if type(planned_roots) is not int or planned_roots < 2 or planned_roots > MAX_ROOTS or planned_roots % 2:
        errors.append(f"planned_roots_invalid:{planned_roots}")
    stop_json, e = _read_stop(out_dir, "STOP.json")
    errors.extend(e)
    if stop_json is not None:
        if stop_json.get("status") != "STOP":
            errors.append("STOP_json_status_not_STOP")
        if stop_json.get("root") is not None and type(stop_json.get("root")) is not int:
            errors.append("STOP_json_root_not_int_or_null")
    stop_wrapper, e = _read_stop(out_dir, "STOP_WRAPPER.json")
    errors.extend(e)
    if stop_wrapper is not None:
        if not isinstance(stop_wrapper.get("signal"), str) or not stop_wrapper["signal"]:
            errors.append("STOP_WRAPPER_signal_missing")
        if not isinstance(stop_wrapper.get("time"), str) or not stop_wrapper["time"]:
            errors.append("STOP_WRAPPER_time_missing")
        if "last_root_dir" not in stop_wrapper:
            errors.append("STOP_WRAPPER_last_root_dir_missing")
    if expected_stop_wrapper is not None:
        if expected_stop_wrapper and stop_wrapper is None:
            errors.append("expected_STOP_WRAPPER_missing")
        if not expected_stop_wrapper and stop_wrapper is not None:
            errors.append("unexpected_STOP_WRAPPER_present")

    complete: list[dict[str, Any]] = []
    interrupted: list[dict[str, Any]] = []
    unstarted: list[int] = []
    manifest: list[dict[str, Any]] = []
    for root in range(planned_roots):
        root_dir = out_dir / f"root-{root}"
        if not root_dir.exists():
            unstarted.append(root)
            continue
        if not root_dir.is_dir():
            interrupted.append({
                "root": root, "root_dir": str(root_dir), "status": "interrupted",
                "kind": None, "empty": False, "scored": False,
                "reasons": ["root_path_not_directory"], "manifest_entries": [],
            })
            continue
        checked = _RootCheck(root_dir, root).run()
        manifest.extend(checked.pop("manifest_entries", []))
        if checked["status"] == "complete":
            complete.append(checked)
        else:
            interrupted.append(checked)
    if len(interrupted) > 1:
        errors.append(f"more_than_one_interrupted_root:{[x['root'] for x in interrupted]}")
    # STOP.json / STOP_WRAPPER root consistency
    if stop_json is not None and stop_json.get("root") is not None and type(stop_json.get("root")) is int:
        r = stop_json["root"]
        if not (0 <= r < planned_roots):
            errors.append(f"STOP_json_root_out_of_range:{r}")
    # Complete the manifest with every regular file under out_dir (including
    # partial/unlisted evidence from interrupted roots and wrapper files).
    seen_paths = {entry["path"] for entry in manifest}
    try:
        all_files = sorted(p for p in out_dir.rglob("*") if p.is_file())
    except OSError:
        all_files = []
    for p in all_files:
        rel = str(p.relative_to(out_dir))
        if rel in seen_paths:
            continue
        try:
            raw = p.read_bytes()
        except OSError:
            continue
        root_guess = None
        m = ROOT_RE.match(p.relative_to(out_dir).parts[0]) if p.relative_to(out_dir).parts else None
        if m:
            root_guess = int(m.group(1))
        manifest.append({"path": rel, "root": root_guess, "kind": "other",
                         "sha256": _sha(raw), "bytes": len(raw)})
    manifest.sort(key=lambda x: (x["path"], x["kind"]))
    manifest_sha = _sha(_encode(manifest))
    complete_eligible = [x["root"] for x in complete if x["kind"] == "eligible"]
    complete_empty = [x["root"] for x in complete if x["kind"] == "empty"]
    result = {
        "schema": SCHEMA_CLASSIFICATION,
        "out_dir": str(out_dir),
        "planned_roots": planned_roots,
        "complete_roots": [x["root"] for x in complete],
        "complete_eligible_roots": complete_eligible,
        "complete_empty_roots": complete_empty,
        "interrupted_roots": [x["root"] for x in interrupted],
        "interrupted_details": interrupted,
        "unstarted_roots": unstarted,
        "interrupted_scored": False,
        "stop_json": stop_json,
        "stop_wrapper": stop_wrapper,
        "errors": errors,
        "classification_ok": not errors,
        "trace_manifest_sha256": manifest_sha,
        "trace_manifest_entries": len(manifest),
        "trace_manifest": manifest,
        "note": "Independent of summarize_trace_directory; complete requires validated root_record.json and matching complete.json; interrupted roots are unscored; unstarted roots have no directory.",
    }
    return result


def write_manifest(classification: Mapping[str, Any], path: str | Path) -> str:
    doc = {
        "schema": SCHEMA_MANIFEST,
        "out_dir": classification.get("out_dir"),
        "planned_roots": classification.get("planned_roots"),
        "complete_roots": classification.get("complete_roots"),
        "interrupted_roots": classification.get("interrupted_roots"),
        "unstarted_roots": classification.get("unstarted_roots"),
        "files": classification.get("trace_manifest", []),
        "files_sha256": classification.get("trace_manifest_sha256"),
    }
    raw = (json.dumps(doc, sort_keys=True, indent=1, allow_nan=False) + "\n").encode()
    Path(path).write_bytes(raw)
    return _sha(raw)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--roots", type=int, default=None)
    parser.add_argument("--json-out", type=Path, default=None)
    parser.add_argument("--manifest-out", type=Path, default=None)
    parser.add_argument("--expect-stop-wrapper", choices=("yes", "no"), default=None)
    args = parser.parse_args(argv)
    roots = args.roots
    if roots is None:
        cfg, err, _ = _load_json(args.out / "config.json")
        if err is None and isinstance(cfg, Mapping):
            plan = cfg.get("plan") if isinstance(cfg.get("plan"), Mapping) else {}
            if type(plan.get("n_roots")) is int:
                roots = int(plan["n_roots"])
    if roots is None:
        print(json.dumps({"ok": False, "error": "planned roots required (--roots or config.json)"},
                         sort_keys=True))
        return 2
    expect = None
    if args.expect_stop_wrapper == "yes":
        expect = True
    elif args.expect_stop_wrapper == "no":
        expect = False
    result = classify(args.out, roots, expected_stop_wrapper=expect)
    if args.json_out is not None:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(json.dumps(result, sort_keys=True, indent=1, allow_nan=False) + "\n")
    manifest_sha = None
    if args.manifest_out is not None:
        args.manifest_out.parent.mkdir(parents=True, exist_ok=True)
        manifest_sha = write_manifest(result, args.manifest_out)
    summary = {
        "ok": bool(result.get("classification_ok")),
        "planned_roots": result.get("planned_roots"),
        "complete_roots": result.get("complete_roots"),
        "complete_eligible_roots": result.get("complete_eligible_roots"),
        "complete_empty_roots": result.get("complete_empty_roots"),
        "interrupted_roots": result.get("interrupted_roots"),
        "unstarted_roots": result.get("unstarted_roots"),
        "errors": result.get("errors"),
        "trace_manifest_sha256": result.get("trace_manifest_sha256"),
        "trace_manifest_file_sha256": manifest_sha,
    }
    print(json.dumps(summary, sort_keys=True))
    return 0 if result.get("classification_ok") else 2


if __name__ == "__main__":
    raise SystemExit(main())
