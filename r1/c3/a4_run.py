"""A4 batch runner, dev replay and PRE-SELECT/isotonic scorer (R1-A4-DECISIONS).

ENGINEERING_ONLY; AI-assisted (Claude).  This module never starts a server and
never submits a job.  It opens only the bound proposal tables, Sweep 1 repeat
keys, release receipts and receipted train/dev label blocks.  Forbidden
top-level table fields are projected out before any A4 consumer sees a row;
raw table bytes remain pinned.  Test labels, evaluation values and
``r1_sealed`` paths are refused.

Exact Compute handoff
----------------------
Run ``build-inputs`` from the execution checkout.  Run ``predict``, ``replay`` and
``score`` from a clean detached checkout of ``CODE``; ``--repo-root`` names a
separate published main checkout carrying the signed note, PLAN row, amendment
and confirmed record.  Authority reads and the release guard use ``--repo-root``;
the executing checkout's HEAD is verified against ``CODE``.  Run the post-run
``a4_freeze.check_record`` from the authority checkout.

1. Review and sign the A4 amendment first.  Build the immutable input bundle
   on the execution host, then publish/sign the run authorization binding its
   SHA-256::

       python -m r1.c3.a4_run build-inputs --artifact-root RUN \
         --sweep2-table /path/tables/sweep2/proposals.jsonl \
         --g5-table /path/tables/g5/proposals.jsonl \
         --sweep1-repeat-keys /path/tables/sweep1/proposals.jsonl \
         --receipt sweep2=/path/sweep2/traindev/RECEIPT.json \
         --receipt g5=/path/g5/traindev/RECEIPT.json \
         --release-root /path/released --runtime RUNTIME.json \
         --code-commit CODE --code-review-commit REVIEW \
         --roster-sha256 A5_FULL_ROSTER_SHA256

2. The host operator, not this runner, leases one RTX 6000 Ada and exports exactly
   ``CUDA_VISIBLE_DEVICES=<leased GPU UUID>``.  The lease pins the values-free
   preflight measurement, and the signed authorization must bind the same path
   and SHA-256.  Run admission before llama-server loads, save its
   receipt, add that receipt's path/SHA-256 to the lease, then start the pinned
   server and run the metadata-only post-load preflight (no model call)::

       export CUDA_VISIBLE_DEVICES=GPU-...
       python -m r1.c3.a4_run admit --runtime RUN/runtime.json \
          --lease LEASE.json --preflight-peak-mib PEAK_MIB > ADMISSION.json
        # add {"path": "ADMISSION.json", "sha256": ...} as lease.admission
        python -m r1.c3.a4_run preflight --runtime RUN/runtime.json \
         --lease LEASE.json --admission ADMISSION.json \
          --endpoint http://127.0.0.1:PORT --server-pid PID --preflight-peak-mib PEAK_MIB
       python -m r1.c3.a4_run predict --run-root RUN --repo-root ROOT --attempt 1 --run-id ID --authorization docs/r1/authorizations/A4.md \
         --inputs-sha256 SIGNED_SHA --lease LEASE.json \
         --endpoint http://127.0.0.1:PORT --server-pid PID --preflight-peak-mib PEAK_MIB

3. Run ``admit`` again before the replay server loads and pin the distinct
   admission receipt in the lease.  The operator then restarts llama-server as a
   fresh process on the same leased UUID.  Invoke replay in a *new runner process*
   (never by calling ``replay`` inside the prediction process)::

       python -m r1.c3.a4_run replay --run-root RUN --repo-root ROOT --attempt 1 --run-id ID --authorization docs/r1/authorizations/A4.md \
         --inputs-sha256 SIGNED_SHA --lease LEASE.json \
         --endpoint http://127.0.0.1:PORT --server-pid NEW_PID --preflight-peak-mib PEAK_MIB

4. Score only after replay passes.  The scorer reads receipted train/dev labels,
   writes PRE-SELECT before fitting, and seals completion last::

       python -m r1.c3.a4_run score --run-root RUN --repo-root ROOT --attempt 1 --run-id ID --authorization docs/r1/authorizations/A4.md \
         --inputs-sha256 SIGNED_SHA --release-root /path/released

Admission and post-load preflight run before ``attempt-NN`` is created; their
refusal leaves the attempt unused.  Attempt 2 is admissible only when
``attempt-01/STOP.json`` records an infrastructure STOP with ``retry_allowed: true``.  Protocol, replay, fallback-
limit and signed-input digest STOPs are never retried; transport/server/isolation
losses are infrastructure STOPs.  Every output is write-once; a stopped attempt
is preserved and never reused.  ``RUNTIME.json`` uses the shared
``a4_contract.RUNTIME_SCHEMA`` wire format; the signed manifest carries its
schema-less core, and the attempt checkpoint carries the full wire object.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io as _io
import json
import math
import os
import re
import subprocess
import sys
import threading
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Mapping, Sequence

import numpy as np

from r1.c3 import a4_contract as C
from r1.c3 import a4_freeze as F
from r1.c3 import prior_model as PM
from r1.c3.analysis_guard import refuse_sealed
from r1.c3.arms import is_noop

N_PREDICTIONS = 6658
FALLBACK_LIMIT_PERCENT = 1
REPLAY_TOLERANCE = 1e-4
MEASUREMENT_PROMPTS = (
    'Return only JSON with numeric p_no_effect, numeric p_positive and size "tiny" for a synthetic no-change edit.',
    'Return only JSON with numeric p_no_effect, numeric p_positive and size "small" for a synthetic one-line edit.',
    'Return only JSON with numeric p_no_effect, numeric p_positive and size "large" for a synthetic two-line edit.',
)
PREFLIGHT_SCHEMA = C.PREFLIGHT_SCHEMA
PRESEAL_SCHEMA = C.PRESEAL_SCHEMA
PREDICTION_RECEIPT_SCHEMA = F.PREDICTION_RECEIPT_SCHEMA
REPLAY_RECEIPT_SCHEMA = F.REPLAY_RECEIPT_SCHEMA
STOP_SCHEMA = C.STOP_SCHEMA
PRESELECT_SCHEMA = C.PRESELECT_SCHEMA
FALLBACK_REASONS = C.FALLBACK_REASONS
ADMISSION_SCHEMA = C.ADMISSION_SCHEMA
PREFLIGHT_MEASUREMENT_SCHEMA = C.PREFLIGHT_MEASUREMENT_SCHEMA
PROC_ROOT = Path("/proc")

# The runner and checker import a4_contract for the runtime, STOP, fallback,
# PRE-SELECT and review-binding wire contracts.
MANIFEST_KEYS = {
    "schema", "development", "code_commit", "code_review_commit", "primary_record",
    "split_file", "sweep1_repeat_keys_path", "sweep1_repeat_keys", "a1_constants",
    "t1_nodes", "n_predictions", "proposal_ids_sha256", "sources", "inert_ids",
    "inert_ids_sha256", "calibration", "runtime", "dropped_forbidden_fields",
}
MANIFEST_CAL_KEYS = {
    "population", "ids", "ids_sha256", "n_rows", "positive_ids", "positive_ids_sha256",
    "n_positive_rows", "excluded_ids", "excluded_ids_sha256", "target", "weights",
    "near_zero_weight_threshold", "library_versions", "receipts",
}
CALIBRATION_KEYS = {
    "schema", "target", "weights", "near_zero_weight_threshold", "n_rows",
    "positive_n_rows", "near_zero_skipped", "fallback_excluded",
    "fallback_positive_excluded", "fit_ids_sha256", "positive_fit_ids_sha256", "maps",
}
COMPLETION_CAL_KEYS = CALIBRATION_KEYS - {"schema", "maps"}
COUNT_KEYS = {
    "n_predictions", "n_inert", "n_fallback", "n_model_calls", "n_calls",
    "n_prompt_tokens", "n_completion_tokens",
}
FORBIDDEN_TABLE_FIELDS = {
    "delta_true", "delta_audit", "delta_label", "se_label", "delta_evaluation",
    "soft", "y_eval", "y_train", "label_kind", "evaluation", "metric", "value",
}
# Nullable numeric fields in each signed featurizer schema.  G.5's raw-state
# flags are deliberately absent: D2 A/D9 B admit only complete code state, so
# cfg_equals_incumbent and full_seen_before must be finite 0/1 in its table.
NAN_FEATURE_FIELDS = {
    "sweep2": frozenset({
        "old_num", "new_num", "log_ratio", "direction", "last_key_delta_z",
        "last_key_kept", "recorded_gain_z",
    }),
    "sweep1": frozenset({
        "old_num", "new_num", "log_ratio", "direction", "last_key_delta_z",
        "last_key_kept", "recorded_gain_z",
    }),
    "g5": frozenset({
        "rows_log", "n_features", "n_classes", "minority", "old_num", "new_num",
        "log_ratio", "direction", "structural", "active_key", "key_edit_count",
        "last_key_delta_z", "last_key_kept", "same_edit_count", "reverse_of_last_key_edit",
    }),
}
HEX = re.compile(r"[0-9a-f]{64}")
COMMIT = re.compile(r"[0-9a-f]{40}")
GPU_UUID = re.compile(r"GPU-[0-9a-fA-F]{8}(?:-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}")
UTC = re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z")


class A4RunError(RuntimeError):
    """Base fail-closed A4 refusal."""


class ProtocolStop(A4RunError):
    """A protocol/integrity STOP; attempt 2 is not allowed."""


class InfrastructureStop(A4RunError):
    """A host/transport/server STOP; attempt 2 is allowed after attempt 1 only."""


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _ids_sha(ids) -> str:
    return _sha("".join(f"{pid}\n" for pid in sorted(ids)).encode())


def _utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _json_bytes(obj: Any) -> bytes:
    return (json.dumps(obj, indent=1, sort_keys=True, allow_nan=False) + "\n").encode()


def _jsonl_bytes(rows: Sequence[Mapping[str, Any]]) -> bytes:
    return b"".join((json.dumps(row, sort_keys=True, allow_nan=False) + "\n").encode() for row in rows)


def _strict_json(data: bytes, what: str):
    def pairs(items):
        out = {}
        for key, value in items:
            if key in out:
                raise ValueError(f"duplicate key {key}")
            out[key] = value
        return out

    def constant(value):
        raise ValueError(f"non-finite constant {value}")

    try:
        text = data.decode("utf-8") if isinstance(data, bytes) else data
        return json.loads(text, object_pairs_hook=pairs, parse_constant=constant)
    except (UnicodeError, ValueError) as exc:
        raise ProtocolStop(f"{what}: invalid strict JSON") from exc


def _strict_jsonl(data: bytes, what: str) -> list[dict]:
    try:
        rows = [_strict_json(line, what) for line in data.decode("utf-8").splitlines() if line.strip()]
    except UnicodeError as exc:
        raise ProtocolStop(f"{what}: not UTF-8") from exc
    if any(not isinstance(row, dict) for row in rows):
        raise ProtocolStop(f"{what}: every row must be an object")
    return rows


def _nonfinite_paths(value: Any, path: str = "row"):
    """Yield non-finite numbers, including overflow such as JSON ``1e999``."""
    if isinstance(value, float) and not math.isfinite(value):
        yield path
    elif isinstance(value, dict):
        for key, item in value.items():
            yield from _nonfinite_paths(item, f"{path}.{key}")
    elif isinstance(value, list):
        for index, item in enumerate(value):
            yield from _nonfinite_paths(item, f"{path}[{index}]")


def _feature_table_jsonl(data: bytes, what: str, *, source: str) -> list[dict]:
    """Read a signed proposal table without rewriting its NaN-bearing raw bytes.

    A3/A5 table readers admit the featurizers' numeric missing-value encoding
    (NaN).  Only the source schema's declared nullable numeric fields may carry
    it; IDs, keys, labels, categorical/code-state flags and every other JSON
    document remain strict.  Infinity is never a missing-value encoding.  The
    caller still verifies the SHA-256 of ``data`` before accepting any row.
    """
    if source not in NAN_FEATURE_FIELDS:
        raise ProtocolStop(f"{what}: unknown feature-table source")
    nullable = NAN_FEATURE_FIELDS[source]

    def pairs(items):
        out = {}
        for key, value in items:
            if key in out:
                raise ValueError(f"duplicate key {key}")
            out[key] = value
        return out

    def constant(value):
        if value != "NaN":
            raise ValueError(f"non-finite constant {value}")
        return math.nan

    try:
        lines = data.decode("utf-8").splitlines()
    except UnicodeError as exc:
        raise ProtocolStop(f"{what}: not UTF-8") from exc
    rows = []
    for line_number, line in enumerate(lines, 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line, object_pairs_hook=pairs, parse_constant=constant)
        except ValueError as exc:
            raise ProtocolStop(f"{what}: invalid feature-table JSON on line {line_number}") from exc
        if not isinstance(row, dict):
            raise ProtocolStop(f"{what}: every row must be an object")
        features = row.get("features")
        if isinstance(features, dict):
            for key, value in features.items():
                if isinstance(value, float) and not math.isfinite(value) and \
                        key in nullable and math.isnan(value):
                    continue
                yield_paths = _nonfinite_paths(value, f"row.features.{key}")
                for path in yield_paths:
                    raise ProtocolStop(f"{what}: non-finite value outside a numeric feature field on line "
                                       f"{line_number} ({path})")
        outside = {key: value for key, value in row.items() if key != "features"} \
            if isinstance(features, dict) else row
        for path in _nonfinite_paths(outside):
            raise ProtocolStop(f"{what}: non-finite value outside numeric features on line {line_number} ({path})")
        rows.append(row)
    return rows


def _project_table_rows(rows: Sequence[Mapping[str, Any]], *, source: str) -> tuple[list[dict], dict[str, int]]:
    """Drop forbidden top-level table fields before any A4 consumer sees a row.

    The signed tables carry ``metric`` as provenance.  It is not an A4 feature,
    prompt, PRE-SELECT or calibration input.  Raw table bytes remain pinned and
    stored unchanged; only the in-memory rows are projected.  The returned counts
    are bound into the input manifest and rederived on every load.
    """
    if source not in NAN_FEATURE_FIELDS:
        raise ProtocolStop(f"{source}: unknown feature-table source")
    projected, dropped = [], {}
    for row in rows:
        fields = FORBIDDEN_TABLE_FIELDS & set(row)
        if fields:
            projected.append({key: value for key, value in row.items() if key not in FORBIDDEN_TABLE_FIELDS})
            for field in fields:
                dropped[field] = dropped.get(field, 0) + 1
        else:
            projected.append(dict(row))
    return projected, dict(sorted(dropped.items()))


def _validate_dropped_field_counts(value: Any) -> dict[str, dict[str, int]]:
    """Validate the exact per-source forbidden-field drop accounting."""
    if not isinstance(value, dict) or set(value) != {"sweep1", "sweep2", "g5"}:
        raise ProtocolStop("dropped-forbidden-field accounting has the wrong sources")
    for source, counts in value.items():
        if not isinstance(counts, dict):
            raise ProtocolStop(f"{source}: dropped-forbidden-field accounting is malformed")
        for field, count in counts.items():
            if field not in FORBIDDEN_TABLE_FIELDS or not isinstance(count, int) or \
                    isinstance(count, bool) or count <= 0:
                raise ProtocolStop(f"{source}: dropped-forbidden-field accounting is malformed")
    return value


def _pin(path: str, data: bytes) -> dict:
    return {"path": path, "sha256": _sha(data)}


def _verify_pinned(storage, pin: Mapping[str, Any], what: str, *, expected_path: str) -> bytes:
    if not isinstance(pin, Mapping) or set(pin) != {"path", "sha256"} or pin.get("path") != expected_path or \
            not isinstance(pin.get("sha256"), str) or not HEX.fullmatch(pin["sha256"]):
        raise ProtocolStop(f"{what} pin is malformed or names another path")
    data = storage.read_bytes(expected_path)
    if _sha(data) != pin["sha256"]:
        raise ProtocolStop(f"{what} differs from its receipt pin")
    return data


def _read_external(path: str | Path) -> bytes:
    p = Path(path).expanduser()
    refuse_sealed(p)
    if p.is_symlink() or not p.is_file():
        raise ProtocolStop(f"{p}: input is absent or redirected")
    try:
        return p.read_bytes()
    except OSError as exc:
        raise InfrastructureStop(f"{p}: cannot read input") from exc


class LocalStorage:
    """Repository/run-root relative storage with sealed, traversal and symlink refusals."""

    def __init__(self, root: str | Path):
        refuse_sealed(root)
        self.root = Path(root).expanduser().resolve()

    def _path(self, relative: str) -> Path:
        if not isinstance(relative, str) or not relative or relative.startswith("/") or "\\" in relative or \
                ".." in relative.split("/"):
            raise ProtocolStop(f"invalid relative artifact path {relative!r}")
        candidate = self.root / relative
        refuse_sealed(candidate)
        try:
            candidate.resolve().relative_to(self.root)
        except ValueError as exc:
            raise ProtocolStop(f"artifact escapes its root: {relative}") from exc
        cursor = self.root
        for part in Path(relative).parts:
            cursor = cursor / part
            if cursor.is_symlink():
                raise ProtocolStop(f"symlinked artifact path: {relative}")
        return candidate

    def exists(self, relative: str) -> bool:
        return self._path(relative).exists()

    def mkdir(self, relative: str = "") -> None:
        path = self._path(relative) if relative else self.root
        refuse_sealed(path)
        path.mkdir(parents=True, exist_ok=False)

    def read_bytes(self, relative: str) -> bytes:
        path = self._path(relative)
        if not path.is_file():
            raise ProtocolStop(f"artifact is absent: {relative}")
        try:
            return path.read_bytes()
        except OSError as exc:
            raise InfrastructureStop(f"cannot read artifact {relative}") from exc

    def write_once(self, relative: str, data: bytes) -> None:
        path = self._path(relative)
        refuse_sealed(path)
        if path.exists():
            raise ProtocolStop(f"refusing to overwrite {relative}")
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("xb") as handle:
                handle.write(data)
        except FileExistsError as exc:
            raise ProtocolStop(f"refusing to overwrite {relative}") from exc
        except OSError as exc:
            raise InfrastructureStop(f"cannot write artifact {relative}") from exc

    def create_journal(self, relative: str):
        path = self._path(relative)
        refuse_sealed(path)
        if path.exists():
            raise ProtocolStop(f"refusing to overwrite journal {relative}")
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            handle = path.open("x", encoding="utf-8")
        except FileExistsError as exc:
            raise ProtocolStop(f"refusing to overwrite journal {relative}") from exc
        except OSError as exc:
            raise InfrastructureStop(f"cannot create journal {relative}") from exc
        return LocalJournal(handle)


class LocalJournal:
    def __init__(self, handle):
        self.handle = handle

    def append(self, row: Mapping[str, Any]) -> None:
        self.handle.write(json.dumps(row, sort_keys=True, allow_nan=False) + "\n")
        self.handle.flush()

    def close(self) -> None:
        self.handle.close()


def _close(journal) -> None:
    if journal is not None:
        journal.close()


def _default_command(args: Sequence[str]) -> subprocess.CompletedProcess:
    return subprocess.run(list(args), capture_output=True, text=True, check=False)


def _command_ok(result, what: str) -> str:
    if getattr(result, "returncode", 1) != 0:
        raise InfrastructureStop(f"{what}: command failed")
    return str(getattr(result, "stdout", ""))


def _run_checked(run, args, what: str) -> str:
    try:
        return _command_ok(run(args), what)
    except OSError as exc:
        raise InfrastructureStop(f"{what}: command is unavailable") from exc


def _read_proc_text(server_pid: int, name: str, what: str) -> str:
    """Read one NUL-separated proc field, preserving the former ``tr`` wire form."""
    if name not in ("cmdline", "environ") or not isinstance(server_pid, int) or \
            isinstance(server_pid, bool) or server_pid <= 0:
        raise ProtocolStop("invalid /proc field request")
    try:
        raw = (PROC_ROOT / str(server_pid) / name).read_bytes()
        return raw.replace(b"\0", b"\n").decode("utf-8")
    except (OSError, UnicodeError) as exc:
        raise InfrastructureStop(f"{what}: cannot read /proc/{server_pid}/{name}") from exc


def _require_pre_release(release_guard: Callable[[], Mapping[str, Sequence[str]]] | None) -> None:
    rows = (release_guard or F.test_release_rows)()
    if not isinstance(rows, Mapping) or set(rows) != {"T0", "T1"} or \
            any(not isinstance(rows[t], (list, tuple)) for t in ("T0", "T1")):
        raise ProtocolStop("test-release guard returned a malformed result")
    if any(rows.values()):
        raise ProtocolStop("a test/evaluation release row is present; A4 is refused")


def _check_authorization(*, authorization: str | None, repo_root: str | Path,
                         inputs_sha256: str, authorization_sha256: str | None = None,
                         checker=None) -> dict:
    if not isinstance(authorization, str) or not authorization:
        raise ProtocolStop("--authorization PATH is required before feature or label access")
    try:
        return (checker or F.check_run_authorization)(authorization, authorization_sha256, root=repo_root,
                                                       inputs_sha256=inputs_sha256, n_predictions=N_PREDICTIONS)
    except F.A4FreezeError as exc:
        raise ProtocolStop(f"run authorization refused: {exc}") from exc


def _check_runtime_authorization(authorization: Mapping[str, Any], runtime: Mapping[str, Any], *,
                                 loaded: LoadedInputs | None = None, run_id: str | None = None,
                                 lease: Mapping[str, Any] | None = None) -> None:
    """Cross-check the signed authorization and manifest before any host or label work."""
    fields = authorization.get("fields") if isinstance(authorization, Mapping) else None
    if not isinstance(fields, Mapping):
        raise ProtocolStop("run authorization did not return its signed fields")
    for key in ("model_sha256", "server_sha256", "template_path", "template_sha256"):
        if fields.get(key) != runtime[key]:
            raise ProtocolStop(f"run authorization {key} differs from the inputs manifest")
    if loaded is not None:
        for key in ("code_commit", "code_review_commit"):
            if fields.get(key) != loaded.manifest[key]:
                raise ProtocolStop(f"run authorization {key} differs from the inputs manifest")
        if fields.get("a1_constants_sha256") != loaded.manifest["a1_constants"]["sha256"]:
            raise ProtocolStop("run authorization A1 constants digest differs from the inputs manifest")
    if run_id is not None and fields.get("run_id") != run_id:
        raise ProtocolStop("run authorization run_id differs from the requested run")
    try:
        floor = int(fields.get("admission_min_free_mib"))
    except (TypeError, ValueError) as exc:
        raise ProtocolStop("run authorization admission floor is malformed") from exc
    if floor != runtime["admission_min_free_mib"]:
        raise ProtocolStop("run authorization admission floor differs from the inputs manifest")
    if lease is not None:
        try:
            measurement = _measurement_pin(lease, "preflight_measurement")
        except ProtocolStop as exc:
            raise ProtocolStop(f"run authorization measurement binding refused: {exc}") from exc
        if measurement != {"path": fields.get("preflight_measurement_path"),
                           "sha256": fields.get("preflight_measurement_sha256")}:
            raise ProtocolStop("lease preflight measurement differs from the signed authorization")
    if runtime["model_sha256"] != C.DECIDED_MODEL_SHA256 or runtime["server_sha256"] != C.DECIDED_SERVER_SHA256:
        raise ProtocolStop("runtime model/server digest differs from the decided A4 pins")


def _validate_runtime(runtime: Mapping[str, Any]) -> dict:
    """Return the signed core through the one shared runner/checker validator."""
    try:
        return C.validate_runtime(runtime)
    except C.ContractError as exc:
        raise ProtocolStop(str(exc)) from exc


def _runtime_wire(runtime: Mapping[str, Any]) -> dict:
    return C.runtime_wire(runtime)


def _lease_uuid(lease: Mapping[str, Any] | None) -> str:
    if not isinstance(lease, Mapping):
        raise ProtocolStop("a lease record is required")
    uuid = lease.get("gpu_uuid") or lease.get("uuid") or lease.get("CUDA_VISIBLE_DEVICES")
    if not isinstance(uuid, str) or not GPU_UUID.fullmatch(uuid):
        raise ProtocolStop("lease does not name one RTX 6000 Ada GPU UUID")
    return uuid


def _csv_rows(text: str, what: str, *, allow_empty: bool = False) -> list[list[str]]:
    try:
        rows = [row for row in csv.reader(_io.StringIO(text)) if row and any(cell.strip() for cell in row)]
    except csv.Error as exc:
        raise InfrastructureStop(f"{what}: malformed CSV") from exc
    if not rows and not allow_empty:
        raise InfrastructureStop(f"{what}: empty query")
    return [[cell.strip() for cell in row] for row in rows]


@dataclass(frozen=True)
class ModelReply:
    content: str
    finish_reason: str
    prompt_tokens: int
    completion_tokens: int
    reasoning_content: str = ""


class HttpTransport:
    """OpenAI-compatible client; only ``complete`` performs a model call."""

    def __init__(self, base_url: str):
        self.base_url = base_url.rstrip("/")

    def get_json(self, path: str):
        try:
            with urllib.request.urlopen(self.base_url + path) as response:  # noqa: S310 - operator endpoint; R1-NO-TIMEOUT
                return _strict_json(response.read(), f"endpoint metadata {path}")
        except ProtocolStop as exc:
            raise InfrastructureStop(str(exc)) from exc
        except (urllib.error.URLError, TimeoutError, OSError, ValueError) as exc:
            raise InfrastructureStop(f"endpoint metadata {path} is unavailable") from exc

    def complete(self, prompt: str, request: Mapping[str, Any], model: str) -> ModelReply:
        body = json.dumps({"model": model, "messages": [{"role": "user", "content": prompt}], **dict(request)},
                          allow_nan=False).encode()
        req = urllib.request.Request(self.base_url + "/chat/completions", data=body, method="POST",
                                     headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req) as response:  # noqa: S310 - operator endpoint; R1-NO-TIMEOUT
                raw = response.read()
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            raise InfrastructureStop("model transport/server failure") from exc
        try:
            reply = _strict_json(raw, "HTTP completion envelope")
            choice = reply["choices"][0]
            message = choice["message"]
            usage = reply.get("usage") or {}
            prompt_tokens, completion_tokens = usage.get("prompt_tokens"), usage.get("completion_tokens")
            if any(not isinstance(v, int) or isinstance(v, bool) or v < 0
                   for v in (prompt_tokens, completion_tokens)):
                raise ValueError("missing token usage")
            finish = choice.get("finish_reason")
            if not isinstance(finish, str) or not finish:
                raise ValueError("missing finish_reason")
            content = message.get("content")
            if not isinstance(content, str):
                raise ValueError("missing content")
            reasoning = message.get("reasoning_content", message.get("reasoning", ""))
            if reasoning is None:
                reasoning = ""
            if not isinstance(reasoning, str):
                raise ValueError("malformed reasoning_content")
            return ModelReply(content, finish, prompt_tokens, completion_tokens, reasoning)
        except (AttributeError, KeyError, IndexError, TypeError, ValueError, UnicodeError) as exc:
            raise ProtocolStop(f"malformed HTTP completion envelope: {exc}") from exc


def _endpoint_parts(endpoint: str) -> tuple[str, int]:
    try:
        parsed = urllib.parse.urlsplit(endpoint)
        host, port = parsed.hostname, parsed.port or (443 if parsed.scheme == "https" else 80)
    except ValueError as exc:
        raise ProtocolStop("endpoint is malformed") from exc
    if parsed.scheme not in ("http", "https") or host not in ("127.0.0.1", "localhost", "::1"):
        raise ProtocolStop("A4 endpoint must be loopback")
    return host, port


def _listener_pid(run, endpoint: str, server_pid: int) -> int:
    _, port = _endpoint_parts(endpoint)
    text = _run_checked(run, ["ss", "-ltnp", f"sport = :{port}"], "loopback listener query")
    rows = [line for line in text.splitlines()
            if re.search(rf"pid={server_pid}(?:,|\))", line)]
    if len(rows) != 1:
        raise InfrastructureStop("loopback listener PID does not equal --server-pid exactly once")
    columns = rows[0].split()
    if len(columns) < 4 or not re.fullmatch(rf"(?:127\.0\.0\.1|\[::1\]):{port}", columns[3]):
        raise InfrastructureStop("server listener is not bound to a loopback address")
    pids = [int(value) for value in re.findall(r"pid=(\d+)", rows[0])]
    if pids != [server_pid]:
        raise InfrastructureStop("loopback listener PID does not equal --server-pid")
    return pids[0]


def _measurement_pin(lease: Mapping[str, Any], key: str) -> dict:
    pin = lease.get(key)
    if not isinstance(pin, Mapping) or set(pin) != {"path", "sha256"} or \
            not isinstance(pin.get("path"), str) or not pin["path"] or not HEX.fullmatch(str(pin.get("sha256", ""))):
        raise ProtocolStop(f"lease lacks a valid {key} pin")
    return dict(pin)


def _measured_peak(*, runtime: Mapping[str, Any], lease: Mapping[str, Any], preflight_peak_mib: int | None,
                   measurement_loader: Callable[[str | Path], bytes] | None = None) -> tuple[float, dict]:
    pin = _measurement_pin(lease, "preflight_measurement")
    raw = (measurement_loader or _read_external)(pin["path"])
    if _sha(raw) != pin["sha256"]:
        raise ProtocolStop("measured preflight receipt differs from its lease pin")
    receipt = _strict_json(raw, "measured preflight receipt")
    try:
        peak = C.validate_measurement(receipt, gpu_uuid=_lease_uuid(lease), runtime=runtime,
                                      preflight_peak_mib=preflight_peak_mib)
    except C.ContractError as exc:
        raise ProtocolStop(str(exc)) from exc
    return peak, pin


def _load_admission(*, runtime: Mapping[str, Any], lease: Mapping[str, Any], preflight_peak_mib: int | None,
                    measurement_loader: Callable[[str | Path], bytes] | None = None,
                    admission_loader: Callable[[str | Path], bytes] | None = None) -> dict:
    pin = _measurement_pin(lease, "admission")
    raw = (admission_loader or _read_external)(pin["path"])
    if _sha(raw) != pin["sha256"]:
        raise ProtocolStop("admission receipt differs from its lease pin")
    receipt = _strict_json(raw, "A4 admission receipt")
    _measured_peak(runtime=runtime, lease=lease, preflight_peak_mib=preflight_peak_mib,
                   measurement_loader=measurement_loader)
    try:
        return C.validate_admission(receipt, gpu_uuid=_lease_uuid(lease), runtime=runtime,
                                    preflight_peak_mib=preflight_peak_mib,
                                    measurement_pin=_measurement_pin(lease, "preflight_measurement"))
    except C.ContractError as exc:
        raise ProtocolStop(str(exc)) from exc


class _GPUMemorySampler:
    """Sample one server PID's used memory on the leased GPU until closed."""

    def __init__(self, run, pid: int, uuid: str):
        self.run, self.pid, self.uuid = run, pid, uuid
        self.peak_mib = 0.0
        self.error = None
        self.stop_event = threading.Event()
        self.thread = threading.Thread(target=self._sample, daemon=True)

    def _sample_once(self) -> None:
        text = _run_checked(self.run, ["nvidia-smi", "--query-compute-apps=gpu_uuid,pid,process_name,used_memory",
                                       "--format=csv,noheader,nounits"], "GPU compute-app query")
        rows = _csv_rows(text, "GPU compute apps", allow_empty=True)
        values = []
        for row in rows:
            if len(row) >= 4 and row[0] == self.uuid and row[1] == str(self.pid):
                try:
                    values.append(float(row[3]))
                except ValueError as exc:
                    raise InfrastructureStop("server GPU memory sample is not numeric") from exc
        if any(not math.isfinite(value) or value < 0 for value in values):
            raise InfrastructureStop("server GPU memory sample is invalid")
        if values:
            self.peak_mib = max(self.peak_mib, *values)

    def _sample(self) -> None:
        try:
            while not self.stop_event.is_set():
                self._sample_once()
                self.stop_event.wait(0.05)
        except Exception as exc:  # propagated in the caller thread
            self.error = exc

    def start(self) -> None:
        self.thread.start()

    def raise_if_failed(self) -> None:
        if self.error is not None:
            raise self.error

    def finish(self) -> float:
        self.stop_event.set()
        self.thread.join()
        self.raise_if_failed()
        if self.peak_mib <= 0:
            raise InfrastructureStop("no server GPU memory sample was observed")
        return self.peak_mib

    def abort(self) -> None:
        self.stop_event.set()
        self.thread.join()


