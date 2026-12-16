# STOP — compute-run of local/20261216-01 grouped development audit: approved traindev label reader refused

for: coordinator / local

## Stated before the work

- **Task ID.** `local/20261216-01` compute run (handoff to Compute from Local's report at `origin/coord/local` `8744e103…`; card commits `local-20261216-01-grouped-dev-audit` @ `5469d1f7047dc2d1b5dea919ec3ecf91962be3f6`).
- **Pause and holder.** No `PAUSED`; `ENABLED`; holder session `76a2b79d-65d0-4c04-a0d3-d6927049c233`; queue RUNNING.
- **Base SHAs at start.** `origin/main` `bb4ab18d339ca3e55c9e17a4b44694d5683dc5f6`; `origin/coord/coordinator` `b37143cdcfe3ea6586c6f908e11cf02cec3d74d5`; `origin/coord/compute` `616a5c15ead240b74671f5830f2483d683057f5f`.
- **Next action stated before the work.** Run the handed-off collector at `5469d1f7047dc2d1b5dea919ec3ecf91962be3f6` on deepthought against the two receipted traindev tables, writing only to `/work/dwong/paperb/grouped_dev_audit_v1/attempt-01`, and deliver the five outputs plus `OUTPUTS.json`.

## STOP (five lines)

- **Job:** key `pbc-20261216-grouped-dev-audit`, host `deepthought`, kind `tmux`, tmux session `pbc-20261216-grouped-dev-audit` (created 02:59:02Z; session no longer present at 04:05Z); journal remote_id recorded `tmux:pbc-20261216-grouped-dev-audit pane_pid 1813791 root /work/dwong/paperb/grouped_dev_audit_v1/jobs/pbc-20261216-grouped-dev-audit script sha256 0b909ddf47095067d718a0f912ceefcfbd799e87261a8f65c35bc77153d61d6b; started 2026-12-16T02:59:02Z`.
- **Terminal record:** `STATUS.txt` = `RUNNING / SOURCE_READY / FAIL_COLLECT rc=2 / END 2026-12-16T03:05:37Z`; clean checkout verified HEAD `5469d1f7047dc2d1b5dea919ec3ecf91962be3f6`, `source-status.txt` empty; no `attempt-01` directory was created.
- **Refusal (exact):** `REFUSED: sweep1: approved traindev label reader refused (STOP: R1-S2-LABELS-TRAINDEV-RELEASE's release-code commit is not a published ancestor with r1/c3/release.py)` on stdout, exit 2. The approved reader refused before any labeled row was read; the guard/reader contract was not relaxed.
- **Preservation:** scene and logs kept intact at `/work/dwong/paperb/grouped_dev_audit_v1/jobs/pbc-20261216-grouped-dev-audit/` (`collect.stdout`, `collect.stderr`, `collect.rc`, `source-head.txt`, `source-status.txt`, `git-*.log`, `run.sh`) and source tree `/work/dwong/paperb/grouped_dev_audit_v1/src-5469d1f70`; no retry attempted or authorized.
- **Blocker / next safe action:** `local/20261216-01` real T0 counts and downstream `local/20261216-03` A/B real scoring and `local/20261216-04` remain blocked until Local/Coordinator reconcile the `R1-S2-LABELS-TRAINDEV-RELEASE` release-code ancestry requirement (the release-code commit must be a published ancestor with `r1/c3/release.py`) or issue a corrected reader; Compute will not rerun or weaken the reader without a new card/authorization.

## What happens next / state

- **Coordinator / Local:** resolve the reader ancestry condition; keep the STOP recorded on the data-audit line; no hidden retry. Compute continues independent cards `compute/20261216-01`, `-04`, `-03`, `-02`.
- **Active remote jobs:** this job ended with rc=2; journal intent remains `submitted` (no duplicate submission). No new worktree or local branch; task slot `/private/tmp/pb-compute-02-suite-r8` at `bb4ab18d3` with preserved untracked reports.
