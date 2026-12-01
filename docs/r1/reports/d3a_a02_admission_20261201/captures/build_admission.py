#!/usr/bin/env python3
"""Build the D.3a a02 audit admission receipt (compute/20261201-01).

Read-only over the Ada evidence tree.  Definitions, per the operator runbook
(docs/r1/runbooks/D3A_TERMINAL_AUDIT_20261130.md) and the reviewed launcher
(r1/c3/d3/audit_launcher.py, commit c577cd8f):

  * charged_runs per chunk = sum of each campaign's sealed final.json "w"
    (the launcher's own definition); cross-checked against summary.json
    "worker_runs";
  * worker_failures per chunk = the reviewed failure monitor's charged
    failures (invalid_config + runtime_error, deduplicated within a campaign by
    (campaign_id, budget_index); replicate ledgers counted by the same rule);
  * seal_sha256 per chunk = sha256 of the chunk's original SHA256SUMS bytes,
    whose entries are verified with sha256sum -c before admission.

Writes ADMISSION.json (compact UTF-8 JSON) and captures/gates.json, or exits
non-zero with a STOP if any campaign gate fails.
"""
import hashlib
import json
import os
import subprocess
import sys

A = "/data1/zli538/paperb_d3a_20261129"
RUNS = A + "/runs"
CAP = A + "/work/d3a_prod_launch_20261129/driver_launch_a02_20261129"
CHUNKS_TSV = A + "/work/d3a_prod_launch_20261129/record/chunks.tsv"
ARCHIVE = A + "/work/d3a_admission_20261201"
OUT = ARCHIVE + "/ADMISSION.json"

RUN_ID = "d3a-prod-20261128-a"
PREDECL_SHA = "259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af"
NOTE_SHA = "80e65daff42d865d93b0d8f4ae0d676a403714a31ef5812d7ba349240cb1220a"
MANIFEST_SHA = "2b7e4470888f8047905ba80c064c09bda8d5cf1c70a15a4c8939c684ae16f577"
CAMPAIGN_PAPER = "421559da246170f3dcc53a815f5151b58821d6fb"
ARMS = ["A0", "A0R", "A1", "A2", "FIXR3", "EGATE", "LADDER"]
NODES = ["digits_mlp", "openml_breast_w", "openml_climate",
         "openml_credit_approval", "openml_ionosphere", "openml_sonar", "tabular_mlp"]
THRESHOLD = 0.1853


def sha_bytes(data):
    return hashlib.sha256(data).hexdigest()


def sha_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def fail(msg):
    print("STOP: " + msg, file=sys.stderr)
    raise SystemExit(2)


