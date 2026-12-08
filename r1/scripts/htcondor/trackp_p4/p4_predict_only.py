"""Produce the frozen A5-family gate inputs after a separate signed P.4 addendum."""
from __future__ import annotations

import argparse
from contextlib import contextmanager, nullcontext, redirect_stdout
import fcntl
import hashlib
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys
import time
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[4]
if __name__ == "__main__":
    sys.path.insert(0, str(ROOT))

from r1.c3 import arms_freeze as AF, dataset as D, gate_input_builder as B, labels, p3_split, release
from r1.c3.analysis_guard import refuse_sealed
from r1.c3.audit import _key_block
from r1.c3.features import NodeContext, features_hash
from r1.c3.train import sft_data as SD
from r1.exam.namespace import refuse_exam
from r1.scripts.htcondor.trackp_p4 import p4_phase2_launch as P4

PACKAGE = "docs/r1/proposals/trackp_p4_predict_only_20261208"
INPUTS = f"{PACKAGE}/INPUTS.json"
ROW = "R1-P4-PHASE2-A5-PREDICT-ONLY"
NOTE = "docs/r1/authorizations/trackp_p4_predict_only_20261208.md"
RUN_ID = "trackp-p4-p2-a5-predict-20261208-a"
ORIGIN = "https://github.com/dowlingwong/Agent_paper_B.git"
PHASE2_ROOT = Path("/data1/zli538/paperb_p4_phase2_20261206")
T1_NODES = frozenset({"mlab_cifar10", "mlab_imdb", "mlab_ogbn_arxiv", "mlgym_breakout_minatar",
                      "mlgym_cifar10", "mlgym_fmnist", "mlgym_houseprice", "mlgym_titanic"})
FULL = {"A5", "A5-kev-0.8b", "A5-qwen3.5-0.8b-base", "A5-qwen3.5-4b-base"}
FOLDS = {f"A5@lono:{node}": {node} for node in B.SEVEN_T0}
FOLDS.update({f"A5@loso:{suite}": {n for n in T1_NODES if p3_split.T1_SUITES[n] == suite}
              for suite in ("MLAgentBench", "MLGym")})
ARMS = FULL | FOLDS.keys()
PREDICTIONS_SCHEMA = "r1_c3_arm_predictions/v1"
DEV_REPLAY_ATOL = 1e-3
DEV_BATCH = 16
DEV_RUN = "trackp-p4-p2-a5-dev-replay-20261208"
KERNEL_CAPTURE_RUN = f"{DEV_RUN}-kernel-capture"
PINNED_DEV_RUN = f"{DEV_RUN}-pinned"
PHASE2_NOTE = "docs/r1/authorizations/trackp_p4_phase2_20261206.md"
PHASE2_NOTE_SHA = "a86a33983bfb478c70cbac584ceae5ef92bf21fb4e9dfbe9ed359f1ffba38409"
DEV_PROJECTION_SCHEMA = "trackp_p4_dev_prompt_projection/v1"
# Sweep 2's published precondition-2 index supplies the tag used by sweep_sources.
DEV_GATE_SOURCES = {f"c3_20261121T013137Z_{mode}" for mode in B.T0_MODES} | {"g5.history"}
QWEN_ARMS = {"A5-qwen3.5-0.8b-base", "A5-qwen3.5-4b-base"}
INFERENCE_PATHS = (
    "r1/c3/arms.py", "r1/c3/arms_freeze.py", "r1/c3/dataset.py", "r1/c3/features.py",
    "r1/c3/gate_input_builder.py", "r1/c3/labels.py",
    "r1/c3/train/metrics.py", "r1/c3/train/model.py", "r1/c3/train/registry.yaml", "r1/c3/train/run.py",
    "r1/c3/train/serialize.py", "r1/c3/train/serialize_t1.py", "r1/c3/train/sft.py",
    "r1/c3/train/sft_data.py", "r1/c3/train/types.py", "r1/scripts/configs/trackp_ada_v1.json",
    "r1/scripts/trackp.py",
)


class PredictStop(ValueError):
    """The authorization, checkpoint or feature-only inputs could not be verified."""


def sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def json_bytes(value) -> bytes:
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


def safe_path(path: Path) -> Path:
    refuse_sealed(path)
    AF.refuse_input_path(path)
    names = set((*path.parts, *path.resolve().parts))
    if any(re.match(r"^(?:labels?|label_block|evaluations?|evaluation_block)(?:$|[._-])",
                    name, re.I) or name.casefold() == "test" for name in names):
        raise PredictStop(f"input lies in a label or evaluation namespace: {path.name}")
    if path.resolve() != path.absolute():
        raise PredictStop(f"input must be unaliased: {path}")
    return path


def checked(path: Path, expected: str) -> bytes:
    if not safe_path(path).is_file():
        raise PredictStop(f"input must be a regular file: {path.name}")
    raw = path.read_bytes()
    if not P4.SHA256.fullmatch(expected) or sha(raw) != expected:
        raise PredictStop(f"SHA-256 differs for {path.name}")
    return raw


def relative(root: Path, name: str) -> Path:
    path = Path(name)
    if path.is_absolute() or ".." in path.parts:
        raise PredictStop("artifact path must be relative to its declared root")
    return safe_path(root / path)


