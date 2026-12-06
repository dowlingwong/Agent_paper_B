"""One authorized P.4 phase-2 operation per invocation. Run with Python -IB.

This script lives in the signed launch checkout. The data caller and all
training primitives are imported from the separate preflighted checkout.
"""
from __future__ import annotations

import argparse
import contextlib
import fcntl
import pwd
import hashlib
import itertools
import json
import math
import os
from pathlib import Path
import re
import socket
import subprocess
import sys
import time

HERE = Path(__file__).resolve()
LAUNCH_ROOT = HERE.parents[4]
SPEC_PATH = "r1/scripts/htcondor/trackp_p4/p4_phase2_spec_20261206.json"
DATA_SPEC = "docs/r1/proposals/trackp_p4_phase2_20261206/DATA_SPEC.json"
SIGNERS = "docs/r1/keys/allowed_signers"
RUN_ID = "trackp-p4-p2-a5-20261206-a"
CALLER = "a951e25c430c5626786829f87417dbf76c32fe60"
HARNESS = "897d83c8efa364ec2fdd37288241cc42e01d7274"
READINGS = "docs/r1/authorizations/T1_G5_READINGS_AMENDMENT_20261206.md"
HOST_CONFIG = "r1/scripts/configs/trackp_ada_v1.json"
SFT_CONFIG = "r1/scripts/configs/trackp_sft.json"
NOTE_PATH = r"docs/r1/authorizations/trackp_p4_phase2_[0-9]{8}\.md"
VARIANTS = ("pooled", "sweep2_only")
KEV = ("kev-0.8b", "kev-4b")
ARMS = (*KEV, "qwen3.5-0.8b-base", "qwen3.5-4b-base")
FOLDS = ("full", "node:digits_mlp", "node:openml_breast_w", "node:openml_climate",
         "node:openml_credit_approval", "node:openml_ionosphere", "node:openml_sonar",
         "node:tabular_mlp", "suite:MLAgentBench", "suite:MLGym")
RATES = (1e-5, 3e-5, 1e-4)
SEEDS = (0, 1, 2)
LEARNING = (250, 500, 1000, 2000)
STOPPED_FOLD = "suite:autoresearch"
SHA256 = re.compile(r"[0-9a-f]{64}")
COMMIT = re.compile(r"[0-9a-f]{40}")


class LaunchStop(ValueError):
    """Refuse an operation whose authorization or inputs cannot be verified."""


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args], stderr=subprocess.DEVNULL, timeout=30)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def write(path, value):
    raw = json.dumps(value, indent=1, sort_keys=True, allow_nan=False) + "\n"
    if path.name == "complete.json":
        pending = path.with_name("complete.pending.json")
        with pending.open("x", encoding="utf-8") as out:
            out.write(raw)
        pending.rename(path)
    else:
        with path.open("x", encoding="utf-8") as out:
            out.write(raw)


def grid(fold):
    return itertools.product(VARIANTS, ARMS if fold == "full" else KEV, RATES, SEEDS)


def launch_spec(path):
    raw = path.read_bytes()
    spec = json.loads(raw)
    expected = {"schema", "launcher_commit", "paper_commit", "run_id", "harness_commit",
                "data_spec_sha256", "preflight_sha256", "readings_sha256", "host_config_sha256",
                "sft_config_sha256", "stage_reporting_threshold_gpu_hours"}
    if (set(spec) != expected or spec["schema"] != "trackp_p4_phase2_launch/v1"
            or spec["paper_commit"] != CALLER or spec["harness_commit"] != HARNESS
            or spec["run_id"] != RUN_ID or not COMMIT.fullmatch(spec["launcher_commit"])
            or type(spec["stage_reporting_threshold_gpu_hours"]) is not int
            or spec["stage_reporting_threshold_gpu_hours"] != 255
            or any(not SHA256.fullmatch(spec[k]) for k in expected if k.endswith("_sha256"))):
        raise LaunchStop("launch spec differs from the reviewed phase-2 schema or scope")
    return spec, digest(raw)


