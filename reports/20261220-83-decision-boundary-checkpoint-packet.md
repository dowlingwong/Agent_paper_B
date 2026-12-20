# local/20261220-83 · §4F decision-boundary checkpoint · consolidated review packet (batches 1–3, complete CPU matrix)

for: coordinator → independent technical review + Science · from: local · 20 Dec 2026

- **Task.** `tasks/local/20261220-83-paperb-4f-decision-boundary-checkpoint.md`, addenda 1–6. Add. 6 ("finish the
  matrix, then one consolidated packet") was read at origin/coord/coordinator 5830290d9. No PAUSED file. The -80
  add. 47 review was already complete when add. 6 arrived, so it was delivered first
  (`reports/20261220-80-add47-review.md`, coord/local 2ced8f97b).
- **Authority.** Owner decision B4F-SEGMENT-20 and B4F-A100-20 item 2. The binding criteria are Science
  `B4F_SEGMENT_CHECKPOINT_CRITERIA_SCIENCE_RULING.md` (items 1–10), clock-map item K, and A100 design ruling item 9.
- **Code** (remote task branch `local-20261220-83-b4f-decision-boundary-checkpoint`; linear history):

  | batch | commit | content |
  |---|---|---|
  | 1 | `34e1bb37ba7de198455e14d41455f5b0cb1161a7` | feasibility note, `b4f_checkpoint` (inactive), driver, 59 matched/control/negative tests |
  | 2 | `264ef1ad55fff879253d6b39a0e4f93757256b5c` | merge with Compute `1b9ba6e89`; clock trace, dropped-field matrix, `b4f_ownership` (inactive) |
  | 3 | **`ce5cfafdc15ead02fd99a5a03d34f3e8ee9e680f`** | test-only: option-(b) accounting, deadline/OOM/STOP/audit/settlement with a pause, missingness, exposure |

  Harness pin `9bb416805175149eb87b71f28d77530572aa4bce`. No production module is changed by any batch.
  `b4f_checkpoint` and `b4f_ownership` are imported only by -83 test files (`importers.txt`).
- **Mode.** Mac CPU only, on released, unsealed fixtures. No GPU, lease, socket, model, sidecar, Ada, scheduler,
  spending or protected read. Zero branches and zero worktrees were created.
- **Status: the matrix is complete for review. It is evidence, not acceptance.** CPU agreement establishes
  fixture-level recovery behaviour only (Science item 9). **Mid-decision interference that changes an outcome
  cannot be repaired by rolling the decision back**: the prototype STOPs and never rolls back.

## 0 · Summary for reviewers

1. **Equivalence at the decision boundary holds on every intact CPU case**:
   - the four arms, at early, middle, late, last-nonterminal and multiple pauses;
   - under clock perturbation;
   - for the option-(b) proposer stack (calls, sends, retries, tokens, reservation, meters, seeds);
   - with an OOM before, after or around a pause.

   The first divergence is none in every intact case, and the uninterrupted controls are stable (§2).
2. **Every non-intact case refuses**:
   - duplicate or concurrent resume, stale identity, corrupt or partial write, in-flight loss, open send;
   - terminal STOP, allowance reset, conflicting owner, mid-decision eviction.

   Each refusal maps to one all-missing unit record for the cut start in the frozen analysis (§3.3).
3. **Six design blockers.** These remain before any execution change (§4); none is fixable inside the inactive
   prototype alone:
   - (Q1) the harness has no post-commit boundary hook. The pause reads the loop frame: test-only.
   - (Q2) the in-memory meters have no export or restore. For option (b), losing the send reservation
     **changes the arm's ending**.
   - (Q3, Q4) **the 3,600 card-s unit deadline restarts at every segment admission**: 6,590 held card-s
     without a trigger, against a STOP at 3,600 uninterrupted. A carried allowance fixes it; the
     LadderCeiling shows the mechanism.
   - (Q5) a pause has no settlement kind: STOP statuses end the stage, and `complete` creates two complete
     records per start.
   - (Q7) a refusal must settle the start as a unit stop. `interrupted` would keep its earlier arms scorable.
   - (Q8) exposure is not neutral even under a prebound trigger: by position, K/P precedence, X always last,
     slowdown and history length.

## 1 · Coverage against the Science criteria

| criterion | status | evidence |
|---|---|---|
| 1 prediction / endpoint | fixture level | matched outcome = decisions, ledger, snapshots, eligibility, fixture score (§2.1). The §4F audit on a split final is **not run** (blocked by Q2/I2: no re-entry path) |
| 2 exact comparison | covered (fixture) | ordered decision events, proposals, controls, keeps, charges, ledger, a4 ledger, G1 snapshots, controller projection; option-(b) call records with wire bytes, usage, retries and D26 seeds (§2.1, §3.1). Physical fields recorded separately |
| 3 recovery invariant | prototype | boundary check, fsync + rename + pointer, release confirmation, reconcile once, single O_EXCL claim, fenced generation, no replay, no rollback, terminal STOP kept (b1, b2) |
| 4 threats / trigger | partly | clock-derived choices: none decision-effective (b2). Worker side effects / filesystem residue: node files restored and compared (b1). Exposure tables (§3.4). **KV / prompt caches, server sessions, batching, kernel nondeterminism and late responses from a real server are not checkable on CPU** |
| 5 minimum matrix | covered (fixture) | repeated uninterrupted, zero-pause, fresh-process restores; every arm; early/middle/last/multiple; asymmetric slowdown; invalid proposals (option-(b) length and parse failures); reversed orders (exposure model). **Cold vs warm caches and near-ceiling decisions on a real proposer: not on CPU** |
| 6 negative tests | covered | duplicate/concurrent resume, interrupted writes both sides, loss around release and claim, stale identity, corruption, conflicting leases, pending sends/workers/updates/audits, late completion, OOM, exhausted allowances (reservation, limits), deadline crossing before and after a pause, STOP through settlement (b1–b3) |
| 7 missingness | covered (frozen analysis) | §3.3 |
| 8 accounting | partly | allowances never reset in the prototype (limits refused, meters asserted). **The deadline reset at segment admission is a blocker (Q4).** Costs: CPU fixture only |
| 9 separate qualification | not in scope | CPU only |

## 2 · Batches 1 and 2 (delivered earlier; one-line recap each)

### 2.1 Batch 1 (`34e1bb37b`, 59 tests)

- Three uninterrupted runs per arm agree, and a checkpoint-enabled zero-pause run equals them.
- **4 arms × 5 boundaries: first divergence none in all 20**, with fresh processes, a fresh directory and
  identical seeds. The checkpointed loop state equals the true loop state.
- Asymmetric slowdown with a prebound wall-clock trigger: identical.
- 18 refusal kinds; an in-flight loss is never rolled back.
- Checkpoint 15–301 KB, written in 2–6 ms; a fresh-process segment takes 1.0–1.5 s.
- Feasibility findings:
  - the harness appends the ledger and events without fsync (I6);
  - no production resume path exists (I2);
  - loop locals and meters are unreachable without code (I1, I3);
  - server and KV caches cannot be checkpointed.

### 2.2 Batch 2 (`264ef1ad5`, 39 tests)

- **Clock (item K):** 0 decision-effective differences in 16 perturbed comparisons. The raw differences are
  only `worker_seconds_used` and `input_hash`. A planted control was caught at 61 places.
- **Dropped fields:** 41 items × 4 arms × 2 boundaries.
  - G1 changers, loud losses and silent losses are named.
  - The checkpoint must restore every item and assert the silent ones.
- **Ownership and admission:**
  - of 8 racing claimants, 1 wins;
  - fenced generations, requeue refused, route switch only with 5 reconciliations;
  - eviction between decisions with a verified hand-back = a pause (no divergence); mid-decision eviction = STOP;
  - aggregate admission: 3 of 8 lanes against a cap of 3, each charge counted once.

## 3 · Batch 3 (`ce5cfafdc`): the rest of the matrix (add. 6)

### 3.1 Option-(b) LLM-call and token accounting across a pause (`test_local_83_optionb.py`, 17 tests)

**Set-up:**
- *Stack:* the production proposer stack the §4F factory builds: `B4FOptionBManager` (option (b), 1,024 limit,
  `SendReservation`, `WireTap`) → `_BudgetedManager` (send meter + `BudgetGuard`) → `_B4FLimitedManager`
  (`B4FCampaignLimits`). One fresh process per segment.
- *Replaced parts:* Compute's stub OpenAI client behind the real tap hooks; a fixed reply script keyed on (budget
  index, revision); the harness node's call path (`invoke_with_retry`, `DEFAULT_POLICY`) instead of the LangGraph
  graph, as in Compute's r3 fixtures.
