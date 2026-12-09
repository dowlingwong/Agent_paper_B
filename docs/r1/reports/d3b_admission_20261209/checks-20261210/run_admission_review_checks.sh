#!/usr/bin/env bash
# D.3b stage-admission receipt: read-only host checks K0-K7, exactly as written in
# docs/r1/reviews/D3B_ADMISSION_RECEIPT_CLAUDE_REVIEW_20261209.md (review 8d06aa71).
# No rebuild, no change to any receipt. Prints counts, exception classes, locations and
# hashes only; no metric, label or outcome value is read.
#
# Usage: bash run_admission_review_checks.sh > captures/admission-review-checks.txt 2>&1

C=/data1/zli538/paperb_d3b_admission_20261209/completion-20261209T2050Z
R=/data1/zli538/paperb_d3b_prod_20261208
python3 -I -B - "$C" "$R" <<'PY'
import collections, hashlib, json, pathlib, re, sys
C, R = map(pathlib.Path, sys.argv[1:3])
raw = (C / "COMPLETION.json").read_bytes()
print("K0 completion", hashlib.sha256(raw).hexdigest())
comp = json.loads(raw)
nodes = ["digits_mlp","openml_breast_w","openml_climate","openml_credit_approval",
         "openml_ionosphere","openml_sonar","tabular_mlp"]
roster = [(a, n) for n in nodes for a in ("A3", "A5")]
frame = re.compile(r'File "([^"]+)", line (\d+)')
for i, (arm, node) in enumerate(roster):
    tag = f"{i+1:02d}"
    att = "run-20261208a-attempt-0" + ("3" if i < 7 else "4" if i == 7 else "5")
    p = R / att / "chunks" / f"{tag}-{arm}-{node}"
    cap = (C / f"classification-{tag}.json").read_bytes()
    print("K1", tag, hashlib.sha256(cap).hexdigest() == comp["chunks"][tag]["evidence_sha256"])
    classes = collections.Counter(); charged = succ = pre = 0
    for runs in sorted((p / "campaigns").glob("*/runs.jsonl")):
        for line in runs.read_text().splitlines():
            if not line.strip():
                continue
            r = json.loads(line)["record"]; mode = r.get("worker_mode")
            if mode == "control_plane":
                continue
            if mode == "local_worker_precheck":
                pre += 1; continue
            charged += 1
            if r.get("execution_status") == "success":
                succ += 1; continue
            ref = pathlib.Path(r.get("raw_log_ref") or "/nonexistent")
            text = ref.read_text(errors="replace") if ref.is_file() else ""
            msg = next((l[len("FAILURE_MESSAGE="):] for l in text.splitlines()
                        if l.startswith("FAILURE_MESSAGE=")), "")
            m = re.match(r"\s*([A-Za-z_][\w.]*)\s*:", msg)
            cls = m.group(1) if m else ("<no-message>" if not msg else "<unparsed>")
            frames = frame.findall(text)
            loc = (pathlib.Path(frames[-1][0]).name + ":" + frames[-1][1]) if frames else "<no-traceback>"
            classes[(r.get("failure_category"), cls, loc)] += 1
    row = comp["chunks"][tag]
    print("K2", tag, "charged", charged, "succ", succ, row["successes"], "pre", pre,
          row["proposal_precondition_failed"])
    for (cat, cls, loc), n in sorted(classes.items(), key=str):
        print("K2", tag, cat, cls, loc, n)
    keys = collections.Counter(); calls = 0
    for ev in sorted((p / "campaigns").glob("*/events.jsonl")):
        for line in ev.read_text().splitlines():
            if line.strip():
                e = json.loads(line)
                if e.get("event_type") == "llm_call":
                    calls += 1; keys.update((e.get("payload") or {}).keys())
    print("K3", tag, "calls", calls, "payload_keys", sorted(keys.items()))
    for cr in sorted((p).glob("retry_ledger.json")):
        led = json.loads(cr.read_text())
        print("K5", tag, [(a["attempt_id"], a["state"]) for a in led["attempts"]])
    if tag in ("07", "08"):
        c = json.loads(cap)
        print("K7", tag, [(x["trial_id"], x["raw_log_ref"], x["raw_log_sha256"]) for x in c["runtime_errors"]])
PY
A5=$R/run-20261208a-attempt-05
grep -c '^.* run_done run_id=d3b-prod-20261208-a chunks=14 ' "$A5/driver.log"; cat "$A5/DONE"; test ! -e "$A5/STOP.json" && echo K6 no-STOP

# K4: the signed A5 fallback check (pinned code, campaign interpreter).
R=/data1/zli538/paperb_d3b_prod_20261208
cd "$R/code" && test "$(git rev-parse HEAD)" = ee80538c2ce5d21ee5118b7f9a5a3c0a1a9d14d3 && \
PYTHONPATH="$R/code:/data1/zli538/paperb_d3a_20261129/pydeps_audit_ada:/data1/zli538/paperb_d3a_20261129/pydeps_d3b_overlay_20261208" \
/data1/zli538/paperb_d3a_20261129/venv/bin/python -I -B - "$R" <<'PY'
import json, pathlib, sys
sys.path[:0] = __import__("os").environ["PYTHONPATH"].split(":")
from r1.c3.d3_sidecar import fallback_stop
R = pathlib.Path(sys.argv[1])
dirs = [R/"run-20261208a-attempt-03/chunks"/d for d in ("02-A5-digits_mlp","04-A5-openml_breast_w","06-A5-openml_climate")] \
     + [R/"run-20261208a-attempt-04/chunks/08-A5-openml_credit_approval"] \
     + [R/"run-20261208a-attempt-05/chunks"/d for d in ("10-A5-openml_ionosphere","12-A5-openml_sonar","14-A5-tabular_mlp")]
streams = [[json.loads(l) for l in ev.read_text().splitlines() if l.strip()]
           for d in dirs for ev in sorted((d/"campaigns").glob("*/events.jsonl"))]
print("K4", json.dumps(fallback_stop(streams), sort_keys=True))
PY
