#!/usr/bin/env python3
"""D.3a attempt a02 charged-failure breakdown (compute/20261130-09).

Read-only analysis of the finalized D.3a a02 chunk ``summary.json`` files and
the per-campaign ``runs.jsonl`` records.  It never writes to the evidence tree.

Definitions, fixed by the card and frozen revision 7:
  * charged worker runs = ``summary.json["worker_runs"]`` (the same field the
    D.3a monitor reports);
  * a charged failure = one ``runs.jsonl`` record with
    ``execution_status == "failed"`` and ``failure_category`` in
    ``{"invalid_config", "runtime_error"}``, deduplicated within a campaign by
    ``(campaign_id, budget_index)``;
  * ``proposal_precondition_failed`` records are precheck rejections and are
    not charged worker runs;
  * STOP threshold = 18.53 % (R1-D3-REV5: 341 / 2,520 = 13.53 % on the seven
    D.3 nodes in Sweep 2 ``append_only_summary`` + 5 pp).
"""

import argparse
import hashlib
import json
import os
import platform
import socket
import sys
import time
from datetime import datetime, timezone

THRESHOLD = 0.1853

# Frozen revision 7 §10 / the D.3 worker-failure threshold sheet and the
# Sweep 2 chunk table on main: seven D.3 nodes, append_only_summary mode.
BASIS = [
    ("digits_mlp", 0, 360),
    ("openml_breast_w", 88, 360),
    ("openml_climate", 84, 360),
    ("openml_credit_approval", 71, 360),
    ("openml_ionosphere", 51, 360),
    ("openml_sonar", 47, 360),
    ("tabular_mlp", 0, 360),
]


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def read_chunks_tsv(path):
    rows = []
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.rstrip("\n")
            if not line:
                continue
            launch, out = line.split("\t")
            rows.append((launch, out))
    return rows


def parse_driver_log(path):
    """Return {tag: {'start': ts, 'rc': rc}} from the driver log."""
    events = {}
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            parts = line.split()
            if not parts:
                continue
            ts = parts[0]
            if "chunk_start" in line:
                tag = None
                for p in parts:
                    if p.startswith("tag="):
                        tag = int(p.split("=", 1)[1])
                if tag is not None:
                    events.setdefault(tag, {})["start"] = ts
            elif "chunk_rc=" in line:
                tag = None
                rc = None
                for p in parts:
                    if p.startswith("tag="):
                        tag = int(p.split("=", 1)[1])
                    if p.startswith("chunk_rc="):
                        rc = int(p.split("=", 1)[1])
                if tag is not None:
                    events.setdefault(tag, {})["rc"] = rc
                    events[tag]["end"] = ts
    return events


def count_campaign_failures(campaign_dir):
    """Count charged failures and precheck rejections in one campaign."""
    runs_path = os.path.join(campaign_dir, "runs.jsonl")
    counts = {
        "invalid_config": 0,
        "runtime_error": 0,
        "proposal_precondition_failed": 0,
        "other_failed": 0,
        "replicate_records": 0,
        "records": 0,
        "unique_records": 0,
        "failure_ids": [],
        "precondition_ids": [],
        "other_failed_ids": [],
    }
    seen = set()
    with open(runs_path, encoding="utf-8") as fh:
        for line in fh:
            if not line.strip():
                continue
            counts["records"] += 1
            obj = json.loads(line)
            rec = obj.get("record", obj)
            cid = rec.get("campaign_id", os.path.basename(campaign_dir))
            # EGATE/FIXR3 use the G1 replicate ledger: success/failure_class,
            # role/j/step and no execution_status.  Rev 7 §10 counts a failed
            # replicate run, so branch on success rather than execution_status.
            if rec.get("campaign_kind") == "replicate" or (
                "success" in rec and "execution_status" not in rec
            ):
                counts["replicate_records"] += 1
                key = (cid, rec.get("role"), rec.get("j"), rec.get("step"))
                if key in seen:
                    continue
                seen.add(key)
                if rec.get("success") is False:
                    cat = rec.get("failure_class")
                    if cat not in ("invalid_config", "runtime_error"):
                        cat = "runtime_error"
                    counts[cat] += 1
                    counts["failure_ids"].append(
                        "%s:replicate-%s:%s" % (cid, rec.get("j"), cat)
                    )
                continue
            budget = rec.get("budget_index")
            key = (cid, budget)
            if key in seen:
                continue
            seen.add(key)
            status = rec.get("execution_status")
            cat = rec.get("failure_category")
            if status == "failed":
                ident = "%s:budget-%s" % (cid, budget)
                if cat == "invalid_config":
                    counts["invalid_config"] += 1
                    counts["failure_ids"].append(ident + ":invalid_config")
                elif cat == "runtime_error":
                    counts["runtime_error"] += 1
                    counts["failure_ids"].append(ident + ":runtime_error")
                elif cat == "proposal_precondition_failed":
                    counts["proposal_precondition_failed"] += 1
                    counts["precondition_ids"].append(ident)
                else:
                    counts["other_failed"] += 1
                    counts["other_failed_ids"].append(
                        ident + ":" + str(cat)
                    )
    counts["unique_records"] = len(seen)
    return counts


