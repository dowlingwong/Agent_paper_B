# compute/20261217-52 C — §4A v9 candidate: real audit scope cutoff, real-worker case, root A/B refresh (tier 2, NO launch)

for: coordinator

## Task, base and stated next action

- **Task ID.** `compute/20261217-52`, part C plus the affected real-worker case and refresh of roots A and B to candidate `61499926743081aa83d500a1870dc566721a8db9` (branch `coord-20261217-53-a4-audit-stop`).
- **Pause/holder.** Checked before work: no `PAUSED`; fetched `origin/coord/coordinator:COORDINATOR` holder `76a2b79d-65d0-4c04-a0d3-d6927049c233`; STATE RUNNING. No production start, service, campaign, audit fit or read on either root.
- **Base SHAs.** Report base `origin/coord/compute` `9f5e584d074e66660c0030a9b5b2de1eb969a93f`; `origin/coord/coordinator` `adeb39b10886c2d4be28a5e0833e33e8b1755d69`; `origin/main` `1bafc9ed45a2dac46869331a7ab322ab18f0ca40`; candidate `61499926743081aa83d500a1870dc566721a8db9`. Assigned worktree HEAD `b787b04b9bc52df53fcedafec55c928a1e639bcf` with its old staged/WIP changes untouched.
- **Next action stated before the work.** Add `failed`-scope handling to `allocation_scope.py` (admit failed only if cgroup gone or `cgroup.procs` empty, else refuse; test both), run the real audit-cutoff plant on a test-roster copy at `614999267`, the real-worker case once, then refresh roots A and B as addendum 10.

## Result (five lines)

- **Script change, `allocation_scope.py` only.** `failed` units are admitted only when `systemctl --user show -p ControlGroup --value` names no cgroup or the cgroup directory is absent or its `cgroup.procs` is empty; a non-empty `cgroup.procs`, unreadable/missing file, show error or any answer other than active/failed/inactive refuses. New sha256 **`e92698a03ae039b050caf8dd6bcb40cf4d459d2cef78dd1c1d91177884d82859`** (add8 `445a72dd…`). No other script edited; `run_audit.sh` remains `ea866793…`.
- **Failed-state tests PASS 10/10 (`failed-scope-a1`).** Unit cases with a fake cgroup root: failed+cgroup missing admitted, failed+empty `cgroup.procs` admitted, failed+non-empty refused, failed+missing `cgroup.procs` refused, active refused, inactive admitted, unknown state refused, show error refused. Real systemd unit without `--collect` after `RuntimeMaxSec` answered **`failed`**, `ControlGroup` empty, cgroup absent; the new `run_audit.sh` admitted it and produced scope record `seconds=5.0`, `used_audit_cpu_seconds=3.0` (allow 8.0 − prior 3.0).
- **Real audit cutoff evidence (`cutoff-a1`, `cutoff-a2`; both preserved; postcheck PASS).** In `a1` the real audit scope `pbc-a4-run_audit-20261217T150159Z-864297.scope` (`RuntimeMaxSec=28.5`) cut a real fit: state `fits_started=1`, `charged_cpu_seconds=8.0` (mode 0600, sha `18e28686…`); one result file left only at `root/audit/test-job-52-c-cutoff-audit/scratch/a4-audit-9vl0v_88.pickle`, mode 0600 in folder mode 0700 (size 0, sha `e3b0c442…`). In `a2` the real cutoff scope `pbc-a4-run_audit-20261217T151257Z-871716.scope` (`RuntimeMaxSec=28.5`) cut during fit 8: state `fits_started=8`, `charged_cpu_seconds=13.687805` (mode 0600, sha `0cab053c…`); no result file remained, and no `a4-audit-*` existed in `/tmp` or `/var/tmp` top level or under `/tmp`. Systemd after `--collect` answered **`inactive`**; cgroup absent. Repeat after cutoff got the remainder: new scope record `seconds=14.812195`, `used_audit_cpu_seconds=13.687805` (= 28.5 − 13.687805). The `make_publication_list.sh` list (52 entries; 8 categories) has 0 forbidden files (no `run_receipts.jsonl`, `private_errors.jsonl`, `cache.jsonl`, scratch or pickle; no `audit/` paths), mode 0644, sha `d3bc1e16…`. The while-live real-systemd refusal was also rechecked with the new script in `livecheck-a1`: active scope refused rc 2 (`earlier run_audit scope is still active`), no stub call/no second record; after it ended admitted with remainder 5.0 from prior 3.0 — PASS 4/4. Production roots were untouched before/after in both attempts.
- **Affected real-worker case PASS 17/17 (`cd-a1`).** On a fresh test-roster copy at `614999267` with final scripts: real worker first pair COMPLETE, real `harness_runner` audit COMPLETE through the new audit scope, seal, summary from root A (`MISSING` expected), audit copied to copyB with equal digests, zero metric-leak hits before/after audit and summary; production root untouched and still at `e65f9afee` with previous script hashes.
- **Refresh A and B complete (A first, then B):** both roots now at src `61499926743081aa83d500a1870dc566721a8db9` with `allocation_scope.py` `e92698a0…`; identical pins **`pins-full.json` `41aca36bc1ae25013851ba228ce59607f81bf3cd1e8dddb74628fba99266bb05`**, **`pins-first-pair.json` `7c65606c638683640704c470549cc956e84a95572c92376ff4c27a3758fdb15a`** on both roots. Pin diff unchanged except `code_commit` and the six storage stamps (7 leaves; `pin_diff.out` `5118f451…`). Prep checks **A 42/42**, **B 43/43**; wrapper verify `ok: true` (A json `58ccf72e…`, B `0ab512aa…`); all **25/25** deployed files match (`final_sha256.txt` `447c8d34…`, `digests_check.txt` `1198c1b3…`); ordered manifests 112 full + 2 first-pair (A full `abadab0d…`/first `aaf4e3c6…`, B full `c35721d0…`/first `79a103da…`). Prep scope records moved out: A 4 → `/var/tmp/pbc-20261217-39-a4-add8-prep-allocation-scope-records`; B 4 → `/work/dwong/pbc-20261217-39-a4/campaign-copy-add8-prep-allocation-scope-records`. Both roots have no `lease-records`, `audit`, `batch-output`, start/service records, `r1_locks`, `forecast-digests.json`, `summary.json` or `publication-list.json`.