def _measurement_identity(*, runtime: Mapping[str, Any], lease: Mapping[str, Any], endpoint: str,
                          server_pid: int, transport, run, environ: Mapping[str, str] | None) -> dict:
    uuid = _lease_uuid(lease)
    env = dict(os.environ if environ is None else environ)
    if env.get("CUDA_VISIBLE_DEVICES") != uuid:
        raise ProtocolStop("CUDA_VISIBLE_DEVICES differs from the leased UUID")
    _, endpoint_port = _endpoint_parts(endpoint)
    if int(C._flag_values(runtime["flags"], "--port")[0]) != endpoint_port:
        raise ProtocolStop("endpoint port differs from the pinned server argv")
    server_digest = _run_checked(run, ["sha256sum", f"/proc/{server_pid}/exe"], "server digest").split()[0]
    model_digest = _run_checked(run, ["sha256sum", runtime["model"]], "model digest").split()[0]
    template_digest = _run_checked(run, ["sha256sum", runtime["template_path"]], "template digest").split()[0]
    if server_digest != runtime["server_sha256"] or model_digest != runtime["model_sha256"] or \
            template_digest != runtime["template_sha256"]:
        raise ProtocolStop("measurement server/model/template digest differs from the pinned runtime")
    args_text = _read_proc_text(server_pid, "cmdline", "server command line")
    args = [line for line in args_text.splitlines() if line]
    if not args or Path(args[0]).name != "llama-server" or args[1:] != runtime["flags"]:
        raise ProtocolStop("measurement full server argv differs from the pinned runtime")
    env_text = _read_proc_text(server_pid, "environ", "server environment")
    env_lines = [line for line in env_text.splitlines() if line]
    cuda_lines = [line for line in env_lines if line.startswith("CUDA_VISIBLE_DEVICES=")]
    if cuda_lines != [f"CUDA_VISIBLE_DEVICES={uuid}"]:
        raise ProtocolStop("measurement server CUDA_VISIBLE_DEVICES differs from the leased UUID")
    gpu_rows = _csv_rows(_run_checked(run, ["nvidia-smi", "--query-gpu=uuid,name,driver_version,memory.free",
                                            "--format=csv,noheader,nounits"], "GPU identity query"), "GPU identity")
    leased = [row for row in gpu_rows if len(row) >= 2 and row[0] == uuid]
    if len(leased) != 1 or "RTX 6000 Ada" not in leased[0][1]:
        raise InfrastructureStop("measurement lease does not name one RTX 6000 Ada")
    props = transport.get_json("/props")
    models = transport.get_json("/v1/models")
    if not isinstance(props, Mapping) or not isinstance(models, Mapping):
        raise InfrastructureStop("llama-server metadata is malformed")
    model_path = props.get("model_path") or props.get("model")
    if not isinstance(model_path, str) or Path(model_path).name != Path(runtime["model"]).name:
        raise InfrastructureStop("endpoint model differs from the pinned runtime model")
    model_sha = props.get("model_sha256")
    if model_sha is None:
        model_sha = _run_checked(run, ["sha256sum", model_path], "endpoint model digest").split()[0]
    if model_sha != runtime["model_sha256"]:
        raise InfrastructureStop("endpoint/model digest differs from the pinned runtime")
    model_data = models.get("data")
    if not isinstance(model_data, list) or any(not isinstance(item, Mapping) for item in model_data):
        raise InfrastructureStop("llama-server /v1/models data is malformed")
    model_ids = [item.get("id") for item in model_data]
    if model_ids and runtime["model"] not in model_ids and Path(runtime["model"]).name not in model_ids:
        raise InfrastructureStop("endpoint model id differs from the pinned runtime")
    generation = props.get("default_generation_settings")
    if not isinstance(generation, Mapping) or generation.get("n_ctx") != 32768 or props.get("total_slots") != 1:
        raise InfrastructureStop("/props n_ctx/total_slots differ from the pinned server route")
    apps = _csv_rows(_run_checked(run, ["nvidia-smi", "--query-compute-apps=gpu_uuid,pid,process_name,used_memory",
                                        "--format=csv,noheader,nounits"], "GPU compute-app query"), "GPU compute apps")
    pid_rows = [row for row in apps if len(row) >= 2 and row[1] == str(server_pid)]
    if len(pid_rows) != 1 or pid_rows[0][0] != uuid:
        raise InfrastructureStop("measurement server PID is not isolated on the leased UUID")
    if _listener_pid(run, endpoint, server_pid) != server_pid:
        raise InfrastructureStop("measurement listener PID differs from the server PID")
    return {"model_sha256": model_digest, "server_sha256": server_digest,
            "template_sha256": template_digest}


