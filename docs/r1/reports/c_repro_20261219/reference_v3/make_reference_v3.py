#!/usr/bin/env python3
"""compute/20261219-69 addendum 7: reference v3 from v2 with no v2 value changed.

Adds to `reference_outputs_v2.json` (sha256 d272ce3d...):
  * `levels/<L>/fitted_per_seed/by_group/<g>/counts/{c_zero_cells,c_zero_switch}`
    for every level, group and seed 0-31, with the 32-seed means verified equal to
    v2 `rules/fitted/groups/<g>/cancellations/{raw_count,switch_count}`;
  * fail-closed verification of all 14 pinned inputs under `pins/` against
    `pins_sha256.txt`, recorded in the output as `inputs_verified`;
  * `sd_squared_exact` for every level and group: exact rational sample variance
    (divisor 31) of the 32 ordered per-seed fitted G;
  * process CPU-s for this run and the v3 verification/log.

Mac CPU only.  No Local output or sealed data is read.  No v2 measured value is changed.
"""
from __future__ import annotations

from decimal import Decimal, ROUND_HALF_EVEN, getcontext
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
import copy
import json
import sys
import time

W = Path(__file__).resolve().parent
PINS = W / "pins"
MAIN = "66f9a4c13ce53e0a57d1a4552a00bd1eab09eb91"
V2_SHA = "d272ce3d4469125264d8b04e6bfd638965f478b0fbddb77b7d5cd1a77ab75868"
V2_COMMIT = "6a5ec2981fba8591fc4e0d81b851944c6aae7d18"
V2_PATH = "reports/20261219-69-addendum-5-reference-v2/reference_outputs_v2.json"
GROUPS = ("all", "single", "opposing", "null")
LEVELS = ("none", "weak", "current", "strong", "disclosure")

getcontext().prec = 80


def stop(msg: str) -> None:
    print(f"STOP: {msg}", file=sys.stderr, flush=True)
    raise SystemExit(2)


def q(x: F) -> str:
    return f"{x.numerator}/{x.denominator}"


def frac(s: str) -> F:
    a, b = s.split("/")
    return F(int(a), int(b))


def sig_str(d: Decimal, sig: int = 12) -> str:
    if d == 0:
        return "0"
    exp = d.copy_abs().adjusted()
    quantum = Decimal(1).scaleb(exp - (sig - 1))
    qv = d.quantize(quantum, rounding=ROUND_HALF_EVEN)
    if qv == 0:
        return "0"
    return format(qv, "f")


def verify_inputs_fail_closed():
    """Verify SHA-256 of every pinned input listed in pins_sha256.txt (14 files)."""
    listing = W / "pins_sha256.txt"
    if not listing.is_file():
        stop("pins_sha256.txt missing")
    expected = {}
    for line in listing.read_text().splitlines():
        if not line.strip():
            continue
        parts = line.split(None, 1)
        if len(parts) != 2:
            stop(f"bad pins_sha256 line: {line!r}")
        digest, rel = parts[0], parts[1].strip()
        if rel.startswith("./"):
            rel = rel[2:]
        if rel in expected:
            stop(f"duplicate pinned path: {rel}")
        expected[rel] = digest
    if len(expected) != 14:
        stop(f"expected 14 pinned inputs, got {len(expected)}")
    required = {
        "docs/r1/proposals/paperc_icml_outline_20261213/PREDICTION.md",
        "paperC/docs/reports/oracle_v3/lock/predictions.jsonl",
    }
    if not required.issubset(expected):
        stop(f"required pinned inputs missing: {sorted(required - set(expected))}")
    verified = []
    for rel in sorted(expected):
        p = PINS / rel
        if not p.is_file():
            stop(f"pinned input missing: {rel}")
        actual = sha256(p.read_bytes()).hexdigest()
        if actual != expected[rel]:
            stop(f"pinned input mismatch: {rel} expected {expected[rel]} got {actual}")
        verified.append({"path": rel, "sha256": actual, "bytes": p.stat().st_size})
    return {
        "pins_dir": "pins/",
        "pins_sha256_file": "pins_sha256.txt",
        "pins_sha256_file_sha256": sha256(listing.read_bytes()).hexdigest(),
        "count": len(verified),
        "files": verified,
        "fail_closed": True,
    }


