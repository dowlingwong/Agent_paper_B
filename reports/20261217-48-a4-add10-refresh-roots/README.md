# compute/20261217-48 addendum 10 — both roots refreshed to `e65f9afee` with final scripts (tier 2, NO start)

for: coordinator

## Stated before the work

- **Task ID.** `compute/20261217-48` addendum 10: refresh roots A and B to `e65f9afeee06545f5d1305f472d3d49b93b70b4c` with the accepted final scripts, A first; deliver pins, ordered manifest digests, deployed-file digests, prep/wrapper checks, pin diff, and proof the roots hold no output or test record. Tier 2; no start, service, campaign, audit fit or read on either production root.
- **Pause and holder.** Checked: no `PAUSED`; holder `76a2b79d-65d0-4c04-a0d3-d6927049c233` (tmux 40) from fetched `origin/coord/coordinator:COORDINATOR`; published STATE RUNNING; addendum 10 (14:59 CET) authorized this refresh before "merged" and says it is void if the suite fails. D.3c P2 untouched; STOPs preserved.
- **Base SHAs.** Report base `origin/coord/compute` `d342e356390cd1aa6bfa7527d8b73b1d884f313d`; `origin/coord/coordinator` `fee74fe5b` (addendum 10); `origin/main` still `5fc5b56d5` (candidate not on main); candidate branch `coord-20261217-51-a4-fit-tree` tip verified equal to `e65f9afeee06545f5d1305f472d3d49b93b70b4c` on both hosts. Assigned worktree HEAD `b787b04b9bc52df53fcedafec55c928a1e639bcf` untouched.
- **Next action stated before the work.** Run A refresh on deepthought2 with the prepared final bundle, move its prep-check scope records, copy the produced pins to deepthought, run B refresh, move its records, verify both roots clean, report.

## Result (five lines)

- **Pins (identical A and B; code `e65f9afee`; no staging test marker):** `pins-full.json` sha256 **`003a5eedb2dd56104a4a7e3ecb9f53a11dcdfad56775bc92227ab8b9274c314d`**; `pins-first-pair.json` sha256 **`cf3437a5ccb124e7c8e171dced25c9e25ce5d9200ef66def3f2e726a557a7219`**. `pin_diff.out` is byte-identical on A and B (sha256 `a60b39430d495a46f37ea3e5fe340d439768ae86eed240e7e7db0c1b2a7a3984`): exactly seven leaves changed per file — `code_commit` `fd94713181fc3f564bd269bd7fd29ee731fe45cd` -> `e65f9afeee06545f5d1305f472d3d49b93b70b4c`, plus the six storage stamps (`storage`/`durable_root_storage` `checked_utc`, `free_bytes`, `free_entries`); `lease_runner.sha256` and every scientific/binding field unchanged.
- **Root A `/var/tmp/pbc-20261217-39-a4` (deepthought2):** prep checks **42/42 PASS** (`errors=[]`), wrapper verify **`ok: true`**, all **25/25** deployed files match `final_sha256.txt` (including `SRC_HEAD=e65f9afee…`), ordered manifests **112 full + 2 first-pair**. New scripts deployed: `allocation_scope.py` `085559713db2b5d4f3d247a330df24a856295b5157c99cb606af1fda5b3ec66c`; `run_audit.sh` `ea86679352d50b7db4af6de2d8db8a8906e5b8d9f0bb49b953d51f555924e7ba`; unchanged final files `a4_job.py caf3b225…`, `lease_runner.py e0d2d82f…`, start/stop scripts as in the accepted report.
- **Root B `/work/dwong/pbc-20261217-39-a4/campaign-copy` (deepthought; alias `/var/tmp/pbc-20261217-39-a4`):** prep checks **43/43 PASS** (`errors=[]`), wrapper verify **`ok: true`**, all **25/25** deployed files match; its `final_sha256_check.txt` and `digests_check.txt` are byte-identical to A (sha256 `6da07e2f…` and `1198c1b3…`); same pins and same ordered row identities **112 full + 2 first-pair**. Ordered manifest digest lists (their own root path resolved) are in the evidence and differ between A and B exactly as in the v8 refresh: A `manifest_digests_full.txt` sha256 `7939104d…`, B `4c340848…`; first-pair A `38dd8d3e…`, B `8d7c9c…`.
- **Roots have no output or test record.** Both roots were checked after refresh: no `batch-output`, `audit`, `start-checks`, `lease-records`, `service-records`, `service-logs`, `r1_locks`, `forecast-digests.json`, `summary.json` or `publication-list.json`. The prep checks' scope records were moved out: A 4 files -> `/var/tmp/pbc-20261217-39-a4-add7-prep-allocation-scope-records`; B 4 files -> `/work/dwong/pbc-20261217-39-a4/campaign-copy-add7-prep-allocation-scope-records`. No launch, service, campaign or read ran on either root.

