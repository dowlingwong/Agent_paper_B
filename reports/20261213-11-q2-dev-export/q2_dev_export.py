#!/usr/bin/env python3
"""compute/20261213-11 — read-only per-root export for the Paper C Q2 development freeze.

Reads only the released digits E2 fork captures on origin/main, verifies the
committed capture manifest, and writes hash-joined per-root/per-repetition
tables. No new run, no fresh root, no test or evaluation data.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import subprocess
import tarfile
import tempfile
from pathlib import Path

REL = "docs/r1/reports/paperc_digits_e2_fork_20261206"
W = 20
N = 80


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def git(repo: Path, *args: str) -> str:
    return subprocess.check_output(["git", "-C", str(repo), *args]).decode().strip()


def extract(repo: Path, rev: str, dest: Path) -> None:
    data = subprocess.check_output(["git", "-C", str(repo), "archive", rev, REL])
    with tempfile.NamedTemporaryFile() as fh:
        fh.write(data)
        fh.flush()
        with tarfile.open(fh.name) as tar:
            tar.extractall(dest, filter="data")


def mean(xs):
    return sum(xs) / len(xs) if xs else None


def finite(x):
    return type(x) in (int, float) and math.isfinite(x)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--rev", default="origin/main")
    args = ap.parse_args()
    repo = args.repo.resolve()
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    rev = git(repo, "rev-parse", args.rev)
    tmp = Path(tempfile.mkdtemp(prefix="q2-export-"))
    extract(repo, rev, tmp)
    base = tmp / REL
    captures = base / "captures"
    sums = captures / "CAPTURES_SHA256SUMS"
    check = subprocess.run(["sha256sum", "-c", "CAPTURES_SHA256SUMS"], cwd=captures,
                           capture_output=True, text=True)
    if check.returncode != 0:
        raise SystemExit("capture manifest verification failed:\n" + check.stdout + check.stderr)
    manifest = {}
    for line in sums.read_text().splitlines():
        if line.strip():
            digest, rel = line.split("  ", 1)
            manifest[rel] = digest
    readout = json.loads((captures / "sealed/paired_readout.json").read_text())
    selection = json.loads((captures / "sealed/selection.json").read_text())
    points = readout["points"]
    sel = {(row["seed"], row["trial"]): row for row in selection["points"]}
    if len(points) != 24:
        raise SystemExit(f"expected 24 points, found {len(points)}")

    roots, actions, targets, branches = [], [], [], []
    rep_diffs = []
    late = 0
    natural_keeps = 0
    for point in sorted(points, key=lambda p: p["seed"]):
        seed, trial = point["seed"], point["trial"]
        pre = point["pre_action"]
        forecast = pre.get("forecast") or {}
        fork_dir = None
        for rel in manifest:
            if rel.startswith("sealed/forks/") and rel.endswith("/point.json") and \
                    rel.split("/")[2].endswith(f"digits_mlp__s{seed}"):
                fork_dir = rel.split("/")[2]
        if fork_dir is None:
            raise SystemExit(f"no fork capture for s{seed}")
        fork_version = fork_dir.split("-v", 1)[1].split("-", 1)[0]
        p = (captures / "sealed/forks" / fork_dir / "point.json")
        audit = json.loads((captures / "sealed/forks" / fork_dir / "audit_join.json").read_text())
        pair_files = sorted((captures / "sealed/forks" / fork_dir).glob("rep-*-pair.json"))
        pairs = {json.loads(path.read_text())["repetition"]: json.loads(path.read_text()) for path in pair_files}
        candidate = pre.get("candidate")
        incumbent = pre.get("incumbent")
        delta = pre.get("delta_hat")
        tie = (finite(candidate) and finite(incumbent) and candidate == incumbent)
        valid = (finite(candidate) and finite(incumbent) and finite(delta) and
                 pre.get("decision") in ("kept", "discarded") and pre.get("exit_stage") == "E2")
        exclusion = pre.get("exclusion")
        legal = pre.get("legal_actions") == ["keep", "discard"]
        natural = "keep" if pre.get("decision") == "kept" else "discard" if pre.get("decision") == "discarded" else None
        sigma = forecast.get("sigma_cmp")
        m_hat = pre.get("m_hat")
        m_over_sigma = (m_hat / sigma) if finite(m_hat) and finite(sigma) and sigma else None
        selrow = sel[(seed, trial)]
        root_id = f"digits_mlp__s{seed}"
        common = {
            "root_id": root_id,
            "seed": seed,
            "trial": trial,
            "fork_dir": fork_dir,
            "fork_version": fork_version,
            "eligible_points": point.get("eligible_points"),
            "p_select": point.get("p_select"),
            "selection_weight": point.get("selection_weight"),
            "stratum": point.get("stratum"),
            "snapshot_sha256": point.get("snapshot_sha256"),
            "valid_measurement": valid,
            "legal_action": legal,
            "natural_action": natural,
            "legal_actions": pre.get("legal_actions"),
            "exclusion": exclusion,
            "incumbent_repeat": exclusion == "incumbent_repeat",
            "effective_noop": exclusion == "effective_noop",
            "novelty": (exclusion != "incumbent_repeat") if valid else None,
            "effective_change": (exclusion is None) if valid else None,
            "forced_actions_count_as_behavior_support": point.get("forced_actions_count_as_behavior_support"),
            "reference_propensity": point.get("reference_propensity"),
            "campaign_increment_H": delta,
            "campaign_measurement_tie": tie,
            "m_hat": m_hat,
            "m_over_sigma": m_over_sigma,
            "worker_fraction": (pre.get("candidate_runs_remaining") / W) if finite(pre.get("candidate_runs_remaining")) else None,
            "manager_fraction": (pre.get("manager_calls_remaining") / N) if finite(pre.get("manager_calls_remaining")) else None,
            "charged_trial_index": trial,
            "exact_measurement_tie": tie,
            "candidate": candidate,
            "incumbent": incumbent,
            "candidate_runs_remaining": pre.get("candidate_runs_remaining"),
            "manager_calls_remaining": pre.get("manager_calls_remaining"),
            "candidate_worker_runs": pre.get("candidate_worker_runs"),
            "proposal_calls": pre.get("proposal_calls"),
            "forecast": forecast,
            "effective_config_sha256": pre.get("effective_config_sha256"),
            "late": (pre.get("candidate_runs_remaining") is not None and pre.get("candidate_runs_remaining") <= 10),
            "source_hashes": {
                "point.json": manifest.get(f"sealed/forks/{fork_dir}/point.json"),
                "audit_join.json": manifest.get(f"sealed/forks/{fork_dir}/audit_join.json"),
                **{f"rep-{rep}-pair.json": manifest.get(f"sealed/forks/{fork_dir}/rep-{rep}-pair.json") for rep in sorted(pairs)},
            },
        }
        roots.append(common)
        late += 1 if common["late"] else 0
        natural_keeps += 1 if natural == "keep" else 0
        actions.append({
            "root_id": root_id,
            "seed": seed,
            "trial": trial,
            "natural_action": natural,
            "legal_actions": pre.get("legal_actions"),
            "a0_action": "keep" if finite(m_hat) and m_hat > 0 else "discard",
            "reference_propensity": point.get("reference_propensity"),
            "p_select": point.get("p_select"),
            "selection_weight": point.get("selection_weight"),
        })
        by_rep = {(row["repetition"], row["role"]): row for row in audit}
        for replicate in point["replicates"]:
            rep = replicate["repetition"]
            pair = pairs.get(rep)
            if pair is None:
                raise SystemExit(f"missing pair file s{seed} rep {rep}")
            roles = {role: by_rep[(rep, role)] for role in ("terminal_keep", "terminal_discard", "candidate", "incumbent")}
            keep_scores = roles["terminal_keep"]["scores"]
            discard_scores = roles["terminal_discard"]["scores"]
            cand_scores = roles["candidate"]["scores"]
            inc_scores = roles["incumbent"]["scores"]
            terminal_diffs = [k - d for k, d in zip(keep_scores, discard_scores)]
            immediate_diffs = [c - i for c, i in zip(cand_scores, inc_scores)]
            terminal_mean = mean(terminal_diffs)
            immediate_mean = mean(immediate_diffs)
            rec = {
                "root_id": root_id,
                "seed": seed,
                "trial": trial,
                "repetition": rep,
                "q": replicate["q"],
                "immediate": replicate["immediate"],
                "d": replicate["d"],
                "terminal_mean": terminal_mean,
                "immediate_mean": immediate_mean,
                "terminal_tie_all_seeds": all(abs(x) == 0 for x in terminal_diffs),
                "immediate_tie_all_seeds": all(abs(x) == 0 for x in immediate_diffs),
                "aa_candidate_config_equals_terminal_keep":
                    roles["candidate"].get("config_sha256") == roles["terminal_keep"].get("config_sha256"),
                "aa_incumbent_config_equals_terminal_discard":
                    roles["incumbent"].get("config_sha256") == roles["terminal_discard"].get("config_sha256"),
                "candidate_reused": roles["candidate"].get("reused"),
                "incumbent_reused": roles["incumbent"].get("reused"),
                "terminal_keep_reused": roles["terminal_keep"].get("reused"),
                "terminal_discard_reused": roles["terminal_discard"].get("reused"),
                "candidate_config_sha256": roles["candidate"].get("config_sha256"),
                "incumbent_config_sha256": roles["incumbent"].get("config_sha256"),
                "terminal_keep_config_sha256": roles["terminal_keep"].get("config_sha256"),
                "terminal_discard_config_sha256": roles["terminal_discard"].get("config_sha256"),
                "score_identity_candidate_equals_keep": cand_scores == keep_scores,
                "score_identity_incumbent_equals_discard": inc_scores == discard_scores,
                "aa_pair_shared_snapshot": pair["branches"]["keep"].get("snapshot_sha256") ==
                    pair["branches"]["discard"].get("snapshot_sha256"),
                "aa_pair_shared_prefix_budget": pair["branches"]["keep"].get("prefix_budget") ==
                    pair["branches"]["discard"].get("prefix_budget"),
                "audit_seeds": roles["terminal_keep"]["audit_seeds"],
                "late": common["late"],
            }
            rec["q_minus_terminal_mean_abs"] = abs(rec["q"] - terminal_mean)
            rec["immediate_minus_mean_abs"] = abs(rec["immediate"] - immediate_mean)
            rec["d_minus_q_minus_immediate_abs"] = abs(rec["d"] - (rec["q"] - rec["immediate"]))
            if max(rec["q_minus_terminal_mean_abs"], rec["immediate_minus_mean_abs"],
                   rec["d_minus_q_minus_immediate_abs"]) > 1e-12:
                raise SystemExit(f"replicate identity mismatch s{seed} rep {rep}: {rec}")
            targets.append(rec)
            branch_terms = {}
            for action in ("keep", "discard"):
                b = pair["branches"][action]
                diag = b.get("diagnostics") or {}
                row = {
                    "root_id": root_id,
                    "seed": seed,
                    "trial": trial,
                    "repetition": rep,
                    "action": action,
                    "terminal": b.get("terminal"),
                    "runs": b.get("runs"),
                    "calls": b.get("calls"),
                    "worker_runs_used": (b.get("prefix_budget") or {}).get("worker_runs_used"),
                    "llm_calls_used": (b.get("prefix_budget") or {}).get("llm_calls_used"),
                    "failed_invalid_count": diag.get("failed_invalid_count"),
                    "repeated_bad_count": diag.get("repeated_bad_count"),
                    "scope_rejection_count": diag.get("scope_rejection_count"),
                    "zero_suffix": pair.get("zero_suffix"),
                    "worker_cursor_diverged": pair.get("worker_cursor_diverged"),
                    "proposer_cursor_diverged": pair.get("proposer_cursor_diverged"),
                }
                branches.append(row)
                branch_terms[action] = (b.get("runs"), b.get("calls"))
            rep_diffs.append({"root_id": root_id, "repetition": rep,
                              "run_asymmetry": (branch_terms["keep"][0] - branch_terms["discard"][0])
                              if None not in branch_terms["keep"] + branch_terms["discard"] else None,
                              "call_asymmetry": (branch_terms["keep"][1] - branch_terms["discard"][1])
                              if None not in branch_terms["keep"] + branch_terms["discard"] else None})

    def write_jsonl(name, rows):
        with (out / name).open("w") as fh:
            for row in rows:
                fh.write(json.dumps(row, sort_keys=True, allow_nan=False) + "\n")

    write_jsonl("roots.jsonl", roots)
    write_jsonl("actions.jsonl", actions)
    write_jsonl("targets.jsonl", targets)
    write_jsonl("branches.jsonl", branches)
    summary = {
        "schema": "paperc_q2_dev_export/v1",
        "source_rev": rev,
        "source_manifest_sha256": sha(sums),
        "source_manifest_verified": True,
        "counts": {
            "roots": len(roots),
            "late_roots": late,
            "early_roots": len(roots) - late,
            "natural_keeps": natural_keeps,
            "repetitions": len(targets),
            "branches": len(branches),
            "valid_measurements": sum(1 for r in roots if r["valid_measurement"]),
            "novel": sum(1 for r in roots if r["novelty"] is True),
            "effective_change": sum(1 for r in roots if r["effective_change"] is True),
            "incumbent_repeat": sum(1 for r in roots if r["incumbent_repeat"]),
            "effective_noop": sum(1 for r in roots if r["effective_noop"]),
            "campaign_measurement_ties": sum(1 for r in roots if r["campaign_measurement_tie"]),
            "immediate_ties": sum(1 for r in targets if r["immediate_tie_all_seeds"]),
            "terminal_ties": sum(1 for r in targets if r["terminal_tie_all_seeds"]),
            "aa_candidate_config_match": sum(1 for r in targets if r["aa_candidate_config_equals_terminal_keep"]),
            "aa_incumbent_config_match": sum(1 for r in targets if r["aa_incumbent_config_equals_terminal_discard"]),
            "candidate_reused": sum(1 for r in targets if r["candidate_reused"]),
            "incumbent_reused": sum(1 for r in targets if r["incumbent_reused"]),
            "aa_pair_ok": sum(1 for r in targets if r["aa_pair_shared_snapshot"] and r["aa_pair_shared_prefix_budget"]),
            "aa_pair_shared_snapshot": sum(1 for r in targets if r["aa_pair_shared_snapshot"]),
            "aa_pair_shared_prefix_budget": sum(1 for r in targets if r["aa_pair_shared_prefix_budget"]),
        },
        "max_identity_abs_error": max(max(r["q_minus_terminal_mean_abs"], r["immediate_minus_mean_abs"],
                                           r["d_minus_q_minus_immediate_abs"]) for r in targets),
        "late_roots": [r["root_id"] for r in roots if r["late"]],
        "natural_keeps": [r["root_id"] for r in roots if r["natural_action"] == "keep"],
        "no_test_or_evaluation_read": True,
        "exported_utc": subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"]).decode().strip(),
    }
    per_root = {}
    for root in roots:
        rid = root["root_id"]
        per_root[rid] = {
            "seed": root["seed"], "trial": root["trial"], "late": root["late"],
            "natural_action": root["natural_action"], "valid": root["valid_measurement"],
            "campaign_measurement_tie": root["campaign_measurement_tie"],
            "repetitions": sum(1 for r in targets if r["root_id"] == rid),
            "branches": sum(1 for r in branches if r["root_id"] == rid),
            "immediate_ties": sum(1 for r in targets if r["root_id"] == rid and r["immediate_tie_all_seeds"]),
            "terminal_ties": sum(1 for r in targets if r["root_id"] == rid and r["terminal_tie_all_seeds"]),
        }
    summary["per_root"] = per_root
    (out / "summary.json").write_text(json.dumps(summary, indent=1, sort_keys=True) + "\n")
    print(json.dumps(summary, indent=1, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