def binding(root: Path, published: str) -> dict:
    """Bind the exact reviewed checkout, signed note and exact row on published main."""
    plan = P4.git(root, "show", f"{published}:docs/r1/PLAN.md").decode()
    decisions = release.author_rows(plan)
    test_rows = {release.ROWS[tier, "test"] for tier in ("T0", "T1")}
    if test_rows.intersection(row for row, _ in decisions):
        raise PredictStop("a test release decision is already published")
    rows = [text for row, text in decisions if row == ROW]
    pattern = (rf"Use the signed P\.4 phase-2 A5 predict-only authorization `{re.escape(NOTE)}` "
               r"\(sha256 `([a-f0-9]{64})`\)\.")
    match = re.fullmatch(pattern, rows[0]) if len(rows) == 1 else None
    if not match:
        raise PredictStop("the exact author decision is absent from published PLAN §10")
    note_bytes = P4.git(root, "show", f"{published}:{NOTE}")
    if sha(note_bytes) != match[1]:
        raise PredictStop("published note differs from the signed PLAN row")
    note = _key_block(note_bytes.decode())
    head = P4.git(root, "rev-parse", "HEAD").decode().strip()
    if (P4.git(root, "status", "--porcelain", "--untracked-files=no")
            or note.get("approved") != "true" or note.get("signed_by") in (None, "", "<pending author>")
            or note.get("code_commit") != head or note.get("run_id") != RUN_ID
            or note.get("reporting_threshold_held_device_hours") != "12"
            or not P4.SHA256.fullmatch(note.get("inputs_manifest_sha256", ""))
            or note.get("scope") != "gate-source proposal features only; freeze before test label release"):
        raise PredictStop("signed note does not authorize this clean checkout and feature-only run")
    tolerance = float(note.get("dev_replay_tolerance", "nan"))
    if not 0 < tolerance <= DEV_REPLAY_ATOL:
        raise PredictStop("signed development replay tolerance is missing or above the reviewed ceiling")
    P4.git(root, "merge-base", "--is-ancestor", head, published)
    return {"dev_replay_tolerance": tolerance, "code_commit": head, "published_main": published, "note_sha256": match[1],
            "inputs_sha256": note["inputs_manifest_sha256"], "run_id": RUN_ID,
            "reporting_threshold_held_device_hours": 12}


def published_main() -> str:
    P4.git(ROOT, "fetch", "--no-tags", "--no-recurse-submodules", ORIGIN, "refs/heads/main")
    return P4.git(ROOT, "rev-parse", "FETCH_HEAD").decode().strip()


def authorize() -> dict:
    return binding(ROOT, published_main())


def dev_scope(root: Path, published: str) -> dict:
    """Verify provenance of the released phase-2 dev source for this engineering check."""
    decisions = release.author_rows(P4.git(root, "show", f"{published}:docs/r1/PLAN.md").decode())
    phase2_row = f"Use the signed P.4 phase-2 authorization `{PHASE2_NOTE}` (sha256 `{PHASE2_NOTE_SHA}`)."
    if [value for key, value in decisions if key == "R1-P4-PHASE2-A5-LAUNCH"] != [phase2_row]:
        raise PredictStop("published PLAN does not bind the released phase-2 source")
    test_rows = {release.ROWS[tier, "test"] for tier in ("T0", "T1")}
    if test_rows.intersection(key for key, _ in decisions):
        raise PredictStop("a test release decision is already published")
    raw = P4.git(root, "show", f"{published}:{PHASE2_NOTE}")
    note = _key_block(raw.decode())
    if (sha(raw) != PHASE2_NOTE_SHA or note.get("approved") != "true"
            or note.get("paper_commit") != P4.CALLER or note.get("run_id") != P4.RUN_ID
            or P4.git(root, "status", "--porcelain", "--untracked-files=no")):
        raise PredictStop("development source provenance or the engineering checkout differs")
    inputs_sha = sha((root / INPUTS).read_bytes())
    return {"code_commit": P4.git(root, "rev-parse", "HEAD").decode().strip(),
            "published_main": published, "inputs_sha256": inputs_sha, "run_id": DEV_RUN,
            "phase2_note_sha256": PHASE2_NOTE_SHA, "scope": "released development engineering only"}


def verify_inference_code(root: Path) -> None:
    for name in INFERENCE_PATHS:
        path = root / name
        if path.resolve() != path or path.read_bytes() != P4.git(root, "show", f"{P4.CALLER}:{name}"):
            raise PredictStop(f"inference module differs from the phase-2 caller: {name}")


def verify_coverage_binding(root: Path, inputs: dict) -> None:
    source = inputs["coverage_reference"]
    reference = json.loads(checked(relative(root, source["path"]), source["sha256"]))["a3"]["entries"]
    for arm, entry in inputs["arms"].items():
        a3_arm = "A3" if arm in FULL else arm.replace("A5@", "A3@", 1)
        count = entry["n_predictions"]
        if type(count) is not int or count < 1 or count != reference[a3_arm]["n_predictions"]:
            raise PredictStop(f"coverage target for {arm} differs from the committed A3 count")


def require_feature_records(rows) -> None:
    for row in rows:
        keys = set(SD._all_keys(row))
        if keys & (AF.TABLE_VALUE_KEYS | AF.EVAL_KEYS | {"labels", "label", "y", "evaluation"}) or any(
                SD._eval_columns().search(key) for key in keys):
            raise PredictStop("input contains a label or evaluation field")


def table(part: str, spec: dict) -> tuple[list[dict], dict]:
    paths = spec["table_sha256"]
    expected = {"build.json", "proposals.jsonl"} | ({"configs.json"} if part == "sweep2" else set())
    if paths.keys() != expected:
        raise PredictStop(f"{part} table bindings differ")
    directory = Path(spec["table"])
    build = json.loads(checked(directory / "build.json", paths["build.json"]))
    rows = [json.loads(line) for line in checked(directory / "proposals.jsonl", paths["proposals.jsonl"]).splitlines()
            if line.strip()]
    require_feature_records(rows)
    if part == "sweep2":
        checked(directory / "configs.json", paths["configs.json"])
        if build.get("sweep_index", {}).get("sha256") != spec["index_sha256"]:
            raise PredictStop("sweep-2 table points at another replay index")
    else:
        rows = [D.decode_g5_proposal(row) for row in rows]
    return rows, build


