"""Scoring code for the pinned LeadingOnes B draft (0cdeba2d, "Exact test"; local/20261216-08).

Development/tier 1 module. The required scoring-supplement paragraph from
``reports/20261216-leadingones-b-fit-stage/SCIENCE_RULING_V1.md`` is reproduced in full:

The later scoring supplement must bind the verified prediction commit and file hashes, private fit
and seal digests, publication chronology, absence of prior exposure, descendant scorer commit, byte
checks, commands, runtime, seeds, tests, allowance, custody and STOP rules. Freeze all 96 cells,
seven price tags including duplicates, rational comparisons and skip ties. Require independent
exact-law and direct-payoff checks, masking and permutation checks, invariant forecasts, and
49,152 paired replay offers for path verification only. Retain agreements, both switch directions,
errors, spending, exact-policy gaps and adverse outcomes. Specify the primary restriction, weights,
counts, unrestricted summaries, all 32 paired contrasts, sample SDs, bootstrap indices and both
verdicts. Require separate scoring clearance and preserve release restrictions.

Local development uses only fit lengths and synthetic forecasts. This module never reads a stored
prediction file in tests and refuses to start scoring without the full prediction commit, its file
digests, and an explicit clearance record.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import random
import re
import subprocess
from collections import defaultdict
from datetime import datetime, timezone
from dataclasses import dataclass
from fractions import Fraction as F
from pathlib import Path
from typing import Mapping, Sequence

from r1.c3 import dacbench as db

SCHEMA = "paperb_leadingones_b_scoring/v1"
CLEARANCE_SCHEMA = "paperb_leadingones_b_scoring_clearance/v1"
FREEZE_SOURCE_COMMIT = "1f905999d76082e8bb3665b0b5aabed4e1c0f066"
PREDICTION_FILES = ("screen.jsonl", "prediction-receipt.json", "SHA256SUMS", "attempt-01.terminal.json")
SUMMED_FILES = ("fits.jsonl", "prediction-receipt.json", "screen.jsonl", "training.jsonl")
FIT_LENGTHS = (10, 20, 50)
FIT_LISTS = ((1, 4), (1, 8))
EVAL_LENGTHS = (16, 32)
EVAL_LISTS = ((1, 3), (2, 7))
FIXED_PRICES = (F(2, 100), F(10, 100), F(20, 100))
TAG_NAMES = ("p002", "p010", "p020", "lower_gain", "mean_price", "higher_gain", "mid_lower_mean")
REFITS = 32
REPLAY_ROOTS = 512
BOOTSTRAP_DRAWS = 10000
REPLAY_OFFERS = 96 * REPLAY_ROOTS
SCORING_SUPPLEMENT_PARAGRAPH = (
    "The later scoring supplement must bind the verified prediction commit and file hashes, private fit "
    "and seal digests, publication chronology, absence of prior exposure, descendant scorer commit, byte "
    "checks, commands, runtime, seeds, tests, allowance, custody and STOP rules. Freeze all 96 cells, "
    "seven price tags including duplicates, rational comparisons and skip ties. Require independent "
    "exact-law and direct-payoff checks, masking and permutation checks, invariant forecasts, and "
    "49,152 paired replay offers for path verification only. Retain agreements, both switch directions, "
    "errors, spending, exact-policy gaps and adverse outcomes. Specify the primary restriction, weights, "
    "counts, unrestricted summaries, all 32 paired contrasts, sample SDs, bootstrap indices and both "
    "verdicts. Require separate scoring clearance and preserve release restrictions."
)
_DECIMAL12 = re.compile(r"^(?:0|[1-9][0-9]*)\.[0-9]{12}$")
_HEX = re.compile(r"^(?:[0-9a-f]{40}|[0-9a-f]{64})$")
_HEX64 = re.compile(r"^[0-9a-f]{64}$")


class ScoringStop(ValueError):
    """Fail-closed refusal: clearance/digest/schema/prediction/check STOP."""


@dataclass(frozen=True)
class BGrid:
    lengths: tuple[int, ...] = EVAL_LENGTHS
    lists: tuple[tuple[int, ...], ...] = EVAL_LISTS
    refits: int = REFITS


EVAL_GRID = BGrid()
FIT_GRID = BGrid(FIT_LENGTHS, FIT_LISTS, REFITS)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with Path(path).open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def frac_text(x: F) -> str:
    return f"{x.numerator}/{x.denominator}" if x.denominator != 1 else str(x.numerator)


def frac_float(x: F) -> float:
    return float(x)


def grid_cells(spec: BGrid) -> list[tuple[int, tuple[int, ...], int]]:
    return [(n, tuple(a), i) for n in spec.lengths for a in spec.lists for i in range(n)]


def configuration(cell: tuple[int, tuple[int, ...], int]) -> tuple[int, tuple[int, ...]]:
    return cell[0], cell[1]


def seed(split: str, cell: int, root: int, repeat: int, stream: str, step: int = 0) -> int:
    key = f"dac-v11/B/screen/{split}/{cell}/{root}/{repeat}/{stream}/{step}"
    return int.from_bytes(hashlib.sha256(key.encode()).digest()[:8], "big") & ((1 << 63) - 1)


# ----------------------------------------------------------------------------------- exact gain law

def exact_gain_law_definition(n: int, i: int, r: int) -> dict[int, F]:
    """Independent closed-form LeadingOnes retained-increment law from definitions v1.1."""
    db._check_n(n)
    db.check_score(n, i)
    db.check_radius(n, r)
    d = n - i
    if d == 0:
        return {0: F(1)}
    p = F(math.comb(n - i - 1, r - 1), math.comb(n, r)) if r - 1 <= n - i - 1 else F(0)
    law = {0: F(1) - p}
    if p:
        for k in range(1, d):
            law[k] = p * F(1, 2 ** k)
        law[d] = p * F(1, 2 ** (d - 1))
    return {k: v for k, v in law.items() if v}


def cell_moments(cell: tuple[int, tuple[int, ...], int]) -> dict:
    n, radii, i = cell
    db._check_n(n)
    db.check_score(n, i)
    if len(radii) != 2 or len(set(radii)) != 2:
        raise ScoringStop("each cell requires two distinct offered radii")
    offers = []
    for r in radii:
        law = db.transition("LO", n, i, r)
        gains = {j - i: p for j, p in law.items()}
        if sum(gains.values(), F(0)) != 1 or any(p < 0 for p in gains.values()):
            raise ScoringStop("invalid gain law")
        u = sum(g * p for g, p in gains.items())
        u2 = sum(g * g * p for g, p in gains.items())
        if u != db.leadingones_expected_increment(n, i, r):
            raise ScoringStop("gain-law mean disagrees with accepted kernel")
        offers.append({"radius": r, "u": u, "u2": u2, "law": gains})
    p = F(1, len(radii))
    mean_u = sum(p * o["u"] for o in offers)
    mean_u2 = sum(p * o["u2"] for o in offers)
    low, high = min(o["u"] for o in offers), max(o["u"] for o in offers)
    tags = [(name, g) for name, g in zip(TAG_NAMES[:3], FIXED_PRICES)]
    tags += [("lower_gain", low), ("mean_price", mean_u), ("higher_gain", high),
             ("mid_lower_mean", (low + mean_u) / 2)]
    return {"cell": cell, "offers": offers, "offer_prob": p, "mean_u": mean_u,
            "mean_u2": mean_u2, "low": low, "high": high, "tags": tags,
            "strict_straddle": low < mean_u < high}


def tag_metrics(moments: Mapping, g: F, context_forecast: F, informed_forecasts: Sequence[F]) -> dict:
    """Exact integration over both offers and the full retained-increment laws at one price tag."""
    offers = moments["offers"]
    p = moments["offer_prob"]
    if len(informed_forecasts) != len(offers):
        raise ScoringStop("forecast count differs from offers")
    actions_c = context_forecast > g
    actions_r = tuple(f > g for f in informed_forecasts)
    context_exec = F(1 if actions_c else 0)
    informed_exec = sum(p * F(1 if a else 0) for a in actions_r)
    c_exec_r_skip = sum(p * F(1 if (actions_c and not actions_r[k]) else 0) for k in range(len(offers)))
    c_skip_r_exec = sum(p * F(1 if ((not actions_c) and actions_r[k]) else 0) for k in range(len(offers)))
    agreements = sum(p * F(1 if (bool(actions_c) == bool(actions_r[k])) else 0) for k in range(len(offers)))
    context_net = (moments["mean_u"] - g) if actions_c else F(0)
    informed_net = sum(
        p * (offers[k]["u"] - g) for k in range(len(offers)) if actions_r[k]
    )
    # E[(a_r-a_c)(Delta-g)] integrated over offers and gain law, zero for agreements included.
    interaction = sum(
        p * (F(1 if actions_r[k] else 0) - F(1 if actions_c else 0)) * (offers[k]["u"] - g)
        for k in range(len(offers))
    )
    if interaction != informed_net - context_net:
        raise ScoringStop("execute-indicator interaction identity failed")
    def mse(f_ctx: F, f_inf: Sequence[F]) -> tuple[F, F]:
        ctx = sum(p * (f_ctx * f_ctx - 2 * f_ctx * o["u"] + o["u2"]) for o in offers)
        inf = sum(p * (f_inf[k] * f_inf[k] - 2 * f_inf[k] * offers[k]["u"] + offers[k]["u2"])
                  for k in range(len(offers)))
        return ctx, inf
    se_ctx, se_inf = mse(context_forecast, informed_forecasts)
    return {
        "price": frac_text(g), "price_float": frac_float(g),
        "context_execute": bool(actions_c), "informed_execute": [bool(a) for a in actions_r],
        "context_execution_fraction": frac_text(context_exec),
        "informed_execution_fraction": frac_text(informed_exec),
        "switch_context_execute_informed_skip": frac_text(c_exec_r_skip),
        "switch_context_skip_informed_execute": frac_text(c_skip_r_exec),
        "agreement_fraction": frac_text(agreements),
        "charge_context": frac_text(g * context_exec),
        "charge_informed": frac_text(g * informed_exec),
        "squared_error_context": frac_text(se_ctx),
        "squared_error_informed": frac_text(se_inf),
        "context_minus_informed_squared_error": frac_text(se_ctx - se_inf),
        "informed_minus_context_net": frac_text(informed_net - context_net),
        "net_context": frac_text(context_net),
        "net_informed": frac_text(informed_net),
        "advantage_informed_minus_context": frac_text(informed_net - context_net),
        "execute_interaction": frac_text(interaction),
    }


def exact_rule_metrics_for_cell(moments: Mapping) -> list[dict]:
    n, radii, i = moments["cell"]
    ctx = moments["mean_u"]
    inf = tuple(o["u"] for o in moments["offers"])
    rows = []
    for tag_name, g in moments["tags"]:
        m = tag_metrics(moments, g, ctx, inf)
        m.update({"tag": tag_name, "n": n, "radii": list(radii), "i": i, "rule": "exact"})
        exact_ctx = F(m["net_context"])
        exact_inf = F(m["net_informed"])
        m.update({"context_gap_to_exact_context": frac_text(exact_ctx - exact_ctx),
                  "informed_gap_to_exact_informed": frac_text(exact_inf - exact_inf),
                  "context_gap_to_exact_informed": frac_text(exact_inf - exact_ctx)})
        rows.append(m)
    return rows


# ----------------------------------------------------------------------------------- predictions

def format_forecasts(raw: Sequence[float], n: int, i: int) -> dict:
    if len(raw) != 2:
        raise ScoringStop("two raw forecasts required per cell")
    vals = []
    for x in raw:
        if not isinstance(x, (int, float)) or isinstance(x, bool) or not math.isfinite(float(x)):
            raise ScoringStop("nonfinite raw forecast")
        vals.append(min(float(n - i), max(0.0, float(x))))
    informed = [format(v, ".12f") for v in vals]
    context = format(sum(vals) / 2, ".12f")
    return {"raw": [float(x) for x in raw], "informed": informed, "context": context}


def _parse_decimal12(text) -> F:
    if not isinstance(text, str) or not _DECIMAL12.fullmatch(text):
        raise ScoringStop(f"forecast is not a nonnegative 12-decimal string: {text!r}")
    return F(text)


def validate_screen_rows(rows: Sequence[Mapping], spec: BGrid) -> tuple[dict, dict]:
    cells = grid_cells(spec)
    expected_order = [(r, c) for r in range(spec.refits) for c in range(len(cells))]
    if len(rows) != len(expected_order):
        raise ScoringStop(f"prediction rows {len(rows)} != expected {len(expected_order)}")
    allowed = {"repeat", "cell", "n", "radii", "i", "raw", "informed", "context"}
    parsed = {}
    for pos, (row, (rep, cell_idx)) in enumerate(zip(rows, expected_order)):
        if not isinstance(row, Mapping) or set(row) != allowed:
            raise ScoringStop(f"row {pos}: schema keys differ from permitted output schema")
        if row.get("repeat") != rep or row.get("cell") != cell_idx:
            raise ScoringStop(f"row {pos}: repeat/cell order differs from table order")
        n, radii, i = cells[cell_idx]
        if row.get("n") != n or tuple(row.get("radii", ())) != radii or row.get("i") != i:
            raise ScoringStop(f"row {pos}: cell identity differs from frozen grid")
        raw = row.get("raw")
        if not isinstance(raw, list) or len(raw) != 2:
            raise ScoringStop(f"row {pos}: raw must be a two-element list")
        for x in raw:
            if not isinstance(x, (int, float)) or isinstance(x, bool) or not math.isfinite(float(x)):
                raise ScoringStop(f"row {pos}: nonfinite raw prediction")
        expected = format_forecasts(raw, n, i)
        if row.get("informed") != expected["informed"] or row.get("context") != expected["context"]:
            raise ScoringStop(f"row {pos}: final forecasts differ from clip/round of raw")
        ctx = _parse_decimal12(row["context"])
        inf = tuple(_parse_decimal12(x) for x in row["informed"])
        parsed[(rep, cell_idx)] = {"context": ctx, "informed": inf}
    return parsed, {"rows": len(rows), "cells": len(cells), "refits": spec.refits,
                    "permitted_keys": sorted(allowed), "masking_schema_ok": True,
                    "clip_before_mean_and_rounding_ok": True}


# ----------------------------------------------------------------------------------- scoring core

def parse_sha256sums(text: str) -> dict[str, str]:
    """Parse the operator's SHA256SUMS: four listed files including private training/fits."""
    entries = {}
    for line in text.splitlines():
        if not line.strip():
            continue
        m = re.fullmatch(r"([0-9a-f]{64}) [ *](.+)", line)
        if not m:
            raise ScoringStop("malformed SHA256SUMS line")
        name = m.group(2).strip()
        if not name or "/" in name or name in entries:
            raise ScoringStop("invalid or duplicate SHA256SUMS name")
        entries[name] = m.group(1)
    if set(entries) != set(SUMMED_FILES):
        raise ScoringStop(f"SHA256SUMS entries differ from required {sorted(SUMMED_FILES)}")
    return entries


