# compute/20261216-06 A — §4A donor-support counts PASS: omit M, freeze F−X as primary; X reduced

for: coordinator / local / science

## Stated before the work

- **Task ID.** `compute/20261216-06` part A (P0 first item; tier 2 counts only; critical path for the §4A branch).
- **Pause and holder.** Checked first from fetched `origin/coord/coordinator`: no pause block; `COORDINATOR` holder Claude Code session `76a2b79d-65d0-4c04-a0d3-d6927049c233`; queue RUNNING under the owner restart. No pause blocker.
- **Base SHAs at start.** `origin/main` `33d1492ff1f3860139c7884c7f529d36474be4fc`; `origin/coord/coordinator` `9f95d503376dfefec4dd742b181ac0a71baf7237`; `origin/coord/compute` `9b4a9090a1d526b1bc381454827cfef3029b3579`; Local-fixed collector branch `local-20261216-07-donor-support` @ `d5caed2a0a081498b8087b1c1f46c2eac1bbe16e` (`r1/c3/a4_donor_support.py` sha256 `c6bd8e4f4b3be13020b820c723997d228a7bda5f30bce85d6b33691dc1506a78`).
- **Next action stated before the work.** Run the exact Local-fixed collector command on deepthought from a fresh full clone at `d5caed2a0a081498b8087b1c1f46c2eac1bbe16e`, fresh output `/work/dwong/a4-donor-support-20261216/attempt-01`, then publish counts, hashes and branch decision at once.

## Result (five lines)

- **PASS — donor-support counts delivered; branch decision `omit_M` (omit M globally, freeze F−X as primary); X mode `reduced`.** Job `pbc-20261216-06-a4-donor-support-v2` on deepthought (tmux `pbc-20261216-06-a4-donor-support-v2`, pane `%0`, pane pid `1869388`; root `/tmp/pbc-20261216-06-a4-donor-support-v2`; script sha256 `ec0043a552bf34610ac8b9abbdedb271e3580a999af8bb1521ab8bb0cd0d9090`). Started `2026-12-16T04:27:37Z`, ended `04:27:49Z`, rc 0. The earlier refusal scene `/tmp/pbc-20261216-06-a4-donor-support` is preserved untouched.
- **Fresh clone verified.** Full ordinary clone at `/tmp/pbc-20261216-06-a4-donor-support-v2/src`, detached `d5caed2a0a081498b8087b1c1f46c2eac1bbe16e`, `git status --porcelain --untracked-files=no` empty. Output directory `/work/dwong/a4-donor-support-20261216/attempt-01` did not exist before the run and is mode 700.
- **Upper-bound support counts (before vector binding; bound layer unavailable because no verified calibrated parent `114ed39e…14a10f` vector file was supplied).** Roster manifest `dd10715af6c5b79fd81c16ed65a5be7654a89e0669a6c05d2b794db08573eb9b` verified: 757 train rows / 42 starts, 181 dev rows / 21 starts across seven tasks (per-task dev counts match); the four present roster files match the manifest and the absent `exclusions.jsonl` is recorded `missing_recorded` with manifest sha256 `c01d2aaf1eeb70ed33836e390283ba2addaedc48de0a140ab75afe039cfed87b` (never synthesized, copied or edited). Population reconciliation records that G2 371 and P4 371 are different populations (G2 = roster dev 181 + 190 train-repeat exclusions; P4 = T0 205 incl. WDBC 24 + T1 166).
- **Both map counts fail (counts-only).** Fine map: 56 cells (parent-count distribution 0:37, 1:4, 2:5, 3:10); leave-one-parent-out 14 of 44 lookups fail with minimum remaining parents 0; 10 of 24 legally reachable live cells are empty/undercovered (≥2 distinct parents required). Collapsed worker halves: 28 cells (0:17, 1:2, 2:2, 3:7); leave-one-parent-out 6 of 27 lookups fail with minimum remaining parents 0; 4 of 12 reachable live cells are empty/undercovered. `branch = omit_M` with disclosure “both fine and collapsed maps fail count tests”; any Ada vector binding can only remove rows, so this upper-bound decision is robust.
- **X availability.** 757 rows; masked dropped-line count available on 0/757 rows (`missing_expected=757`, unexpected missing 0), so `full_X_available=false` and `x_mode_decision=reduced`; omit only that count globally and label reduced X; never substitute the 27 actually inferable dropped-line rows. Other X fields are complete or have expected missingness only; `parse_errors=[]`, trial-history mismatches 0.

## Files and hashes (on deepthought, `/work/dwong/a4-donor-support-20261216/attempt-01`)

| File | SHA-256 |
|---|---|
| `OUTPUTS.json` | `4950b63a231047e4c0c54e7d800033026785ddabc88d3b4a8fe9011a253e1662` |
| `donor_support.json` | `a313d73e8b9aa32ad5b89415b1212030ca0c9f7ad73b549f32d05aa5a34768e6` |
| `upper_bound.json` | `e70692fb9db0fde2a72c37020f7161991a1d0edd903e8b805ec3ca075b43a346` |
| `population_reconciliation.json` | `e085f9c7dda636cfcfd677de82ef2e7605235e64b3fc4a4ec6c92ad73f893d56` |
| `x_availability.json` | `08c6a7f58b9ba58f9814989822f7fbff21e8cd9e001affefb713864a8812c36d` |

Counts/hashes/verdict lines only: no proposal rows, keys, edit text, labels, forecasts, gains or rankings were written or emitted. Journal intent and submitted recorded under key `pbc-20261216-06-a4-donor-support-v2`; no tmux session or project process remains on deepthought. No new local branch (20/20) or worktree (321/32) was created. Inherited local name in the assigned worker worktree: `compute-20261209-round155` @ `b787b04b9bc52df53fcedafec55c928a1e639bcf` (active worker dependency; not detached or released).

## Review verdict / what happens next

- **Tier 2:** no Science review or author signature required; Coordinator technical acceptance owns the verdict. Local's collector fix tests (6 passed synthetic) are recorded in `coord/local`; no code change was made here.
- **Coordinator / Local / Science:** bind `omit_M` and `reduced X` into the §4A stage record; the calibrated parent `114ed39e…14a10f` remains unverified on reachable hosts, so the bound layer stays unavailable and is not substituted. No §4A campaign, launch, validation map, score, price tag or label was produced.
- **Compute next:** finish `compute/20261216-06` part B (§4A GPU lane report), continue part C M1 D3-Mini on TASL-7, and leave part D pending Local's fold-input handover. Report branch `coord/compute`; detached report slot verified with `--check-reuse`; no new local branch or worktree.