def boundary_k(threshold: F, margins) -> int:
    k = 0
    for m in reversed(margins):
        if m + threshold > 0:
            k += 1
        else:
            break
    return k


def main() -> None:
    t_start = time.process_time()
    wall_start = time.time()

    # 1. Inputs fail closed, before any computation.
    inputs_verified = verify_inputs_fail_closed()

    # 2. Load v2 reference (published file bytes verified) and additions' source data.
    v2_path = W / "prior/reference_outputs_v2.json"
    if not v2_path.is_file():
        stop("prior/reference_outputs_v2.json missing")
    v2_bytes = v2_path.read_bytes()
    v2_sha = sha256(v2_bytes).hexdigest()
    if v2_sha != V2_SHA:
        stop(f"v2 reference hash mismatch: expected {V2_SHA} got {v2_sha}")
    v2 = json.loads(v2_bytes)

    sys.path.insert(0, str(PINS / "paperC" / "src"))
    from paperc.esyn.cue_worlds import CUES, MARGINS, effect, profiles  # noqa: E402
    from paperc.esyn.oracle_prices import BUDGETS  # noqa: E402
    from paperc.esyn.cue_summary import group as group_of  # noqa: E402

    test_doc = json.loads(
        (PINS / "paperC/docs/reports/oracle_v3/score/test.json").read_text()
    )
    test = [tuple(F(x) for x in t) for t in test_doc["profiles"]]
    if test != list(profiles(True)) or len(test) != 37:
        stop("test profiles do not match pinned cue_worlds.profiles(True)")
    C = [[effect(t, b) for b in BUDGETS] for t in test]
    tgroups = [group_of(t) for t in test]
    group_idx = {
        g: [ti for ti in range(37) if g == "all" or tgroups[ti] == g]
        for g in GROUPS
    }
    margins = tuple(MARGINS)
    if len(margins) != 17:
        stop(f"expected 17 margins, got {len(margins)}")

    fits = [json.loads(line) for line in
            (PINS / "paperC/docs/reports/oracle_v3/lock/fits.jsonl").read_text().splitlines()]
    if len(fits) != 128:
        stop(f"expected 128 fit records, got {len(fits)}")
    fit_beta = {}
    for seed, bi, beta_s, digest in fits:
        if not (0 <= int(seed) < 32 and 0 <= int(bi) < 4):
            stop(f"bad fit index seed={seed} bi={bi}")
        beta = tuple(F(str(s)) for s in beta_s)
        recomputed = sha256(
            (json.dumps(beta_s, sort_keys=True, separators=(",", ":"),
                        allow_nan=False) + "\n").encode()
        ).hexdigest()
        if recomputed != digest:
            stop(f"fit digest mismatch at seed={seed} bi={bi}")
        if (int(seed), int(bi)) in fit_beta:
            stop(f"duplicate fit seed={seed} bi={bi}")
        fit_beta[(int(seed), int(bi))] = beta
    if set(fit_beta) != {(s, b) for s in range(32) for b in range(4)}:
        stop("fit grid incomplete")

    # Fitted keep boundaries (same construction as v2).
    fit_ks = {}
    for seed in range(32):
        for bi in range(4):
            beta = fit_beta[(seed, bi)]
            ks = []
            for (rI, rL, rX) in CUES:
                x_I, x_L, x_X = F(rI, 2) - 1, F(rL, 2) - 1, F(rX, 2) - 1
                hat = x_I * beta[0] + x_L * beta[1] + x_X * beta[2]
                ks.append(boundary_k(hat, margins))
            fit_ks[(seed, bi)] = ks
    if len(CUES) != 125:
        stop(f"expected 125 cue triples, got {len(CUES)}")
    if len(BUDGETS) != 4:
        stop(f"expected 4 budgets, got {len(BUDGETS)}")

    # 3. Per-seed cancellation counts for every level/group/seed.
    #    C_t = 0 cells are profile-budget cells with c=0; each budget has 125
    #    cue triples and 17 margins, matching v2 margin_summary raw_count.
    per_group_pairs = {}
    for g in GROUPS:
        pairs = [(ti, bi) for ti in group_idx[g] for bi in range(4)
                 if C[ti][bi] == 0]
        per_group_pairs[g] = pairs

    c_zero_cells_by_group = {}
    c_zero_switch_by_seed = {}
    for g in GROUPS:
        pairs = per_group_pairs[g]
        cells_per_seed = len(pairs) * len(CUES) * len(margins)
        c_zero_cells_by_group[g] = cells_per_seed
        switches = []
        for seed in range(32):
            sw = 0
            for (ti, bi) in pairs:
                ks = fit_ks[(seed, bi)]
                for xi in range(len(CUES)):
                    k = ks[xi]
                    for j, m in enumerate(margins):
                        am = 1 if m > 0 else 0
                        a = 1 if j >= len(margins) - k else 0
                        if a != am:
                            sw += 1
            switches.append(sw)
        c_zero_switch_by_seed[g] = switches

    # Verify 32-seed means against v2 fitted cancellation values for every level.
    cancel_checks = {}
    for L in LEVELS:
        cancel_checks[L] = {}
        for g in GROUPS:
            v2_canc = v2["levels"][L]["rules"]["fitted"]["groups"][g]["cancellations"]
            raw_count = frac(v2_canc["raw_count"])
            switch_count = frac(v2_canc["switch_count"])
            cells_mean = F(c_zero_cells_by_group[g], 1)
            switch_mean = F(sum(c_zero_switch_by_seed[g]), 32)
            if cells_mean != raw_count:
                stop(f"c_zero_cells mean mismatch at {L}/{g}: {cells_mean} vs {raw_count}")
            if switch_mean != switch_count:
                stop(f"c_zero_switch mean mismatch at {L}/{g}: {switch_mean} vs {switch_count}")
            cancel_checks[L][g] = {
                "c_zero_cells_per_seed": c_zero_cells_by_group[g],
                "c_zero_switch_per_seed_sum": sum(c_zero_switch_by_seed[g]),
                "c_zero_cells_mean": q(cells_mean),
                "c_zero_switch_mean": q(switch_mean),
                "v2_cancellations_raw_count": v2_canc["raw_count"],
                "v2_cancellations_switch_count": v2_canc["switch_count"],
                "mean_matches_v2": True,
            }

    # 4. Build v3 from v2: add fields, never change a v2 measured value.
    v3 = copy.deepcopy(v2)
    exact_var_checks = {}
    c_zero_means_by_group = {
        g: {
            "c_zero_cells": q(F(c_zero_cells_by_group[g], 1)),
            "c_zero_switch": q(F(sum(c_zero_switch_by_seed[g]), 32)),
        }
        for g in GROUPS
    }
    for L in LEVELS:
        lvl = v3["levels"][L]
        by_group = lvl["fitted_per_seed"]["by_group"]
        for g in GROUPS:
            bg = by_group[g]
            # per-seed integer counts: 32 ordered entries (seed 0..31)
            bg["counts"]["c_zero_cells"] = [
                q(F(c_zero_cells_by_group[g], 1)) for _ in range(32)
            ]
            bg["counts"]["c_zero_switch"] = [
                q(F(sw, 1)) for sw in c_zero_switch_by_seed[g]
            ]
            bg["means"]["counts"]["c_zero_cells"] = c_zero_means_by_group[g]["c_zero_cells"]
            bg["means"]["counts"]["c_zero_switch"] = c_zero_means_by_group[g]["c_zero_switch"]

            vals = [frac(x) for x in bg["G"]]
            if len(vals) != 32:
                stop(f"expected 32 per-seed G at {L}/{g}, got {len(vals)}")
            mean = sum(vals, F(0)) / 32
            var = sum((v - mean) ** 2 for v in vals) / 31
            var_s = q(var)
            # add the exact sample variance (divisor 31) at both interval/group paths
            bg["sd_squared_exact"] = var_s
            bg["derived_interval_G"]["sd_squared_exact"] = var_s
            lvl["derived_intervals"][g]["sd_squared_exact"] = var_s
            lvl["fitted_per_seed"]["derived_intervals_by_group"][g]["sd_squared_exact"] = var_s
            # consistency with v2's rounded sd string (12 significant digits)
            sd_dec = (Decimal(var.numerator) / Decimal(var.denominator)).sqrt()
            sd12 = sig_str(sd_dec, 12)
            if sd12 != bg["derived_interval_G"]["sd"]:
                stop(f"exact variance sqrt mismatch at {L}/{g}: {sd12} vs "
                     f"{bg['derived_interval_G']['sd']}")
            exact_var_checks.setdefault(L, {})[g] = {
                "sd_squared_exact": var_s,
                "sd_12sig_matches_v2": True,
                "n": 32,
                "divisor": 31,
            }

    # 5. v2 preservation check: every v2 key exists with the same value in v3 except
    #    the top-level metadata fields that identify the new reference version.
    exempt_top = {"task", "reference_version", "note", "supersedes", "completion"}
    preserved = {"total": 0, "levels": 0}

    def check_preserved(a, b, path):
        if isinstance(a, dict):
            if not isinstance(b, dict):
                stop(f"type changed at {path}")
            for k, av in a.items():
                p2 = f"{path}.{k}" if path else k
                if path == "" and k in exempt_top:
                    continue
                if k not in b:
                    stop(f"missing v2 key {p2}")
                check_preserved(av, b[k], p2)
        elif isinstance(a, list):
            if a != b:
                stop(f"changed v2 list at {path}")
            preserved["total"] += 1
            if path.startswith("levels."):
                preserved["levels"] += 1
        else:
            if a != b:
                stop(f"changed v2 value at {path}: {a!r} -> {b!r}")
            preserved["total"] += 1
            if path.startswith("levels."):
                preserved["levels"] += 1

    check_preserved(v2, v3, "")

    # 6. Metadata and new evidence fields.
    v3["task"] = "compute/20261219-69 addendum 7"
    v3["reference_version"] = "v3"
    v3["note"] = (
        "Reference v3: adds per-seed C_t=0 cancellation counts c_zero_cells and "
        "c_zero_switch for every level/group/seed (means checked equal to v2 "
        "cancellations), fail-closed verification of all 14 pinned inputs, and "
        "sd_squared_exact exact rational sample variance (divisor 31) for every "
        "level and group. No v2 measured value changed.")
    v3["supersedes"] = {
        "reference_version": "v2",
        "task": "compute/20261219-69 addendum 5",
        "commit": V2_COMMIT,
        "path": V2_PATH,
        "sha256": V2_SHA,
    }
    v3["inputs_verified"] = inputs_verified
    v3.setdefault("sources", {})["reference_outputs_v2"] = {
        "commit": V2_COMMIT,
        "path": V2_PATH,
        "sha256": V2_SHA,
    }
    v3.setdefault("checks", {})["reference_v3"] = {
        "v2_measured_values_changed": 0,
        "v2_leaf_values_preserved": preserved["total"],
        "v2_level_leaves_preserved": preserved["levels"],
        "exempt_top_metadata_updated": sorted(exempt_top),
        "inputs_fail_closed": True,
        "inputs_verified_count": inputs_verified["count"],
        "inputs_verified_sha256": inputs_verified["pins_sha256_file_sha256"],
        "per_seed_cancellation_checks": cancel_checks,
        "exact_variance_checks": exact_var_checks,
        "new_fields": [
            "levels[L].fitted_per_seed.by_group[group].counts.c_zero_cells",
            "levels[L].fitted_per_seed.by_group[group].counts.c_zero_switch",
            "levels[L].fitted_per_seed.by_group[group].means.counts.c_zero_cells",
            "levels[L].fitted_per_seed.by_group[group].means.counts.c_zero_switch",
            "levels[L].derived_intervals[group].sd_squared_exact",
            "levels[L].fitted_per_seed.derived_intervals_by_group[group].sd_squared_exact",
            "levels[L].fitted_per_seed.by_group[group].derived_interval_G.sd_squared_exact",
            "levels[L].fitted_per_seed.by_group[group].sd_squared_exact",
            "inputs_verified (top-level)",
        ],
    }
    fm = v3.setdefault("field_mapping", {})
    fm.update({
        "levels[L].fitted_per_seed.by_group[group].counts.c_zero_cells":
            "per-seed integer count (p/1 strings, 32 seeds) of C_t=0 cells",
        "levels[L].fitted_per_seed.by_group[group].counts.c_zero_switch":
            "per-seed integer count (p/1 strings, 32 seeds) of fitted-rule switches inside C_t=0 cells",
        "levels[L].derived_intervals[group].sd_squared_exact":
            "exact rational sample variance (divisor 31) of the 32 ordered per-seed fitted G",
        "levels[L].fitted_per_seed.by_group[group].sd_squared_exact":
            "same exact rational sample variance as derived_intervals[group].sd_squared_exact",
        "inputs_verified": "SHA-256 verification record of the 14 pinned inputs against pins_sha256.txt",
    })
    v3["completion"] = {
        "script": "make_reference_v3.py",
        "script_sha256": sha256(Path(__file__).resolve().read_bytes()).hexdigest(),
        "previous_values_changed": False,
        "previous_reference": "reference_outputs_v2.json",
        "previous_reference_sha256": V2_SHA,
        "v2_leaf_values_preserved": preserved["total"],
        "inputs_verified_count": inputs_verified["count"],
        "verification": "all v2 values preserved; all new means/variances checked",
    }

    # 7. Write output and verification/log artifacts.
    out_path = W / "reference_outputs_v3.json"
    out_path.write_text(json.dumps(v3, indent=2, sort_keys=True) + "\n")
    out_sha = sha256(out_path.read_bytes()).hexdigest()
    script_sha = sha256(Path(__file__).resolve().read_bytes()).hexdigest()
    cpu_total = time.process_time() - t_start
    wall_total = time.time() - wall_start

    log = {
        "task": "compute/20261219-69 addendum 7",
        "command": "python3 -B make_reference_v3.py",
        "python": sys.version.split()[0],
        "cpu_seconds_process": round(cpu_total, 4),
        "wall_seconds": round(wall_total, 4),
        "output": "reference_outputs_v3.json",
        "output_sha256": out_sha,
        "script_sha256": script_sha,
        "v2_sha256": V2_SHA,
        "v2_leaf_values_preserved": preserved["total"],
        "v2_level_leaves_preserved": preserved["levels"],
        "v2_changed_values": 0,
        "inputs_verified_count": inputs_verified["count"],
        "inputs_verified_sha256": inputs_verified["pins_sha256_file_sha256"],
        "cancellation_mean_checks": {
            L: {g: cancel_checks[L][g]["mean_matches_v2"] for g in GROUPS}
            for L in LEVELS
        },
        "exact_variance_checks": {
            L: {g: exact_var_checks[L][g]["sd_12sig_matches_v2"] for g in GROUPS}
            for L in LEVELS
        },
        "cpu_budget_note": "v3 cap 10 CPU-minutes cumulative; this accepted run is reported in CPU-s",
    }
    verification = {
        "reference_v3_sha256": out_sha,
        "script_sha256": script_sha,
        "v3_run": log,
        "checks": v3["checks"]["reference_v3"],
        "inputs_verified": inputs_verified,
        "levels": {
            L: {
                "fitted_G_by_group": {g: v3["levels"][L]["rules"]["fitted"]["groups"][g]["G"]
                                      for g in GROUPS},
                "derived_intervals": v3["levels"][L]["derived_intervals"],
                "per_seed_counts_new_keys": {
                    g: sorted(k for k in v3["levels"][L]["fitted_per_seed"]
                              ["by_group"][g]["counts"].keys()
                              if k.startswith("c_zero_"))
                    for g in GROUPS
                },
            }
            for L in LEVELS
        },
        "v2_measured_values_changed": 0,
        "v2_leaf_values_preserved": preserved["total"],
        "v2_level_leaves_preserved": preserved["levels"],
    }
    (W / "v3_verification.json").write_text(
        json.dumps(verification, indent=2, sort_keys=True) + "\n")
    (W / "run_log.txt").write_text(
        json.dumps(log, indent=2, sort_keys=True) + "\n")
    print(json.dumps(log, indent=2, sort_keys=True))
    print("V3 SHA256", out_sha)
    print("SCRIPT SHA256", script_sha)


if __name__ == "__main__":
    main()
