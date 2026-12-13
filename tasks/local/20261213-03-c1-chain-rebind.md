# local/20261213-03 — P1 independent C1 path: dependency comparison and chain rebind (remedy A), label-free

Planning revision d24a0159efe51d4ca382e2299a9fb592050d93fa, runbook §2 "Independent C1 path"; review 796e62ca (C1 remedy A); your report
baa24aa6 (full C1 binding STOP: c1_rates dependencies ≠ signed chain receipt; sweep-2 builder bytes). Independent of the gate.
1. On a side branch compare the pinned trees (chain checkout 3c5d3597 / c1-chain-checkout-20261210 vs current main 70ba7fce) and list every
   changed dependency of r1/c3/c1_rates.py (sha256 b74551a4…) with its effect.
2. Draft the rebind and the decision row text R1-C1-CHAIN-REBIND (unsigned, approved: false) with options and a recommendation.
3. Repeat the label-free provenance checks (576 campaigns) on the proposed pin; no rate computation, no test value.
Keep both sweep denominators, missing flags and coverage checks in the plan for the later authorized rate analysis.
Done when: branch, draft row, label-free check receipt, worker review accepted, report. The author decides the row; nothing runs before it.