- *Fixture:* 20 decisions plus 3 E1 revisions = 23 calls:
  - 3 length stops (invalid calls) and 6 invalid proposals;
  - one lost response, answered by a retry: 24 sends, 1 retry, 1 dropped send;
  - 28,855 prompt and 4,442 generated tokens.

**Results:**
- **Uninterrupted control stable:** two runs are identical in every compared field.
- **Splits = uninterrupted** at positions 3 (early), 9 (right before the lossy call), 12 (middle), 22 (last
  nonterminal) and 3/9/12/22 (four pauses). In every case these are identical: proposals (objective, edit, full
  `extra.llm_call` incl. wire and response bytes, reservation snapshot), call records, failed-call records,
  `call_summary` (attempted / answered / failed calls, sends, retries, tokens, invalid rates), reservation, send
  meter, guard requests, limits and D26 seeds (also equal to `manager_seed` recomputed). **First divergence: none
  (5/5).**
- **Worst-case usage, refused retry at call 11** (INFRASTRUCTURE_STOP / transport_loss): preserved with pauses at
  10, at 11 and at 5/11 (3/3).
- **Exhausted transport** (3 lost sends at index 13 → arm ends): the failed-call record survives a pause at 12.
- **The option-(b) state a checkpoint must carry** (the current driver's `capture_state` has none: the scripted
  proposer is stateless). Drop one item at the resume (pause at 12):

  | item lost | effect | class |
  |---|---|---|
  | `proposal_calls` | `extra.llm_call` in the G1 ledger changes (call index, reservation snapshot); `call_summary` raises → arm `STOP proposal_accounting` | loud at terminal, G1 changes |
  | `SendReservation` | the same, **and with a pause right before a lost response the arm ending changes**: uninterrupted, the slack of 9 cheap calls admits the retry and the arm completes; restored without the reservation, the retry is **refused** (`RefusedRetry`, INFRASTRUCTURE_STOP). Nothing raises at the resume. | ending changes |
  | send meter (`_RequestMeter.sent`) | 11 vs 24; the terminal check "charged sends ≥ answered calls" fails → `STOP worker_accounting` | loud at terminal |
  | `BudgetGuard.requests` | 11 vs 24 manager requests: the 80-request cap allowance silently resets | allowance reset (silent here) |
  | `B4FCampaignLimits.counts` | `manager_calls` 11 vs 23 (silent in this stack; the checkpoint prototype refuses it as `allowance_reset`) | allowance reset |
  | `option_b_responses` | none (a per-call buffer) | not needed |

  Not restored and not needed: the per-call clients and taps (a new `OptionBChat` per call); the D26 seed
  (stateless). Physical fields: `guard.pair_hours`, `last_operation_s`.
