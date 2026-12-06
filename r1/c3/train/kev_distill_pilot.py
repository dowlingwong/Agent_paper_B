"""Paired development SFT on a frozen Sweep 2 roster and training-only teacher forecasts."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import json
import hashlib
import math
from pathlib import Path
import time

import numpy as np
import torch

from r1.c3.train import losses, metrics, qwen4_pilot as P
from r1.c3.train.sft import predict_logits
from r1.c3.train.trainer import TrainConfig, Trainer, seed_everything, sha256_file
from r1.c3.train.types import BIN_OPTIONS, DecisionPrompt

SEEDS = (0, 1, 2)
KL_WEIGHT = 0.5
BASE_REVISION = "dc7cdfe2ee4154fa7e30f5b51ca41bfa40174e68"
ARMS = ("direct", "distill")


def roster(path, digest):
    record = json.loads(P.captured_bytes(path / "manifest.json", digest))
    if record["schema"] != "qwen4-kev-pilot/1" or record["release_receipt_sha256"] != P.SWEEP2_RECEIPT:
        raise ValueError("expected the frozen Sweep 2 forecast pilot roster")
    return record


def roster_rows(path, record, split, kind):
    filename = f"{split}.{kind}.jsonl"
    rows = P.read_rows(path / filename, record["files"][filename])
    if len(rows) != record["rows"][split]:
        raise ValueError(f"{filename}: unexpected number of rows")
    return rows


def decision_prompt(payload):
    if set(payload) != {"state", "proposal", "question", "options"} or tuple(payload["options"]) != BIN_OPTIONS:
        raise ValueError("invalid common Track P prompt projection")
    return DecisionPrompt(**(payload | {"options": tuple(payload["options"])}))


def _join(inputs, targets):
    by_id, target_by_id = P._indexed(inputs), P._indexed(targets)
    if by_id.keys() != target_by_id.keys():
        raise ValueError("input and target roster IDs differ")
    for pid, row in sorted(by_id.items()):
        if set(row) != {"proposal_id", "node", "instance", "prompt"}:
            raise ValueError(f"{pid}: unexpected model input fields")
        target = target_by_id[pid]
        if any(row[key] != target[key] for key in ("node", "instance")):
            raise ValueError(f"{pid}: target node or search start differs from model input")
        yield pid, decision_prompt(row["prompt"]), target


def paired_rows(inputs, targets, dev_inputs, teacher_rows):
    """Use the same audited examples with valid teacher forecasts for both training arms."""
    if any(set(row) != {"proposal_id", "node", "instance", "y"} for row in targets):
        raise ValueError("the training target has a field beyond the release-only projection")
    train, dev = P._indexed(inputs), P._indexed(dev_inputs)
    if train.keys() & dev.keys() or {r["instance"] for r in inputs} & {r["instance"] for r in dev_inputs}:
        raise ValueError("train/dev overlap")
    teacher, coverage = P.predictions(teacher_rows, set(train))
    paired = []
    for pid, prompt, target in _join(inputs, targets):
        if pid in teacher:
            paired.append({"proposal_id": pid, "prompt": prompt,
                           "y": torch.tensor(P.probability(target["y"]), dtype=torch.float32),
                           "teacher": torch.tensor(teacher[pid], dtype=torch.float32)})
    if not paired:
        raise ValueError("no aligned teacher targets on training rows")
    return paired, {"train_rows": len(inputs), "paired_rows": len(paired), "invalid_or_missing": coverage,
                    "paired_by_task": dict(Counter(train[pid]["node"] for pid in teacher)),
                    "exclusions": sorted(set(train) - teacher.keys())}


def student_loss(arm):
    if arm not in ARMS:
        raise ValueError(f"unknown student arm {arm!r}")

    def loss(out, rows):
        logits = out["belief_logits"].float()
        y = torch.stack([row["y"] for row in rows]).to(logits.device)
        value = losses.stage_s_loss(losses.softmax_probs(logits), y)
        if arm == "distill":
            teacher = torch.stack([row["teacher"] for row in rows]).to(logits.device)
            value = value + KL_WEIGHT * torch.nn.functional.kl_div(
                torch.log_softmax(logits, dim=-1), teacher, reduction="batchmean")
        return value

    return loss


def train_pair(pair, dev_inputs, out, seed, make, *, head_params):
    """Train matched fixed-length runs; emit dev forecasts only after each final checkpoint."""
    prompts = [decision_prompt(row["prompt"]) for row in dev_inputs]
    if not prompts:
        raise ValueError("empty dev roster")
    results = {}
    out.mkdir(parents=True, exist_ok=False)
    for arm in ARMS:
        start = time.monotonic()
        seed_everything(seed)
        model = make()
        cfg = TrainConfig(seed=seed, epochs=2, max_steps=math.ceil(len(pair) / 8), batch_size=8, grad_accum=2,
                          lr=3e-5, head_lr=3e-5)
        trainer = Trainer(model, pair, student_loss(arm), cfg, out / arm, head_params=head_params(model))
        result = trainer.train()
        train_duration = time.monotonic() - start
        if result["stopped_at"] != trainer.total_steps:
            raise ValueError(f"{arm}: unequal or incomplete optimizer schedule")
        logits = predict_logits(model, prompts)
        probs = torch.softmax(torch.as_tensor(logits, dtype=torch.float64), dim=-1).numpy()
        predictions = out / f"{arm}.dev.predictions.jsonl"
        P.write_rows(predictions, [
            {"proposal_id": r["proposal_id"], **({"probabilities": vec.tolist()} if np.isfinite(vec).all()
                                                 else {"invalid": "invalid_output"})}
            for r, vec in zip(dev_inputs, probs, strict=True)
        ])
        results[arm] = {"steps": trainer.total_steps, "train_seconds_including_setup": train_duration,
                        "total_seconds": time.monotonic() - start, "predictions_sha256": P.sha256(predictions),
                        "checkpoint": result["checkpoint"], "train_config_sha256": cfg.digest()}
        del trainer, model
    return results


def verify_checkpoint(root, checkpoint):
    manifest = checkpoint["best_manifest"]
    if manifest["name"] != "manifest.json":
        raise ValueError("unexpected Phase 1 checkpoint manifest name")
    pinned = json.loads(P.captured_bytes(root / manifest["name"], manifest["sha256"]))
    required = {"adapter/adapter_model.safetensors", "heads.safetensors"}
    if not required <= pinned["files"].keys():
        raise ValueError("frozen checkpoint lacks the native adapter or belief heads")
    files = []
    for path in sorted(root.rglob("*")):
        P._safe_path(path)
        if path.is_file():
            files.append((path.relative_to(root).as_posix(), sha256_file(path)))
    actual = dict(files)
    if any(actual.get(name) != digest for name, digest in pinned["files"].items()):
        raise ValueError("checkpoint file differs from its manifest")
    tree = hashlib.sha256("".join(f"{name}\0{digest}\n" for name, digest in files).encode()).hexdigest()
    if tree != checkpoint["best_tree_sha256"]:
        raise ValueError("checkpoint tree does not match the selected Phase 1 arm pin")


def _fit(args, manifest):
    from r1.c3.train.model import PointerWrapper, new_head_parameters
    from r1.c3.train.run import gpu_lease

    picked = manifest["kev_phase1"]["kev-0.8b"]
    checkpoint = picked["checkpoint"]["best_manifest"]
    if checkpoint["name"] != "manifest.json" or picked["base"]["base_revision"] != BASE_REVISION:
        raise ValueError("unexpected Phase 1 Kev-0.8B checkpoint/model format")
    verify_checkpoint(args.checkpoint, picked["checkpoint"])
    P._safe_path(args.base)
    base_manifest = json.loads(P.captured_bytes(args.base_manifest, args.base_manifest_sha256))
    staged = {key.split("/", 1)[1]: digest for key, digest in picked["staged_weights_sha256"].items()
              if key.startswith("qwen3.5-0.8b-base/")}
    if base_manifest["base_revision"] != BASE_REVISION or not staged or base_manifest["files"] != staged:
        raise ValueError("expected the Phase 1 base weight manifest")
    for name, digest in base_manifest["files"].items():
        if Path(name).name != name or sha256_file(P._safe_path(args.base / name)) != digest:
            raise ValueError(f"base weight file {name} differs from the Compute handoff")
    if set(base_manifest["files"]) != {p.name for p in args.base.iterdir()}:
        raise ValueError("base manifest does not cover every loading file")
    train = roster_rows(args.roster, manifest, "train", "inputs")
    targets = roster_rows(args.roster, manifest, "train", "targets")
    dev = roster_rows(args.roster, manifest, "dev", "inputs")
    teacher = P.read_rows(args.teacher, args.teacher_sha256)
    rows, coverage = paired_rows(train, targets, dev, teacher)

    def make():
        model = PointerWrapper(str(args.base), base_revision=BASE_REVISION, device="cuda",
                               dtype=torch.bfloat16, attn="sdpa")
        model.load(args.checkpoint)
        if model.kev.head.temperature != 1.0:
            raise ValueError("expected a Phase 1 training checkpoint with pointer temperature 1")
        return model

    lease_log = []
    with gpu_lease(f"qwen4-kev-exp2-seed-{args.seed}", lock_path=args.gpu_lock,
                   log_path=args.lease_log, gpu=args.gpu, run_log=lease_log):
        result = train_pair(rows, dev, args.out, args.seed, make, head_params=new_head_parameters)
    (args.out / "fit.json").write_bytes(P.json_bytes({
        "label_status": "development", "seed": args.seed, "kl_weight": KL_WEIGHT,
        "teacher_sha256": args.teacher_sha256, "roster_sha256": args.roster_sha256, "coverage": coverage,
        "checkpoint_manifest_sha256": checkpoint["sha256"], "base_manifest_sha256": args.base_manifest_sha256,
        "training": result, "lease": lease_log,
    }))


def score_pairs(dev, pairs, *, draws=P.BOOTSTRAP_DRAWS):
    """Report each fitted seed and the mean seed effect using matched search-start resamples."""
    targets = P._indexed(dev)
    by_seed, coverage = {}, {}
    for seed, (left, right) in sorted(pairs.items()):
        direct, d_fail = P.predictions(left, set(targets))
        distill, t_fail = P.predictions(right, set(targets))
        by_seed[seed] = {
            pid: float(metrics.rps(distill[pid], P.probability(targets[pid]["y"]))
                       - metrics.rps(direct[pid], P.probability(targets[pid]["y"])))
            for pid in direct.keys() & distill.keys()
        }
        coverage[seed] = {"direct": d_fail, "distill": t_fail, "paired_rows": len(by_seed[seed])}
    common = set(targets).intersection(*by_seed.values())
    if not common:
        raise ValueError(f"no common dev rows across seeds and arms: {coverage}")
    grouped = defaultdict(lambda: defaultdict(list))
    for pid in sorted(common):
        row = targets[pid]
        deltas = [by_seed[seed][pid] for seed in sorted(by_seed)]
        grouped[row["node"]][row["instance"]].append([*deltas, float(np.mean(deltas))])
    by_task, pooled, equal = P._estimate(grouped, draws, np.random.default_rng(P.BOOTSTRAP_SEED))
    return {"columns": [*map(str, sorted(by_seed)), "mean_seed_difference"], "label_status": "development",
            "contrast": "distill_rps_minus_direct_rps", "common_rows": len(common), "coverage": coverage,
            "by_task": by_task, "pooled": pooled, "equal_task": equal, "bootstrap_draws": draws,
            "bootstrap_seed": P.BOOTSTRAP_SEED, "roster_rows": len(targets)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    fit = commands.add_parser("fit")
    for flag in ("teacher", "checkpoint", "base", "base-manifest", "gpu-lock", "lease-log"):
        fit.add_argument(f"--{flag}", required=True, type=Path)
    for flag in ("teacher-sha256", "base-manifest-sha256"):
        fit.add_argument(f"--{flag}", required=True)
    fit.add_argument("--gpu", required=True)
    fit.add_argument("--seed", required=True, type=int, choices=SEEDS)
    scoring = commands.add_parser("score")
    scoring.add_argument("--fit", required=True, nargs=3, action="append", metavar=("SEED", "DIR", "SHA256"))
    for sub in (fit, scoring):
        sub.add_argument("--roster", required=True, type=Path)
        sub.add_argument("--roster-sha256", required=True)
        sub.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    manifest = roster(args.roster, args.roster_sha256)
    if args.command == "fit":
        _fit(args, manifest)
        return
    dev = roster_rows(args.roster, manifest, "dev", "targets")
    pairs, fits = {}, {}
    for seed, directory, digest in args.fit:
        seed, directory = int(seed), Path(directory)
        if seed in fits:
            raise ValueError(f"duplicate fit seed {seed}")
        fit_record = json.loads(P.captured_bytes(directory / "fit.json", digest))
        if fit_record["seed"] != seed or fit_record["roster_sha256"] != args.roster_sha256:
            raise ValueError("fit handoff seed or roster differs")
        fits[seed] = fit_record
        pairs[seed] = tuple(P.read_rows(directory / f"{arm}.dev.predictions.jsonl",
                                       fit_record["training"][arm]["predictions_sha256"]) for arm in ARMS)
    if sorted(fits) != list(SEEDS) or len({fit["teacher_sha256"] for fit in fits.values()}) != 1:
        raise ValueError("need each registered seed and the same teacher targets across seeds")
    result = score_pairs(dev, pairs)
    result["training_seconds_difference"] = {
        str(seed): fit["training"]["distill"]["train_seconds_including_setup"]
        - fit["training"]["direct"]["train_seconds_including_setup"] for seed, fit in fits.items()
    }
    result["roster_sha256"] = args.roster_sha256
    result["teacher_predictions_sha256"] = next(iter(fits.values()))["teacher_sha256"]
    with args.out.open("xb") as out:
        out.write(P.json_bytes(result))


if __name__ == "__main__":
    main()
