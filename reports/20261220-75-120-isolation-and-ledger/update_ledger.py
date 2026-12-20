"""compute -75 add. 120: one ledger line for owner decision B4F-2B-180 (+180 GPU-s once), and the 1b/2b
debits already reported in coord/compute 37fa10a87 / c6e69a7b2 carried into the ledger file."""
import json
import sys

W = "/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/work-rbc-75-add120/"
d = json.load(open(W + "ledger-before.json"))
assert d["totals"]["cap_gpu_h"] == 64.012778 and d["totals"]["proof_increment"]["allowance_gpu_s"] == 63228
assert not any("B4F-2B-180" in c["source"] for c in d["cap_history"]), "B4F-2B-180 already committed"
assert [p["proof"] for p in d["proof_debits"]] == [1]

d["addendum"] = "120 (owner B4F-2B-180 +180 GPU-s once; 1b and 2b debits carried in)"
d["as_of_utc"] = sys.argv[1]
d["cap_history"].append({
    "cap_gpu_h": 64.062778,
    "source": "coord/coordinator reports/20261220-owner/OWNER_DECISION_B4F_2B_180.md (owner 20 Dec 14:38 CET; "
              "acknowledged once 0f725e3c9; card -75 add. 120): exactly +180 GPU-s (0.05 GPU-h) once, to "
              "section 4F engineering, for the single fresh attempt proof-02c-t95-external; every prior debit, "
              "reservation and separate cap preserved"})
d["proof_debits"] += [
    {"proof": "1b", "tag": "proof-01b-t95-injob",
     "receipt": "coord/coordinator reports/20261220-proof-receipts/proof-1b.txt",
     "remote": "tmux pbc-20261220-75-proof01b-754cabd2 (pane 451954), submitted 2026-12-20T11:55:51Z",
     "debit_R_s": 120, "actual_gpu_s": 101.265,
     "basis": "C8 marker 1797767758.031 -> release 1797767859.296 (containment_settlement)",
     "outcome": "PASS 20/20", "net_debit_s": 101.265, "source": "coord/compute 37fa10a87"},
    {"proof": "2b", "tag": "proof-02b-t95-external",
     "receipt": "coord/coordinator reports/20261220-proof-receipts/proof-2b.txt (consumed; not reused)",
     "remote": "tmux pbc-20261220-75-proof02b-4ad82f05 (pane 887162), submitted 2026-12-20T12:59:04Z",
     "debit_R_s": 120, "actual_gpu_s": 107.989,
     "basis": "marker 1797771553.158 -> release 1797771661.147 (containment_settlement)",
     "outcome": "FAIL/STOP 17/20 (foreign process on leased card 6); evidence, permanent marker and debit kept",
     "net_debit_s": 107.989, "source": "coord/compute c6e69a7b2"},
]
pi = d["totals"]["proof_increment"]
pi["allowance_gpu_s"] = 63408
pi["allowance_gpu_h"] = round(63408 / 3600, 6)
pi["allowance_history"] = [
    {"gpu_s": 63228, "source": "owner 20 Dec 08:44 CET (card -75 add. 101)"},
    {"gpu_s": 180, "source": "owner B4F-2B-180, 20 Dec 14:38 CET (card -75 add. 120): proof-02c-t95-external"}]
pi["debited_gpu_s"] = round(101.265 + 107.989, 3)
pi["remaining_gpu_s"] = round(63408 - pi["debited_gpu_s"], 3)
pi["planned"].insert(2, {"proof": "short path external T95, fresh attempt proof-02c-t95-external", "R_s": 120})
assert pi["planned_sum_R_s"] == 63228
pi["planned_sum_R_s"] = sum(p["R_s"] for p in pi["planned"])
assert pi["planned_sum_R_s"] == 63348
pi["retry_room_s"] = 0
pi["planned_remaining_R_s"] = {"2c": 120, "3b-6b": 1780, "long pair": 61208, "sum": 63108}
pi["headroom_at_R_s"] = round(pi["remaining_gpu_s"] - 63108, 3)
pi["rule"] = (pi["rule"].replace("64.012778", "64.062778")
              + "; proof-02c-t95-external is the only new attempt for the external T95 proof: no automatic replay, "
                "a failure is a STOP back to the owner, receipt proof-2c.txt only after exclusive isolation is verified")
pi["note_proof1b_2b"] = "1b and 2b settled at actual card-seconds (coord/compute 37fa10a87, c6e69a7b2)"
t = d["totals"]
t["cap_gpu_h"] = 64.062778
t["cap_gpu_s"] = round(64.062778 * 3600, 1)
t["spent_gpu_s"] = round(3024 + 101.265 + 107.989, 3)
t["spent_gpu_h"] = round(t["spent_gpu_s"] / 3600, 6)
t["balance_vs_cap_gpu_s"] = round(t["cap_gpu_s"] - t["spent_gpu_s"], 3)
t["balance_vs_cap_gpu_h"] = round(t["balance_vs_cap_gpu_s"] / 3600, 6)

assert t["spent_gpu_s"] == 3233.254 and pi["remaining_gpu_s"] == 63198.746 and pi["headroom_at_R_s"] == 90.746
assert t["cap_gpu_s"] == 230626.0
json.dump(d, open(W + "b4f-engineering-ledger.json", "w"), indent=1, ensure_ascii=False)
open(W + "b4f-engineering-ledger.json", "a").write("\n")
print(json.dumps(t, indent=1))
