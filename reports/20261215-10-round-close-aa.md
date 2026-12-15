# Compute round close — job-b STOP reported, SGD-DL costing delivered, worktree freeze inventory delivered; no runnable Compute card; idle/blocked state

**Task ID, base SHA and next action stated before work.** Task `compute/20261213-10` round
continuation plus `compute/20261215-11` and `compute/20261215-99`. Base at round start:
`origin/main` `0a295f7b3fd0f3f314762244eb18935f8afd8eea`, `origin/coord/coordinator`
`720b060e9`→`6b8b1ab34de1f6c095677e2d6800a9aa7b29a97c` (DACBench review v1.1),
`origin/coord/compute` `7fc2c59e3`→`e3dc0531574f6117813ba9cc90eb7f7096df37c7`, planning
`d24a0159efe51d4ca382e2299a9fb592050d93fa`. Next action stated before work: poll job
`d3c-prod-r18-linux-receipts-20261215b`, report its terminal STOP, deliver `compute/20261215-11`
(SGD-DL cost/restoration spec), comply with `compute/20261215-99` worktree freeze and report
inventory TSV, then re-fetch queue and stop when no task is runnable.

## Deliveries this round

| Task | Branch tip | Result |
|---|---|---|
| `compute/20261213-10` continuation | `compute-report-20261215-10-linux-receipts-b-stop` @ `683585758d821bf352ac2cb5c1c40c9c25c3aa7c` | job b terminal STOP/FAILED at `2026-12-15T22:32:30Z`, exit 1: six focused entries PASS (222 passed, 0 skipped), roster/watchdog probes PASS; base/tip suites 100 failed+11 errors each; one new id `r1/tests/test_t1_g5_job.py::test_job_stops_and_refusals` (timestamp substring `0.81` in `job_record.deadline_epoch`; target test function byte-identical base→tip; not one of the two pre-recorded exclusions). No matched-suite receipt produced; root preserved; journal reconciled terminal. Evidence seal `8786548db47624595d71da5181ad1d7108fd4e93c97fe44b555e10829eb01997`. |
| `compute/20261215-11` | `compute-20261215-11-sgd-dl-costing` @ `b0dd4717d9a3431796057688306cc233ae451b72` | SGD-DL desk costing + checkpoint/restoration spec delivered; fresh independent read-only review **ACCEPT WITH MINORS**, all minors applied (`REVIEW.md`); evidence seal `ef27d0344861eee22ba11882ab479c1c37c5b3a8ec16c6a83940a73e7e58db5a`. No GPU run/lease/launch. |
| `compute/20261215-99` | `compute-report-20261215-99-worktree-freeze` @ `e3dc0531574f6117813ba9cc90eb7f7096df37c7` | freeze obeyed (zero new worktrees; one reused detached report slot); 386 Compute-owned registered worktrees inventoried: 243 candidate, 2 candidate-branch, 141 keep; TSV sha `4bf71ad1068d729dc8c63615983741ecd09bc81dc15477c75030348cac48c406`; manifest seal `e73b884378d9180dd77f69ce98ef521e03244b709d6903824a14fc32010cb60c`. No removals/deletions. |

All three are pushed to their own remote branches and to `coord/compute` (`e3dc05315`). Journal:
482 intents, last change this round was the terminal reconciliation of
`d3c-prod-r18-linux-receipts-20261215b` (`FAILED`, exit 1, recorded `2026-12-15T22:37:32Z`); no new
intent/job ID/submission and no active own Compute job remains.

## Idle, running elsewhere, blocked — what next round checks

- **Idle:** Compute queue has **no runnable card**. `origin/coord/coordinator` `6b8b1ab34`
  contains only the worktree-freeze card (delivered) and writer DACBench v1.1 routing; no
  `tasks/compute` card dated 20261215 remains undone. deepthought: 0 `dwong` HTCondor jobs (4
  foreign running), four TITAN X at 0 MiB; TASL-7 reachable, no tmux/own process, but GPU not
  empty (2 foreign compute apps, 11,960 MiB aggregate at 22:39Z; CPU available for an authorized
  engineering suite); TASL-2 unreachable (SSH timeout to 100.120.160.70:22); Ada SSH banner
  timeout at capture (last inventory 13 Dec, shared cards).
- **Running elsewhere (peers):** Local has card `local/20261215-04` — test-only fix for the
  second flake `test_job_stops_and_refusals` in `r1/tests/test_t1_g5_job.py`, 200× repeat and
  matched suite, branch off main `0a295f7b`, coordinator merges to main, then **Compute re-runs
  the Linux receipts** (wait for the coordinator/Local handoff card; no Compute job was submitted
  this round and none should duplicate the fixed suite). Writer has v1.1 DACBench definitions
  (design review M1–M7; SGD-DL M4/M4b/M5 may change the fork/state design and require recomputing
  epochs/root from the `-11` cost basis). No Compute remote job active; previous watchdog jobs
  b/c remain terminal (job b FAILED 06:33Z; job c DONE 07:29Z).
- **Blocked:** Linux matched-suite receipt and D.3c production pre-declaration wait on Local's
  test-only fix + main merge + Linux receipt rerun, then joint Tier-E, author report, coordinator
  signature and separate launch note; production host work additionally needs TASL-2 back and
  TASL-7 GPU empty (or a reviewed placement change; no workaround). DMA `compute/20261213-13`
  Ada half remains blocked on unsigned budget-pilot pins/Local runner. Worktree removals await
  the author's batch-removal decision; no new worktree may be created.
- **Next round:** fetch `origin/coord/coordinator`, `origin/coord/compute` and peer reports; look
  for Local's test-only fix merge/Linux receipts rerun request or a D.3c production Gate A/launch
  card; if rerunning Linux receipts, inspect host/sessions first, record intent with a stable
  name before submission, preserve attempt-a/b roots, do not duplicate jobs; re-check TASL-2
  reachability, TASL-7 foreign GPU occupancy and deepthought pool; reuse one detached report slot
  and add no worktree/branch; keep the freeze and all evidence/jobs intact.
