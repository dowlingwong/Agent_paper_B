#!/bin/bash
# Mac mechanics test of trace_imports.py on the exact bundle (system python, no torch expected).
set -u
T=/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/work-rbc-75-r161/mactest
rm -rf "$T"; mkdir "$T"
tar xzf /Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/work-rbc-75-r161/deploy.tgz -C "$T"
cd "$T" || exit 9
shasum -a 256 -c --quiet manifest && echo manifest_ok
ls -A svc
PY=${1:-/usr/bin/python3}
( cd svc && env -i PATH=/usr/bin:/bin HOME="$T" CUDA_VISIBLE_DEVICES= PYTHONPATH="$T/svc" PYTHONNOUSERSITE=1 \
    PYTHONDONTWRITEBYTECODE=1 "$PY" -B "$T/trace_imports.py" "$T/trace.json" -- \
    --pin "$T/pin/pin.json" --torch --host 127.0.0.1 --port 0 )
echo "trace rc $?"
find svc -name __pycache__ | head -3
"$PY" -c 'import json,sys; d=json.load(open(sys.argv[1])); print(d["version"].split()[0], d["outcome"]["kind"], d["outcome"]["value"][:200]); print("attempts", d["n_attempts"], "stop_attempted", d["stop_package_attempted"]); [print(k, v["attempts"], v["resolved"], (v["first"] or {}).get("from")) for k, v in d["watched"].items()]; print((d["outcome"].get("traceback") or [""])[-3:])' "$T/trace.json"