def measure(*, runtime: Mapping[str, Any], lease: Mapping[str, Any], endpoint: str, server_pid: int,
            transport=None, command_runner: Callable[[Sequence[str]], Any] | None = None,
            environ: Mapping[str, str] | None = None,
            now: Callable[[], str] = _utc_now) -> dict:
    """Measure peak server GPU memory over model load and fixed synthetic capped prompts."""
    runtime = _validate_runtime(runtime)
    uuid = _lease_uuid(lease)
    if not isinstance(server_pid, int) or isinstance(server_pid, bool) or server_pid <= 0:
        raise ProtocolStop("server PID must be a positive integer")
    run = command_runner or _default_command
    transport = transport or HttpTransport(endpoint)
    sampler = _GPUMemorySampler(run, server_pid, uuid)
    sampler.start()
    try:
        while True:
            sampler.raise_if_failed()
            try:
                health = transport.get_json("/health")
            except InfrastructureStop:
                continue
            if isinstance(health, Mapping) and health.get("status") == "ok":
                break
        identity = _measurement_identity(runtime=runtime, lease=lease, endpoint=endpoint,
                                         server_pid=server_pid, transport=transport, run=run,
                                         environ=environ)
        for prompt in MEASUREMENT_PROMPTS:
            transport.complete(prompt, runtime["request"], runtime["model"])
        peak = sampler.finish()
    except Exception:
        sampler.abort()
        raise
    floor = C._measured_floor(peak)
    receipt = {"schema": C.PREFLIGHT_MEASUREMENT_SCHEMA, "pass": True,
               "gpu_uuid": _lease_uuid(lease), "peak_mib": peak, "admission_min_free_mib": floor,
               **identity, "checked_utc": now()}
    C.validate_measurement(receipt, gpu_uuid=receipt["gpu_uuid"],
                           runtime={**runtime, "admission_min_free_mib": max(runtime["admission_min_free_mib"], floor)},
                           preflight_peak_mib=peak)
    return receipt


def _is_nonnegative_int(value) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and value >= 0


def admit(*, runtime: Mapping[str, Any], lease: Mapping[str, Any], preflight_peak_mib: int | None,
          command_runner: Callable[[Sequence[str]], Any] | None = None,
          environ: Mapping[str, str] | None = None,
          measurement_loader: Callable[[str | Path], bytes] | None = None,
          now: Callable[[], str] = _utc_now) -> dict:
    """Admit a leased Ada before the A4 server loads; this is the only free-floor check."""
    runtime = _validate_runtime(runtime)
    uuid = _lease_uuid(lease)
    env = dict(os.environ if environ is None else environ)
    if env.get("CUDA_VISIBLE_DEVICES") != uuid:
        raise InfrastructureStop("CUDA_VISIBLE_DEVICES is not exactly the leased GPU UUID")
    peak, measurement = _measured_peak(runtime=runtime, lease=lease, preflight_peak_mib=preflight_peak_mib,
                                       measurement_loader=measurement_loader)
    floor = max(float(runtime["admission_min_free_mib"]), float(C._measured_floor(peak)))
    run = command_runner or _default_command
    gpu_text = _run_checked(run, ["nvidia-smi", "--query-gpu=uuid,name,driver_version,memory.free",
                                  "--format=csv,noheader,nounits"], "all-card GPU query")
    cards = _csv_rows(gpu_text, "all-card GPU query")
    if any(len(row) != 4 for row in cards):
        raise InfrastructureStop("all-card GPU query is malformed")
    matched = [row for row in cards if row[0] == uuid]
    if len(matched) != 1 or "RTX 6000 Ada" not in matched[0][1]:
        raise InfrastructureStop("leased RTX 6000 Ada UUID is absent or duplicated")
    try:
        free_mib = float(matched[0][3])
    except ValueError as exc:
        raise InfrastructureStop("GPU free-memory metadata is malformed") from exc
    if not math.isfinite(free_mib) or free_mib < 0:
        raise InfrastructureStop("GPU free-memory metadata is malformed")
    if free_mib < floor:
        raise InfrastructureStop("leased card is below the signed admission floor before server load")
    process_text = _run_checked(run, ["nvidia-smi", "--query-compute-apps=gpu_uuid,pid,process_name,used_memory",
                                      "--format=csv,noheader,nounits"], "all-card process query")
    process_rows = _csv_rows(process_text, "all-card process query", allow_empty=True)
    if any(len(row) != 4 for row in process_rows):
        raise InfrastructureStop("all-card process query is malformed")
    co_tenant_count, co_tenant_memory = 0, 0.0
    for row in (row for row in process_rows if row[0] == uuid):
        if "llama-server" in row[2]:
            raise InfrastructureStop("admission requires no llama-server already loaded on the leased card")
        try:
            used_mib = float(row[3])
        except ValueError as exc:
            raise InfrastructureStop("co-tenant memory metadata is malformed") from exc
        if not math.isfinite(used_mib) or used_mib < 0:
            raise InfrastructureStop("co-tenant memory metadata is malformed")
        co_tenant_count += 1
        co_tenant_memory += used_mib
    receipt = {"schema": ADMISSION_SCHEMA, "pass": True, "gpu_uuid": uuid, "gpu_name": matched[0][1],
               "driver": matched[0][2], "free_memory_mib": free_mib, "admission_floor_mib": floor,
               "signed_admission_min_free_mib": runtime["admission_min_free_mib"],
               "preflight_peak_mib": peak, "preflight_measurement": measurement,
               "co_tenant_count": co_tenant_count, "co_tenant_memory_mib": co_tenant_memory,
               "checked_utc": now()}
    try:
        return C.validate_admission(receipt, gpu_uuid=uuid, runtime=runtime,
                                    preflight_peak_mib=preflight_peak_mib, measurement_pin=measurement)
    except C.ContractError as exc:
        raise ProtocolStop(str(exc)) from exc


def _recheck_isolation(*, runtime: Mapping[str, Any], lease: Mapping[str, Any], endpoint: str,
                       server_pid: int, admission: Mapping[str, Any],
                       command_runner=None, environ: Mapping[str, str] | None = None) -> dict:
    uuid = _lease_uuid(lease)
    env = dict(os.environ if environ is None else environ)
    if env.get("CUDA_VISIBLE_DEVICES") != uuid:
        raise InfrastructureStop("CUDA_VISIBLE_DEVICES is not exactly the leased GPU UUID")
    if not isinstance(admission, Mapping):
        raise ProtocolStop("post-load isolation requires a valid pre-load admission receipt")
    try:
        admission = C.validate_admission(admission, gpu_uuid=uuid, runtime=_validate_runtime(runtime),
                                         preflight_peak_mib=admission.get("preflight_peak_mib"),
                                         measurement_pin=admission.get("preflight_measurement"))
    except C.ContractError as exc:
        raise ProtocolStop(str(exc)) from exc
    run = command_runner or _default_command
    server_env = _read_proc_text(server_pid, "environ", "server environment query")
    visible = [line.split("=", 1)[1] for line in server_env.splitlines()
               if line.startswith("CUDA_VISIBLE_DEVICES=")]
    if visible != [uuid]:
        raise InfrastructureStop("server CUDA_VISIBLE_DEVICES is not exactly the leased GPU UUID")
    gpu_text = _run_checked(run, ["nvidia-smi", "--query-gpu=uuid,name,driver_version,memory.free",
                                  "--format=csv,noheader,nounits"], "all-card GPU query")
    cards = _csv_rows(gpu_text, "all-card GPU query")
    if any(len(row) != 4 for row in cards):
        raise InfrastructureStop("all-card GPU query is malformed")
    matched = [row for row in cards if row[0] == uuid]
    if len(matched) != 1 or "RTX 6000 Ada" not in matched[0][1]:
        raise InfrastructureStop("leased RTX 6000 Ada UUID is absent or duplicated")
    try:
        free_mib = float(matched[0][3])
    except ValueError as exc:
        raise InfrastructureStop("GPU free-memory metadata is malformed") from exc
    if not math.isfinite(free_mib) or free_mib < 0:
        raise InfrastructureStop("GPU free-memory metadata is malformed")
    # The signed free-memory floor was enforced before server load.  Post-load
    # and pre-seal checks are isolation/co-tenancy observations only.
    process_text = _run_checked(run, ["nvidia-smi", "--query-compute-apps=gpu_uuid,pid,process_name,used_memory",
                                      "--format=csv,noheader,nounits"], "all-card process query")
    process_rows = _csv_rows(process_text, "all-card process query", allow_empty=True)
    if any(len(row) != 4 for row in process_rows):
        raise InfrastructureStop("all-card process query is malformed")
    card_rows = [row for row in process_rows if row[0] == uuid]
    pid_rows = [row for row in process_rows if row[1] == str(server_pid)]
    if len(pid_rows) != 1 or pid_rows[0][0] != uuid or "llama-server" not in pid_rows[0][2]:
        raise InfrastructureStop("server PID is absent, duplicated or not isolated on the leased UUID")
    co_tenant_memory = 0.0
    co_tenant_count = 0
    for row in card_rows:
        try:
            used_mib = float(row[3])
        except ValueError as exc:
            raise InfrastructureStop("co-tenant memory metadata is malformed") from exc
        if not math.isfinite(used_mib) or used_mib < 0:
            raise InfrastructureStop("co-tenant memory metadata is malformed")
        if row[1] != str(server_pid):
            co_tenant_count += 1
            co_tenant_memory += used_mib
    listener = _listener_pid(run, endpoint, server_pid)
    return {"gpu_uuid": uuid, "gpu_name": matched[0][1], "driver": matched[0][2],
            "free_memory_mib": free_mib, "admission_floor_mib": admission["admission_floor_mib"],
            "signed_admission_min_free_mib": admission["signed_admission_min_free_mib"],
            "preflight_peak_mib": admission["preflight_peak_mib"], "listener_pid": listener, "server_pid": server_pid,
            "co_tenant_count": co_tenant_count, "co_tenant_memory_mib": co_tenant_memory}