def arm_rows(t0: list[dict], t1: list[dict], arm: str, assign: dict, expected_count: int) -> list[dict]:
    expected = set(B.ALL_T0) | set(T1_NODES)
    seen = set()
    for rows, nodes, modes in ((t0, set(B.ALL_T0), set(B.T0_MODES)), (t1, set(T1_NODES), {"history"})):
        if {row["node"] for row in rows} != nodes or {row["memory_mode"] for row in rows} != modes:
            raise PredictStop("proposal tables differ from the signed node or memory-mode roster")
        for row in rows:
            instance, _ = B._instance(row, assign)
            key = row["proposal_id"]
            if key in seen or key.split(":")[1:] != [instance, f"t{row['budget_index']:03d}"]:
                raise PredictStop("proposal IDs must be unique and bind the P3 instance and trial")
            seen.add(key)
    nodes = expected if arm in FULL else FOLDS[arm]
    selected = [row for row in (*t0, *t1) if row["node"] in nodes]
    if {row["node"] for row in selected} != nodes:
        raise PredictStop("held-out proposal coverage is incomplete")
    if len(selected) != expected_count:
        raise PredictStop(f"gate coverage count for {arm} is {len(selected)}, expected {expected_count}")
    return selected


def t0_prompts(root: Path, source: dict, wanted: set[str], tokens: dict) -> tuple[dict, str]:
    index = Path(source["index"])
    index_data = json.loads(checked(index, source["index_sha256"]))
    if not wanted:
        return {}, sha(b"")
    extract = index_data["sweep2"]["extract"]
    pin = source["extract"]
    if extract["sha256"] != pin["sha256"]:
        raise PredictStop("the sweep-2 index and published EXTRACT metadata disagree")
    batch = relative(root, extract["path"]).parent
    files = json.loads(checked(relative(ROOT, pin["path"]), pin["sha256"]))["files"]

    def replay_bytes(path):
        name = path.relative_to(batch).as_posix()
        if name not in files:
            raise PredictStop("sweep-2 replay file is absent from EXTRACT metadata")
        return checked(path, files[name]["sha256"])

    for sweep in index_data["sweeps"]:
        # The existing replay helper parses the manifest, so check the committed digest first.
        replay_bytes(relative(root, sweep["manifest"]))
    inputs = D.sweep_replay_inputs(index, paper_root=root)
    campaigns = {key.rsplit(":", 1)[0] for key in wanted}
    prompts, fingerprints = {}, {}
    for name, (spec, directory) in inputs["specs"].items():
        directory = Path(directory)
        for key in sorted(campaign for campaign in campaigns if campaign.startswith(f"{name}:")):
            inst = key.split(":", 1)[1]
            ledger = replay_bytes(relative(directory, f"ledgers/{inst}/root_trials.jsonl"))
            records = [json.loads(line) for line in ledger.splitlines() if line.strip()]
            require_feature_records(records)
            refuse_exam(records, context="sweep-2 campaign ledger")
            root_record = replay_bytes(relative(directory, f"roots/{inst}.json"))
            root_info = json.loads(root_record)
            refuse_exam(root_info, context="sweep-2 campaign root")
            node = inst.split("__s")[0]
            ctx = NodeContext(node=node, start_files=root_info["start_files"],
                              sigma_node=inputs["noise"][node]["sigma_node"],
                              runs_total=spec["runs"], memory_mode=spec["memory_mode"])
            prompts.update(SD.campaign_prompts(records, ctx, instance=inst, source=name, tokenizers=tokens))
            fingerprints[key] = {"ledger": sha(ledger), "root": sha(root_record)}
    if fingerprints.keys() != campaigns:
        raise PredictStop("missing a declared sweep-2 campaign ledger")
    return {key: value for key, value in prompts.items() if key in wanted}, sha(json_bytes(fingerprints))


def prompts_for(rows, t0, t1, build, source, root, tokens, dev_ids=()):
    from r1.c3.train import serialize_t1

    required = {row["proposal_id"]: row for row in rows
                if row["proposal_id"] in dev_ids or not AF.is_noop(row)}
    want_t0 = {row["proposal_id"] for row in t0 if row["proposal_id"] in required}
    want_t1 = required.keys() - want_t0
    prompts, replay_sha = t0_prompts(root, source, want_t0, tokens)
    if not serialize_t1.table_diff_mode(t1, build):
        raise PredictStop("G.5 table does not supply the signed D7-DIFF B sidecar")
    if want_t1:
        prompts.update(serialize_t1.table_prompts(t1, build, budget_w=20, tokenizers=tokens, wanted=want_t1))
    if prompts.keys() != required.keys():
        raise PredictStop("one or more required gate proposals could not be rendered")
    for key, (_, features) in prompts.items():
        if features_hash(features) != features_hash(required[key]["features"]):
            raise PredictStop("a replayed prompt feature vector differs from the pinned proposal table")
    rendered = {key: prompts[key][0] for key in sorted(prompts)}
    prompt_hash = sha(json_bytes({key: SD.prompt_to_dict(prompt) for key, prompt in rendered.items()}))
    return rendered, {"prompt_sha256": prompt_hash, "sweep2_campaign_files_sha256": replay_sha}


def preselect_record(pin: dict, selection: dict) -> dict:
    candidates = selection["candidates"]
    primary, by_arm = P4.choose_arms(candidates)
    if (selection["fold"] != pin["fold"] or selection["primary_kev"] != primary
            or selection["best_by_arm"] != by_arm):
        raise PredictStop("the published PRE-SELECT result does not reproduce")
    choice = primary if pin["freeze_arm"] == "A5" or pin["freeze_arm"] in FOLDS else by_arm[pin["arm"]]
    chosen = candidates[choice]
    grid, = pin["grid"]
    if (choice != f"{pin['arm']}/{pin['variant']}"
            or any(chosen[field] != grid[field] for field in ("lr", "seed", "attempt", "data_sha256",
                                                              "best_tree_sha256"))
            or chosen["checkpoint_sha256"] != grid["best_manifest"]["sha256"]):
        raise PredictStop("PRE-SELECT choice does not bind the frozen arm fit")
    values = {name: candidate["score"] for name, candidate in candidates.items()}
    if not values or not all(math.isfinite(value) for value in values.values()):
        raise PredictStop("PRE-SELECT candidate values must be finite")
    return {"choice": choice, "dev_values": values}


