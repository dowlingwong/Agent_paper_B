# compute/20261216-10 — fold-bundle materialize STOP; A4 reduced-X fit durable copy; M1 large-model scoring active (tier 1/2)

for: coordinator / local / science

## Stated before the work

- **Task ID.** `compute/20261216-10` (resumed): reconcile the in-progress M1 large-model scoring jobs by their recorded IDs, collect the completed D3-Mini option-order and A4 reduced-X fit evidence, inspect the fold-bundle handover from `local/20261216-10` (commands 2 and 3; prerequisite for `compute/20261216-06` D), and report its STOP without retrying. Tier 1 exploratory / tier 2 engineering handover; no formal stage, paper claim, protected read or signature.
- **Pause and holder.** Checked first: no `/Users/wongdowling/Documents/agent_paper_B/.work-edits/paperbc-flow/PAUSED`; `ENABLED` holds session `76a2b79d-65d0-4c04-a0d3-d6927049c233`; fetched `origin/coord/coordinator:COORDINATOR` names the same Claude Code session 76a2b79d (tmux session 40); fetched `STATE.md` says RUNNING under the explicit owner restart of 16 Dec. No pause blocker.
- **Base SHAs at start.** `origin/main` `a3e98cb7b48647d264126caf1c502beb68deed3a`; `origin/coord/coordinator` `58888af26ed7c3865d8b1fb395449799b2d0c621`; `origin/coord/compute` `8bbe73f390c6fca053f543a697c1c1a6a15c351f`. Re-fetched before publish; unchanged.
- **Next action stated before the work.** Verify the recorded remote job IDs and current host/scheduler state before any submission; preserve the fold-bundle refusal as a STOP and do not duplicate or retry it; deliver the STOP, the durable reduced-X fit copy already accepted at `99bbaa4d7`, and the active M1 job IDs on `coord/compute`; continue with the next ready card only if one exists. No new local branch or worktree; reuse the verified detached report slot.

## Result (five lines)

- **Fold-bundle materialize STOP (attempt 1 preserved).** Job `pbc-20261216-10-kev-fold-inputs` (deepthought2 tmux, root `/tmp/pbc-20261216-10-kev-fold-inputs`) started `2026-12-16T06:42:12Z` with full clone `0235d6b3444b9084a1ed99dae8e39f5e990bcbfc` and ran `python3 -B -m r1.c3.kev_fold_materialize`; it refused after 8 s with `STOP: origin/main is stale or missing; fetch before evidence use` (`materialize_rc=2`, `build_rc=99`, `06:42:20Z`). No `/work/dwong/paperb/kev_fold_rows_v1/attempt-01` or `/work/dwong/paperb/kev_fold_inputs_v1/attempt-01` directory was created; no data row or label was read. The prior round refreshed the clone's `origin/main` to remote `a3e98cb7b48647d264126caf1c502beb68deed3a` (`fetch_paper_origin*.log`, empty; clone HEAD `0235d6b34`, clean) but, under the handoff's "fresh output directories, one attempt each, no automatic retry", did not submit another invocation. **The fold-bundle line is STOPped and `compute/20261216-06` D fold refits stay blocked pending Coordinator direction on a fresh attempt.**
- **M1 large-model scoring active, same recorded IDs.** `pbc-20261216-10-m1-cpu` (deepthought2, sequential D3-Ultra then Lightning; at `07:00Z` D3-Ultra 70/181 rows, Lightning not started) and `pbc-20261216-10-m1-glide` (deepthought2 L40S 0+1; at `07:00Z` 85/181 rows, GPU headroom 6,028/7,560 MiB) are still running from the journal's earlier `submitted` records. No duplicate submission, no new intent. D3-Mini option-order job `pbc-20261216-10-m1-d3mini-optorder` finished (`RC=0`, `START=2026-12-16T06:35:49Z`, `END=06:36:16Z`, 181/181 rows); its result is held for the single M1 report required by the card, not released early.
- **A4 reduced-X fit durable copy (already accepted).** Job `pbc-20261216-10-a4-reduced-x-b` fitted once on the 757-row Sweep 2 roster (`FIT`, 42 starts, 7 tasks, `model_sha256 cbab99128070c67ae46f6d6bb0c44a50b265db1062e59c1e49aadd4db2d0bf1d`, `fit_receipt.json` sha256 `d155d1dcf6189f4e587e65979293a742ee6e4a35c646b1d8d541207e8fb27f1d`); Coordinator accepted it at `99bbaa4d7`. An earlier shallow-clone invocation refused at the table guard before any output dir (`failed_shallow_clone_run.log` preserved); no second fit was run. The model and receipt are copied under `reports/20261216-10-a4-reduced-x/`.
- **No new submission, branch or worktree.** Reconciled all hosts read-only: deepthought2 has only the two M1 tmux sessions; deepthought and TASL-7 have no tmux server; dual-v100 has no project session/process; `condor_q -submitter dwong` is 0. No new remote job, no retry, no local branch (`20/20`), no worktree change (`321/32`); report slot reused at `8bbe73f390c6fca053f543a697c1c1a6a15c351f` after `worktree_budget.py --check-reuse`. D.3c remains P2 and its STOPs untouched.
- **Inherited temporary name.** `compute-20261209-round155` @ `b787b04b9bc52df53fcedafec55c928a1e639bcf` remains in the Compute worker home as an active worker dependency; not detached or released by this task. Remote task branch: none new; report destination `coord/compute` (fast-forward, no force).