## Failed attempts preserved and explained

| Attempt / key | Host | Outcome and cause |
|---|---|---|
| `pbc-20261217-52-cutoff-a1` | deepthought2 | Harness failed its own timing checks (`cutoff_scope_record`, `cutoff_scope_active`, `repeat_refused_while_scope_lives`) because the audit scope started after the harness's 20 s wait under host load (load average 184); the real scope cutoff itself occurred and its result file/state were checked by `postcheck.json` (above). |
| `pbc-20261217-52-cutoff-a2` | deepthought2 | Real cutoff and repeat-after remainder worked; harness timing checks failed (`cutoff_scope_record/active/ended`, repeat-live helper timed out at 60 s before starting under load). `postcheck.json` verifies all required facts; failed-attempt files kept. |
| `pbc-20261217-52-refresh-b1` | deepthought | rc=2 `STOP pins_not_supplied` (A pins had been copied to `/tmp` under a wrong name); root B unchanged; log later overwritten by b2 because the wrapper hardcoded the b1 base/log path. |
| `pbc-20261217-52-refresh-b2` | deepthought | Prep 43/43 PASS, pins/files deployed correctly, then rc=2 at the wrapper-verify step under load (`wrapper_verify_b.json` empty); direct verify now returns rc 0. |
| `pbc-20261217-52-refresh-b3` (finish script) | deepthought | rc=0: wrapper verify `ok: true`, 25/25 digests OK, ordered manifests 112/2, prep scope records moved, root B entries clean. |

All failed-attempt outputs are retained on the hosts; evidence copies are in `evidence/`. `a1`/`a2` `result.json` retain their harness failures unedited; `postcheck.json` is a separate after-the-fact verification, not a rewrite.

## Jobs, journal keys and remote IDs

