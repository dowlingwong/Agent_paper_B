# Science ruling · 20261220-4f-isolation-reassessment · REVISE · 20 Dec 2026

The independent reassessment under owner directive B4F-ISOLATION-REVIEW-20. Request digest `ca16ac8ded10945f0ee02e7e3fae6b30f160f30d227f5c20b141d1f7c90ecf87`. Separate verdicts:
- **W2:** REVISE. Both long proofs stay binding.
- **W1:** ACCEPT the concept conditionally; REVISE the table.
- **W3:** ACCEPT classification by endpoint; REVISE the unsplit arrangements.
- **Production:** REVISE. Controlled sharing is viable in prospect under tests.
- **TASL-7:** REJECT as a demonstrated replacement host; it stays a conditional engineering candidate.

The owner's TASL-7 facts (`reports/20261220-isolation/TASL7_READONLY_FACTS_20261220.md`) were filed after submission. Science's TASL-7 memory analysis uses the same figures (24,576 nominal against 24,564 MiB observed).

## Handoff

Science draft · 20261220-4f-isolation-reassessment · B4F-ISOLATION-REVIEW-20

W2 — REVISE. Priority recommendation is to separate duration-dependent watchdog behaviour from GPU-specific containment. The proposed substitution is scientifically defensible in principle. The supplied evidence does not establish that separation. Both existing long proofs remain binding.

Minimum evidence and acceptance tests

1. Run each watchdog design for the full real elapsed duration on CPU under its own failure condition, with the other path inert. Match the deployed clock sources, scheduler, services, privileges, delegation, controller-loss behaviour and monitoring load. Exercise workload failure, controller loss, re-sessioned descendants and deadline races. Independently record monotonic elapsed time, UTC drift, wake-up error and signal delivery against frozen tolerances. Accelerated clocks cannot establish long-duration liveness.
2. Establish continuous lease identity, renewal, exclusion and eviction behaviour through settlement. Require matching scheduler and lease records or an independently verified policy and implementation showing that GPU allocation introduces no additional expiry, preemption, renewal or age-dependent branch. Test denied renewal, early eviction and stale ownership. Each must fail closed. Administrative exclusion alone cannot prove lease survival.
3. Use the actual target GPU for both independent termination paths. Require the live CUDA holder and busy evidence at F−5, TERM at F, empty process tree by F+5, whole-card drain by F+15, independently attributed release by F+18, durable settlement by F+21 and post-release idle. Verify descendants, contexts, allocations and leases. Observers must survive without helping either watchdog. Reuse matching W1 proofs if they exercise these exact dependencies.
4. Verify billing across renewal and time boundaries, teardown and failed settlement. Reconcile independent release evidence, telemetry, reservation liability and exactly-once charges. CPU fixtures can test arithmetic and recovery. Actual site billing semantics require independent records.

Residual duration — A lease expiring after several hours, an aged CUDA context resisting cleanup or controller loss interrupting renewal could escape every proposed short test. Zero additional long GPU proofs is defensible only after demonstrating duration independence of all GPU-specific paths or supplying equivalent existing evidence. One full GPU duration could suffice prospectively if the sole remaining uncertainty is common to both paths and their terminal behaviour is independently shown age-invariant. Path-specific lifetime uncertainty requires both. The current record leaves both unresolved.

Cost — Per path T=30,579, F=t0+30,583 and R=30,604 s. Two CPU proofs require 61,208 aggregate elapsed seconds, potentially 30,604 elapsed in independent parallel environments, with zero GPU cost only if no card is held or reserved. The current GPU pair requires 61,208 GPU-s of R allowance and at least 17 h 00 m 08 s of serial reservation capacity before overhead. Conditional alternatives require 30,604 or zero additional long-proof GPU-s, plus any unmatched short tests.

W1 — ACCEPT the compression concept conditionally. REVISE the reservation table before use.

Preserve 01c → 02c → 3b → 4b → 5b → 6b. Keep the independent administrative exclusion effective through written hand-back. Between proofs require durable PASS, attributed release, idle verification, completed settlement, ledger reconciliation and fresh admission with the next unique identity. Recheck the bound Ada index 5, UUID, PCI and device mapping, privileges, exclusion and remaining time. Preserve required contact spacing and per-proof checks. Test automation with delayed settlement, duplicate receipts, stale leases, monitoring gaps, foreign occupancy and insufficient remaining time. Every such unresolved condition must prevent the next receipt. Preserve zero retries and existing failure escalation.

Cost — Two each at T/R=95/120, 339/364 and 501/526 give 1,870 s useful duration, 1,894 s through scheduled TERM, 2,002 s through release deadlines and 2,020 GPU-s of R allowance. Actual minimum billed hold is unverified. Guaranteed reservation capacity is 2,020 s plus bounded entry, inter-proof and final hand-back overhead outside R. A single hour works only if that overhead fits 1,580 s and all spacing requirements permit it. Two hours allow 5,180 s. Neither window is established by the current records.

W3 — ACCEPT classification by endpoint. REVISE the current unsplit arrangements.