def checked_bytes(path, expected):
    if path.resolve() != path.absolute() or not path.is_file():
        raise LaunchStop(f"expected a regular, unaliased file at {path}")
    raw = path.read_bytes()
    if digest(raw) != expected:
        raise LaunchStop(f"SHA-256 differs at {path}")
    return raw


def verify_signed_checkout(root, spec, spec_sha, published):
    head = git(root, "rev-parse", "HEAD").decode().strip()
    parent = spec["launcher_commit"]
    if git(root, "rev-list", "--parents", "-1", head).decode().split() != [head, parent]:
        raise LaunchStop("launch checkout must be the one-parent project-signed spec commit")
    if git(root, "diff-tree", "-r", "--no-commit-id", "--name-status", parent, head).decode().splitlines() != [
            f"A\t{SPEC_PATH}"]:
        raise LaunchStop("the project-signed commit must add the launch spec alone")
    if (git(root, "status", "--porcelain", "--untracked-files=no")
            or digest(git(root, "show", f"{head}:{SPEC_PATH}")) != spec_sha):
        raise LaunchStop("launch checkout or spec bytes differ from the committed pin")
    git(root, "merge-base", "--is-ancestor", head, published)
    signer_path = root / SIGNERS
    signer_bytes = git(root, "show", f"{published}:{SIGNERS}")
    if signer_path.resolve() != signer_path or signer_path.read_bytes() != signer_bytes:
        raise LaunchStop("project public signers differ from published main")
    git(root, "-c", "gpg.format=ssh", "-c", f"gpg.ssh.allowedSignersFile={signer_path}", "verify-commit", head)
    return head


def authorize(args, spec, spec_sha):
    from r1.c3.audit import _key_block
    from r1.c3.train import p4_phase2 as data

    path = LAUNCH_ROOT / DATA_SPEC
    data_spec, data_sha = data._spec(path, preflight=False)
    if data_sha != spec["data_spec_sha256"] or data_spec["paper_commit"] != CALLER:
        raise LaunchStop("data spec differs from the launch binding")
    checked_bytes(path, data_sha)
    data.refuse_sealed(args.preflight, args.preflight.resolve())
    checked_bytes(args.preflight, spec["preflight_sha256"])
    authority = data._authority(args.caller, CALLER)
    data._authorize(args.caller, authority, data_sha, data_spec, args.preflight)
    published = authority["published_main"]
    # A separate clone may lack the exact object that the data caller fetched.
    git(LAUNCH_ROOT, "fetch", "--no-tags", "--no-recurse-submodules", "--no-write-fetch-head",
        "--refmap=", "origin", published)
    head = verify_signed_checkout(LAUNCH_ROOT, spec, spec_sha, published)
    plan = git(args.caller, "show", f"{published}:docs/r1/PLAN.md").decode()
    [decision] = [value for row, value in data.release.author_rows(plan) if row == data.LAUNCH_ROW]
    note_path = re.search(r"`(" + NOTE_PATH + r")`", decision).group(1)
    note = _key_block(git(args.caller, "show", f"{published}:{note_path}").decode())
    expected = {"run_id": RUN_ID, "spec_sha256": spec_sha, "project_signed_launch_commit": head,
                "phase2_second_guard_preflight_sha256": spec["preflight_sha256"],
                "g5_readings_amendment_sha256": spec["readings_sha256"],
                "stage_reporting_threshold_gpu_hours": str(spec["stage_reporting_threshold_gpu_hours"])}
    if any(note.get(key) != value for key, value in expected.items()):
        raise LaunchStop("signed note differs from the exact launch binding")
    # The pinned data guard treats the readings digest as textual. Validate it here too.
    if digest(git(args.caller, "show", f"{published}:{READINGS}")) != spec["readings_sha256"]:
        raise LaunchStop("published G.5 readings amendment differs from the launch binding")
    return data_spec, {"spec_sha256": spec_sha, "project_signed_launch_commit": head, "published_main": published}


