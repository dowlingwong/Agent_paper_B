# local/20261216-21 — §4A: pair-hours across jobs (tier 2)

for: coordinator / compute / science

## Statement

- **Task ID.** `local/20261216-21` (P0, first ready Local card in fetched `origin/coord/coordinator:STATE.md` after accepted `local/20261216-20`). Tier 2 engineering, small; D.3c remains P2 and untouched.
- **Pause and holder.** Checked first: no `.work-edits/paperbc-flow/PAUSED`; `ENABLED` names session `76a2b79d-65d0-4c04-a0d3-d6927049c233`; fetched `origin/coord/coordinator:COORDINATOR` names the same Claude Code session; `STATE.md` records the explicit owner restart. No pause blocker.
- **Base SHA.** Task base = card main `bd37dcd402191e2f81d2af28faeb15ae1e2f8135`. At start `origin/coord/coordinator` `453ee5993aed78d3dcc80d906b69e42a17d9efed` and `origin/coord/local` `f22cf20e912825cd5f546ec72009d931db6148fb`; `origin/main` `bd37dcd402191e2f81d2af28faeb15ae1e2f8135`.
- **Next action stated before the work.** Read card -21, add `run_batch(..., pair_hours_before=None)` and root attempt-hour accounting, refuse a missing value on a used root before any request, record the value used, add the initial `check_audit_admission` fit check, add the three planted cases plus boundary/invalid-value checks, keep the three-arm tests green, run the four §4A test files in the D.3b harness, run one matched full suite on final code, push detached HEAD to the task branch, report, and fetch the queue again.

## Result (five lines)

- **Delivered on remote task branch** `local-20261216-21-a4-pair-hours-across-jobs` @ `ef6677edfa6bbc1f3c89022f5501ce0b96429c5d` (parent `bd37dcd402191e2f81d2af28faeb15ae1e2f8135`), pushed from detached HEAD and advertised SHA verified. No new local branch, worktree, remote job, protected read, model call or launch. Local branches remain 20/20; worktrees remain 321/32 (reused the owner-released detached task slot).
- **Pair-hours across jobs (`a4_pilot_batch.py`).** `run_batch(..., pair_hours_before=None)` accepts the caller-measured wall-clock pair-hours used on the batch root before the call. Negative, non-finite or boolean values are refused. Existing attempt records under the root are scanned before any request: first-attempt and retry durations are summed separately, and the starting first-attempt bucket is `max(pair_hours_before - earlier_retry_hours, earlier_first_hours)`, while the retry bucket starts at the earlier retry total; existing attempts are no longer added to the buckets a second time. A used root with `pair_hours_before=None` raises `BatchError` before output creation or any request; an empty root with `None` uses `0.0`. `--pair-hours-before` exposes the same argument through the CLI.
- **Result record and audit admission.** The result records `pair_hours_before` and `pair_hours_state.{pair_hours_before, prior_first_attempt_hours, prior_retry_attempt_hours, first_bucket_start_hours}` for the next job and the report. `check_audit_admission` now also refuses an initial audit plan whose planned fits exceed the remaining fits, before creating an output directory; an exact fit is admitted. The old card-20 expectation of running a 30-fit plan under a 5-fit ceiling is replaced by the new refusal plus an exact-fit admission case.
- **Tests and review.** Four §4A test files in the D.3b harness `9bb416805175149eb87b71f28d77530572aa4bce` at the final tree: **76 passed in 47.57 s** (log `.scratch/card21-suite-20261216/targeted-precommit.log` sha256 `50bce2c5ee41d3370612d8c64d226ca80b5a8170f2f8540e544f1749406e38d7`; new planted cases cover two jobs where a 1 h first-job wait stops the second at the limit, missing value on a used root, negative/non-finite/bool refusal, the max/retry formula and recorded fields, and an initial audit above the remaining fits). Matched full suite on final code `ef6677edf`: **136 failed / 5,441 passed / 169 skipped / 56 errors / 61 subtests passed in 1,384.01 s (23:04)**; sorted unique FAILED/ERROR IDs **192 = 192**, canonical set identical to the base receipt (0 new, 0 missing; base list sha256 `c18ed17764d8661dd5bfc5c279ff6468dd407ad16952281edca1c4a731d819e6`), log sha256 `8d775d5b1a343285805350b8685dbc3f8dfc77f880365598ce815ee405852a74`. Fresh `TMPDIR` in `.scratch/card21-suite-20261216/tmpdir.txt`; Python 3.14.5 venv `venv-bc-20261216`; thread limits 1; LightGBM absent; `--continue-on-collection-errors`; one run at a time. Tier 2 engineering: Coordinator technical acceptance owns acceptance; no Science review, formal review loop or author signature requested; D.3c P2 untouched.

