# compute/20261216-23b — §4A forecast-digests publication binding takes COMMIT:PATH and requires origin/coord/coordinator containment (tier 2, NO launch)

**Task ID.** `compute/20261216-23` follow-up small change requested in the 19:20 note on the fetched card (`origin/coord/coordinator:tasks/compute/20261216-23-a4-receipts.md`). Tier 2 engineering, NO launch; D.3c remains P2 and untouched.

**Pause and holder.** Checked first: `.work-edits/paperbc-flow/PAUSED` absent; `ENABLED` names session `76a2b79d-65d0-4c04-a0d3-d6927049c233`; fetched `origin/coord/coordinator:COORDINATOR` names the same holder; fetched `STATE.md` says RUNNING under the explicit owner restart of 16 Dec. No pause blocker.

**Base SHAs at start.** `origin/main` `c08a7a648e6542b4b36797368a10e41738270b31`; `origin/coord/coordinator` `2d3efa7fbf7f2bee5beb6f2c00ec660bdfacdf66`; `origin/coord/compute` `7ccc5e768e062cdae73753ca2ee5e0f39dc625b7` (report slot reused at this tip after `--check-reuse` passed).

**Next action stated before the work.** Follow the coordinator's 19:20 note on card -23: make `--forecast-digests-commit` take `COMMIT:PATH`, make `audit` fetch and require that the commit is contained in `origin/coord/coordinator` (a commit only in the local clone is refused), focused-test the change without any real launch, deploy the operational `a4_job.py` to the durable `/work` root, and keep the Kev-fit watch moving. New clone state, new pins and the scripted end-to-end run remain gated on Local -20 reaching `main`.

## Result (five lines)

- **Change delivered.** `a4_job.py audit --forecast-digests-commit` now requires `COMMIT:PATH`; the commit must be full 40-hex and the path a clean relative file path, parsed as a blob at that commit. `audit` runs `git -C ROOT/src fetch --no-tags origin refs/heads/coord/coordinator:refs/remotes/origin/coord/coordinator`, then requires `git merge-base --is-ancestor COMMIT refs/remotes/origin/coord/coordinator`. A commit only in the local clone, a commit on an unmerged remote branch, a missing path and a directory path are all refused before any audit output or fit. The binding and summary records carry the actual published commit and path.
- **New digest and deployment.** New `a4_job.py` sha256 `a084fd1a30a0fd1809394e51bcf1ad4ba72da47fca89c4de80576fad7ef85e01` (old `05cb616def1976bc1e52e3523c4eb1beb7235c3be4f17878f5242fd5737dfecd`). Deployed atomically to shared `/work/dwong/pbc-20261216-19-a4/a4_job.py` (mode 755) from deepthought; identical sha256 verified from deepthought2. No other root file changed; no service, campaign, audit fit or launch.
- **Focused tests PASS.** Fixture `/tmp/pbc-20261216-23b-check` on deepthought used a local bare publication remote and the existing scripted root copy (no real data, service or GPU). Six negative cases refused with the expected STOP; a valid `COMMIT:PATH` contained in `coord/coordinator` passed publication/schema/digest checks and reached the pre-existing-output refusal; direct function check returned the exact commit, path, file sha256 `15482d2d…` and 5 entries; a stubbed audit runner wrote `forecast-digests-binding.json` with the exact commit/path/file sha256. Outputs and scripts are in `evidence/`.
- **Tier / review / limits.** Tier 2; Coordinator technical acceptance owns acceptance; no Science review, PLAN row, comparison, pin, limit, attempt or STOP changed. `a4_job.py` is the operational script, not repository code, so no matched full suite is warranted; focused tests cover every changed path. Report slot reused clean/detached; local branches 20/20, worktrees 321/32 (additions frozen). No new local branch or worktree.
- **Kev fits watch unchanged.** `pbc-20261216-12-kev-fits-rest26` on TASL-7 (tmux session alive, pane `%0`, pid `158058`): initial fit + 17 batch fits = **18/27** complete at 18:28:02Z, active `f2_lr1e-5_s0`; `used_gpu_s_all_fits=33157` = 9.210 GPU-h of the 20 GPU-h guard, current linear projection about 13.82 GPU-h; no failure or STOP. Selector still waits for 27/27 worker-success fits.

## Deployed change