def preflight(*, runtime: Mapping[str, Any], lease: Mapping[str, Any], admission: Mapping[str, Any],
              endpoint: str, server_pid: int, transport=None,
              command_runner: Callable[[Sequence[str]], Any] | None = None,
              environ: Mapping[str, str] | None = None, now: Callable[[], str] = _utc_now) -> dict:
    """Verify post-load isolation, endpoint identity and verbatim `/props` without a model call."""
    runtime = _validate_runtime(runtime)
    _, endpoint_port = _endpoint_parts(endpoint)
    if int(C._flag_values(runtime["flags"], "--port")[0]) != endpoint_port:
        raise ProtocolStop("endpoint port differs from the pinned server argv")
    if not isinstance(server_pid, int) or isinstance(server_pid, bool) or server_pid <= 0:
        raise ProtocolStop("server PID must be a positive integer")
    run = command_runner or _default_command
    host = _recheck_isolation(runtime=runtime, lease=lease, endpoint=endpoint, server_pid=server_pid,
                              admission=admission, command_runner=run, environ=environ)
    transport = transport or HttpTransport(endpoint)

    health = transport.get_json("/health")
    if not isinstance(health, Mapping) or health.get("status") != "ok":
        raise InfrastructureStop("llama-server health is not ok")
    props = transport.get_json("/props")
    models = transport.get_json("/v1/models")
    if not isinstance(props, Mapping) or not isinstance(models, Mapping):
        raise InfrastructureStop("llama-server metadata is malformed")
    try:
        _json_bytes(dict(props))
        _json_bytes(dict(models))
    except (TypeError, ValueError) as exc:
        raise InfrastructureStop("llama-server metadata is not strict JSON") from exc
    model_data = models.get("data")
    if not isinstance(model_data, list) or any(not isinstance(item, Mapping) for item in model_data):
        raise InfrastructureStop("llama-server /v1/models data is malformed")
    model_path = props.get("model_path") or props.get("model")
    if not isinstance(model_path, str) or Path(model_path).name != Path(runtime["model"]).name:
        raise InfrastructureStop("endpoint model differs from the pinned runtime model")
    model_ids = [item.get("id") for item in model_data]
    if model_ids and runtime["model"] not in model_ids and Path(runtime["model"]).name not in model_ids:
        raise InfrastructureStop("endpoint model id differs from the pinned runtime model")

    model_sha = props.get("model_sha256")
    if model_sha is None:
        text = _run_checked(run, ["sha256sum", model_path], "model digest")
        model_sha = text.split()[0] if text.split() else None
    if model_sha != runtime["model_sha256"]:
        raise InfrastructureStop("endpoint/model digest differs from the pinned runtime")
    server_digest_text = _run_checked(run, ["sha256sum", f"/proc/{server_pid}/exe"], "server digest")
    server_sha = server_digest_text.split()[0] if server_digest_text.split() else None
    if server_sha != runtime["server_sha256"]:
        raise InfrastructureStop("server executable digest differs from the pinned runtime")
    template_digest_text = _run_checked(run, ["sha256sum", runtime["template_path"]], "template digest")
    template_sha = template_digest_text.split()[0] if template_digest_text.split() else None
    if template_sha != runtime["template_sha256"]:
        raise InfrastructureStop("template source digest differs from the pinned runtime")
    args_text = _read_proc_text(server_pid, "cmdline", "server command line")
    args = [line for line in args_text.splitlines() if line]
    if not args or Path(args[0]).name != "llama-server" or args[1:] != runtime["flags"]:
        raise ProtocolStop("full server argv/template differs from the pinned runtime flags")
    generation = props.get("default_generation_settings")
    if not isinstance(generation, Mapping) or generation.get("n_ctx") != 32768 or props.get("total_slots") != 1:
        raise InfrastructureStop("/props n_ctx/total_slots differ from the pinned server route")
    try:
        if C.utc_datetime(admission["checked_utc"]) > C.utc_datetime(now()):
            raise ProtocolStop("post-load preflight predates the pre-load admission receipt")
    except C.ContractError as exc:
        raise ProtocolStop(str(exc)) from exc
    return {"schema": PREFLIGHT_SCHEMA, "pass": True, "endpoint": endpoint, "server_pid": server_pid,
            **host, "model": runtime["model"], "model_sha256": model_sha, "server_sha256": server_sha,
            "template_path": runtime["template_path"], "template_sha256": template_sha,
            "props": dict(props), "n_ctx": generation["n_ctx"], "total_slots": props["total_slots"],
            "admission": dict(admission), "server_args_sha256": _sha(args_text.encode()), "checked_utc": now()}


@dataclass
class LoadedInputs:
    manifest: dict
    sha256: str
    primary: dict
    rows_by_source: dict[str, list[dict]]
    sweep1_rows: list[dict]
    row_by_pid: dict[str, dict]
    nodes: dict[str, str]
    inert_ids: set[str]
    primary_dev: set[str]
    primary_dev_non_inert: set[str]
    potential_ids: set[str]
    positive_ids: set[str]
    excluded_ids: set[str]
    assignments: dict[str, dict]
    g5_tail_laws: dict[str, Any]


def _execution_root() -> Path:
    """Repository containing the executing A4 runner module."""
    return Path(__file__).resolve().parents[2]


def _verify_code_commits(root: str | Path, code_commit: str, code_review_commit: str, *,
                         execution_root: str | Path | None = None) -> None:
    """Verify the published review at the authority root and the exact executing checkout."""
    try:
        F.verify_code_review_commits(root, code_commit, code_review_commit)
        execution_root = Path(execution_root or _execution_root())
        head = subprocess.check_output(["git", "-C", str(execution_root), "rev-parse", "--verify", "HEAD"],
                                       stderr=subprocess.DEVNULL).decode().strip()
        if head != code_commit:
            raise ProtocolStop("running HEAD differs from the signed A4 code_commit")
    except F.A4FreezeError as exc:
        raise ProtocolStop(str(exc)) from exc
    except (OSError, subprocess.CalledProcessError, UnicodeError) as exc:
        raise ProtocolStop("executing A4 code checkout HEAD cannot be verified") from exc


def _load_primary(root: str | Path) -> dict:
    data = LocalStorage(root).read_bytes(F.PRIMARY_RECORD_PATH)
    if _sha(data) != F.PRIMARY_RECORD_SHA256:
        raise ProtocolStop("confirmed primary arms record digest differs")
    record = F.parse_record(data.decode("utf-8"))
    if not isinstance(record, dict) or record.get("schema") != "r1_c3_arms_frozen/v1":
        raise ProtocolStop("confirmed primary arms record schema differs")
    return record


def _default_assignment(primary: Mapping[str, Any]) -> dict:
    from r1.c3 import p3_split
    try:
        return p3_split.assignment(p3_split.load_pinned(primary["split_file"]))
    except p3_split.SplitError as exc:
        raise ProtocolStop("primary split cannot be loaded") from exc


def _receipt_split_assignment(receipt: Mapping[str, Any], source: str,
                              primary: Mapping[str, Any]) -> dict[str, dict]:
    """Load a receipt's admissible P3 split and bind its source-node assignments.

    P3 v1 and v2 are both admissible.  The receipt may therefore cite v1 while
    the confirmed primary record cites v2, but every instance of the source's
    nodes must have exactly the primary assignment.
    """
    from r1.c3 import p3_split
    split_sha = receipt.get("split_sha256")
    if not isinstance(split_sha, str) or split_sha not in p3_split.VERSION_OF_SHA:
        raise ProtocolStop(f"{source}: receipt split is not an admissible P3 split")
    try:
        receipt_split = p3_split.load_pinned(p3_split.pin_of_sha(split_sha))
        primary_split = p3_split.load_pinned(primary["split_file"])
        receipt_assignment = p3_split.assignment(receipt_split)
        primary_assignment = p3_split.assignment(primary_split)
    except (KeyError, TypeError, p3_split.SplitError) as exc:
        raise ProtocolStop(f"{source}: receipt or primary split cannot be loaded") from exc
    expected_nodes = set(p3_split.T0_NODES) if source == "sweep2" else set(primary["t1"]["suites"])
    receipt_source = {inst: row for inst, row in receipt_assignment.items() if row["node"] in expected_nodes}
    primary_source = {inst: row for inst, row in primary_assignment.items() if row["node"] in expected_nodes}
    if receipt_source != primary_source:
        raise ProtocolStop(f"{source}: receipt split assignments differ from the primary split")
    return receipt_assignment


def _primary_dev_sources(rows_by_source: Mapping[str, Sequence[Mapping[str, Any]]], sweep1_rows,
                         primary: Mapping[str, Any]):
    """The shared A4 runner/checker PRE-DUP sources with explicit split pins."""
    from r1.c3 import gate_input_builder as B
    from r1.c3 import p3_split
    # The signed Sweep 1/2 receipts cite v1; its T0 block is byte-identical in v2.
    t0_split_sha = p3_split.P3_SPLIT_SHA256
    return [B.Source("sweep2", list(rows_by_source["sweep2"]), split_sha256=t0_split_sha),
            B.Source("g5", list(rows_by_source["g5"]), split_sha256=primary["split_file"]["sha256"]),
            B.Source("sweep1", list(sweep1_rows), split_sha256=t0_split_sha)]


def _builder_primary_dev(rows_by_source: Mapping[str, Sequence[Mapping[str, Any]]], sweep1_rows,
                         primary: Mapping[str, Any]) -> set[str]:
    """Use the builder's signed PRE-DUP primary-dev population, without a node filter."""
    from r1.c3 import gate_input_builder as B
    try:
        return B.primary_dev_population(_primary_dev_sources(rows_by_source, sweep1_rows, primary))
    except B.BuilderError as exc:
        raise ProtocolStop(f"PRE-DUP primary-dev population cannot be derived: {exc}") from exc


def _validate_table_rows(source: str, rows: Sequence[Mapping[str, Any]], primary: Mapping[str, Any]) -> None:
    from r1.c3 import p3_split
    expected_tier = "T0" if source == "sweep2" else "T1"
    expected_nodes = set(p3_split.T0_NODES) if source == "sweep2" else set(primary["t1"]["suites"])
    seen = set()
    for row in rows:
        pid = row.get("proposal_id")
        if not isinstance(pid, str) or not pid or pid in seen:
            raise ProtocolStop(f"{source}: duplicate or malformed proposal id")
        seen.add(pid)
        if FORBIDDEN_TABLE_FIELDS & set(row):
            raise ProtocolStop(f"{source}: feature row carries a label/evaluation field")
        node = row.get("node")
        if node not in expected_nodes or node in p3_split.T1_EXTRA_TASKS:
            raise ProtocolStop(f"{source}: proposal node is outside the signed A4 node set")
        if (node in p3_split.T0_NODES) != (expected_tier == "T0"):
            raise ProtocolStop(f"{source}: proposal node has the wrong tier")
        if any(row.get(key) in (None, "") for key in ("incumbent_hash", "candidate_hash")):
            raise ProtocolStop(f"{source}: proposal lacks PRE-DUP repeat-key fields")
        if any(key in row and not isinstance(row[key], bool) for key in ("noop", "duplicate")):
            raise ProtocolStop(f"{source}: rule flags must be booleans when present")


def _validate_receipt(receipt: Mapping[str, Any], source: str, primary: Mapping[str, Any]) -> None:
    if not isinstance(receipt, Mapping) or receipt.get("source") != source or receipt.get("stage") != "traindev" or \
            receipt.get("tier") != ("T0" if source == "sweep2" else "T1") or \
            not isinstance(receipt.get("counts"), Mapping) or receipt.get("counts", {}).get("evaluation_rows") != 0:
        raise ProtocolStop(f"{source}: not a values-free train/dev receipt for the primary split")
    forbidden = {"delta_true", "delta_audit", "delta_label", "se_label", "delta_evaluation", "soft",
                 "y_eval", "y_train", "label_kind", "evaluation", "metric", "value"}
    if forbidden & set(receipt):
        raise ProtocolStop(f"{source}: receipt carries a label/evaluation outcome field")
    _receipt_split_assignment(receipt, source, primary)


def _g5_tail_laws(storage, receipt: Mapping[str, Any]) -> dict:
    expected = ((receipt.get("integrity") or {}).get("completion") or {}).get("build_sha256")
    if expected is None:
        return {}
    path = "inputs/g5/build.json"
    if not storage.exists(path):
        raise ProtocolStop("G.5 receipt requires the bundled build metadata")
    raw = storage.read_bytes(path)
    if _sha(raw) != expected:
        raise ProtocolStop("G.5 build metadata differs from its receipt")
    build = _strict_json(raw, "G.5 build metadata")
    if not isinstance(build, dict) or build.get("source") != "g5" or \
            build.get("schema") not in ("g5_t1_table/1", "g5_t1_table/2") or \
            build.get("proposals_sha256") != receipt.get("inputs", {}).get("proposals_sha256") or \
            not isinstance(build.get("nodes"), dict) or not build["nodes"]:
        raise ProtocolStop("G.5 build metadata is malformed or does not identify the receipted table")
    from r1.c3.labels import STUDENT_T_SCALE, check_tail_law
    laws = {}
    for node, entry in build["nodes"].items():
        tails, nu = (entry or {}).get("tails", "gaussian"), (entry or {}).get("nu")
        check_tail_law(tails, nu)
        if tails == "student_t" and (entry or {}).get("t_scale") != STUDENT_T_SCALE:
            raise ProtocolStop("G.5 Student-t build does not record sd matching")
        if tails == "gaussian" and {"nu", "t_scale"} & set(entry or {}):
            raise ProtocolStop("G.5 Gaussian build carries Student-t metadata")
        laws[node] = (tails, nu)
    return laws


def _t1_context(primary: Mapping[str, Any], tail_laws: Mapping[str, Any] | None = None):
    from r1.c3 import gate_input_builder as B
    t1 = primary["t1"]
    return B.Tier1(suites=dict(t1["suites"]), modes=tuple(t1["modes"]), d3_k6=bool(t1.get("d3_k6")),
                   tail_laws=dict(tail_laws or {}))


def _default_receipt_labels(release_root: str | Path, source: str, receipt_path: str | Path,
                            receipt_sha256: str, primary: Mapping[str, Any]):
    from r1.c3 import arms_freeze as AF
    raw = _read_external(receipt_path)
    if _sha(raw) != receipt_sha256:
        raise ProtocolStop(f"{source}: receipt digest differs from the primary record")
    receipt = _strict_json(raw, f"{source} receipt")
    _validate_receipt(receipt, source, primary)
    labels, checked = AF.load_traindev(release_root, source, receipt_sha256=receipt_sha256)
    if checked != receipt:
        raise ProtocolStop(f"{source}: receipt changed while labels were loaded")
    return receipt, raw, labels


