# local/20261220-83 add. 7 + add. 10 · Integrated CPU candidate, Local part: I1 observer, I3 state/restore, Q8 draft, item 4, review minors M1–M7 fixed

**Status: DELIVERED for cross-review. Inactive. Nothing is repinned.** Stage 0 continues. This report covers
the Local part of the integrated cleared-CPU candidate (Science ruling `20261220-4f-checkpoint-packet-review`,
Q1/I1, Q2/I3, Q8 and the CPU-testable open items of item 1). Compute owns Q3–Q7 (-75 add. 142). Neither
side edited the other's files. Add. 8 (B4F-NOCONTACT-20) and add. 9 (B4F-PLACEMENT-20) are respected:
the I1 observer is a **proposed** harness candidate commit, and every change is inactive and delivered
separately.

| item | where | commit |
|---|---|---|
| I1 harness candidate | `autoresearch_harness` branch `local-20261220-83-i1-boundary-observer` | `37dfc8f3517e2b46fbd810a779af960534312050` (parent `9bb416805175149eb87b71f28d77530572aa4bce`) |
| step 1: I1 observer in the prototype; frame inspection removed | `local-20261220-83-b4f-decision-boundary-checkpoint` | `736645f6ff6c2534de6ea2ec22ef3bf27850725b` |
| step 2: Q2/I3 codecs, reconciliation, item 4 tests | same | `f75eea34840f80d3a0ac89cd4e11b9c94366e2e3` |
| step 3: Q8 amendment draft | same | `f654c4c4986c50c1d0928e00d70bb23393a80a13` |
| step 4 (add. 10): Compute review M1–M7, N1, D8, each fixed fail-closed with a test that fails before | same | `71c8501f49c671c3705f1a9babe72a651fccc7fc` |
| step 5 (add. 10): Tier 2 at step 4 found an AUTHORITY first-use race (M5) and a stale zero-pause assertion; both fixed | same | `85b7a465ee65ecd8aff9ef4137919b1bff11ab9d` (**final code**) |

Base: `ce5cfafdc` (the -83 packet code). Dependencies: Compute task branch `compute-20261219-75-b4f-launch-binding`
as merged into the -83 branch at `1b9ba6e89` (unchanged). Harness candidate `37dfc8f35` for every split run.

## 1 · Q1/I1: the boundary observer (harness candidate `37dfc8f35`)

`run_real_campaign(..., boundary_observer=None)`.

**Default (`None`): unchanged.** There is no fsync, no extra read and no event, and
`CampaignRunResult.to_dict()` keeps its four keys.

**With a callable observer**, the harness acts once per decision. It waits until the record is appended,
the guard is released, the editable state is restored or kept, the incumbent is updated and the budget is
consumed, and acts before any work of the next decision. It then:

1. fsyncs the ledger and the event stream, and their directory;
2. re-reads the ledger and checks that it holds exactly the expected records, with the last one
   byte-identical to the decided record, and that the cursor equals the durable record count;
3. requires the guard to be released and the event stream to end with this decision's
   `pending_guard_released`, so no effect is outstanding;
4. computes the ledger and event digests and a state digest over the complete loop state
   (`BoundaryState`, `campaign_boundary/v1`: cursor, current best, incumbent stack with per-file digests,
   seen sets, novelty marker, compute budget, record counts, last record digest);
5. calls the observer.

**Refusals and pauses:**

- Any verification failure raises `BoundaryIntegrityError`, and the observer is not called.
- **`CampaignPause` is honoured only when the observer raises it**, and only at a non-terminal boundary.
  The harness then appends one `campaign_paused` event (fsynced, carrying the state digest) and returns
  `paused=True`.
- A pause at a terminal boundary is refused.
- A `CampaignPause` raised inside a decision (by the worker) is a worker failure, recorded
  `failed_invalid`. Nothing pauses mid-decision.
- Ungoverned campaigns refuse an observer.
- No frame is inspected.

**Tests.** `tests/stage2/test_r1_boundary_observer.py`, 11 tests:

- default unchanged;
- a no-pause observer changes no record or event;
- the state is taken after the full commit;
- pause + resume equals uninterrupted;
- terminal pause refused;
- a worker-raised pause is not a pause;
- observer errors propagate;
- an outstanding effect, a lost durable record or a held guard each refuse before the observer;
- ungoverned or non-callable observer refused;
- no frame inspection.