| Item | Value |
|---|---|
| CLI | `audit <job_id> --forecast-digests-commit COMMIT:PATH [--prior-audit-dir DIR] [--campaign DIR ...]` |
| Parse | requires `:`; full 40-hex commit; clean relative path (no leading `/`, no `..`, `.`, empty component, no `\`) |
| Publication check | fetch `origin refs/heads/coord/coordinator:refs/remotes/origin/coord/coordinator` in `ROOT/src`; require `merge-base --is-ancestor COMMIT refs/remotes/origin/coord/coordinator` |
| File check | `git cat-file -t COMMIT:PATH` must be `blob`; raw bytes from `git show COMMIT:PATH`; existing schema/entry validation and exact ledger-digest match unchanged |
| Binding fields | `forecast_digests_commit` (full commit), `forecast_digests_path` (published relative path), `forecast_digests_file_sha256` unchanged in meaning |
| Old/new sha256 | old `05cb616def1976bc1e52e3523c4eb1beb7235c3be4f17878f5242fd5737dfecd` → new `a084fd1a30a0fd1809394e51bcf1ad4ba72da47fca89c4de80576fad7ef85e01` |
| Durable root | `/work/dwong/pbc-20261216-19-a4/a4_job.py` (shared `/work`; verified on deepthought and deepthought2) |

## Focused test evidence

Fixture commits: accepted publication commit `93ac9dabb970b399de5942f6bcad0c63344e4c04` (on local fixture remote `coord/coordinator`, path `reports/20261216-4a-pilot-stage-v3/forecast-digests.json`); unmerged other-branch commit `0309ca9ae6bf192a399e82b909356aa3d26206ce`; local-only commit `c53a6d2c3cd0d2a2f0a6b7694c9f493a5d46c297` (exists only in the test `src`, not on `origin/coord/coordinator`).

| Case | Result |
|---|---|
| `COMMIT` without `:PATH` | STOP `--forecast-digests-commit must be COMMIT:PATH` |
| `COMMIT:../forecast-digests.json` | STOP `PATH must be a clean relative file path` |
| local-only commit + valid path | STOP `commit ... is not contained in origin/coord/coordinator` |
| other remote branch commit + valid path | STOP `commit ... is not contained in origin/coord/coordinator` |
| accepted commit + missing path | STOP `... or path ... not found` |
| accepted commit + directory path | STOP `published forecast-digests path ... is not a file` |
| accepted commit + valid path | passed checks and stopped at pre-existing output refusal (test output dir already present) |
| direct `_read_published_forecast_digests(COMMIT:PATH)` | returned commit `93ac9dab…`, path `reports/20261216-4a-pilot-stage-v3/forecast-digests.json`, sha256 `15482d2d8113f2ac0a80c1d259ada6537bda9035ae7a9f414ac7a41f9244052e`, 5 entries |
| stubbed `audit` run writing binding | `forecast_digests_commit` and `forecast_digests_path` equal the published commit/path; file sha256 `15482d2d…`; schema `paperb_a4_forecast_digests_binding/v1` |

## State, slots, jobs, next

- **Inherited temporary local name.** `compute-20261209-round155` @ `b787b04b9bc52df53fcedafec55c928a1e639bcf` remains in the assigned worker-home worktree with old WIP preserved/untouched; remaining dependency: Coordinator collection after acceptance. No other inherited local name; no new local branch or worktree.
- **Report slot.** `/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-report-round-close-z-20261215T204536Z` was clean/detached at `7ccc5e768e062cdae73753ca2ee5e0f39dc625b7`, `--check-reuse` passed before reuse; clean after delivery except this report commit's files. Dependency: Coordinator acceptance/publication of this report.
- **Remote jobs.** No new scheduler or tmux job for this change. `pbc-20261216-12-kev-fits-rest26` on TASL-7 continues unchanged; 18/27 complete at 18:28:02Z, `f2_lr1e-5_s0` running, `used_gpu_s_all_fits=33157`, no STOP.
- **Changed blockers / next.** Local -20 task commit `85659d67c` was delivered on `coord/local` (report `f22cf20e9`) and is not yet on `main` at 18:35Z; once the Coordinator publishes it, card -23 second part proceeds: new clone state at the new `main`, new pins (`limits.audit_fits=1680` and the new audit accounting fields), dry runs, and one scripted end-to-end run as in -22 including a limit hit and an interrupted audit. The §4F selector runs after 27/27 Kev fits checked by worker success. No service start on the real root, no campaign, no audit, no protected read; D.3c stays P2.
