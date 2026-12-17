# compute/20261217-42 addendum 4 — §4A v7 refresh and rehearsal prepared (tier 2, NO launch)

for: coordinator

## Stated before the work

- **Task ID.** `compute/20261217-42` addendum 4: prepare the refresh, the tests with the new point 3/4 plants, and the new audit gate's complete/incomplete cases; the merged commit is named later. Tier 2 only; no production root refreshed, no service, campaign, audit or read started on a production root; D.3c stayed P2 and untouched.
- **Pause and holder.** Checked first and again before reporting: no `.work-edits/paperbc-flow/PAUSED`; `ENABLED` and fetched `origin/coord/coordinator:COORDINATOR` name holder `76a2b79d-65d0-4c04-a0d3-d6927049c233`; published STATE RUNNING. No blocker.
- **Base SHAs.** `origin/coord/compute` `bf46bdc13933b9a8347daeb2c815c05dc8789676`; `origin/coord/coordinator` `1cda47a675fd54b961286774fb5a5b0412b6cc86`; research `origin/main` `9b76db62df8030819e955a29bfd2f4278b797ee1`; production roots A/B still at code `137dadabdb5e2ea91712a35143f444ee1f440932` with the addendum-3 four files NOT yet deployed. Assigned worktree HEAD `b787b04b9bc52df53fcedafec55c928a1e639bcf` with its old staged/WIP changes untouched.
- **Next action stated before the work.** Prepare `refresh_a4_v7_a.sh` / `refresh_a4_v7_b.sh` / `stage_rehearsal_a4_v7.sh` and the updated full/AB/CD test scripts including the point 3 gate and point 4 plants, run affected tests on synthetic copies only, and report; do not refresh the roots until the Coordinator names the merged commit.

## Result (five lines)