**Full harness suite**, candidate against `9bb4168`, same environment:

| | failed | errors | passed | skipped |
|---|---|---|---|---|
| `9bb4168` | 37 | 3 | 453 | 1 |
| `37dfc8f35` | 37 | 3 | 464 | 1 |

There are **zero new failing IDs**: the failing sets are identical, and the 11 extra passes are the new
tests. The 40 pre-existing non-passes are environment-related (missing provider modules, `src.autoresearch_worker`).
They are the same at both commits.

**Prototype side** (`r1/c3/b4f_checkpoint.py`, inactive; it imports no harness code, and the caller passes
`CampaignPause` in):

- `BoundaryObserver` re-verifies everything independently: schema, cursor, recomputed state digest,
  ledger and events re-hashed from disk, the closing guard release, caller-side outstanding effects
  (open proposer sends) and the terminal cause. Only then may the prospective resource trigger pause.
- `verify_paused_files`: on resume, the ledger must be the boundary ledger. The events must be the
  boundary events plus exactly one `campaign_paused` naming this state.
- `verify_stack_contents`: the restored incumbent files must hash to the harness digests.

**Driver** (`local_83_driver.py`): `sys._getframe` and `_loop_state` are removed. The event-store proxy now
only injects in-flight loss. `campaign_paused` is a segment marker.

**The pause point moved.** Batches 1–3 paused at the next decision's `trial_started`. The observer pauses
right after the previous decision's commit. Nothing is executed between the two points, and all 59 matched
checkpoint tests pass unchanged on the observer path (§5).

## 2 · Q2/I3: versioned, digest-bound state()/restore() (`r1/c3/b4f_state.py`, new, inactive)

The module edits no Compute module. Each codec reads and writes the object's attributes from outside.
The interface point is that each class later delegates `state()` / `restore()` to its codec.

| kind (version `…/v1`) | object | restore refuses on |
|---|---|---|
| `arm_controller` | arm object + inner controller (`decide_calls`, `ledger_seals`, `_meta_by_budget`, `_plans`, `log`, …) | class mismatch (across-arm); restored `controller_state_sha256` ≠ exported |
| `snapshot_recorder` | G1 recorder (count, start config, written/pre/final, `_trial`, `_last_budget`, …) | identity (stage, arm, node, repetition, instance) differs |
| `campaign_limits` | `B4FCampaignLimits` | campaign id; caps changed; counter outside 0..cap; target already charged beyond export |
| `limited_worker` | `_B4FLimitedWorker.invocations` | bad kind; target already ran |
| `budget_guard` | `BudgetGuard` runs, requests, hours, **deadline** | limits differ; counters lowered; **renewed deadline** (`deadline_renewed`); deadline appears or vanishes. Waiting is charged to hours and consumes the deadline. |
| `request_meter` | `_RequestMeter` sent, last seed | cap changed; sent above cap or lowered |
| `option_b` | `proposal_calls`, `failed_call_attempts`, responses, `SendReservation` | open send (export refuses); `completed ≠ answered + failed`; reservation invariant; non-contiguous call indices; target already called |
| `sidecar_prior` | prior and inner counters | class or digest differs |
| `random_positions` | seed, repetition, next index, verify seed base, meter last seed | any drift (all streams are counter-based) |

How the codecs are bound and checked:

- **Bundle.** A digest over all kinds and the codec version table. A missing required kind, an unknown
  version, a digest mismatch or an invariant violation refuses **before another decision** (`state_missing`,
  `state_version`, `state_corrupt`, `state_inconsistent`, `deadline_renewed`).
- **`reconcile()` runs before any work.** It checks the silent counters against the durable records:
  - **durable checks:** limits runs = invocations = harness boundary `worker_runs`; verify invocations =
    verify runs recorded in the ledger (`candidate_metrics` + `incumbent_metrics`); search invocations =
    `worker_started` events less explained synthetic events (option-(b) invalid proposals). An unexplained
    `worker_started` refuses. Manager calls = `proposal_created` + `proposal_revised` events.
  - **pair checks** (no durable per-item record): meter sends = guard requests; answered option-(b) calls ≤
    sends.
- **Regenerated, not restored** (`REGENERATED`): the proposer seed (stateless), the per-call `OptionBChat`
  (exhausted at a boundary, since no call is open), the metering wrappers and the harness ControlView and
  memory context (rebuilt from the ledger).