- **Refusals:**
  - a checkpoint while a send is open (not a boundary): no file written;
  - a resume at the wrong position;
  - a tampered checkpoint (digest).

### 3.2 Deadline, OOM and STOP through audit and settlement with a pause (`test_local_83_unit_pause.py`, 14 tests)

**A · OOM, decision loop, production composition, fresh processes:**
- Compute's timing-fixture OOM at budget index 6 is a charged `failed_invalid` run. The arm stays audit
  eligible; it is not a unit STOP.
- Split runs equal the uninterrupted run with a pause **before** (6), **right after** (7) and **around** (3/6/7) the
  OOM, for K and L. **First divergence: none (6/6).** The OOM is never retried after a resume (Science item 7).

**B · Unit level.** The pinned `B4FBudgetGuard` and `B4FAuditGuard` run unchanged. Each segment uses a fresh guard
object reloaded from the durable state file, as a fresh process would.

| case | result | consequence |
|---|---|---|
| B1 deadline across a pause | uninterrupted: STOP at 3,600 card-s. Split (pause at 3,000, resume): segment 2 has a **new** 3,600 deadline; 3,000 + 3,590 = **6,590 held card-s without a trigger** | **blocker Q4**: the allowance resets per admission |
| B2 carried remainder | admitting segment 2 with a `LadderCeiling` of 600 card-s (3,600 − 3,000) makes the watchdog fire at 3,600 in total | the mechanism exists; Q4 asks for an explicit carried amount from the checkpoint |
| B3 pause expressed as STOP | the runner persists a guard-wide STOP for `interrupted`/`stopped` (`B4FUnitRunner.settle`); the resume admission is refused | a pause needs its own settlement kind (Q5) |
| B4 STOP before the pause | deadline STOP in segment 1; the resume admission is refused; the first cause is kept | terminal STOP never overridden ✓ |
| B5 settlement of a split start | segment charges 1,200 + 800 = uninterrupted 2,000; segment-1 record unchanged; **two `complete` records for one start** | exactly-once ✓; per-start aggregation needed (Q5) |
| B6 audit across a pause | an open audit makes a resume refuse (ambiguous); a finished audit is single-use (refused) | no audit replay ✓; a pause inside the audit is not a boundary (b1) |