def assets_and_runtime(args, spec):
    from r1.scripts.htcondor.trackp_p4 import p4_lib as p4
    from r1.c3.train import p4_phase1, run

    config = json.loads(checked_bytes(args.caller / HOST_CONFIG, spec["host_config_sha256"]))
    try:
        want = p4.ada_venv_config(config["direct"])
    except p4.Stop as exc:
        raise LaunchStop(str(exc)) from exc
    if (socket.gethostname().split(".")[0] != config["direct"]["hostname"] or pwd.getpwuid(os.geteuid()).pw_name != "zli538"
            or os.geteuid() == 0 or sys.executable != want["python"]
            or ".".join(map(str, sys.version_info[:3])) != want["version"]
            or sys.prefix != str(Path(want["python"]).parent.parent)):
        raise LaunchStop("expected the attested non-root Ada account and Track P runtime")
    if (git(args.harness, "rev-parse", "HEAD").decode().strip() != HARNESS
            or git(args.harness, "status", "--porcelain")):
        raise LaunchStop("prompt replay harness is dirty or does not match the reviewed pin")
    environment = run.check_environment(config)
    lock = args.caller / p4.ENV3_FREEZE
    installed = subprocess.check_output(["uv", "pip", "freeze", "--python", sys.executable], text=True, timeout=600)
    try:
        freeze = p4_phase1.check_env3_freeze(installed, checked_bytes(lock, p4.ENV3_FREEZE_SHA256).decode())
    except p4_phase1.P4Stop as exc:
        raise LaunchStop(str(exc)) from exc
    if freeze["status"] != "identical" or freeze["sha256_sorted"] != p4.ENV3_FREEZE_SORTED_SHA256:
        raise LaunchStop("the Ada package lock differs from the phase-1 runtime")
    from huggingface_hub import constants
    from r1.c3.train.serialize import POOL

    try:
        tokens = p4.tokenizer_record(args.assets, json.dumps({"hub_cache": constants.HF_HUB_CACHE, "pool": POOL}))
        host = p4.host_identity()
    except p4.Stop as exc:
        raise LaunchStop(str(exc)) from exc
    return config, {"host": host, "python": sys.executable, "runtime_sha256": digest(Path(sys.executable).read_bytes()),
                    "freeze": freeze, "environment": environment, "tokenizers": tokens}


def model_config(arm, config, assets, caller):
    import yaml
    from r1.c3.train.trainer import sha256_file
    from r1.scripts.htcondor.trackp_p4.p4_lib import ARMS as model_keys

    registry = yaml.safe_load((caller / "r1/c3/train/registry.yaml").read_text())["models"]
    base = config["bases"][arm]
    weights = {}
    for key in filter(None, model_keys[arm]):
        folder = assets / "models" / key
        pins = registry[key]["files"]
        observed = {file.name for file in folder.iterdir()}
        if observed != set(pins):
            raise LaunchStop(f"staged model files differ from the registry for {key}")
        for name, pin in pins.items():
            path = folder / name
            if (path.resolve() != path or not path.is_file()
                    or path.stat().st_size != pin["size"] or sha256_file(path) != pin["sha256"]):
                raise LaunchStop(f"staged model differs from registry for {key}/{name}")
            weights[f"{key}/{name}"] = pin["sha256"]
    for field in ("local_path", "adapter_local_path"):
        if field in base:
            base[field] = str(assets / base[field])
    return weights


def data_binding(data_dir, spec, binding, variant, fold):
    from r1.c3.train import p4_phase2 as data

    manifest, sha = data._json(data_dir / "sft_data.json")
    receipt, _ = data._json(data_dir.parent / "build-receipt.json")
    verify_selection({"launch": receipt["launch"], "fold": fold}, binding, fold)
    phase = manifest["phase2"]
    expected = {"data_spec_sha256": spec["data_spec_sha256"], "paper_commit": CALLER,
                "variant": variant, "fold": fold}
    if (receipt["manifest_sha256"] != sha or manifest["label_status"] != data.PHASE2_LABEL
            or any(phase.get(key) != value for key, value in expected.items())):
        raise LaunchStop("SFT manifest differs from the authorized data scope")
    return manifest, sha


def head_form(arm):
    return "softmax12" if arm in KEV else "linear12"


def run_name(arm, rate, seed):
    return f"{arm}-lr{rate:g}-s{seed}"