def verify_pin(root: Path, pin_root: Path, pin: dict, config: dict, assets: Path):
    run, = pin["grid"]
    checkpoint = relative(pin_root, run["run_dir"]) / "stage_s/best"
    if not safe_path(checkpoint).is_dir():
        raise PredictStop("selected checkpoint tree is missing")
    for path in checkpoint.rglob("*"):
        safe_path(path)
    if AF.tree_sha256(checkpoint) != run["best_tree_sha256"]:
        raise PredictStop("selected checkpoint tree differs from the frozen pin")
    model = json.loads(checked(checkpoint / "manifest.json", run["best_manifest"]["sha256"]))
    arm = pin["arm"]
    base = config["bases"][arm]
    if (not all(base.get(key) == value for key, value in pin["base"].items())
            or model["family"] != base["family"] or model["head_form"] != pin["head_form"]
            or pin["head_form"] != P4.head_form(arm)
            or (model["family"] == "kev" and model.get("pointer_temperature") != 1.0)):
        raise PredictStop("staged model differs from the frozen family or readout")
    files = {path.relative_to(checkpoint).as_posix() for path in checkpoint.rglob("*") if path.is_file()}
    if files != {"manifest.json", *model["files"]}:
        raise PredictStop("checkpoint manifest does not describe the selected tree")
    for name, digest in model["files"].items():
        checked(relative(checkpoint, name), digest)
    temperature = json.loads(checked(relative(pin_root, run["temperature_path"]), run["temperature_sha256"]))
    expected = {"checkpoint_sha256": run["best_manifest"]["sha256"], "data_sha256": run["data_sha256"],
                "selection_sha256": pin["sources"]["selection"]["sha256"], "mode": "temperature"}
    if (any(temperature.get(key) != value for key, value in expected.items())
            or not math.isfinite(temperature["temperature"]) or temperature["temperature"] <= 0):
        raise PredictStop("temperature does not bind the selected checkpoint and data")
    registry = pin["sources"]["model_registry"]
    checked(relative(root, registry["path"]), registry["sha256"])
    if P4.model_config(arm, config, assets, root) != pin["staged_weights_sha256"]:
        raise PredictStop("staged weight digests differ from the frozen pin")
    return checkpoint, temperature


def predictions(rows, prompts, logits, temperature) -> dict:
    import numpy as np

    logits = np.asarray(logits, dtype=np.float32)
    keys = list(prompts)
    if logits.shape != (len(keys), 12) or not np.isfinite(logits).all():
        raise PredictStop("model returned incomplete or nonfinite logits")
    # Phase-2 calibrate conditions the same softmax on bins 1–11 and fixes bin 0.
    probs = np.exp(logits - logits.max(axis=1, keepdims=True))
    probs /= probs.sum(axis=1, keepdims=True)
    probs = AF.apply_calibration(probs, [{"noop": False}] * len(keys), temperature)
    vectors = dict(zip(keys, probs.tolist(), strict=True))
    for row in rows:
        if AF.is_noop(row):
            vectors[row["proposal_id"]] = [float(index == labels.INERT) for index in range(12)]
    if vectors.keys() != {row["proposal_id"] for row in rows}:
        raise PredictStop("prediction roster differs from the expected gate proposals")
    if any(len(vector) != 12 or not math.isclose(sum(vector), 1.0, abs_tol=1e-10)
           or any(not math.isfinite(value) or value < 0 for value in vector) for vector in vectors.values()):
        raise PredictStop("invalid prediction vector")
    return {"schema": PREDICTIONS_SCHEMA, "predictions": vectors}


def read_dev_reference(pin: dict, dev_ids: set[str]) -> tuple[dict, str]:
    receipt_ref = pin["sources"]["calibration_complete"]
    receipt = json.loads(checked(relative(ROOT, receipt_ref["path"]), receipt_ref["sha256"]))
    grid, = pin["grid"]
    selection_sha = pin["sources"]["selection"]["sha256"]
    expected = {"best_tree_sha256": grid["best_tree_sha256"],
                "temperature_sha256": grid["temperature_sha256"], "selection_sha256": selection_sha}
    if any(receipt.get(key) != value for key, value in expected.items()):
        raise PredictStop("phase-2 calibration receipt differs from the selected arm")
    digest = receipt["predictions_sha256"]
    path = relative(PHASE2_ROOT, grid["run_dir"]) / "calibrated/predictions.json"
    payload = json.loads(checked(path, digest))
    expected = {"arm": pin["arm"], "variant": pin["variant"], "fold": "full",
                "lr": grid["lr"], "seed": grid["seed"], "data_sha256": grid["data_sha256"],
                "checkpoint_sha256": grid["best_manifest"]["sha256"],
                "calibration_sha256": grid["temperature_sha256"], "selection_sha256": selection_sha}
    if payload.keys() != expected.keys() | {"probabilities"} or any(
        payload[key] != value for key, value in expected.items()
    ):
        raise PredictStop("calibrated development predictions do not match the arm pin")
    vectors = payload["probabilities"]
    if not isinstance(vectors, dict) or not vectors or not vectors.keys() <= dev_ids:
        raise PredictStop("calibrated development predictions include undeclared proposal IDs or are empty")
    return vectors, digest


def compare_dev_replay(predicted: dict, reference: dict, digest: str, tolerance: float = DEV_REPLAY_ATOL,
                       *, measure: bool = False) -> dict:
    import numpy as np

    if not reference.keys() <= predicted.keys():
        raise PredictStop("development replay predictions omit pinned phase-2 rows")
    dev = np.asarray(list(reference.values()), dtype=np.float64)
    if (dev.shape != (len(reference), 12) or not np.isfinite(dev).all() or (dev < 0).any()
            or not np.allclose(dev.sum(axis=1), 1.0, atol=1e-7, rtol=0)):
        raise PredictStop("invalid probability vector in pinned development predictions")
    replay = np.asarray([predicted[pid] for pid in reference], dtype=np.float64)
    max_error = float(np.abs(dev - replay).max())
    if max_error > tolerance and not measure:
        raise PredictStop(f"development replay exceeded {tolerance:g} (max |delta p| {max_error:.6g})")
    return {"phase2_predictions_sha256": digest, "n_compared": len(reference),
            "max_abs_error": max_error, "absolute_tolerance": tolerance}


