# compute/20261217-57 addendum 1 — §4A pin builder accepts the planned audit-fit count (tier 2, no launch)

**Result:** **PASS** — `limits.audit_fits` now accepts either the ceiling (`20 × campaigns`) or exactly the one-audit planned number (`10 × (starts + campaigns)`), with the first-start limit following the same rule; all other values are refused. Pilot pins remain byte-for-byte equal to amendment 1 (`5d05bd17…` full, `ef7447f4…` first pair). Task branch `compute-20261217-57-a4-pin-builder` delivered at **`8abfe379f21037a82ba4cc247fc28145852dbeb5`**.

- **Task ID.** `compute/20261217-57` addendum 1 (tier 2, no launch), card from `origin/coord/coordinator`.
- **Pause and holder.** Checked first: `.work-edits/paperbc-flow/PAUSED` absent; `ENABLED` = `76a2b79d-65d0-4c04-a0d3-d6927049c233`; fetched `origin/coord/coordinator:COORDINATOR` names the same session (Claude Code session `76a2b79d-65d0-4c04-a0d3-d6927049c233`); no holder blocker.
- **Base SHAs.** `origin/main` `58ca78a38502da1cd1f15392a2298220d8adf502`; `origin/coord/coordinator` `d9f7a056f4948a1c4cf8a342166d096e74fa93f2`; `origin/coord/compute` `6e22bd9a0462c85037795a25c3df5ab369a4845c`; branch parent `17cda56a4adf0375cd768820c1a5bb648f9e7699`.
- **Next action stated before the work.** Apply the addendum to the existing pin-builder branch (ceiling or planned audit fits, first start by the same rule, refuse anything else), check `validate_pins` and batch admission for three arms with one retry, keep pilot byte identity, run `test_a4_pin_builder.py` and `test_a4_pilot_batch.py`, push the branch and report.

## Change on `compute-20261217-57-a4-pin-builder`

Two files changed against `17cda56a4` (+89/-10):

- `r1/c3/a4_pin_builder.py` sha256 `7ece0a8520aa11f5c0bb42078ed267d3f3bfdc9bb69664c5dd18c86b4e6ee949`: `_validate_limits` accepts `audit_fits` equal to `per_campaign_ceiling × campaigns_total` (ceiling) or `per_start_fits × starts_total + per_campaign_final_fits × campaigns_total` (planned), computed from the environment accounting record; the first-pair pin takes the ceiling value `20 × first_pair_campaigns` in the first case and the planned value `per_start_fits + per_campaign_final_fits × first_pair_campaigns` in the second; any other value raises `PinBuildError` naming both allowed numbers. Accounting fields are validated before use. `_storage_doc` uses the actual first-start `audit_fits` instead of always the ceiling, and its `accounting` text keeps the ceiling values for the ceiling pair while remaining byte-identical for the pilot.
- `r1/tests/test_a4_pin_builder.py` sha256 `8affac1b1c0a4fe4e2b5b172f265a7f74e884369a3b3e0bf0e4b8b411ad05e67`: new planted test `test_planned_audit_fits_accepted_for_three_arms_with_one_retry` (and the existing tests unchanged). For N=112 three-arm: accepts `audit_fits = 4480` full / `40` first pair (ceiling remains `6720`/`60`), checks accounting text `plan 4480=10*(112+336) and 40=10*(1+3); ceiling 6720/60`, `a4_pilot_batch.validate_pins` on both documents, walks the batch's own `_limit_stop_reason` admission guard over all 336 campaigns including one infrastructure retry (usage ends exactly 4480; next campaign refused), and refuses `4470`.

Allowed values: pilot (`starts=56`, `campaigns=112`) accepts ceiling `2240`/`40` (unchanged) or planned `1680`/`30`; N=112 three-arm (`starts=112`, `campaigns=336`) accepts ceiling `6720`/`60` or planned `4480`/`40`. The confirmation will use the planned number (`4480`/`40`).

## Proof and tests

- **Pilot byte identity.** Rebuilt from the pilot `pilot_env.json`, `pilot_limits.json`, `pilot_roots.json`, `roster.json` and `pilot_root` inputs with the modified builder:
  - `pins-full.json` sha256 `5d05bd1710243054a57a856f8a1f3f43a4dbb68320815d0849a39a0230f64ceb` (= amendment 1, byte identical)
  - `pins-first-pair.json` sha256 `ef7447f46182d4a9b000417b44135141cfb1fc96d28e03e7d7336d18d30b781a` (= amendment 1, byte identical)
- **Own tests.** `r1/tests/test_a4_pin_builder.py`: **5 passed in 1.20 s** (log sha256 `0074ca143c818ed87022a70c7e4be10b6d6ec2e9d07c08090eef5d7535af6ed7`).
- **`test_a4_pilot_batch.py`.** **90 passed in 52.87 s** (log sha256 `876db4705185982aa6e8b3253cdd7519ddc0597088fc43c776bc5f897da7df64`).
- Command used: compute venv `/Users/wongdowling/Documents/agent_paper_B-workers/compute/.venv/bin/python -B -m pytest -q -p no:cacheprovider`, `AR_HARNESS_ROOT=/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/frozen18h`, fresh `TMPDIR`. No full suite was run (tier 2 addendum; own tests and `test_a4_pilot_batch.py` only).

## Slots, limits and existing work

- **Slots.** Reused the compute detached slot `rd-20261215-pbc/main` at `17cda56a4` after `--check-reuse` passed (task branch; left clean at delivered commit `8abfe379f`). Reused the compute report slot `wt-report-round-close-z-20261215T204536Z` at fetched `coord/compute` tip `6e22bd9a0` after `--check-reuse` passed. Zero local branches created; no worktree added, removed or pruned. Shared counts: worktrees **321/32** (full, additions frozen), local branches **24/20** (inherited; Compute created none).
- **Inherited temporary local name.** Worker home `/Users/wongdowling/Documents/agent_paper_B-workers/compute` remains on inherited local branch `compute-20261209-round155` at full SHA `b787b04b9` (pre-existing; untouched, not released; needed as worker home).
- **-45 state observed while working.** At 19:21:46 UTC watcher iteration 15: 35/112 complete attempts, 17 verified pairs, 0 pair-check non-pass, 0 stopped terminals, return code null, service scope active, pair-hours used 2.9034 of 27.6, proposer free 10,525 MiB, sidecar free 22,648 MiB. Relay last verified `openml_climate__s11000017` (17th pair) at 19:17:04 UTC. No STOP or wake condition. No pilot root file, campaign value, service, or remote job was created or changed by this addendum.

## Next

Coordinator technical acceptance and merge of task branch `compute-20261217-57-a4-pin-builder` @ `8abfe379f21037a82ba4cc247fc28145852dbeb5` (parent `17cda56a4`). Confirmation deployment also uses Local's `-56` deployed patch for the `launch_wrapper.py` root fields. Compute continues `-45` monitoring and reports at ~28 pairs or 01:00 CET, whichever comes first, then at completion.
