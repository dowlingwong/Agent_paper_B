#!/home/dwong/anaconda3/bin/python3
"""compute/20261216-17 item 4: provenance extract checks (tier 2, metadata/digests only).

Reads the cleared 757-row Sweep 2 training roster and the cleared P3 train/dev table
through the frozen allowlist-before-decode reader. Verifies the frozen reduced-X fit
receipt/model digests, recomputes the training-row digest, checks chronological
serialization and edit/truncation invariance of X, verifies donor-support files and
per-fold counts, and checks the seed roster against all 110 published registries.
Writes counts, booleans and digests only: no label/target/vector values are emitted.
"""
from __future__ import annotations

import copy
import hashlib
import json
import os
import sys
import time
from pathlib import Path

DURABLE = Path("/ceph/dwong/pbc-20261216-16-a4")
ROOT = Path("/ceph/dwong/pbc-20261216-17-a4-evidence")
OUT = ROOT / "pbc-20261216-17-provenance"
SRC = DURABLE / "src"
HARNESS = DURABLE / "harness"
PYDEPS = DURABLE / "pydeps"
ROSTER_DIR = Path("/ceph/dwong/qwen4_20261206/roster-decision-20261207")
TABLE_DIR = Path("/work/dwong/s2_audit_20261122/table")
DONOR_OUT = Path("/work/dwong/a4-donor-support-20261216/attempt-01")
ROSTER = DURABLE / "roster.json"
FOLDS = Path("/work/dwong/paperb/grouped_dev_audit_v1/attempt-01/folds.json")
PUBLISHED = {
    "fit_receipt.json": Path("/ceph/dwong/pbc-20261216-17-a4-evidence/published_fit_receipt.json"),
}
EXPECT = {
    "roster_manifest": "dd10715af6c5b79fd81c16ed65a5be7654a89e0669a6c05d2b794db08573eb9b",
    "model": "cbab99128070c67ae46f6d6bb0c44a50b265db1062e59c1e49aadd4db2d0bf1d",
    "fit_receipt": "d155d1dcf6189f4e587e65979293a742ee6e4a35c646b1d8d541207e8fb27f1d",
    "training_row": "7fc2ad8b9fe98fb85c91baed6017a77ecc45b6db1c8043f42346413e10c8fb4e",
    "train_inputs": "df983c813a81bf149327c15a42fde40607374c3a737d01b519ee842e84adb35f",
    "train_targets": "eaa243ce046685f74a38253eed38bac18d99223b5afa5f8b8049a074a7ca782d",
    "roster_file": "499f677f097167d2e941c700576ca9bc545fd0d41ceeffd267e2d22a39ecfbfb",
    "roster_canonical": "7bf45ec34788bc70fd566bc29f7f6ac0d2467316438a2c2db7405de8d6585b79",
    "folds": "88c5253528367d5c40a2febd7426c4db1825d401f719db56339ce149ec90d984",
    "donor_upper_bound": "e70692fb9db0fde2a72c37020f7161991a1d0edd903e8b805ec3ca075b43a346",
    "donor_support": "a313d73e8b9aa32ad5b89415b1212030ca0c9f7ad73b549f32d05aa5a34768e6",
    "donor_population": "e085f9c7dda636cfcfd677de82ef2e7605235e64b3fc4a4ec6c92ad73f893d56",
    "donor_x_availability": "08c6a7f58b9ba58f9814989822f7fbff21e8cd9e001affefb713864a8812c36d",
    "donor_outputs": "4950b63a231047e4c0c54e7d800033026785ddabc88d3b4a8fe9011a253e1662",
}

for p in (str(PYDEPS), str(SRC), str(HARNESS / "src")):
    if p not in sys.path:
        sys.path.insert(0, p)
os.environ["AR_HARNESS_ROOT"] = str(HARNESS)
os.environ["PYTHONDONTWRITEBYTECODE"] = "1"


