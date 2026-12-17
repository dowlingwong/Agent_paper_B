# compute/20261217-27 part 2 + compute/20261217-26 — audit-environment measurement, selector STOP, copy progress (tier 2, NO launch)

for: coordinator / local / science

**No formal work, service, campaign, audit fit on the real root, or pin change.** One STOP: selector second run.

## Stated before the work

- **Task IDs.** `compute/20261217-27` part 2 (Coordinator 17 Dec continuation: audit environment and worker record; the KILL addition to the watchdog; final pins/scripted run after local -25/-26) and `compute/20261217-26` item 2 (selector second run, free now on main `7ca6d3a60`) and item 1 (copy of 27 Kev fits). D.3c stayed P2 and untouched.
- **Pause and holder.** `.work-edits/paperbc-flow/PAUSED` absent; `ENABLED` = `76a2b79d-65d0-4c04-a0d3-d6927049c233`; fetched `origin/coord/coordinator:COORDINATOR` names the same holder; fetched `STATE.md` says RUNNING under the explicit owner restart of 16 Dec. No pause blocker.
- **Base SHAs at start.** `origin/main` `7ca6d3a609baa2fd426e26f867c6360ad803cc79`; `origin/coord/coordinator` `dfdf02768`; `origin/coord/compute` `1e1aa2733871e2e69d997f7269ba1da2250aa148`.
- **Next action stated before the work.** Run the selector second time at main `7ca6d3a60` in a new attempt directory; measure the real §4A audit fit with `expected_worker`, the D.3 OpenML data cache and the four thread variables set to 1 on the chosen audit host/core set; record worker and cache tree digests; check whether `launch_wrapper.py` allows audit without a card lease; keep the Kev copy job running and untoched; prepare final pins/scripted run only after local -25/-26 on main.

## Result (five lines)

- **Selector second run is a STOP (preserved, no retry, no ranking).** `compute/20261217-26` item 2 on TASL-7 at `7ca6d3a60` (fresh clone, src `kev_fold_selector.py` sha256 `d1099421…` equal to local -23) with the same fold bundle `244b37ed…` and sidecar `ab772e7b…` / `50c2376c…`: rc 2, `STOP: fit report heldout check per_task_rps_calibrated.openml_breast_w differs from heldout predictions: 0.0008814786375275468 != 0.0008814786270761294`. No `attempt-02.json` was written; attempt 01 root and log remain untouched. Job `pbc-20261217-26-selector-a2` (TASL-7 tmux pane `%0`, pid `355524`), finished `00:46:42Z`.
- **Audit fit measurement PASS under the released environment (no metric read or reported).** On **deepthought** (chosen audit host, one host for all fits; affinity all 40 allowed CPUs), pinned worker `/ceph/dwong/r1_prepare_20261025/venv/bin/python3` / prefix `/ceph/dwong/r1_prepare_20261025/venv`, package list sha256 `a089bbf1fc7522a596631f4dd9535a18866336ff18edbbae14932106d94f16d3`, versions `{numpy 2.4.4, pandas 3.0.3, scikit-learn 1.8.0, scipy 1.17.1}`, Python 3.13.15; seven T0 tasks, three engineering seeds each (`991001–991003`, outside all registries), thread variables all 1, explicit `expected_worker`, D.3 cache staged with tree-digest check before/after: **21/21 fits ok, 0 survivors, 0 errors**. CPU mean per fit **1.580525 s**; per task mean CPU 1.494–1.698 s; projected to the plan: **2,655.283 CPU-s = 0.737579 CPU-hours for 1,680 fits** (240 per task) against the **4.3 CPU-hour** ceiling, and about **1.114 wall-hours** sequential (per-task wall projections in evidence). Job `pbc-20261217-27-auditenv-a1` (deepthought tmux pane `%0`, pid `2804101`), finished `00:57:39Z` rc 0. No card lease, no service, no real-root write.
- **Worker and cache record.** `launch_wrapper.py verify` on deepthought returned `ok: true` (controller and worker checks pass; `cpu_set_enforced: false` on deepthought, affinity all 40). Worker probe equals pins `d3.route.environment.packages` and the released audit pins (`python 3.13.15`, same four versions). Cache root `/work/dwong/screen_fix_20261127/data_cache_20261127T134927Z`, `MANIFEST.json` sha256 `1987cc004aba9ead9705788d98cf05720855c5c0977be5c8eb3404f375382c21`; `tree_digest` of `<root>/<node>/data_cache`: breast_w `c0748600…`, climate `20bae031…`, credit_approval `f8560292…`, ionosphere `d6c036c7…`, sonar `7946ab00…`, wdbc `0050c06b…` (full digests in `evidence/auditenv-a1/result.json`). Harness node `data_cache` dirs for climate/sonar contain only `.gitkeep`/`.gitignore` (different digest); the D.3 cache root above is the campaign cache source to pin.
- **Audit without card lease (card item 3).** `launch_wrapper.py` accepts `job audit` and invokes `a4_job.py` directly; neither the wrapper nor `a4_job.cmd_audit` checks services, cards, `observed.json` or a lease. Only `scripts/run_audit.sh` today wraps the call in `lease_runner.py` (card lease). Thus the audit can run without the card lease via `launch_wrapper.py job audit` under an exclusive root lock (for example `$ROOT/audit-root.lock`); no launch-wrapper obstacle stands in the way. The final `run_audit.sh` adaptation and its digest belong to the post-local -25/-26 pin/script work.
- **Kev copy continues unchanged.** Job `pbc-20261217-26-kev-copy-a2` (worker Mac tmux pane `%46`, pid `27519`; log `.rbc-compute-27/copy-a2/copy-a2.log`): **4/27 runs verified at `00:52:47Z`**, 5th run `f0-1e-5-s2` in progress since `00:53:33Z`; destination `/work/dwong/kev-fold-fits-20261217/runs`; source TASL-7 untouched. No duplicate submission.