def build_inputs(*, artifact_root: str | Path, storage=None, root: str | Path | None = None,
                 primary: Mapping[str, Any] | None = None, runtime: Mapping[str, Any] | None = None,
                 code_commit: str, code_review_commit: str, tables: Mapping[str, Any] | None = None,
                 sweep1_rows: Sequence[Mapping[str, Any]] | None = None,
                 receipts: Mapping[str, Mapping[str, Any]] | None = None,
                 table_paths: Mapping[str, str | Path] | None = None,
                 sweep1_path: str | Path | None = None, receipt_paths: Mapping[str, str | Path] | None = None,
                 release_root: str | Path | None = None, label_loader: Callable | None = None,
                 assignment_loader: Callable[[Mapping[str, Any]], dict] | None = None,
                 population_loader: Callable[[Mapping[str, Sequence[Mapping[str, Any]]], Sequence[Mapping[str, Any]], Mapping[str, Any]], set[str]] | None = None,
                 expected_roster_sha256: str | None = None,
                 library_versions: Mapping[str, str] | None = None,
                 amendment_checker: Callable[[str | Path], Mapping[str, Any]] | None = None,
                 release_guard: Callable[[], Mapping[str, Sequence[str]]] | None = None) -> dict:
    """Build the exact signed-input manifest and a fresh write-once artifact bundle."""
    repo_root = root or _execution_root()
    try:
        amendment = (amendment_checker or F.check_amendment)(repo_root)
    except F.A4FreezeError as exc:
        raise ProtocolStop(f"signed A4 amendment refused before table or label access: {exc}") from exc
    if not isinstance(amendment, Mapping) or not amendment.get("path") or \
            not re.fullmatch(HEX, str(amendment.get("sha256", ""))):
        raise ProtocolStop("signed A4 amendment checker returned a malformed result")
    _require_pre_release(release_guard)
    runtime = _validate_runtime(runtime)
    if not COMMIT.fullmatch(str(code_commit)) or not COMMIT.fullmatch(str(code_review_commit)):
        raise ProtocolStop("code and code-review commits must be 40-hex commits")
    primary_supplied = primary is not None
    primary = dict(primary or _load_primary(repo_root))
    if not primary_supplied:
        _verify_code_commits(repo_root, code_commit, code_review_commit, execution_root=repo_root)
    if primary.get("rule_arms", {}).get("A1", {}).get("constants") is None:
        raise ProtocolStop("primary record lacks frozen A1 constants")
    storage = storage or LocalStorage(artifact_root)
    if storage.exists("inputs_manifest.json"):
        raise ProtocolStop("refusing to reuse an input artifact root")

    rows_by_source, raw_tables, dropped_by_source = {}, {}, {}
    for source in ("sweep2", "g5"):
        expected = primary["feature_tables"][source]["proposals_sha256"]
        if tables is not None:
            supplied = tables[source]
            if isinstance(supplied, bytes):
                raw = supplied
            else:
                rows = list(supplied)
                raw = _jsonl_bytes(rows)
        else:
            raw = _read_external(table_paths[source])
        if _sha(raw) != expected:
            raise ProtocolStop(f"{source}: feature-table digest differs from the signed primary record")
        if tables is None or isinstance(tables[source], bytes):
            rows = _feature_table_jsonl(raw, f"{source} feature table", source=source)
        rows, dropped_by_source[source] = _project_table_rows(rows, source=source)
        _validate_table_rows(source, rows, primary)
        rows_by_source[source], raw_tables[source] = rows, raw
    all_ids = [row["proposal_id"] for rows in rows_by_source.values() for row in rows]
    if len(all_ids) != N_PREDICTIONS or len(set(all_ids)) != N_PREDICTIONS:
        raise ProtocolStop("signed Sweep 2/G.5 union is not exactly 6,658 unique IDs")
    roster_sha = _ids_sha(all_ids)
    if expected_roster_sha256 is not None and roster_sha != expected_roster_sha256:
        raise ProtocolStop("6,658-ID union digest differs from the signed A5 roster")

    from r1.c3.p3_split import T0_NODES
    repeat_sha = primary["feature_tables"]["sweep1"]["arms_proposals_sha256"]
    if sweep1_rows is not None:
        raw_sweep1 = _jsonl_bytes(sweep1_rows)
    else:
        raw_sweep1 = _read_external(sweep1_path)
    if _sha(raw_sweep1) != repeat_sha:
        raise ProtocolStop("Sweep 1 repeat-key table digest differs from the signed primary record")
    sweep1 = list(sweep1_rows) if sweep1_rows is not None else \
        _feature_table_jsonl(raw_sweep1, "Sweep 1 repeat keys", source="sweep1")
    sweep1, dropped_by_source["sweep1"] = _project_table_rows(sweep1, source="sweep1")
    seen_sweep1 = set()
    for row in sweep1:
        pid = row.get("proposal_id")
        if not isinstance(pid, str) or not pid or pid in seen_sweep1 or row.get("node") not in T0_NODES or \
                any(not isinstance(row.get(k), str) or not row[k] for k in ("incumbent_hash", "candidate_hash")) or \
                FORBIDDEN_TABLE_FIELDS & set(row):
            raise ProtocolStop("Sweep 1 repeat-key table is malformed, duplicated or out of scope")
        seen_sweep1.add(pid)

    assignments = (assignment_loader or _default_assignment)(primary)
    primary_dev = (population_loader or _builder_primary_dev)(rows_by_source, sweep1, primary)
    row_by_pid = {row["proposal_id"]: row for rows in rows_by_source.values() for row in rows}
    inert = {pid for pid, row in row_by_pid.items() if is_noop(row)}
    non_inert_dev = primary_dev - inert

    receipt_pins, raw_receipts, training = {}, {}, {}
    g5_receipt = None
    for source in ("sweep2", "g5"):
        sha = primary["label_tables"][source]["receipt_sha256"]
        if receipts is not None:
            supplied = receipts[source]
            receipt, raw, labels = supplied["receipt"], supplied["raw"], supplied["labels"]
            if _sha(raw) != sha:
                raise ProtocolStop(f"{source}: receipt digest differs from the signed primary record")
        else:
            if label_loader is None:
                if release_root is None:
                    raise ProtocolStop("release-root or an injected label loader is required")
                receipt, raw, labels = _default_receipt_labels(release_root, source, receipt_paths[source], sha, primary)
            else:
                receipt, raw, labels = label_loader(release_root, source, receipt_paths[source], sha)
                if _sha(raw) != sha:
                    raise ProtocolStop(f"{source}: injected receipt digest differs from the signed primary record")
        _validate_receipt(receipt, source, primary)
        if source == "g5":
            g5_receipt = receipt
        receipt_pins[source] = {"path": f"receipts/{source}.json", "sha256": sha}
        raw_receipts[source] = raw
        tail_laws = {}
        if source == "g5" and table_paths and "g5" in table_paths:
            try:
                from r1.c3 import release
                tail_laws = release.g5_tail_laws(Path(table_paths["g5"]).parent, receipt)
            except Exception as exc:  # noqa: BLE001 - converted to a fail-closed refusal
                raise ProtocolStop("G.5 receipt tail laws cannot be verified") from exc
        from r1.c3 import arms_freeze as AF
        try:
            training[source] = AF.training_rows(source, rows_by_source[source], labels, assign=assignments,
                                                t1=_t1_context(primary, tail_laws) if source == "g5" else None)
        except AF.ArmsFreezeError as exc:
            raise ProtocolStop(str(exc)) from exc
    soft_by_pid = {row["proposal_id"]: row["soft"] for rows in training.values() for row in rows}
    potential = {pid for pid in non_inert_dev if soft_by_pid.get(pid) is not None}
    excluded = non_inert_dev - potential
    positive = {pid for pid in potential if 1.0 - float(soft_by_pid[pid][0]) >= F.NEAR_ZERO_WEIGHT}
    if len(potential) < 2 or len(positive) < 2:
        raise ProtocolStop("potential calibration population has fewer than two rows for a map")
    versions = dict(library_versions or _library_versions())
    if not versions:
        raise ProtocolStop("calibration library versions are required")

    sources = {source: {"path": f"inputs/{source}/proposals.jsonl", "sha256": _sha(raw_tables[source]),
                        "n_rows": len(rows_by_source[source]),
                        "ids_sha256": _ids_sha(row["proposal_id"] for row in rows_by_source[source])}
               for source in ("sweep2", "g5")}
    calibration = {
        "population": "PRE-DUP primary dev", "ids": sorted(potential), "ids_sha256": _ids_sha(potential),
        "n_rows": len(potential), "positive_ids": sorted(positive), "positive_ids_sha256": _ids_sha(positive),
        "n_positive_rows": len(positive), "excluded_ids": sorted(excluded),
        "excluded_ids_sha256": _ids_sha(excluded), "target": F.CALIBRATION_TARGET,
        "weights": {"p_no_effect": "1", "p_positive": "1-soft[0]"},
        "near_zero_weight_threshold": F.NEAR_ZERO_WEIGHT, "library_versions": versions,
        "receipts": receipt_pins,
    }
    manifest = {
        "schema": F.INPUTS_SCHEMA, "development": False, "code_commit": code_commit,
        "code_review_commit": code_review_commit,
        "primary_record": {"path": F.PRIMARY_RECORD_PATH, "sha256": F.PRIMARY_RECORD_SHA256},
        "split_file": primary["split_file"], "sweep1_repeat_keys_path": "inputs/sweep1/repeat_keys.jsonl",
        "sweep1_repeat_keys": repeat_sha, "a1_constants": primary["rule_arms"]["A1"]["constants"],
        "t1_nodes": sorted(primary["t1"]["suites"]), "n_predictions": N_PREDICTIONS,
        "proposal_ids_sha256": roster_sha, "sources": sources, "inert_ids": sorted(inert),
        "inert_ids_sha256": _ids_sha(inert), "calibration": calibration, "runtime": runtime,
        "dropped_forbidden_fields": dropped_by_source,
    }
    _validate_dropped_field_counts(manifest["dropped_forbidden_fields"])
    if set(manifest) != MANIFEST_KEYS or set(calibration) != MANIFEST_CAL_KEYS:
        raise ProtocolStop("internal input-manifest schema mismatch")
    g5_build = None
    if table_paths and "g5" in table_paths:
        build_path = Path(table_paths["g5"]).parent / "build.json"
        if build_path.is_file():
            g5_build = _read_external(build_path)
            expected_build = (g5_receipt or {}).get("integrity", {}).get("completion", {}).get("build_sha256")
            if expected_build is not None and _sha(g5_build) != expected_build:
                raise ProtocolStop("G.5 build metadata differs from its receipt")
    for source in ("sweep2", "g5"):
        storage.write_once(sources[source]["path"], raw_tables[source])
        storage.write_once(receipt_pins[source]["path"], raw_receipts[source])
    if g5_build is not None:
        storage.write_once("inputs/g5/build.json", g5_build)
    storage.write_once("inputs/sweep1/repeat_keys.jsonl", raw_sweep1)
    storage.write_once("runtime.json", _json_bytes(_runtime_wire(runtime)))
    data = _json_bytes(manifest)
    storage.write_once("inputs_manifest.json", data)
    return {"manifest": manifest, "path": "inputs_manifest.json", "sha256": _sha(data)}


def _library_versions() -> dict:
    import platform
    import sklearn
    return {"python": platform.python_version(), "numpy": np.__version__, "sklearn": sklearn.__version__}


def load_signed_manifest(*, storage, path: str = "inputs_manifest.json", expected_sha256: str,
                         primary: Mapping[str, Any] | None = None, root: str | Path | None = None,
                         assignment_loader: Callable[[Mapping[str, Any]], dict] | None = None,
                         population_loader: Callable[[Mapping[str, Sequence[Mapping[str, Any]]], Sequence[Mapping[str, Any]], Mapping[str, Any]], set[str]] | None = None,
                         expected_runtime: Mapping[str, Any] | None = None,
                         expected_roster_sha256: str | None = None) -> LoadedInputs:
    """Load and re-derive every roster, digest, split, inert and population binding without labels."""
    if not HEX.fullmatch(str(expected_sha256 or "")):
        raise ProtocolStop("a signed input-manifest SHA-256 is required")
    data = storage.read_bytes(path)
    if _sha(data) != expected_sha256:
        raise ProtocolStop("signed input-manifest digest differs")
    manifest = _strict_json(data, "A4 input manifest")
    if not isinstance(manifest, dict) or set(manifest) != MANIFEST_KEYS or manifest.get("schema") != F.INPUTS_SCHEMA or \
            manifest.get("development") is not False:
        raise ProtocolStop("input manifest has the wrong schema, keys or development status")
    primary_supplied = primary is not None
    repo_root = root or _execution_root()
    primary = dict(primary or _load_primary(repo_root))
    if not primary_supplied:
        _verify_code_commits(repo_root, manifest["code_commit"], manifest["code_review_commit"])
    if manifest["primary_record"] != {"path": F.PRIMARY_RECORD_PATH, "sha256": F.PRIMARY_RECORD_SHA256} or \
            manifest["split_file"] != primary["split_file"] or \
            manifest["sweep1_repeat_keys"] != primary["feature_tables"]["sweep1"]["arms_proposals_sha256"] or \
            manifest["a1_constants"] != primary["rule_arms"]["A1"]["constants"] or \
            manifest["t1_nodes"] != sorted(primary["t1"]["suites"]):
        raise ProtocolStop("input manifest primary/split/repeat-key/A1/T1 binding differs")
    if not COMMIT.fullmatch(str(manifest["code_commit"])) or not COMMIT.fullmatch(str(manifest["code_review_commit"])):
        raise ProtocolStop("input manifest code commits are malformed")
    runtime = _validate_runtime(manifest["runtime"])
    if expected_runtime is not None and runtime != _validate_runtime(expected_runtime):
        raise ProtocolStop("input manifest runtime differs from the authorized runtime")
    cal = manifest["calibration"]
    if not isinstance(cal, dict) or set(cal) != MANIFEST_CAL_KEYS or \
            cal["population"] != "PRE-DUP primary dev" or cal["target"] != F.CALIBRATION_TARGET or \
            cal["weights"] != {"p_no_effect": "1", "p_positive": "1-soft[0]"} or \
            cal["near_zero_weight_threshold"] != F.NEAR_ZERO_WEIGHT or \
            not isinstance(cal["library_versions"], dict) or not cal["library_versions"] or \
            not isinstance(cal["receipts"], dict) or set(cal["receipts"]) != {"sweep2", "g5"}:
        raise ProtocolStop("input manifest calibration contract differs")
    rows_by_source, all_ids, nodes, dropped_by_source = {}, set(), {}, {}
    for source in ("sweep2", "g5"):
        entry = manifest["sources"].get(source) if isinstance(manifest.get("sources"), dict) else None
        if not isinstance(entry, dict) or set(entry) != {"path", "sha256", "n_rows", "ids_sha256"}:
            raise ProtocolStop(f"{source}: manifest source entry is malformed")
        raw = storage.read_bytes(entry["path"])
        if _sha(raw) != entry["sha256"] or entry["sha256"] != primary["feature_tables"][source]["proposals_sha256"]:
            raise ProtocolStop(f"{source}: signed feature-table digest differs")
        rows = _feature_table_jsonl(raw, f"{source} feature table", source=source)
        rows, dropped_by_source[source] = _project_table_rows(rows, source=source)
        _validate_table_rows(source, rows, primary)
        ids = [row["proposal_id"] for row in rows]
        if not isinstance(entry["n_rows"], int) or isinstance(entry["n_rows"], bool) or \
                len(ids) != entry["n_rows"] or _ids_sha(ids) != entry["ids_sha256"] or all_ids & set(ids):
            raise ProtocolStop(f"{source}: roster count, digest or uniqueness differs")
        all_ids.update(ids)
        for row in rows:
            nodes[row["proposal_id"]] = row["node"]
        rows_by_source[source] = rows
    if len(all_ids) != N_PREDICTIONS or manifest["n_predictions"] != N_PREDICTIONS or \
            _ids_sha(all_ids) != manifest["proposal_ids_sha256"]:
        raise ProtocolStop("full roster is not the signed 6,658-ID union")
    if expected_roster_sha256 is not None and manifest["proposal_ids_sha256"] != expected_roster_sha256:
        raise ProtocolStop("full roster differs from the signed A5 roster")
    from r1.c3.p3_split import T0_NODES
    raw_sweep1 = storage.read_bytes(manifest["sweep1_repeat_keys_path"])
    if _sha(raw_sweep1) != manifest["sweep1_repeat_keys"]:
        raise ProtocolStop("Sweep 1 repeat-key table digest differs")
    sweep1 = _feature_table_jsonl(raw_sweep1, "Sweep 1 repeat keys", source="sweep1")
    sweep1, dropped_by_source["sweep1"] = _project_table_rows(sweep1, source="sweep1")
    seen = set()
    for row in sweep1:
        pid = row.get("proposal_id")
        if not isinstance(pid, str) or not pid or pid in seen or row.get("node") not in T0_NODES or \
                any(not isinstance(row.get(k), str) or not row[k] for k in ("incumbent_hash", "candidate_hash")) or \
                FORBIDDEN_TABLE_FIELDS & set(row):
            raise ProtocolStop("Sweep 1 repeat-key table is malformed or out of scope")
        seen.add(pid)
    if _validate_dropped_field_counts(manifest["dropped_forbidden_fields"]) != dropped_by_source:
        raise ProtocolStop("input manifest dropped-forbidden-field accounting differs from the signed tables")
    g5_receipt = None
    for source, pin in cal["receipts"].items():
        if not isinstance(pin, dict) or set(pin) != {"path", "sha256"} or \
                pin["sha256"] != primary["label_tables"][source]["receipt_sha256"]:
            raise ProtocolStop(f"{source}: calibration receipt pin differs")
        raw = storage.read_bytes(pin["path"])
        if _sha(raw) != pin["sha256"]:
            raise ProtocolStop(f"{source}: calibration receipt digest differs")
        receipt = _strict_json(raw, f"{source} receipt")
        _validate_receipt(receipt, source, primary)
        if source == "g5":
            g5_receipt = receipt

    for key in ("inert_ids",):
        if not isinstance(manifest.get(key), list) or any(not isinstance(pid, str) or not pid for pid in manifest[key]) or \
                len(set(manifest[key])) != len(manifest[key]):
            raise ProtocolStop(f"manifest {key} must be a unique string list")
    for key in ("ids", "positive_ids", "excluded_ids"):
        if not isinstance(cal.get(key), list) or any(not isinstance(pid, str) or not pid for pid in cal[key]) or \
                len(set(cal[key])) != len(cal[key]):
            raise ProtocolStop(f"calibration {key} must be a unique string list")
    assignments = (assignment_loader or _default_assignment)(primary)
    primary_dev = (population_loader or _builder_primary_dev)(rows_by_source, sweep1, primary)
    row_by_pid = {row["proposal_id"]: row for rows in rows_by_source.values() for row in rows}
    inert = {pid for pid, row in row_by_pid.items() if is_noop(row)}
    if sorted(inert) != manifest["inert_ids"] or _ids_sha(inert) != manifest["inert_ids_sha256"]:
        raise ProtocolStop("inert IDs differ from the rederived signed rule layer")
    potential, positive, excluded = set(cal["ids"]), set(cal["positive_ids"]), set(cal["excluded_ids"])
    if potential & excluded or potential | excluded != primary_dev - inert or not positive <= potential or \
            not isinstance(cal["n_rows"], int) or isinstance(cal["n_rows"], bool) or \
            not isinstance(cal["n_positive_rows"], int) or isinstance(cal["n_positive_rows"], bool) or \
            len(potential) != cal["n_rows"] or len(positive) != cal["n_positive_rows"] or \
            _ids_sha(potential) != cal["ids_sha256"] or _ids_sha(positive) != cal["positive_ids_sha256"] or \
            _ids_sha(excluded) != cal["excluded_ids_sha256"] or len(potential) < 2 or len(positive) < 2:
        raise ProtocolStop("calibration potential/excluded/positive populations differ from the signed partition")
    return LoadedInputs(manifest, expected_sha256, primary, rows_by_source, sweep1, row_by_pid, nodes,
                        inert, primary_dev, primary_dev - inert, potential, positive, excluded, assignments,
                        _g5_tail_laws(storage, g5_receipt or {}))