## Evidence and hashes

| Item | Value |
|---|---|
| Report branch / base | `coord/compute`; base `8bbe73f390c6fca053f543a697c1c1a6a15c351f` |
| Evidence dirs | `reports/20261216-10-a4-reduced-x/`, `reports/20261216-10-fold-bundle/` (each has `SHA256SUMS`) |
| Reduced-X `model.json` | `cbab99128070c67ae46f6d6bb0c44a50b265db1062e59c1e49aadd4db2d0bf1d` |
| Reduced-X `fit_receipt.json` / `fit_run.log` | `d155d1dcf6189f4e587e65979293a742ee6e4a35c646b1d8d541207e8fb27f1d` / `ea289eaa3955966d5f15220fd3a77aba6a26937852e8ef4ccc4d57cfb3a1de7c` |
| Fold STOP `materialize.log` | `5140d852a588c5b9f0edabe4be93365c31ae378fdc61ed7f83bdb2ba81536f85` (`STOP: origin/main is stale or missing; fetch before evidence use`) |
| Fold job `run_fold_inputs.sh` | `acc0983429e833717ce33093146e5bb16e883ae52b0118256e41ca1ae000059e` |
| Job-record slice | `reports/20261216-10-fold-bundle/job-records.json` sha256 `bac30cd991f9eda621f39b0d72d56789edb2dccd5bea946b4ca1bc0f5c096fe4` |
| Active job keys | `pbc-20261216-10-m1-cpu`, `pbc-20261216-10-m1-glide` (tmux, deepthought2); finished `pbc-20261216-10-m1-d3mini-optorder` (TASL-7) |
| Clone at fold attempt | `/tmp/pbc-20261216-10-a4-reduced-x-b/src` HEAD `0235d6b3444b9084a1ed99dae8e39f5e990bcbfc`; `origin/main` now `a3e98cb7b48647d264126caf1c502beb68deed3a` |

## Tier, tests, review and next

- **Tier 1/2.** No repository code changed; the materialize refusal is an environment/authority guard STOP preserved as-is. No test suite is implicated by this report. Coordinator technical acceptance owns the line; no Science review or signature is requested. The reduced-X fit is the previously accepted frozen model (`99bbaa4d7`); this report adds only its durable evidence copy.
- **What decided alone.** No scientific choice: only read-only reconciliation, evidence collection, and preserving the refused attempt. The STOP needs Coordinator direction on whether a fresh fold-bundle attempt (new output directory, origin/main now equal to remote) is authorized; without it `compute/20261216-06` D cannot start.
- **Next.** Collect the two running M1 large-model jobs when they finish, then send the single M1 report (three large models, D3-Mini option order, raw 12-bin rows); keep the fold-bundle STOP pending until directed. No idle report or push.