## Failed refresh attempts (all preserved; no production data touched)

| Attempt | Host | Result and cause |
|---|---|---|
| `add7-refresh-a1` | deepthought2 | **rc=0 PASS**, 42/42, wrapper ok, digests 25/25, manifests 112/2. |
| `add7-refresh-b1` | deepthought | rc=2 `STOP pins_not_supplied`: the A pin files had not yet been copied to `/tmp` on deepthought; it only created its output scaffold; root B unchanged. |
| `add7-refresh-b2` | deepthought | rc=1 `cp: cannot stat .../stage30/a4_job.py`: the add7 bundle was not yet on deepthought. It had checked out `src` to e65f9afee and made `old/` backups only; root files and pins unchanged. Restored `src` to fd947 and verified clean before retry. |
| `add7-refresh-b3` | deepthought | rc=2 `prep_checks_42_b.py` failed only `scripts_missing_job_id_refused` because the newly scope-wrapped `run_audit.sh` was not in the B prep adaptation's `scope_wrapped` set on systemd 239 (`Unknown assignment: RuntimeMaxSec=15480`). Test-side adaptation updated to include `run_audit.sh`; its 4 scope records moved to `/work/dwong/pbc-20261217-39-a4/campaign-copy-add7-prep-failed-b3-records`; old files/pins restored from `b3/old` and `src` restored to fd947 (hashes verified). |
| `add7-refresh-b4` | deepthought | rc=2 `STOP pre-existing lease-records` (the b3 prep records before recovery); it created only its output scaffold; root B still old. |
| `add7-refresh-b5` | deepthought | **rc=0 PASS**, 43/43, wrapper ok, digests 25/25, manifests 112/2. |

## Jobs, journal keys and remote IDs

| Key | Host / kind | Remote ID and state |
|---|---|---|
| `pbc-20261217-48-add7-refresh-a1` | deepthought2 / tmux | pane `%0` pid `742033`; **rc=0** |
| `pbc-20261217-48-add7-refresh-b1` | deepthought / tmux | exited rc=2 (no pins) |
| `pbc-20261217-48-add7-refresh-b2` | deepthought / tmux | exited rc=1 (missing bundle) |
| `pbc-20261217-48-add7-refresh-b3` | deepthought / tmux | exited rc=2 (prep adaptation) |
| `pbc-20261217-48-add7-refresh-b4` | deepthought / tmux | exited rc=2 (pre-existing lease-records) |
| `pbc-20261217-48-add7-refresh-b5` | deepthought / tmux | pane `%0` pid `1743344`; **rc=0** |

No HTCondor job; all tmux sessions ended and no owned process remains on deepthought or deepthought2.

## Slots, local names, evidence

- No new local branch or worktree (`worktree_budget.py` `321/32`, `local_branches.py` `23/20`, unchanged). Report slot reused at `.compute-supervisor/wt-report-round-close-z-20261215T204536Z`, detached at `d342e356390cd1aa6bfa7527d8b73b1d884f313d`, clean and `--check-reuse` passed before reuse. Inherited local name `compute-20261209-round155` @ `b787b04b9bc52df53fcedafec55c928a1e639bcf` remains untouched for Coordinator collection after acceptance/publication; remaining dependencies: card -48 acceptance/publication and any launch card; no live remote job.
- **Evidence.** `reports/20261217-48-a4-add10-refresh-roots/evidence/` with `SHA256SUMS`: A/B pins, pin diffs, prep check JSON, wrapper verifies, `final_sha256.txt` / check lists, digest checks, ordered manifest digest lists, root entries, logs/rc, failed b1–b4 logs, the updated refresh scripts and the clean-root proof note.
- **Changed blockers.** None. Refresh is delivered under addendum 10 and is void if the Coordinator's full suite fails; no start follows from it before Science ACCEPT, PLAN and the launch card. D.3c P2 untouched; no launch authorized at tier 2. Session kept free for card -45.