- **Forecasts are open.** No durable per-forecast record exists. The forecast count is restored from the
  in-process prior counter and checked only through the `controller_state_sha256` re-check.

**Driver.** Every checkpoint carries the bundle. The normal resume opens it, reconciles and then restores
through the codecs. The batch-2 drop tests keep the legacy restore so that they still show which comparison
catches a drop.

## 3 · Q8: prospective allocation and analysis amendment (DRAFT)

The draft is `docs/r1/proposals/B4F_CHECKPOINT_ALLOCATION_ANALYSIS_AMENDMENT_DRAFT_20261220.md`. It freezes,
for Science to decide:

- **trigger:** external notice, lease remainder < 3,060 s, segment ceiling 1,200 card-s; resource
  fields only;
- **eligibility:** within-arm and arm-transition boundaries, counted apart; never the first or a
  terminal boundary; at most 3 pauses per start;
- **finite bounds:** waiting consumes absolute slack; the allowance is carried; the maximum wait is 24 h,
  after which the start is stopped and all-missing;
- **balanced task/order blocks:** the K-first and P-first starts of one task are admitted together;
- **K/P precedence** as rostered;
- **lanes, placement and fallback:** lanes by roster order; the original card class and runtime; no
  pooling; no move, replacement or reordering;
- **exposure tables:** task × arm × position × precedence × history × wave × placement, a missingness
  table, and lane/card clustering as a precision sensitivity.

The roster, the X-last order and the seven-task equal-weight paired audited K−P estimator are unchanged.
There is no exposure-conditioned selection, reweighting or replacement. The four proposed values are marked.

## 4 · Item 4 (CPU-testable open items): `r1/tests/test_local_83_state.py`

All of these run as fresh-process split runs on the candidate harness, unless marked in-process.

- **Bundle restore with reconciliation**, all four arms, two pauses (6 and 13). It matches the
  uninterrupted run. Every reconciliation check is OK, and both durable and pair kinds are present.
- **Variable histories.** A pause at **every** boundary 2..21 for K, and every third boundary for P, L
  and X. First divergence: none.
- **Across-arm restores.**
  - Fresh-process K→P, P→K, L→X, X→L resumes refuse (`stale_identity`).
  - In-process, every source→target arm pair is refused at least by the limits and the recorder codec.
- **Missing required kind.** Each of the 6 kinds dropped at export refuses at resume with
  `state_missing`, before any decision.
- **Near-ceiling.**
  - Option-(b) with 79 of 80 calls completed: the restored reservation admits the last call and then
    gives the same scientific STOP as the original.
  - Limits and guard at 19 of 20 runs: the restored copy behaves exactly like the uninterrupted one.
- **Guard deadline carry.**
  - A target deadline later than the carried remainder is refused (`deadline_renewed`).
  - The carried deadline is accepted, and the wait is charged to the hours.
  - Changed limits refuse.
  - A deadline that disappears refuses.
- **Reconstructed state.** The harness memory context and ControlView are rebuilt from the ledger at
  each resumed decision. Their event payloads (`memory_context_built`, `control_decision`) are in the
  compared decision events of every matched test. The incumbent files are checked against the harness
  digests.
- **Tamper tests** (bundle digest, codec version, dropped kind) and **reconcile drift tests** (lost
  invocation, limits reset, guard reset, manager-call gap, harness budget gap, unexplained `worker_started`,
  ledger verify runs the meter missed) all refuse.
- **Still open:** the split-final audit path waits for Compute's settlement (Q5; add. 142).

## 4A · add. 10: Compute's review minors (fb3558f5e), fixed fail-closed

Every fix has tests in `r1/tests/test_local_83_review_minors.py`. The file is new and holds 61 tests:
58 from step 4 plus the 3-round race test from step 5. The 58 step-4 tests were run once against the
pre-fix tree `f654c4c49`: **57 failed and 1 passed**. The one pass is the positive control
(complete observations classify as a pause), which was already correct (`pre10-minors.log`).

