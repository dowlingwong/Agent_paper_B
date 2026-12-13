"""Capture preregistration §4 step 6 and export the A§4.2 point utilities for D.3 §7.5(e).

After the test release, the step-5 operator passes release roots, receipt pins, proposal table directories
and frozen prediction paths to
``stage_inputs``. The v2 build receipt records T0 P3 v1 / T1 P3 v2, all three receipts and both
prediction hashes. Publish it and the three named inputs. From that published state use
``capture RUN`` once for each of
``primary``, ``dup_secondary`` and ``wdbc_sensitivity``. Archive each capture and its manifest
on main before calling ``utility``. A recorded statistical STOP is a valid step-6 capture.
"""

from __future__ import annotations

import argparse
from contextlib import redirect_stdout
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys

from r1.c3 import analysis_guard, arms_freeze, gate, gate_input_builder, p3_split, release
from r1.c3.d3_analysis import NODES, OFFLINE_ONLINE_ARMS
from r1.c3.d3_constants import load_noise
from r1.c3.release import _sha
from r1.harness import REPO


CAPTURE_ROOT = Path("results/r1/evidence/d8_gate_step6")
STAGING_ROOT = Path("results/r1/evidence/d8_gate_step5")
UTILITY_PATH = Path("results/r1/evidence/d3_offline_online_utility/gate_utility.json")
UTILITY_KEY = "per_node_utility"
RUNS = ("primary", "dup_secondary", "wdbc_sensitivity")
INPUT_NAME = "input.json"
REPORT_NAME = "gate_report.json"
STOP_NAME = "statistical_stop.txt"
MANIFEST_NAME = "SHA256SUMS"
BUILD_RECEIPT = "build.json"
BUILD_SCHEMA = "r1_d8_step5_gate_inputs/v2"
BUILD_PINS = ("arms_frozen_sha256", "prereg_sha256", "gate_sha256", "builder_sha256")
SPLIT_PINS = {"T0": p3_split.P3_SPLIT_SHA256, "T1": p3_split.P3_SPLIT_V2_SHA256}
RECEIPT_PINS = {
    "sweep1": {"path": "docs/r1/reports/release_20261212/RECEIPT_sweep1_test.json",
               "sha256": "5cdc19898aef648ca741ab8d0490cdeb707b5d40a8f341868481a11705c26248"},
    "sweep2": {"path": "docs/r1/reports/release_20261212/RECEIPT_sweep2_test.json",
               "sha256": "ac08fce035839c5d7a42e3798db76e8559f388cd44c119824d9c5adf0ed956be"},
    "g5": {"path": "docs/r1/reports/release_20261212/RECEIPT_g5_test.json",
           "sha256": "18f2fb908b5de321a246ab29dda3b34bd1f78c394b90bb514ba702a6df022465"},
}
PREDICTION_PINS = {
    "A3": "ba72b524af72835f7c1014b35c8ab0101959717ae59d24c2a1857b000258e14b",
    "A5": "662991fa1ee027a20b268f5e0527b510e957417ab22d033645f268caa6bad701",
}
REPORT_FIELDS = {
    "schema", "gate_version", "verdict", "first_ranked_arm", "arms", "nodes", "excluded_from_iqm",
    "ineligible_nodes", "below_test_floor", "off_design_size", "off_split", "t1_suites_without_labelled_node",
    "node_counts", "tier_descriptive", "protocol",
}


def _json(data: bytes) -> dict:
    def finite_float(raw: str) -> float:
        value = float(raw)
        if not math.isfinite(value):
            gate._no_constant(raw)
        return value

    return json.loads(data.decode("utf-8"), object_pairs_hook=gate._no_duplicate_keys,
                      parse_constant=gate._no_constant, parse_float=finite_float)