def load_authorized_inputs(*, storage, repo_root: str | Path, authorization: str | None,
                           authorization_sha256: str | None = None, expected_sha256: str,
                           authorization_checker=None, **manifest_kwargs) -> LoadedInputs:
    """Authorize at the published authority root, then verify the executing checkout."""
    data = storage.read_bytes("inputs_manifest.json")
    if _sha(data) != expected_sha256:
        raise ProtocolStop("signed input-manifest digest differs")
    _check_authorization(authorization=authorization, repo_root=repo_root, inputs_sha256=expected_sha256,
                         authorization_sha256=authorization_sha256, checker=authorization_checker)
    return load_signed_manifest(storage=storage, expected_sha256=expected_sha256, root=repo_root, **manifest_kwargs)


def enforce_fallback_limit(n_fallbacks: int, n_model_calls: int, *, limit_percent: int = FALLBACK_LIMIT_PERCENT) -> None:
    if any(not isinstance(v, int) or isinstance(v, bool) or v < 0 for v in (n_fallbacks, n_model_calls)):
        raise ProtocolStop("fallback/call counts must be non-negative integers")
    if n_fallbacks * 100 > n_model_calls * limit_percent:
        raise ProtocolStop("prediction-pass fallbacks exceed 1% of model calls (replay excluded)")


def _attempt_paths(attempt: int) -> tuple[str, bool]:
    if not isinstance(attempt, int) or isinstance(attempt, bool) or attempt not in (1, 2):
        raise ProtocolStop("attempt must be 1 or 2; there is no third attempt")
    return f"attempt-{attempt:02d}", attempt == 2


def _load_prior_stop(storage, run_id: str):
    path = "attempt-01/STOP.json"
    raw = storage.read_bytes(path)
    stop = _strict_json(raw, "attempt-01 STOP")
    try:
        C.validate_prior_stop(stop, run_id)
    except C.ContractError as exc:
        raise ProtocolStop(f"attempt 2 requires a preserved attempt-1 infrastructure STOP: {exc}") from exc
    return stop, _pin(path, raw)


def _prior_infrastructure_stop(storage, attempt: int, run_id: str) -> bool:
    _, second = _attempt_paths(attempt)
    if not second:
        return False
    _load_prior_stop(storage, run_id)
    return True


def _prior_stop_pin(storage, attempt: int, run_id: str):
    if attempt == 1:
        return None
    return _load_prior_stop(storage, run_id)[1]


def _write_stop(storage, run_root: str, run_id: str, attempt: int, error: A4RunError, now: Callable[[], str]) -> None:
    name, second = _attempt_paths(attempt)
    path = f"{name}/STOP.json"
    if storage.exists(path):
        return
    retry = isinstance(error, InfrastructureStop) and attempt == 1
    storage.write_once(path, _json_bytes({"schema": STOP_SCHEMA, "pass": False, "run_id": run_id,
        "attempt": attempt, "prior_infrastructure_stop": second, "kind":
        "infrastructure" if isinstance(error, InfrastructureStop) else "protocol", "reason": str(error),
        "retry_allowed": retry, "sealed_utc": now()}))


def _read_json(storage, path: str, what: str):
    return _strict_json(storage.read_bytes(path), what)


def _a1_vector(loaded: LoadedInputs, pid: str) -> list[float]:
    node = loaded.nodes[pid]
    vectors = loaded.primary["rule_arms"]["A1"]["vectors"]
    if node not in vectors:
        raise ProtocolStop(f"{pid}: no frozen A1 node vector")
    vector = [float(x) for x in vectors[node]]
    if len(vector) != 12 or any(not math.isfinite(x) or x < 0 for x in vector) or \
            not math.isclose(sum(vector), 1.0, abs_tol=1e-12):
        raise ProtocolStop(f"{pid}: frozen A1 vector is malformed")
    return vector


def _typed_vector(reply_content: str) -> tuple[list[float], dict]:
    answer = PM.parse_typed_answer(reply_content)
    return [float(x) for x in PM.typed_to_bins(answer["p_no_effect"], answer["p_positive"], answer["size"])], answer


def _classify_reply(reply: ModelReply) -> tuple[str | None, str | None]:
    if reply.finish_reason == "length":
        return "truncated", None
    if reply.reasoning_content:
        return "reasoning", None
    if reply.finish_reason != "stop":
        raise ProtocolStop(f"server finish_reason {reply.finish_reason!r} is not a completed answer")
    return None, None


def _call_journal_row(pass_name: str, pid: str, reply: ModelReply | None, status: str,
                      reason: str | None, charged: bool = True) -> dict:
    return {"pass": pass_name, "proposal_id": pid,
            "finish_reason": None if reply is None else reply.finish_reason,
            "prompt_tokens": None if reply is None else reply.prompt_tokens,
            "completion_tokens": None if reply is None else reply.completion_tokens,
            "status": status, "reason": reason, "call_charged": charged}


def _raw_reply_row(pid: str, reply: ModelReply) -> dict:
    return {"proposal_id": pid, "content": reply.content, "finish_reason": reply.finish_reason,
            "prompt_tokens": reply.prompt_tokens, "completion_tokens": reply.completion_tokens,
            "reasoning_content": reply.reasoning_content}


def predict(*, storage, loaded: LoadedInputs, run_id: str, attempt: int, lease: Mapping[str, Any],
            endpoint: str, server_pid: int, authorization: str | None, repo_root: str | Path,
            authorization_sha256: str | None = None, authorization_checker=None,
            transport=None, command_runner=None, environ=None, preflight_peak_mib: int | None = None,
            measurement_loader: Callable[[str | Path], bytes] | None = None,
            admission_loader: Callable[[str | Path], bytes] | None = None,
            release_guard=None, now: Callable[[], str] = _utc_now,
            process_id: int | None = None) -> dict:
    """One prediction-pass call per non-inert ID; inert rows are point masses with zero calls."""
    auth = _check_authorization(authorization=authorization, repo_root=repo_root, inputs_sha256=loaded.sha256,
                                authorization_sha256=authorization_sha256, checker=authorization_checker)
    _check_runtime_authorization(auth, loaded.manifest["runtime"], loaded=loaded, run_id=run_id, lease=lease)
    _require_pre_release(release_guard)
    name, second = _attempt_paths(attempt)
    prior = _prior_infrastructure_stop(storage, attempt, run_id)
    if storage.exists(name):
        raise ProtocolStop(f"attempt directory already exists: {name}")
    prefix = name + "/"
    final_names = [prefix + n for n in ("runtime.json", "preflight.json", "raw_answers.jsonl",
                    "uncalibrated_predictions.json", "prediction_receipt.json")]
    if any(storage.exists(path) for path in final_names):
        raise ProtocolStop("prediction outputs already exist; attempt directories are write-once")
    # Admission and post-load preflight are pre-attempt checks.  A refusal here
    # leaves attempt-NN absent and therefore does not consume either attempt.
    admission = _load_admission(runtime=loaded.manifest["runtime"], lease=lease,
                                preflight_peak_mib=preflight_peak_mib,
                                measurement_loader=measurement_loader, admission_loader=admission_loader)
    preflight_receipt = preflight(runtime=loaded.manifest["runtime"], lease=lease, admission=admission,
                                  endpoint=endpoint, server_pid=server_pid, transport=transport,
                                  command_runner=command_runner, environ=environ, now=now)
    calls_journal = raw_journal = None
    try:
        storage.mkdir(name)
        storage.write_once(prefix + "runtime.json", _json_bytes(_runtime_wire(loaded.manifest["runtime"])))
        storage.write_once(prefix + "preflight.json", _json_bytes(preflight_receipt))
        prior_model = PM.ManagerQuestionPrior(llm=None, fallback=None, model_id=loaded.manifest["runtime"]["model"])
        transport = transport or HttpTransport(endpoint)
        predictions = {pid: [1.0] + [0.0] * 11 for pid in sorted(loaded.inert_ids)}
        raw_answers, fallbacks, call_rows, raw_rows = [], [], [], []
        calls_journal = storage.create_journal(prefix + "calls.jsonl")
        raw_journal = storage.create_journal(prefix + "raw_replies.jsonl")
        for pid in sorted(set(loaded.row_by_pid) - loaded.inert_ids):
            row = loaded.row_by_pid[pid]
            prompt = prior_model.prompt(row)
            try:
                reply = transport.complete(prompt, loaded.manifest["runtime"]["request"],
                                           loaded.manifest["runtime"]["model"])
            except ProtocolStop as exc:
                call_rows.append(_call_journal_row("prediction", pid, None, "protocol", str(exc)))
                calls_journal.append(call_rows[-1])
                raise
            except InfrastructureStop as exc:
                call_rows.append(_call_journal_row("prediction", pid, None, "infrastructure", str(exc)))
                calls_journal.append(call_rows[-1])
                raise
            except A4RunError as exc:
                call_rows.append(_call_journal_row("prediction", pid, None, "protocol", str(exc)))
                calls_journal.append(call_rows[-1])
                raise ProtocolStop(str(exc)) from exc
            except (OSError, ConnectionError, TimeoutError) as exc:
                call_rows.append(_call_journal_row("prediction", pid, None, "infrastructure", str(exc)))
                calls_journal.append(call_rows[-1])
                raise InfrastructureStop("model transport/server failure") from exc
            else:
                raw_rows.append(_raw_reply_row(pid, reply))
                raw_journal.append(raw_rows[-1])
                try:
                    reason, answer = _classify_reply(reply)
                except ProtocolStop as exc:
                    call_rows.append(_call_journal_row("prediction", pid, reply, "protocol", str(exc)))
                    calls_journal.append(call_rows[-1])
                    raise
                if reason is None:
                    try:
                        vector, answer = _typed_vector(reply.content)
                    except (ValueError, KeyError, TypeError):
                        reason, answer = "parse_failed", None
                status = "fallback" if reason else "valid"
                call_rows.append(_call_journal_row("prediction", pid, reply, status, reason))
                calls_journal.append(call_rows[-1])
            if reason:
                try:
                    C.validate_fallback_reason(reason)
                except C.ContractError as exc:
                    raise ProtocolStop(str(exc)) from exc
                vector = _a1_vector(loaded, pid)
                fallbacks.append({"proposal_id": pid, "reason": reason, "call_charged": True})
                raw_answers.append({"proposal_id": pid, "status": "fallback", "reason": reason, "call_charged": True})
            else:
                raw_answers.append({"proposal_id": pid, "status": "valid", "answer": answer, "call_charged": True})
            predictions[pid] = vector
            # The signed pass has exactly one call per non-inert ID.  Use that
            # fixed denominator, not the partial prefix, for the running guard.
            enforce_fallback_limit(len(fallbacks), len(loaded.row_by_pid) - len(loaded.inert_ids))
        raw_answers.sort(key=lambda row: row["proposal_id"])
        raw_data = _jsonl_bytes(raw_answers)
        pred_data = _json_bytes({"schema": F.PRED_SCHEMA, "arm": "A4", "predictions":
                                 {pid: predictions[pid] for pid in sorted(predictions)}})
        storage.write_once(prefix + "raw_answers.jsonl", raw_data)
        storage.write_once(prefix + "uncalibrated_predictions.json", pred_data)
        counts = {"n_predictions": len(predictions), "n_inert": len(loaded.inert_ids),
                  "n_fallback": len(fallbacks), "n_model_calls": len(call_rows), "n_calls": len(call_rows),
                  "n_prompt_tokens": sum(row["prompt_tokens"] or 0 for row in call_rows),
                  "n_completion_tokens": sum(row["completion_tokens"] or 0 for row in call_rows)}
        preseal = _recheck_isolation(runtime=loaded.manifest["runtime"], lease=lease, endpoint=endpoint,
                                     server_pid=server_pid, admission=admission,
                                     command_runner=command_runner, environ=environ)
        preseal = {"schema": PRESEAL_SCHEMA, "pass": True, **preseal, "admission": dict(admission),
                   "checked_utc": now()}
        storage.write_once(prefix + "prediction_preseal.json", _json_bytes(preseal))
        receipt = {"schema": PREDICTION_RECEIPT_SCHEMA, "pass": True, "run_id": run_id, "attempt": attempt,
                   "prior_infrastructure_stop": prior, "process_id": os.getpid() if process_id is None else process_id,
                   "server_pid": server_pid, "inputs_manifest_sha256": loaded.sha256,
                   "code_commit": loaded.manifest["code_commit"], "counts": counts, "fallbacks": fallbacks,
                   "replay_calls": 0, "raw_answers": _pin(prefix + "raw_answers.jsonl", raw_data),
                   "raw_replies": {"path": prefix + "raw_replies.jsonl",
                                   "sha256": _sha(storage.read_bytes(prefix + "raw_replies.jsonl"))},
                   "calls": {"path": prefix + "calls.jsonl",
                             "sha256": _sha(storage.read_bytes(prefix + "calls.jsonl"))},
                   "predictions": _pin(prefix + "uncalibrated_predictions.json", pred_data),
                   "runtime": _pin(prefix + "runtime.json", storage.read_bytes(prefix + "runtime.json")),
                   "preflight": _pin(prefix + "preflight.json", storage.read_bytes(prefix + "preflight.json")),
                   "preseal": _pin(prefix + "prediction_preseal.json", storage.read_bytes(prefix + "prediction_preseal.json")),
                   "sealed_utc": now()}
        storage.write_once(prefix + "prediction_receipt.json", _json_bytes(receipt))
        return receipt
    except A4RunError as exc:
        _write_stop(storage, name, run_id, attempt, exc, now)
        raise
    finally:
        _close(calls_journal)
        _close(raw_journal)


def _journal_rows(storage, path: str, what: str) -> list[dict]:
    rows = _strict_jsonl(storage.read_bytes(path), what)
    seen = set()
    for row in rows:
        pid = row.get("proposal_id")
        if not isinstance(pid, str) or pid in seen:
            raise ProtocolStop(f"{what}: duplicate or malformed proposal id")
        seen.add(pid)
    return rows