| # | finding | fix (all inactive modules) | refusal | tests |
|---|---|---|---|---|
| M1 | `reconcile_once` fail-open on absent observations | Every `OBSERVATION_KEYS` entry is required (ledger sha, record count, pending guards, other owner, unknown remote jobs, later checkpoint). A missing, `None` or ill-typed one refuses, and the record is written. **The driver observes from disk.** A `LIVE` pointer names the live campaign directory: the pausing segment writes it, and the resume rewrites it after reconciling. The driver also reads the live ledger and its pending guards, later `ckpt-*`, and other claims. | `reconcile_incomplete` | 19 unit (each key absent or `None`, 5 ill-typed, empty, clean control) + 1 pinning the key set; 6 driver (from-disk record; an unobserved key ×3; `LIVE` missing; in-flight loss refused **from disk alone**, with no injected observation) |
| M2 | `classify_eviction` fail-open on 3 of 6 fields | All six `EVICTION_OBSERVATION_KEYS` are required and typed | `observation_incomplete` | 6 absent + 4 ill-typed + clean control |
| M3 | re-acquire after `fence_out` without reconciliation | `record_fence_reconciliation` logs `FENCE_RECONCILE_KEYS` for the fenced generation. These are the release keys plus the execution and eviction histories and the terminal state. `acquire` refuses until this is logged, and an earlier fence's record does not cover a later one. | `fence_unreconciled`, `unreconciled_fence`, `not_fenced` | 2 |
| M4 | `cancel` without a generation fence | `cancel(start_id, generation=…)` refuses a mismatch. It also refuses a start with a recorded execution (`record_execution`, new) or any transfer. | `fenced_out`, `executed_start_not_cancellable` | 2 (stale owner after transfer; headroom is not reused) |
| M5 | cross-route claim is a local `flock` | The registry and the admission ledger are bound to **one declared authority host** (`AUTHORITY` file, O_EXCL). The binding is re-checked on every operation, and another host or a second declared authority is refused. The docstring states that `flock` is atomic only on that host, that remote lanes must ask it, and that the fence does **not** bind the harness's own ledger/event appends (I6): containment, kill and hand-back must ensure that. | `not_authority_host`, `authority_host_undeclared` | 3 |
| M6 | `carry_allowances` accepts NaN | Non-finite saved or restored values are refused; a bool is not a counter | `allowance_nonfinite`, `allowance_reset` | 4 |
| M7 | `NoReplayGuard` accepts a skip | The first check must equal `next_index`; each later check must be the current decision or the next one | `skip_refused`, `replay_refused` | 2 |
| N1 | crash before `CURRENT` mislabelled | A published `ckpt-*` newer than `CURRENT`, or any `ckpt-*` without `CURRENT`, is refused | `checkpoint_unpointed` | 3 (one driver); the batch-1 `before_pointer` case now expects this cause |
| D8 | no unproxied control | `unproxied: true` runs the production path with neither the `LossStore` proxy nor the observer. It is refused for anything but an uninterrupted full run (`unproxied_misuse`). | — | 4 arms: observed full run = unproxied run on every compared field and on the normalised snapshots; plus the misuse refusal |

**Step 5: found by Tier 2 at step 4, then fixed.** Tier 2 at `71c8501f4` failed 5 tests.

- **M5 race.** In the 8-claimant race, one claimant read a half-written `AUTHORITY` file and stopped
  with `authority_unreadable`. `AUTHORITY` is now written to a unique temporary file, fsynced, and
  published with `link(2)`. The first publisher wins, and a reader sees either no file or the whole file.
- **New test** `test_m5_concurrent_first_use_never_reads_a_partial_authority` races 12 processes over
  3 rounds. At `71c8501f4`, 1 of 3 rounds failed (`pre5-race.log`); after the fix, 3 of 3 pass. The
  race is probabilistic, so the pre-fix failure rate is not fixed.
- **Zero-pause controls** (4 arms) asserted an empty checkpoint root. The M1 `LIVE` pointer is now
  expected there. The assertion is now: no checkpoint, release, claim or reconcile record, and exactly
  the segment's `LIVE` pointer.
- The step-4 run was stopped after these results. Tier 2 below is the full run at step 5.

The new refusal causes are added to the missingness cause table (`test_local_83_missingness`), so each one
is checked as a parent-level loss.

