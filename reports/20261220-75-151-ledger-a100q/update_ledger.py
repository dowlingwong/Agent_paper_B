"""compute -75 add. 151 item 1: one ledger line for owner decision B4F-TOPAS-1350-20 (+1,350 GPU-s once for
A100-Q; earmark a100q-01-entry 720 then a100q-02-vacate 720). Asserts the add. 131 starting state (ledger
SHA-256 33972d7b...), so it cannot be applied twice. Usage: python3 -B update_ledger.py AS_OF_UTC"""
import hashlib
import json
import sys

W = "/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/work-rbc-75-add149/"
raw = open(W + "ledger-before.json", "rb").read()
assert hashlib.sha256(raw).hexdigest() == "33972d7b2a03d10d2a6708002267601f14850fdbd29fa574e5da81f55d2e01c1"
d = json.loads(raw)
t = d["totals"]
pi = t["proof_increment"]
# starting state = add. 131 ledger (B4F-01C-120 applied once; nothing since 17:38:01Z)
assert t["cap_gpu_s"] == 230746.0 and t["cap_gpu_h"] == 64.096111
assert t["spent_gpu_s"] == 3233.254 and t["balance_vs_cap_gpu_s"] == 227512.746
assert pi["allowance_gpu_s"] == 63528 and pi["debited_gpu_s"] == 209.254
assert pi["remaining_gpu_s"] == 63318.746 and pi["planned_remaining_R_s"]["sum"] == 63228
assert pi["headroom_at_R_s"] == 90.746
assert [p["proof"] for p in d["proof_debits"]] == [1, "1b", "2b"]
assert round(sum(p["net_debit_s"] for p in d["proof_debits"]), 3) == 209.254
assert not any("B4F-TOPAS-1350-20" in c["source"] for c in d["cap_history"]), "B4F-TOPAS-1350-20 already committed"
assert "a100q" not in t

d["addendum"] = "151 (owner B4F-TOPAS-1350-20 +1,350 GPU-s once for A100-Q; earmark 01-entry 720, 02-vacate 720)"
d["as_of_utc"] = sys.argv[1]
d["cap_history"].append({
    "cap_gpu_h": 64.471111,
    "source": "coord/coordinator reports/20261220-owner/OWNER_DECISION_B4F_TOPAS_1350_20.md and "
              "reports/20261220-allowance/B4F_TOPAS_1350_ALLOWANCE.md (owner 20 Dec 21:59 CET; card -75 add. 151 "
              "item 1): exactly +1,350 GPU-s once, to section 4F engineering, for A100-Q only; earmark "
              "a100q-01-entry 720 then a100q-02-vacate 720 (single-use, stage-ordered); every prior debit, "
              "reservation and protected reserve preserved; exact seconds govern"})
t["cap_gpu_s"] = 230746.0 + 1350
t["cap_gpu_h"] = 64.471111
t["balance_vs_cap_gpu_s"] = round(t["cap_gpu_s"] - t["spent_gpu_s"], 3)
t["balance_vs_cap_gpu_h"] = round(t["balance_vs_cap_gpu_s"] / 3600, 6)
pi["headroom_earmarked_to_a100q_s"] = 90.0
pi["headroom_at_R_free_s"] = round(pi["headroom_at_R_s"] - 90.0, 3)
pi["note_a100q"] = ("B4F-TOPAS-1350-20: 90.000 of the 90.746 proof headroom plus the +1,350 increment form the "
                    "1,440 A100-Q earmark; the proof reserves at R (63,228) are untouched; 0.746 stays free")
t["a100q"] = {
    "source": "owner B4F-TOPAS-1350-20, 20 Dec 21:59 CET (card -75 add. 151 item 1)",
    "increment_gpu_s": 1350.0,
    "free_before_gpu_s": 90.746,
    "free_after_increment_gpu_s": 1440.746,
    "earmarks": [
        {"job": "a100q-01-entry", "reserved_s": 720.0, "status": "earmarked, not dispatched", "order": 1},
        {"job": "a100q-02-vacate", "reserved_s": 720.0, "status": "earmarked, not dispatched; only after "
         "a100q-01-entry passes", "order": 2},
    ],
    "earmark_sum_s": 1440.0,
    "free_after_earmark_gpu_s": 0.746,
    "debited_gpu_s": 0.0,
    "rule": ("each A100-Q job reserves its 720 s worst case atomically before dispatch and debits its actual "
             "RemoteWallClockTime x RequestGPUs once at settlement; the unused part returns to free only after "
             "settlement is reconciled; no double debit, borrowing, retry or release of protected reserves (01c, "
             "02c, 3b-6b, the long pair, the pre-increment quote lines); a failed or STOPped A100-Q job is not "
             "retried under this ID; submission only on Science acceptance of A100-Q plus the technical, PLAN, "
             "unique-identity, isolation, budget and live-capacity checks"),
}

assert t["cap_gpu_s"] == 232096.0 and t["balance_vs_cap_gpu_s"] == 228862.746
assert round(pi["headroom_at_R_s"] + 1350.0, 3) == 1440.746
assert round(1440.746 - t["a100q"]["earmark_sum_s"], 3) == t["a100q"]["free_after_earmark_gpu_s"] == pi["headroom_at_R_free_s"]
json.dump(d, open(W + "b4f-engineering-ledger.json", "w"), indent=1, ensure_ascii=False)
open(W + "b4f-engineering-ledger.json", "a").write("\n")
print(json.dumps({k: v for k, v in t.items() if k not in ("proof_increment", "pre_increment_quote")}, indent=1))
print(hashlib.sha256(open(W + "b4f-engineering-ledger.json", "rb").read()).hexdigest())