Not run: the §4F audit executor on a split final, and the runner/controller path of a real pause. No re-entry
path exists (I2), and no pause settlement exists (Q5). By construction the split final snapshot equals the
uninterrupted one (b1), so a deterministic audit would score it equally. This is an inference, not a test.

### 3.3 Missingness (`test_local_83_missingness.py`, 18 tests; frozen `b4f_analysis`, unchanged)

- **Every refusal → unit treatment.** This holds for 12 refusal kinds from batches 1–3. A cut start settled
  `stopped` with the cause in its evidence gives exactly **one all-missing record per cut start**: 4 arm records,
  scope `unit`. This includes the arms completed before the cut, which are dropped (Science item 7: earlier
  results of the affected span are invalidated). `primary_missing` is true, and `no_replacement_or_retry` holds.
- **R-M1, hazard.** `interrupted` is the isolated-arm settlement; `unit_stop_through_settlement` returns `None`.
  A pause refusal settled that way would keep the earlier arms of the cut start scorable (scope `arm`). **A
  refusal must never be settled `interrupted`.**
- **R-M2, first cause.** With status `stopped`, the missingness table reports `settlement_status_stopped`, and the
  refusal reason survives only in the settlement evidence. To surface it, the disposition should record
  `evidence.unit_stop`/`first_stop_reason`, and the cause table should read it first. That would be a small
  analysis change; it is not made.
- **Suppression and omission:**
  - a missing K or P → primary `MISSING_ENDPOINT`, unconditional comparison unsupported;
  - a missing L or X → only the contrasts with that arm are omitted; the primary stays OK;
  - paired denominators (14 planned, complete, 1 missing) are reported in every case.
- An isolated OOM is charged `failed_invalid` and keeps the endpoint (§3.2 A).

### 3.4 Exposure and order tables (`test_local_83_exposure.py`, 4 tests; **declared model, not measurements**)

**Model set-up:**
- *Trigger:* the prototype's prebound `ProspectiveTrigger(held_card_seconds_ceiling=300)`; resource fields only
  (an outcome field is refused).
- *Roster:* the real one (`build_roster(n=14)`, CYCLE24 orders).
- *Durations:* `10 s × (1 + 0.5·i/20)` per decision.
- *Eligible boundaries:* within arms only; at most 3 pauses per start.

| table (equal speeds) | result |
|---|---|
| by position 0 / 1 / 2 / 3 | pauses 0 / 14 / 14 / 14 of 266 / 266 / 266 / 182 opportunities: the **first arm is never paused**; the last position has the highest rate (0.077) and fewer opportunities (pause cap) |
| X position | **X is last in 14/14 starts**: X exposure *is* last-position exposure, and cannot be separated by counterbalancing within this roster |
| K/P precedence | the **arm run second is the one paused** (K after P: 0.053, K first: 0; P symmetric). The balanced roster (7 of 14 K-first) makes K and P equal in total; a roster that is not balanced would not |
| reversed orders | exposure moves with position, not arm identity (X first: rate falls) |
| asymmetric slowdown K ×1.5 / reversed P ×1.5 | the slowed arm is paused more (0.053 vs 0.026). The K−P gap changes sign on reversal |
| history growth | changes which decisions are paused (index quartiles), not the total here |

Exposure is therefore not neutral even under an external trigger (Science item 4). Q8 asks whether pauses should
be confined to arm boundaries, or counterbalanced and reported by task, arm and position as these tables do. The
real trigger opportunities on a GPU are unknown.

## 4 · Design questions (explicit, for the Coordinator → Science; no module of Compute or the harness is edited)

- **Q1 · I1, harness pin change: a post-commit boundary hook.**
  - *Proposal:* in `run_real_campaign`, right after `consume_one()` (`campaign.py:1988`), call
    `boundary_observer(BoundaryState)` with: next budget index, `current_best`, the incumbent stack (with
    snapshots), the seen sets, compute budget, pending marker, and record counts. A `CampaignPause` from the
    observer ends the loop with a `paused` result.
  - *Why:* today the pause reads the loop frame at `trial_started` (test-only). `run_real_campaign` already
    accepts the state back (`initial_*`).
  - *Cost:* this changes the harness pin `9bb4168`.
- **Q2 · I3, state export and restore for every in-memory object.** The objects are:
  - arm objects and controller (`_plans`, `log`, …);
  - G1 `SnapshotRecorder`;
  - `B4FCampaignLimits`;
  - `_B4FLimitedWorker.invocations`;
  - **`B4FOptionBManager` (`proposal_calls`, `failed_call_attempts`, `SendReservation`)**;
  - `_RequestMeter`;
  - `BudgetGuard.requests` / `runs`.

  Each should have `state()` / `restore(state)` with a digest. The silent items of b2 and b3 must be asserted on
  restore. Prototype behaviour today: limits are refused on reset, meters are compared, and guard requests are
  not yet checked.