def _encode(obj: dict) -> bytes:
    return (json.dumps(obj, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")


def _manifest(files: dict[str, bytes]) -> bytes:
    return "".join(f"{_sha(data)}  {name}\n" for name, data in sorted(files.items())).encode("ascii")


def _path(relative: Path) -> Path:
    path = REPO / relative
    analysis_guard.refuse_sealed(path)
    if path.resolve() != REPO.resolve() / relative or path.is_symlink():
        raise ValueError(f"{relative}: a symlink redirects the declared path")
    return path


def _fetch_origin() -> None:
    release._git("fetch", "origin")


def _metadata_path(path: Path) -> Path:
    analysis_guard.refuse_sealed(path)
    if path.resolve() != path.absolute() or path.is_symlink():
        raise ValueError(f"{path.name}: redirected metadata path")
    return path


def _verify_receipts(receipt_pins: dict, release_roots: dict) -> dict:
    """Bind each host test receipt to its release root, signed pin and committed copy."""
    if not isinstance(receipt_pins, dict) or set(receipt_pins) != set(RECEIPT_PINS):
        raise ValueError("receipt pins must name exactly sweep1, sweep2 and g5")
    if not isinstance(release_roots, dict) or set(release_roots) != set(RECEIPT_PINS):
        raise ValueError("release roots must name exactly sweep1, sweep2 and g5")
    verified = {}
    for source, expected in RECEIPT_PINS.items():
        supplied = receipt_pins[source]
        if (not isinstance(supplied, dict) or set(supplied) != {"path", "sha256"}
                or supplied["sha256"] != expected["sha256"]):
            raise ValueError(f"{source}: test receipt pin differs from the execution plan")
        host = Path(supplied["path"])
        root = Path(release_roots[source])
        if not host.is_absolute() or not root.is_absolute():
            raise ValueError(f"{source}: host receipt and release root must be absolute paths")
        if host.resolve().is_relative_to(REPO.resolve()):
            raise ValueError(f"{source}: committed receipt copy cannot serve as the host receipt")
        expected_host = root / source / "test" / "RECEIPT.json"
        if host.resolve() != expected_host.resolve():
            raise ValueError(f"{source}: host receipt path must be {expected_host}")
        raw = _metadata_path(host).read_bytes()
        if _sha(raw) != expected["sha256"]:
            raise ValueError(f"{source}: test RECEIPT.json differs from the plan pin")
        receipt = _json(raw)
        if receipt.get("source") != source or receipt.get("stage") != "test":
            raise ValueError(f"{source}: test receipt source/stage mismatch")
        committed = release._committed(expected["path"])
        if committed != raw or _sha(committed) != expected["sha256"]:
            raise ValueError(f"{source}: committed test receipt differs from the staged receipt")
        verified[source] = {"path": expected["path"], "sha256": expected["sha256"]}
    return verified


def _prediction_files(prediction_files: dict) -> tuple[dict, dict]:
    if not isinstance(prediction_files, dict) or set(prediction_files) != set(PREDICTION_PINS):
        raise ValueError("prediction files must name exactly A3 and A5")
    predictions, hashes = {}, {}
    for arm, expected in PREDICTION_PINS.items():
        path = _metadata_path(Path(prediction_files[arm]))
        if path.name not in ("predictions.json", f"{arm}-predictions.json"):
            raise ValueError(f"{arm}: unexpected prediction filename")
        raw = path.read_bytes()
        if _sha(raw) != expected:
            raise ValueError(f"{arm}: prediction file differs from the frozen pin")
        obj = _json(raw)
        expected_fields = {"schema", "predictions"} if arm == "A5" else {"schema", "arm", "predictions"}
        if not isinstance(obj, dict) or set(obj) != expected_fields or \
                obj["schema"] != "r1_c3_arm_predictions/v1" or \
                (arm == "A3" and obj["arm"] != arm) or not isinstance(obj["predictions"], dict):
            raise ValueError(f"{arm}: prediction file has the wrong schema or arm")
        predictions[arm] = obj["predictions"]
        hashes[arm] = expected
    return predictions, hashes


def _validate_release_rows(t0: dict, t1: dict) -> None:
    """Validate the cross-tier pins and the intentional T0-v1 / T1-v2 split pairing."""
    for key in ("arms_frozen_path", *BUILD_PINS):
        if t0[key] != t1[key]:
            raise ValueError(f"test release rows differ on {key}")
    if t0["split_sha256"] != SPLIT_PINS["T0"] or t1["split_sha256"] != SPLIT_PINS["T1"]:
        raise ValueError("test release rows must bind T0 P3 v1 and T1 P3 v2")
    v1 = p3_split.assignment(p3_split.load_pinned(p3_split.SPLIT_FILES[1]))
    v2 = p3_split.assignment(p3_split.load_pinned(p3_split.SPLIT_FILES[2]))
    v1_t0 = {name: row for name, row in v1.items() if row["node"] in gate.T0_NODES}
    v2_t0 = {name: row for name, row in v2.items() if row["node"] in gate.T0_NODES}
    if v2_t0 != v1_t0:
        raise ValueError("P3 v2 T0 assignment differs from P3 v1")


def _release_record() -> tuple[dict, dict]:
    """Check both published test release rows and their common committed arms-frozen record."""
    rows = [release.release_row(tier, "test") for tier in gate.TIERS]
    t0, t1 = rows
    _validate_release_rows(t0, t1)
    published_plan = release._git("show", "refs/remotes/origin/main:docs/r1/PLAN.md").decode("utf-8")
    published_rows = release.author_rows(published_plan)
    for row in rows:
        digests = [_sha(text.encode("utf-8")) for key, text in published_rows if key == row["row_id"]]
        if digests != [row["decision_sha256"]]:
            raise ValueError(f"{row['row_id']} must match the unique author row on published main")
    arms_path = t0["arms_frozen_path"]
    data = release._committed(arms_path)
    if _sha(data) != t0["arms_frozen_sha256"]:
        raise ValueError("arms-frozen record does not match the published release bindings")
    record = arms_freeze.parse_record(data.decode("utf-8"))
    if record.get("schema") != arms_freeze.RECORD_SCHEMA:
        raise ValueError("arms-frozen record schema is invalid")
    arms_freeze._pin(record["noise_source"], "noise_source", arms_freeze.NOISE_PATH, arms_freeze.NOISE_SHA256)
    arms_freeze._pin(record["gate"], "gate", release.GATE_PATH, t0["gate_sha256"])
    arms_freeze._pin(record["gate_input_builder"], "gate_input_builder", release.BUILDER_PATH, t0["builder_sha256"])
    if record["split_file"] != p3_split.SPLIT_FILES[2]:
        raise ValueError("arms-frozen split must be P3 v2")
    analysis_guard.require_d8_confirmation()
    gate._require_pins()
    return record, t0


def _validated_input(data: bytes, run: str, record: dict) -> dict:
    gate_input = _json(data)
    nodes = gate._validate(gate_input)
    expected_t0 = gate.T0_NODES if run == "wdbc_sensitivity" else record["t0_nodes"]
    if sorted(gate_input["t0_nodes"]) != sorted(expected_t0):
        raise ValueError(f"{run}: gate input T0 set differs from its declared population")
    suites = record["t1"]["suites"]
    if any(name not in suites or suites[name] != row["suite"]
           for name, row in nodes.items() if row["tier"] == "T1"):
        raise ValueError(f"{run}: gate input has a T1 node or suite outside the arms-frozen record")
    return nodes


def _gate_noise(record: dict) -> dict:
    """PRE-DELTA A, D6 A and D6-σ B. The sensitivity run also needs WDBC."""
    from sweep2.t1_tasl import g5_noise

    t0 = load_noise(REPO)
    if set(t0) != set(gate.T0_NODES) or tuple(sorted(record["t0_nodes"])) not in {
            tuple(sorted(choice)) for choice in gate_input_builder.PRIMARY_T0_CHOICES}:
        raise ValueError("unexpected T0 noise or primary roster")
    pins = record["g1b_summaries"]
    if set(pins) != set(record["t1"]["suites"]):
        raise ValueError("G.1b pins must cover exactly the frozen T1 roster")
    t1 = {}
    for node, pin in pins.items():
        arms_freeze._pin(pin, f"g1b_summaries.{node}")
        summary = _path(Path(pin["path"]))
        for sibling in ("ASSEMBLY.json", "runs.jsonl"):
            _metadata_path(summary.with_name(sibling))
        raw = release._committed(pin["path"])
        if _sha(raw) != pin["sha256"]:
            raise ValueError(f"{node}: G.1b summary hash mismatch")
        # node_delta verifies summary -> ASSEMBLY -> runs and paired counts.
        stats = g5_noise.node_delta(node, raw, summary.parent)
        g5_noise.check_usable(node, stats)
        t1[node] = {"delta_n": stats["delta_n"], "sigma_node": stats["sigma_node_t0_definition"]}
    noise = g5_noise.merge_noise(t0, t1)
    for node, values in noise.items():
        for key in ("delta_n", "sigma_node"):
            if not math.isfinite(values[key]) or values[key] <= 0:
                raise ValueError(f"{node}: invalid {key}")
    return noise


TRAINDEV_PINS = {
    "sweep1": "f06e37a95266aa3267f978dd1d471722f418c1b6b34f6212df6dfd2b7eb665c1",
    "sweep2": "de95b218486e39369f5143637de904d1f73ae18c13d31a9a1aebaa4072ed2d9c",
    "g5": "aa65bceb822a45c077493220223dd352a08828911710d462b1ca85768ff08604",
}


def _partition_metadata(root, source, stage):
    """Mirror the metadata checks of pinned open_partition without opening block files."""
    from r1.c3 import release_prerequisites

    directory = Path(root) / source / stage
    analysis_guard.refuse_sealed(directory)
    raw = _metadata_path(directory / "RECEIPT.json").read_bytes()
    expected = TRAINDEV_PINS[source] if stage == "traindev" else RECEIPT_PINS[source]["sha256"]
    if _sha(raw) != expected:
        raise ValueError(f"{source}/{stage}: receipt hash mismatch")
    receipt = _json(raw)
    if (receipt["source"] != source or receipt["stage"] != stage or receipt["schema"] != release.RECEIPT_SCHEMA
            or receipt["tier"] != release.SOURCES[source] or set(receipt["outputs"]) != set(release.PARTITIONS[stage])):
        raise ValueError(f"{source}/{stage}: unexpected receipt")
    if source == "sweep1":  # repeat keys only, no partition consumed
        return receipt
    row = release.release_row(receipt["tier"], stage, expected=receipt)
    if (any(receipt.get(k) != v for k, v in row.items())
            or receipt.get("g5_tail_amendment_sha256") != row.get("g5_tail_amendment_sha256")):
        raise ValueError(f"{source}/{stage}: release row mismatch")
    if stage == "test":
        release_prerequisites.check_prerequisite_proof(
            receipt["tier"], row, receipt["prerequisites"], root=REPO, release_commit=receipt["head"])
    release._row_assignment(row)
    for name in receipt["outputs"]:
        path = directory / name
        if not path.is_file() or path.is_symlink() or path.resolve().parent != directory.resolve():
            raise ValueError(f"{source}/{stage}: missing or redirected block")
    return receipt


def _preflight_tables(table_dirs, release_roots, layout, split, noise, predictions):
    from r1.c3 import dataset

    if set(table_dirs) != set(TRAINDEV_PINS):
        raise ValueError("expected sweep1, sweep2 and g5 tables")
    assign = p3_split.assignment(p3_split.load(split, sha256=SPLIT_PINS["T1"]))
    seen, modes, dev_candidates, previous = set(), {}, set(), set()
    parts = {node: set() for node in noise}
    test_keys = {node: set() for node in noise}
    t1 = gate_input_builder.Tier1(layout["suites"], tuple(layout["modes"]), layout["d3_k6"])
    for source in TRAINDEV_PINS:
        table = Path(table_dirs[source])
        td, ts = (_partition_metadata(release_roots[source], source, stage) for stage in ("traindev", "test"))
        proposals = _metadata_path(table / "proposals.jsonl")
        _metadata_path(table / "build.json")
        analysis_guard.guard_table(table, proposals)
        if (any(td["inputs"][key] != ts["inputs"][key] for key in ("proposals_sha256", "label_block_sha256"))
                or _sha(proposals.read_bytes()) != ts["inputs"]["proposals_sha256"]):
            raise ValueError(f"{source}: inconsistent table or partition inputs")
        rows = dataset.load_table(table)
        if source == "g5":
            if td["split_sha256"] != SPLIT_PINS["T1"] or ts["split_sha256"] != SPLIT_PINS["T1"]:
                raise ValueError("G.5 receipts must bind P3 v2")
            laws = release.g5_tail_laws(table, ts)
            if (td.get("g5_tail_amendment_sha256") != ts.get("g5_tail_amendment_sha256")
                    or laws != release.g5_tail_laws(table, td)):
                raise ValueError("G.5 tail laws differ")
            rows = release.g5_consumer_rows(ts, rows)
            if any(row["node"] not in laws for row in rows):
                raise ValueError("missing G.5 tail law")
        src = gate_input_builder.Source(source, rows)
        test_rows = []
        for row in rows:
            pid, node = row["proposal_id"], row["node"]
            if pid in seen:
                raise ValueError("duplicate proposal id")
            seen.add(pid)
            gate_input_builder._source_row_ok(src, row)
            inst, part = gate_input_builder._instance(row, assign)
            key = gate_input_builder.repeat_key(row)
            if part in ("train", "dev"):
                previous.add(key)
            if not src.gate:
                continue
            if node not in noise or row["sigma_node"] != noise[node]["sigma_node"]:
                raise ValueError(f"{node}: missing noise or table sigma mismatch")
            parts[node].add(part)
            if part == "dev" and not (gate_input_builder.is_noop(row) or gate_input_builder.is_duplicate(row)):
                dev_candidates.add(node)
            modes.setdefault((node, inst), set()).add(row["memory_mode"])
            if part == "test":
                test_keys[node].add(key)
                test_rows.append(row)
        if test_rows:
            for arm, preds in predictions.items():
                if any(not gate_input_builder.is_noop(r) and r["proposal_id"] not in preds for r in test_rows):
                    raise ValueError(f"{source}: incomplete {arm} predictions")
                gate_input_builder._rule_layer(
                    [preds.get(r["proposal_id"], gate_input_builder._inert()) for r in test_rows], test_rows)
    # PRE-T1 omits nodes lacking train/dev or an eligible test block.
    # Only T0 must retain a test instance after PRE-DUP across both sweeps.
    for node, present in parts.items():
        if node in gate.T0_NODES:
            if present != set(p3_split.SPLITS) or not test_keys[node] - previous:
                raise ValueError(f"{node}: empty T0 split before or after PRE-DUP")
        if {"train", "dev"} <= present and node not in dev_candidates:
            raise ValueError(f"{node}: no non-inert dev proposal for A2")
    for (node, inst), found in modes.items():
        if not {"train", "dev"} <= parts[node]:
            continue
        if found != set(gate_input_builder._declared_modes(gate_input_builder._tier_of(node), t1)):
            raise ValueError(f"{node}: unexpected mode coverage")


def stage_inputs(*, table_dirs: dict, receipt_pins: dict, prediction_files: dict, release_roots: dict) -> None:
    """Accept paths only. Finish all metadata and proposal checks before opening either tier."""
    _fetch_origin()
    directory = _path(STAGING_ROOT)
    if directory.exists():
        raise FileExistsError(f"{STAGING_ROOT} already exists; retain the existing builder export")
    if release._git("ls-tree", "--name-only", "refs/remotes/origin/main", "--", STAGING_ROOT.as_posix()):
        raise FileExistsError(f"{STAGING_ROOT} already exists on published main; retain the existing builder export")
    ancestor = next(parent for parent in directory.parents if parent.exists())
    if not ancestor.is_dir() or not os.access(ancestor, os.W_OK | os.X_OK):
        raise ValueError("step-5 ancestor is not a writable directory")
    record, row = _release_record()
    receipts = _verify_receipts(receipt_pins, release_roots)
    predictions, prediction_hashes = _prediction_files(prediction_files)
    noise = _gate_noise(record)
    layout = record["t1"]
    split = _path(Path(record["split_file"]["path"]))
    _preflight_tables(table_dirs, release_roots, layout, split, noise, predictions)
    sources = [release.builder_source(release_roots[name], name, table_dirs[name]) for name in TRAINDEV_PINS]
    g5 = sources[-1]
    t1 = None
    if layout["suites"]:
        if g5.split_sha256 != SPLIT_PINS["T1"]:
            raise ValueError("G.5 builder source does not bind P3 v2")
        t1 = gate_input_builder.Tier1(layout["suites"], tuple(layout["modes"]), layout["d3_k6"],
                                     tail_laws=g5.tail_laws)
    runs = gate_input_builder.runs(sources, predictions, noise, primary_t0=record["t0_nodes"],
                                 t1=t1, split_path=split)
    inputs = {run: _encode(runs[run][0]) for run in RUNS}
    for run, data in inputs.items():
        _validated_input(data, run, record)
    receipt = {"schema": BUILD_SCHEMA,
               "pins": {**{key: row[key] for key in BUILD_PINS}, "split_sha256": SPLIT_PINS},
               "receipts": receipts,
               "predictions": prediction_hashes,
               "inputs": {run: _sha(data) for run, data in inputs.items()},
               "reports": {run: runs[run][1] for run in RUNS}}
    directory.mkdir(parents=True, exist_ok=False)
    for run, data in inputs.items():
        with (directory / f"{run}.json").open("xb") as handle:
            handle.write(data)
    with (directory / BUILD_RECEIPT).open("xb") as handle:
        handle.write(_encode(receipt))


def _read_published(relative: Path) -> bytes:
    _path(relative)
    path = relative.as_posix()
    data = release._git("show", f"refs/remotes/origin/main:{path}")
    if data != release._committed(path):
        raise ValueError(f"{relative}: committed bytes differ from published main")
    return data


def _build_receipt(row: dict) -> tuple[dict, str]:
    data = _read_published(STAGING_ROOT / BUILD_RECEIPT)
    receipt = _json(data)
    expected_pins = {**{key: row[key] for key in BUILD_PINS}, "split_sha256": SPLIT_PINS}
    if (not isinstance(receipt, dict)
            or set(receipt) != {"schema", "pins", "receipts", "predictions", "inputs", "reports"}
            or receipt["schema"] != BUILD_SCHEMA or receipt["pins"] != expected_pins
            or receipt["receipts"] != RECEIPT_PINS or receipt["predictions"] != PREDICTION_PINS
            or not isinstance(receipt["inputs"], dict) or set(receipt["inputs"]) != set(RUNS)
            or not isinstance(receipt["reports"], dict) or set(receipt["reports"]) != set(RUNS)
            or not all(isinstance(report, dict) for report in receipt["reports"].values())
            or not all(isinstance(digest, str) and re.fullmatch(r"[0-9a-f]{64}", digest)
                       for digest in receipt["inputs"].values())):
        raise ValueError("committed step-5 receipt does not bind the three builder exports and frozen release")
    return receipt, _sha(data)


def _require_fields(value, fields: dict, label: str) -> None:
    if (not isinstance(value, dict) or set(value) != set(fields)
            or any(type(value[key]) not in kinds for key, kinds in fields.items())):
        raise ValueError(f"{label} differs from the v3.1 report schema")


def _protocol(nodes: dict, gate_sha256: str) -> dict:
    return {
        "gate_version": gate.GATE_VERSION, "interval": gate.INTERVAL, "resamples": gate.N_RESAMPLES,
        "seed": gate.SEED, "rng": gate.RNG, "numpy_version": gate.NUMPY_VERSION, "numpy_pin": gate.NUMPY_VERSION,
        "environment": gate.ENVIRONMENT, "elig_z_min": gate.ELIG_Z_MIN, "test_floor": gate.TEST_FLOOR,
        "split": gate.SPLIT, "design_instances": gate.DESIGN_INSTANCES,
        "design_split": {tier: list(counts) for tier, counts in gate.DESIGN_SPLIT.items()},
        "quantile_method": gate.QUANTILE_METHOD, "tstar_inf": gate.TSTAR_INF, "t0_nodes": list(gate.T0_NODES),
        "declared_t0_nodes": [name for name, node in nodes.items() if node["tier"] == "T0"],
        "suites": list(gate.SUITES), "family_alpha": gate.FAMILY_ALPHA, "levels": list(gate.LEVELS),
        "practical_size": gate.PRACTICAL_SIZE, "arms": list(gate.ARMS), "gate_sha256": gate_sha256,
    }


def _validate_report(data: bytes, nodes: dict, gate_sha256: str) -> None:
    report = _json(data)
    if not isinstance(report, dict) or set(report) != REPORT_FIELDS:
        raise ValueError("gate stdout does not have the v3.1 report fields")
    if (report["schema"] != gate.OUTPUT_SCHEMA or report["gate_version"] != gate.GATE_VERSION
            or report["verdict"] not in ("PASS", "FAIL") or report["first_ranked_arm"] not in gate.ARMS
            or not isinstance(report["arms"], dict) or set(report["arms"]) != set(gate.ARMS)
            or not all(isinstance(arm, dict) for arm in report["arms"].values())
            or not isinstance(report["nodes"], dict) or set(report["nodes"]) != set(nodes)
            or _encode(report["protocol"]) != _encode(_protocol(nodes, gate_sha256))):
        raise ValueError("gate stdout differs from its schema, input population or gate pin")
    fields = dict.fromkeys(("tested", "passed", "meets_practical_size"), (bool,))
    fields.update(dict.fromkeys(("rank", "resamples_with_infinite_tstar"), (int,)))
    fields.update(dict.fromkeys(("level", "lower_iqm_gap_closed", "lower_probability_of_improvement", "ranking_p_iqm",
                                 "ranking_p_poi", "ranking_p_composite", "iqm_gap_closed", "se_iqm_gap_closed",
                                 "probability_of_improvement"), (int, float)))
    fields["tstar_quantile"] = (int, float, type(None))
    for arm, result in report["arms"].items():
        _require_fields(result, fields, arm)
    _bind_point_report(report, nodes)


def _statistical_stop(nodes: dict) -> bytes | None:
    try:
        gate._point(nodes)
    except gate.GateStop as exc:
        return (str(exc) + "\n").encode("utf-8")
    return None


def capture(run: str) -> None:
    """Run the unchanged gate CLI once in a fresh, fixed capture directory."""
    if run not in RUNS:
        raise ValueError("unknown step-6 gate run")
    _fetch_origin()
    relative = CAPTURE_ROOT / run
    directory = _path(relative)
    if directory.exists():
        raise FileExistsError(f"{relative} already exists; retain the existing gate attempt")
    record, release_row = _release_record()
    if release._git("ls-tree", "--name-only", "refs/remotes/origin/main", "--", relative.as_posix()):
        raise FileExistsError(f"{relative} already exists on published main; retain the existing gate attempt")
    if run != "primary":
        primary = CAPTURE_ROOT / "primary"
        if not release._git("ls-tree", "--name-only", "refs/remotes/origin/main", "--", primary.as_posix()):
            raise ValueError("primary capture must be published before a secondary or sensitivity capture")
    receipt, _ = _build_receipt(release_row)
    data = _read_published(STAGING_ROOT / f"{run}.json")
    if _sha(data) != receipt["inputs"][run]:
        raise ValueError(f"{run}: staged input differs from the named builder export hash")
    nodes = _validated_input(data, run, record)
    directory.mkdir(parents=True, exist_ok=False)
    staged_input = directory / INPUT_NAME
    with staged_input.open("xb") as handle:
        handle.write(data)
    report_path = directory / REPORT_NAME
    try:
        with report_path.open("x", encoding="utf-8", newline="\n") as stdout, redirect_stdout(stdout):
            if gate.main([str(staged_input)]) != 0:
                raise RuntimeError("gate CLI failed")
    except gate.GateStop as exc:
        reason = (str(exc) + "\n").encode("utf-8")
        if report_path.stat().st_size != 0 or reason != _statistical_stop(nodes):
            raise
        with (directory / STOP_NAME).open("xb") as handle:
            handle.write(reason)
        with (directory / MANIFEST_NAME).open("xb") as handle:
            handle.write(_manifest({INPUT_NAME: data, REPORT_NAME: b"", STOP_NAME: reason}))
        raise
    report = report_path.read_bytes()
    _validate_report(report, nodes, release_row["gate_sha256"])
    with (directory / MANIFEST_NAME).open("xb") as handle:
        handle.write(_manifest({INPUT_NAME: data, REPORT_NAME: report}))


def _point_utilities(nodes: dict, noise: dict) -> dict:
    """A§4.2: equally weighted test-instance means of U / sigma_node, for the D.3 node set."""
    output = {arm: {} for arm in OFFLINE_ONLINE_ARMS}
    for name in NODES:
        if name not in nodes or nodes[name]["tier"] != "T0" or name not in noise:
            raise ValueError(f"{name}: missing primary gate series or pinned noise")
        sigma = noise[name]["sigma_node"]
        if not math.isfinite(sigma) or sigma <= 0 or noise[name]["delta_n"] != nodes[name]["delta_n"]:
            raise ValueError(f"{name}: invalid sigma or delta_n differs from the pinned noise source")
        for arm in OFFLINE_ONLINE_ARMS:
            mean = float((nodes[name]["test"][arm] / sigma).mean())
            if not math.isfinite(mean):
                raise ValueError(f"{name} {arm}: non-finite mean utility")
            output[arm][name] = mean
    return output


def _committed_capture(run: str) -> dict[str, bytes]:
    relative = CAPTURE_ROOT / run
    files = {}
    names = [INPUT_NAME, REPORT_NAME, MANIFEST_NAME]
    if _path(relative / STOP_NAME).exists():
        names.append(STOP_NAME)
    for name in names:
        files[name] = _read_published(relative / name)
    raw_manifest = files.pop(MANIFEST_NAME)
    if raw_manifest != _manifest(files):
        raise ValueError(f"{run}: committed step-6 files differ from SHA256SUMS")
    return files


def _bind_point_report(report: dict, nodes: dict) -> None:
    eligible, point_rows, point_summary = gate._point(nodes)
    counts = {name: [node[f"n_{part}"] for part in gate.SPLITS] for name, node in nodes.items()}
    t1_by_suite = {suite: sum(node["tier"] == "T1" and node["suite"] == suite for node in nodes.values())
                   for suite in gate.SUITES}
    metadata = {
        "excluded_from_iqm": [name for name in nodes if name not in eligible],
        "ineligible_nodes": {name: node["ineligible_reasons"] for name, node in nodes.items() if name not in eligible},
        "below_test_floor": [name for name, node in nodes.items() if "test_floor" in node["ineligible_reasons"]],
        "off_design_size": {name: {"n_total": node["n_total"], "design": gate.DESIGN_INSTANCES[node["tier"]]}
                            for name, node in nodes.items() if node["n_total"] != gate.DESIGN_INSTANCES[node["tier"]]},
        "off_split": {name: {"counts": counts[name], "p3": list(gate.DESIGN_SPLIT[node["tier"]])}
                      for name, node in nodes.items() if node["n_total"] == gate.DESIGN_INSTANCES[node["tier"]]
                      and tuple(counts[name]) != gate.DESIGN_SPLIT[node["tier"]]},
        "t1_suites_without_labelled_node": [suite for suite, count in t1_by_suite.items() if count == 0],
        "node_counts": {"total": len(nodes), "t1_by_suite": t1_by_suite,
                        "by_tier": {tier: sum(node["tier"] == tier for node in nodes.values()) for tier in gate.TIERS}},
        "tier_descriptive": gate._tier_descriptive(nodes, point_rows, eligible),
    }
    for key, value in metadata.items():
        if _encode(report[key]) != _encode(value):
            raise ValueError(f"{key}: gate report metadata differs from the input")
    for name, point_row in point_rows.items():
        if not isinstance(report["nodes"][name], dict):
            raise ValueError(f"{name}: gate report node differs from the v3.1 schema")
        actual = dict(report["nodes"][name])
        if name in eligible:
            count = actual.pop("resamples_nonpositive_denominator", None)
            if type(count) is not int or not 0 <= count <= gate.N_RESAMPLES:
                raise ValueError(f"{name}: invalid gate resample count")
        if _encode(actual) != _encode(point_row):
            raise ValueError(f"{name}: gate point row differs from the input")
    for arm, summary in point_summary.items():
        if any(report["arms"][arm].get(key) != value for key, value in summary.items()):
            raise ValueError(f"{arm}: gate summary differs from the input")


def write_utility() -> None:
    """After §4 step 6, use the committed primary capture for the D.3 descriptive artifact."""
    path = _path(UTILITY_PATH)
    if path.parent.exists():
        raise FileExistsError(f"{UTILITY_PATH.parent} already exists; retain the existing utility artifact")
    record, row = _release_record()
    receipt, receipt_sha = _build_receipt(row)
    captures = {run: _committed_capture(run) for run in RUNS}
    for run, files in captures.items():
        if _sha(files[INPUT_NAME]) != receipt["inputs"][run]:
            raise ValueError(f"{run}: committed step-6 input differs from the named builder export hash")
    files = captures["primary"]
    nodes = _validated_input(files[INPUT_NAME], "primary", record)
    if STOP_NAME in files:
        if files[REPORT_NAME] or files[STOP_NAME] != _statistical_stop(nodes):
            raise ValueError("committed primary gate STOP differs from the primary input")
    else:
        _validate_report(files[REPORT_NAME], nodes, row["gate_sha256"])
    utility = _point_utilities(nodes, load_noise(REPO))
    artifact = {
        "schema": "r1_d3_gate_utility/v1",
        "unit": "sigma_node",
        "arms_frozen_sha256": row["arms_frozen_sha256"],
        "gate_sha256": row["gate_sha256"],
        "noise_sha256": arms_freeze.NOISE_SHA256,
        "step5_receipt_sha256": receipt_sha,
        "step6_sha256": {name: _sha(data) for name, data in files.items()},
        "gate_statistical_stop": STOP_NAME in files,
        UTILITY_KEY: utility,
    }
    data = _encode(artifact)
    path.parent.mkdir(parents=True, exist_ok=False)
    with path.open("xb") as handle:
        handle.write(data)
    with path.with_name(MANIFEST_NAME).open("xb") as handle:
        handle.write(_manifest({path.name: data}))


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    capture_cmd = commands.add_parser("capture")
    capture_cmd.add_argument("run", choices=RUNS)
    commands.add_parser("utility")
    args = parser.parse_args(argv)
    try:
        if args.command == "capture":
            capture(args.run)
        else:
            write_utility()
    except (KeyError, OSError, RuntimeError, TypeError, ValueError, subprocess.CalledProcessError) as exc:
        print(f"gate output stopped: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