def pct(num, den):
    return 100.0 * num / den if den else 0.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs-root", required=True)
    ap.add_argument("--chunks-tsv", required=True)
    ap.add_argument("--driver-log", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--snapshot-label", default="")
    ap.add_argument(
        "--max-chunk",
        type=int,
        default=49,
        help="freeze the snapshot at this chunk index (1-based; default 49)",
    )
    args = ap.parse_args()
    if not 1 <= args.max_chunk <= 49:
        raise SystemExit("--max-chunk must be in 1..49")

    started = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    chunks_in_order = read_chunks_tsv(args.chunks_tsv)
    driver = parse_driver_log(args.driver_log)
    if len(chunks_in_order) != 49:
        raise SystemExit("expected 49 chunks, got %d" % len(chunks_in_order))

    chunks = []
    for idx, (launch_path, out_dir) in enumerate(chunks_in_order, start=1):
        summary_path = os.path.join(out_dir, "summary.json")
        name = os.path.basename(out_dir)
        arm_file, node_file = name.split("__")[0], name.split("__")[1]
        row = {
            "chunk": idx,
            "chunk_name": name,
            "arm": arm_file,
            "node": node_file,
            "out_dir": out_dir,
            "launch_record": launch_path,
            "finalized": False,
            "driver_start": driver.get(idx, {}).get("start"),
            "driver_end": driver.get(idx, {}).get("end"),
            "chunk_rc": driver.get(idx, {}).get("rc"),
            "summary_sha256": None,
            "launch_sha256": None,
            "charged_runs": None,
            "invalid_config": None,
            "runtime_error": None,
            "charged_failures": None,
            "failure_rate": None,
            "proposal_precondition_failed": None,
            "other_failed": None,
            "failure_ids": [],
            "precondition_ids": [],
        }
        if os.path.isfile(launch_path):
            row["launch_sha256"] = sha256_file(launch_path)
        if idx <= args.max_chunk and os.path.isfile(summary_path):
            with open(summary_path, encoding="utf-8") as fh:
                summary = json.load(fh)
            row["arm"] = summary.get("arm", arm_file)
            row["node"] = summary.get("node", node_file)
            row["charged_runs"] = summary["worker_runs"]
            row["campaigns"] = summary["campaigns"]
            row["summary_sha256"] = sha256_file(summary_path)
            campaigns_dir = os.path.join(out_dir, "campaigns")
            totals = {
                "invalid_config": 0,
                "runtime_error": 0,
                "proposal_precondition_failed": 0,
                "other_failed": 0,
                "replicate_records": 0,
                "failure_ids": [],
                "precondition_ids": [],
                "other_failed_ids": [],
            }
            campaign_dirs = sorted(
                d
                for d in os.listdir(campaigns_dir)
                if os.path.isdir(os.path.join(campaigns_dir, d))
            )
            for campaign in campaign_dirs:
                c = count_campaign_failures(os.path.join(campaigns_dir, campaign))
                for key in (
                    "invalid_config",
                    "runtime_error",
                    "proposal_precondition_failed",
                    "other_failed",
                    "replicate_records",
                ):
                    totals[key] += c[key]
                totals["failure_ids"].extend(c["failure_ids"])
                totals["precondition_ids"].extend(c["precondition_ids"])
                totals["other_failed_ids"].extend(c["other_failed_ids"])
            row["invalid_config"] = totals["invalid_config"]
            row["runtime_error"] = totals["runtime_error"]
            row["charged_failures"] = (
                totals["invalid_config"] + totals["runtime_error"]
            )
            row["failure_rate"] = pct(row["charged_failures"], row["charged_runs"])
            row["proposal_precondition_failed"] = totals[
                "proposal_precondition_failed"
            ]
            row["other_failed"] = totals["other_failed"]
            row["replicate_records"] = totals["replicate_records"]
            row["other_failed_ids"] = totals["other_failed_ids"]
            row["failure_ids"] = totals["failure_ids"]
            row["precondition_ids"] = totals["precondition_ids"]
            row["finalized"] = (
                row["chunk_rc"] == 0 and row["charged_failures"] is not None
            )
        chunks.append(row)

    finalized = [c for c in chunks if c["finalized"]]
    if not finalized:
        raise SystemExit("no finalized chunks")

    total_charged = sum(c["charged_runs"] for c in finalized)
    total_invalid = sum(c["invalid_config"] for c in finalized)
    total_rt = sum(c["runtime_error"] for c in finalized)
    total_failures = total_invalid + total_rt
    total_replicate_records = sum(
        c.get("replicate_records") or 0 for c in finalized
    )

    def agg(key):
        out = {}
        for c in finalized:
            a = out.setdefault(
                c[key],
                {"charged_runs": 0, "invalid_config": 0, "runtime_error": 0,
                 "charged_failures": 0, "chunks": []},
            )
            a["charged_runs"] += c["charged_runs"]
            a["invalid_config"] += c["invalid_config"]
            a["runtime_error"] += c["runtime_error"]
            a["charged_failures"] += c["charged_failures"]
            a["chunks"].append(c["chunk"])
        for a in out.values():
            a["failure_rate"] = pct(a["charged_failures"], a["charged_runs"])
        return out

    by_node = agg("node")
    by_arm = agg("arm")

    basis = {
        node: {"failures": f, "trials": t, "rate": pct(f, t)}
        for node, f, t in BASIS
    }
    basis_pooled_f = sum(f for _, f, _ in BASIS)
    basis_pooled_t = sum(t for _, _, t in BASIS)
    basis_pooled = pct(basis_pooled_f, basis_pooled_t)

    observed_node_rate = {
        node: by_node[node]["charged_failures"] / by_node[node]["charged_runs"]
        for node in by_node
    }

    # Remaining chunks in driver order.  FIXR3 ends at no_fundable_candidate
    # after 18 charged runs per campaign in both observed FIXR3 chunks (324),
    # so its remaining chunks are costed at 324; the other arms ran 360.
    fixr3_rates = [
        c["charged_runs"] for c in finalized if c["arm"] == "FIXR3"
    ]
    remaining = [c for c in chunks if not c["finalized"]]

    def cost(row):
        if row["arm"] == "FIXR3" and fixr3_rates:
            return int(round(sum(fixr3_rates) / len(fixr3_rates)))
        return 360

    projections = {}

    def make_projection(label, rate_for):
        num = 0.0
        den = 0
        missing_basis = 0
        for row in remaining:
            n = cost(row)
            rate = rate_for(row)
            if rate is None:
                missing_basis += 1
                continue
            den += n
            num += n * rate
        total_den = total_charged + den
        total_num = total_failures + num
        return {
            "label": label,
            "remaining_chunks": len(remaining),
            "remaining_charged_runs": den,
            "remaining_projected_failures": num,
            "total_charged_runs": total_den,
            "total_projected_failures": total_num,
            "projected_rate": pct(total_num, total_den),
            "crosses_18_53": pct(total_num, total_den) > THRESHOLD * 100,
            "chunks_without_rate": missing_basis,
        }

    projections["P1_node_observed_then_basis"] = make_projection(
        "each started node's observed rate; basis rate for nodes not yet run",
        lambda row: observed_node_rate.get(
            row["node"], basis[row["node"]]["failures"] / basis[row["node"]]["trials"]
        ),
    )
    projections["P2_basis_all_remaining"] = make_projection(
        "basis rate for every remaining chunk",
        lambda row: basis[row["node"]]["failures"] / basis[row["node"]]["trials"],
    )
    projections["P3_pooled_observed_all_remaining"] = make_projection(
        "current pooled observed rate for every remaining chunk",
        lambda row: total_failures / total_charged if total_charged else None,
    )

    out = {
        "schema": "d3a_failure_breakdown/v1",
        "task": "compute/20261130-09",
        "snapshot_label": args.snapshot_label,
        "generated_utc": started,
        "finished_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "host": socket.gethostname(),
        "python": sys.version.split()[0],
        "platform": platform.platform(),
        "runs_root": args.runs_root,
        "chunks_tsv": args.chunks_tsv,
        "chunks_tsv_sha256": sha256_file(args.chunks_tsv),
        "max_chunk": args.max_chunk,
        "driver_log": args.driver_log,
        "driver_log_sha256": sha256_file(args.driver_log),
        "threshold": THRESHOLD,
        "basis": {
            "source": (
                "frozen D.3 pre-declaration revision 7 §10 and "
                "sheets/D3_WORKER_FAILURE_THRESHOLD_SHEET_20261128.md; "
                "Sweep 2 chunk table "
                "docs/r1/reports/sweep2_20261116/SWEEP2_REPORT_20261121.md"
            ),
            "per_node": basis,
            "pooled": {
                "failures": basis_pooled_f,
                "trials": basis_pooled_t,
                "rate": basis_pooled,
            },
        },
        "finalized_chunks": len(finalized),
        "pending_chunks": len(remaining),
        "total_charged_runs": total_charged,
        "total_invalid_config": total_invalid,
        "total_runtime_error": total_rt,
        "total_replicate_records": total_replicate_records,
        "total_charged_failures": total_failures,
        "pooled_failure_rate": pct(total_failures, total_charged),
        "by_chunk": chunks,
        "by_node": by_node,
        "by_arm": by_arm,
        "projections": projections,
    }
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1, sort_keys=False)
        fh.write("\n")

    # Compact console tables for the capture.
    print("chunk arm node charged invalid_config runtime_error failures rate% rc")
    for c in chunks:
        if not c["finalized"]:
            continue
        print(
            "%2d %-6s %-24s %4d %3d %3d %3d %7.3f %s"
            % (
                c["chunk"], c["arm"], c["node"], c["charged_runs"],
                c["invalid_config"], c["runtime_error"],
                c["charged_failures"], c["failure_rate"], c["chunk_rc"],
            )
        )
    print("TOTAL charged=%d invalid=%d runtime=%d failures=%d rate=%.4f%%"
          % (total_charged, total_invalid, total_rt, total_failures,
             pct(total_failures, total_charged)))
    print("finalized=%d pending=%d threshold=%.2f%%"
          % (len(finalized), len(remaining), THRESHOLD * 100))
    for key, p in projections.items():
        print("PROJECTION %s: remaining=%d runs=%d failures=%.2f "
              "total=%d failures=%.2f rate=%.3f%% crosses=%s"
              % (key, p["remaining_chunks"], p["remaining_charged_runs"],
                 p["remaining_projected_failures"], p["total_charged_runs"],
                 p["total_projected_failures"], p["projected_rate"],
                 p["crosses_18_53"]))


if __name__ == "__main__":
    main()