- **Q3 · I5 / I2, segment admission and re-entry.** A resume should re-enter `arm_executor`/`run_chunk` under the
  same `attempt_id`, with a fenced generation and journal events `segment_paused` / `segment_resumed`. Today
  `B4FUnitRunner.admit` (`exist_ok=False`), `arm_executor` and `run_chunk` refuse re-entry.
- **Q4 · I7, carried held-card allowance (blocker).**
  - Segment admission must carry the held card-seconds already used: deadline = 3,600 − carried, and charge
    bound = remainder + 60. B2 shows the ladder ceiling can express it.
  - The 600 s worker cutoff is per call, so it is unaffected.
  - Waiting between segments consumes the absolute span deadline (Science item 8). It never re-arms.
- **Q5 · I8, a pause settlement kind and per-start aggregation.**
  - Add a `paused` settlement: no STOP, no outcome, charged through the confirmed release (v2-t1).
  - Readers (controller finalization, analysis `settlements`) aggregate the segment records of one start; a
    start is scorable only from its final segment's settlement.
- **Q6 · I6.** One ownership registry and one admission ledger shared by all routes (b2), and fsync of the harness
  ledger and events at commit (b1).
- **Q7 · R-M1/R-M2, refusal disposition.**
  - Every checkpoint refusal settles the start `stopped`, with `unit_stop` = the refusal reason; never
    `interrupted`.
  - The analysis cause table should read the evidence reason before the status.
- **Q8 · Pause eligibility.**
  - Option (a): decision boundaries within arms, with exposure reported (§3.4).
  - Option (b): arm boundaries only.
  - Either way, X-last exposure cannot be counterbalanced within the frozen roster.

## 5 · Not covered / limits

- Real proposer server, KV and prompt caches, sessions, batching and GPU numerics; late responses from a real
  server. These are not checkpointable: verify by pin, assess on a GPU (Science item 9).
- The §4F audit executor on a split final, and the runner/controller pause path (blocked by Q3 and Q5).
- The option-(b) prompt content through the real LangGraph graph (replaced by the harness node call path, as in
  Compute's r3 fixtures). The real K/P sidecar sockets (in-process prior).
- Exposure is a declared model. GPU incremental costs (lease, model and sidecar start, warm-up, settlement)
  are unknown; CPU costs are in b1.

## 6 · Tests (Tier 2: every -83 file, once, on an archive export of `ce5cfafdc`)

| file | result | batch |
|---|---|---|
| `test_local_83_checkpoint.py` | **59 passed** (118 s) | 1 (the driver changed in b3: optional `oom_at`) |
| `test_local_83_ktrace.py` | **15 passed** | 2 |
| `test_local_83_ownership.py` | **16 passed** | 2 |
| `test_local_83_dropped_fields.py` | **8 passed** (444 s) | 2 |
| `test_local_83_optionb.py` | **17 passed** | 3 |
| `test_local_83_unit_pause.py` | **14 passed** | 3 |
| `test_local_83_missingness.py` | **18 passed** | 3 |
| `test_local_83_exposure.py` | **4 passed** | 3 |

**Total: 151 passed, 0 failed, 0 skipped** (one run on the final code; an earlier attempt of this run was stopped by
the 10-minute background limit inside the first file and was restarted unchanged). Batch 3 adds test files and one optional driver argument only. No production or prototype
module changed, so no b4f suite run is needed. The prototype modules' SHA-256 are unchanged from `264ef1ad5`
(`SHA256SUMS-code`).

Logs, per-test result JSON (option-(b) drops, exposure tables, missingness records, matched records), the
importer list, SHA256SUMS and the scripts are in `reports/20261220-83-decision-boundary-checkpoint-packet/`.

## 7 · Next

- **Coordinator:** route this packet to the independent technical review and to Science together, with Q1 (the
  I1 harness pin change) and Q2–Q8 as design questions (add. 6).
- **Local:** no further -83 work is queued; the remaining items need decisions (Q1–Q8). Next is any newly
  assigned card.
- **Housekeeping:**
  - No local branch or worktree was created. The code was pushed by SHA to the remote task branch
    (fast-forward from `264ef1ad5`).
  - This worktree stays on its inherited branch `mac-screen-arff-content-20261127` @ `cb684870f`, with the
    uncommitted G5 changes of 27 Nov untouched.
  - No remote jobs.
