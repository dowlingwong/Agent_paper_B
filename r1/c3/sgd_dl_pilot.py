"""Paper C SGD-DL v1.1 development-pilot logic (up to 64 balanced roots).

Tier-2 preparation by Local for ``local/20261219-78`` on top of Codex's
restoration code (commit 821ad18f54f610b484ac81fceb20ffeffd3c66bb, source
sha256 9fa712b57048b175bf5e2fd2cd1d4a394b9ea70b7a20b3af297bcde603def61d).

The module plans and executes development roots only:

* balanced even/odd root IDs (even -> prefix 0.001, odd -> prefix 0.01), exact
  count fixed before the run, at most 64 roots;
* v1.1 seed key ``dac-v11/C/sgd/fit/0/<root>/0/<stream>/<step>`` with separate
  initialization and epoch-order streams, collision-checked against the
  published registries and the engineering seeds;
* five prefix epochs, one checkpoint after epoch 5, three first-rate actions
  (0.001, 0.01, 0.05) at epoch 6, then fixed continuation 0.01 through epoch
  10; every branch is restored from the checkpoint;
* scientific divergence handling (first nonfinite loss/gradient/weight/
  optimizer buffer, or epoch mean train/validation loss >= 20): record the
  trigger, charge the work, assign 20 at that epoch and later endpoints, keep
  an earlier epoch-6 target when a branch fails after epoch 6, keep empty
  prefix roots outside the conditional fork estimand, never replace roots;
* a development summary with planned/eligible/empty/failed counts, support,
  nine-column design rank, divergence/failure tallies and no held-out
  evaluation or official test split;
* a stage-request input document with pins, plan, caps, estimated cost from
  the measured -77 qualification and required checks.

No CIFAR data, model, GPU, test split or evaluation value is opened by
planning or by the unit tests.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import math
import os
import random
import time
from pathlib import Path
from typing import Any, Mapping, Sequence

SPLIT = "fit"
PLAN_SPLIT = SPLIT
SCHEMA_PLAN = "paperc_sgd_dl_pilot_plan/v1"
SCHEMA_ROOT = "paperc_sgd_dl_pilot_root/v1"
SCHEMA_SUMMARY = "paperc_sgd_dl_pilot_summary/v1"
SCHEMA_STAGE_INPUTS = "paperc_sgd_dl_pilot_stage_inputs/v1"
MAX_ROOTS = 64
PREFIX_EPOCHS = 5
BRANCH_EPOCHS = 5
PLANNED_EPOCH_UNITS_PER_ROOT = PREFIX_EPOCHS + 3 * BRANCH_EPOCHS  # 20
DIVERGENCE_CEILING = 20.0
MIN_ELIGIBLE_PER_PREFIX = 18
RATES = (0.001, 0.01, 0.05)
CONTINUATION = 0.01
PREFIX_RATES = {0: 0.001, 1: 0.01}
DESIGN_COLUMNS = 9
C_CAP_GPU_H = 2.25
QUALIFICATION_GPU_H = 0.017873252
QUALIFICATION_EPOCH_UNITS = 100
REMAINING_AFTER_77_GPU_H = round(C_CAP_GPU_H - QUALIFICATION_GPU_H, 9)
ESTIMATED_GPU_H_PER_ROOT = QUALIFICATION_GPU_H * PLANNED_EPOCH_UNITS_PER_ROOT / QUALIFICATION_EPOCH_UNITS
RESTORATION_COMMIT = "821ad18f54f610b484ac81fceb20ffeffd3c66bb"
RESTORATION_SOURCE_SHA256 = "9fa712b57048b175bf5e2fd2cd1d4a394b9ea70b7a20b3af297bcde603def61d"
RESTORATION_TEST_SHA256 = "3b1ee9b52f4ad34661c364d3f3ec56d7cade45951169b4bad8cb2a2f1590c849"
LEADINGONES_LEDGER_SHA256 = "530546d9c8a1838d17a18b98dc0c5b131e1d48aea52cc55e0a66e9b7df3676b0"
LEADINGONES_LEDGER_RECORDS = 8021776
TRAIN_MD5 = (
    "c99cafc152244af753f735de768cd75f", "d4bba439e000b95fd0a9bffe97cbabec",
    "54ebc095f3ab1f0389bbae665268c751", "634d18415352ddfa80567beed471001a",
    "482c414d41f54cd18b22e5b47cb7c3cb",
)
PLAN_SPLIT_LABEL = "fit"
PREFIX_LABELS = (0.001, 0.01)


def require(ok: bool, message: str) -> None:
    if not ok:
        raise ValueError(message)


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def encode(obj: Any) -> bytes:
    return json.dumps(obj, sort_keys=True, allow_nan=False, separators=(",", ":")).encode()


def seed(root: int, stream: str, step: int = 0, *,
         split: str = PLAN_SPLIT_LABEL) -> int:
    """DACBench v1.1 seed key for C SGD; default split is development/fit."""
    key = f"dac-v11/C/sgd/{split}/0/{root}/0/{stream}/{step}"
    return int.from_bytes(hashlib.sha256(key.encode()).digest()[:8], "big") & ((1 << 63) - 1)


def seeds(root: int, *, split: str = PLAN_SPLIT_LABEL) -> dict[str, Any]:
    return {
        "init": seed(root, "initialization", 0, split=split),
        "orders": [seed(root, "epoch-order", i, split=split) for i in range(10)],
    }


def engineering_seeds(root: int) -> dict[str, Any]:
    return {
        "init": seed(root, "initialization", 0, split="engineering"),
        "orders": [seed(root, "epoch-order", i, split="engineering") for i in range(10)],
    }


def validate_root_count(n: Any) -> int:
    if type(n) is not int:
        raise ValueError("root count must be an integer")
    if n < 2 or n > MAX_ROOTS or n % 2 != 0:
        raise ValueError(f"root count must be even in [2, {MAX_ROOTS}], got {n}")
    return int(n)


def check_leadingones_ledger(seed_values: Sequence[int], *,
                             ledger_values: Sequence[int] | None = None) -> dict[str, Any]:
    """Check C seeds against the actual sparse B LeadingOnes v1.1 seed ledger."""
    import numpy as np
    if ledger_values is None:
        from r1.c3 import dacbench_screen as DS
        values = np.fromiter(DS.allocation(), dtype=">u8")
        digest = hashlib.sha256(values).hexdigest()
        require(len(values) == LEADINGONES_LEDGER_RECORDS, "LeadingOnes ledger length mismatch")
        require(digest == LEADINGONES_LEDGER_SHA256, "LeadingOnes ledger digest mismatch")
        values = np.sort(values)
    else:
        values = np.sort(np.asarray(list(ledger_values), dtype=">u8"))
        digest = hashlib.sha256(values).hexdigest()
    probes = np.asarray(sorted(set(int(v) for v in seed_values)), dtype=">u8")
    positions = values.searchsorted(probes)
    in_bounds = positions < len(values)
    hits = []
    for probe, pos, ok in zip(probes, positions, in_bounds):
        if ok and int(values[pos]) == int(probe):
            hits.append(int(probe))
    if hits:
        raise ValueError(f"seed collision with LeadingOnes v1.1 ledger: {hits[:3]}")
    return {
        "verdict": "PASS", "checked": True, "records": int(len(values)),
        "sha256": digest, "probes": len(probes), "collisions": [],
    }


def _registry_collision_report(roots: Sequence[Mapping[str, Any]], *,
                               split: str, check_leadingones: bool = False) -> dict[str, Any]:
    from r1.c3 import a4_seed_roster as RS
    values: list[int] = []
    for row in roots:
        keys = seeds(int(row["root"]), split=split)
        values.append(keys["init"])
        values.extend(keys["orders"])
    require(len(set(values)) == len(values), "duplicate development seed")
    for root in (0, 1):
        eng = engineering_seeds(root)
        values.extend([eng["init"], *eng["orders"]])
    require(len(set(values)) == len(values), "collision between development and engineering seeds")
    entries = [entry for entry in RS._registry_entries()
               if entry["name"] != "LeadingOnes B v1.1 stage seed ledger floor"]
    collisions = []
    for value in values:
        for entry in entries:
            if RS._seed_hits(int(value), entry):
                collisions.append({"seed": int(value), "registry": entry["name"]})
    if collisions:
        raise ValueError(f"seed collision with published registry: {collisions[:3]}")
    report = {
        "verdict": "PASS",
        "split": split,
        "seed_count": len(values),
        "registries_checked": len(entries),
        "collisions": [],
        "leadingones_ledger": {
            "checked": False,
            "required_before_approval": True,
            "ledger_sha256": LEADINGONES_LEDGER_SHA256,
            "records": LEADINGONES_LEDGER_RECORDS,
            "note": "the published floor envelope is not used because C seeds are 63-bit; actual sparse ledger membership is checked on request or before approval",
        },
    }
    if check_leadingones:
        report["leadingones_ledger"] = check_leadingones_ledger(values)
        report["leadingones_ledger"]["required_before_approval"] = True
    return report


def plan_roots(n_roots: int, *, split: str = PLAN_SPLIT_LABEL,
               check_leadingones: bool = False) -> dict[str, Any]:
    n = validate_root_count(n_roots)
    roots = []
    for root in range(n):
        roots.append({
            "root": root,
            "prefix": PREFIX_RATES[root % 2],
            "p": root % 2,
            "seeds": seeds(root, split=split),
        })
    collision = _registry_collision_report(roots, split=split,
                                           check_leadingones=check_leadingones)
    plan = {
        "split": split,
        "roots": roots,
        "n_roots": n,
        "prefix_counts": {
            "0.001": sum(1 for r in roots if r["p"] == 0),
            "0.01": sum(1 for r in roots if r["p"] == 1),
        },
        "seed_collision": collision,
    }
    plan["seed_plan_sha256"] = sha(encode({
        "schema": "paperc_sgd_dl_pilot_seed_plan/v1",
        "split": split,
        "roots": roots,
    }))
    return plan


def estimated_cost(n_roots: int, *, guard: float = 0.0) -> dict[str, Any]:
    n = validate_root_count(n_roots)
    if not isinstance(guard, (int, float)) or isinstance(guard, bool) or not math.isfinite(float(guard)) or guard < 0:
        raise ValueError("guard must be a non-negative finite number of GPU-hours")
    planned_units = n * PLANNED_EPOCH_UNITS_PER_ROOT
    per_root = ESTIMATED_GPU_H_PER_ROOT
    total = per_root * n
    total_with_guard = total + float(guard)
    return {
        "basis": "linear epoch scaling from the measured -77 qualification receipt",
        "qualification_gpu_hours": QUALIFICATION_GPU_H,
        "qualification_epoch_units": QUALIFICATION_EPOCH_UNITS,
        "planned_epoch_units": planned_units,
        "planned_epoch_units_per_root": PLANNED_EPOCH_UNITS_PER_ROOT,
        "estimated_gpu_hours_per_root": round(per_root, 12),
        "estimated_gpu_hours_total": round(total, 12),
        "guard_gpu_hours": float(guard),
        "estimated_gpu_hours_total_with_guard": round(total_with_guard, 12),
        "allocation_cap_gpu_hours": C_CAP_GPU_H,
        "remaining_after_77_gpu_hours": REMAINING_AFTER_77_GPU_H,
        "fits_remaining_after_77": bool(total_with_guard <= REMAINING_AFTER_77_GPU_H),
        "note": "overhead and failures are excluded from the linear estimate; actual epoch time and charges are recorded per root; admission uses the total with the guard",
    }


def build_stage_request_inputs(n_roots: int, *, split: str = PLAN_SPLIT_LABEL,
                               guard_gpu_hours: float = 0.0,
                               check_leadingones: bool = False) -> dict[str, Any]:
    plan = plan_roots(n_roots, split=split, check_leadingones=check_leadingones)
    cost = estimated_cost(n_roots, guard=guard_gpu_hours)
    return {
        "schema": SCHEMA_STAGE_INPUTS,
        "purpose": "development_pilot_only",
        "status": "draft_for_Science_stage_request",
        "code": {
            "restoration_commit": RESTORATION_COMMIT,
            "restoration_source_sha256": RESTORATION_SOURCE_SHA256,
            "restoration_test_sha256": RESTORATION_TEST_SHA256,
            "pilot_source_sha256": sha(Path(__file__).read_bytes()),
            "pins": {
                "branch": "codex/bc-sgddl-restore-20261219",
                "note": "coord/infra 446999cd2; Codex engineering PASS receipt pbc-20261219-77-restore-01",
            },
        },
        "data": {
            "source": "official CIFAR-10 Python training batches data_batch_1..5 only",
            "train_md5": list(TRAIN_MD5),
            "split": {"train": 45000, "validation": 5000, "official_test": "denied_never_loaded"},
            "preprocess": "RGB values divided by 255; no augmentation; canonical file order",
        },
        "model_and_actions": {
            "network": "two conv blocks (32, 64 channels, 3x3 padding 1, ReLU, 2x2 max pool), flatten, 10-logit linear",
            "optimizer": "momentum SGD b0=0, beta=0.9, no dampening/decay/nesterov",
            "rates": list(RATES),
            "prefix_rates": {"even_root": 0.001, "odd_root": 0.01},
            "continuation": CONTINUATION,
            "horizon": "prefix epochs 1-5; action epoch 6; continuation epochs 7-10",
            "precision": "deterministic FP32, one thread, no TF32, no mixed precision",
        },
        "plan": {
            "n_roots": plan["n_roots"],
            "prefix_counts": plan["prefix_counts"],
            "split": split,
            "seed_plan_sha256": plan["seed_plan_sha256"],
            "seed_collision": plan["seed_collision"],
            "planned_epoch_units_max": plan["n_roots"] * PLANNED_EPOCH_UNITS_PER_ROOT,
            "exact_count_fixed_before_run": plan["n_roots"],
            "empty_root_rule": "prefix divergence leaves an empty root with zero forks, counted against coverage, never replaced",
            "divergence_rule": "nonfinite loss/gradient/weight/optimizer buffer or epoch mean train/validation >= 20; assign 20 from that epoch onward; keep earlier epoch-6 target if failure is after epoch 6",
        },
        "analysis_plan": {
            "scope": "development pilot feasibility and development summaries only",
            "planned_vs_eligible": "report separately",
            "support": "per-prefix rate distributions, empirical epoch-6 and epoch-10 best-rate agreements and switches",
            "rank": "require at least 18 eligible roots per prefix and full unpenalized rank 9 of the (1,p,z) x rate design before freezing either ridge model",
            "divergences_and_failures": "tally by prefix, rate, epoch and trigger; preserve every attempt",
            "no_heldout_evaluation": True,
            "official_test": "never loaded",
            "prediction_digest_policy": "future evaluation stage commits features, forecasts and recommendations before any fork outcome; not done in this development pilot",
        },
        "per_root_record_schema": SCHEMA_ROOT,
        "cost_estimate": cost,
        "caps_and_rules": {
            "allocation_cap_gpu_hours": C_CAP_GPU_H,
            "remaining_after_77_gpu_hours": REMAINING_AFTER_77_GPU_H,
            "planned_roots_max": MAX_ROOTS,
            "failed_attempts_count": True,
            "no_automatic_retry": True,
            "preserve_every_failure": True,
            "compute_is_sole_remote_submitter": True,
            "stage_accept_and_plan_required": True,
        },
        "deliverables": [
            "per-root root_record.json and epoch trace files",
            "pilot summary with support, rank, divergences and failures",
            "actual epoch time, peak memory and GPU-hours per root",
            "no evaluation or held-out claim",
        ],
    }


def _restore_module():
    from r1.c3 import sgd_dl_restore as S
    return S


def scientific_epoch(model, opt, data, order, device, number, rate):
    """Run one epoch with v1.1 scientific-failure scoring instead of hard STOP."""
    import torch
    from torch import nn
    S = _restore_module()
    x, y, vx, vy = data
    opt.param_groups[0]["lr"] = rate
    losses = []
    bounds = []
    base = {"epoch": number, "rate": rate, "epoch_number": number}

    def fail(trigger: str, detail: str = "", batch_index=None):
        failure = {"trigger": trigger, "epoch": number, "rate": rate,
                   "batch_index": batch_index, "detail": detail}
        trace = dict(base)
        trace.update({"failed": True, "failure": failure, "train": None,
                      "val": None, "batches": list(bounds), "losses": list(losses)})
        return trace, failure

    idx = order.to(device=device, dtype=torch.long)
    first = None
    for i in range(0, len(order), S.BATCH):
        ids = idx[i:i + S.BATCH]
        xx, yy = x.index_select(0, ids), y.index_select(0, ids)
        if i == 0:
            first = S.fingerprint((xx, yy))
        per_example = nn.functional.cross_entropy(model(xx), yy, reduction="none")
        loss = per_example.mean()
        if not (torch.isfinite(per_example).all().item() and torch.isfinite(loss).item()):
            return fail("nonfinite_training_loss", batch_index=i)
        loss.backward()
        grads = [p.grad for p in model.parameters() if p.grad is not None]
        if any(not torch.isfinite(g).all().item() for g in grads):
            return fail("nonfinite_gradient", batch_index=i)
        opt.step()
        with torch.no_grad():
            params_ok = all(torch.isfinite(p).all().item() for p in model.parameters())
            buffers = [v for state in opt.state.values() for v in state.values()
                       if torch.is_tensor(v)]
            opt_ok = all(torch.isfinite(t).all().item() for t in buffers)
        if not params_ok:
            return fail("nonfinite_weight", batch_index=i)
        if not opt_ok:
            return fail("nonfinite_optimizer_buffer", batch_index=i)
        opt.zero_grad(set_to_none=True)
        losses.append(loss.item())
        bounds.append(len(ids))
    train = math.fsum(n * loss for n, loss in zip(bounds, losses)) / len(order)
    if not math.isfinite(train):
        return fail("nonfinite_epoch_train_loss")
    try:
        val, val_sha = S.validation(model, vx, vy, device)
    except ValueError as exc:
        if "nonfinite validation" in str(exc):
            return fail("nonfinite_validation")
        raise
    if not math.isfinite(val):
        return fail("nonfinite_validation")
    if max(train, val) >= DIVERGENCE_CEILING:
        return fail("divergence_ceiling", detail=f"train={train}, validation={val}")
    trace = {
        "epoch": number, "rate": rate, "train": train, "val": val, "val_sha": val_sha,
        "batches": bounds, "losses": losses, "order": S.fingerprint(order),
        "first": first, "steps": number * len(bounds), "validations": number,
        "rng": S.fingerprint(S.rng(device)),
        "model": S.fingerprint(model.state_dict()),
        "optimizer": S.fingerprint(opt.state_dict()),
        "failed": False,
    }
    return trace, None


def restore_pilot(state, factory, device, expected, *, split: str = PLAN_SPLIT_LABEL):
    """Restore a development checkpoint and require byte-identical pre-action state."""
    S = _restore_module()
    meta = state["meta"]
    require(meta.get("split") == split and meta["prefix"] == RATES[meta["root"] % 2]
            and meta["epoch"] == 5 and meta["config"] == expected["config"]
            and meta["seeds"] == seeds(meta["root"], split=split),
            "invalid development prefix, split or configuration")
    model, opt = S.initialize(factory, device, meta["prefix"])
    model.load_state_dict(state["model"], strict=True)
    opt.load_state_dict(state["optimizer"])
    for mod, mode in zip(model.modules(), state["modes"], strict=True):
        mod.train(mode)
    S.reset_rng(state["rng"])
    require(S.fingerprint(S.snapshot(model, opt, device, meta)) == expected["state"],
            "pre-action mismatch")
    return model, opt, meta


def _action_dir(folder: Path, action: int) -> Path:
    d = folder / f"action-{action}"
    d.mkdir(exist_ok=False)
    return d


def execute_root(folder: Path, root: int, data, device: str, config: str,
                 *, factory=None, split: str = PLAN_SPLIT_LABEL,
                 max_roots: int = MAX_ROOTS) -> dict[str, Any]:
    """Execute one development root and return its per-root record."""
    import torch
    S = _restore_module()
    require(type(root) is int and 0 <= root < max_roots, "development root out of range")
    factory = factory or S.network
    folder = Path(folder)
    folder.mkdir(exist_ok=False)
    t0 = time.monotonic()
    keys = seeds(root, split=split)
    prefix_rate = RATES[root % 2]
    p = root % 2
    random.seed(keys["init"])
    import numpy as np
    np.random.seed(keys["init"] & 0xFFFFFFFF)
    torch.manual_seed(keys["init"])
    model, opt = S.initialize(factory, device, prefix_rate)
    init = S.fingerprint(model.state_dict())
    orders = [torch.randperm(len(data[0]), generator=torch.Generator().manual_seed(k),
                             dtype=torch.int32) for k in keys["orders"]]
    history = []
    prefix_failure = None
    for i in range(PREFIX_EPOCHS):
        trace, failure = scientific_epoch(model, opt, data, orders[i], device, i + 1, prefix_rate)
        history.append(trace)
        S.store(folder / f"prefix-{i + 1}.json", encode({"trace": trace, "failure": failure}))
        if failure is not None:
            prefix_failure = failure
            break
    if prefix_failure is not None:
        record = {
            "schema": SCHEMA_ROOT, "split": split, "root": root, "prefix": prefix_rate,
            "p": p, "status": "EMPTY_PREFIX_FAILURE", "eligible": False,
            "prefix_failure": prefix_failure, "prefix_epoch_units": len(history),
            "planned_epoch_units": PLANNED_EPOCH_UNITS_PER_ROOT,
            "actual_epoch_units": len(history), "actions": {},
            "checkpoint": None, "elapsed_s": round(time.monotonic() - t0, 6),
        }
        S.store(folder / "root_record.json", encode(record))
        S.store(folder / "complete.json", encode(record))
        return record
    z = history[-1]["val"]
    meta = {
        "config": config, "split": split, "root": root, "prefix": prefix_rate,
        "p": p, "epoch": 5, "init": init, "seeds": keys,
        "numpy_seed": keys["init"] & 0xFFFFFFFF, "history": history,
        "orders": orders, "validation_order": torch.arange(len(data[2])),
        "last_two_losses": [[e["train"], e["val"]] for e in history[-2:]],
        "weights_norm": S.norm(model.parameters()),
        "momentum_norm": S.norm(s["momentum_buffer"] for s in opt.state.values()),
        "steps": history[-1]["steps"], "validations": 5, "next_epoch": 6,
        "remaining": 5, "batch_position": 0, "grads_zeroed": True,
        "loader_rng": None, "scheduler": None, "augmentation": None,
        "continuation": [CONTINUATION] * (BRANCH_EPOCHS - 1),
        "features": {"p": p, "z": z},
    }
    live = S.snapshot(model, opt, device, meta)
    receipt = S.save_checkpoint(folder, live)
    actions: dict[str, Any] = {}
    actual_units = PREFIX_EPOCHS
    for action_index, action_rate in enumerate(RATES):
        branch_meta_expected = meta
        state = S.read_checkpoint(folder, receipt)
        m, o, branch_meta = restore_pilot(state, factory, device, receipt, split=split)
        adir = _action_dir(folder, action_index)
        epoch6_raw = None
        terminal_raw = None
        traces = []
        failure = None
        lrs = [action_rate] + [CONTINUATION] * (BRANCH_EPOCHS - 1)
        for i, lr in enumerate(lrs):
            number = 6 + i
            trace, fail = scientific_epoch(m, o, data, branch_meta["orders"][5 + i],
                                           device, number, lr)
            S.store(adir / f"epoch-{number}.json", encode({"trace": trace, "failure": fail}))
            traces.append({"epoch": number, "failed": fail is not None, "failure": fail})
            actual_units += 1
            if fail is not None:
                failure = fail
                break
            if number == 6:
                epoch6_raw = trace["val"]
            terminal_raw = trace["val"]
        if failure is not None and failure["epoch"] <= 6:
            epoch6_loss = DIVERGENCE_CEILING
        else:
            epoch6_loss = epoch6_raw
        terminal_loss = DIVERGENCE_CEILING if failure is not None else terminal_raw
        doc = {
            "action": action_index, "rate": action_rate, "status": "FAILED" if failure else "COMPLETE",
            "failure": failure, "epoch6_loss": epoch6_loss,
            "terminal_loss": terminal_loss, "epoch6_raw": epoch6_raw,
            "terminal_raw": terminal_raw, "epochs_run": len(traces),
            "trace_epochs": [t["epoch"] for t in traces], "traces": traces,
        }
        S.store(adir / "action.json", encode(doc))
        actions[str(action_index)] = doc
        S.read_checkpoint(folder, receipt)
    record = {
        "schema": SCHEMA_ROOT, "split": split, "root": root, "prefix": prefix_rate,
        "p": p, "status": "ELIGIBLE", "eligible": True, "prefix_failure": None,
        "prefix_epoch_units": PREFIX_EPOCHS, "features": {"p": p, "z": z},
        "checkpoint": {"manifest_sha": sha(encode(receipt)), "state_fingerprint": receipt["state"]},
        "actions": actions, "planned_epoch_units": PLANNED_EPOCH_UNITS_PER_ROOT,
        "actual_epoch_units": actual_units, "elapsed_s": round(time.monotonic() - t0, 6),
    }
    S.store(folder / "root_record.json", encode(record))
    S.store(folder / "complete.json", encode(record))
    return record


def design_row(p: int, z: float, rate: float) -> list[float]:
    """Nine-column v1.1 ridge design row for one state and candidate rate."""
    i01 = 1.0 if math.isclose(float(rate), 0.01, rel_tol=0.0, abs_tol=1e-12) else 0.0
    i05 = 1.0 if math.isclose(float(rate), 0.05, rel_tol=0.0, abs_tol=1e-12) else 0.0
    return [1.0, float(p), float(z), i01, float(p) * i01, float(z) * i01,
            i05, float(p) * i05, float(z) * i05]


def _ranks(losses: Mapping[str, float]) -> str:
    return min(RATES, key=lambda r: (losses[str(r)] if str(r) in losses else losses[r], r))


def _best_rate(values: Mapping[str, float]) -> float:
    return min(RATES, key=lambda r: (values[str(r)] if str(r) in values else values[r], r))


def summarize_pilot(records: Sequence[Mapping[str, Any]], planned_roots: int, *,
                    split: str = PLAN_SPLIT_LABEL) -> dict[str, Any]:
    """Summarize development pilot feasibility, support, rank, divergences and failures."""
    import numpy as np
    n = validate_root_count(planned_roots)
    seen = {}
    for rec in records:
        require(isinstance(rec, Mapping) and rec.get("schema") == SCHEMA_ROOT,
                "invalid root record")
        root = rec.get("root")
        require(type(root) is int and 0 <= root < n and root not in seen,
                "root record key invalid or duplicated")
        seen[root] = rec
    planned_ids = list(range(n))
    missing = sorted(set(planned_ids) - set(seen))
    prefix_planned = {str(PREFIX_RATES[p]): sum(1 for i in range(n) if i % 2 == p)
                      for p in (0, 1)}
    prefix_eligible = {str(PREFIX_RATES[p]): sum(
        1 for i in range(n) if i % 2 == p and i in seen and seen[i].get("eligible") is True)
        for p in (0, 1)}
    prefix_empty = {str(PREFIX_RATES[p]): sum(
        1 for i in range(n) if i % 2 == p and i in seen and seen[i].get("status") == "EMPTY_PREFIX_FAILURE")
        for p in (0, 1)}
    divergence = []
    branch_failures = []
    loss_by_action: dict[str, dict[str, list[float]]] = {str(r): {"epoch6": [], "terminal": []} for r in RATES}
    failed_by_action = {str(r): 0 for r in RATES}
    complete_by_action = {str(r): 0 for r in RATES}
    best_epoch6 = {str(PREFIX_RATES[p]): {str(r): 0 for r in RATES} for p in (0, 1)}
    best_terminal = {str(PREFIX_RATES[p]): {str(r): 0 for r in RATES} for p in (0, 1)}
    switches = 0
    switch_directions: dict[str, int] = {}
    design_rows = []
    eligible_records = []
    for root in planned_ids:
        rec = seen.get(root)
        if rec is None:
            continue
        if rec.get("status") == "EMPTY_PREFIX_FAILURE":
            f = rec.get("prefix_failure") or {}
            divergence.append({"root": root, "prefix": rec.get("prefix"), "scope": "prefix",
                               "epoch": f.get("epoch"), "trigger": f.get("trigger"),
                               "detail": f.get("detail")})
            continue
        if rec.get("eligible") is not True:
            continue
        eligible_records.append(rec)
        feature = rec.get("features") or {}
        p = int(feature.get("p", rec.get("p")))
        z = float(feature.get("z"))
        for rate in RATES:
            design_rows.append(design_row(p, z, rate))
        ep6_losses = {}
        term_losses = {}
        actions = rec.get("actions") or {}
        for idx, rate in enumerate(RATES):
            action = actions.get(str(idx))
            if action is None:
                continue
            status = action.get("status")
            if status == "FAILED":
                failed_by_action[str(rate)] += 1
                f = action.get("failure") or {}
                branch_failures.append({
                    "root": root, "prefix": rec.get("prefix"), "rate": rate,
                    "epoch": f.get("epoch"), "trigger": f.get("trigger"),
                    "detail": f.get("detail"),
                })
            else:
                complete_by_action[str(rate)] += 1
            e6 = float(action.get("epoch6_loss"))
            term = float(action.get("terminal_loss"))
            ep6_losses[str(rate)] = e6
            term_losses[str(rate)] = term
            loss_by_action[str(rate)]["epoch6"].append(e6)
            loss_by_action[str(rate)]["terminal"].append(term)
        if len(ep6_losses) == len(RATES) and len(term_losses) == len(RATES):
            b6 = _best_rate(ep6_losses)
            bt = _best_rate(term_losses)
            best_epoch6[str(rec["prefix"])][str(b6)] += 1
            best_terminal[str(rec["prefix"])][str(bt)] += 1
            if b6 != bt:
                switches += 1
                key = f"{b6}->{bt}"
                switch_directions[key] = switch_directions.get(key, 0) + 1
    matrix = np.asarray(design_rows, dtype=float)
    if matrix.size:
        rank = int(np.linalg.matrix_rank(matrix))
        design_rows_n = int(matrix.shape[0])
    else:
        rank = 0
        design_rows_n = 0
    design_full_rank = bool(rank == DESIGN_COLUMNS)
    prefixes_ge_18 = all(prefix_eligible[str(PREFIX_RATES[p])] >= MIN_ELIGIBLE_PER_PREFIX
                         for p in (0, 1))
    per_rate_summary = {}
    for rate in RATES:
        ep6 = loss_by_action[str(rate)]["epoch6"]
        term = loss_by_action[str(rate)]["terminal"]
        per_rate_summary[str(rate)] = {
            "complete_branches": complete_by_action[str(rate)],
            "failed_branches": failed_by_action[str(rate)],
            "mean_epoch6_loss": round(math.fsum(ep6) / len(ep6), 12) if ep6 else None,
            "mean_terminal_loss": round(math.fsum(term) / len(term), 12) if term else None,
        }
    vary_within_prefix = {}
    for p in (0, 1):
        label = str(PREFIX_RATES[p])
        vary_within_prefix[label] = sum(
            1 for r in RATES if best_terminal[label][str(r)] > 0) > 1
    return {
        "schema": SCHEMA_SUMMARY,
        "split": split,
        "planned_roots": n,
        "returned_roots": len(seen),
        "missing_roots": missing,
        "eligible_roots": len(eligible_records),
        "prefix_planned": prefix_planned,
        "prefix_eligible": prefix_eligible,
        "prefix_empty": prefix_empty,
        "design_rows": design_rows_n,
        "design_columns": DESIGN_COLUMNS,
        "design_rank": rank,
        "design_full_rank": design_full_rank,
        "model_fit_eligible": bool(prefixes_ge_18 and design_full_rank),
        "min_eligible_per_prefix": MIN_ELIGIBLE_PER_PREFIX,
        "eligible_ge_18_per_prefix": bool(prefixes_ge_18),
        "per_rate": per_rate_summary,
        "best_rate_counts_epoch6": best_epoch6,
        "best_rate_counts_terminal": best_terminal,
        "switch_count_terminal_vs_epoch6": switches,
        "switch_directions": switch_directions,
        "recommendations_vary_within_prefix_empirical": vary_within_prefix,
        "prefix_divergences": divergence,
        "branch_failures": branch_failures,
        "divergence_count": len(divergence),
        "branch_failure_count": len(branch_failures),
        "heldout_evaluation": False,
        "official_test": "never_loaded",
        "note": "Development pilot summary only; no held-out evaluation, policy freeze or claim.",
    }


def execute_pilot(out_dir: Path, n_roots: int, data, device: str, config: str, *,
                  factory=None, split: str = PLAN_SPLIT_LABEL,
                  config_doc: Mapping[str, Any] | None = None) -> dict[str, Any]:
    n = validate_root_count(n_roots)
    S = _restore_module()
    out_dir = Path(out_dir)
    # Exactly one exclusive directory creation, before anything is written.
    out_dir.mkdir(exist_ok=False)
    if config_doc is not None:
        S.store(out_dir / "config.json", encode(config_doc))
    records = []
    t0 = time.monotonic()
    try:
        for root in range(n):
            records.append(execute_root(out_dir / f"root-{root}", root, data, device, config,
                                        factory=factory, split=split, max_roots=n))
        summary = summarize_pilot(records, n, split=split)
        summary["elapsed_s"] = round(time.monotonic() - t0, 6)
        S.store(out_dir / "summary.json", encode(summary))
        S.store(out_dir / "COMPLETE.json", encode({"status": "COMPLETE", "roots": n,
                                                   "summary_sha256": sha(encode(summary))}))
        return summary
    except Exception as exc:
        S.store(out_dir / "STOP.json", encode({"status": "STOP", "reason": str(exc),
                                               "elapsed_s": round(time.monotonic() - t0, 6)}))
        raise


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="mode", required=True)
    p_plan = sub.add_parser("plan")
    p_plan.add_argument("--roots", type=int, default=MAX_ROOTS)
    p_plan.add_argument("--out", type=Path, required=True)
    p_plan.add_argument("--check-leadingones", action="store_true")
    p_run = sub.add_parser("run")
    p_run.add_argument("--roots", type=int, default=MAX_ROOTS)
    p_run.add_argument("--train-dir", type=Path, required=True)
    p_run.add_argument("--out", type=Path, required=True)
    p_run.add_argument("--commit", required=True)
    p_run.add_argument("--device", choices=("cpu", "cuda"), default="cuda")
    args = parser.parse_args(argv)
    if args.mode == "plan":
        doc = build_stage_request_inputs(args.roots, check_leadingones=args.check_leadingones)
        raw = (json.dumps(doc, indent=1, sort_keys=True, allow_nan=False) + "\n").encode()
        args.out.parent.mkdir(parents=True, exist_ok=True)
        fd = os.open(args.out, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        try:
            os.write(fd, raw)
            os.fsync(fd)
        finally:
            os.close(fd)
        print(json.dumps({"out": str(args.out), "sha256": sha(raw),
                          "n_roots": doc["plan"]["n_roots"],
                          "estimated_gpu_hours_total": doc["cost_estimate"]["estimated_gpu_hours_total"]},
                         sort_keys=True))
        return 0
    require(len(args.commit) == 40 and all(c in "0123456789abcdef" for c in args.commit), "commit")
    S = _restore_module()
    S.configure(args.device)
    try:
        S.load_training(args.train_dir, "test")
    except PermissionError:
        pass
    else:
        raise ValueError("test split is accessible")
    data, split_info = S.load_training(args.train_dir)
    env = S.pins(args.device, split_info, args.commit)
    env["pilot"] = "development_pilot_only"
    env["pilot_source_sha256"] = sha(Path(__file__).read_bytes())
    env["restoration_source_sha256"] = RESTORATION_SOURCE_SHA256
    env["restoration_commit"] = RESTORATION_COMMIT
    plan = plan_roots(args.roots)
    env["plan"] = plan
    import torch
    data = tuple(t.to(args.device, dtype=torch.float32).div_(255) if i % 2 == 0
                 else t.to(args.device) for i, t in enumerate(data))
    summary = execute_pilot(args.out, args.roots, data, args.device,
                            sha(encode(env)), split=PLAN_SPLIT_LABEL, config_doc=env)
    print("COMPLETE", summary["planned_roots"], "roots", summary["eligible_roots"], "eligible")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