def replay(*, storage, loaded: LoadedInputs, run_id: str, attempt: int, lease: Mapping[str, Any],
           endpoint: str, server_pid: int, authorization: str | None, repo_root: str | Path,
           authorization_sha256: str | None = None, authorization_checker=None,
           transport=None, command_runner=None, environ=None, preflight_peak_mib: int | None = None,
           measurement_loader: Callable[[str | Path], bytes] | None = None,
           admission_loader: Callable[[str | Path], bytes] | None = None,
           release_guard=None, now: Callable[[], str] = _utc_now,
           process_id: int | None = None) -> dict:
    """Fresh-process/fresh-server replay of every non-inert PRE-DUP primary-dev ID."""
    auth = _check_authorization(authorization=authorization, repo_root=repo_root, inputs_sha256=loaded.sha256,
                                authorization_sha256=authorization_sha256, checker=authorization_checker)
    _check_runtime_authorization(auth, loaded.manifest["runtime"], loaded=loaded, run_id=run_id, lease=lease)
    _require_pre_release(release_guard)
    name, _ = _attempt_paths(attempt)
    prior = _prior_infrastructure_stop(storage, attempt, run_id)
    if not storage.exists(name):
        raise ProtocolStop("prediction attempt does not exist")
    prefix = name + "/"
    prediction = _read_json(storage, prefix + "prediction_receipt.json", "prediction receipt")
    if prediction.get("pass") is not True or prediction.get("run_id") != run_id or prediction.get("attempt") != attempt or \
            prediction.get("inputs_manifest_sha256") != loaded.sha256:
        raise ProtocolStop("prediction receipt does not bind this replay")
    if any(storage.exists(prefix + file) for file in ("replay_calls.jsonl", "replay_raw_replies.jsonl",
                                                       "replay_preflight.json", "replay_receipt.json", "STOP.json")):
        raise ProtocolStop("replay outputs already exist; replay is write-once")
    prediction_files = {
        key: _verify_pinned(storage, prediction.get(key), f"prediction {key}",
                            expected_path=prefix + filename)
        for key, filename in (("raw_answers", "raw_answers.jsonl"), ("raw_replies", "raw_replies.jsonl"),
                              ("calls", "calls.jsonl"), ("predictions", "uncalibrated_predictions.json"),
                              ("runtime", "runtime.json"), ("preflight", "preflight.json"),
                              ("preseal", "prediction_preseal.json"))
    }
    prediction_preflight = _strict_json(prediction_files["preflight"], "prediction preflight")
    prediction_preseal = _strict_json(prediction_files["preseal"], "prediction preseal")
    runner_pid = os.getpid() if process_id is None else process_id
    if runner_pid == prediction.get("process_id"):
        raise ProtocolStop("replay must run in a fresh process")
    if server_pid == prediction.get("server_pid"):
        raise ProtocolStop("replay requires a restarted llama-server process")
    admission = _load_admission(runtime=loaded.manifest["runtime"], lease=lease,
                                preflight_peak_mib=preflight_peak_mib,
                                measurement_loader=measurement_loader, admission_loader=admission_loader)
    try:
        if C.utc_datetime(admission["checked_utc"]) < C.utc_datetime(prediction_preseal.get("checked_utc")):
            raise ProtocolStop("replay admission predates the prediction pre-seal check")
    except C.ContractError as exc:
        raise ProtocolStop(str(exc)) from exc
    if admission == prediction_preflight.get("admission"):
        raise ProtocolStop("replay requires a distinct pre-load admission receipt")
    preflight_receipt = preflight(runtime=loaded.manifest["runtime"], lease=lease, admission=admission,
                                  endpoint=endpoint, server_pid=server_pid, transport=transport,
                                  command_runner=command_runner, environ=environ, now=now)
    calls_journal = raw_journal = None
    try:
        storage.write_once(prefix + "replay_preflight.json", _json_bytes(preflight_receipt))
        prior_model = PM.ManagerQuestionPrior(llm=None, fallback=None, model_id=loaded.manifest["runtime"]["model"])
        transport = transport or HttpTransport(endpoint)
        raw_pred = {row["proposal_id"]: row for row in _strict_jsonl(prediction_files["raw_replies"],
                                                                    "prediction raw replies")}
        answers = {row["proposal_id"]: row for row in _strict_jsonl(prediction_files["raw_answers"],
                                                                   "prediction raw answers")}
        uncalibrated = _strict_json(prediction_files["predictions"], "uncalibrated predictions")
        if set(raw_pred) != set(loaded.row_by_pid) - loaded.inert_ids or \
                set(answers) != set(raw_pred) or set(uncalibrated.get("predictions", {})) != set(loaded.row_by_pid):
            raise ProtocolStop("prediction journals do not cover the exact roster")
        calls_journal = storage.create_journal(prefix + "replay_calls.jsonl")
        raw_journal = storage.create_journal(prefix + "replay_raw_replies.jsonl")
        mismatches, max_diff, n_calls = [], 0.0, 0
        for pid in sorted(loaded.primary_dev_non_inert):
            n_calls += 1
            try:
                reply = transport.complete(prior_model.prompt(loaded.row_by_pid[pid]),
                                           loaded.manifest["runtime"]["request"], loaded.manifest["runtime"]["model"])
            except ProtocolStop as exc:
                calls_journal.append(_call_journal_row("replay", pid, None, "protocol", str(exc)))
                raise
            except InfrastructureStop as exc:
                calls_journal.append(_call_journal_row("replay", pid, None, "infrastructure", str(exc)))
                raise
            except A4RunError as exc:
                calls_journal.append(_call_journal_row("replay", pid, None, "protocol", str(exc)))
                raise ProtocolStop(str(exc)) from exc
            except (OSError, ConnectionError, TimeoutError) as exc:
                calls_journal.append(_call_journal_row("replay", pid, None, "infrastructure", str(exc)))
                raise InfrastructureStop("model transport/server failure") from exc
            calls_journal.append(_call_journal_row("replay", pid, reply, "received", None))
            raw_journal.append(_raw_reply_row(pid, reply))
            old = raw_pred[pid]
            raw_equal = reply.content == old.get("content") and reply.finish_reason == old.get("finish_reason") and \
                reply.reasoning_content == (old.get("reasoning_content") or "")
            if not raw_equal:
                mismatches.append({"proposal_id": pid, "reason": "raw_reply"})
            if answers[pid]["status"] == "fallback":
                vector = _a1_vector(loaded, pid)
            else:
                try:
                    vector, _ = _typed_vector(reply.content)
                except (ValueError, KeyError, TypeError):
                    vector = None
                    mismatches.append({"proposal_id": pid, "reason": "replay_parse"})
            if vector is not None:
                diff = max(abs(float(a) - float(b)) for a, b in
                           zip(vector, uncalibrated["predictions"][pid]))
                max_diff = max(max_diff, diff)
                if diff > REPLAY_TOLERANCE:
                    mismatches.append({"proposal_id": pid, "reason": "vector_tolerance"})
        if mismatches:
            raise ProtocolStop(f"replay mismatch (no retry): {mismatches[0]['reason']} {mismatches[0]['proposal_id']}")
        preseal = _recheck_isolation(runtime=loaded.manifest["runtime"], lease=lease, endpoint=endpoint,
                                     server_pid=server_pid, admission=admission,
                                     command_runner=command_runner, environ=environ)
        preseal = {"schema": PRESEAL_SCHEMA, "pass": True, **preseal, "admission": dict(admission),
                   "checked_utc": now()}
        storage.write_once(prefix + "replay_preseal.json", _json_bytes(preseal))
        receipt = {"schema": REPLAY_RECEIPT_SCHEMA, "pass": True, "run_id": run_id, "attempt": attempt,
                   "prior_infrastructure_stop": prior, "process_id": runner_pid, "prediction_process_id":
                   prediction.get("process_id"), "server_pid": server_pid, "prediction_server_pid":
                   prediction.get("server_pid"), "fresh_process": True, "server_restarted": True,
                   "inputs_manifest_sha256": loaded.sha256, "n_calls": n_calls, "n_mismatches": 0,
                   "prediction_receipt": _pin(prefix + "prediction_receipt.json",
                                              storage.read_bytes(prefix + "prediction_receipt.json")),
                   "raw_replies_identical": True, "max_abs_bin_probability_difference": max_diff,
                   "tolerance": REPLAY_TOLERANCE,
                   "comparison": "raw replies are identical; uncalibrated dev vectors agree within tolerance and final vectors are identical",
                   "calls": {"path": prefix + "replay_calls.jsonl",
                             "sha256": _sha(storage.read_bytes(prefix + "replay_calls.jsonl"))},
                   "raw_replies": {"path": prefix + "replay_raw_replies.jsonl",
                                   "sha256": _sha(storage.read_bytes(prefix + "replay_raw_replies.jsonl"))},
                   "preflight": _pin(prefix + "replay_preflight.json", storage.read_bytes(prefix + "replay_preflight.json")),
                   "preseal": _pin(prefix + "replay_preseal.json", storage.read_bytes(prefix + "replay_preseal.json")),
                   "sealed_utc": now()}
        storage.write_once(prefix + "replay_receipt.json", _json_bytes(receipt))
        return receipt
    except A4RunError as exc:
        _write_stop(storage, name, run_id, attempt, exc, now)
        raise
    finally:
        _close(calls_journal)
        _close(raw_journal)


def _calibration_population(loaded: LoadedInputs, fallback_ids: set[str]) -> tuple[set[str], set[str], dict]:
    if not fallback_ids <= set(loaded.row_by_pid) - loaded.inert_ids:
        raise ProtocolStop("fallback IDs are outside the non-inert roster")
    fit_ids = loaded.potential_ids - fallback_ids
    positive_ids = loaded.positive_ids - fallback_ids
    fallback_excluded = len(loaded.potential_ids & fallback_ids)
    fallback_positive_excluded = len(loaded.positive_ids & fallback_ids)
    if len(fit_ids) < 2 or len(positive_ids) < 2:
        raise ProtocolStop("fewer than two actual calibration rows for an isotonic map")
    summary = {"target": F.CALIBRATION_TARGET, "weights": {"p_no_effect": "1", "p_positive": "1-soft[0]"},
               "near_zero_weight_threshold": F.NEAR_ZERO_WEIGHT, "n_rows": len(fit_ids),
               "positive_n_rows": len(positive_ids),
               "near_zero_skipped": loaded.manifest["calibration"]["n_rows"] -
                                     loaded.manifest["calibration"]["n_positive_rows"],
               "fallback_excluded": fallback_excluded, "fallback_positive_excluded": fallback_positive_excluded,
               "fit_ids_sha256": _ids_sha(fit_ids), "positive_fit_ids_sha256": _ids_sha(positive_ids)}
    return fit_ids, positive_ids, summary