def dev_proposal_ids(payload: dict, assign: dict) -> set[str]:
    proposal_ids = set()
    for row in payload["rows"]:
        pid = row["proposal_id"]
        fields = pid.split(":")
        if (row.keys() != {"proposal_id", "prompt", "noop"} or len(fields) != 3
                or fields[0] not in DEV_GATE_SOURCES
                or assign.get(fields[1], {}).get("split") != "dev"
                or type(row["noop"]) is not bool or not re.fullmatch(r"t[0-9]{3}", fields[2])
                or pid in proposal_ids):
            raise PredictStop("engineering projection is limited to unique gate-source development rows")
        proposal_ids.add(pid)
    require_feature_records(payload["rows"])
    if not proposal_ids or [row["proposal_id"] for row in payload["rows"]] != sorted(proposal_ids):
        raise PredictStop("engineering projection is empty or not in phase-2 proposal order")
    return proposal_ids


def stage_dev_prompts(root: Path, pin: dict, assign: dict) -> dict:
    """Separate data-host staging from the GPU measurement's feature-only inputs."""
    from r1.c3.train import p4_phase2

    grid, = pin["grid"]
    data = relative(root, grid["run_dir"]).parents[1] / "data"
    manifest = json.loads(checked(data / "sft_data.json", grid["data_sha256"]))
    phase = manifest["phase2"]
    if (manifest["label_status"] != p4_phase2.PHASE2_LABEL or phase["fold"] != "full"
            or phase["variant"] != pin["variant"] or phase["paper_commit"] != P4.CALLER):
        raise PredictStop("source manifest is not the selected, released phase-2 data")
    safe_path(data / "rows.jsonl")
    rows = [{"proposal_id": row["proposal_id"], "prompt": row["prompt"],
             "noop": row["label_kind"] == "rule_noop"}
            for row in p4_phase2._data_rows(data, manifest) if row["split"] == "val"]
    payload = {"schema": DEV_PROJECTION_SCHEMA, "arm": pin["freeze_arm"],
               "data_sha256": grid["data_sha256"], "rows": rows}
    keys = dev_proposal_ids(payload, assign)
    membership = sha("\n".join(sorted(keys)).encode())
    if len(keys) != manifest["counts"]["val"] or membership != phase["predup_primary_sha256"]:
        raise PredictStop("projected development IDs differ from the selected phase-2 manifest")
    return payload


def load_dev_prompts(path: Path, expected_digest: str, pin: dict, assign: dict) -> tuple[dict, list, set]:
    payload = json.loads(checked(path, expected_digest))
    grid, = pin["grid"]
    if (payload.keys() != {"schema", "arm", "data_sha256", "rows"} or payload["schema"] != DEV_PROJECTION_SCHEMA
            or payload["arm"] != pin["freeze_arm"] or payload["data_sha256"] != grid["data_sha256"]):
        raise PredictStop("engineering prompt projection differs from the selected arm or build")
    ids = dev_proposal_ids(payload, assign)
    rows = payload["rows"]
    return {row["proposal_id"]: SD.prompt_from_dict(row["prompt"]) for row in rows}, rows, ids


def qwen_logits(model, prompts: dict, batch_scope=nullcontext) -> tuple[object, dict]:
    """Collect both heads with phase-2 padding and one forward per batch."""
    import numpy as np
    import torch

    model.eval()
    primary, native = [], {}
    items = list(prompts.items())
    with torch.no_grad():
        bin_rows = model._token_rows(model.bin_ids)
        for start in range(0, len(items), DEV_BATCH):
            ids, batch = zip(*items[start:start + DEV_BATCH], strict=True)
            with batch_scope(len(batch)):
                output = model.forward(list(batch), return_state=True)
            primary.append(output["belief_logits"].float().cpu().numpy())
            vectors = (output["state"] @ bin_rows.T).float().cpu().numpy()
            if vectors.shape != (len(ids), 12) or not np.isfinite(vectors).all():
                raise PredictStop("model returned incomplete or nonfinite Qwen bin-token logits")
            native.update(zip(ids, vectors.tolist(), strict=True))
    return np.concatenate(primary) if primary else np.zeros((0, 12)), native


def score_in_order(model, prompts: dict, dev_ids: set, qwen: bool, batch_scope=nullcontext):
    """Keep the original dev batch boundaries, including rule-inert context rows."""
    import numpy as np
    from r1.c3.train import sft

    dev = {pid: prompts[pid] for pid in sorted(dev_ids)}
    other = {pid: prompts[pid] for pid in sorted(prompts.keys() - dev_ids)}
    ordered = dev | other
    pieces, native = [], {}
    for batch in (dev, other):
        if not batch:
            continue
        if qwen:
            logits, bins = qwen_logits(model, batch, batch_scope)
            native.update(bins)
        else:
            ordered_batch = list(batch.values())
            blocks = []
            for i in range(0, len(ordered_batch), DEV_BATCH):
                block = ordered_batch[i:i + DEV_BATCH]
                with batch_scope(len(block)):
                    blocks.append(sft.predict_logits(model, block, batch_size=DEV_BATCH))
            logits = np.concatenate(blocks)
        pieces.append(logits)
    return ordered, np.concatenate(pieces) if pieces else np.zeros((0, 12)), native


def check_attempt(arm_root: Path, attempt: int, authority: dict, arm: str) -> Path:
    first = safe_path(arm_root / "attempt-01")
    out = safe_path(arm_root / f"attempt-{attempt:02d}")
    if out.exists():
        raise PredictStop("attempt directory already exists")
    if attempt == 2:
        if any(safe_path(first / name).exists() for name in ("complete.json", "predictions.json")):
            raise PredictStop("an arm with prediction output cannot be retried")
        prior = json.loads(safe_path(first / "lease-receipt.json").read_bytes())
        # Published main may advance for unrelated work between the two attempts.
        identity = {key: value for key, value in authority.items() if key != "published_main"}
        prior_identity = {key: value for key, value in prior.get("authority", {}).items() if key != "published_main"}
        if (prior_identity != identity or prior.get("arm") != arm or prior.get("attempt") != 1
                or prior.get("stop_class") != "infrastructure" or not prior.get("stop")
                or not prior.get("card_loss")):
            raise PredictStop("attempt 02 requires a recorded infrastructure STOP for this arm")
    return out


