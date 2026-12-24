# E4: ruling on the shared card and on a final receipt that a kill kept out of the ledgers

**ACCEPT**, case `quality-e4-admission-r2`, request `5a1f881d508ec9c3263ed7971c7bdccb0112dbf03ceb019932a0dc719e1060b9`, 24 December 2026. The question stands below the ruling.

## Handoff

Design ruling for quality-e4-admission-r2 only.

1. Accept card sharing under R1-CARD-SHARE. Require the leased UUID and at least 4 GiB free at admission. Record foreign process counts and memory at each runner start and end. Leave those processes untouched. Verify that E4 remains within its 2 GiB ceiling. For continuation, establish that the previous E4 runner has ended and released the GPU. Retry an unclear driver query for at most 60 seconds, then fail closed. Preserve cumulative charges, gates and STOPs. Contention confers no replay entitlement.

2. Use this precise recovery rule. Before classification or continuation, reconcile only the last active root and attempt in the run ledger. Require a demonstrably durable final receipt, the appropriate preceding phase, matching run, claim, slot, attempt, seeds, path, checkpoint and charges, and verified ledger chains agreeing through that phase. Permit exactly two gaps. Both receipt entries are absent, or the root ledger alone contains the matching receipt entry. Append only missing entries in root-then-run order, sync and read back, idempotently. Never reconstruct a receipt or repair an exposure discrepancy. Preserve sealing and unchanged verification at use. A valid EMPTY receipt closes the root permanently.

Otherwise apply §8 unchanged. Uncertain exposure precludes replay. Only proven pre-exposure interruption permits the single prescribed restart with identical identity, seeds, orders and recorded states, reconciled charges and preserved attempts. Keep prepared H2 roots prepared. Apply uniformly across sets and arms.

Local should cover both append gaps, interrupted reconciliation and conflicting receipts in the existing §9 synthetic kill checks for completed and EMPTY roots. Coordinator retains technical acceptance. No further Science readiness review.

## Limits

This accepts the two textual clarifications only. The supplied copy is pinned at 5c7e370c while the earlier ruling identifies d3b44861. Their byte equivalence and the separate admission-r1 ruling are unverified here. The original accepted bindings remain controlling. An allocator limit alone does not establish total GPU memory compliance. No execution, admission, protected read or release is authorized by this case. The owner pause remains in force.

## Rationale

The independent unit is the root. Both predictions concern positive paired loss savings, immediate minus terminal choice at epoch 10 across 192 H2 roots and prefix-tuned static minus Kev at epoch 12 across 128 H1 roots. Prefix structure could explain an apparent adaptive advantage. Gains over the existing prefix-only control would weaken that explanation. A sensitivity upper bound below zero would reverse the respective prediction.

The pilot's exclusive-card admission condition was not incorporated into E4's enumerated limits. Sharing is consistent with the quoted author rule. Contention can still cause differential incompleteness, so fixed accounting and missingness rules matter. Discarding a durable completion or replaying a finalized prefix failure conflicts with r3 and §8. The proposed fallback also cannot override the proof of nonexposure when a ledger is unreadable. The decisive engineering control is identical classification and attempt counts across the two receipt-append crash windows.

The principal scientific limitation remains rare-failure precision. Even zero observed differential failures leave sensitivity allowances of 0.5217 and 0.7775. Retain the existing sensitivity-only conclusions and restrict interpretation to these frozen policies on fresh roots using the same images. Passing recovery tests establishes no policy benefit.

---

# E4: two further points of form before admission

Case `quality-e4-stage-r3` is accepted, the first two points of form were ruled on in `quality-e4-admission-r1`. No E4 epoch has run, no lease exists, no digest is published. An independent reading of the code brought up two situations that the request does not settle in so many words. Nothing else changes: no sample size, seed, threshold, cap, order, seal or stop.

## Point 1. A process of another user on the same card

**What the texts say**
- E4 request, section 7: "Host TASL-7, one RTX 4090, one lease, one visible device that matches the lease. The pilot limits stay: 4 locked CPUs, 8 GiB host RAM, 2 GiB GPU memory, single-threaded BLAS and zero paid calls." It names no rule on processes of others.
- E4 request, section 8, proof of no exposure, point 1: "the runner process has ended and no longer holds the GPU".
- Pilot request, item 3: "Admission needs exactly the leased UUID, no foreign processes and ≥ 21,000 MiB free".
- PLAN row R1-CARD-SHARE (author, 26 November 2026): "A job may run on a card that another process is using." A job is placed on any card that has the free memory it needs. Speed is not a result. An attempt lost because of the card is an infrastructure failure. Every job record names number and memory of the other processes at start and end. "New launchers … check free memory, not an empty card."

**The fact.** TASL-7 is used by others. On 24 December 2026 one process of another user held 1,188 MiB of 24,564 MiB at 0 % load.

**Proposal**
1. R1-CARD-SHARE governs E4. Admission needs the leased UUID and at least 4 GiB free on the card (the ceiling of the runner is 2 GiB, the measured peak of the pilot 706 MiB). A process of others is no refusal.
2. After an interruption the wrapper and the runner ask only whether the earlier runner of E4 has ended and has let go of the card. A process of others neither blocks the mandatory continuation nor counts against the proof of no exposure. An unclear answer of the driver is asked again for at most 60 seconds and then counts as "not free", as before.
3. The records name number and memory of the other processes at the start and at the end of every start of the runner. No process of others is touched.
4. The 2 GiB ceiling is enforced in the runner by the allocator limit.
5. The clock runs on. If others slow the card down, the existing rules on time and charges decide; no cap is raised and no root is repeated.

**Why it cannot bias a contrast.** The arms of a root run on the same card in the same process, seeds and orders are fixed, and the reported values are losses and accuracies, not times. The restoration gate and the comparison of state fingerprints stop the stage if a state differs.

## Point 2. A kill between the synced final receipt and its ledger entries

**What the request says (section 8).** "The runner writes the final receipt as the last act of a root, after every trace of every required arm has been synced and read back. It is synced and then entered in both ledgers." "An exposed root without a valid receipt … is missing." Test table, `kill_at_prefix_failure`: "before the final record the root restarts once; after it the root is empty and is not restarted".

**The gap.** The receipt file is written in one atomic step and synced. Then follow two short appends, first to the ledger of the root, then to the ledger of the run. A kill between these steps leaves a valid, synced receipt that one or both ledgers do not name. In the present code
- a finished root is then called missing, although its receipt is valid;
- a root with a prefix failure is run a second time, although its final record exists.

**Proposal.** At the next start, before any status is computed, the runner looks only at the last root in the ledger of the run. If its last phase is "all records written" or "empty", its receipt file exists complete under its final name, and the ledger of the root agrees with that of the run up to this entry, the runner appends the missing entries with the digest of the file. The unchanged check `verify_complete_root` then decides whether the root is complete, empty or missing. Nothing is trained, opened or decided, and no outcome is read. In every other state, including a receipt that exists only as a partial file or a ledger of the root that cannot be read, the rules stay as they are: a finished root without a receipt is missing, and a prefix failure without its final record restarts once.

## What is asked

For each point: accept the proposal, or state the exact rule to use instead. The accepted stage is not reopened.