• Calibration for runtime, pricing, coverage or sample size requires exclusive target-host measurements.
• Qualification retains exclusivity for completion deadlines, matched means and component ×1.25 gates. Separately scored functional conformance, request validation and deterministic scoring checks are candidates for sharing after equivalence testing.
• Rehearsal requires exclusivity wherever it establishes deployed timing, containment or capacity. Separately bounded functional replay can qualify for sharing. It cannot certify live timing gates.

Compute should identify every elapsed-time input to each pass criterion and demonstrate unchanged functional outcomes under admitted contention. Preserve exclusive-mode invalidation. Exclude contaminated or uncertain timing intervals symmetrically from performance comparisons. W3 held allowances and reservation durations are absent, so no numerical saving can be certified.

Production — REVISE. Controlled sharing is a viable prospective design for fixed-opportunity scientific endpoints, conditional on the following tests.

1. Freeze the four-arm opportunity rule, attempted and answered denominators, retry and truncation dispositions, prediction binding and balanced roster before exposure. Retain the 80-call, 1,024-token, joint-context, 20-worker and audit limits. Verify actual prompt admission and failed-send accounting. Preserve the 600-second worker cutoff and charged limit_hit disposition.
2. Compare integrated uninterrupted, zero-pause and fresh-process split runs at baseline, ×1.25, ×1.5 and ×3, including asymmetric delays and boundary races. Trace K's worker_seconds_used and input_hash through prompts, caching, randomness and selection. Require identical decision-effective inputs, opportunities, keeps, endings, audit eligibility and scores throughout the admitted envelope. Exercise stalls, OOM, sidecar fallback, interference, monitor loss and controller failure. Scripted replies alone cannot establish equivalence.
3. Carry original deadlines and cumulative physical charges across segments. Unheld waiting consumes slack. Bound acquisition, startup, unanswered requests, audit, interruption and settlement. Preserve B=F−60−S−δ, search completion by B−A and F+21 within R. Verify the corrected full-δ release at F and the surviving controller, durable guards and authenticated finalization.
4. Require authorized sharing, measured headroom, continuous attribution, frozen yield thresholds and owned-only cleanup. Never interfere with foreign work. Uncertain ownership blocks release. Preserve isolated charged failures, sidecar missingness rules, paired omissions, primary suppression for any missing K or P, one all-missing record per cut start, invalidation through clean reset and first-invalid-span STOP. No replacement. Symmetric omissions alone cannot eliminate outcome-dependent selection.

Cost — The 3,600-second watchdog remains incompatible with the proposed ladder. Modelled four-arm search needs 23,376.652 s at ×1 and 35,064.978 s at ×1.5. The larger 29,897-second window already falls short by 5,167.978 s at ×1.5 before uncovered work. The proposed 28,149 and 34,264 GPU-s admission reserves remain conditional. Actual held time and reservation windows require verified end-to-end bounds. Sharing can reduce exclusive demand while retaining substantial charged GPU exposure.

TASL-7 — REJECT as a demonstrated replacement host. Retain as a conditional engineering candidate.

The A100 co-resident peak of 30,709 MiB exceeds even a nominal 24,576 MiB by 6,133 MiB. The proposer alone leaves only 2,993 MiB nominal headroom. The sidecar alone used 9,119 MiB. Actual RTX 4090 fit, runtime and interference remain unverified. Splitting services, changing precision or offloading would require prospective assessment.

Portable evidence includes matching control logic, accounting arithmetic, fault fixtures and decision invariance tests with verified dependencies. TASL-7 GPU observations cannot certify Ada/A100 lease policy, delegation, CUDA cleanup, deadlines, memory fit, numerical equivalence, throughput, release or billing. Require target-specific checks. Exclusivity requires independently enforceable reservation, stable device identity, denial of existing and new competing access, continuous occupancy evidence, workload-conflict clearance including §4A, and restoration through hand-back. Owner-reported exclusivity alone is insufficient. A replicated six-proof ladder would carry the same 2,020 GPU-s allowance before overhead and would not automatically discharge target-host obligations.

## Rationale

The one-to-two-hour exclusive target is plausible for W1 alone. It remains unestablished overall. Even one residual long GPU proof brings W1 plus W2 to 32,624 GPU-s before overhead. Both bring it to 63,228 GPU-s. The reported 63,198.746 balance is 29.254 GPU-s short, while another supplied calculation gives 60,294.746. Coordinator must reconcile the conflicting balances, any additional allowance, pending charges and reservation billing. The earlier full-window deficit of 33,401.254 GPU-s also requires repricing for any compressed proposal. Compute owns the duration-dependency and equivalence demonstrations, Local the deployed isolation and release checks, and Coordinator the authority, scheduling and cost reconciliation. Reassess only the changed bindings and outstanding guarantees.

## Limits

Design assessment only, confined to the six supplied documents at e8a826366ea8b5208d41a9eda324a15655b43c7d. No independent deployment, ledger, administrator, host-inventory or integrated-test verification. Preserve the owner pause, Route B pending amendment, Ada 1b PASS, consumed 2b FAIL/STOP, 01c-before-02c, existing single-use authorities and holds, zero retries, §4A protection and the 24 December checkpoint. No protocol change, migration, contact, polling, probe, submission, execution, spending, protected access or release authorized.