@contextmanager
def prediction_lease(config, uuid, arm, attempt, authority, *, run_id=RUN_ID):
    from r1.c3.train import run
    from r1.scripts.htcondor.trackp_p4 import p4_direct

    run_root = safe_path(PHASE2_ROOT / run_id)
    run_root.mkdir(mode=0o700, exist_ok=True)
    arm_root = safe_path(run_root / arm)
    arm_root.mkdir(mode=0o700, exist_ok=True)
    with safe_path(arm_root / "attempt.lock").open("a") as arm_lock:
        try:
            fcntl.flock(arm_lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise PredictStop("another process holds this arm's attempt lock") from None
        out = check_attempt(arm_root, attempt, authority, arm)
        index, _ = run._leased_card(uuid, os.environ["CUDA_VISIBLE_DEVICES"])
        lock_path = Path(config["direct"]["lock_dir"]) / f"gpu{index}.lock"
        with run.gpu_lease(f"{run_id}/{arm}/{out.name}", lock_path=lock_path,
                           log_path=safe_path(arm_root / "gpu-admissions.jsonl"),
                           status_text="", check_processes=False):
            started = time.monotonic()
            try:
                device = p4_direct.query_card(index)
            except p4_direct.Refusal as exc:
                raise PredictStop(str(exc)) from exc
            if (device["uuid"] != uuid or device["name"] != config["gpu"]["name"]
                    or device["compute_capability"] != config["gpu"]["compute_capability"]
                    or device["memory_free_mib"] is None
                    or device["memory_free_mib"] < int(config["direct"]["min_free_mib"])):
                raise PredictStop("leased Ada card differs from the reviewed class or free-memory floor")
            run._check_cuda_card(uuid)
            receipt = {"device": device, "start_utc": run.utcnow(), "authority": authority,
                       "arm": arm, "attempt": attempt, "other_processes_start": run.foreign_compute_processes(uuid),
                       "stop": None, "stop_class": None}
            out.mkdir(mode=0o700)
            try:
                (out / "lease-start.json").write_bytes(json_bytes(receipt))
                yield out, receipt
                run._check_cuda_card(uuid)
                receipt["other_processes_end"] = run.foreign_compute_processes(uuid)
            except BaseException as exc:
                receipt.update(stop=str(exc) or type(exc).__name__, stop_class="protocol")
                if isinstance(exc, RuntimeError):
                    try:
                        current = p4_direct.query_card(index)
                        if current["uuid"] != uuid:
                            raise run.TrackPStop("leased GPU UUID disappeared from the admitted slot")
                        run._check_cuda_card(uuid)
                    except (p4_direct.Refusal, run.TrackPStop) as card_exc:
                        receipt.update(stop_class="infrastructure", card_loss=str(card_exc))
                try:
                    receipt["other_processes_end"] = run.foreign_compute_processes(uuid)
                except run.TrackPStop as obs_exc:
                    receipt["occupancy_error"] = str(obs_exc)
                raise
            finally:
                receipt.update(end_utc=run.utcnow(), held_device_hours=(time.monotonic() - started) / 3600)
                (out / "lease-receipt.json").write_bytes(json_bytes(receipt))


def load_arm(inputs: dict, arm: str) -> tuple[dict, dict]:
    entry = inputs["arms"][arm]
    pin = json.loads(checked(relative(ROOT, entry["pin"]["path"]), entry["pin"]["sha256"]))
    preselect = checked(relative(ROOT, entry["preselect"]["path"]), entry["preselect"]["sha256"])
    selected = pin["sources"]["selection"]
    selection = json.loads(checked(relative(ROOT, selected["path"]), selected["sha256"]))
    if preselect != json_bytes(preselect_record(pin, selection)):
        raise PredictStop("PRE-SELECT artifact differs from the committed selection")
    if pin["freeze_arm"] != arm or pin["schema"] != "trackp_p4_arm_pin/v3":
        raise PredictStop("arm pin identity differs from the declared roster")
    split = inputs["split"]
    split_path = relative(ROOT, split["path"])
    checked(split_path, split["sha256"])
    return pin, p3_split.assignment(p3_split.load(split_path))


def dev_projection_path(arm: str) -> Path:
    return safe_path(PHASE2_ROOT / DEV_RUN / "prompts" / f"{arm}.json")


def prepare_dev_projection(arm: str, inputs: dict) -> dict:
    pin, assign = load_arm(inputs, arm)
    path = dev_projection_path(arm)
    path.parent.parent.mkdir(mode=0o700, exist_ok=True)
    path.parent.mkdir(mode=0o700, exist_ok=True)
    raw = json_bytes(stage_dev_prompts(PHASE2_ROOT, pin, assign))
    if path.exists():
        checked(path, sha(raw))
    else:
        with path.open("xb") as stream:
            stream.write(raw)
    return {"arm": arm, "dev_prompts_sha256": sha(raw)}


def kernel_settings(inputs: dict, source_arm: str):
    from r1.scripts.htcondor.trackp_p4 import p4_predict_kernels as kernels

    source_pin, _ = load_arm(inputs, source_arm)
    source_grid, = source_pin["grid"]
    cal = source_pin["sources"]["calibration_complete"]
    calibrated = json.loads(checked(relative(ROOT, cal["path"]), cal["sha256"]))
    source = inputs["kernel_settings"][source_arm]
    expected = {"arm": source_arm, "best_tree_sha256": source_grid["best_tree_sha256"],
                "temperature_sha256": source_grid["temperature_sha256"],
                "reference_logits_sha256": inputs["kernel_reference_logits"][source_arm],
                "reference_predictions_sha256": calibrated["predictions_sha256"]}
    settings, identity = kernels.checked_settings(ROOT, source, expected)
    return source, settings, identity, source_pin


def execute(args, authority: dict, inputs: dict) -> dict:
    from r1.scripts.htcondor.trackp_p4 import p4_a5_replay_probe as probe, p4_predict_kernels as kernels
    from r1.c3.train import run, serialize
    from r1.scripts import trackp

    arm = args.arm
    measure = args.dev_replay_only
    capture = args.capture_kernel_pins
    kernels.check_environment()
    pin, assign = load_arm(inputs, arm)
    source_arm = kernels.SOURCE_BY_BASE[pin["arm"]]
    if capture:
        settings = None
    else:
        source, settings, identity, source_pin = kernel_settings(inputs, source_arm)
        if (arm in FULL and source_arm != arm) or any(
            pin[key] != source_pin[key] for key in ("arm", "head_form", "staged_weights_sha256", "host_config_sha256")
        ):
            raise PredictStop("model or host differs from the reviewed kernel settings source")
    entry = inputs["arms"][arm]
    assets, harness = safe_path(args.assets), safe_path(args.harness)
    if os.environ.get("AR_HARNESS_ROOT") != str(harness):
        raise PredictStop("AR_HARNESS_ROOT must name the reviewed harness checkout")
    offline = {"HF_HOME": str(assets / "hf"), "HF_HUB_OFFLINE": "1", "TRANSFORMERS_OFFLINE": "1"}
    if any(os.environ.get(key) != value for key, value in offline.items()):
        raise PredictStop("use the staged tokenizer cache with offline Hugging Face access")
    uuid = os.environ.get("CUDA_VISIBLE_DEVICES", "")
    if not run.GPU_UUID.fullmatch(uuid):
        raise PredictStop("set CUDA_VISIBLE_DEVICES to one Ada GPU UUID before starting Python")
    checked(ROOT / P4.HOST_CONFIG, pin["host_config_sha256"])
    config, runtime = P4.assets_and_runtime(SimpleNamespace(caller=ROOT, assets=assets, harness=harness),
                                           {"host_config_sha256": pin["host_config_sha256"]})
    checkpoint, temperature = verify_pin(ROOT, PHASE2_ROOT, pin, config, assets)
    if arm in QWEN_ARMS:
        implementation = inputs["secondary_qwen_bin_tokens"]["implementation"]
        checked(relative(ROOT, implementation["path"]), implementation["sha256"])

    if measure:
        prompts, rows, ids = load_dev_prompts(dev_projection_path(arm), args.dev_prompts_sha256, pin, assign)
        dev_reference = read_dev_reference(pin, ids)
        if dev_reference[0].keys() != ids:
            raise PredictStop("staged development projection and phase-2 calibration cover different rows")
        prompt_pins = {"dev_prompts_sha256": args.dev_prompts_sha256}
    else:
        replay_root = safe_path(args.replay_root)
        if P4.git(replay_root, "rev-parse", "HEAD").decode().strip() != P4.CALLER:
            raise PredictStop("sweep-2 replay requires the original phase-2 caller checkout")
        source = inputs["tables"]["sweep2"]
        t0, _ = table("sweep2", source)
        t1, build = table("g5", inputs["tables"]["g5"])
        rows = arm_rows(t0, t1, arm, assign, entry["n_predictions"])
        dev_reference = (read_dev_reference(pin, {row["proposal_id"] for row in rows
                                                 if B._instance(row, assign)[1] == "dev"})
                         if arm in FULL else None)
        dev_ids = set(dev_reference[0]) if dev_reference else set()
        prompts, prompt_pins = prompts_for(rows, t0, t1, build, source, replay_root,
                                         serialize.pool_tokenizers(local_files_only=True), dev_ids)

    dev_ids = set(dev_reference[0]) if dev_reference else set()
    dev_prompt_sha = (sha(json_bytes({pid: SD.prompt_to_dict(prompts[pid]) for pid in sorted(dev_ids)}))
                      if dev_reference else None)
    if not capture and dev_reference and identity["dev_prompt_sha256"] != dev_prompt_sha:
        raise PredictStop("dev prompts differ from the kernel settings source")
    if measure:
        seal = checked(ROOT / probe.SEAL, probe.SEAL_SHA256)
        raw_reference, logits_sha = probe.sealed_logits(pin, seal, phase2_root=PHASE2_ROOT,
                                                       expected=inputs["kernel_reference_logits"][arm])
    run_id = (KERNEL_CAPTURE_RUN if capture else PINNED_DEV_RUN) if measure else RUN_ID
    authority = {**authority, "run_id": run_id}
    tolerance = DEV_REPLAY_ATOL if measure else authority["dev_replay_tolerance"]
    with prediction_lease(config, uuid, arm, args.attempt, authority, run_id=run_id) as (out, lease):
        args_model = SimpleNamespace(base=pin["arm"], tiny=False, head_form=pin["head_form"])
        model, _, _, _ = trackp._build(args_model, config)
        model.load(checkpoint)
        from triton.runtime.autotuner import Autotuner, Heuristics

        batches = kernels.KernelBatches(Autotuner, Heuristics, settings)
        trace_path = out / "autotune.stdout"
        with trace_path.open("x", encoding="utf-8") as trace, redirect_stdout(trace):
            ordered, logits, native = score_in_order(model, prompts, dev_ids, arm in QWEN_ARMS, batches.batch)
        trace_result = kernels.check_trace(trace_path, capture=capture)
        if measure:
            trace_result["gpu_isolation"] = probe.gpu_check(uuid)
        result = predictions(rows, ordered, logits, temperature)
        replay = (compare_dev_replay(result["predictions"], *dev_reference, tolerance, measure=measure)
                  if dev_reference else None)
        extra = {"kernel_replay": {"source_arm": source_arm, "observed": batches.observed, **trace_result}}
        if measure:
            metrics = probe.summarize_logits(logits, raw_reference, len(dev_ids))
            extra["kernel_replay"].update(reference_logits_sha256=logits_sha, **metrics)
        if capture:
            if (metrics["bit_identical_rows"] != len(dev_ids) or replay["max_abs_error"] != 0
                    or not all(batches.observed.values())):
                raise PredictStop("kernel capture did not reproduce all sealed dev logits across full and tail batches")
            kernel_record = {"schema": kernels.SCHEMA, "binding": kernels.binding(pin, logits_sha, dev_prompt_sha,
                                                                                   dev_reference[1]),
                             "n_rows": len(dev_ids), "bit_identical_rows": metrics["bit_identical_rows"],
                             "settings": batches.observed, **trace_result}
            raw = json_bytes(kernel_record)
            (out / "kernel-settings.json").write_bytes(raw)
            extra["kernel_replay"]["settings_sha256"] = sha(raw)
        else:
            extra["kernel_replay"].update(settings_sha256=source["sha256"], assignments=settings)
        if replay is not None:
            replay["dev_prompt_sha256"] = dev_prompt_sha
            extra["dev_replay"] = replay
        if not measure:
            raw = json_bytes(result)
            (out / "predictions.json").write_bytes(raw)
            extra["predictions_sha256"] = sha(raw)
            if arm in QWEN_ARMS:
                inert = {row["proposal_id"] for row in rows if AF.is_noop(row)}
                secondary = {"schema": "trackp_p4_qwen_bin_logits/v1", "inert_proposal_ids": sorted(inert),
                             "logits": {pid: values for pid, values in native.items() if pid not in inert}}
                native_raw = json_bytes(secondary)
                (out / "qwen-bin-logits.json").write_bytes(native_raw)
                extra["qwen_bin_logits_sha256"] = sha(native_raw)
    run_pin, = pin["grid"]
    receipt = {"schema": "trackp_p4_dev_replay_measurement/v1" if measure else "trackp_p4_predict_only_receipt/v1",
               "authority": authority, "arm": arm, **entry, **prompt_pins, **extra, "run_pin": run_pin,
               "runtime": runtime, "lease": lease, "staged_weights_sha256": pin["staged_weights_sha256"]}
    if measure:
        passage = replay["max_abs_error"] <= DEV_REPLAY_ATOL
        receipt.update(within_ceiling=passage, batch_size=DEV_BATCH)
        P4.write(out / "complete.json", receipt)
        if not passage:
            raise PredictStop(f"development engineering replay exceeded {DEV_REPLAY_ATOL:g}; see aggregate receipt")
        return {"arm": arm, **replay, "dev_prompts_sha256": args.dev_prompts_sha256, "batch_size": DEV_BATCH}
    receipt.update(n_predictions=len(rows), missing_for_gate=[])
    P4.write(out / "complete.json", receipt)
    return {key: receipt[key] for key in ("arm", "n_predictions", "predictions_sha256")}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    sub = parser.add_subparsers(dest="operation", required=True)
    sub.add_parser("authorize")
    prepare = sub.add_parser("prepare-dev-replay", allow_abbrev=False)
    prepare.add_argument("--arm", choices=sorted(FULL), required=True)
    score = sub.add_parser("predict", allow_abbrev=False)
    score.add_argument("--arm", choices=sorted(ARMS), required=True)
    score.add_argument("--attempt", type=int, choices=(1, 2), required=True)
    for arg in ("assets", "harness"):
        score.add_argument(f"--{arg}", type=Path, required=True)
    score.add_argument("--replay-root", type=Path)
    score.add_argument("--dev-replay-only", action="store_true")
    score.add_argument("--dev-prompts-sha256")
    score.add_argument("--capture-kernel-pins", action="store_true")
    args = parser.parse_args(argv)
    try:
        if not sys.flags.isolated or not sys.dont_write_bytecode:
            raise PredictStop("invoke with Python -IB")
        measure = args.operation == "predict" and args.dev_replay_only
        engineering = measure or args.operation == "prepare-dev-replay"
        if args.operation == "predict":
            if args.capture_kernel_pins and (not measure or args.arm == "A5"):
                raise PredictStop("kernel capture is dev-only for the three full arms awaiting configs")
            if measure:
                if (args.arm not in FULL or args.replay_root is not None
                        or not P4.SHA256.fullmatch(args.dev_prompts_sha256 or "")):
                    raise PredictStop("dev-replay-only requires a full arm and the staged dev projection digest")
            elif args.replay_root is None or args.dev_prompts_sha256 is not None:
                raise PredictStop("signed prediction requires the phase-2 replay root")
        authority = dev_scope(ROOT, published_main()) if engineering else authorize()
        inputs = json.loads(checked(ROOT / INPUTS, authority["inputs_sha256"]))
        if (inputs["schema"] != "trackp_p4_predict_only_inputs/v1" or set(inputs["arms"]) != ARMS
                or set(inputs["tables"]) != {"sweep2", "g5"}):
            raise PredictStop("the signed inputs manifest has an unexpected schema or roster")
        verify_inference_code(ROOT)
        verify_coverage_binding(ROOT, inputs)
        if set(inputs["secondary_qwen_bin_tokens"]["source_arms"]) != QWEN_ARMS:
            raise PredictStop("Qwen bin-token readout roster differs from the signed inputs")
        if set(inputs["kernel_settings"]) != FULL or set(inputs["kernel_reference_logits"]) != FULL:
            raise PredictStop("kernel settings source roster differs from the four full arms")
        if not engineering:
            for arm in sorted(FULL):
                kernel_settings(inputs, arm)
        if args.operation == "prepare-dev-replay":
            result = prepare_dev_projection(args.arm, inputs)
        elif args.operation == "predict":
            result = execute(args, authority, inputs)
        else:
            result = authority
        print(json.dumps(result, sort_keys=True))
    except (ValueError, KeyError, TypeError, OSError, RuntimeError, subprocess.SubprocessError) as exc:
        # Keep potentially proposal-level error context in the private job log.
        print(f"STOP: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