## Per-task audit fit measurement (no metric)

| Task | Fits ok | CPU s / 3 fits | mean CPU s/fit | mean wall s/fit | projected CPU s / 240 | projected wall s / 240 |
|---|---:|---:|---:|---:|---:|---:|
| digits_mlp | 3/3 | 5.094812 | 1.698271 | 4.148733 | 407.585 | 995.696 |
| openml_breast_w | 3/3 | 4.883573 | 1.627858 | 4.266400 | 390.686 | 1023.936 |
| openml_climate | 3/3 | 4.481003 | 1.493668 | 1.638267 | 358.480 | 393.184 |
| openml_credit_approval | 3/3 | 4.813699 | 1.604566 | 1.725600 | 385.096 | 414.144 |
| openml_ionosphere | 3/3 | 4.503939 | 1.501313 | 1.603567 | 360.315 | 384.856 |
| openml_sonar | 3/3 | 4.621516 | 1.540505 | 1.640167 | 369.721 | 393.640 |
| tabular_mlp | 3/3 | 4.792491 | 1.597497 | 1.690500 | 383.399 | 405.720 |

Overall mean CPU per fit `1.580525 s`; projected 1,680 fits `2655.283 CPU-s = 0.737579 CPU-h` (< 4.3); projected sequential wall sum about 4011 s = 1.114 h. All survivors 0. No worker metric was read into this report or result JSON.

## Changed blockers / what happens next

- **Selector line now STOPped.** Attempt 02 preserved under `/home/dowling/r1_tracks/pbc-20261217-26-selector/out/` (log sha256 `2645e0e1…`, status `92226e51…`, input-digests `da4a2919…`); attempt 01 root untouched. The same precision check still refuses on `openml_breast_w` at relative difference ~1.186e-8 with the local -23 fix code; no code, input, tolerance or assertion was changed and no retry made. Coordinator/Local decide any follow-up.
- **Waiting on local -25/-26 on main.** Part 2 staging scripts (adapted to local -24) remain in `.rbc-compute-27/part2/stage`; not deployed. Final pins, dry runs, the one scripted run with planted cases (including watchdog descendant child and real `harness_runner` for at least one audited start), receipts/table old → new, and real-root deployment wait for local -25/-26 on main.
- **No new branch/worktree.** Report slot `/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-report-round-close-z-20261215T204536Z` reused detached at `1e1aa2733` after `--check-reuse` passed; local branches 20/20; worktrees 321/32 (additions frozen). Inherited temporary local name `compute-20261209-round155` @ `b787b04b9bc52df53fcedafec55c928a1e639bcf` remains in the assigned worker-home worktree with old WIP preserved; dependency: Coordinator collection after acceptance.

## Jobs and hashes

| Item | ID / state | Evidence (sha256) |
|---|---|---|
| Selector second run | TASL-7 tmux `pbc-20261217-26-selector-a2`, pane `%0`, pid `355524`; DONE rc 2 STOP | `selector-a2/attempt-02.log` `2645e0e1510a0858567fb697709f4cb2f77b4a5c335ca658b5168e374b1fc88f`; `status.log` `92226e511249ca6dfc971dbc94b7a88a0064e67ebf469507b5233b7bda3d7cf7`; script `f857fdbf…` |
| Audit fit measurement | deepthought tmux `pbc-20261217-27-auditenv-a1`, pane `%0`, pid `2804101`; DONE rc 0 | `auditenv-a1/result.json` `032c925d43efdae3e5a99b8df4a0f0d23452c360238e913273aa9b7b9fa465f9`; `launch_wrapper_verify.json` `a4224a06…`; measure script `b88ba7aa…`; wrapper script `7b839f04…` |
| Kev copy (existing) | worker Mac tmux `pbc-20261217-26-kev-copy-a2`, pane `%46`, pid `27519`; ACTIVE 4/27 at 00:52:47Z | `.rbc-compute-27/copy-a2/copy-a2.log` |

Tier 2 engineering/scratch; Coordinator technical acceptance owns acceptance; no Science review, PLAN row, signature, limit, pin, STOP exception or protected read was changed.