def verify_published_artifacts(pred_dir: Path, prediction_commit: str,
                               prediction_digests: Mapping[str, str]) -> dict:
    """Verify the four published files and bind the private training/fits digests from SHA256SUMS."""
    pred_dir = Path(pred_dir)
    if not re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", str(prediction_commit or "")):
        raise ScoringStop("full prediction commit required")
    for name in PREDICTION_FILES:
        path = pred_dir / name
        if not path.is_file():
            raise ScoringStop(f"published prediction artifact missing: {name}")
        actual = sha256_file(path)
        if prediction_digests.get(name) != actual:
            raise ScoringStop(f"published artifact digest mismatch: {name}")
    if prediction_digests.get("SHA256SUMS") != sha256_file(pred_dir / "SHA256SUMS"):
        raise ScoringStop("SHA256SUMS digest mismatch")
    sums = parse_sha256sums((pred_dir / "SHA256SUMS").read_text())
    if sums["screen.jsonl"] != prediction_digests["screen.jsonl"] or \
            sums["prediction-receipt.json"] != prediction_digests["prediction-receipt.json"]:
        raise ScoringStop("SHA256SUMS disagrees with the listed published digests")
    try:
        receipt = json.loads((pred_dir / "prediction-receipt.json").read_text())
    except ValueError as exc:
        raise ScoringStop("prediction-receipt.json is not valid JSON") from exc
    receipt_files = receipt.get("files") if isinstance(receipt, Mapping) else None
    if not isinstance(receipt_files, Mapping) or set(receipt_files) != {"fits.jsonl", "screen.jsonl", "training.jsonl"}:
        raise ScoringStop("prediction receipt must list fits.jsonl, screen.jsonl and training.jsonl digests")
    for name, digest in receipt_files.items():
        if not isinstance(digest, str) or not _HEX64.fullmatch(digest):
            raise ScoringStop(f"prediction receipt digest malformed for {name}")
        if sums.get(name) != digest:
            raise ScoringStop(f"SHA256SUMS disagrees with prediction receipt digest for {name}")
    return {"sums_entries": sums,
            "private_training_sha256": sums["training.jsonl"],
            "private_fits_sha256": sums["fits.jsonl"],
            "receipt_private_training_sha256": receipt_files["training.jsonl"],
            "receipt_private_fits_sha256": receipt_files["fits.jsonl"],
            "published_files_verified": list(PREDICTION_FILES)}


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _parse_utc(text, what: str) -> datetime:
    if not isinstance(text, str) or not text:
        raise ScoringStop(f"{what}: ISO-8601 UTC timestamp required")
    try:
        dt = datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ScoringStop(f"{what}: invalid ISO-8601 timestamp") from exc
    if dt.tzinfo is None:
        raise ScoringStop(f"{what}: timestamp must include UTC offset")
    return dt.astimezone(timezone.utc)