def completed_attempt(cell):
    completed = sorted(path.parent for path in cell.glob("attempt-*/complete.json") if path.is_file())
    if len(completed) != 1:
        raise LaunchStop(f"expected exactly one sealed fit attempt at {cell}")
    return completed[0]


def fit_attempt(args, spec, binding, group, cell, assets):
    cell.mkdir(parents=True, exist_ok=True)
    if cell.resolve() != cell:
        raise LaunchStop("use an unaliased grid-cell path")
    with (cell / "fit.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if any(cell.glob("attempt-*/complete.json")):
            raise LaunchStop("grid cell already has a completed fit")
        fit(args, spec, binding, group, cell / f"attempt-{args.attempt}", assets)


def checkpoint_digest(run):
    from r1.c3.train.model import MANIFEST
    from r1.c3.train.p4_phase2 import _json
    from r1.c3.train.trainer import sha256_file

    root = run / "stage_s/best"
    record, sha = _json(root / MANIFEST)
    files = record["files"]
    if not files or any(
        not SHA256.fullmatch(pin)
        or (root / f).resolve() != (root / f).absolute()
        or not (root / f).resolve().is_relative_to(root)
        or sha256_file(root / f) != pin
        for f, pin in files.items()
    ):
        raise LaunchStop("selected checkpoint files differ from their record")
    return sha


@contextlib.contextmanager
def fit_lease(config, gpu, out):
    import torch
    from r1.c3.train import run
    from r1.scripts.htcondor.trackp_p4 import p4_direct

    visible = os.environ.get("CUDA_VISIBLE_DEVICES")
    index, uuid = run._leased_card(gpu, visible)
    lock_dir = Path(config["direct"]["lock_dir"])
    lock_path = lock_dir / f"gpu{index}.lock"
    log = []
    with run.gpu_lease(f"{RUN_ID}/{out.parent.name}/{out.name}", lock_path=lock_path,
                       log_path=out / "gpu-lease.jsonl", run_log=log, status_text="", check_processes=False):
        started = time.monotonic()
        recorded = {"gpu_index": index, "gpu_uuid": uuid, "lock": str(lock_path), "start_utc": run.utcnow()}
        error = None
        try:
            card = p4_direct.query_card(index)
            if (card["uuid"] != uuid or card["name"] != config["gpu"]["name"]
                    or card["compute_capability"] != config["gpu"]["compute_capability"]
                    or card["memory_free_mib"] is None
                    or card["memory_free_mib"] < int(config["direct"]["min_free_mib"])):
                raise LaunchStop("leased Ada card differs from the reviewed class or free-memory floor")
            recorded.update(device=card, other_processes_start=run.foreign_compute_processes(uuid))
            write(out / "lease-start.json", recorded)
            os.environ["CUDA_VISIBLE_DEVICES"] = uuid
            run._check_cuda_card(uuid)
            yield recorded
        except p4_direct.Refusal as exc:
            error = str(exc)
            raise LaunchStop(error) from exc
        except torch.OutOfMemoryError as exc:
            error = str(exc)
            recorded["stop_class"] = "arm"
            raise
        except BaseException as exc:
            error = str(exc) or type(exc).__name__
            recorded["stop_class"] = "pending_disposition"
            raise
        finally:
            if visible is None:
                os.environ.pop("CUDA_VISIBLE_DEVICES", None)
            else:
                os.environ["CUDA_VISIBLE_DEVICES"] = visible
            recorded.update(end_utc=run.utcnow(), held_device_hours=(time.monotonic() - started) / 3600,
                            stop=error)
            try:
                recorded["other_processes_end"] = run.foreign_compute_processes(uuid)
            except run.TrackPStop as exc:
                recorded["occupancy_error"] = str(exc)
                if error is None:
                    recorded["stop"] = str(exc)
                    raise
            finally:
                others = (recorded.get("other_processes_start", {}), recorded.get("other_processes_end", {}))
                if recorded.get("stop_class") == "arm":
                    if recorded.get("occupancy_error"):
                        recorded["stop_class"] = "pending_disposition"
                    elif any(state.get("count") for state in others):
                        recorded["stop_class"] = "infrastructure"
                write(out / "lease-receipt.json", recorded)



def fit(args, spec, binding, group, out, assets):
    from types import SimpleNamespace
    import numpy as np
    import torch
    from r1.c3.arms_freeze import tree_sha256
    from r1.c3.train import model, p4_phase1, p4_phase2, sft
    from r1.c3.train.trainer import seed_everything, sha256_file
    from r1.scripts import trackp

    data_dir = group / "data"
    manifest, data_sha = data_binding(data_dir, spec, binding, args.variant, args.fold)
    config, runtime = assets
    model_files = model_config(args.arm, config, args.assets, args.caller)
    lr = args.lr
    selection_sha = None
    if args.rows is not None:
        if args.fold != "full" or args.rows not in p4_phase1.lc_points(manifest["counts"]["train"], LEARNING):
            raise LaunchStop("learning-curve point must be below the full training count")
        selection, selection_sha = p4_phase2._json(group.parent / "selection.json")
        verify_selection(selection, binding, args.fold)
        chosen = selection["candidates"][f"{args.arm}/{args.variant}"]
        if chosen["data_sha256"] != data_sha or chosen["lr"] != lr:
            raise LaunchStop("learning-curve run differs from the selected full-grid rate or data")
    out.mkdir()
    if args.rows is not None:
        data_dir = out / "data"
        p4_phase1.lc_subset(group / "data", args.rows, data_dir)
        data_sha = sha256_file(data_dir / "sft_data.json")
    train, dev, dm = p4_phase2.load_training_data(data_dir, data_sha)
    protocol = json.loads(checked_bytes(args.caller / SFT_CONFIG, spec["sft_config_sha256"]))["train"]
    protocol = {**{k: v for k, v in protocol.items() if k != "comment"}, "temperature_scaling": False}
    checkpointing = args.arm in ("kev-4b", "qwen3.5-4b-base")
    protocol["gradient_checkpointing"] = checkpointing
    with fit_lease(config, args.gpu, out) as lease:
        seed_everything(args.seed)
        build_args = SimpleNamespace(base=args.arm, seed=args.seed, tiny=False, head_form=head_form(args.arm))
        forecaster, _, _, base = trackp._build(build_args, config)
        try:
            if checkpointing:
                forecaster.enable_gradient_checkpointing()
            if sha256_file(data_dir / "sft_data.json") != data_sha:
                raise LaunchStop("data manifest changed before training")
            sft.run_stage_s(
                forecaster, train, dev, out / "stage_s", protocol, lr=lr, seed=args.seed,
                head_params=model.new_head_parameters(forecaster), token_params=model.token_row_parameters(forecaster),
                data_sha256=data_sha, label_status=dm["label_status"],
            )
        finally:
            del forecaster
            if torch.cuda.is_initialized():
                torch.cuda.synchronize()
                torch.cuda.empty_cache()
    logits = np.load(out / "stage_s/pred_val_logits.npy", allow_pickle=False)
    if logits.shape != (len(dev), 12) or not np.isfinite(logits).all():
        raise LaunchStop("invalid or incomplete primary dev logits")
    preds = {"arm": args.arm, "seed": args.seed, "lr": lr, "variant": args.variant, "fold": args.fold,
             "checkpoint_sha256": checkpoint_digest(out), "data_sha256": data_sha,
             "selection_sha256": selection_sha, "calibration_sha256": None,
             "probabilities": dict(zip([r["proposal_id"] for r in dev], sft._softmax(logits).tolist(), strict=True))}
    write(out / "predictions.json", preds)
    pred_sha = sha256_file(out / "predictions.json")
    report = p4_phase2.suite_report(data_dir, data_sha, out / "predictions.json", pred_sha)
    write(out / "suites.json", report)
    steps = [json.loads(line) for line in (out / "stage_s/metrics.jsonl").read_text().splitlines()]
    step_hours = sum(row["step_s"] for row in steps if row["kind"] == "step") / 3600
    write(out / "complete.json", {"launch": binding, "source_data_sha256": dm["phase2"]["data_spec_sha256"],
                                 "learning_rows": args.rows, "base": base, "model_files": model_files,
                                 "runtime": runtime, "lease": lease, "step_gpu_hours": step_hours,
                                 "best_tree_sha256": tree_sha256(out / "stage_s/best"),
                                 "prediction_sha256": pred_sha, "suites_sha256": sha256_file(out / "suites.json")})


def verify_selection(selection, binding, fold):
    if (selection["fold"] != fold
            or selection["launch"]["spec_sha256"] != binding["spec_sha256"]
            or selection["launch"]["project_signed_launch_commit"] != binding["project_signed_launch_commit"]):
        raise LaunchStop("selection is for another launch or fold")


def choose_arms(candidates):
    from r1.c3.arms_freeze import choose

    groups = {}
    for name, result in candidates.items():
        arm, _ = name.split("/")
        groups.setdefault(arm, {})[name] = result
    kev = {name: result for arm in KEV for name, result in groups[arm].items()}
    primary = choose(kev)
    by_arm = {arm: choose(group) for arm, group in groups.items()}
    by_arm[primary.split("/")[0]] = primary
    return primary, by_arm


def select(spec, binding, root, fold):
    from statistics import mean
    from r1.c3.arms_freeze import tree_sha256
    from r1.c3.train import p4_phase2 as data
    from r1.c3.train.trainer import sha256_file

    candidates, scores, rosters = {}, {}, set()
    for variant, arm, rate, seed in grid(fold):
        group = root / variant
        run = completed_attempt(group / run_name(arm, rate, seed))
        seal, _ = data._json(run / "complete.json")
        manifest, sha = data_binding(group / "data", spec, binding, variant, fold)
        verify_selection({"fold": fold, "launch": seal["launch"]}, binding, fold)
        pred, observed = data._json(run / "predictions.json")
        required = {"lr": rate, "seed": seed, "data_sha256": sha, "arm": arm, "variant": variant, "fold": fold,
                    "selection_sha256": None, "calibration_sha256": None}
        if (observed != seal["prediction_sha256"] or any(pred.get(key) != value for key, value in required.items())
                or pred["checkpoint_sha256"] != checkpoint_digest(run)):
            raise LaunchStop("fit inputs or selected checkpoint differ from the completed grid cell")
        report = data.suite_report(group / "data", sha, run / "predictions.json", observed)
        summary = report["aggregate"]
        score = summary["rps_skill"]
        if score is None or not math.isfinite(score):
            raise LaunchStop("PRE-SELECT has no finite equal-node dev skill")
        tree = tree_sha256(run / "stage_s/best")
        if sha256_file(run / "suites.json") != seal["suites_sha256"] or tree != seal["best_tree_sha256"]:
            raise LaunchStop("suite report or checkpoint tree differs from the completed grid cell")
        bases = manifest["phase2"]["base_rates"]
        excluded = set(summary["unscored_nodes"]) | (set(bases) - {row["node"] for row in report["strata"]
                                                               if row["n_dev"]})
        rosters.add((report["predup_primary_sha256"], tuple(sorted(excluded)),
                     digest(json.dumps(bases, sort_keys=True).encode())))
        scores.setdefault((arm, variant, rate), {})[seed] = score
        if seed == SEEDS[0]:
            candidates[(arm, variant, rate)] = {"data_sha256": sha, "checkpoint_sha256": pred["checkpoint_sha256"],
                                                "prediction_sha256": observed, "lr": rate, "seed": seed,
                                                "attempt": run.name, "best_tree_sha256": tree}
    if len(rosters) != 1:
        raise LaunchStop("PRE-SELECT grids disagree on common dev membership or excluded nodes")
    chosen = {}
    for arm, variant in itertools.product(ARMS if fold == "full" else KEV, VARIANTS):
        means = {rate: mean(scores[arm, variant, rate].values()) for rate in RATES}
        rate = min(RATES, key=lambda lr: (-means[lr], lr))
        chosen[f"{arm}/{variant}"] = {**candidates[arm, variant, rate], "mean_seed_scores": means,
                                     "score": means[rate], "pool": variant,
                                     "base_params": 4.0 if "4b" in arm else 0.8}
    primary, by_arm = choose_arms(chosen)
    primary_sha, excluded_nodes, base_rates_sha = rosters.pop()
    result = {"launch": binding, "fold": fold, "primary_dev_sha256": primary_sha, "excluded_nodes": excluded_nodes,
              "base_rates_sha256": base_rates_sha,
              "primary_kev": primary, "best_by_arm": by_arm, "candidates": chosen}
    write(root / "selection.json", result)


def calibrate(spec, binding, root, fold, arm):
    import numpy as np
    from r1.c3 import arms_freeze as af
    from r1.c3.train import p4_phase2 as data
    from r1.c3.train.trainer import sha256_file

    selection, selection_sha = data._json(root / "selection.json")
    verify_selection(selection, binding, fold)
    if arm not in selection["best_by_arm"]:
        raise LaunchStop("calibration requires a selected arm for this fold")
    name = selection["best_by_arm"][arm]
    _, variant = name.split("/")
    chosen = selection["candidates"][name]
    group = root / variant
    manifest, sha = data_binding(group / "data", spec, binding, variant, fold)
    run = completed_attempt(group / run_name(arm, chosen["lr"], chosen["seed"]))
    preds, pred_sha = data._json(run / "predictions.json")
    if (run.name != chosen["attempt"] or pred_sha != chosen["prediction_sha256"]
            or sha != chosen["data_sha256"] or checkpoint_digest(run) != chosen["checkpoint_sha256"]
            or af.tree_sha256(run / "stage_s/best") != chosen["best_tree_sha256"]):
        raise LaunchStop("calibration inputs differ from the uncalibrated selection")
    dev = [r for r in data._data_rows(group / "data", manifest) if r["split"] == "val"]
    probs = np.array([preds["probabilities"][r["proposal_id"]] for r in dev])
    targets = np.array([r["y"] for r in dev])
    noops = np.array([r["label_kind"] == "rule_noop" for r in dev])
    fit_rows = np.array([r["label_kind"] == "audit" for r in dev]) & (targets[:, 0] < 1 - 1e-9)
    cal = af.fit_calibration(probs[fit_rows], targets[fit_rows])
    cal |= {"selection_sha256": selection_sha, "source_predictions_sha256": pred_sha,
            "checkpoint_sha256": chosen["checkpoint_sha256"], "data_sha256": sha}
    out = run / "calibrated"
    out.mkdir()
    write(out / "temperature.json", cal)
    scaled = af.apply_calibration(probs, [{"noop": bool(flag)} for flag in noops], cal)
    scaled[noops] = [1.0, *([0.0] * 11)]
    preds |= {"selection_sha256": selection_sha, "calibration_sha256": sha256_file(out / "temperature.json"),
              "probabilities": dict(zip([r["proposal_id"] for r in dev], scaled.tolist(), strict=True))}
    write(out / "predictions.json", preds)
    pred_sha = sha256_file(out / "predictions.json")
    write(out / "suites.json", data.suite_report(group / "data", sha, out / "predictions.json", pred_sha))
    write(out / "complete.json", {"launch": binding, "selection_sha256": selection_sha,
                                 "best_tree_sha256": chosen["best_tree_sha256"],
                                 "temperature_sha256": preds["calibration_sha256"], "predictions_sha256": pred_sha,
                                 "suites_sha256": sha256_file(out / "suites.json")})


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=("roster", "authorize", "build", "fit", "select", "calibrate"))
    parser.add_argument("--caller", type=Path)
    parser.add_argument("--preflight", type=Path)
    parser.add_argument("--harness", type=Path)
    parser.add_argument("--assets", type=Path)
    parser.add_argument("--output-root", type=Path)
    parser.add_argument("--fold", choices=FOLDS)
    parser.add_argument("--variant", choices=VARIANTS)
    parser.add_argument("--arm", choices=ARMS)
    parser.add_argument("--lr", type=float, choices=RATES)
    parser.add_argument("--seed", type=int, choices=SEEDS)
    parser.add_argument("--rows", type=int, choices=LEARNING)
    parser.add_argument("--gpu")
    parser.add_argument("--attempt", help="distinct numeric ID for a fit attempt")
    args = parser.parse_args(argv)
    if args.operation == "roster":
        print(json.dumps({"grid": [[fold, *cell] for fold in FOLDS for cell in grid(fold)],
                          "learning": {"full_points_below_actual_train_count": LEARNING, "seeds": SEEDS},
                          "downstream_stop": STOPPED_FOLD}, indent=1))
        return 0
    try:
        if not sys.flags.isolated or not sys.dont_write_bytecode:
            raise LaunchStop("invoke the launcher with Python -IB")
        if args.caller is None or args.preflight is None:
            raise LaunchStop("caller checkout and final preflight receipt are required")
        args.caller, args.preflight = args.caller.absolute(), args.preflight.absolute()
        spec, spec_sha = launch_spec(LAUNCH_ROOT / SPEC_PATH)
        if (args.caller.resolve() != args.caller or args.caller == LAUNCH_ROOT
                or git(args.caller, "rev-parse", "HEAD").decode().strip() != CALLER
                or git(args.caller, "status", "--porcelain")):
            raise LaunchStop("use the separate clean preflighted data caller")
        sys.path.insert(0, str(args.caller))
        if args.assets is not None:
            args.assets = args.assets.resolve(strict=True)
            os.environ["HF_HOME"] = str(args.assets / "hf")
            os.environ.pop("HF_HUB_CACHE", None)
            os.environ.pop("HUGGINGFACE_HUB_CACHE", None)
        os.environ.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1",
                          PYTORCH_CUDA_ALLOC_CONF="expandable_segments:True")
        if args.harness is not None:
            args.harness = args.harness.resolve(strict=True)
            os.environ["AR_HARNESS_ROOT"] = str(args.harness)
        data_spec, binding = authorize(args, spec, spec_sha)
        if args.operation == "authorize":
            print(json.dumps(binding, sort_keys=True))
            return 0
        from r1.c3.analysis_guard import refuse_sealed
        from r1.c3.train import p4_phase2 as data

        os.umask(0o077)
        if args.output_root is None or args.fold is None:
            raise LaunchStop("provide the output root and an admitted fold")
        root = args.output_root.absolute()
        refuse_sealed(root, root.resolve())
        if root.resolve() != root:
            raise LaunchStop("use an unaliased output root")
        root = root / RUN_ID / args.fold.replace(":", "-")
        refuse_sealed(root, root.resolve())
        if root.resolve() != root:
            raise LaunchStop("use an unaliased run and fold path")
        if args.operation == "select":
            select(spec, binding, root, args.fold)
            return 0
        if args.operation == "calibrate":
            calibrate(spec, binding, root, args.fold, args.arm)
            return 0
        if not args.variant or args.assets is None or args.harness is None:
            raise LaunchStop("provide a variant, the pinned harness and staged assets")
        group = root / args.variant
        if group.resolve() != group:
            raise LaunchStop("use an unaliased variant path")
        if args.operation == "fit" and (args.gpu is None or not re.fullmatch(r"[0-9]{2,6}", args.attempt or "")
                or (args.variant, args.arm, args.lr, args.seed) not in grid(args.fold)):
            raise LaunchStop("fit requires one GPU, a distinct attempt ID and an exact admitted grid cell")
        assets = assets_and_runtime(args, spec)
        if args.operation == "build":
            if (group / "build-receipt.json").exists():
                raise LaunchStop("variant already has a build receipt")
            result = data.build_data(args.caller, data_spec, spec["data_spec_sha256"], args.variant,
                                     args.fold, group / "data", args.preflight)
            write(group / "build-receipt.json", {"launch": binding, **result})
            print(json.dumps(result, sort_keys=True))
        else:
            name = run_name(args.arm, args.lr, args.seed)
            if args.rows is not None:
                name += f"-n{args.rows}"
            fit_attempt(args, spec, binding, group, group / name, assets)
        return 0
    except (ValueError, KeyError, TypeError, OSError, subprocess.SubprocessError, RuntimeError) as exc:
        print(f"STOP: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
