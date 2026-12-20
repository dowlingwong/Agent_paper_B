"""Ledger after Coordinator add. 109 ruling 1: proof 1's 120 s admission debit released (actual 0 card-seconds)."""
import hashlib
import json
import subprocess
from pathlib import Path

REPO = "/Users/wongdowling/Documents/agent_paper_B-workers/compute"
OUT = Path("/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/r171_report/ledger")
raw = subprocess.run(["git", "-C", REPO, "show", "origin/coord/compute:reports/b4f-engineering-ledger/b4f-engineering-ledger.json"],
                     capture_output=True, check=True).stdout
L = json.loads(raw)
assert L["addendum"] == "107 (proof 1 STOP)" and len(L["proof_debits"]) == 1 and L["proof_debits"][0]["proof"] == 1
d = L["proof_debits"][0]
assert d["debit_R_s"] == 120 and d["actual_gpu_s"] == 0
L["addendum"] = "109 (proof 1 debit released)"
L["as_of_utc"] = "2026-12-20T10:00:18Z"
d["debit_released"] = {"released_s": 120, "source": "coord/coordinator fef5d767c, task compute/20261219-75 add. 109 "
                       "ruling 1: the admission debit was a reservation; actual card time 0",
                       "reattempt": "proof 1 re-runs under the new tag proof-01b-t95-injob after the fixes, Local ACCEPT "
                       "and a new receipt (not a GPU retry); proofs/proof-01-t95-injob/ stays as evidence"}
d["net_debit_s"] = 0
p = L["totals"]["proof_increment"]
p["debited_gpu_s"] = 0
p["remaining_gpu_s"] = p["allowance_gpu_s"]
p.pop("note_proof1", None)
p["note_proof1"] = "120 s debited at proof 1 admission, released by add. 109 (actual 0 card-seconds)."
t = L["totals"]
spent = sum(e["gpu_s"] for e in L["spend"]) + sum(x["actual_gpu_s"] for x in L["proof_debits"])
assert spent == t["spent_gpu_s"] == 3024 and p["remaining_gpu_s"] == 63228
OUT.mkdir(parents=True, exist_ok=True)
body = (json.dumps(L, indent=1, sort_keys=False) + "\n").encode()
(OUT / "b4f-engineering-ledger.json").write_bytes(body)
(OUT / "SHA256SUMS").write_text(f"{hashlib.sha256(body).hexdigest()}  b4f-engineering-ledger.json\n")
print("spent", spent, "increment remaining", p["remaining_gpu_s"], "of", p["allowance_gpu_s"])
print(json.dumps(t, indent=1)[:1500])
