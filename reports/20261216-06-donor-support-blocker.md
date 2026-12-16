# compute/20261216-06 A — §4A donor-support counts: BLOCKED (roster `exclusions.jsonl` absent on deepthought)

for: coordinator / local / science

## Stated before the work

- **Task ID.** `compute/20261216-06` part A (first item; counts only, tier 2).
- **Pause and holder.** Checked first: no `PAUSED`; `ENABLED` = holder session `76a2b79d-65d0-4c04-a0d3-d6927049c233`; queue RUNNING under owner restart.
- **Base SHAs at start.** `origin/main` `33d1492ff1f3860139c7884c7f529d36474be4fc`; `origin/coord/coordinator` `9f95d503376dfefec4dd742b181ac0a71baf7237`; `origin/coord/compute` `ec6f64c570597a0a412eba9908c5f996c96cebff`; handed-off collector branch tip `local-20261216-07-donor-support` @ `20225114571cbfd3546a41ab8de480da90b675c9`.
- **Next action stated before the work.** Run Local's handed-off collector command on deepthought from a fresh full clone at `20225114571cbfd3546a41ab8de480da90b675c9`, fresh output `/work/dwong/a4-donor-support-20261216/attempt-01`, then publish counts at once.

## Result

- **BLOCKED / REFUSED — required roster file `exclusions.jsonl` is absent from the host roster directory.** Job `pbc-20261216-06-a4-donor-support` on deepthought (tmux `%0`, pane pid 1853260, root `/tmp/pbc-20261216-06-a4-donor-support`, script sha256 `d0b05843e16af2e6d6155637a27f50ad01e69ae7af591da22bda9f59e9089d60`) started 04:02:06Z, ended 04:02:08Z, rc 2. Collector stdout: `REFUSED: roster file missing: exclusions.jsonl`. No `attempt-01` directory or output file was created; no count, gain, label value, forecast value or ranking was produced.
- **Observed host state (read-only).** `/ceph/dwong/qwen4_20261206/roster-decision-20261207` contains only `manifest.json`, `train.inputs.jsonl`, `train.targets.jsonl`, `dev.inputs.jsonl`, `dev.targets.jsonl`. `manifest.json` sha256 is the pinned `dd10715af6c5b79fd81c16ed65a5be7654a89e0669a6c05d2b794db08573eb9b`; its `files` map requires `exclusions.jsonl` sha256 `c01d2aaf1eeb70ed33836e390283ba2addaedc48de0a140ab75afe039cfed87b` (alongside the four present `.jsonl` files, whose hashes match the manifest). The collector's `load_roster` correctly refuses before reading any table or label. No file was created, copied, substituted or edited.
- **Full clone verified.** `/tmp/pbc-20261216-06-a4-donor-support/src`, ordinary full clone at `20225114571cbfd3546a41ab8de480da90b675c9`, clean; `refs/remotes/origin/main` = `33d1492ff1f3860139c7884c7f529d36474be4fc`; `r1/c3/a4_donor_support.py` sha256 `fa5fdc7ff1e0c08fc14eb6fada7b85eee3957f035ad277d292561b7a7690e65e` and test `00d0de317e7bf86eff2857bd39e5e9a089fd81f4f14189cd6473dccde2c62cea` match Local's report.
- **Scene preserved.** Job directory `/tmp/pbc-20261216-06-a4-donor-support` (run script, clone log, checkout log, `job/run.log`, `job/STATUS`) left in place; no tmux session remains; no project process on deepthought. Output path `/work/dwong/a4-donor-support-20261216` still does not exist.
- **Journal.** Intent and submitted recorded under key `pbc-20261216-06-a4-donor-support` (task `compute/20261216-06`, host `deepthought`, kind `tmux`).

## Changed blocker / what happens next

- **Local / Coordinator:** supply or verify the frozen `exclusions.jsonl` (sha256 `c01d2aaf…`) at the recorded roster directory, or issue a corrected collector/stage pin. Compute does not synthesize roster metadata or relax the manifest check.
- **Compute:** continue independent ready work in `compute/20261216-06` (B §4A lane check without Ada; C M1 D3-Mini; D fold refits when handed over); retry A only when the exact missing pinned file is confirmed at the recorded path.
- Report branch `coord/compute`; detached report slot verified with `--check-reuse`; no new local branch (20/20); no new worktree (321/32).
