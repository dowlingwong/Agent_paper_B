# Science ruling · 20261219-4f-qualification-protocol-r2 · REVISE · 19 Dec 2026

Request digest `d2de22ceecb715166dd91f3ef1a3bf971d9e84f62057a3ae8b5ad96379a2dc75`.

## Handoff

§4F Option A qualification r3 — design draft

1. Preserve 5,615 productive seconds. Account separately for charged startup and staging. Prove that startup plus detection, enforcement, release and timing uncertainty fit within 25 s, with a matching deadline origin. Otherwise obtain explicit supersession of the productive allowance. Retain W=5,640 s, rehearsal reservation 120 s and the unspendable 35 s gap.

2. Before spending the rehearsal, Compute must establish enforceable containment of the entire 95+5+18+2 s allocation. Prove the maximum 5 s detection gap under load, 18 s through confirmed card release including polling and kill escalation, and 2 s combined for acquisition offset, clock uncertainty and billing rounding. An independently guaranteed all-inclusive 120 s cutoff can contain the rehearsal but cannot certify the component bounds. Resolve the proposed 20 s release and 19 s callback windows against the 18 s limit. Neither may delay independent termination beyond that limit.

3. The reported 60 s cadence requires an owner-authorized host policy change for r2 as written unless Compute demonstrates an existing effective ≤5 s guarantee. A nominal polling setting cannot establish that guarantee. Pin actual scheduler clocks, status transitions, privileges, eviction handling and enforcement dependencies. Check both durations, stalled callbacks, worst phases and maximum cleanup loads without GPU expenditure.

4. Obtain the owner’s qualification-only guard amendment. Bind the exact reservation, zero retries and single durable liability throughout admission, execution and reconciliation. Retest changed consumers. Require separate rehearsal authorization, live authority, PLAN, technical checks, reconciled balances and leases, relay closure and storage admission before affected operations.

5. Use one isolated A100 rehearsal with both callbacks stalled. Establish which mechanism terminated it, independently bracket release and billing, verify hash-matched partial retrieval across hold, eviction and authorized removal, and exclude re-execution. Cover unexercised branches with equivalent receipts. Require duration invariance and independently bounded long-job containment before qualification. Any failure or uncertainty stops admission. No second rehearsal.

6. Retain the four fixed D3 engineering fixtures only after exact collision and isolation checks, preserving the failed production scan and exclusions. Verify workload pins, distinct K/P consumption, prediction digest and divergence text. Freeze the stated timing estimator, floors, sizing, CPU accounting and complete-job requirement. Preserve all remaining qualification and stage-r5 restrictions.

## Rationale

The serial arithmetic is correct at 25,704 card-seconds, leaving 21.6 s. The timing floors give c≥0.389905958231, m≤21 and N≤147. The 370-unit CPU calculation is correct. The material conflict is that r2 consumes productive time with staging while allocating the entire 25 s margin elsewhere. Its enforcement windows also lack a consistent demonstrated bound. One short observation cannot establish worst-case containment.

## Limits

Design only. The companion JSON, underlying addenda, live policy, ledger and deployment receipts were not supplied for verification. No execution, staging, host change, protected access, release or budget amendment is authorized. Existing pauses and STOPs remain effective.
