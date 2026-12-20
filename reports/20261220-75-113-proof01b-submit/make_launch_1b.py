"""r176 (compute/20261219-75 add. 113): launch proof 1b on Ada after an idle-card probe (card 5 idle 11:50:38Z).
Runner = published proof01b.sh (coord/compute c259287ec, sha256 63b75782...). Key pbc-20261220-75-proof01b-754cabd2."""
import base64, hashlib, json
from pathlib import Path

W = Path("/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/work-rbc-75-r176")
KEY = "pbc-20261220-75-proof01b-754cabd2"
B = "/data1/zli538/paperbc_ada_20261219/b4f"
RUNNER_SHA = "63b75782306cde644ebaf5b19919f4a36cd7d54e4051328a777dfdba3b63ce6f"


def sha(b): return hashlib.sha256(b).hexdigest()


runner = (W / "proof01b.sh").read_bytes()
assert sha(runner) == RUNNER_SHA, sha(runner)
b64 = base64.encodebytes(runner).decode()
inner = ("bash proof01b.sh >run.log 2>&1; rc=$?; echo $rc >rc; "
         "if [ $rc -eq 0 ]; then echo status pass; else echo status fail; fi >status")
assert "'" not in inner
launch = f"""set -eu
umask 077
echo "== launch {KEY}"
cd {B}
test ! -e "{KEY}"
test ! -e proofs/proof-01b-t95-injob
tmux has-session -t "={KEY}" 2>/dev/null && {{ echo "session exists"; exit 3; }}
mkdir "{KEY}"
cd "{KEY}"
base64 -d > proof01b.sh <<'B64'
{b64}B64
echo '{RUNNER_SHA}  proof01b.sh' | sha256sum --quiet -c -
tmux new-session -d -P -F "#{{session_name}} #{{pane_pid}}" -s "{KEY}" -c "$PWD" '{inner}'
date -u +%FT%TZ
date -u +%s
"""
(W / "launch_1b.sh").write_text(launch)
(W / "intent_1b.json").write_text(json.dumps(
    {"task": "compute/20261219-75", "host": "ada_server", "kind": "tmux", "key": KEY}))
print(json.dumps({"key": KEY, "launch_sha256": sha(launch.encode())}))
