"""compute -75 add. 131/132 step 1: one ledger line for owner decision B4F-01C-120 (+120 GPU-s once,
proof-01c-t95-injob). Asserts the starting state (B4F-2B-180 ledger of add. 120), so it cannot be applied twice."""
import json
import sys

W = "/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/work-rbc-75-add131/"
d = json.load(open(W + "ledger-before.json"))
t = d["totals"]
pi = t["proof_increment"]
# starting state = add. 120 ledger (B4F-2B-180 applied once, 1b and 2b debited, nothing since)
assert t["cap_gpu_h"] == 64.062778 and t["cap_gpu_s"] == 230626.0
assert pi["allowance_gpu_s"] == 63408 and pi["debited_gpu_s"] == 209.254
assert pi["remaining_gpu_s"] == 63198.746 and pi["headroom_at_R_s"] == 90.746
assert t["spent_gpu_s"] == 3233.254
assert not any("B4F-01C-120" in c["source"] for c in d["cap_history"]), "B4F-01C-120 already committed"
assert not any("01c" in str(p.get("tag", "")) for p in d["proof_debits"])
assert not any("proof-01c" in p["proof"] for p in pi["planned"])
assert [p["proof"] for p in d["proof_debits"]] == [1, "1b", "2b"]
assert pi["planned"][2]["proof"].endswith("proof-02c-t95-external")

d["addendum"] = "131 (owner B4F-01C-120 +120 GPU-s once for proof-01c-t95-injob; card add. 132 step 1)"
d["as_of_utc"] = sys.argv[1]
d["cap_history"].append({
    "cap_gpu_h": 64.096111,
    "source": "coord/coordinator reports/20261220-owner/OWNER_DECISION_B4F_01C_120.md (owner 20 Dec 18:24 CET; "
              "published once 4f4bb5b7d, ledger clarification 451b8f96f; card -75 add. 131): exactly +120 GPU-s "
              "once, to section 4F engineering, for the single fresh in-job attempt proof-01c-t95-injob "
              "(T 95 s, R 120 s, in_job alone, zero retries, before proof-02c-t95-external); the earlier +180 "
              "(B4F-2B-180) kept once; no reservation charges, no other increase; exact seconds govern"})
pi["allowance_gpu_s"] = 63528
pi["allowance_gpu_h"] = round(63528 / 3600, 6)
pi["allowance_history"].append(
    {"gpu_s": 120, "source": "owner B4F-01C-120, 20 Dec 18:24 CET (card -75 add. 131): proof-01c-t95-injob"})
pi["remaining_gpu_s"] = round(63528 - pi["debited_gpu_s"], 3)
pi["planned"].insert(2, {"proof": "short path in_job T95, fresh attempt proof-01c-t95-injob", "R_s": 120})
pi["planned_sum_R_s"] = sum(p["R_s"] for p in pi["planned"])
pi["planned_remaining_R_s"] = {"1c": 120, "2c": 120, "3b-6b": 1780, "long pair": 61208, "sum": 63228}
pi["headroom_at_R_s"] = round(pi["remaining_gpu_s"] - pi["planned_remaining_R_s"]["sum"], 3)
pi["rule"] = (pi["rule"].replace("64.062778", "64.096111")
              + "; proof-01c-t95-injob is the only new in-job attempt (T 95 / R 120, in_job alone, zero retries), "
                "it runs before proof-02c-t95-external, a failure goes back to the owner with no replay, and its "
                "template is rendered on the final guarded launch path only after that code is accepted; no "
                "receipt is requested until every pre-receipt prerequisite and verified exclusive capacity hold")
pi["note_charge_bases"] = ("total section 4F engineering charge 3,233.254 GPU-s = 3,024 spent before the proof "
                           "increment existed + 209.254 against the increment (1b 101.265 + 2b 107.989); increment "
                           "left = 63,528 - 209.254 = 63,318.746 (Coordinator clarification 451b8f96f)")
t["cap_gpu_h"] = 64.096111
t["cap_gpu_s"] = 230626.0 + 120
t["balance_vs_cap_gpu_s"] = round(t["cap_gpu_s"] - t["spent_gpu_s"], 3)
t["balance_vs_cap_gpu_h"] = round(t["balance_vs_cap_gpu_s"] / 3600, 6)

assert pi["remaining_gpu_s"] == 63318.746 and pi["headroom_at_R_s"] == 90.746
assert pi["planned_sum_R_s"] == 63468 and t["cap_gpu_s"] == 230746.0
assert t["balance_vs_cap_gpu_s"] == 227512.746 and t["spent_gpu_s"] == 3233.254
assert round(sum(p["net_debit_s"] for p in d["proof_debits"]), 3) == 209.254
json.dump(d, open(W + "b4f-engineering-ledger.json", "w"), indent=1, ensure_ascii=False)
open(W + "b4f-engineering-ledger.json", "a").write("\n")
print(json.dumps({k: v for k, v in t.items() if k != "proof_increment"}, indent=1))
print(json.dumps({k: pi[k] for k in ("allowance_gpu_s", "debited_gpu_s", "remaining_gpu_s", "planned_sum_R_s",
                                     "planned_remaining_R_s", "headroom_at_R_s")}, indent=1))