def main():
    launch = {}
    for line in open(CAP + "/launch.status", encoding="utf-8"):
        if "=" in line:
            k, v = line.rstrip("\n").split("=", 1)
            launch[k] = v
    driver_exit = open(CAP + "/DRIVER_EXIT", encoding="utf-8").read().strip()
    exits = []
    for line in open(CAP + "/status.log", encoding="utf-8"):
        if " chunk_rc=" in line or line.startswith("chunk_rc="):
            exits.append(line[line.index("chunk_rc="):].strip())

    gates = {}
    gates["launch_attempt"] = launch.get("attempt") == "a02"
    gates["launch_host"] = launch.get("host") == "ucrtasl"
    gates["launch_checkout"] = launch.get("checkout") == CAMPAIGN_PAPER
    gates["launch_manifest"] = launch.get("manifest_sha256") == MANIFEST_SHA
    gates["launch_note"] = launch.get("note_sha256") == NOTE_SHA
    gates["launch_chunk_count"] = launch.get("chunks") == "49"
    gates["launch_run_id"] = launch.get("production_run_id") == RUN_ID
    gates["launch_driver_rc"] = launch.get("driver_rc") == "0"
    gates["launch_ended"] = bool(launch.get("ended_utc"))
    gates["driver_exit_zero"] = driver_exit == "0"
    gates["chunk_exits_in_order"] = exits == ["chunk_rc=0 tag=%02d" % i for i in range(1, 50)]
    for k in list(gates):
        if not gates[k]:
            fail("gate %s failed" % k)

    rows = [line.rstrip("\n").split("\t") for line in open(CHUNKS_TSV, encoding="utf-8") if line.strip()]
    if len(rows) != 49:
        fail("chunks.tsv has %d lines" % len(rows))
    names = [os.path.basename(out) for _, out in rows]
    want = ["%s__%s__r0" % (arm, node) for arm in ARMS for node in NODES]
    if sorted(names) != sorted(want):
        fail("roster is not the 7 arms x 7 nodes")
    gates["roster_49_7x7"] = True

    # The reviewed failure monitor, run over the complete set (49 chunks).
    analysis_path = ARCHIVE + "/captures/d3a_failure_analysis_49chunks.json"
    analysis = json.load(open(analysis_path, encoding="utf-8"))
    by_name = {c["chunk_name"]: c for c in analysis["by_chunk"]}
    if sorted(by_name) != sorted(names):
        fail("analysis roster differs from chunks.tsv")
    if not all(c.get("finalized") for c in analysis["by_chunk"]):
        fail("a chunk is not finalized")
    gates["analysis_finalized_49"] = True

    chunks = {}
    detail = []
    seal_ok = 0
    total_runs = 0
    total_failures = 0
    gpu_models = set()
    gpu_uuids = set()
    for launch_path, out in rows:
        name = os.path.basename(out)
        seal_path = os.path.join(out, "SHA256SUMS")
        if not os.path.isfile(seal_path):
            fail("%s has no SHA256SUMS" % name)
        seal_sha = sha_file(seal_path)
        chk = subprocess.run(["sha256sum", "-c", "--quiet", "SHA256SUMS"], cwd=out,
                             capture_output=True, text=True)
        if chk.returncode:
            fail("%s SHA256SUMS does not verify: %s" % (name, chk.stderr[-400:]))
        seal_ok += 1
        summary = json.load(open(os.path.join(out, "summary.json"), encoding="utf-8"))
        chunk = json.load(open(os.path.join(out, "chunk.json"), encoding="utf-8"))
        if summary.get("worker_runs") is None:
            fail("%s summary has no worker_runs" % name)
        final_w = 0
        for inst in sorted(os.listdir(os.path.join(out, "campaigns"))):
            inst_dir = os.path.join(out, "campaigns", inst)
            if not os.path.isdir(inst_dir):
                continue
            fin = json.load(open(os.path.join(inst_dir, "snapshots", "final.json"), encoding="utf-8"))
            final_w += int(fin["w"])
        if final_w != int(summary["worker_runs"]):
            fail("%s: sum(final w)=%d != summary worker_runs=%s" % (name, final_w, summary["worker_runs"]))
        a = by_name[name]
        if a["charged_runs"] != final_w:
            fail("%s: analysis charged=%s != final w=%d" % (name, a["charged_runs"], final_w))
        if chunk.get("status") != "complete":
            fail("%s: chunk status %r" % (name, chunk.get("status")))
        if chunk.get("W") != 20 or chunk.get("llm_cap") != 80:
            fail("%s: W/llm_cap are not 20/80" % name)
        if len(chunk.get("instances") or []) != 18:
            fail("%s: not 18 instances" % name)
        if chunk.get("proposer_check") != "pass" or chunk.get("proposer_observed") != "gemma4_31b":
            fail("%s: proposer check" % name)
        if chunk.get("model_check") != "pass":
            fail("%s: model_check" % name)
        gpu_models.add(chunk.get("gpu_model"))
        gpu_uuids.add(chunk.get("gpu_uuid"))
        chunks[name] = {"seal_sha256": seal_sha, "charged_runs": final_w,
                        "worker_failures": int(a["charged_failures"])}
        total_runs += final_w
        total_failures += int(a["charged_failures"])
        detail.append({
            "chunk": name, "arm": a["arm"], "node": a["node"],
            "seal_sha256": seal_sha, "seal_verified": True,
            "summary_sha256": a.get("summary_sha256"), "chunk_sha256": sha_file(os.path.join(out, "chunk.json")),
            "retry_ledger_sha256": sha_file(os.path.join(out, "retry_ledger.json")),
            "summary_worker_runs": int(summary["worker_runs"]), "final_w_sum": final_w,
            "charged_runs": final_w, "invalid_config": int(a["invalid_config"]),
            "runtime_error": int(a["runtime_error"]),
            "worker_failures": int(a["charged_failures"]),
            "proposal_precondition_failed": int(a.get("proposal_precondition_failed") or 0),
            "chunk_rc": a["chunk_rc"], "driver_start": a["driver_start"],
            "driver_end": a["driver_end"], "gpu_model": chunk.get("gpu_model"),
            "gpu_uuid": chunk.get("gpu_uuid"), "chunk_start_utc": chunk.get("chunk_start_utc"),
            "chunk_end_utc": chunk.get("chunk_end_utc"),
        })
    if seal_ok != 49:
        fail("seals verified %d/49" % seal_ok)
    if len(gpu_models) != 1 or len(gpu_uuids) != 1:
        fail("instances are not on one GPU model: %s %s" % (sorted(gpu_models), sorted(gpu_uuids)))
    pooled = total_failures / total_runs
    if 10000 * total_failures > 1853 * total_runs:
        fail("pooled charged-failure rate %.4f exceeds 18.53%%" % pooled)
    gates["seals_verified_49"] = seal_ok == 49
    gates["single_gpu_model"] = len(gpu_models) == 1 and len(gpu_uuids) == 1
    gates["pooled_rate_below_18_53"] = pooled <= THRESHOLD

    receipt = {"schema": "r1_d3a_audit_admission/v1", "run_id": RUN_ID, "attempt": "a02",
               "predeclaration_sha256": PREDECL_SHA, "section_10_verdict": "PASS",
               "chunks": chunks}
    data = (json.dumps(receipt, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")
    with open(OUT, "wb") as fh:
        fh.write(data)
    summary_out = {
        "schema": "r1_d3a_audit_admission_checks/v1",
        "utc": subprocess.run(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], capture_output=True,
                              text=True).stdout.strip(),
        "run_id": RUN_ID, "attempt": "a02",
        "gates": gates,
        "totals": {"chunks": 49, "campaigns": 49 * 18, "charged_runs": total_runs,
                   "invalid_config": sum(d["invalid_config"] for d in detail),
                   "runtime_error": sum(d["runtime_error"] for d in detail),
                   "worker_failures": total_failures,
                   "pooled_rate_pct": round(100.0 * total_failures / total_runs, 6),
                   "threshold_pct": 18.53,
                   "gpu_models": sorted(gpu_models), "gpu_uuids": sorted(gpu_uuids),
                   "launch_started_utc": launch.get("started_utc"),
                   "launch_ended_utc": launch.get("ended_utc"),
                   "driver_rc": launch.get("driver_rc"),
                   "lease_end": open(CAP + "/lease_end.txt", encoding="utf-8").read().strip()},
        "admission_sha256": sha_bytes(data), "admission_path": OUT,
        "analysis_script_sha256": sha_file(ARCHIVE + "/d3a_analysis.py"),
        "analysis_json_sha256": sha_file(analysis_path),
        "chunks": detail,
    }
    with open(ARCHIVE + "/captures/gates.json", "w", encoding="utf-8") as fh:
        json.dump(summary_out, fh, sort_keys=True, indent=2)
        fh.write("\n")
    print(json.dumps(summary_out["totals"], indent=1))
    print("admission_sha256", summary_out["admission_sha256"])


if __name__ == "__main__":
    main()
