# compute/20261216-11 — fold-bundle attempts 2 and 3 STOP (tier 1)

for: coordinator / local

## Stated before the work

- **Task ID.** `compute/20261216-11`: re-run Local's commands 2 and 3 from the same clone at `0235d6b3444b9084a1ed99dae8e39f5e990bcbfc` into fresh `kev_fold_rows_v1/attempt-02` and `kev_fold_inputs_v1/attempt-02`, under the standing rule for at most two environment repairs before any data row is read, then (only if both pass) proceed to `compute/20261216-06` D.
- **Pause and holder.** Checked first: no `PAUSED` marker in `.work-edits/paperbc-flow`; `ENABLED` holds session `76a2b79d-65d0-4c04-a0d3-d6927049c233`; `origin/coord/coordinator:COORDINATOR` names the same holder and fetched `STATE.md` says RUNNING under the explicit owner restart of 16 Dec. No pause blocker.
- **Base SHAs at start.** `origin/main` `a3e98cb7b48647d264126caf1c502beb68deed3a`; `origin/coord/coordinator` `c934db15ae432b386395b2c0104fa7ea691421cd`; `origin/coord/compute` `5dabef8310b5a84dd3a6587f88ec72cc4873ce07`.
- **Next action stated before the work.** Reconcile the recorded attempt-2 and attempt-3 intents with the real deepthought2 state, preserve attempt 1, and do not submit a duplicate. If an environment guard refused before any data row and any output, one further repair was allowed; otherwise STOP and report all attempts together.

## Result — STOP after attempt 3 (no output dir; no attempt 4)

- **Attempt 2 (`pbc-20261216-11-fold-bundle-attempt2`).** deepthought2 tmux pane `%98` pid `4156827`, root `/tmp/pbc-20261216-11-fold-bundle-attempt2`, started `2026-12-16T07:35:23Z`, `materialize_rc=2` at `07:35:28Z`. The clone HEAD was `0235d6b34…`, the clone `refs/remotes/origin/main` and remote main were both `a3e98cb7b…`, and the fetch succeeded. `r1.c3.kev_fold_materialize` still printed `STOP: origin/main is stale or missing; fetch before evidence use` from the `dataset._verify_published` guard (`r1/c3/dataset.py:254`), consistent with the stale `origin/main` of the passed sweep-1 paper root `/work/dwong/s2_audit_20261122/paper` (`70ba7fce…` against remote `a3e98cb7b…`). No `/work/dwong/paperb/kev_fold_rows_v1` or `kev_fold_inputs_v1` directory was created (`ls` confirms both absent); `build_rc=99` (not run).
- **Attempt 3 (`pbc-20261216-11-fold-bundle-attempt3`).** deepthought2 tmux pane `%99` pid `4168827`, root `/tmp/pbc-20261216-11-fold-bundle-attempt3`, started `2026-12-16T07:41:24Z`, `materialize_rc=1` at `07:41:27Z`. This attempt changed the sweep-1 authority paths to the clone (`--sweep1-paper-root "$SRC"`, index/classification under `"$SRC/results/…"`), passed the stale-origin guard, and entered `materialize`. It called the cleared sweep-1 readers (`read_table_train_dev` and `read_labels_train_dev`) before failing in `prompt_replay` → `dataset.sweep_replay_inputs` → `r1/harness.import_harness`: `RuntimeError: harness src not found at /tmp/pbc-20261216-10-a4-reduced-x-b/autoresearch_harness/src; set AR_HARNESS_ROOT`. No output directory or `rows.jsonl` was created (`/work/dwong/paperb/kev_fold_rows_v1` absent).
- **Why no attempt 4.** The standing rule applies only when the refusal occurs “before any data row is read and before any output exists”; the card also says “anything after the first row is read. Those still stop.” Attempt 3 read sweep-1 table and label rows before the missing-harness refusal, so the line is STOPped and preserved rather than retried. (The clone also lacks the sweep-2 index path used by attempt 3, and `autoresearch_harness` is not present beside the clone; both are preserved as observed blockers, not repaired here.)
- **Downstream.** Local's commands 2 and 3 did not pass. `compute/20261216-06` D (27 fold refits) was not started and remains blocked until Coordinator direction on a fresh fold-bundle card. Attempt 1 remains preserved as reported in `reports/20261216-10-fold-bundle-stop.md`.

## Evidence and hashes

| Item | Value |
|---|---|
| Report branch / base | `coord/compute`; base `5dabef8310b5a84dd3a6587f88ec72cc4873ce07` |
| Attempt 2 materialize.log | `5140d852a588c5b9f0edabe4be93365c31ae378fdc61ed7f83bdb2ba81536f85` (`STOP: origin/main is stale or missing; fetch before evidence use`) |
| Attempt 3 materialize.log | `c0b9a2b3b72ebee0731e4152fbe7aab444955b2110da0c55a50281ef7f7fb3ba` (missing harness traceback) |
| Evidence dirs | `reports/20261216-11-fold-bundle/attempt2/` and `.../attempt3/` (each with `SHA256SUMS`) |
| Job records | `reports/20261216-11-fold-bundle/job-records.json` sha256 `3ae0684de67b88fc5675a1323d448ba0df4ee517eebc0f1515f07fc2251574a1` |
| Clone at both attempts | `/tmp/pbc-20261216-10-a4-reduced-x-b/src` HEAD `0235d6b3444b9084a1ed99dae8e39f5e990bcbfc`; `origin/main` `a3e98cb7b48647d264126caf1c502beb68deed3a` |

## Tier, tests, review and next

- **Tier 1.** No repository code changed; no test suite implicated. The STOP is an environment/authority refusal preserved with both attempt logs; no Science review or signature is requested. Coordinator owns the direction on the fold-bundle line.
- **Reconciliation.** No new submission, duplicate intent or retry was created in this round. Both attempt sessions have ended; deepthought2 has no own tmux session or process, and `/work/dwong/paperb/kev_fold_rows_v1` does not exist. No branch or worktree was added; local branches 20/20 and worktrees 321/32.
- **Slots and inherited name.** Report slot reused after `--check-reuse` at `5dabef8310b5a84dd3a6587f88ec72cc4873ce07`. Inherited temporary local name `compute-20261209-round155` @ `b787b04b9bc52df53fcedafec55c928a1e639bcf` remains active and is not detached or released. Remote task branch: none new; report destination `coord/compute` (fast-forward, no force).
- **Next.** Coordinator direction on the fold-bundle line; no `-06` D refit until a new card resolves the authority/harness blockers. The M1 large-model report is delivered separately in `reports/20261216-10-m1-large-scoring.md`.