- **Refresh scripts ready and parameterised by the full merged commit.** `refresh_a4_v7_a.sh` (deepthought2 root A), `refresh_a4_v7_b.sh` (deepthought root B, receives A's byte-identical pin files), `stage_rehearsal_a4_v7.sh` (fresh rehearsal copy of refreshed root A), and `check_pin_diff.py` (refuses any changed pin leaf outside `code_commit`, `storage.{checked_utc,free_bytes,free_entries}` and `durable_root_storage.{checked_utc,free_bytes,free_entries}`). Each verifies the old four-file hashes, checks the new commit is contained in fetched `origin/main`, installs exact addendum-3 files `c60630f6…`, `08ec6b13…`, `ac36b7a4…`, `f04ae85c…`, rebuilds pins, runs dryruns, prep checks and wrapper checks, and writes final digest/manifest lists.
- **Tests include the new plants and the new gate in complete and incomplete cases.** The full script now runs `p3_test.py` (16 checks: complete preflight/seal/summary pass, `--campaign` subset refused, omitted pair / failed attempt / superseded attempt / missing or failed pair check / wrong binding / duplicated observation / F runs in X / extra cache key / duplicate campaign record all refused before any N) and `p4b_test.py` (17 checks: tri-state `/proc`, failed listing, unreadable metadata/owner/environ, unknown own process, other-user absent, fault-once clean, fault-persist `survivors`, normal shutdown clean). Its real-harness one-start audit check uses pins whose admissible set is exactly the first-pair arms and restores the full pins afterwards, because point 3 now refuses a narrowed `--campaign` set.
- **Affected tests on synthetic copies PASS.** `p3_test.py` 16/16 with the new `a4_job.py`; `p4b_test.py` 17/17 with the new allocation files; updated AB cases 17/17 including two fresh controller-stopped pairs (`controller_stop_pair_check_pass` and `controller_stop_second_pair_check_pass`). Full prep rehearsal on the old `137dadabd` staging: **PASS 161/161 on prep `-a3`** (125 original full-rehearsal checks + 35 addendum-4 p3/p4b checks merged into the run + pin-restore check; failures `[]`; prep `-a2` was 160/161 with the single pin-restore-check bug fixed in `run_test_42_full.py`).
- **Production roots and existing work untouched.** Root A `/var/tmp/pbc-20261217-39-a4`, root B `/work/dwong/pbc-20261217-39-a4/campaign-copy` and alias `/var/tmp/pbc-20261217-39-a4` still have the old `a4_job.py` `a205eccd…` and old `allocation_common.py` `0184f555…`; no output directories or receipts were written there. No new local branch or worktree; local branches remain 21/20 and worktrees 321/32.
- **One failure preserved and fixed before reuse.** Prep full attempt `pbc-20261217-42-add4-prep-full-a1` stopped in setup before any service or campaign because the refreshed wrapper runner did not copy `deploy/shim/sitecustomize.py`; its scene and log are preserved, the runner script was fixed, and attempt `-a2` is the one reported below. No production state or job ID was overwritten.

## Prepared files (sha256)

| File | sha256 |
|---|---|
| `refresh_a4_v7_a.sh` | `2458c0d772067d59c57ff0b5b01fb9c3e80d62a40cb4d90cb116063a1a09b12f` |
| `refresh_a4_v7_b.sh` | `17f1d52e5d8f7dfc3ca899aec59e28d99d6974fd2ff4fbe079467fbfde72f2f1` |
| `stage_rehearsal_a4_v7.sh` | `9c52ed43e659744307561a13e0bcbbcf7afa122216642943091804c87eabcc21` |
| `check_pin_diff.py` | `fa082986729b742b319210feea311287ee0782caea8fdf5d7302a4cc16af7498` |
| `run_scripted_42_full.sh` | `44c23bebc3a91035a1085ff720c9dac18c319cd5e650263273edef82c1e0a10e` |
| `run_test_42_full.py` | `129db83f509eed1af244950e8528bc6ab66b43b917dd9fa67980922846056523` |
| `run_test_42_ab.py` | `154299d3d2652cd372112d0554df834ac3d6a816a16584486b0d348ecd7c73de` |
| `run_test_42_cd.py` | `9f642b8392a4d66c8da225f3c0992b315027a93ec0b8369801b9881076fde1c7` |
| `run_ab_add4.sh` | `1f7b551fdc39256c2a4afb3ebae6f8fdcb090c801d9962c59080f369faef604f` |
| `run_cd_add4.sh` | `84223cc73b335716cbe73f05cbb7068ea7bee116fd961064e8d1a66cda8e9d4f` |
| `tests/p3_test.py` | `12cccb34dfdc9df492cad97ef619bc71eb64bcf9c66630f1ec14229815323ce7` |
| `tests/p4b_test.py` | `72ff39bf37aa19fdfb293ecc76ed1f1524b379d6a95f8e7dd7191104af49c6e7` |
| `tests/make_fixture.py` | `399137b9ddcba1688c448053f0736afe7e618c49eb1b9585a77908d02a7a5123` |

The four candidate files are the accepted addendum-3 files: `a4_job.py` `c60630f6d0231b4407ccfec779f15bdd4c1640ea99a77cb68d5828084cd5498e`; `scripts/allocation_common.py` `08ec6b13503c697dbfc73a06ed883e9e4f34b85fc4082309c21493fd5013cc35`; `scripts/allocation_backstop.py` `ac36b7a4ed67fda2544a0185eae90e212c6734e447d73fad7bcbe06755236872`; `scripts/pair_hours_watchdog.py` `f04ae85caf7398b29448134c213513c9e65e82d5a64e6e998d41fc45e83294b1`.

## Test scripts updated

- **Full rehearsal (`run_test_42_full.py`).** Adds the addendum-4 point 3 and point 4 plant suites (`p3_test.py`, `p4b_test.py`) to the completed throwaway rehearsal root and merges their checks under `add4_p3_*` and `add4_p4b_*`; uses first-pair-scoped test pins for the one-start real-harness audit check and restores the saved full pins (hash-checked) before summary.
- **AB cases (`run_test_42_ab.py`).** Copies the four new files into the test root; adds a stored pair-check assertion for the original controller-stop pair and adds a second fresh controller-stopped pair (`out-controller-stop-2`) with one arm `stop`, one arm `worker_runs`, both terminals `COMPLETE` and pair check pass. The prior 13 checks remain.
- **CD cases (`run_test_42_cd.py`).** Copies all four new files into the test root; removes the old code-commit/A4 hardcodes in favour of the bundle/root commit and four-file hashes; checks both refreshed production roots still have the four new files and no output directories.
- **`p3_test.py` / `make_fixture.py` / `p4b_test.py`.** Path-parameterised with env (`A4_P3_SRC_ROOT`, `A4_P3_STAGE_SRC`, `A4_P3_STAGE_SCRIPTS`, `A4_P3_FIXTURE_TOOL`, `A4_P4B_STAGE_SCRIPTS`), optional `A4_TEST_RESULT_JSON`; all original checks retained.

## Jobs, journal IDs and tests

| Key | Host / kind | Remote ID and state | Output |
|---|---|---|---|
| `pbc-20261217-42-add4-prep-full-a1` | deepthought2 / tmux | pane `%0` pid `218361`; **failed rc=1** before any service (missing shim copy in runner) | `/var/tmp/pbc-20261217-42-add4-prep-full-a1`, `-ctl`; preserved |
| `pbc-20261217-42-add4-prep-full-a2` | deepthought2 / tmux | pane `%0` pid `219808`; **failed 160/161** (only old pin-restore check; all 35 addendum-4 plant checks passed) | `/var/tmp/pbc-20261217-42-add4-prep-full-a2`, `-ctl`; preserved synthetic root |
| `pbc-20261217-42-add4-prep-full-a3` | deepthought2 / tmux | pane `%0` pid `295570`; **DONE rc=0 PASS 161/161, failures `[]`** | `/var/tmp/pbc-20261217-42-add4-prep-full-a3`, `-ctl`; synthetic root only |

Foreground synthetic tests (not remote submissions, no journal intent): `p3` in `/var/tmp/pbc-20261217-42-add4-prep/p3` **16/16 PASS**; `p4b` in `/var/tmp/pbc-20261217-42-add4-prep/p4b` **17/17 PASS**; AB prep in `/var/tmp/pbc-20261217-42-add4-prep-ab-a3` **17/17 PASS**. All used test seeds only and synthetic roots; production roots were read only after the runs to confirm the four files, src HEAD and absence of output dirs were unchanged (record in evidence).

- **Evidence.** `reports/20261217-42-a4-v6-addendum4-prep/evidence/` with `SHA256SUMS` sha256 `2ddff63902e8916140dae67dd407ac708ebb13113e6e5a87237e102b82976571` (36 files: prepared/updated scripts and tests, candidate four files, p3/p4b/AB results, full prep a1 failed + a2/a3 results and logs, production-root state). Synthetic tests only; no outcome value exists.

## Next after the Coordinator names the merged commit

1. Run `refresh_a4_v7_a.sh NEW_COMMIT OUT_A BUNDLE` on deepthought2, fetch its pin files/receipts, then run `refresh_a4_v7_b.sh NEW_COMMIT OUT_B BUNDLE PINS_FULL PINS_FIRST` on deepthought. Confirm A/B pin hashes, allowed-only `code_commit` + storage pin-field diff, prep counts, wrapper checks and ordered manifest digests.
2. Run `stage_rehearsal_a4_v7.sh /var/tmp/pbc-20261217-39-a4 NEW_STAGING NEW_COMMIT` on deepthought2 (fresh staging, no production output).
3. On deepthought2 run the full rehearsal (`run_scripted_42_full.sh`), AB cases (`run_ab_add4.sh`) and CD cases (`run_cd_add4.sh`) against `NEW_STAGING`, all with test seeds only, then deliver one report with receipts, hashes, job IDs and any failed attempts.
4. No launch, service, campaign, audit or read on a production root is authorized by this preparation; stage v7 still needs its exact Science ACCEPT and launch card.

## Slots, local name and next

- **Slots / local name.** No new local branch or worktree (local branches 21/20, worktrees 321/32, additions frozen). Report delivered from the released detached slot `/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-report-round-close-z-20261215T204536Z` after `worktree_budget.py --check-reuse` passed, pushed detached `HEAD:refs/heads/coord/compute` without force. Inherited local name `compute-20261209-round155` @ `b787b04b9bc52df53fcedafec55c928a1e639bcf` remains untouched for Coordinator collection after acceptance/publication; remaining dependencies: this addendum-4 preparation report, the merged commit naming, the root refresh and v7 rehearsal, and the exact stage approval before any launch.
- **What we decided alone.** Kept root A/B refresh read-only-free until the commit is named; used a fresh staging path for rehearsal; added the second controller-stopped pair to AB and kept the p3/p4b plants inside the full rehearsal; used first-pair-scoped test pins for the one-start real-harness audit check so the new non-narrowing gate is exercised as accepted. **Next:** Coordinator names the merged commit in task `-42` addendum 4; Compute runs the refresh and one rehearsal pass and reports in one record.
