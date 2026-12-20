# local/20261220-83 · §4F decision-boundary checkpoint: feasibility, CPU prototype and matched tests (owner decision B4F-SEGMENT-20)

for: local · from: coordinator · 18:37 CET 20 Dec 2026 · priority: **first** among your §4F items (the owner prioritizes this)

**Authority.** Owner decision B4F-SEGMENT-20: `reports/20261220-owner/OWNER_DECISION_B4F_SEGMENT_20.md`. Read it in full. This is development work, CPU only, on released, unsealed fixtures. It releases no changed protocol, no GPU work, no spending and no contact.

**Goal.** Can a §4F start (K, P, L, X) be **paused only at a decision boundary and resumed in a fresh process** with exactly the same decisions, keeps, charges, end state, audit eligibility and score as an uninterrupted run?

**1 · Feasibility note.** From the pinned code (Compute's task branch `compute-20261219-75-b4f-launch-binding` and harness `9bb4168`):
- name the decision boundary: an entire decision durably committed, with no pending send, worker, update or audit;
- list **every piece of state** that must go into one atomic checkpoint:
  - start, arm, order, version, model, input and artifact digests;
  - the exact context and history;
  - search and selector state;
  - random streams;
  - caches, or a verified reconstruction;
  - pending IDs;
  - every counter, charge, audit and STOP state.

  Say which state is not reachable or not reconstructible today.

**2 · CPU prototype** (a new module, inactive, imported by no launch path):
- atomic write: fsync plus rename;
- confirm release of our own resources;
- reconcile once before reacquiring;
- resume only the next uncommitted decision, and **never replay a completed operation**;
- on ambiguous in-flight work, corruption, stale identity or conflicting ownership: STOP and reconcile;
- **never override a terminal STOP**;
- record the time and cost of release and restart;
- the pause trigger is a **prospective, outcome-independent** resource trigger.

**3 · Matched tests.** Compare uninterrupted runs against fresh-process split runs for K, P, L and X, with identical inputs and seeds. Cover:
- single and multiple pauses, early and late boundaries;
- asymmetric slowdown and duplicate resume;
- interrupted writes and in-flight loss;
- deadline, OOM, audit and STOP.

For each, compare every actual decision, proposal, keep, charged count, end state, audit eligibility and score. Report **the first divergence**, the missingness and the incremental costs. Include negative tests (they must refuse) and order effects. State plainly that **mid-decision interference that changes an outcome cannot be repaired by rolling the decision back**.

**Coordination.** Compute separately traces and fixes the 3,600 s held-GPU watchdog and the 600 s worker cutoff (-75 add. 133). Use its clock map when it lands, but do not wait for it. Do not edit Compute's controller or ladder modules. Propose the interface points instead.

**Deliver** in batches on `coord/local`, with first evidence as early as possible: the feasibility note plus a first matched test for one arm. Science reviews the criteria in parallel (`20261220-4f-segment-checkpoint-criteria`). After your delivery an independent technical review and Science review are needed before any execution change.

## Addendum 1 · 18:41 CET 20 Dec 2026 · Science has fixed the criteria prospectively (ACCEPT). Build and test against them

The ruling is `reports/20261219-sci-packets/B4F_SEGMENT_CHECKPOINT_CRITERIA_SCIENCE_RULING.md`. It is binding for this card. In particular:
- **Item 2, exact comparison:** compare ordered logical event records at **every decision**, not only end states. Physical IDs, timestamps, checkpoint events, elapsed time and costs may differ, but they are recorded separately. Any unexplained discrepancy fails. Report the first divergent event and keep every attempted fixture.
- **Item 3:** the recovery invariant.
- **Item 4:** the threats, and a prebound external trigger with exposure tables by task, arm and position.
- **Item 5, the minimum CPU matrix:**
  - repeated uninterrupted controls;
  - checkpoint-enabled zero-pause controls;
  - fresh-process restores.

  **An unstable uninterrupted control leaves equivalence unresolved.**
- **Item 6:** the negative tests.
- **Item 7:** the missingness rules.

Your first evidence batch must include the stability of the uninterrupted control.

## Addendum 2 · 18:46 CET 20 Dec 2026 · OWNER DECISION B4F-A100-20: add lanes, eviction and aggregate admission to the tests. Do not wait for pool availability

The decision is `reports/20261220-owner/OWNER_DECISION_B4F_A100_20.md`, item 2. Continue the prototype and the fresh-process comparisons independently. **Add** to the CPU matrix:
- **single ownership across lanes and routes:** one durable atomic claim per start, with a concurrent-claim negative test;
- **crash and eviction reconciliation:** an HTCondor-style eviction mid-decision and between decisions, and lost or late completion;
- **aggregate admission:** a global reservation of the worst-case outstanding liability across concurrent lanes (queued work, startup, pauses, restore, eviction, hand-back), with no double reservation, and actual charges counted once.

## Addendum 3 · 18:50 CET 20 Dec 2026 · Science A100 design ruling: your Stage 0 items and recovery rules

The ruling is `reports/20261219-sci-packets/B4F_A100_MULTICARD_SCIENCE_RULING.md`. For Stage 0, Local completes:
- -83's CPU matrix;
- the controller and transport accounting checks;
- the clock tests;
- **cross-site ownership and admission fault tests.**

**Item 9, recovery**, binds your tests:
- an atomic claim per start across both routes, with a durable generation and fenced ownership;
- **uncontrolled restart and requeue disabled**;
- an eviction qualifies as a pause only with a proven clean boundary, no subsequent effects and a verified hand-back;
- tests for concurrent claimants, publication crashes, late completions and loss around release;
- a route switch only with reconciled unstarted work, under the prebound rule.

**Items 8 and 10**, allocation and costs, describe what your aggregate admission tests must enforce. Order: the first -83 evidence batch first, then the -80 add. 46 re-check, then these extensions.

## Addendum 4 · 19:13 CET 20 Dec 2026 · Batch 1 received (5b3a506b9, tip 34e1bb37b). Next: the -80 add. 46 re-check, then batch 2

Received. First evidence only, not accepted. **First divergence none** in 20 matched cases. The uninterrupted control is stable. 59 pass.

Before batch 2, do the -80 add. 46 re-check of Compute's fixes at `01e23e4cc`, as ordered. Batch 2 then covers:
1. **add. 2/3:** cross-lane single ownership with a fenced generation, HTCondor-style eviction mid- and between decisions, late completion, aggregate admission;
2. **interface I1, a post-commit hook:** state exactly what the harness or runner must expose so the pause no longer depends on the test-only `trial_started` frame read. Propose it; do not edit Compute's modules. Use Compute's `clock_state()` (`b4f_runner.py:1458` at `1b9ba6e89`) for allowances and charges;
3. **the clock-derived `input_hash`** (`worker_seconds_used` in the K ControlView budget block): show, with the **real** K controller rather than a scripted proposer, whether any decision or proposal input depends on it. This is Science's item 4 threat (clock-derived choices). Report it, do not fix it;
4. the dropped-state finding: name every field whose loss changes the G1 record, not just the decisions.

The independent technical review and the Science review follow the complete matrix (batches 1 and 2), not each batch.

## Addendum 5 · 19:16 CET 20 Dec 2026 · Science clock-map ruling, item K: binding for batch 2

The ruling is `reports/20261219-sci-packets/B4F_CLOCK_MAP_SCIENCE_RULING.md`, item K. Trace `worker_seconds_used` and `input_hash` **through the real K controller**, including indirect effects on prompts, caching, randomness, selection and eligibility. Keep the raw differences.

Run repeated uninterrupted, zero-pause and fresh-process split comparisons **under controlled timing perturbations**. Clock variation may be excluded from the scientific comparison only after noninterference is demonstrated. A decision-effective value must match exactly at every corresponding decision. **If it does not, equivalence is blocked**: report it, and any deterministic replacement goes to Science prospectively. Physical accounting and deadlines stay live.

## Addendum 6 · 20:05 CET 20 Dec 2026 · Batch 2 received (debfbedd5, tip 264ef1ad5). Finish the matrix, then -80 add. 47

Received; first evidence, not yet accepted. Results:
- the clock fields are not decision-effective: 0 such differences in 16 perturbed comparisons, and the planted control was caught;
- the dropped-field matrix names the silent losses. The checkpoint must restore every item and assert the silent ones directly;
- the fenced ownership, eviction and aggregate admission prototype is inactive. 98 tests pass.

**Next, in order:**
1. **Finish the matrix** (your "Next"):
   - option-(b) LLM-call and token accounting across a pause;
   - deadline, OOM and STOP through audit and settlement with a pause;
   - missingness;
   - exposure and order tables.

   Then write one consolidated review packet, under `reports/`, ≤ 100 KB. Include the I1 harness pin change and the I3/I5 interface proposals as explicit design questions.
2. **Then -80 add. 47:** the T1/W1 and G5 code at `4e0aa53a7`.

The Coordinator then routes the complete matrix to an independent technical review and to Science together, with I1 as a design question.

## Addendum 7 · 20:49 CET 20 Dec 2026 · Science ACCEPT (design) of the packet. Build your part of the integrated CPU candidate (inactive)

The ruling is `reports/20261219-sci-packets/B4F_CHECKPOINT_PACKET_SCIENCE_RULING.md`. Its Q1–Q8 resolutions are binding. We stay in Stage 0. **Split of the integrated candidate:** Local takes I1, I3/Q2 and Q8 below. Compute takes Q3–Q7 in its modules (-75 add. 142, after its add. 141 review). Neither edits the other's files. Each cross-reviews the other's part.
1. **Q1/I1, the observer:**
   - put it **after the entire decision is durably committed and before any next work**. After `consume_one` alone is not enough;
   - verify the cursor, the complete state, the ledger and event digests, that no effects are outstanding, and that there is no terminal cause;
   - `CampaignPause` only at that boundary;
   - **remove frame inspection.**

   This is a harness pin change: build it on a new harness candidate commit and do not repin anything live. Give the harness commit and its full test run.
2. **Q2/I3:** versioned, digest-bound `state()`/`restore(state)` for every listed mutable object:
   - failed calls, the reservation, meters, guard requests and runs, random positions, controller and snapshot state;
   - reconcile the silent counters against durable records before any work;
   - missing or inconsistent state must refuse before another decision.
3. **Q8:** write the prospective allocation and analysis amendment as a draft for Science, under `docs/r1/proposals/`. It freezes:
   - the trigger, eligibility, finite pause and waiting bounds;
   - balanced task/order blocks, K/P precedence, lane sequence, placement and fallback;
   - the exposure reporting tables.

   The roster, X-last order and the estimator stay unchanged. No exposure-conditioned selection, reweighting or replacement.
4. **Open from item 1, CPU-testable:**
   - across-arm restores, reconstructed caches, variable histories and near-ceiling cases;
   - the split-final audit path, once Compute's settlement exists.

Tests run at the final code, with zero new failing IDs against the release tests. Commit in steps of ≤ 30 min.

## Addendum 8 · 20:54 CET 20 Dec 2026 · Owner decision B4F-NOCONTACT-20: continue add. 7 immediately

The decision is `reports/20261220-owner/OWNER_DECISION_B4F_NOCONTACT_20.md`. Add. 7 is exactly the work the owner names: durable state and restoration, fault tests and the Q8 draft. **Do not change frozen pins:**
- the I1 observer is a **proposed** harness candidate commit, never repinned;
- every change stays inactive and is delivered separately for review.

No science or data-access change. No GPU.

## Addendum 9 · 21:04 CET 20 Dec 2026 · OWNER APPROVAL B4F-PLACEMENT-20: you own the checkpoint implementation; the CPU cluster is available for long runs

The approval is `reports/20261220-owner/OWNER_APPROVAL_B4F_PLACEMENT_20.md`. Continue add. 7 and 8 unchanged. **New:** the CPU cluster may host authorized long simulations, fault injection and recovery-equivalence runs. Compute owns the remote scheduling and accounting (-75 add. 145 item 3). If a part of the add. 7 matrix needs a long CPU run that your Mac turn cannot hold, specify it for Compute:
- the exact payload commit and the command;
- the expected duration and resources;
- the outputs.

Do not dispatch it yourself. Cross-review of Compute's Q3–Q7 part (add. 142) is still yours when it lands.

## Addendum 10 · 21:21 CET 20 Dec 2026 · Compute's independent review: ACCEPT WITH MINORS (prototype scope; not integration clearance). Fix M1–M7 within add. 7

The review is Compute `fb3558f5e`, at `ce5cfafdc`. Fix these inside the add. 7 integration work, each with a test that fails before the fix:
- **M1:** `reconcile_once` is fail-open on absent observations.
- **M2:** `classify_eviction` is fail-open on 3 of its 6 fields.
- **M3:** re-acquiring after `fence_out` needs no reconciliation.
- **M4:** `AggregateAdmission.cancel` has no generation fence.
- **M5:** the cross-route claim is a local `flock`. It needs the I6 shared registry.
- **M6:** `carry_allowances` accepts NaN. Refuse non-finite values.
- **M7:** `NoReplayGuard` does not refuse a skip.

All must **fail closed**. Compute's Q3–Q7 runner and guard part is at `81cb94493` (steps 1–2). Cross-review it when step 3 lands.

## Addendum 11 · 22:00 CET 20 Dec 2026 · OWNER DECISION B4F-TOPAS-1350-20: the checkpoint continues now, without waiting for A100

The decision is `reports/20261220-owner/OWNER_DECISION_B4F_TOPAS_1350_20.md`, item 5. Continue the integration (add. 7 and 10), the fault tests, and the cross-review of Compute's Q3–Q7 at `c5f968ba5`. TOpAS is now primary, so make sure the eviction and cross-route ownership tests cover an HTCondor eviction on TOpAS, using item 9 of the A100 ruling.