| Key | Host / kind | Remote ID and state | Output |
|---|---|---|---|
| `pbc-20261217-52-stage-a1` | deepthought2 / tmux | pane `859118`; rc=0 | `/var/tmp/pbc-20261217-52-staging` |
| `pbc-20261217-52-failed-scope-a1` | deepthought2 / tmux | pane `859884`; rc=0, 10/10 | `/var/tmp/pbc-20261217-52-c-failed-scope-a1` |
| `pbc-20261217-52-cutoff-a1` | deepthought2 / tmux | pane `860498`; rc=1 harness timing; real cutoff folded+postcheck PASS | `/var/tmp/pbc-20261217-52-c-cutoff-a1` |
| `pbc-20261217-52-cutoff-a2` | deepthought2 / tmux | pane `867286`; rc=1 harness timing; postcheck PASS | `/var/tmp/pbc-20261217-52-c-cutoff-a2` |
| `pbc-20261217-52-livecheck-a1` | deepthought2 / tmux | pane `881734`; rc=0, 4/4 | `/var/tmp/pbc-20261217-52-c-livecheck-a1` |
| `pbc-20261217-52-cd-a1` | deepthought2 / tmux | pane `887819`; rc=0, 17/17 | `/var/tmp/pbc-20261217-52-c-cd-a1` |
| `pbc-20261217-52-refresh-a1` | deepthought2 / tmux | pane `906208`; rc=0 | `/var/tmp/pbc-20261217-52-refresh-a1` |
| `pbc-20261217-52-refresh-b1` | deepthought / tmux | pane `2213065`; rc=2 STOP pins_not_supplied | `/var/tmp/pbc-20261217-52-refresh-b1` scaffold |
| `pbc-20261217-52-refresh-b2` | deepthought / tmux | pane `2213322`; rc=2 wrapper verify under load; wrapper wrote b1 path | `/var/tmp/pbc-20261217-52-refresh-b1` |
| `pbc-20261217-52-refresh-b3` | deepthought / tmux | pane `2215041`; rc=0 finish checks | `/var/tmp/pbc-20261217-52-refresh-b3` (log `/var/tmp/pbc-20261217-52-refresh-b3.log`) |

All tmux sessions and user scopes ended; no owned process remains on deepthought or deepthought2; no HTCondor job submitted. Existing failed attempts and remote directories kept.

## Key hashes and evidence

- **Candidate code:** `61499926743081aa83d500a1870dc566721a8db9` (branch `coord-20261217-53-a4-audit-stop`).
- **Deployed files (unchanged hashes):** `a4_job.py` `caf3b225…`; `lease_runner.py` `e0d2d82f…`; `scripts/allocation_common.py` `f8ae2086…`; `scripts/run_audit.sh` `ea866793…`; start/stop scripts `f8f190c1…`, `f72511a4…`, `12f30e73…`, `0dfb634b…`, `2c16cde7…`; `launch_wrapper.py` `4003b2dc…`.
- **New script:** `scripts/allocation_scope.py` `e92698a03ae039b050caf8dd6bcb40cf4d459d2cef78dd1c1d91177884d82859`; diff is `failed`-state handling only plus `CGROUP_ROOT` constant.
- **Evidence.** `evidence/` contains `scripts/` (new `allocation_scope.py`, `test_failed_scope.py`, `live_refusal_test.py`, `postcheck_c.py`, `run_test_52_c_cutoff.py`, `run_test_52_cd.py`, `refresh_a4_c_a.sh`, `refresh_a4_c_b.sh`, `finish_refresh_b.sh`), `failed-scope/`, `livecheck/`, `cutoff-a1/`, `cutoff-a2/` (including publication list), `cd/`, `postcheck.json`, `refresh-a/` and `refresh-b/` (pins, pin diff, prep, wrapper verify, digest lists, manifest digests, logs, root entries).
- **Decisions alone.** Took `a2`/`livecheck` after harness timing failures under host load without changing production scripts or pins; used a test-roster copy only; moved only prep-created scope records beside the roots; no root output existed.
- **Slots/branches.** No new local branch or worktree; report slot reused at `.compute-supervisor/wt-report-round-close-z-20261215T204536Z`, detached at `9f5e584d074e66660c0030a9b5b2de1eb969a93f` after `--check-reuse` passed. Worktree budget unchanged `321/32` (`full`); local branches unchanged `24/20`. Inherited local name `compute-20261209-round155` @ `b787b04b9bc52df53fcedafec55c928a1e639bcf` remains untouched for Coordinator collection after acceptance/publication; remaining dependencies: card `-52` acceptance/publication, no live remote job.
- **Verification status.** Tier 2 technical checks complete; **review verdict: Coordinator technical acceptance pending**; no launch is authorized by this work. D.3c remains P2, digits Q2 freeze and D.3c STOPs preserved. Next: Coordinator accepts and records the candidate/refresh; nothing starts on the roots without the applicable Science decision, PLAN row and launch card.
