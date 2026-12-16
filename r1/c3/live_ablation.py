"""§4A live-policy controls on synthetic fixtures (local/20261216-04, tier 2).

Implements the reusable interfaces requested by the Science design ruling of 16 Dec
(§2–§5, §8) without any real campaign, model service, real audit, D.3-outcome tuning
or edit of the 11 pinned files:

(a) DonorBank (OFFLINE RECORD ONLY; live M omitted by the accepted §4A branch because
    donor support failed): exact-cell lookup, canonical parent ordering, parent drawn
    uniformly then row within parent, independent seeded stream by start and request,
    no same-parent donor, outcome-free interface, fail closed on an empty cell; no live
    run may build an M arm or issue shadow donor calls;
(b) ContextModel X: pre-action CPU kNN with the v1.1 §2 features, trained on the
    757 Sweep-2 training rows only, full vs reduced chosen by masked-count
    availability before fit, edit-invariance and no current-edit/outcome features;
(c) SharedRuleLayer for F, M and X REPLAY ONLY: one offline A5 rule layer so only the
    supplied 12-bin vector differs; live F/M/X policies must use the released
    ``D3SidecarRuleController`` through ``r1.c3.a4_live_binding``;
(d) ForecastLedger: append-only, hash-chained forecast/donor ledger sealed before
    action, rejects outcome/decision/audit fields, and exposes only the supplied
    vector to the policy (donor identity hidden);
(e) analysis helpers: task-equal mean, Welch–Satterthwaite interval, paired
    within-task whole-start bootstrap preserving all arms together;
plus a read-only G2 LADDER constant loader/check for the locked simple comparator.

No real data, model inference, audit or launch is present.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
from collections import Counter, defaultdict
from pathlib import Path
from typing import Mapping, Sequence

import numpy as np
from scipy import stats

from r1.c3 import arms, d3_constants, rules
from r1.c3.labels import INERT, N_BINS

SCHEMA = "paperb_a4_live_controls/v1"
PRICE_UNITS = 0.1
TAU_FLOOR_Z = 0.15
BOOTSTRAP_DRAWS = 2000
BOOTSTRAP_SEED = 20261216
A4_TASKS = ("digits_mlp", "openml_breast_w", "openml_climate", "openml_credit_approval",
            "openml_ionosphere", "openml_sonar", "tabular_mlp")
G2_REL = "docs/r1/reports/d3_g2_20261127/d3_constants.json"
G2_SHA256 = "4f5f686be8f0210bcb27dfe0968296d68cf54e7266fb72c9038e741163776a93"
G2_C_EXPECTED = (-1.3, 0.3, 2.85, -0.1, -0.05, -0.75, -0.8)
DONOR_LOOKUP_DOMAIN = "paperb-a4-donor/v1"
X_MODEL_SCHEMA = "paperb_a4_reduced_x_model/v1"
X_K_NEIGHBORS = 20
X_SHRINKAGE = 10


class A4Error(ValueError):
    """A refusal for invalid synthetic inputs, empty cell, drift or analysis input."""


def sha256_bytes(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _finite(x) -> bool:
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(float(x))


def _dist12(value, what: str) -> np.ndarray:
    if not isinstance(value, (list, tuple, np.ndarray)):
        raise A4Error(f"{what}: 12-bin distribution required")
    arr = np.asarray(value, dtype=float)
    if arr.shape != (N_BINS,) or not np.all(np.isfinite(arr)) or np.any(arr < 0.0):
        raise A4Error(f"{what}: need 12 finite nonnegative probabilities")
    if not np.isclose(float(arr.sum()), 1.0, atol=1e-6, rtol=0.0):
        raise A4Error(f"{what}: probabilities must sum to 1 within 1e-6")
    return arr / float(arr.sum())


def _reject_outcome_keys(value, where=""):
    forbidden = {"delta_label", "delta_hat", "delta_true", "delta_audit", "audit", "audit_value",
                 "outcome", "gain", "soft", "target", "label", "label_kind", "decision", "keep",
                 "kept", "discarded", "execute", "y", "y_eval", "y_train"}
    if isinstance(value, Mapping):
        for k, v in value.items():
            low = str(k).casefold()
            if low in forbidden or any(tok in low for tok in ("audit", "outcome", "delta_label")):
                raise A4Error(f"{where}: outcome/decision/audit key {k!r} is not allowed in this interface")
            _reject_outcome_keys(v, f"{where}.{k}")
    elif isinstance(value, (list, tuple)):
        for i, v in enumerate(value):
            _reject_outcome_keys(v, f"{where}[{i}]")


# ------------------------------------------------------------------------------------------- donor bank

DONOR_FIELDS = ("proposal_id", "root_id", "task", "proposer_revision", "decoding",
                "memory_mode", "edit_class", "remaining_workers", "vector")


def worker_half(remaining_workers: int) -> str:
    if isinstance(remaining_workers, bool) or not isinstance(remaining_workers, int):
        raise A4Error("remaining_workers must be an int 1..20")
    if 1 <= remaining_workers <= 10:
        return "1-10"
    if 11 <= remaining_workers <= 20:
        return "11-20"
    raise A4Error(f"remaining_workers outside 1..20: {remaining_workers}")


def donor_cell_key(row: Mapping, *, collapse_worker_half: bool = False) -> tuple:
    try:
        task = row["task"]
        rev = row["proposer_revision"]
        dec = row["decoding"]
        mode = row["memory_mode"]
        cls = row["edit_class"]
        half = "all" if collapse_worker_half else worker_half(row["remaining_workers"])
    except KeyError as exc:
        raise A4Error(f"donor cell field missing: {exc.args[0]}") from exc
    if cls not in ("structural", "local"):
        raise A4Error(f"edit_class must be structural or local, got {cls!r}")
    for name, value in (("task", task), ("proposer_revision", rev), ("decoding", dec), ("memory_mode", mode)):
        if not isinstance(value, (str, int)) or isinstance(value, bool) or value == "":
            raise A4Error(f"donor cell field {name} is invalid: {value!r}")
    return (task, rev, dec, mode, cls, half)


class DonorBank:
    """OFFLINE RECORD ONLY donor bank with seeded exact-cell lookup.

    Live M is omitted by the accepted §4A branch (donor support failed); do not use this
    class to construct a live policy or shadow donor call.
    """

    def __init__(self, rows: Sequence[Mapping], *, collapse_worker_half: bool = False):
        if not rows:
            raise A4Error("donor bank is empty")
        self.collapse_worker_half = bool(collapse_worker_half)
        cleaned = []
        seen = set()
        for raw in rows:
            if not isinstance(raw, Mapping):
                raise A4Error("each donor row must be a mapping")
            missing = set(DONOR_FIELDS) - set(raw)
            if missing:
                raise A4Error(f"donor row missing fields {sorted(missing)}")
            _reject_outcome_keys(raw, f"donor {raw.get('proposal_id')}")
            pid = raw["proposal_id"]
            if not isinstance(pid, str) or not pid or pid in seen:
                raise A4Error(f"invalid or duplicate donor proposal_id {pid!r}")
            seen.add(pid)
            root = raw["root_id"]
            if not isinstance(root, str) or not root:
                raise A4Error(f"donor {pid}: root_id must be a non-empty string")
            vector = _dist12(raw["vector"], f"donor {pid} vector")
            cell = donor_cell_key(raw, collapse_worker_half=self.collapse_worker_half)
            cleaned.append({
                "proposal_id": pid, "root_id": root, "cell": cell,
                "vector": vector, "record": {k: raw[k] for k in DONOR_FIELDS if k != "vector"},
            })
        self._rows = sorted(cleaned, key=lambda r: (r["cell"], r["root_id"], r["proposal_id"]))
        self._by_cell = defaultdict(list)
        for r in self._rows:
            self._by_cell[r["cell"]].append(r)
        self._by_parent = {cell: defaultdict(list) for cell in self._by_cell}
        for cell, items in self._by_cell.items():
            for item in items:
                self._by_parent[cell][item["root_id"]].append(item)

    @staticmethod
    def stream_seed(start_id: str, request_index: int) -> int:
        if not isinstance(start_id, str) or not start_id:
            raise A4Error("start_id must be a non-empty string")
        if isinstance(request_index, bool) or not isinstance(request_index, int) or request_index < 0:
            raise A4Error("request_index must be a nonnegative int")
        digest = hashlib.sha256(f"{DONOR_LOOKUP_DOMAIN}|{start_id}|{request_index}".encode()).digest()[:8]
        return int.from_bytes(digest, "big")

    def lookup(self, recipient: Mapping, *, start_id: str, request_index: int) -> dict:
        """Seeded donor choice: uniform parent, then uniform row within parent; never same parent."""
        cell = donor_cell_key(recipient, collapse_worker_half=self.collapse_worker_half)
        recipient_root = recipient.get("root_id")
        if not isinstance(recipient_root, str) or not recipient_root:
            raise A4Error("recipient needs a non-empty root_id")
        cell_rows = self._by_cell.get(cell, [])
        parent_rows = {}
        for r in cell_rows:
            if r["root_id"] == recipient_root:
                continue
            parent_rows.setdefault(r["root_id"], []).append(r)
        parents = sorted(parent_rows)
        if not parents:
            raise A4Error(f"empty donor cell {cell!r} after excluding recipient parent")
        seed = self.stream_seed(start_id, request_index)
        rng = np.random.Generator(np.random.PCG64(seed))
        u_parent, u_row = (float(x) for x in rng.random(2))
        p_idx = min(int(u_parent * len(parents)), len(parents) - 1)
        parent = parents[p_idx]
        rows = sorted(parent_rows[parent], key=lambda r: r["proposal_id"])
        r_idx = min(int(u_row * len(rows)), len(rows) - 1)
        chosen = rows[r_idx]
        return {
            "parent_id": parent, "donor_id": chosen["proposal_id"],
            "vector": chosen["vector"].copy(), "cell": cell,
            "draws": [u_parent, u_row], "parent_index": p_idx, "row_index": r_idx,
            "eligible_parent_count": len(parents), "eligible_parents": parents,
            "stream_seed": seed,
        }

    def supplied_vector(self, recipient: Mapping, *, start_id: str, request_index: int) -> np.ndarray:
        """Policy-facing lookup: the supplied vector only, no donor identity or outcome."""
        return self.lookup(recipient, start_id=start_id, request_index=request_index)["vector"].copy()

    def support_report(self, *, min_parents: int = 2, live_cells: Sequence[Mapping] | None = None) -> dict:
        """Leave-one-parent-out and optional reachable-live-cell donor-parent counts."""
        if isinstance(min_parents, bool) or not isinstance(min_parents, int) or min_parents < 1:
            raise A4Error("min_parents must be a positive int")
        failures = []
        min_seen = None
        cells = {}
        for cell, items in sorted(self._by_cell.items()):
            parents = sorted({r["root_id"] for r in items})
            counts = {}
            for held in parents:
                n = len(parents) - 1
                counts[held] = n
                min_seen = n if min_seen is None else min(min_seen, n)
                if n < min_parents:
                    failures.append({"kind": "held_out_parent", "cell": list(cell), "parent": held,
                                     "remaining_donor_parents": n})
            cells[str(cell)] = {"parents": parents, "held_out_counts": counts}
        if live_cells is not None:
            for raw in live_cells:
                cell = donor_cell_key(raw, collapse_worker_half=self.collapse_worker_half)
                n = len({r["root_id"] for r in self._by_cell.get(cell, [])})
                min_seen = n if min_seen is None else min(min_seen, n)
                cells[str(cell)] = {**cells.get(str(cell), {}), "live_cell_parents": n}
                if n < min_parents:
                    failures.append({"kind": "live_cell", "cell": list(cell), "remaining_donor_parents": n})
        return {"ok": not failures, "min_remaining_parents": min_seen, "failures": failures,
                "cells": cells, "min_parents_required": min_parents,
                "collapse_worker_half": self.collapse_worker_half}


# -------------------------------------------------------------------------------------- context model X

X_BASE_FEATURES = (
    "remaining_worker_credits", "manager_calls", "incumbent_metric", "recorded_gain_sigma",
    "previous_keeps", "trials_since_last_keep", "recent_increment_1", "recent_increment_2",
    "recent_increment_3", "history_length",
)
X_MISSING_INDICATORS = (
    "missing_trials_since_last_keep", "missing_recent_increment_1", "missing_recent_increment_2",
    "missing_recent_increment_3",
)
X_REQUIRED_FIELDS = ("proposal_id", "task", "mode", "remaining_worker_credits", "manager_calls",
                     "incumbent_metric", "recorded_gain_sigma", "previous_keeps", "history_length",
                     "recent_increments_sigma")


def choose_x_mode(training_rows: Sequence[Mapping], eligible_rows: Sequence[Mapping] = ()) -> dict:
    """Choose full vs reduced X by masked-count availability only, before any fit/scoring."""
    rows = list(training_rows) + list(eligible_rows)
    missing = []
    for r in rows:
        v = r.get("masked_dropped_lines")
        if isinstance(v, bool) or not isinstance(v, int) or v < 0:
            missing.append(r.get("proposal_id"))
    if missing:
        return {"mode": "reduced", "reason": "masked dropped-line count unavailable",
                "missing_count": len(missing), "missing_examples": missing[:3],
                "features": list(X_BASE_FEATURES) + list(X_MISSING_INDICATORS) + ["mode_is_second"]}
    return {"mode": "full", "reason": "complete masked dropped-line count",
            "missing_count": 0, "missing_examples": [],
            "features": list(X_BASE_FEATURES) + ["masked_dropped_lines"]
                        + list(X_MISSING_INDICATORS) + ["mode_is_second"]}


def _x_raw(row: Mapping, *, mode: str) -> tuple[list[float | None], list[int]]:
    missing_req = [k for k in X_REQUIRED_FIELDS + ("previous_keeps", "history_length") if k not in row]
    if missing_req:
        raise A4Error(f"{row.get('proposal_id')}: X row missing required fields {sorted(set(missing_req))}")
    pid = row.get("proposal_id")
    if not isinstance(pid, str) or not pid:
        raise A4Error("X row needs a non-empty proposal_id")
    if not isinstance(row.get("task"), str) or not row["task"]:
        raise A4Error(f"{pid}: task required")
    for name in ("remaining_worker_credits", "manager_calls", "incumbent_metric",
                 "recorded_gain_sigma", "previous_keeps", "history_length"):
        if not _finite(row[name]):
            raise A4Error(f"{pid}: {name} must be finite")
    if float(row["remaining_worker_credits"]) < 0 or float(row["manager_calls"]) < 0:
        raise A4Error(f"{pid}: credits and calls must be nonnegative")
    prev_keeps = row["previous_keeps"]
    if isinstance(prev_keeps, bool) or not isinstance(prev_keeps, int) or prev_keeps < 0:
        raise A4Error(f"{pid}: previous_keeps must be a nonnegative int")
    vals: list[float | None] = [
        float(row["remaining_worker_credits"]), float(row["manager_calls"]),
        float(row["incumbent_metric"]), float(row["recorded_gain_sigma"]), float(prev_keeps),
    ]
    inds = []
    trials = row.get("trials_since_last_keep")
    if prev_keeps == 0 or trials is None:
        vals.append(None)
        inds.append(1)
    elif _finite(trials):
        vals.append(float(trials))
        inds.append(0)
    else:
        raise A4Error(f"{pid}: trials_since_last_keep must be finite or absent before first keep")
    rec = row.get("recent_increments_sigma") or []
    if not isinstance(rec, (list, tuple)):
        raise A4Error(f"{pid}: recent_increments_sigma must be a list")
    for k in range(3):
        if k < len(rec) and rec[k] is not None:
            if not _finite(rec[k]):
                raise A4Error(f"{pid}: recent increment {k} must be finite")
            vals.append(float(rec[k]))
            inds.append(0)
        else:
            vals.append(None)
            inds.append(1)
    vals.append(float(row["history_length"]))
    if mode == "full":
        v = row.get("masked_dropped_lines")
        if isinstance(v, bool) or not isinstance(v, int) or v < 0:
            raise A4Error(f"{pid}: full X needs a valid masked_dropped_lines count")
        vals.append(float(v))
    return vals, inds


def _valid_target(value, what: str) -> np.ndarray:
    return _dist12(value, what)


class ContextModel:
    """CPU kNN context-only forecaster X / reduced X (v1.1 §2 plus minors 7da6b322)."""

    def __init__(self, *, expected_training_rows: int | None = 757):
        self.expected_training_rows = expected_training_rows
        self.fitted = False

    def fit(self, training_rows: Sequence[Mapping], *, mode: str = "auto",
            eligible_rows: Sequence[Mapping] = ()) -> "ContextModel":
        if mode == "auto":
            choice = choose_x_mode(training_rows, eligible_rows)
            mode = choice["mode"]
            self.mode_reason = choice["reason"]
        elif mode in ("full", "reduced"):
            self.mode_reason = "explicitly selected before fit"
        else:
            raise A4Error("X mode must be auto, full or reduced")
        if self.expected_training_rows is not None and len(training_rows) != self.expected_training_rows:
            raise A4Error(f"X must be trained on exactly {self.expected_training_rows} rows, got {len(training_rows)}")
        if not training_rows:
            raise A4Error("no X training rows")
        self.mode = mode
        self.base_features = list(X_BASE_FEATURES) + (["masked_dropped_lines"] if mode == "full" else [])
        self.feature_names = self.base_features + list(X_MISSING_INDICATORS) + ["mode_is_second"]
        modes = sorted({r["mode"] for r in training_rows})
        if len(modes) > 2:
            raise A4Error(f"more than two memory modes in X training: {modes}")
        self.modes = modes
        self.second_mode = modes[1] if len(modes) == 2 else None
        self._by_task = {}
        seen = set()
        task_rows = defaultdict(list)
        for row in training_rows:
            pid = row.get("proposal_id")
            if not isinstance(pid, str) or not pid or pid in seen:
                raise A4Error(f"invalid or duplicate X training proposal_id {pid!r}")
            seen.add(pid)
            if row.get("mode") not in self.modes:
                raise A4Error(f"{pid}: mode missing")
            vals, inds = _x_raw(row, mode=mode)
            target = _valid_target(row.get("target"), f"{pid} target")
            task_rows[row["task"]].append((row, vals, inds, target))
        for task, items in sorted(task_rows.items()):
            n = len(items)
            # observed task means / population SDs for base features; missing fills with mean
            raw = np.array([[np.nan if v is None else float(v) for v in vals] for _, vals, _, _ in items],
                           dtype=float)
            means, sds = [], []
            for j in range(raw.shape[1]):
                col = raw[:, j]
                obs = col[~np.isnan(col)]
                if len(obs) == 0:
                    means.append(0.0)
                    sds.append(0.0)
                else:
                    means.append(float(obs.mean()))
                    sds.append(float(obs.std(ddof=0)))
            features, ids, targets = [], [], []
            for row, vals, inds, target in sorted(items, key=lambda x: x[0]["proposal_id"]):
                std = []
                for j, v in enumerate(vals):
                    if v is None or sds[j] == 0.0:
                        std.append(0.0)
                    else:
                        std.append((float(v) - means[j]) / sds[j])
                xi = std + [float(i) for i in inds] + [
                    1.0 if self.second_mode is not None and row["mode"] == self.second_mode else 0.0]
                features.append(xi)
                ids.append(row["proposal_id"])
                targets.append(target)
            self._by_task[task] = {
                "means": means, "sds": sds, "ids": ids,
                "X": np.asarray(features, dtype=float), "Y": np.asarray(targets, dtype=float),
                "T": np.mean(np.asarray(targets, dtype=float), axis=0),
            }
        self.fitted = True
        return self

    def features(self, rows: Sequence[Mapping]) -> np.ndarray:
        if not self.fitted:
            raise A4Error("X model is not fitted")
        out = []
        for row in rows:
            if row.get("task") not in self._by_task:
                raise A4Error(f"{row.get('proposal_id')}: task {row.get('task')!r} has no X training support")
            if row.get("mode") not in self.modes:
                raise A4Error(f"{row.get('proposal_id')}: mode {row.get('mode')!r} was not observed in X training")
            vals, inds = _x_raw(row, mode=self.mode)
            m = self._by_task[row["task"]]
            std = []
            for j, v in enumerate(vals):
                if v is None or m["sds"][j] == 0.0:
                    std.append(0.0)
                else:
                    std.append((float(v) - m["means"][j]) / m["sds"][j])
            out.append(std + [float(i) for i in inds] + [
                1.0 if self.second_mode is not None and row["mode"] == self.second_mode else 0.0])
        return np.asarray(out, dtype=float)

    def predict(self, rows: Sequence[Mapping]) -> list[np.ndarray]:
        if not self.fitted:
            raise A4Error("X model is not fitted")
        if not rows:
            return []
        Xq = self.features(rows)
        out = []
        for row, xq in zip(rows, Xq):
            m = self._by_task[row["task"]]
            dist = ((m["X"] - xq) ** 2).sum(axis=1)
            order = sorted(range(len(m["ids"])), key=lambda i: (float(dist[i]), m["ids"][i]))
            k = min(20, len(order))
            neigh = m["Y"][order[:k]]
            pred = (neigh.sum(axis=0) + 10.0 * m["T"]) / (k + 10.0)
            out.append(pred / pred.sum())
        return out

    def to_payload(self) -> dict:
        """Serializable frozen model payload (the same schema ``fit_rows`` writes to model.json)."""
        if not self.fitted:
            raise A4Error("X model is not fitted")
        return {
            "schema": X_MODEL_SCHEMA,
            "mode": self.mode,
            "reason": getattr(self, "mode_reason", ""),
            "features": list(self.feature_names),
            "base_features": list(self.base_features),
            "modes": list(self.modes),
            "second_mode": self.second_mode,
            "k_neighbors": X_K_NEIGHBORS,
            "shrinkage": X_SHRINKAGE,
            "tasks": {
                task: {
                    "means": [float(x) for x in m["means"]],
                    "sds": [float(x) for x in m["sds"]],
                    "ids": list(m["ids"]),
                    "X": np.asarray(m["X"], float).tolist(),
                    "Y": np.asarray(m["Y"], float).tolist(),
                    "T": [float(x) for x in m["T"]],
                }
                for task, m in sorted(self._by_task.items())
            },
        }

    @classmethod
    def from_payload(cls, payload: Mapping) -> "ContextModel":
        """Rebuild a frozen X model from ``model.json`` content, failing closed on any inconsistency."""
        if not isinstance(payload, Mapping):
            raise A4Error("X model payload must be a mapping")
        if payload.get("schema") != X_MODEL_SCHEMA:
            raise A4Error(f"unexpected X model schema {payload.get('schema')!r}")
        mode = payload.get("mode")
        if mode not in ("reduced", "full"):
            raise A4Error(f"invalid X model mode {mode!r}")
        if payload.get("k_neighbors") != X_K_NEIGHBORS or payload.get("shrinkage") != X_SHRINKAGE:
            raise A4Error("X model k_neighbors/shrinkage differ from the frozen 20/10 values")
        base = list(payload.get("base_features") or [])
        features = list(payload.get("features") or [])
        expected_base = list(X_BASE_FEATURES) + (["masked_dropped_lines"] if mode == "full" else [])
        expected_features = expected_base + list(X_MISSING_INDICATORS) + ["mode_is_second"]
        if base != expected_base or features != expected_features:
            raise A4Error("X model feature schema differs from the frozen context model")
        modes = payload.get("modes")
        if not isinstance(modes, list) or not modes or len(modes) > 2 or modes != sorted(modes):
            raise A4Error("X model modes are invalid")
        second = payload.get("second_mode")
        if (len(modes) == 2 and second != modes[1]) or (len(modes) == 1 and second is not None):
            raise A4Error("X model second_mode is inconsistent with modes")
        tasks = payload.get("tasks")
        if not isinstance(tasks, Mapping) or not tasks:
            raise A4Error("X model has no task tables")
        model = cls(expected_training_rows=None)
        model.mode = mode
        model.mode_reason = str(payload.get("reason", ""))
        model.base_features = base
        model.feature_names = features
        model.modes = list(modes)
        model.second_mode = second
        model._by_task = {}
        width = len(features)
        base_width = len(base)
        for task, item in tasks.items():
            if not isinstance(task, str) or not task or not isinstance(item, Mapping):
                raise A4Error("X model task table is malformed")
            means = np.asarray(item.get("means"), dtype=float)
            sds = np.asarray(item.get("sds"), dtype=float)
            ids = item.get("ids")
            X = np.asarray(item.get("X"), dtype=float)
            Y = np.asarray(item.get("Y"), dtype=float)
            T = np.asarray(item.get("T"), dtype=float)
            if means.shape != (base_width,) or sds.shape != (base_width,) or \
                    not np.all(np.isfinite(means)) or not np.all(np.isfinite(sds)) or np.any(sds < 0):
                raise A4Error(f"{task}: X model means/sds are invalid")
            if not isinstance(ids, list) or not ids or any(not isinstance(i, str) or not i for i in ids) or \
                    len(set(ids)) != len(ids):
                raise A4Error(f"{task}: X model ids are invalid")
            n = len(ids)
            if X.shape != (n, width) or Y.shape != (n, N_BINS) or T.shape != (N_BINS,) or \
                    not np.all(np.isfinite(X)) or not np.all(np.isfinite(Y)) or \
                    not np.all(np.isfinite(T)) or np.any(Y < 0) or np.any(T < 0) or \
                    np.any(np.abs(Y.sum(axis=1) - 1.0) > 1e-6) or abs(float(T.sum()) - 1.0) > 1e-6:
                raise A4Error(f"{task}: X model arrays are invalid")
            model._by_task[task] = {"means": means.tolist(), "sds": sds.tolist(),
                                    "ids": list(ids), "X": X, "Y": Y, "T": T}
        model.fitted = True
        return model


# ---------------------------------------------------------------------------- shared F/M/X rule layer

class SharedRuleLayer:
    """REPLAY-ONLY offline A5 rule layer; only the supplied forecast vector is an input.

    Do not use this class as a live policy: it lacks the operational A5 filter order,
    noise lookup, verification access and four charged verify runs.  Live F/M/X/T use
    the released ``D3SidecarRuleController`` unchanged via ``r1.c3.a4_live_binding``.
    """

    def decide(self, rows: Sequence[Mapping], vectors: Mapping[str, Sequence[float]] | Sequence[Sequence[float]]
               ) -> list[dict]:
        if not rows:
            return []
        if isinstance(vectors, Mapping):
            P = np.vstack([_dist12(vectors[r["proposal_id"]], f"vector {r['proposal_id']}") for r in rows])
        else:
            if len(vectors) != len(rows):
                raise A4Error("vector list must align with rows")
            P = np.vstack([_dist12(v, f"vector {i}") for i, v in enumerate(vectors)])
        for i, row in enumerate(rows):
            if row.get("noop"):
                P[i] = np.eye(N_BINS)[INERT]
        for row in rows:
            for key in ("sigma_node", "sigma_cmp", "delta_hat"):
                if not _finite(row.get(key)):
                    raise A4Error(f"{row.get('proposal_id')}: {key} must be finite")
            if not (float(row["sigma_node"]) > 0 and float(row["sigma_cmp"]) > 0):
                raise A4Error(f"{row.get('proposal_id')}: noise scales must be positive")
        pi, mu, tau = arms.prior_moments(P, rows)
        sig = np.array([float(r["sigma_cmp"]) for r in rows], dtype=float)
        g = PRICE_UNITS * np.array([float(r["sigma_node"]) for r in rows], dtype=float)
        dh = np.array([float(r["delta_hat"]) for r in rows], dtype=float)
        ex, kp = rules.decide(pi, mu, tau, sig, g, dh)
        skip = np.array([bool(r.get("noop")) or bool(r.get("duplicate")) for r in rows], bool)
        ex, kp = ex & ~skip, kp & ~skip
        return [{"proposal_id": row["proposal_id"],
                 "action": "run_keep" if keep else "run_discard" if execute else "skip",
                 "execute": bool(execute), "keep": bool(keep)} for row, execute, keep in zip(rows, ex, kp)]


# ------------------------------------------------------------------------------------- forecast ledger

LEDGER_REQUIRED_FIELDS = (
    "prefix_sha256", "proposal_sha256", "charges", "matching_cell", "donor_id", "draw_indices",
    "original_vector_sha256", "supplied_vector_sha256", "model_pin", "calibration_pin",
    "noise", "thresholds", "randomization",
)


class ForecastLedger:
    """Append-only hash-chained ledger; records are sealed before action and not exposed."""

    def __init__(self, path: Path | str):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._entries = 0
        self._last_hash = "0" * 64
        if self.path.exists():
            self._recover_existing()

    def _recover_existing(self):
        raw = self.path.read_bytes()
        if raw and not raw.endswith(b"\n"):
            raise A4Error("ledger ends mid-record; fail closed")
        prev, seq = "0" * 64, 0
        for line in raw.splitlines():
            obj = json.loads(line.decode("utf-8"))
            if obj.get("seq") != seq or obj.get("prev") != prev:
                raise A4Error("ledger sequence/hash-chain mismatch")
            canon = json.dumps(obj["record"], sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
            want = sha256_bytes(prev.encode() + b"\n" + canon)
            if obj.get("hash") != want:
                raise A4Error("ledger entry hash mismatch")
            prev, seq = want, seq + 1
        self._entries, self._last_hash = seq, prev

    @property
    def count(self) -> int:
        return self._entries

    def seal(self, record: Mapping) -> str:
        if not isinstance(record, Mapping):
            raise A4Error("ledger record must be a mapping")
        missing = [k for k in LEDGER_REQUIRED_FIELDS if k not in record]
        if missing:
            raise A4Error(f"ledger record missing required fields {missing}")
        _reject_outcome_keys(record, "ledger record")
        canon = json.dumps(record, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
        h = sha256_bytes(self._last_hash.encode() + b"\n" + canon)
        line = (json.dumps({"seq": self._entries, "prev": self._last_hash,
                            "record": dict(record), "hash": h}, sort_keys=True,
                           separators=(",", ":"), allow_nan=False) + "\n").encode()
        fd = os.open(self.path, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o600)
        try:
            os.write(fd, line)
            os.fsync(fd)
        finally:
            os.close(fd)
        self._entries += 1
        self._last_hash = h
        return h

    def verify(self) -> dict:
        self._recover_existing()
        return {"entries": self._entries, "last_hash": self._last_hash,
                "path": str(self.path), "append_only": True}

    def records_for_audit(self) -> list[dict]:
        """Audit-only accessor; callers must not pass this object to the acting policy."""
        return [json.loads(line.decode("utf-8")) for line in self.path.read_bytes().splitlines() if line]


def seal_supplied_forecast(ledger: ForecastLedger, *, prefix: str, proposal: str, charges: Mapping,
                           matching_cell: Sequence, donor: Mapping, original_vector: Sequence[float],
                           supplied_vector: Sequence[float], model_pin: Mapping, calibration_pin: Mapping,
                           noise: Mapping, thresholds: Mapping, randomization: Mapping) -> list[float]:
    """Seal the forecast record before action and return only the policy-visible supplied vector."""
    orig = _dist12(original_vector, "original_vector")
    sup = _dist12(supplied_vector, "supplied_vector")
    if not isinstance(prefix, str) or not isinstance(proposal, str):
        raise A4Error("prefix and proposal must be text")
    record = {
        "prefix_sha256": sha256_bytes(prefix.encode()), "proposal_sha256": sha256_bytes(proposal.encode()),
        "charges": dict(charges), "matching_cell": list(matching_cell),
        "donor_id": donor["donor_id"], "draw_indices": list(donor["draws"]),
        "original_vector_sha256": sha256_bytes(orig.tobytes()),
        "supplied_vector_sha256": sha256_bytes(sup.tobytes()),
        "model_pin": dict(model_pin), "calibration_pin": dict(calibration_pin),
        "noise": dict(noise), "thresholds": dict(thresholds), "randomization": dict(randomization),
    }
    ledger.seal(record)
    return [float(x) for x in sup]


# --------------------------------------------------------------------------------------------- analysis

def _validate_values_by_task(values_by_task: Mapping, *, expected_tasks=None):
    if not isinstance(values_by_task, Mapping) or not values_by_task:
        raise A4Error("values_by_task must be a non-empty mapping")
    out = {}
    for task, values in sorted(values_by_task.items()):
        if not isinstance(task, str) or not task:
            raise A4Error("task keys must be non-empty strings")
        if not isinstance(values, (list, tuple)) or not values:
            raise A4Error(f"{task}: at least one start value is required")
        arr = np.asarray(values, dtype=float)
        if not np.all(np.isfinite(arr)):
            raise A4Error(f"{task}: values must be finite")
        out[task] = arr
    if expected_tasks is not None:
        missing = sorted(set(expected_tasks) - set(out))
        if missing:
            raise A4Error(f"required tasks missing: {missing}")
    return out


def task_equal_mean(values_by_task: Mapping, *, expected_tasks=None) -> dict:
    vals = _validate_values_by_task(values_by_task, expected_tasks=expected_tasks)
    task_means = {t: float(a.mean()) for t, a in vals.items()}
    estimate = float(np.mean(list(task_means.values())))
    return {"estimate": estimate, "task_means": task_means, "n_tasks": len(vals),
            "n_by_task": {t: int(len(a)) for t, a in vals.items()},
            "tasks": sorted(vals)}


def welch_satterthwaite(values_by_task: Mapping, *, level: float = 0.95, expected_tasks=None) -> dict:
    vals = _validate_values_by_task(values_by_task, expected_tasks=expected_tasks)
    if not (0.0 < level < 1.0):
        raise A4Error("level must lie in (0,1)")
    J = len(vals)
    per_task = {}
    variances = []
    degenerate = []
    for task, arr in vals.items():
        n = len(arr)
        mean = float(arr.mean())
        if n < 2:
            per_task[task] = {"n": n, "mean": mean, "sd": None, "v": None}
            variances.append(None)
            degenerate.append(f"{task}: n<2")
        else:
            sd = float(arr.std(ddof=1))
            v = sd * sd / n
            per_task[task] = {"n": n, "mean": mean, "sd": sd, "v": float(v)}
            variances.append(v)
    task_means = [per_task[t]["mean"] for t in sorted(vals)]
    estimate = float(np.mean(task_means))
    if any(v is None for v in variances):
        return {"estimate": estimate, "se": None, "df": None, "ci95": None,
                "level": level, "per_task": per_task, "degenerate": True,
                "flags": degenerate, "formula": "SE=sqrt(sum(v_d))/J; df=(sum(v_d))^2/sum(v_d^2/(n_d-1))"}
    vs = np.asarray(variances, dtype=float)
    sum_v = float(vs.sum())
    denom = float(np.sum(vs ** 2 / np.array([per_task[t]["n"] - 1 for t in sorted(vals)], float)))
    if sum_v <= 0.0 or denom <= 0.0:
        return {"estimate": estimate, "se": 0.0 if sum_v == 0.0 else None, "df": None, "ci95": None,
                "level": level, "per_task": per_task, "degenerate": True,
                "flags": degenerate + ["zero total variance" if sum_v == 0.0 else "invalid df denominator"],
                "formula": "SE=sqrt(sum(v_d))/J; df=(sum(v_d))^2/sum(v_d^2/(n_d-1))"}
    se = math.sqrt(sum_v) / J
    df = (sum_v ** 2) / denom
    tcrit = float(stats.t.ppf((1.0 + level) / 2.0, df))
    zero_variance_tasks = [t for t in sorted(vals) if per_task[t]["v"] == 0.0]
    return {"estimate": estimate, "se": float(se), "df": float(df),
            "ci95": [float(estimate - tcrit * se), float(estimate + tcrit * se)],
            "level": level, "per_task": per_task,
            "degenerate": bool(degenerate), "flags": degenerate,
            "zero_variance_tasks": zero_variance_tasks,
            "formula": "SE=sqrt(sum(v_d))/J; df=(sum(v_d))^2/sum(v_d^2/(n_d-1))"}


def paired_start_bootstrap(arm_values: Mapping, contrasts: Sequence[Sequence[str]], *,
                           draws: int = BOOTSTRAP_DRAWS, seed: int = BOOTSTRAP_SEED) -> dict:
    """Within-task whole-start bootstrap, resampling the same starts for every arm."""
    if not isinstance(arm_values, Mapping) or not arm_values:
        raise A4Error("arm_values must be a non-empty mapping")
    if isinstance(draws, bool) or not isinstance(draws, int) or draws < 1:
        raise A4Error("draws must be a positive int")
    if isinstance(seed, bool) or not isinstance(seed, int) or seed < 0:
        raise A4Error("seed must be a nonnegative int")
    arms_set = sorted(arm_values)
    tasks = sorted({t for arm in arms_set for t in arm_values[arm]})
    if not tasks:
        raise A4Error("no tasks in arm_values")
    aligned = {}
    for task in tasks:
        start_sets = []
        per_arm = {}
        for arm in arms_set:
            if task not in arm_values[arm]:
                raise A4Error(f"{arm}: missing task {task}")
            m = arm_values[arm][task]
            if not isinstance(m, Mapping) or not m:
                raise A4Error(f"{arm}/{task}: start mapping required")
            vals = {k: float(v) for k, v in m.items()}
            if not all(_finite(v) for v in vals.values()):
                raise A4Error(f"{arm}/{task}: values must be finite")
            per_arm[arm] = vals
            start_sets.append(set(vals))
        if not all(s == start_sets[0] for s in start_sets):
            raise A4Error(f"{task}: arms must share the same start IDs (paired whole starts)")
        starts = sorted(start_sets[0])
        aligned[task] = {"starts": starts, "values": {arm: np.array([per_arm[arm][s] for s in starts])
                                                     for arm in arms_set}}
    for pair in contrasts:
        if len(pair) != 2 or pair[0] not in arm_values or pair[1] not in arm_values:
            raise A4Error(f"invalid contrast {pair!r}")
    point = {}
    for a, b in contrasts:
        task_means = []
        for task in tasks:
            data = aligned[task]["values"]
            task_means.append(float(np.mean(data[a] - data[b])))
        point[(a, b)] = float(np.mean(task_means))
    rng = np.random.Generator(np.random.PCG64(seed))
    draws_by_contrast = {pair: [] for pair in contrasts}
    for _ in range(draws):
        task_draw_means = {pair: [] for pair in contrasts}
        for task in tasks:
            starts = aligned[task]["starts"]
            data = aligned[task]["values"]
            pick = rng.integers(0, len(starts), len(starts))
            for pair in contrasts:
                a, b = pair
                diff = data[a][pick] - data[b][pick]
                task_draw_means[pair].append(float(diff.mean()))
        for pair in contrasts:
            draws_by_contrast[pair].append(float(np.mean(task_draw_means[pair])))
    out = {}
    for pair in contrasts:
        arr = np.asarray(draws_by_contrast[pair], float)
        lo, hi = np.quantile(arr, [0.025, 0.975], method="linear")
        out[f"{pair[0]}-{pair[1]}"] = {
            "estimate": point[pair], "ci95": [float(lo), float(hi)],
            "per_task": {t: {"n": len(aligned[t]["starts"]),
                             "estimate": float(np.mean(aligned[t]["values"][pair[0]] -
                                                       aligned[t]["values"][pair[1]]))}
                         for t in tasks},
        }
    return {"contrasts": out, "draws": draws, "seed": seed, "tasks": tasks,
            "generator": "numpy.random.Generator(PCG64)",
            "resampling": "whole starts within task; same indices for every arm; tasks equally"}


# ---------------------------------------------------------------------------------------- G2 LADDER

def load_g2_ladder(path: Path | str | None = None, *, expected_sha256: str = G2_SHA256) -> dict:
    """Read-only verification of the locked G2 LADDER constants in task order."""
    path = Path(path) if path is not None else Path(__file__).resolve().parents[2] / G2_REL
    raw = path.read_bytes()
    if sha256_bytes(raw) != expected_sha256:
        raise A4Error(f"{path}: G2 constants sha256 differs from the published pin")
    doc = d3_constants.parse(raw)
    out = {}
    for task in A4_TASKS:
        c, eta = d3_constants.ladder_constant(doc, task)
        out[task] = {"c": float(c), "eta": float(eta)}
    if tuple(out[t]["c"] for t in A4_TASKS) != G2_C_EXPECTED:
        raise A4Error("G2 LADDER coefficients differ from the frozen task-order values")
    return out


def ladder_keep(delta_hat: float, c: float, sigma_node: float) -> bool:
    if not (_finite(delta_hat) and _finite(c) and _finite(sigma_node) and sigma_node > 0):
        raise A4Error("LADDER keep needs finite delta_hat, c and positive sigma_node")
    if float(c) not in d3_constants.LADDER_GRID:
        raise A4Error("LADDER c is off the declared 121-point grid")
    return float(delta_hat) > float(c) * float(sigma_node)


class LadderPolicy:
    """Locked fitted G2 LADDER: execute every valid proposal once; first valid kept, then H > c*sigma_node."""

    def __init__(self, g2_constants: Mapping):
        if not isinstance(g2_constants, Mapping):
            raise A4Error("G2 constants mapping required")
        self.constants = {}
        for task, item in g2_constants.items():
            if not isinstance(item, Mapping) or not _finite(item.get("c")):
                raise A4Error(f"{task}: invalid G2 LADDER constant")
            if float(item["c"]) not in d3_constants.LADDER_GRID:
                raise A4Error(f"{task}: c off the declared LADDER grid")
            self.constants[task] = float(item["c"])

    def decide(self, rows: Sequence[Mapping]) -> list[dict]:
        seen_root = set()
        out = []
        for row in rows:
            task = row.get("task")
            if task not in self.constants:
                raise A4Error(f"{row.get('proposal_id')}: task {task!r} lacks a G2 LADDER constant")
            root = row.get("root_id")
            if not isinstance(root, str) or not root:
                raise A4Error(f"{row.get('proposal_id')}: root_id required")
            if row.get("valid", True) is False:
                out.append({"proposal_id": row.get("proposal_id"), "action": "skip",
                            "execute": False, "keep": False})
                continue
            dh, sig = row.get("delta_hat"), row.get("sigma_node")
            if not (_finite(dh) and _finite(sig) and sig > 0):
                raise A4Error(f"{row.get('proposal_id')}: finite delta_hat and positive sigma_node required")
            if root not in seen_root:
                seen_root.add(root)
                keep = True
            else:
                keep = ladder_keep(dh, self.constants[task], sig)
            out.append({"proposal_id": row.get("proposal_id"),
                        "action": "run_keep" if keep else "run_discard",
                        "execute": True, "keep": bool(keep)})
        return out
