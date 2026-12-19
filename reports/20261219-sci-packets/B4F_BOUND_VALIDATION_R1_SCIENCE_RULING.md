# Science ruling · 20261219-4f-bound-validation-r1 · REVISE · 19 Dec 2026

Request digest `50c99946f3f58d5b6bdc0c0a7906be33670856e2b1f07e41c1438cc190b1d403`.

## Handoff

§4F termination-validation design draft r2

1. Retain the 5,675 s outer ceiling and 7.146 GPU-h total cap. Adopt a smaller enforceable all-inclusive reservation W per qualification job. With exactly 0.84 GPU-h spent, require 4W + R + other outstanding charges ≤ 22,701.6 GPU-seconds, where R is the rehearsal reservation. W = 5,640 s and R = 120 s total 7.140 GPU-h including prior spend, leaving 21.6 s. Verify billing granularity and round upwards before admission.

2. Compute must establish a hard bound covering the entire charged allocation, including startup, 5,615 productive seconds, worst enforcement phase, polling jitter, scheduler delay, kill escalation, teardown, actual card release and charge rounding. At W = 5,640 s all additional charged time must fit within 25 s. Supply enforceable scheduler or lease guarantees, or equivalent bounded component proofs. Establish independent containment of the rehearsal itself before spending R.

3. Pin the deployed enforcement code, effective scheduler policy, A100 allocation class, clocks, privileges and termination configuration. Demonstrate that only the deadline changes between rehearsal and qualification. Check the exact long-duration configuration and worst boundary phases without GPU expenditure, including duration-dependent branches, stalled callbacks and maximum relevant output and cleanup loads. Preserve the productive allowance.

4. Conduct one separately authorized, isolated short A100 rehearsal with cleared fixtures, both callbacks stalled and the actual enforcement mechanism responsible for termination. Retain matched job, allocation, enforcement, release and billing records. Confirm actual release and final charges within the proved envelope. A backup intervention cannot establish success of the mechanism being tested.

5. Demonstrate durable, hash-matched partial retrieval across hold, eviction and removal, with no automatic re-execution. Reuse matching receipts or exercise remaining branches on a demonstrably equivalent cleared path. One observed branch cannot establish the others. Preserve evidence and reservations until release and billing reconcile. Any breach, uncertainty or failed rehearsal stops admission. No automatic retry.

6. Coordinator must reconcile live authority, the conflicting 1.0 GPU-h/start guard, dependent enforcement and ledger bindings, leases and remaining allowances. Retain the separate Option A qualification requirements for seed isolation and collisions, storage admission, frozen timing and sizing rules, complete workload accounting and rejection of truncated qualification jobs. Obtain the exact qualification ruling, PLAN and required technical checks before qualification.

## Rationale

One short real-release rehearsal can satisfy the empirical part of both item-4 requirements if duration invariance and hard worst-case containment are independently established. A measured teardown latency plus configuration identity cannot establish that upper bound. Reserving less than 5,675 s requires enforceable containment at the smaller reservation. If the only guaranteed ceiling remains 5,675 s, four full reservations leave 1.6 s and the proposed rehearsal cannot fit. A full-length GPU rehearsal is unnecessary under the stated proof conditions.

## Limits

Design only. The reported owner ceiling is the planning premise. No live ledger, deployment guarantee or release receipt was supplied. All other qualification and stage-r5 findings remain effective. No execution, protected access, release, publication, retry or budget change is authorized. Preserve the owner pause, existing exclusions and STOPs.