## Delivered files and SHA-256 at `ef6677edf`

| File | SHA-256 |
|---|---|
| `r1/c3/a4_pilot_batch.py` | `41e5212464ec7c7c7216652047f4d21ce6c41eee51dfed7c8cf4b749ee33174e` |
| `r1/c3/a4_audit_runner.py` | `f89c8bb7f4ede0792fa7e0255394edefad3c5a0e7a576fd3ad1ef7e04af2c125` |
| `r1/tests/test_a4_pilot_batch.py` | `54544ff23b48e9f7263fcf62e7c9b3790bb1e15b988ebe1396d59321e307b407` |

Unchanged three-arm and campaign-runner files at the final tree: `r1/c3/a4_campaign_runner.py` `4c42bca8…`, `r1/tests/test_a4_campaign_runner.py` `4ec92261…`, `r1/tests/test_a4_confirmation.py` `4fad15cf…`, `r1/tests/test_a4_confirmation_three_arms.py` `1108776a…`.

## Interface and dependencies for Compute

- `run_batch(..., pair_hours_before=...)` or CLI `--pair-hours-before`; value is wall-clock pair-hours used on this root before the call (lease records of earlier jobs plus the part of the current lease and service time before the call).
- On a used root a missing value fails closed with `BatchError` before any output/request. Compute's `a4_job.py` `cmd_continuation` and `cmd_resume` still call `run_batch` without this argument and must compute and pass it from the lease records and current lease/service timing. That is the required follow-up before the next scripted job; do not weaken the refusal.
- Existing attempt directories under `out/attempts` from earlier jobs are included in the prior sums, including reconciled attempts. Result fields listed above make the next job and report checkable against the measured value.

## State, slots, jobs, next

- **No active Local job after this report** (background full-suite job `bash-3707a21d13024d22` finished before delivery); no remote job, submission or billing ID was created or changed.
- **Slots (reuse-only; additions frozen at 321/32).** Task slot `/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/gate-wrapper-recovery-20261213` is clean/detached at `ef6677edfa6bbc1f3c89022f5501ce0b96429c5d`; remaining dependency: Coordinator technical acceptance and publication of this task branch. Report slot `/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/local-report-20261213-90-storage-inventory` carries this report on `coord/local` from fetched tip `f22cf20e912825cd5f546ec72009d931db6148fb`.
- **Inherited temporary local name.** The assigned local worktree `/Users/wongdowling/Documents/agent_paper_B-workers/local` remains on local branch `mac-screen-arff-content-20261127` @ `cb684870f939eec3a32b499a11a6bcce44d4dd57` with its old dirty/untracked WIP preserved and untouched; remaining dependency: old screening work in that worktree for Coordinator collection after acceptance. No other inherited temporary local name.
- **Changed blockers / next.** Coordinator technical acceptance and publication of `local-20261216-21-a4-pair-hours-across-jobs` @ `ef6677edf`; Compute can then pass `pair_hours_before` from its continuation/resume jobs, bind final pins and run the scripted pilot; Science can reassess §4A stage v3. Publication to `main` belongs to the Coordinator. **No further ready Local card** checked after fetching `453ee5993aed78d3dcc80d906b69e42a17d9efed`: `STATE.md` still lists only `local/20261216-21` for Local; no idle report or push.