def _iso(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


def _validate_frozen_configuration(spec: BGrid | None, bootstrap_draws: int, replay_roots: int) -> None:
    if spec is not None and spec != EVAL_GRID:
        raise ScoringStop("cleared scoring refuses a grid other than the frozen evaluation grid")
    if bootstrap_draws != BOOTSTRAP_DRAWS:
        raise ScoringStop("cleared scoring refuses bootstrap draws other than 10,000")
    if replay_roots != REPLAY_ROOTS:
        raise ScoringStop("cleared scoring refuses replay roots other than 512")


def _sample_sd(values: Sequence[F]) -> float:
    if len(values) < 2:
        return float("nan")
    mean = sum(values, F(0)) / len(values)
    var = sum((x - mean) ** 2 for x in values) / (len(values) - 1)
    return math.sqrt(float(var))


def _bootstrap_indices(refits: int = REFITS, draws: int = BOOTSTRAP_DRAWS) -> list[list[int]]:
    out = []
    for step in range(draws):
        rng = random.Random(seed("interval", 0, 0, 0, "bootstrap", step))
        out.append([rng.randrange(refits) for _ in range(refits)])
    return out


def _verdict(values: Sequence[F], indices: Sequence[Sequence[int]], draws: int = BOOTSTRAP_DRAWS) -> dict:
    if len(values) != REFITS:
        raise ScoringStop("contrast requires all 32 refit values")
    means = [sum((values[i] for i in idx), F(0)) / len(idx) for idx in indices]
    ordered = sorted(means)
    lower = ordered[249]   # 250 one-based
    upper = ordered[9749]  # 9,750 one-based
    if lower > 0:
        verdict = "supported"
    elif upper <= 0:
        verdict = "contradicted"
    else:
        verdict = "inconclusive"
    mean = sum(values, F(0)) / len(values)
    return {
        "all_32_refit_values": [frac_text(v) for v in values],
        "all_32_refit_values_float": [frac_float(v) for v in values],
        "mean": frac_text(mean), "mean_float": frac_float(mean),
        "sample_sd": _sample_sd(values),
        "interval_lower": frac_text(lower), "interval_lower_float": frac_float(lower),
        "interval_upper": frac_text(upper), "interval_upper_float": frac_float(upper),
        "lower_endpoint_positive": lower > 0,
        "upper_endpoint_nonpositive": upper <= 0,
        "verdict": verdict,
    }


def evaluate_predictions(spec: BGrid, prediction_rows: Sequence[Mapping], *,
                         bootstrap_draws: int = BOOTSTRAP_DRAWS,
                         replay_roots: int = REPLAY_ROOTS,
                         replay: bool = True,
                         replay_split: str = "evaluation",
                         run_checks: bool = True) -> dict:
    """Pure scorer over supplied synthetic/in-memory predictions. File/clearance checks happen at CLI."""
    cells = grid_cells(spec)
    parsed, schema_meta = validate_screen_rows(prediction_rows, spec)
    moments_by_cell = [cell_moments(cell) for cell in cells]
    configs = []
    for cell in cells:
        key = configuration(cell)
        if key not in configs:
            configs.append(key)
    config_cells = {cfg: [idx for idx, c in enumerate(cells) if configuration(c) == cfg] for cfg in configs}
    selected_cells = {
        cfg: [idx for idx in idxs if moments_by_cell[idx]["strict_straddle"]] for cfg, idxs in config_cells.items()
    }
    # exact rules first
    exact_rows = []
    for idx, moments in enumerate(moments_by_cell):
        exact_rows.extend(exact_rule_metrics_for_cell(moments))
    # exact primary contrasts for reference
    exact_primary = {}
    weights = {cfg: F(1, len(configs)) for cfg in configs}
    def weighted_exact_contrast(field: str) -> F:
        total = F(0)
        for cfg in configs:
            chosen = selected_cells[cfg]
            if not chosen:
                raise ScoringStop("empty configuration")
            cfg_mean = sum((F(next(r[field] for r in exact_rows
                                   if r["tag"] == "mean_price" and r["n"] == cells[idx][0]
                                   and tuple(r["radii"]) == cells[idx][1] and r["i"] == cells[idx][2]))
                            for idx in chosen), F(0)) / len(chosen)
            total += weights[cfg] * cfg_mean
        return total
    primary_available = all(len(selected_cells[cfg]) > 0 for cfg in configs) and len(configs) == 4
    counts = {
        "configs": [{"n": cfg[0], "radii": list(cfg[1]), "cells": len(config_cells[cfg]),
                     "strict_straddle": len(selected_cells[cfg]), "weight": frac_text(weights[cfg])}
                    for cfg in configs],
        "cells": len(cells), "refits": spec.refits, "prediction_rows": len(prediction_rows),
        "cells_per_config": len(cells) // len(configs) if configs else 0,
        "empty_configurations": [list(cfg) for cfg in configs if not selected_cells[cfg]],
    }
    # learned per-refit metrics: exact integration at every tag
    learned_metrics = []  # rows: repeat, cell, tag, all fields
    # per-refit per-config/per-cell primary metrics
    refit_primary_err = []
    refit_primary_pay = []
    refit_unrestricted_err = []
    refit_unrestricted_pay = []
    if primary_available:
        # Only the primary computation requires four configs; diagnostics still computed for any spec.
        pass
    for rep in range(spec.refits):
        cfg_err = {}
        cfg_pay = {}
        cfg_uerr = {}
        cfg_upay = {}
        for cfg in configs:
            cfg_err_v, cfg_pay_v, cfg_uerr_v, cfg_upay_v = [], [], [], []
            for idx in config_cells[cfg]:
                moments = moments_by_cell[idx]
                n, radii, i = cells[idx]
                p = parsed[(rep, idx)]
                exact_m = moments["mean_u"]
                exact_inf = tuple(o["u"] for o in moments["offers"])
                for tag_name, g in moments["tags"]:
                    m = tag_metrics(moments, g, p["context"], p["informed"])
                    exact_mets = tag_metrics(moments, g, exact_m, exact_inf)
                    m.update({
                        "repeat": rep, "cell": idx, "tag": tag_name, "n": n, "radii": list(radii), "i": i,
                        "context_gap_to_exact_context": frac_text(
                            F(exact_mets["net_context"]) - F(m["net_context"])),
                        "informed_gap_to_exact_informed": frac_text(
                            F(exact_mets["net_informed"]) - F(m["net_informed"])),
                        "context_gap_to_exact_informed": frac_text(
                            F(exact_mets["net_informed"]) - F(m["net_context"])),
                        "exact_advantage_informed_minus_context": frac_text(
                            F(exact_mets["informed_minus_context_net"])),
                    })
                    learned_metrics.append(m)
                    if tag_name == "mean_price":
                        err = F(m["context_minus_informed_squared_error"])
                        pay = F(m["informed_minus_context_net"])
                        if moments["strict_straddle"]:
                            cfg_err_v.append(err); cfg_pay_v.append(pay)
                        cfg_uerr_v.append(err); cfg_upay_v.append(pay)
            if not cfg_err_v:
                cfg_err[cfg] = None; cfg_pay[cfg] = None
            else:
                cfg_err[cfg] = sum(cfg_err_v, F(0)) / len(cfg_err_v)
                cfg_pay[cfg] = sum(cfg_pay_v, F(0)) / len(cfg_pay_v)
            cfg_uerr[cfg] = sum(cfg_uerr_v, F(0)) / len(cfg_uerr_v)
            cfg_upay[cfg] = sum(cfg_upay_v, F(0)) / len(cfg_upay_v)
        refit_unrestricted_err.append(sum(weights[c] * cfg_uerr[c] for c in configs))
        refit_unrestricted_pay.append(sum(weights[c] * cfg_upay[c] for c in configs))
        if all(cfg_err[c] is not None for c in configs) and len(configs) == 4:
            refit_primary_err.append(sum(weights[c] * cfg_err[c] for c in configs))
            refit_primary_pay.append(sum(weights[c] * cfg_pay[c] for c in configs))
    # primary verdicts (always report both components even if unavailable)
    if primary_available and len(refit_primary_err) == REFITS and len(refit_primary_pay) == REFITS:
        idxs = _bootstrap_indices(spec.refits, bootstrap_draws)
        err_v = _verdict(refit_primary_err, idxs, bootstrap_draws)
        pay_v = _verdict(refit_primary_pay, idxs, bootstrap_draws)
        primary = {
            "available": True, "restriction": "exact mean price on strict straddles u_low < g < u_high",
            "weights": "scores equally within (n,A), then four configurations equally",
            "counts_by_configuration": counts["configs"], "bootstrap_draws": bootstrap_draws,
            "bootstrap_refits": REFITS, "bootstrap_seed_stream": "dac-v11/B/screen/interval/0/0/0/bootstrap/step",
            "components": {
                "context_minus_informed_squared_error": err_v,
                "informed_minus_context_net_payoff": pay_v,
            },
            "verdicts": {
                "context_minus_informed_squared_error": err_v["verdict"],
                "informed_minus_context_net_payoff": pay_v["verdict"],
            },
            "both_verdicts_always_reported": True,
            "bootstrap_indices": idxs,
        }
    else:
        reason = ("empty configuration" if counts["empty_configurations"] else
                  "primary requires all four configurations and 32 refits")
        primary = {
            "available": False, "reason": reason, "counts_by_configuration": counts["configs"],
            "weights": "scores equally within (n,A), then four configurations equally",
            "verdicts": {"context_minus_informed_squared_error": "unavailable",
                         "informed_minus_context_net_payoff": "unavailable"},
            "both_verdicts_always_reported": True,
        }
    unrestricted = {
        "all_cells_at_mean_price": True,
        "context_minus_informed_squared_error": {
            "all_32_refit_values": [frac_text(v) for v in refit_unrestricted_err],
            "mean": frac_text(sum(refit_unrestricted_err, F(0)) / len(refit_unrestricted_err)),
            "sample_sd": _sample_sd(refit_unrestricted_err),
        },
        "informed_minus_context_net_payoff": {
            "all_32_refit_values": [frac_text(v) for v in refit_unrestricted_pay],
            "mean": frac_text(sum(refit_unrestricted_pay, F(0)) / len(refit_unrestricted_pay)),
            "sample_sd": _sample_sd(refit_unrestricted_pay),
        },
    }
    checks = {}
    if run_checks:
        checks["development_exact_law_and_fixture"] = development_checks()
    replay_report = None
    if replay:
        replay_report = run_replay(spec, cells, moments_by_cell, parsed, learned_metrics,
                                   roots=replay_roots, split=replay_split)
        checks["replay_path"] = {"offers": replay_report["offers"],
                                 "path_mismatches": replay_report["path_mismatches"],
                                 "split": replay_split, "roots": replay_roots,
                                 "supplies_evidence_interval": False}
    return {
        "schema": SCHEMA,
        "required_scoring_supplement_paragraph": SCORING_SUPPLEMENT_PARAGRAPH,
        "grid": {"lengths": list(spec.lengths), "lists": [list(a) for a in spec.lists],
                 "refits": spec.refits, "cells": [{"cell": idx, "n": n, "radii": list(a), "i": i}
                                                   for idx, (n, a, i) in enumerate(cells)]},
        "prices": {"fixed": [frac_text(p) for p in FIXED_PRICES],
                   "tag_names": list(TAG_NAMES), "duplicates_kept": True,
                   "comparisons": "rational; execute iff forecast > price; ties skip"},
        "schema_checks": schema_meta, "counts": counts,
        "exact_rule_cells": exact_rows, "exact_primary_contrasts": {
            "context_minus_informed_squared_error": frac_text(
                weighted_exact_contrast("context_minus_informed_squared_error")) if primary_available else None,
            "informed_minus_context_net_payoff": frac_text(
                weighted_exact_contrast("informed_minus_context_net")) if primary_available else None,
        } if primary_available else None,
        "primary": primary, "unrestricted_summaries": unrestricted,
        "evidence_intervals": "conditional training variation over 32 whole refits; replay gives no interval",
        "learned_cell_tag_metrics": learned_metrics,
        "replay": replay_report,
        "checks": checks,
        "release_restrictions": "sealed private outputs; no automatic retry, replacement, imputation or release",
    }


# ----------------------------------------------------------------------------------- development checks

def _direct_bits_gain_counts(n: int, i: int, r: int) -> dict[int, int]:
    """Independent exhaustive enumeration of all fair suffix strings and all r-subsets."""
    from itertools import combinations, product
    suffix_len = n - i - 1
    total = 0
    counts = defaultdict(int)
    for suffix in product((0, 1), repeat=suffix_len):
        bits = (1,) * i + (0,) + suffix
        for mask in combinations(range(n), r):
            cand = list(bits)
            for j in mask:
                cand[j] ^= 1
            new = next((j for j, v in enumerate(cand) if not v), n)
            counts[max(0, new - i)] += 1
            total += 1
    return counts, total


def development_checks() -> dict:
    """Independent exact-law, direct-payoff and fixture checks using fit lengths only."""
    # 1. Exact-law definition vs accepted kernel for fit length 10, all scores, radii (1,4,8)
    law_mismatches = 0
    for i in range(10):
        for r in (1, 4, 8):
            kernel = {j - i: p for j, p in db.transition("LO", 10, i, r).items()}
            if kernel != exact_gain_law_definition(10, i, r):
                law_mismatches += 1
    # 2. Direct exhaustive bit/mask enumeration for fit cell (10, 4, r=4)
    direct_counts, direct_total = _direct_bits_gain_counts(10, 4, 4)
    kernel_law = {j - 4: p for j, p in db.transition("LO", 10, 4, 4).items()}
    direct_mismatches = 0
    if set(direct_counts) != set(kernel_law):
        direct_mismatches += 1
    else:
        for d, c in direct_counts.items():
            if F(c, direct_total) != kernel_law[d]:
                direct_mismatches += 1
    # 3. Direct-payoff check on fit cell (10, 4, (1,4))
    moments = cell_moments((10, (1, 4), 4))
    payoff_mismatches = 0
    for tag_name, g in moments["tags"]:
        exact = tag_metrics(moments, g, moments["mean_u"], tuple(o["u"] for o in moments["offers"]))
        screen = db.paper_b_screen("LO", 10, 4, (1, 4), (F(1, 2), F(1, 2)), g)
        if F(exact["net_informed"]) != screen.informed_expected_net or \
                F(exact["net_context"]) != screen.context_expected_net or \
                F(exact["advantage_informed_minus_context"]) != screen.advantage:
            payoff_mismatches += 1
    # 4. Published development fixture at fit length 50, state 4, radii (1,8)
    m50 = cell_moments((50, (1, 8), 4))
    u = {o["radius"]: o["u"] for o in m50["offers"]}
    def D(g: F) -> F:
        return sum(F(1, 2) * max((o["u"] - g), F(0)) for o in m50["offers"]) - max(m50["mean_u"] - g, F(0))
    Ds = {str(float(g)): D(g) for g in FIXED_PRICES}
    fixture_ok = (
        abs(float(u[1]) - 0.04000) < 5e-5 and abs(float(u[8]) - 0.16905) < 5e-5
        and abs(float(D(F(2, 100)))) < 1e-5 and abs(float(D(F(10, 100))) - 0.030) < 1e-5
        and abs(float(D(F(20, 100)))) < 1e-5
    )
    # actions at fixed prices
    action_rows = {}
    for g in FIXED_PRICES:
        m = tag_metrics(m50, g, m50["mean_u"], tuple(o["u"] for o in m50["offers"]))
        action_rows[str(float(g))] = {"context_execute": m["context_execute"],
                                      "informed_execute": m["informed_execute"]}
    fixture_actions_ok = (
        action_rows["0.02"] == {"context_execute": True, "informed_execute": [True, True]}
        and action_rows["0.1"] == {"context_execute": True, "informed_execute": [False, True]}
        and action_rows["0.2"] == {"context_execute": False, "informed_execute": [False, False]}
    )
    # tie checks at both gains and mean (strict >)
    tie_ok = True
    for g in (m50["low"], m50["mean_u"], m50["high"]):
        m = tag_metrics(m50, g, m50["mean_u"], tuple(o["u"] for o in m50["offers"]))
        if g == m50["mean_u"] and m["context_execute"]:
            tie_ok = False
        if g == m50["high"] and any(m["informed_execute"]):
            tie_ok = False
    # permutation invariance: exact integration is identical after swapping list order
    mswap = cell_moments((50, (8, 1), 4))
    perm_ok = True
    for (tn, g), (tn2, g2) in zip(m50["tags"], mswap["tags"]):
        a = tag_metrics(m50, g, m50["mean_u"], tuple(o["u"] for o in m50["offers"]))
        b = tag_metrics(mswap, g2, mswap["mean_u"], tuple(o["u"] for o in mswap["offers"]))
        for field in ("squared_error_context", "squared_error_informed",
                      "informed_minus_context_net", "execute_interaction"):
            if a[field] != b[field]:
                perm_ok = False
    # synthetic forecast clip/round and masking schema check
    test_raw = [-1.0, 100.0]
    fmt = format_forecasts(test_raw, 10, 4)
    clip_ok = fmt["informed"] == ["0.000000000000", "6.000000000000"]
    return {
        "fit_lengths_only": list(FIT_LENGTHS),
        "law_definition_mismatches_length10": law_mismatches,
        "direct_bit_mask_enumeration_mismatches_cell10_4_4": direct_mismatches,
        "direct_enumeration_trials_cell10_4_4": direct_total,
        "direct_payoff_mismatches_cell10_4_A1_4": payoff_mismatches,
        "development_fixture_50_4_A1_8": {
            "u_1": frac_text(u[1]), "u_1_float": frac_float(u[1]),
            "u_8": frac_text(u[8]), "u_8_float": frac_float(u[8]),
            "mean": frac_text(m50["mean_u"]), "mean_float": frac_float(m50["mean_u"]),
            "D_fixed": {k: frac_float(D(g)) for k, g in zip(("0.02", "0.10", "0.20"), FIXED_PRICES)},
            "fixture_ok": fixture_ok, "actions": action_rows,
            "fixed_actions_ok": fixture_actions_ok, "ties_strict_skip_ok": tie_ok,
        },
        "permutation_invariance_ok": perm_ok,
        "synthetic_clip_round_ok": clip_ok,
        "all_development_checks_ok": (
            law_mismatches == 0 and direct_mismatches == 0 and payoff_mismatches == 0
            and fixture_ok and fixture_actions_ok and tie_ok and perm_ok and clip_ok
        ),
    }


# ----------------------------------------------------------------------------------- replay path check

def _forward_mask(n: int, radius: int, draw) -> tuple[int, ...]:
    """Forward Fisher-Yates mask sampler (pinned CPython Random bounded draws)."""
    perm = list(range(n))
    for k in range(radius):
        offset = draw(n - k)
        if type(offset) is not int or not (0 <= offset < n - k):
            raise ScoringStop("bad bounded draw in mask sampler")
        j = k + offset
        perm[k], perm[j] = perm[j], perm[k]
    return tuple(sorted(perm[:radius]))


def _replay_offer(cell_idx: int, cell: tuple[int, tuple[int, ...], int], root: int, split: str) -> dict:
    n, radii, i = cell
    suffix_rng = random.Random(seed(split, cell_idx, root, 0, "suffix"))
    offer_rng = random.Random(seed(split, cell_idx, root, 0, "offer"))
    mask_rng = random.Random(seed(split, cell_idx, root, 0, "mask"))
    suffix = tuple(suffix_rng.randrange(2) for _ in range(n - i - 1))
    bits = (1,) * i + (0,) + suffix
    action_idx = offer_rng.randrange(len(radii))
    radius = radii[action_idx]
    mask = _forward_mask(n, radius, mask_rng.randrange)
    cand = list(bits)
    for j in mask:
        cand[j] ^= 1
    new_score = db.fitness("LO", cand)
    old_score = i
    production = {"bits": bits, "action_idx": action_idx, "radius": radius, "mask": tuple(sorted(mask)),
                  "candidate_score": new_score, "retained_score": max(old_score, new_score),
                  "delta": max(0, new_score - old_score)}
    # independent replay from the same seeds, without calling draw_mask/fitness
    suffix_rng2 = random.Random(seed(split, cell_idx, root, 0, "suffix"))
    suffix2 = tuple(suffix_rng2.randrange(2) for _ in range(n - i - 1))
    bits2 = [1] * i + [0] + list(suffix2)
    action2 = random.Random(seed(split, cell_idx, root, 0, "offer")).randrange(len(radii))
    radius2 = radii[action2]
    rng2 = random.Random(seed(split, cell_idx, root, 0, "mask"))
    perm = list(range(n))
    for k in range(radius2):
        j = k + rng2.randrange(n - k)
        perm[k], perm[j] = perm[j], perm[k]
    mask2 = tuple(sorted(perm[:radius2]))
    cand2 = [1 if b else 0 for b in bits2]
    for j in mask2:
        cand2[j] ^= 1
    score2 = 0
    for b in cand2:
        if b:
            score2 += 1
        else:
            break
    independent = {"bits": tuple(bits2), "action_idx": action2, "radius": radius2, "mask": mask2,
                   "candidate_score": score2, "retained_score": max(i, score2),
                   "delta": max(0, score2 - i)}
    mismatch = production != independent
    return {**production, "path_mismatch": mismatch}


def run_replay(spec: BGrid, cells, moments_by_cell, parsed, learned_metrics,
               *, roots: int = REPLAY_ROOTS, split: str = "evaluation") -> dict:
    """Common replay offers; independent bit-level path check; returns logged replay quantities."""
    if roots <= 0:
        raise ScoringStop("replay requires positive roots")
    mismatches = 0
    tally = 0
    # store replay offers by cell for metric aggregation
    offers_by_cell = {}
    for cell_idx, cell in enumerate(cells):
        rows = []
        for root in range(roots):
            row = _replay_offer(cell_idx, cell, root, split)
            if row["path_mismatch"]:
                mismatches += 1
            tally += 1
            rows.append(row)
        offers_by_cell[cell_idx] = rows
    # Replay metrics mirror the exact integration fields, with realized replay outcomes.
    # Aggregate per refit/cell/tag and also weighted primary/unrestricted summaries.
    replay_rows = []
    refit_errs = defaultdict(list)
    refit_pays = defaultdict(list)
    weights = {cfg: F(1, len({configuration(c) for c in cells})) for cfg in {configuration(c) for c in cells}}
    for rep in range(spec.refits):
        # map learned metrics for this refit: (cell, tag) -> row
        lm = {(r["cell"], r["tag"]): r for r in learned_metrics if r["repeat"] == rep}
        for cell_idx, cell in enumerate(cells):
            n, radii, i = cell
            moments = moments_by_cell[cell_idx]
            p = parsed[(rep, cell_idx)]
            offers = offers_by_cell[cell_idx]
            for tag_name, g in moments["tags"]:
                # exact rule actions known per offer radius
                exact_ctx_action = moments["mean_u"] > g
                exact_inf_action = {o["radius"]: (o["u"] > g) for o in moments["offers"]}
                s = defaultdict(F)
                for offer in offers:
                    r = offer["radius"]
                    delta = F(offer["delta"])
                    ok_idx = radii.index(r)
                    ctx_action = p["context"] > g
                    inf_action = p["informed"][ok_idx] > g
                    c_a = F(1 if ctx_action else 0)
                    r_a = F(1 if inf_action else 0)
                    s["squared_error_context"] += (p["context"] - delta) ** 2
                    s["squared_error_informed"] += (p["informed"][ok_idx] - delta) ** 2
                    s["context_execution_fraction"] += c_a
                    s["informed_execution_fraction"] += r_a
                    s["switch_context_execute_informed_skip"] += c_a * (1 - r_a)
                    s["switch_context_skip_informed_execute"] += (1 - c_a) * r_a
                    s["agreement_fraction"] += (c_a * r_a + (1 - c_a) * (1 - r_a))
                    s["charge_context"] += g * c_a
                    s["charge_informed"] += g * r_a
                    s["net_context"] += c_a * (delta - g)
                    s["net_informed"] += r_a * (delta - g)
                    s["execute_interaction"] += (r_a - c_a) * (delta - g)
                    s["context_gap_to_exact_context"] += (
                        F(1 if exact_ctx_action else 0) - c_a) * (delta - g)
                    s["informed_gap_to_exact_informed"] += (
                        F(1 if exact_inf_action[r] else 0) - r_a) * (delta - g)
                    s["context_gap_to_exact_informed"] += (
                        F(1 if exact_inf_action[r] else 0) - c_a) * (delta - g)
                denom = F(len(offers))
                row = {"repeat": rep, "cell": cell_idx, "tag": tag_name, "n": n,
                       "radii": list(radii), "i": i, "replay_offers": len(offers)}
                for field in ("squared_error_context", "squared_error_informed",
                              "context_execution_fraction", "informed_execution_fraction",
                              "switch_context_execute_informed_skip",
                              "switch_context_skip_informed_execute", "agreement_fraction",
                              "charge_context", "charge_informed", "net_context", "net_informed",
                              "execute_interaction", "context_gap_to_exact_context",
                              "informed_gap_to_exact_informed", "context_gap_to_exact_informed"):
                    row[field] = frac_text(s[field] / denom)
                row["context_minus_informed_squared_error"] = frac_text(
                    (s["squared_error_context"] - s["squared_error_informed"]) / denom)
                row["informed_minus_context_net"] = frac_text(
                    (s["net_informed"] - s["net_context"]) / denom)
                row["path_mismatches"] = mismatches
                replay_rows.append(row)
                if tag_name == "mean_price":
                    cfg = configuration(cell)
                    if moments["strict_straddle"]:
                        refit_errs[(rep, cfg)].append(F(row["context_minus_informed_squared_error"]))
                        refit_pays[(rep, cfg)].append(F(row["informed_minus_context_net"]))
    return {
        "offers": tally, "path_mismatches": mismatches, "split": split, "roots": roots,
        "uses_independent_bit_level_path_check": True,
        "supplies_evidence_interval": False,
        "cell_tag_metrics": replay_rows,
        "replay_primary_note": "replay is a path check only; no evidence interval from replay",
    }


# ----------------------------------------------------------------------------------- clearance / CLI

def _git_verify(prediction_commit: str, source_commit: str, repo_root: Path) -> dict:
    def run(*args):
        return subprocess.check_output(["git", "-C", str(repo_root), *args],
                                       stderr=subprocess.DEVNULL).decode().strip()
    try:
        commit = run("rev-parse", "--verify", f"{prediction_commit}^{{commit}}")
        head = run("rev-parse", "--verify", "HEAD")
        source_exists = run("rev-parse", "--verify", f"{source_commit}^{{commit}}")
        run("merge-base", "--is-ancestor", source_commit, prediction_commit)
        run("merge-base", "--is-ancestor", prediction_commit, head)
    except Exception as exc:
        raise ScoringStop(f"prediction/source commit ancestry check failed: {exc}") from exc
    if commit != prediction_commit:
        raise ScoringStop("prediction commit did not resolve exactly")
    return {"prediction_commit": commit, "source_commit": source_exists, "scorer_commit": head}


def validate_clearance(clearance: Mapping, prediction_commit: str, prediction_digests: Mapping[str, str],
                       *, repo_root: Path | None = None, check_git: bool = True) -> dict:
    if not isinstance(clearance, Mapping):
        raise ScoringStop("clearance record is missing or not an object")
    if clearance.get("schema") != CLEARANCE_SCHEMA:
        raise ScoringStop("clearance schema mismatch")
    if clearance.get("status") != "CLEARED" or not clearance.get("decision_id"):
        raise ScoringStop("explicit CLEARED clearance record and decision id required")
    if not isinstance(prediction_commit, str) or not _HEX.fullmatch(prediction_commit):
        raise ScoringStop("full prediction commit SHA required")
    if clearance.get("prediction_commit") != prediction_commit:
        raise ScoringStop("clearance prediction commit differs from required commit")
    if clearance.get("source_commit") != FREEZE_SOURCE_COMMIT:
        raise ScoringStop("clearance source/freeze commit mismatch")
    scorer_commit = clearance.get("scorer_commit")
    if not isinstance(scorer_commit, str) or not _HEX.fullmatch(scorer_commit):
        raise ScoringStop("clearance must bind the descendant scorer commit")
    if clearance.get("absence_of_prior_exposure") is not True:
        raise ScoringStop("clearance must affirm absence of prior exposure")
    required_meta = ("prediction_digests", "fit_seal_digests", "publication_utc",
                     "commands", "runtime", "seeds", "tests",
                     "allowance", "custody", "stop_rules")
    for field in required_meta:
        if field not in clearance or clearance[field] in (None, "", [], {}):
            raise ScoringStop(f"clearance missing required field {field}")
    cd = clearance["prediction_digests"]
    if not isinstance(cd, Mapping):
        raise ScoringStop("clearance prediction_digests must be an object")
    if not isinstance(prediction_digests, Mapping):
        raise ScoringStop("prediction digests missing")
    for name in PREDICTION_FILES:
        if not isinstance(cd.get(name), str) or not _HEX64.fullmatch(cd[name]):
            raise ScoringStop(f"clearance digest missing or malformed for {name}")
        if prediction_digests.get(name) != cd[name]:
            raise ScoringStop(f"supplied digest for {name} differs from clearance")
    publication = _parse_utc(clearance.get("publication_utc"), "clearance publication_utc")
    if check_git:
        if repo_root is None:
            raise ScoringStop("repo root required for commit verification")
        git_info = _git_verify(prediction_commit, FREEZE_SOURCE_COMMIT, Path(repo_root))
        if git_info["scorer_commit"] != scorer_commit:
            raise ScoringStop("clearance scorer commit differs from checked-out scoring commit")
    return {"prediction_commit": prediction_commit, "source_commit": FREEZE_SOURCE_COMMIT,
            "scorer_commit": scorer_commit, "clearance_decision_id": clearance["decision_id"],
            "publication_utc": _iso(publication),
            "prediction_digests": {k: cd[k] for k in PREDICTION_FILES}}


def _write_json_exclusive(path: Path, obj: Mapping) -> str:
    raw = (json.dumps(obj, indent=1, sort_keys=True, allow_nan=False) + "\n").encode()
    with path.open("xb") as fh:
        fh.write(raw)
        fh.flush()
        os.fsync(fh.fileno())
    return hashlib.sha256(raw).hexdigest()


def score_cleared(predictions_dir: Path, prediction_commit: str, prediction_digests: Mapping[str, str],
                  clearance_path: Path, out_dir: Path, *, repo_root: Path | None = None,
                  spec: BGrid | None = None, bootstrap_draws: int = BOOTSTRAP_DRAWS,
                  replay_roots: int = REPLAY_ROOTS, run_checks: bool = True) -> dict:
    """Cleared scoring entry (one attempt): refuses without prediction commit/digests/clearance,
    freezes grid/draws/roots, records its own start time after publication, writes intent
    exclusively before the first validation number, writes a terminal record on success or
    failure and preserves partial output."""
    _validate_frozen_configuration(spec, bootstrap_draws, replay_roots)
    out_dir = Path(out_dir)
    if out_dir.exists():
        raise ScoringStop(f"output directory already exists: {out_dir}")
    if not Path(clearance_path).is_file():
        raise ScoringStop("clearance record file missing")
    try:
        clearance = json.loads(Path(clearance_path).read_text())
    except ValueError as exc:
        raise ScoringStop("clearance record is not valid JSON") from exc
    meta = validate_clearance(clearance, prediction_commit, prediction_digests,
                              repo_root=repo_root, check_git=True)
    artifacts = verify_published_artifacts(Path(predictions_dir), prediction_commit, prediction_digests)
    start = _utc_now()
    if not start > _parse_utc(meta["publication_utc"], "clearance publication_utc"):
        raise ScoringStop("scorer start time is not later than clearance publication time")
    out_dir.mkdir(parents=True, mode=0o700, exist_ok=False)
    intent = {
        "schema": SCHEMA, "status": "INTENT", "prediction_commit": meta["prediction_commit"],
        "scorer_commit": meta["scorer_commit"], "clearance_decision_id": meta["clearance_decision_id"],
        "publication_utc": meta["publication_utc"], "first_computation_utc": _iso(start),
        "published_digests": {k: prediction_digests[k] for k in PREDICTION_FILES},
        "private_training_sha256": artifacts["private_training_sha256"],
        "private_fits_sha256": artifacts["private_fits_sha256"],
        "grid": {"lengths": list(EVAL_GRID.lengths), "lists": [list(a) for a in EVAL_GRID.lists],
                 "refits": EVAL_GRID.refits},
        "bootstrap_draws": BOOTSTRAP_DRAWS, "replay_roots": REPLAY_ROOTS,
    }
    intent_sha = _write_json_exclusive(out_dir / "intent.json", intent)
    try:
        rows = []
        with (Path(predictions_dir) / "screen.jsonl").open() as fh:
            for line in fh:
                if line.strip():
                    try:
                        rows.append(json.loads(line))
                    except ValueError as exc:
                        raise ScoringStop("malformed screen.jsonl row") from exc
        result = evaluate_predictions(EVAL_GRID, rows, bootstrap_draws=BOOTSTRAP_DRAWS,
                                      replay_roots=REPLAY_ROOTS, run_checks=run_checks)
        result["clearance"] = {**meta, "artifact_binding": artifacts}
        result["first_computation_utc"] = _iso(start)
        result["publication_utc"] = meta["publication_utc"]
        result["attempt"] = {"intent_sha256": intent_sha, "one_attempt": True, "retry": False}
        result_sha = _write_json_exclusive(out_dir / "scoring-result.json", result)
        receipt = {
            "schema": SCHEMA, "scorer_commit": meta["scorer_commit"],
            "prediction_commit": meta["prediction_commit"], "status": "SCORED",
            "first_computation_utc": _iso(start), "files": {
                "intent.json": intent_sha, "scoring-result.json": result_sha},
            "private_training_sha256": artifacts["private_training_sha256"],
            "private_fits_sha256": artifacts["private_fits_sha256"],
        }
        receipt_sha = _write_json_exclusive(out_dir / "scoring-receipt.json", receipt)
        terminal = {"schema": SCHEMA, "status": "SCORED", "first_computation_utc": _iso(start),
                    "finished_utc": _iso(_utc_now()), "receipt_sha256": receipt_sha,
                    "result_sha256": result_sha, "intent_sha256": intent_sha,
                    "files": ["intent.json", "scoring-result.json", "scoring-receipt.json"]}
        terminal_sha = _write_json_exclusive(out_dir / "terminal.json", terminal)
        return {**receipt, "terminal_sha256": terminal_sha}
    except BaseException as exc:
        terminal = {"schema": SCHEMA, "status": "FAILED",
                    "first_computation_utc": _iso(start), "finished_utc": _iso(_utc_now()),
                    "intent_sha256": intent_sha, "error": repr(exc)[:1000],
                    "partial_files": sorted(p.name for p in out_dir.iterdir()),
                    "preserved": True, "retry": False}
        try:
            _write_json_exclusive(out_dir / "terminal.json", terminal)
        except Exception:
            pass
        raise


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("score")
    s.add_argument("--predictions-dir", required=True)
    s.add_argument("--prediction-commit", required=True)
    s.add_argument("--screen-sha256", required=True)
    s.add_argument("--receipt-sha256", required=True)
    s.add_argument("--sums-sha256", required=True)
    s.add_argument("--terminal-sha256", required=True)
    s.add_argument("--clearance", required=True)
    s.add_argument("--out", required=True)
    s.add_argument("--repo-root", default=str(Path(__file__).resolve().parents[2]))
    args = parser.parse_args(argv)
    digests = {"screen.jsonl": args.screen_sha256,
               "prediction-receipt.json": args.receipt_sha256,
               "SHA256SUMS": args.sums_sha256,
               "attempt-01.terminal.json": args.terminal_sha256}
    try:
        res = score_cleared(Path(args.predictions_dir), args.prediction_commit, digests,
                            Path(args.clearance), Path(args.out),
                            repo_root=Path(args.repo_root))
    except ScoringStop as exc:
        print(f"REFUSED: {exc}")
        return 2
    print(json.dumps(res, indent=1, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
