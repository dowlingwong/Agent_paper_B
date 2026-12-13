#!/usr/bin/env python3
"""Read-only classifier for the 13 Dec 2026 remote storage inventory.

Reads inventory.tsv (raw capture) and writes inventory-classified.tsv. It only
re-examines rows the interim left UNKNOWN; every class already assigned by the
interim is preserved. `_to_delete` is author-managed and therefore UNKNOWN.
No path is touched, read or written beyond these two files.
"""
import csv, re
from pathlib import Path

BASE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(BASE / "inventory.tsv"), delimiter="\t"))

R = []
def rule(pat, cls, cite, note=""):
    R.append((re.compile(pat), cls, cite, note))

# Paper B/C evidence, current
rule(r"paperc_|/paperc/", "EVIDENCE", "Paper C rows (R1-PAPERC-*)")
rule(r"paperb_arms_frozen", "EVIDENCE", "R1-A4-STAGED-FREEZE / R1-C3-ARMS-FROZEN")
rule(r"paperb_t1_release", "EVIDENCE", "R1-T1-LABELS-TEST-RELEASE")
rule(r"/d3b_audit|/d3b_route|/d3b_admission", "EVIDENCE", "R1-D3B-UNCONDITIONAL")
rule(r"/d3a_audit|/d3-audit-harness|/a3_env_check", "EVIDENCE", "R1-D3-MIN / R1-D3A-*")
rule(r"/d3_g2|d3_g2_paper", "EVIDENCE", "R1-D3-G2 constants fit")
rule(r"/d3_preflight", "EVIDENCE", "R1-D3-* preflight")
rule(r"/hpo_ref|/hpo_final_verify", "EVIDENCE", "R1-D3-HPO-REF")
rule(r"/a4_proc_verify|/a4_valuesfree|/a4-predict|/a4_preflight|/a4_build_inputs|/a4_review|/a4_record",
     "EVIDENCE", "R1-A4-PREDICT-ONLY / R1-A4-SUPPLEMENTARY-RECORD")
rule(r"/c1_chain|c1-chain|c1_chain|/c1_full", "EVIDENCE", "R1-C1-CHAIN-REBIND / R1-C1-PHASE-B-ATTEMPT-2")
rule(r"/c3_gate_read", "EVIDENCE", "R1-GATE-PRIMARY-READ-COMPLETE")
rule(r"/sweep2|/arms_t0|/arms_t1|/r1_smeas_smoke", "EVIDENCE", "R1-SWEEP2-B2-GO / R1-MAIN-PROPOSER")
rule(r"/paperb_p4|/p4_|/p4-|/trackp_p4|/trackp-v2", "EVIDENCE", "R1-P4-* (P.4 phase 1/2)")
rule(r"/qwen4|/kev|kev-|/paperb_gemma_context", "EVIDENCE", "Runbook §8 development experiments")
rule(r"/paperb_step5", "EVIDENCE", "Step-5 development scoring record")
rule(r"d3c_smoke|d3c_m9", "ACTIVE", "R1-D3C-SMOKE-SIGNED staging; M9 attempt 2 + proc-race diagnostic")
rule(r"/exam-x", "EVIDENCE", "R1-D3C-SMOKE-SIGNED proposer GGUF (pinned); top-level rollup")
rule(r"/t1_tasl|/harness_g5|/paper_g5|/r1_b1_engineering", "EVIDENCE",
     "R1-T1-LABELS-TEST-RELEASE / R1-G5-*")
rule(r"/ceph/srv/dwong/paperb", "EVIDENCE", "Paper B/C sealed roots under /ceph/srv/dwong/paperb")
rule(r"/gain_units_|/e2_preflight", "EVIDENCE", "Paper B/C dev evidence (E2 / gain units)")
rule(r"/iso_h200|/g1b_prep", "EVIDENCE", "isolation / G.1b preparation evidence")
rule(r"^/home/dowling/r1_tracks$|^/home/dowling/r1_trackp$", "EVIDENCE",
     "top-level T1/P.4 rollup; contains pinned/active data")
rule(r"^/home/dowling/r1_inputs$|/work/dwong/datasets", "EVIDENCE",
     "staged immutable inputs; needed by signed runs")
# ACTIVE
rule(r"/r1_locks", "ACTIVE", "GPU/CPU leases for the current D.3c/T1 route")
rule(r"/batch_adapter_20261213", "ACTIVE", "batch adapter staging; code on main 90f25c5c9")
# SCRATCH
rule(r"/dev_software|/ceph/dwong/cache|/ceph/dwong/hf_cache|/ceph/dwong/envs|/ceph/dwong/opt|/ceph/dwong/ots_env",
     "SCRATCH", "package/model caches and envs, rebuildable")
rule(r"/ceph/dwong/work|/ceph/dwong/r1_prepare|/ceph/dwong/deepthought_tasks|/ceph/dwong/r1_bringup",
     "SCRATCH", "old checkout/preparation scratch")
rule(r"/offload-|/home-offload|/htcondor_prep|/work/dwong/datasets",
     "SCRATCH", "offload / dev tooling / old HTCondor prep")
rule(r"/ceph_maintenance|/compute_htcondor_cleanup|/gridka_route", "SCRATCH",
     "operations/route-probe log scratch")
rule(r"/current-main-|/arXiv-v1|/p4-hostconfig-(check|main|merge)", "SCRATCH",
     "old checkout / manuscript source copy / superseded host-config checkout")
rule(r"/work/dwong/batch_adapter_20261213", "SCRATCH",
     "superseded adapter staging; code on main 90f25c5c9")
rule(r"/home/dowling/(Agent_paper_B|autoresearch_harness|r1_engineering|r1_trackg|r1_trackg_20261125|snap)$",
     "SCRATCH", "old checkout/tooling, not bound by a note")
rule(r"/home/dowling/r1_trackp/(Agent_paper_B|autoresearch_harness|backups|ext|hf_cache|venvs|wt)$",
     "SCRATCH", "old checkout/cache/env under Track P")
rule(r"/home/dowling/r1_tracks/(bin|launch|logs|opt|out|remotes|scratch|venv|venv_audit|work|models)$",
     "SCRATCH", "TASL scratch/caches; no evidence binding")
rule(r"^/home/dowling/work$", "SCRATCH", "empty work dir")

def classify(host, path):
    for rx, cls, cite, note in R:
        if rx.search(path):
            return cls, cite, note
    return None, "", "no binding found; treated as EVIDENCE per protocol"

out = []
for r in rows:
    cls, cite = r["class"], r["citation"]
    note = ""
    if cls == "UNKNOWN":
        c2, cite2, note2 = classify(r["host"], r["path"])
        if c2:
            cls, cite, note = c2, cite2, note2
        else:
            note = note2
    if r["path"].endswith("/_to_delete"):
        cls, cite = "UNKNOWN", ""
        note = "author's _to_delete staging; not Compute-reclaimable, author empties it"
    rr = dict(r); rr["class"] = cls; rr["citation"] = cite; rr["note"] = note
    out.append(rr)

with open(BASE / "inventory-classified.tsv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["host", "path", "bytes", "mtime", "class", "citation", "note"],
                       delimiter="\t")
    w.writeheader(); w.writerows(out)