def iso_now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def sha256_file(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def write_json(path, obj):
    Path(path).write_text(json.dumps(obj, indent=1, sort_keys=True, allow_nan=False) + "\n")


def main():
    OUT.mkdir(parents=True, exist_ok=True, mode=0o700)
    started = time.time()
    res = {"schema": "paperb_a4_provenance_extract/v1", "task": "compute/20261216-17",
           "tier": 2, "started_utc": iso_now(), "status": "STARTED"}
    try:
        from r1.c3 import a4_reduced_x_fit as RF
        from r1.c3 import a4_seed_roster as RS

        files = {}
        def check_file(name, path, expected):
            actual = sha256_file(path)
            files[name] = {"path": str(path), "sha256": actual,
                           "expected": expected, "match": actual == expected}
            if actual != expected:
                raise RuntimeError(f"{name}: sha256 {actual} differs from expected {expected}")
        check_file("roster_manifest", ROSTER_DIR / "manifest.json", EXPECT["roster_manifest"])
        check_file("model", DURABLE / "x_model.json", EXPECT["model"])
        check_file("fit_receipt", PUBLISHED["fit_receipt.json"], EXPECT["fit_receipt"])
        check_file("train_inputs", ROSTER_DIR / "train.inputs.jsonl", EXPECT["train_inputs"])
        check_file("train_targets", ROSTER_DIR / "train.targets.jsonl", EXPECT["train_targets"])
        check_file("roster_file", ROSTER, EXPECT["roster_file"])
        check_file("folds", FOLDS, EXPECT["folds"])
        for name, fn, exp in (
            ("donor_upper_bound", "upper_bound.json", EXPECT["donor_upper_bound"]),
            ("donor_support", "donor_support.json", EXPECT["donor_support"]),
            ("donor_population", "population_reconciliation.json", EXPECT["donor_population"]),
            ("donor_x_availability", "x_availability.json", EXPECT["donor_x_availability"]),
            ("donor_outputs", "OUTPUTS.json", EXPECT["donor_outputs"]),
        ):
            check_file(name, DONOR_OUT / fn, exp)
        res["files"] = files
        receipt = json.loads(PUBLISHED["fit_receipt.json"].read_text())
        res["fit_receipt_summary"] = {
            "schema": receipt.get("schema"), "status": receipt.get("status"),
            "training_rows": receipt.get("training_rows"), "starts": receipt.get("starts"),
            "tasks": receipt.get("tasks"), "mode": receipt.get("mode"),
            "model_sha256": receipt.get("model_sha256"),
            "training_row_sha256": receipt.get("training_row_sha256"),
            "roster_manifest_sha256": receipt.get("roster_manifest_sha256"),
            "features": receipt.get("features"),
            "history_source": receipt.get("history_source"),
            "no_score": receipt.get("no_score"), "no_comparison": receipt.get("no_comparison"),
            "no_tuning": receipt.get("no_tuning"),
            "input_files": receipt.get("input_record", {}).get("files"),
        }
        model = json.loads((DURABLE / "x_model.json").read_text())
        res["model_summary"] = {
            "schema": model.get("schema"), "mode": model.get("mode"),
            "features": model.get("features"), "k_neighbors": model.get("k_neighbors"),
            "shrinkage": model.get("shrinkage"),
        }

        # Rebuild the 757 reduced-X feature rows exactly as the frozen fit does.
        roster = RF.load_training_roster(ROSTER_DIR)
        table = RF.load_sweep2_table(TABLE_DIR)
        by_pid, campaigns = RF.index_table_rows(table["rows"])
        by_tgt = {r["proposal_id"]: r for r in roster["targets"]}
        rows = []
        for inp in roster["inputs"]:
            pid = inp["proposal_id"]
            tr = by_pid[pid]
            key = (tr["source"], tr["instance"], tr["memory_mode"])
            rows.append(RF.build_x_row(inp, by_tgt[pid], tr, campaigns[key]))
        row_digest = hashlib.sha256(
            json.dumps([{k: r[k] for k in ("proposal_id", "task", "mode", "target")} for r in rows],
                       sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
        ).hexdigest()
        res["recomputed_training_row_sha256"] = row_digest
        res["training_row_digest_match"] = row_digest == EXPECT["training_row"]
        res["training_row_count"] = len(rows)
        res["training_start_count"] = len({r["root_id"] for r in rows})
        res["tasks"] = sorted({r["task"] for r in rows})
        res["modes"] = sorted({r["mode"] for r in rows})
        if not res["training_row_digest_match"]:
            raise RuntimeError("recomputed training_row_sha256 differs from fit receipt")
        if "masked_dropped_lines" in res["model_summary"]["features"]:
            raise RuntimeError("reduced X model unexpectedly contains masked_dropped_lines")

        # Chronological serialization checks.
        ledger_order_ok = True
        campaigns_checked = 0
        for key, items in campaigns.items():
            campaigns_checked += 1
            bs = [int(r["budget_index"]) for r in items]
            if bs != sorted(bs) or len(set(bs)) != len(bs):
                ledger_order_ok = False
        chrono_ok = True
        truncated = []
        prompt_history_lengths = {}
        for inp, row in zip(roster["inputs"], rows):
            pid = inp["proposal_id"]
            parsed = RF.parse_prompt_payload(inp["prompt"])
            trial = int(parsed["trial"])
            lines = parsed["history_lines"]
            ts = [int(t) for t, _ in lines]
            expected_ts = list(range(trial - len(ts), trial))
            if ts != expected_ts:
                chrono_ok = False
            if len(lines) < trial - 1:
                truncated.append(pid)
            prompt_history_lengths[str(len(lines))] = prompt_history_lengths.get(str(len(lines)), 0) + 1
            if int(row["manager_calls"]) != trial or int(row["history_length"]) != trial - 1:
                chrono_ok = False
        res["chronological_serialization"] = {
            "campaigns_checked": campaigns_checked,
            "ledger_budget_index_strictly_increasing": ledger_order_ok,
            "prompt_history_lines_chronological_suffix": chrono_ok,
            "history_length_is_trial_minus_one": all(int(r["history_length"]) == int(r["manager_calls"]) - 1
                                                     for r in rows),
            "manager_calls_is_trial": all(int(r["manager_calls"]) > 0 for r in rows),
            "prompt_history_length_histogram": prompt_history_lengths,
            "rows_with_truncated_prompt_history": len(truncated),
            "truncated_row_proposal_ids_sha256": hashlib.sha256(
                json.dumps(sorted(truncated), separators=(",", ":")).encode()).hexdigest(),
        }
        res["chronological_serialization"]["pass"] = bool(
            ledger_order_ok and chrono_ok and len(truncated) == 27)

        # Edit-invariance across all 757 rows, including the 27 truncated histories:
        # (a) change the current proposal/options text only; (b) drop prompt history lines.
        def features(row):
            return {k: v for k, v in row.items() if k not in ("proposal_id", "task", "target", "root_id")}

        edit_equal = 0
        trunc_equal = 0
        first_diff = None
        trunc_rows = set(truncated)
        for inp, row in zip(roster["inputs"], rows):
            alt = copy.deepcopy(inp)
            payload = alt["prompt"]
            if isinstance(payload, str):
                payload = json.loads(payload)
            # alternate current edit text and option labels, same state head
            payload["proposal"] = ("Change HIDDEN_UNITS from 32 to 7 and append an unrelated long comment "
                                   + "z" * 2000)
            if isinstance(payload.get("options"), list) and payload["options"]:
                payload["options"] = [f"option-{i}-changed" for i in range(len(payload["options"]))]
            alt["prompt"] = payload
            pid = inp["proposal_id"]
            tr = by_pid[pid]
            key = (tr["source"], tr["instance"], tr["memory_mode"])
            alt_row = RF.build_x_row(alt, by_tgt[pid], tr, campaigns[key])
            if features(alt_row) == features(row):
                edit_equal += 1
            elif first_diff is None:
                first_diff = {"kind": "edit", "proposal_id": pid}
            # further truncation: remove all history lines after the header
            alt2 = copy.deepcopy(inp)
            p2 = alt2["prompt"]
            if isinstance(p2, str):
                p2 = json.loads(p2)
            header = "History (oldest first):"
            state = p2.get("state", "")
            if header in state:
                state = state.split(header, 1)[0] + header
            p2["state"] = state
            alt2["prompt"] = p2
            alt2_row = RF.build_x_row(alt2, by_tgt[pid], tr, campaigns[key])
            if features(alt2_row) == features(row):
                trunc_equal += 1
            elif first_diff is None:
                first_diff = {"kind": "truncated_state", "proposal_id": pid}
        res["edit_invariance"] = {
            "rows_checked": len(rows),
            "rows_equal_after_proposal_and_options_change": edit_equal,
            "rows_equal_after_prompt_history_removal": trunc_equal,
            "truncated_history_rows_checked": len(trunc_rows),
            "first_difference": first_diff,
            "pass": edit_equal == len(rows) and trunc_equal == len(rows),
        }
        # explicit separate count for the 27 truncated rows
        te = 0
        for inp, row in zip(roster["inputs"], rows):
            if inp["proposal_id"] not in trunc_rows:
                continue
            alt = copy.deepcopy(inp)
            payload = alt["prompt"]
            if isinstance(payload, str):
                payload = json.loads(payload)
            payload["proposal"] = "Change ALPHA from 1e-4 to 2.5 " + "q" * 3000
            alt["prompt"] = payload
            pid = inp["proposal_id"]
            tr = by_pid[pid]
            key = (tr["source"], tr["instance"], tr["memory_mode"])
            alt_row = RF.build_x_row(alt, by_tgt[pid], tr, campaigns[key])
            if features(alt_row) == features(row):
                te += 1
        res["edit_invariance"]["truncated_rows_equal_after_proposal_change"] = te
        res["edit_invariance"]["truncated_rows_checked"] = len(trunc_rows)

        # Donor counts: read host upper_bound and verify counts only.
        ub = json.loads((DONOR_OUT / "upper_bound.json").read_text())
        donor_summary = {}
        for variant in ("fine", "collapsed"):
            v = ub[variant]
            cells = v["cells"]["cells"]
            donor_summary[variant] = {
                "n_cells": len(cells),
                "total_rows": sum(int(c.get("rows", 0)) for c in cells.values()),
                "parent_count_histogram": _hist([int(c.get("distinct_parents", 0)) for c in cells.values()]),
                "holdout_lookups_checked": v["holdout"].get("held_out_lookups_checked"),
                "holdout_failures": len(v["holdout"].get("failures", [])),
                "holdout_ok": v["holdout"].get("ok"),
                "live_cells": len(v["live_cells"].get("cells", [])),
                "live_cells_empty_or_undercovered": len(v["live_cells"].get("empty_or_undercovered", [])),
                "live_cells_ok": v["live_cells"].get("ok"),
            }
        res["donor_counts"] = {
            "branch": ub.get("branch"), "implication": ub.get("implication"),
            "maps": donor_summary,
            "reader_contract": json.loads((DONOR_OUT / "donor_support.json").read_text()).get("reader_contract"),
            "x_availability": json.loads((DONOR_OUT / "x_availability.json").read_text()).get("reason"),
        }

        # Seed roster and registry collision check.
        roster_obj = json.loads(ROSTER.read_text())
        check = RS.check_roster(roster_obj)
        res["seed_registries"] = {
            "roster_file_sha256": EXPECT["roster_file"],
            "roster_sha256": roster_obj.get("roster_sha256"),
            "canonical_match": roster_obj.get("roster_sha256") == EXPECT["roster_canonical"],
            "start_block": check.get("start_block"),
            "audit_block": check.get("audit_block"),
            "audit_reserved_block": check.get("audit_reserved_block"),
            "confirmation_block": check.get("confirmation_block"),
            "starts": len(roster_obj.get("starts", [])),
            "audit_seeds": check.get("audits"),
            "registries_checked": check.get("registries_checked"),
            "collisions": check.get("collisions"),
            "verdict": check.get("verdict"),
        }
        res["status"] = "PASS" if all([
            res["training_row_digest_match"],
            res["chronological_serialization"]["pass"],
            res["edit_invariance"]["pass"],
            res["edit_invariance"]["truncated_rows_equal_after_proposal_change"] == len(trunc_rows),
            res["seed_registries"]["verdict"] == "PASS",
            res["seed_registries"]["canonical_match"],
        ]) else "CHECK"
        return 0 if res["status"] == "PASS" else 2
    except BaseException as exc:
        import traceback
        res["status"] = "STOP"
        res["error"] = f"{type(exc).__name__}: {exc}"
        res["traceback"] = traceback.format_exc()
        return 2
    finally:
        res["ended_utc"] = iso_now()
        res["wall_seconds"] = time.time() - started
        write_json(OUT / "result.json", res)
        sums = [f"{sha256_file(p)}  {p.name}" for p in sorted(OUT.iterdir())
                if p.is_file() and p.name not in ("SHA256SUMS", "STATUS")]
        (OUT / "SHA256SUMS").write_text("\n".join(sums) + "\n")
        (OUT / "STATUS").write_text(f"status={res['status']} utc={iso_now()}\n")
        print(json.dumps({"status": res["status"], "wall_s": round(res["wall_seconds"], 3)}))


def _hist(vals):
    out = {}
    for v in vals:
        out[str(v)] = out.get(str(v), 0) + 1
    return dict(sorted(out.items(), key=lambda kv: int(kv[0])))


if __name__ == "__main__":
    raise SystemExit(main())
