#!/usr/bin/env python3
"""Tier 1 exploratory Kev-4B grouped-fold fit on cleared development fold inputs.

Uses the frozen fold inputs from kev_fold_inputs (fold-* role files), the frozen
Kev-4B base/adapter pins and recipe from the fold_inputs_manifest, and the
repository's released Stage S trainer (r1.c3.train.sft.run_stage_s).  Temperature
scaling is fitted on the fold's ``calibration`` role (not on ``early_stop``),
matching the role split of the fold inputs.  No test/evaluation material is read.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import subprocess
import sys
import threading
import time
from pathlib import Path

import numpy as np


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with Path(path).open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def utcnow() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def load_json(path: Path):
    return json.loads(Path(path).read_text())


def git_text(src: Path, *args) -> str:
    try:
        res = subprocess.run(["git", "-C", str(src), *args], capture_output=True, text=True, timeout=30)
        return res.stdout.strip() if res.returncode == 0 else f"<rc={res.returncode}> {res.stderr.strip()[:200]}"
    except Exception as exc:  # noqa: BLE001
        return f"<{type(exc).__name__}: {exc}>"


def parse_args(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--preflight", action="store_true", help="validate inputs/models/imports only; no model load")
    ap.add_argument("--src", required=True, type=Path, help="clean research main checkout (e41a7e30f)")
    ap.add_argument("--inputs", required=True, type=Path, help="kev_fold_inputs_v1/attempt-04 directory")
    ap.add_argument("--fold", required=True, type=int, choices=(0, 1, 2))
    ap.add_argument("--lr", required=True, type=float)
    ap.add_argument("--seed", required=True, type=int)
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--base-model", required=True, type=Path)
    ap.add_argument("--adapter", required=True, type=Path)
    ap.add_argument("--gpu", default="0")
    ap.add_argument("--lock-path", default="/home/dowling/r1_locks/gpu0.lock")
    ap.add_argument("--lease-log", default="/home/dowling/r1_trackp/runs/gpu_lease_log.jsonl")
    ap.add_argument("--batch-size", type=int, default=8, help="held-out inference batch size")
    ap.add_argument("--no-gpu-lease", action="store_true", help="preflight only; never use for a fit")
    return ap.parse_args(argv)


def load_role(path: Path, role: str, fold_manifest: dict, fold: int):
    expected = fold_manifest["files_sha256"][path.name]
    actual = sha256_file(path)
    if actual != expected:
        raise SystemExit(f"STOP: {path} sha256 {actual} != fold manifest {expected}")
    rows = []
    seen_pid = set()
    allowed_roots = set(fold_manifest["roots"][role])
    for lineno, line in enumerate(path.read_text().splitlines(), 1):
        if not line.strip():
            continue
        row = json.loads(line)
        pid = row.get("proposal_id")
        if not isinstance(pid, str) or not pid or pid in seen_pid:
            raise SystemExit(f"STOP: {path}:{lineno} invalid or duplicate proposal_id")
        seen_pid.add(pid)
        if row.get("root_id") not in allowed_roots:
            raise SystemExit(f"STOP: {path}:{lineno} root {row.get('root_id')!r} outside this fold/role")
        prompt = row.get("prompt")
        if not isinstance(prompt, dict) or set(prompt) != {"state", "proposal", "question", "options"}:
            raise SystemExit(f"STOP: {path}:{lineno} invalid prompt payload")
        if len(prompt["options"]) != 12:
            raise SystemExit(f"STOP: {path}:{lineno} prompt does not have 12 options")
        soft = row.get("soft")
        if soft is not None:
            if not isinstance(soft, list) or len(soft) != 12:
                raise SystemExit(f"STOP: {path}:{lineno} bad soft target length")
            if any((not isinstance(x, (int, float))) or (not math.isfinite(float(x))) or x < 0 for x in soft):
                raise SystemExit(f"STOP: {path}:{lineno} non-finite/negative soft target")
            if abs(sum(float(x) for x in soft) - 1.0) > 1e-6:
                raise SystemExit(f"STOP: {path}:{lineno} soft target does not sum to 1")
        rows.append(row)
    return rows, actual


def build_rows(rows, *, require_soft: bool):
    import torch
    from r1.c3.train import sft_data

    out = []
    for r in rows:
        if require_soft and r.get("soft") is None:
            continue
        prompt = sft_data.prompt_from_dict(r["prompt"])
        item = {"proposal_id": r["proposal_id"], "node": r["task"], "prompt": prompt}
        if r.get("soft") is not None:
            item["y"] = torch.tensor(r["soft"], dtype=torch.float32)
        out.append(item)
    return out


def predict_logits_batched(model, prompts, batch_size: int):
    import torch

    was_training = getattr(model, "training", False)
    if hasattr(model, "eval"):
        model.eval()
    outs = []
    with torch.no_grad():
        for i in range(0, len(prompts), batch_size):
            out = model.forward(list(prompts[i:i + batch_size]))
            outs.append(out["belief_logits"].float().cpu().numpy())
    if was_training and hasattr(model, "train"):
        model.train()
    return np.concatenate(outs) if outs else np.zeros((0, 12))


def softmax(z: np.ndarray) -> np.ndarray:
    z = z - z.max(axis=-1, keepdims=True)
    e = np.exp(z)
    return e / e.sum(axis=-1, keepdims=True)


class MemorySampler(threading.Thread):
    def __init__(self, interval: float = 2.0):
        super().__init__(daemon=True)
        self.interval = interval
        self.samples = []
        self.stop_event = threading.Event()

    def sample(self):
        try:
            res = subprocess.run(
                ["nvidia-smi", "--query-gpu=memory.used,memory.total", "--format=csv,noheader,nounits"],
                capture_output=True, text=True, timeout=30)
            if res.returncode == 0:
                vals = [v.strip() for v in res.stdout.strip().splitlines()[0].split(",")]
                self.samples.append({"t": utcnow(), "used_mib": int(vals[0]), "total_mib": int(vals[1])})
        except Exception:
            pass

    def run(self):
        while not self.stop_event.is_set():
            self.sample()
            self.stop_event.wait(self.interval)

    def stop(self):
        self.stop_event.set()
        self.join(timeout=5)
        self.sample()

    def summary(self):
        if not self.samples:
            return {"samples": 0, "max_used_mib": None, "min_used_mib": None}
        used = [s["used_mib"] for s in self.samples]
        return {"samples": len(self.samples), "max_used_mib": max(used), "min_used_mib": min(used),
                "last_total_mib": self.samples[-1]["total_mib"]}


def main(argv=None) -> int:
    args = parse_args(argv)

    sys.path.insert(0, str(args.src))
    import torch  # noqa: F401

    manifest_path = args.inputs / "fold_inputs_manifest.json"
    manifest = load_json(manifest_path)
    manifest_sha = sha256_file(manifest_path)
    if manifest.get("schema") != "paperb_kev_fold_inputs/v1" or manifest.get("total_fits") != 27:
        raise SystemExit("STOP: unexpected fold inputs manifest")
    recipe = manifest["kev_recipe"]
    base_spec = manifest["kev_base"]
    if float(args.lr) not in [float(x) for x in recipe["lr_grid"]]:
        raise SystemExit(f"STOP: lr {args.lr} not in manifest lr_grid {recipe['lr_grid']}")
    if int(args.seed) not in [int(x) for x in recipe["seeds"]]:
        raise SystemExit(f"STOP: seed {args.seed} not in manifest seeds {recipe['seeds']}")
    fold_dir = args.inputs / f"fold-{args.fold}"
    fold_manifest = load_json(fold_dir / "manifest.json")
    fold_manifest_sha = sha256_file(fold_dir / "manifest.json")

    print(f"preflight: manifest={manifest_sha} fold_manifest={fold_manifest_sha}", flush=True)
    role_rows = {}
    role_hashes = {}
    for role, name in (("sft", "sft.jsonl"), ("early_stop", "early_stop.jsonl"),
                       ("calibration", "calibration.jsonl"), ("heldout", "heldout.jsonl")):
        rows, digest = load_role(fold_dir / name, role, fold_manifest, args.fold)
        role_rows[role] = rows
        role_hashes[name] = digest
        print(f"preflight: {role} rows={len(rows)} soft={sum(1 for r in rows if r.get('soft') is not None)} sha={digest}", flush=True)
    # role root sets must be disjoint and match the fold manifest
    root_sets = {role: {r["root_id"] for r in rows} for role, rows in role_rows.items()}
    for a in root_sets:
        for b in root_sets:
            if a < b and (root_sets[a] & root_sets[b]):
                raise SystemExit(f"STOP: role roots overlap: {a} & {b}")
    for role in ("sft", "early_stop", "calibration", "heldout"):
        if root_sets[role] != set(fold_manifest["roots"][role]):
            raise SystemExit(f"STOP: {role} roots differ from fold manifest")
    if not args.base_model.is_dir() or not args.adapter.is_dir():
        raise SystemExit(f"STOP: model directory missing: base={args.base_model} adapter={args.adapter}")
    adapter_cfg = load_json(args.adapter / "adapter_config.json")
    if adapter_cfg.get("base_model_name_or_path") != base_spec["base_repo"]:
        raise SystemExit("STOP: adapter base_model_name_or_path differs from the pinned base repo")
    if float(adapter_cfg.get("r", 0)) != 16 or float(adapter_cfg.get("lora_alpha", 0)) != 32:
        raise SystemExit("STOP: adapter LoRA config differs from the pinned recipe (r=16, alpha=32)")
    print("preflight: models and inputs present", flush=True)

    if args.preflight:
        print(json.dumps({"preflight": "PASS", "manifest_sha256": manifest_sha,
                          "fold_manifest_sha256": fold_manifest_sha,
                          "role_hashes": role_hashes,
                          "counts": {k: len(v) for k, v in role_rows.items()},
                          "soft_counts": {k: sum(1 for r in v if r.get("soft") is not None)
                                          for k, v in role_rows.items()},
                          "source_head": git_text(args.src, "rev-parse", "HEAD"),
                          "source_status": git_text(args.src, "status", "--porcelain")}, sort_keys=True))
        return 0

    if args.out.exists():
        raise SystemExit(f"STOP: output directory already exists: {args.out}")
    args.out.mkdir(parents=True)
    start_all = time.monotonic()
    started_utc = utcnow()

    from r1.c3.train import metrics as M, sft as SFT, sft_data
    from r1.c3.train.model import build_model, new_head_parameters, token_row_parameters
    from r1.c3.train.run import gpu_lease
    from r1.c3.train.trainer import seed_everything, sha256_file as _sha
    from r1.c3.train.types import BIN_OPTIONS, QUESTION, DecisionPrompt

    train_rows = build_rows(role_rows["sft"], require_soft=True)
    early_rows = build_rows(role_rows["early_stop"], require_soft=True)
    calib_rows = build_rows(role_rows["calibration"], require_soft=True)
    heldout_all = build_rows(role_rows["heldout"], require_soft=False)
    heldout_soft = [i for i, r in enumerate(role_rows["heldout"]) if r.get("soft") is not None]
    heldout_soft_rows = [build_rows([role_rows["heldout"][i]], require_soft=True)[0] for i in heldout_soft]
    if not train_rows or not early_rows or not calib_rows:
        raise SystemExit("STOP: empty training/early_stop/calibration soft rows")
    print(f"rows: train={len(train_rows)} early_stop={len(early_rows)} calibration={len(calib_rows)} "
          f"heldout={len(heldout_all)} heldout_soft={len(heldout_soft_rows)}", flush=True)

    # Fold protocol from the frozen manifest; temperature scaling is fitted on the
    # calibration role after training, so run_stage_s itself does not fit it on early_stop.
    protocol = {k: v for k, v in recipe.items() if k not in ("seeds", "temperature_scaling")}
    protocol["temperature_scaling"] = False
    protocol["gradient_checkpointing"] = True

    model = None
    sampler = None
    lease_log = []
    timings = {}
    fit_report = None
    calibration = None
    heldout_metrics = None
    heldout_probs = None
    sanity = None
    lease_info = None

    try:
        with gpu_lease(f"kev-fold-fit fold-{args.fold} lr={args.lr} seed={args.seed}", run_log=lease_log,
                       status_text=(args.src / "docs/r1/STATUS.md").read_text(),
                       lock_path=Path(args.lock_path), log_path=Path(args.lease_log),
                       gpu=args.gpu) as lease_info:
            lease_info = dict(lease_info)
            seed_everything(int(args.seed))
            sampler = MemorySampler()
            sampler.sample()
            sampler.start()
            t0 = time.monotonic()
            model = build_model("kev", str(args.base_model),
                                base_name=base_spec["base_repo"],
                                base_revision=base_spec["base_revision"],
                                init_from=str(args.adapter),
                                head_form=base_spec["head_form"],
                                dtype=torch.bfloat16, device="cuda", attn="sdpa")
            if hasattr(model, "enable_gradient_checkpointing"):
                model.enable_gradient_checkpointing()
            timings["load_s"] = time.monotonic() - t0
            print(f"model loaded in {timings['load_s']:.1f}s: {model.describe()}", flush=True)

            data_sha = manifest_sha
            t0 = time.monotonic()
            fit_report = SFT.run_stage_s(
                model, train_rows, early_rows, args.out / "stage_s", protocol,
                lr=float(args.lr), seed=int(args.seed),
                head_params=new_head_parameters(model), token_params=token_row_parameters(model),
                data_sha256=data_sha, label_status="development",
                log=lambda msg: print(msg, flush=True))
            timings["fit_s"] = time.monotonic() - t0
            print(f"fit done in {timings['fit_s']:.1f}s best_value={fit_report['train'].get('best_value')}", flush=True)

            # calibration role: fit temperature on the selected best checkpoint
            t0 = time.monotonic()
            cal_logits = predict_logits_batched(model, [r["prompt"] for r in calib_rows], args.batch_size)
            cal_y = np.stack([r["y"].numpy() for r in calib_rows])
            raw_cal_probs = softmax(cal_logits)
            temperature = M.fit_temperature(cal_logits, cal_y)
            scaled_cal_probs = softmax(cal_logits / temperature)
            calibration = {
                "fitted_on_role": "calibration",
                "n_rows": len(calib_rows),
                "temperature": float(temperature),
                "nll_before": float(-(cal_y * np.log(np.clip(raw_cal_probs, 1e-12, None))).sum(axis=-1).mean()),
                "nll_after": float(-(cal_y * np.log(np.clip(scaled_cal_probs, 1e-12, None))).sum(axis=-1).mean()),
                "rps_before": float(M.mean_rps(raw_cal_probs, cal_y)),
                "rps_after": float(M.mean_rps(scaled_cal_probs, cal_y)),
            }
            (args.out / "calibration_temperature.json").write_text(
                json.dumps(calibration, indent=1, sort_keys=True) + "\n")
            timings["calibration_s"] = time.monotonic() - t0
            print(f"calibration T={temperature:.6f} n={len(calib_rows)} "
                  f"rps {calibration['rps_before']:.6f}->{calibration['rps_after']:.6f}", flush=True)

            # Known-answer sanity checks before any held-out scoring.
            t0 = time.monotonic()
            # Choose three SFT rows with clear dominant soft bins (inert, large positive, large negative).
            targets = []
            for want in (0, 11, 1, 6):
                for r in role_rows["sft"]:
                    if r.get("soft") is None:
                        continue
                    dom = int(np.argmax(r["soft"]))
                    if dom == want and r["proposal_id"] not in {t["proposal_id"] for t in targets}:
                        targets.append(r)
                        break
            while len(targets) < 3 and role_rows["sft"]:
                cand = next(r for r in role_rows["sft"] if r.get("soft") is not None and
                            r["proposal_id"] not in {t["proposal_id"] for t in targets})
                targets.append(cand)
            known_rows = build_rows(targets, require_soft=True)
            known_logits = predict_logits_batched(model, [r["prompt"] for r in known_rows], 3)
            known_probs = softmax(known_logits)
            first5 = heldout_all[:5]
            f5_logits = predict_logits_batched(model, [r["prompt"] for r in first5], 5)
            f5_probs = softmax(f5_logits)
            f5_summary = []
            for j, r in enumerate(first5):
                vec = f5_probs[j]
                f5_summary.append({"proposal_id": r["proposal_id"],
                                   "finite": bool(np.isfinite(vec).all()),
                                   "sum": float(vec.sum()),
                                   "argmax": int(np.argmax(vec)),
                                   "max_prob": float(vec.max())})
            distinct = len({tuple(np.round(v, 9).tolist()) for v in f5_probs}) > 1
            known_summary = []
            for j, r in enumerate(known_rows):
                vec = known_probs[j]
                expected = int(np.argmax(targets[j]["soft"]))
                known_summary.append({
                    "proposal_id": r["proposal_id"],
                    "expected_dominant_bin": expected,
                    "argmax": int(np.argmax(vec)),
                    "argmax_matches": bool(int(np.argmax(vec)) == expected),
                    "finite": bool(np.isfinite(vec).all()),
                    "sum": float(vec.sum()),
                    "max_prob": float(vec.max()),
                    "probabilities": [float(x) for x in vec],
                })
            sanity = {
                "known_answer_requests": known_summary,
                "known_answers_all_finite": all(k["finite"] and abs(k["sum"] - 1.0) < 1e-4 for k in known_summary),
                "known_answers_any_match": any(k["argmax_matches"] for k in known_summary),
                "first5_heldout": f5_summary,
                "first5_all_finite": all(f["finite"] and abs(f["sum"] - 1.0) < 1e-4 for f in f5_summary),
                "first5_vectors_differ_between_rows": bool(distinct),
            }
            timings["sanity_s"] = time.monotonic() - t0
            if not (sanity["known_answers_all_finite"] and sanity["first5_all_finite"] and distinct):
                (args.out / "sanity_checks.json").write_text(json.dumps(sanity, indent=1, sort_keys=True) + "\n")
                raise SystemExit("STOP: model sanity check failed before held-out scoring")
            print("sanity checks: PASS finite/valid/differing vectors; "
                  f"known-answer matches={sum(k['argmax_matches'] for k in known_summary)}/{len(known_summary)}", flush=True)

            # Held-out scoring (all held-out rows; metrics on soft rows).
            t0 = time.monotonic()
            h_logits = predict_logits_batched(model, [r["prompt"] for r in heldout_all], args.batch_size)
            h_raw = softmax(h_logits)
            h_scaled = softmax(h_logits / temperature)
            y_soft = np.stack([r["y"].numpy() for r in heldout_soft_rows])
            raw_soft = h_raw[heldout_soft]
            scaled_soft = h_scaled[heldout_soft]
            per_task = {}
            for j, i in enumerate(heldout_soft):
                task = role_rows["heldout"][i]["task"]
                per_task.setdefault(task, []).append(j)
            heldout_metrics = {
                "n_rows": len(heldout_all),
                "n_soft_rows": len(heldout_soft_rows),
                "mean_rps_raw": float(M.mean_rps(raw_soft, y_soft)),
                "mean_rps_calibrated": float(M.mean_rps(scaled_soft, y_soft)),
                "per_task_rps_raw": {t: float(M.mean_rps(raw_soft[idx], y_soft[idx]))
                                     for t, idx in sorted(per_task.items())},
                "per_task_rps_calibrated": {t: float(M.mean_rps(scaled_soft[idx], y_soft[idx]))
                                            for t, idx in sorted(per_task.items())},
                "all_finite": bool(np.isfinite(h_scaled).all()),
                "n_unavailable_no_soft": len(heldout_all) - len(heldout_soft_rows),
            }
            with (args.out / "heldout_predictions.jsonl").open("w") as fh:
                for j, r in enumerate(role_rows["heldout"]):
                    rec = {"proposal_id": r["proposal_id"], "root_id": r["root_id"], "task": r["task"],
                           "has_soft": r.get("soft") is not None,
                           "probabilities": [float(x) for x in h_scaled[j]],
                           "probabilities_raw": [float(x) for x in h_raw[j]],
                           "temperature": float(temperature),
                           "fold": args.fold, "lr": float(args.lr), "seed": int(args.seed)}
                    fh.write(json.dumps(rec, sort_keys=True) + "\n")
            (args.out / "sanity_checks.json").write_text(json.dumps(sanity, indent=1, sort_keys=True) + "\n")
            timings["heldout_s"] = time.monotonic() - t0
            print(f"heldout scored in {timings['heldout_s']:.1f}s rows={len(heldout_all)} "
                  f"rps_raw={heldout_metrics['mean_rps_raw']:.6f} "
                  f"rps_cal={heldout_metrics['mean_rps_calibrated']:.6f}", flush=True)

            torch_mem = {}
            try:
                torch_mem = {"max_memory_allocated": int(torch.cuda.max_memory_allocated()),
                             "max_memory_reserved": int(torch.cuda.max_memory_reserved()),
                             "device_name": torch.cuda.get_device_name(0)}
            except Exception as exc:  # noqa: BLE001
                torch_mem = {"error": str(exc)}
            sampler.stop()
            mem = sampler.summary()
            sampler = None
            timings["total_s"] = time.monotonic() - start_all

            files = {}
            for p in sorted((args.out / "stage_s" / "best").rglob("*")):
                if p.is_file():
                    files[str(p.relative_to(args.out / "stage_s" / "best"))] = sha256_file(p)
            tree = hashlib.sha256("".join(f"{k}\0{v}\n" for k, v in sorted(files.items())).encode()).hexdigest()

            result = {
                "schema": "paperb_kev_fold_fit/v1",
                "task": "compute/20261216-12 A / compute/20261216-06 D",
                "tier": "1 exploratory (development-only)",
                "fold": args.fold, "lr": float(args.lr), "seed": int(args.seed),
                "started_utc": started_utc, "ended_utc": utcnow(),
                "host": {"hostname": os.uname().nodename, "python": sys.version,
                         "torch": torch.__version__, "cuda": torch.version.cuda},
                "source": {"src": str(args.src), "head": git_text(args.src, "rev-parse", "HEAD"),
                           "status_porcelain": git_text(args.src, "status", "--porcelain")},
                "inputs": {"dir": str(args.inputs), "manifest_sha256": manifest_sha,
                           "fold_manifest_sha256": fold_manifest_sha, "role_files_sha256": role_hashes,
                           "counts": {k: len(v) for k, v in role_rows.items()},
                           "soft_counts": {k: sum(1 for r in v if r.get("soft") is not None)
                                           for k, v in role_rows.items()}},
                "model": {"base_model": str(args.base_model), "adapter": str(args.adapter),
                          "base_spec": base_spec, "describe": model.describe(),
                          "released_temperature": getattr(model, "released_temperature", None)},
                "protocol": protocol, "recipe": recipe,
                "fit": {"sft_report_path": "stage_s/sft_report.json",
                        "sft_report_sha256": sha256_file(args.out / "stage_s" / "sft_report.json"),
                        "best_step": fit_report.get("train", {}).get("best_step"),
                        "best_value": fit_report.get("train", {}).get("best_value"),
                        "total_steps": fit_report.get("total_steps"),
                        "best_checkpoint_sha256": tree,
                        "best_checkpoint_files": files},
                "calibration": calibration,
                "known_answer_sanity": sanity,
                "heldout": heldout_metrics,
                "timings_s": timings,
                "memory": {"nvidia_smi": mem, "torch": torch_mem},
                "lease": lease_info, "lease_log": lease_log,
            }
            (args.out / "fit_report.json").write_text(json.dumps(result, indent=1, sort_keys=True, default=float) + "\n")
            print("fit_report written", flush=True)
    finally:
        if sampler is not None:
            try:
                sampler.stop()
            except Exception:
                pass
        if model is not None:
            try:
                del model
                import torch
                if torch.cuda.is_initialized():
                    torch.cuda.synchronize()
                    torch.cuda.empty_cache()
            except Exception:
                pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