def _score_impl(*, storage, loaded: LoadedInputs, run_id: str, attempt: int, release_root: str | Path | None = None,
          authorization: str | None, repo_root: str | Path, authorization_sha256: str | None = None,
          authorization_checker=None, label_loader: Callable | None = None, release_guard=None, isotonic_factory=None,
          preselect_scorer=None, base_rate_builder=None, now: Callable[[], str] = _utc_now) -> dict:
    """Receipted train/dev PRE-SELECT, then weighted isotonic fit, final predictions and completion."""
    auth = _check_authorization(authorization=authorization, repo_root=repo_root, inputs_sha256=loaded.sha256,
                                authorization_sha256=authorization_sha256, checker=authorization_checker)
    _check_runtime_authorization(auth, loaded.manifest["runtime"], loaded=loaded, run_id=run_id)
    _require_pre_release(release_guard)
    name, second = _attempt_paths(attempt)
    prior = _prior_infrastructure_stop(storage, attempt, run_id)
    prefix = name + "/"
    output_names = ("preselect.json", "calibration.json", "predictions.json", "completion_receipt.json")
    if any(storage.exists(prefix + file) for file in output_names):
        raise ProtocolStop("score outputs already exist; scoring is write-once")
    prediction = _read_json(storage, prefix + "prediction_receipt.json", "prediction receipt")
    replay_receipt = _read_json(storage, prefix + "replay_receipt.json", "replay receipt")
    prediction_receipt_data = _verify_pinned(storage, replay_receipt.get("prediction_receipt"),
                                             "replay prediction receipt",
                                             expected_path=prefix + "prediction_receipt.json")
    if _strict_json(prediction_receipt_data, "prediction receipt") != prediction:
        raise ProtocolStop("replay binds a different prediction receipt")
    prediction_files = {
        key: _verify_pinned(storage, prediction.get(key), f"prediction {key}",
                            expected_path=prefix + filename)
        for key, filename in (("raw_answers", "raw_answers.jsonl"), ("raw_replies", "raw_replies.jsonl"),
                              ("calls", "calls.jsonl"), ("predictions", "uncalibrated_predictions.json"),
                              ("runtime", "runtime.json"), ("preflight", "preflight.json"),
                              ("preseal", "prediction_preseal.json"))
    }
    replay_files = {
        key: _verify_pinned(storage, replay_receipt.get(key), f"replay {key}",
                            expected_path=prefix + filename)
        for key, filename in (("calls", "replay_calls.jsonl"), ("raw_replies", "replay_raw_replies.jsonl"),
                              ("preflight", "replay_preflight.json"), ("preseal", "replay_preseal.json"))
    }
    signed_measurement = {"path": auth["fields"].get("preflight_measurement_path"),
                          "sha256": auth["fields"].get("preflight_measurement_sha256")}
    for host_file, raw in (("preflight.json", prediction_files["preflight"]),
                           ("replay_preflight.json", replay_files["preflight"])):
        host = _strict_json(raw, host_file)
        if not isinstance(host, Mapping) or not isinstance(host.get("admission"), Mapping) or \
                host["admission"].get("preflight_measurement") != signed_measurement:
            raise ProtocolStop(f"{host_file} differs from the signed preflight measurement")
    if prediction.get("pass") is not True or replay_receipt.get("pass") is not True or \
            prediction.get("run_id") != run_id or replay_receipt.get("run_id") != run_id or \
            prediction.get("attempt") != attempt or replay_receipt.get("attempt") != attempt or \
            prediction.get("inputs_manifest_sha256") != loaded.sha256 or \
            replay_receipt.get("inputs_manifest_sha256") != loaded.sha256 or \
            replay_receipt.get("fresh_process") is not True or replay_receipt.get("server_restarted") is not True:
        raise ProtocolStop("score requires a passing fresh-process/fresh-server replay for this attempt")
    answers = {row["proposal_id"]: row for row in _strict_jsonl(prediction_files["raw_answers"], "raw answers")}
    if set(answers) != set(loaded.row_by_pid) - loaded.inert_ids:
        raise ProtocolStop("raw answers do not cover exactly the non-inert roster")
    fallback_ids = {pid for pid, row in answers.items() if row.get("status") == "fallback"}
    valid_ids = set(answers) - fallback_ids
    if any(row.get("status") not in ("valid", "fallback") for row in answers.values()) or \
            any(row.get("call_charged") is not True or not isinstance(row.get("answer"), dict) or
                set(row["answer"]) != {"p_no_effect", "p_positive", "size"}
                for row in answers.values() if row.get("status") == "valid") or \
            any(row.get("call_charged") is not True or row.get("reason") not in FALLBACK_REASONS
                for row in answers.values() if row.get("status") == "fallback"):
        raise ProtocolStop("raw-answer journal has malformed, uncharged or unsigned fallback rows")
    enforce_fallback_limit(len(fallback_ids), prediction["counts"]["n_model_calls"])

    from r1.c3 import arms_freeze as AF
    training = {}
    for source in ("sweep2", "g5"):
        pin = loaded.manifest["calibration"]["receipts"][source]
        if label_loader is None:
            if release_root is None:
                raise ProtocolStop("release-root or an injected train/dev label loader is required")
            labels, receipt = AF.load_traindev(release_root, source, receipt_sha256=pin["sha256"])
        else:
            labels, receipt = label_loader(release_root, source, pin["sha256"])
        _validate_receipt(receipt, source, loaded.primary)
        try:
            training[source] = AF.training_rows(source, loaded.rows_by_source[source], labels,
                                                assign=loaded.assignments,
                                                t1=_t1_context(loaded.primary, loaded.g5_tail_laws)
                                                if source == "g5" else None)
        except AF.ArmsFreezeError as exc:
            raise ProtocolStop(str(exc)) from exc
    trows = [row for source in ("sweep2", "g5") for row in training[source]]
    by_pid = {row["proposal_id"]: row for row in trows}
    rederived_potential = {pid for pid in loaded.primary_dev_non_inert
                           if pid in by_pid and by_pid[pid]["soft"] is not None}
    rederived_positive = {pid for pid in rederived_potential
                          if 1.0 - float(by_pid[pid]["soft"][0]) >= F.NEAR_ZERO_WEIGHT}
    rederived_excluded = loaded.primary_dev_non_inert - rederived_potential
    signed_cal = loaded.manifest["calibration"]
    if rederived_potential != loaded.potential_ids or rederived_positive != loaded.positive_ids or \
            rederived_excluded != loaded.excluded_ids or \
            signed_cal["ids_sha256"] != _ids_sha(rederived_potential) or \
            signed_cal["positive_ids_sha256"] != _ids_sha(rederived_positive) or \
            signed_cal["excluded_ids_sha256"] != _ids_sha(rederived_excluded) or \
            signed_cal["n_rows"] != len(rederived_potential) or \
            signed_cal["n_positive_rows"] != len(rederived_positive):
        raise ProtocolStop("receipted soft labels do not rederive the signed potential/positive/excluded populations")
    fit_ids, positive_ids, cal_summary = _calibration_population(loaded, fallback_ids)
    if not fit_ids <= valid_ids:
        raise ProtocolStop("potential calibration support includes a row without a valid raw answer")
    bases = (base_rate_builder or AF.base_rates)(trows)
    uncalibrated = _strict_json(prediction_files["predictions"], "uncalibrated predictions")["predictions"]
    dev_rows = [row for row in trows if row["proposal_id"] in loaded.primary_dev and
                row["soft"] is not None and row["source"] in ("sweep2", "g5") and row["split"] == "dev"]
    if not dev_rows:
        raise ProtocolStop("PRE-SELECT has no labelled primary-dev row")

    def predict_uncalibrated(rows):
        return np.asarray([uncalibrated[row["proposal_id"]] for row in rows], float)

    detail = (preselect_scorer or AF.preselect_score)(predict_uncalibrated, dev_rows, bases)
    if not isinstance(detail, Mapping):
        raise ProtocolStop("PRE-SELECT did not return a detail object")
    from r1.c3.p3_split import T0_NODES
    expected_nodes = set(T0_NODES) | set(loaded.manifest["t1_nodes"])
    per_node, left_out = detail.get("per_node"), detail.get("left_out")
    if isinstance(left_out, dict):
        left_out = dict(left_out)
        present = set(per_node) if isinstance(per_node, dict) else set()
        for node in expected_nodes - present - set(left_out):
            left_out[node] = "no labelled dev row"
    preselect = {"schema": PRESELECT_SCHEMA, "choice": "A4", "dev_values": {"A4": detail.get("score")},
                 "per_node": per_node, "left_out": left_out}
    try:
        preselect = C.validate_preselect(preselect, expected_nodes=expected_nodes)
    except C.ContractError as exc:
        raise ProtocolStop(str(exc)) from exc
    preselect_data = _json_bytes(preselect)
    storage.write_once(prefix + "preselect.json", preselect_data)  # deliberately before isotonic fit

    raw = {"p_no_effect": [], "p_positive": []}
    target = {"p_no_effect": [], "p_positive": []}
    weights = {"p_no_effect": [], "p_positive": []}
    for pid in sorted(fit_ids):
        answer = answers[pid]["answer"]
        soft = np.asarray(by_pid[pid]["soft"], float)
        raw["p_no_effect"].append(float(answer["p_no_effect"]))
        target["p_no_effect"].append(float(soft[0]))
        weights["p_no_effect"].append(1.0)
    for pid in sorted(positive_ids):
        answer = answers[pid]["answer"]
        soft = np.asarray(by_pid[pid]["soft"], float)
        weight = 1.0 - float(soft[0])
        raw["p_positive"].append(float(answer["p_positive"]))
        target["p_positive"].append(float((soft[7:12].sum() + 0.5 * soft[6]) / weight))
        weights["p_positive"].append(weight)
    calibration = (isotonic_factory or PM.IsotonicMap)()
    calibration.fit(raw, target, weights)
    if not isinstance(getattr(calibration, "maps", None), Mapping) or \
            set(calibration.maps) != {"p_no_effect", "p_positive"}:
        raise ProtocolStop("isotonic fit did not produce both maps")
    artifact = {"schema": F.CALIBRATION_SCHEMA, **cal_summary,
                "maps": {key: [list(x) for x in values] for key, values in calibration.maps.items()}}
    calibration_data = _json_bytes(artifact)
    final = {}
    for pid in sorted(loaded.row_by_pid):
        if pid in loaded.inert_ids:
            vector = [1.0] + [0.0] * 11
        elif pid in fallback_ids:
            vector = _a1_vector(loaded, pid)
        else:
            answer = answers[pid]["answer"]
            p0 = float(calibration("p_no_effect", float(answer["p_no_effect"])))
            pp = float(calibration("p_positive", float(answer["p_positive"])))
            if not (math.isfinite(p0) and math.isfinite(pp) and 0 <= p0 <= 1 and 0 <= pp <= 1):
                raise ProtocolStop("calibrated typed answer is outside [0,1]")
            vector = [float(x) for x in PM.typed_to_bins(p0, pp, answer["size"])]
        if len(vector) != 12 or any(not math.isfinite(x) or x < 0 for x in vector) or \
                not math.isclose(sum(vector), 1.0, abs_tol=1e-12):
            raise ProtocolStop(f"{pid}: final prediction is not a finite 12-bin probability vector")
        final[pid] = vector
    predictions_data = _json_bytes({"schema": F.PRED_SCHEMA, "arm": "A4", "predictions": final})
    storage.write_once(prefix + "calibration.json", calibration_data)
    storage.write_once(prefix + "predictions.json", predictions_data)

    _require_pre_release(release_guard)  # release-state recheck immediately before sealing
    counts = dict(prediction["counts"])
    if set(counts) != COUNT_KEYS or counts["n_predictions"] != len(final) or \
            counts["n_inert"] != len(loaded.inert_ids) or counts["n_fallback"] != len(fallback_ids) or \
            counts["n_model_calls"] != len(final) - len(loaded.inert_ids) or counts["n_calls"] != counts["n_model_calls"]:
        raise ProtocolStop("prediction counts do not match the final roster")
    receipt = {"schema": F.COMPLETION_SCHEMA, "pass": True, "run_id": run_id, "attempt": attempt,
               "prior_infrastructure_stop": prior, "code_commit": loaded.manifest["code_commit"],
               "inputs_manifest_sha256": loaded.sha256, "primary_record_sha256": F.PRIMARY_RECORD_SHA256,
               "counts": counts, "calibration": cal_summary,
               "preselect": {"choice": "A4", "dev_values": preselect["dev_values"]},
               "preselect_detail": {"per_node": preselect["per_node"], "left_out": preselect["left_out"]},
               "fallbacks": prediction["fallbacks"], "raw_answers": prediction["raw_answers"],
               "prediction_receipt": _pin(prefix + "prediction_receipt.json",
                                           storage.read_bytes(prefix + "prediction_receipt.json")),
               "replay_receipt": _pin(prefix + "replay_receipt.json",
                                      storage.read_bytes(prefix + "replay_receipt.json")),
               "call_journal": prediction["calls"], "prior_stop": _prior_stop_pin(storage, attempt, run_id),
               "traindev_label_values_read": True, "test_label_values_read": False,
               "evaluation_values_read": False, "test_release_present": False,
               "evaluation_release_present": False, "sealed_utc": now()}
    if set(receipt) != F.COMPLETION_KEYS or set(receipt["calibration"]) != COMPLETION_CAL_KEYS:
        raise ProtocolStop("internal completion schema differs from a4_freeze.COMPLETION_KEYS")
    storage.write_once(prefix + "completion_receipt.json", _json_bytes(receipt))
    return receipt


def score(*, storage, loaded: LoadedInputs, run_id: str, attempt: int, release_root: str | Path | None = None,
          authorization: str | None, repo_root: str | Path, authorization_sha256: str | None = None,
          authorization_checker=None, label_loader: Callable | None = None, release_guard=None, isotonic_factory=None,
          preselect_scorer=None, base_rate_builder=None, now: Callable[[], str] = _utc_now) -> dict:
    """Score with STOP preservation; completion is the final write-once artifact."""
    try:
        return _score_impl(storage=storage, loaded=loaded, run_id=run_id, attempt=attempt,
                           release_root=release_root, authorization=authorization, repo_root=repo_root,
                           authorization_sha256=authorization_sha256, authorization_checker=authorization_checker,
                           label_loader=label_loader, release_guard=release_guard,
                           isotonic_factory=isotonic_factory, preselect_scorer=preselect_scorer,
                           base_rate_builder=base_rate_builder, now=now)
    except A4RunError as exc:
        if not storage.exists(f"attempt-{attempt:02d}/completion_receipt.json"):
            _write_stop(storage, f"attempt-{attempt:02d}", run_id, attempt, exc, now)
        raise


def _read_runtime(path: str | Path) -> dict:
    return _validate_runtime(_strict_json(_read_external(path), "runtime manifest"))


def _read_lease(path: str | Path) -> dict:
    lease = _strict_json(_read_external(path), "lease")
    if not isinstance(lease, dict):
        raise ProtocolStop("lease must be a JSON object")
    return lease


def _receipt_specs(values: Sequence[str] | None) -> dict[str, str]:
    out = {}
    for value in values or []:
        if "=" not in value:
            raise ProtocolStop("--receipt must be SOURCE=PATH")
        source, path = value.split("=", 1)
        if source not in ("sweep2", "g5") or source in out or not path:
            raise ProtocolStop("--receipt must name sweep2 and g5 exactly once")
        out[source] = path
    if set(out) != {"sweep2", "g5"}:
        raise ProtocolStop("--receipt sweep2=PATH and --receipt g5=PATH are required")
    return out


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="A4 signed-input batch runner, replay and dev scorer")
    sub = ap.add_subparsers(dest="cmd", required=True)

    b = sub.add_parser("build-inputs", help="build the immutable 6,658-ID input bundle and manifest")
    b.add_argument("--artifact-root", required=True)
    b.add_argument("--repo-root", default=str(_execution_root()))
    b.add_argument("--sweep2-table", required=True)
    b.add_argument("--g5-table", required=True)
    b.add_argument("--sweep1-repeat-keys", required=True)
    b.add_argument("--receipt", action="append", required=True, help="sweep2=PATH or g5=PATH")
    b.add_argument("--release-root", required=True)
    b.add_argument("--runtime", required=True)
    b.add_argument("--code-commit", required=True)
    b.add_argument("--code-review-commit", required=True)
    b.add_argument("--roster-sha256", required=True)

    m = sub.add_parser("measure", help="measure peak server RSS over load and fixed synthetic capped prompts")
    m.add_argument("--runtime", required=True)
    m.add_argument("--lease", required=True)
    m.add_argument("--endpoint", required=True)
    m.add_argument("--server-pid", required=True, type=int)

    a = sub.add_parser("admit", help="pre-load Ada admission; print the receipt before starting llama-server")
    a.add_argument("--runtime", required=True)
    a.add_argument("--lease", required=True)
    a.add_argument("--preflight-peak-mib", required=True, type=int)

    p = sub.add_parser("preflight", help="post-load metadata-only lease/PID/endpoint/props check")
    p.add_argument("--runtime", required=True)
    p.add_argument("--lease", required=True)
    p.add_argument("--admission", required=True)
    p.add_argument("--endpoint", required=True)
    p.add_argument("--server-pid", required=True, type=int)
    p.add_argument("--preflight-peak-mib", required=True, type=int)

    for name in ("predict", "replay"):
        q = sub.add_parser(name, help=name + " one write-once attempt")
        q.add_argument("--run-root", required=True)
        q.add_argument("--repo-root", required=True)
        q.add_argument("--attempt", required=True, type=int, choices=(1, 2))
        q.add_argument("--inputs-sha256", required=True)
        q.add_argument("--run-id", required=True)
        q.add_argument("--authorization", required=True)
        q.add_argument("--authorization-sha256")
        q.add_argument("--lease", required=True)
        q.add_argument("--endpoint", required=True)
        q.add_argument("--server-pid", required=True, type=int)
        q.add_argument("--preflight-peak-mib", required=True, type=int)

    s = sub.add_parser("score", help="receipted train/dev PRE-SELECT, isotonic fit and completion")
    s.add_argument("--run-root", required=True)
    s.add_argument("--repo-root", required=True)
    s.add_argument("--attempt", required=True, type=int, choices=(1, 2))
    s.add_argument("--inputs-sha256", required=True)
    s.add_argument("--run-id", required=True)
    s.add_argument("--authorization", required=True)
    s.add_argument("--authorization-sha256")
    s.add_argument("--release-root", required=True)

    args = ap.parse_args(argv)
    try:
        if args.cmd == "build-inputs":
            receipt_paths = _receipt_specs(args.receipt)
            result = build_inputs(artifact_root=args.artifact_root, root=args.repo_root,
                                  runtime=_read_runtime(args.runtime), code_commit=args.code_commit,
                                  code_review_commit=args.code_review_commit,
                                  table_paths={"sweep2": args.sweep2_table, "g5": args.g5_table},
                                  sweep1_path=args.sweep1_repeat_keys, receipt_paths=receipt_paths,
                                  release_root=args.release_root, expected_roster_sha256=args.roster_sha256,
                                  release_guard=lambda: F.test_release_rows(Path(args.repo_root)))
            print(json.dumps(result, indent=1, sort_keys=True))
            return 0
        if args.cmd == "measure":
            result = measure(runtime=_read_runtime(args.runtime), lease=_read_lease(args.lease),
                             endpoint=args.endpoint, server_pid=args.server_pid)
            print(json.dumps(result, indent=1, sort_keys=True))
            return 0
        if args.cmd == "admit":
            result = admit(runtime=_read_runtime(args.runtime), lease=_read_lease(args.lease),
                           preflight_peak_mib=args.preflight_peak_mib)
            print(json.dumps(result, indent=1, sort_keys=True))
            return 0
        if args.cmd == "preflight":
            runtime, lease = _read_runtime(args.runtime), _read_lease(args.lease)
            admission_raw = _read_external(args.admission)
            admission_pin = _measurement_pin(lease, "admission")
            if admission_pin["path"] != args.admission or _sha(admission_raw) != admission_pin["sha256"]:
                raise ProtocolStop("--admission differs from the lease admission pin")
            admission = _load_admission(runtime=runtime, lease=lease,
                                        preflight_peak_mib=args.preflight_peak_mib)
            result = preflight(runtime=runtime, lease=lease, admission=admission,
                               endpoint=args.endpoint, server_pid=args.server_pid)
            print(json.dumps(result, indent=1, sort_keys=True))
            return 0
        storage = LocalStorage(args.run_root)
        loaded = load_authorized_inputs(storage=storage, expected_sha256=args.inputs_sha256,
                                        repo_root=args.repo_root, authorization=args.authorization,
                                        authorization_sha256=args.authorization_sha256)
        auth_kwargs = dict(authorization=args.authorization, repo_root=args.repo_root,
                           authorization_sha256=args.authorization_sha256)
        if args.cmd in ("predict", "replay"):
            kwargs = dict(storage=storage, loaded=loaded, run_id=args.run_id, attempt=args.attempt,
                          lease=_read_lease(args.lease), endpoint=args.endpoint, server_pid=args.server_pid,
                          preflight_peak_mib=args.preflight_peak_mib,
                          release_guard=lambda: F.test_release_rows(Path(args.repo_root)), **auth_kwargs)
            result = predict(**kwargs) if args.cmd == "predict" else replay(**kwargs)
        else:
            result = score(storage=storage, loaded=loaded, run_id=args.run_id, attempt=args.attempt,
                           release_root=args.release_root,
                           release_guard=lambda: F.test_release_rows(Path(args.repo_root)), **auth_kwargs)
        print(json.dumps(result, indent=1, sort_keys=True))
        return 0
    except A4RunError as exc:
        print(json.dumps({"schema": STOP_SCHEMA, "pass": False, "kind":
                          "infrastructure" if isinstance(exc, InfrastructureStop) else "protocol",
                          "reason": str(exc)}, sort_keys=True), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