**Acknowledged, not changed here** (Compute's table): D1–D7 and D9–D10 stay listed limits of the matched
driver. D7 is closed by M1. D4 is unchanged: the boundary inputs `in_flight_sends`, `live_worker_children`
and `audit_in_progress` are still constants in the driver. `unknown_remote_jobs` is observed as `[]` by
declaration, and this is listed in `REPLACED_PARTS`. N2 (the registry lock spans the checkpoint write) is
left for integration.

## 5 · Tests (Tier 2 at the final code `85b7a465e`)

The final code was exported once. Every -83 file ran once on the candidate harness:

| file | result |
|---|---|
| test_local_83_checkpoint | 59 passed |
| test_local_83_ktrace | 15 passed |
| test_local_83_ownership | 16 passed |
| test_local_83_dropped_fields | 8 passed |
| test_local_83_optionb | 17 passed |
| test_local_83_unit_pause | 14 passed |
| test_local_83_missingness | 26 passed (18 + 8 add. 10 causes) |
| test_local_83_exposure | 4 passed |
| **test_local_83_state (new)** | **35 passed** |
| **test_local_83_review_minors (new, add. 10)** | **61 passed** |
| **total** | **255 passed, 0 skipped, 0 failed** |

**Release tests** (`r1/tests/test_b4f_*.py`) at base `ce5cfafdc` with the pinned harness `9bb4168`, against
the final code with the candidate `37dfc8f35`:

| | summary |
|---|---|
| base | 76 failed, 752 passed, 10 skipped, 61 errors |
| final | 76 failed, 752 passed, 10 skipped, 61 errors |

**New failing IDs: none** (`comm` of the two sorted sets of 137 non-pass IDs is empty). The non-passes are the sandbox's loopback, socket and process-signal denials
(`PermissionError: Operation not permitted`) in the server, lane and timing-fixture tests. One assertion
(`test_hold_service_ready_hostile_tree_and_workload_failure`) fails identically at the base. The two
failing-ID sets are identical. No GPU, socket, lease, model or protected input was used.

`importers.txt` lists every file that names `b4f_checkpoint`, `b4f_state`, `b4f_ownership` or `local_83_`.
Only tests and the three inactive modules do. `SHA256SUMS-code` and `SHA256SUMS-harness` bind the files.

## 6 · Limits

- **Replaced parts**, as listed in every outcome: the proposer is scripted, the worker is a fixture, the
  sidecar is an in-process prior, and the X supply is fixed.
- **The harness is the candidate**, not the pin. CPU agreement does not show GPU equivalence.
- **Mid-decision interference** that changes an outcome cannot be repaired by rolling a decision back:
  this work only moves the process boundary between committed decisions.
- **Reconciliation has gaps.** It covers the counters with durable records. Forecast counts and
  meter/guard request pairs have no durable per-item record (§2).
- **No long CPU run is needed** for this part of the matrix (add. 9). The longest file is
  `test_local_83_dropped_fields` at about 8 min on the Mac.

## 7 · Next

- **Review state.** Compute reviewed the -83 packet code (`fb3558f5e`, ACCEPT WITH MINORS). M1–M7 and N1 are
  fixed in step 4 and D8 has its control.
- **Compute's probes** (`test_compute_141_probe.py`, from `fb3558f5e`, unedited) were run once at the
  step-4 tip (`probe10.log`; step 5 changes neither probed behaviour): **7 failed, 1 passed**.
  - P1, P2, P3, P4 and P7 now fail on the new refusals: `reconcile_incomplete`, `allowance_nonfinite`,
    `skip_refused`, `checkpoint_unpointed`, and a `stop` classification.
  - P5 and P6 fail earlier, on the new required `authority_host` argument (M5). So they do not by
    themselves show the M3/M4 behaviour; the M3/M4 tests in §4A do.
  - P8 still passes. It is a source check that `flock` is used, and M5 adds the authority host
    without replacing the lock.
- **Coordinator:** route the following to Compute's cross-review (add. 7: each cross-reviews the
  other's part), including a re-check of the M1–M7 fixes, and to Science as needed:
  - the harness candidate `37dfc8f35` as a proposed pin change (I1);
  - the Q2/I3 module;
  - the Q8 draft.
- **Local, same round (add. 11, B4F-TOPAS-1350-20 item 5):**
  - cross-review Compute's Q3–Q7 at `c5f968ba5`;
  - extend the eviction and cross-route ownership tests to an HTCondor eviction on TOpAS (A100 ruling
    item 9);
  - continue the fault tests.
  -80 add. 48 is delivered separately.
- **Inherited temporary names:** none. No local branch was created. The harness clone lives in TMPDIR, and
  the work lives in `.scratch/local-83-a7/`.
