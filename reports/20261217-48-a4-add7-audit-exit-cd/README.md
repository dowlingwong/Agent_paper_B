# compute/20261217-48 addenda 6–9 — rehearsal result, audit CPU scope, exit tests and real-worker case (tier 2, NO launch)

for: coordinator

## Stated before the work

- **Task ID.** `compute/20261217-48` (addenda 6–9): addendum 6 candidate staging rehearsal; addendum 7A audit CPU root-cause scripts and plant (owner: Compute, no one else edits them); addendum 8B not started; addendum 9 two exit cases; real-worker case with the final scripts. Tier 2 throughout; no production start, campaign, audit fit or read on either production root.
- **Pause and holder.** Checked first and again before delivery: no `PAUSED`; holder from fetched `origin/coord/coordinator:COORDINATOR` is `Claude Code session 76a2b79d-65d0-4c04-a0d3-d6927049c233` (tmux 40); published STATE RUNNING under the owner restart; no owner pause. D.3c stays P2 and was untouched; digits Q2 freeze and D.3c STOPs preserved.
- **Base SHAs.** Report base `origin/coord/compute` `bda7e35cc3beb71feead9092d5b14f8bcf066aca`; `origin/coord/coordinator` `650d1472a6c37cd0e9cfafe6b1581a9d8dde8f53`; published rules on `origin/main` `5fc5b56d5`; candidate code commit `e65f9afeee06545f5d1305f472d3d49b93b70b4c` (not yet on main at delivery); assigned worktree HEAD `b787b04b9bc52df53fcedafec55c928a1e639bcf` with its old staged/WIP changes untouched.
- **Next action stated before the work.** Keep the running add6-v9full-a1 rehearsal as counted; fix the audit CPU bound with `allocation_scope.py` audit mode and `run_audit.sh`; run its plant; run the two addendum 9 exit cases once; run the real-worker case with the final scripts; report; refresh A/B only after the Coordinator writes "merged".

## Result (numbers first)

1. **Addendum 6 full scripted rehearsal `add6-v9full-a1` at `e65f9afee` is preserved and counted: 165 of 169, rc=1; no restart.** The four failed checks are exactly the two classes settled in addendum 9:
   - `planted_descendant_limit_enforced`: the watchdog did its work. Its local record says `status=limit_enforced`, `triggered_by=watchdog`, wrapper and 3 descendants killed in actions `TERM_wrapper`, `TERM_descendant:*`, `KILL_descendant:*`, `KILL_wrapper_after_grace`, `services_remaining=[]`, `job_descendants_remaining=[]`, 1.5 s after the deadline. Only the test's root copy timed out (`root_copy.timeout=true`; test set 1.0 s against production 10 s).
   - `fault_persist_*`: the backstop's local record in `/dev/shm/pbc-a4-wd-wjvfcruh/pair-hours-limit.json` is `status=survivors`, `trigger=watchdog_lost`, `unknown_processes` nonempty; its root copy also timed out at the test's 10 s limit. The old test required survivors at the root; addendum 9 replaced that expectation. No production defect; scripts unchanged by these test-window findings.
   - All other 165 checks pass. Evidence: `evidence/full-a1/result.json`, `run.log`, `status.log`.

2. **Addendum 9 exit case (1), `planted_descendant_limit_enforced`: PASS 3/3 in `add7-exit-desc-a3`.** Fresh fixture from the completed v9full root, final scripts; margin 50 s (leaves 30.0 s between watchdog deadline and scope cutoff; scope `RuntimeMaxSec=36 s`), `A4_WATCHDOG_COPY_TIMEOUT_SECONDS=10.0` (production value), no production root touched. Record read from **`root`** (local also present); `status=limit_enforced`, `rc=-9`, actions `TERM_wrapper`, `KILL_wrapper_after_grace`, `KILL_descendant:*`; planted pid `730995` dead; `services_remaining=[]`; `job_descendants_remaining=[]`. Harness-only attempts before the case: `add7-exit-desc-a1` failed copying the fixture (PermissionError while scanning an unreadable copied directory); `add7-exit-desc-a2` failed before the case because the copied observed fixture still declared `lease=true`, so lease_runner returned 79 (`stale-observed-*` preserved). Both logs and results are kept; the case ran once in a3.

3. **Addendum 9 exit case (2), `fault_persist`: PASS 6/6 in `add7-exit-fault-a1`.** Start-services scope record 6.8 s (`margin=3.0`, cut 1.2 s); worker ran in its own 6.8 s scope, persistent metadata faults on its pid, watchdog killed. At final cutoff `1797515656.382` the worker is dead and its own heartbeat last wrote `1797515655.945`; all proposer/sidecar/watchdog/backstop/worker gone. Root `pair-hours-limit.json` absent (`cutoff_ended_all=true`, `survivors_named=false`) satisfies the new pass rule. Evidence `evidence/exit-fault-a1/`.

4. **Addendum 7A audit CPU root cause: implemented and plant PASS 8/8 in `add7-audit-plant-a1`.**
   - New `scripts/allocation_scope.py` supports `--mode audit` (same tool, no second tool): `RuntimeMaxSec = limits.audit_cpu_hours * 3600 − audit CPU seconds already used`, read from `--prior-audit-dir` `audit_records.json` `audit_cpu.used_child_cpu_seconds` and `audit_fits_state.json` `charged_cpu_seconds` (larger when both exist), KILL, no cut subtraction; denied with STOP before any fit when remaining is not positive.
   - New `scripts/run_audit.sh` execs through that audit scope when `A4_SCOPE_UNIT` is empty and keeps the same `/proc/self/cgroup` self-check inside.
   - Plant (8.0 s allowance): scope record `mode=audit`, `seconds=8.0`, `used=0`; audit runner stopped `SIGSTOP`, guard killed `SIGKILL`, fit with busy child that called `setsid`; all four pids gone at cutoff; busy child own CPU clock max **7.751 s ≤ 8.0 s**, heartbeat stopped 0.07 s after cutoff; no scope left (`inactive`). Repeat case: prior used 3.0 s -> `seconds=5.0`. Exhausted case: used 8.0 s -> `rc=2`, exact STOP `no audit CPU allowance left`, stub never called, no scope record. Evidence `evidence/audit-plant-a1/`, diffs `evidence/diffs/`.
   - New script hashes: `allocation_scope.py` `085559713db2b5d4f3d247a330df24a856295b5157c99cb606af1fda5b3ec66c` (old `abbe5a76…`); `run_audit.sh` `ea86679352d50b7db4af6de2d8db8a8906e5b8d9f0bb49b953d51f555924e7ba` (old `b711be13…`).

5. **Addendum 7A affected real-worker case with the final scripts: PASS 19/19 in `add7-cd-a2`.** Staging root `/var/tmp/pbc-20261217-48-add7-staging` at code `e65f9afee`, final `allocation_scope.py` and `run_audit.sh`; real worker first pair COMPLETE, real `harness_runner` audit COMPLETE through the new audit scope, seal, summary `MISSING` (expected), audit directory copied to B with equal digests, no metric leak; production root untouched before/after and still at v8 pins (`fd9471318`, `allocation_scope` present). `audit_records_sha256 a1e19f1d0c2b6e4057ca65cf2c042e815928bd0dd648b36ac2445a81bd2f9d18`; stop rc 0. Attempt `add7-cd-a1` created no base directory or process (wrapper lacked `mkdir` before redirect); its journal entry is recorded and reconciled here; `add7-cd-a2` ran the case once. Evidence `evidence/cd-a2/`.

6. **Addendum 8B:** not started. No real model was started or stopped; only test fake services ran in test roots. The named gap remains for launch-card step 2 after ACCEPT and PLAN.

## Refresh status (waiting for the binding condition)

Refresh of roots A and B is **not run**: `e65f9afee` is not yet on `origin/main` and the Coordinator has not yet written "merged". Prepared and uploaded but not submitted:
- `refresh_a4_add7_a.sh` sha256 `881f734d1a32a36f4e207a072243f27c6984317d21f28d942f4fb9ff6408b17c` on deepthought2; `refresh_a4_add7_b.sh` sha256 `162d64603a5790cca451ba10c3c3ec1ca597a78062af419c0e3ab9a1e64dcbf5` on deepthought; bundle `/tmp/pbc-20261217-48-add7-bundle-a1` on both hosts; wrappers `/tmp/wrapper_refresh_a_add7_a1.sh` and `/tmp/wrapper_refresh_b_add7_a1.sh`. They deploy both changed scripts plus the unchanged final files, check old/new hashes, build/lock pins, run prep and wrapper checks, ordered manifests and digests. Only the code pin and storage stamps should change; pins on the add7 staging copy are `fc00d294…` (full) and `ff0bfa34…` (first pair).
- **Moved prep scope records (addendum 6 item 3):** root A `/var/tmp/pbc-20261217-39-a4-prep-allocation-scope-records` (3 files); root B `/work/dwong/pbc-20261217-39-a4/campaign-copy-prep-allocation-scope-records` (6 files). Both production roots now have no `lease-records` directory. New records written by the next prep checks will be moved to `…-add7-prep-allocation-scope-records` and named in the A/B refresh report.

## Jobs, journal keys and remote IDs

| Key | Host / kind | Remote ID and state | Output / evidence |
|---|---|---|---|
| `pbc-20261217-48-add6-stage-a1` | deepthought2 / tmux | pane `%0` pid `688955`; rc=0 | `/var/tmp/pbc-20261217-48-add6-staging` |
| `pbc-20261217-48-add6-v9full-a1` | deepthought2 / tmux | pane `%0` pid `688955`; rc=1, 165/169 | `/var/tmp/pbc-20261217-48-add6-v9full-a1` |
| `pbc-20261217-48-add7-audit-plant-a1` | deepthought2 / tmux | pane `%0` pid `721110`; **rc=0, 8/8** | `/var/tmp/pbc-20261217-48-add7-audit-plant-a1` |
| `pbc-20261217-48-add7-exit-desc-a1` | deepthought2 / tmux | failed before case (fixture PermissionError); rc=1 | log kept in `evidence/exit-desc-a1/` |
| `pbc-20261217-48-add7-exit-desc-a2` | deepthought2 / tmux | failed before case (stale observed lease, rc 79); rc=1 | log/result in `evidence/exit-desc-a2/` |
| `pbc-20261217-48-add7-exit-desc-a3` | deepthought2 / tmux | pane `%0` pid `730847`; **rc=0, 3/3** | `/var/tmp/pbc-20261217-48-add7-exit-desc-a3` |
| `pbc-20261217-48-add7-exit-fault-a1` | deepthought2 / tmux | pane `%0` pid `731687`; **rc=0, 6/6** | `/var/tmp/pbc-20261217-48-add7-exit-fault-a1` |
| `pbc-20261217-48-add7-cd-a1` | deepthought2 / tmux | no session/base created (wrapper redirect before mkdir); no process; reconciled | journal record only |
| `pbc-20261217-48-add7-cd-a2` | deepthought2 / tmux | pane `%0` pid `732462`; **rc=0, 19/19** | `/var/tmp/pbc-20261217-48-add7-cd-a2` |

No HTCondor job was submitted; no production root run, service, campaign, audit fit or read ran. All tmux sessions and scopes ended; no owned process remains on deepthought or deepthought2.

## Slots, local names, evidence

- **Slots/branches.** No new local branch or worktree. `worktree_budget.py` reports `321/32` (`state: full`); `local_branches.py` reports `23/20`; unchanged by this round. Report slot reused at `.compute-supervisor/wt-report-round-close-z-20261215T204536Z`, detached at `bda7e35cc3beb71feead9092d5b14f8bcf066aca` after `worktree_budget.py --check-reuse` passed (git checks passed). Inherited local name `compute-20261209-round155` @ `b787b04b9bc52df53fcedafec55c928a1e639bcf` remains untouched for Coordinator collection after acceptance/publication; remaining dependencies: card -48 acceptance/publication and the pending refresh, no live remote job.
- **Evidence.** `reports/20261217-48-a4-add7-audit-exit-cd/evidence/` with `SHA256SUMS` (48 listed files): full rehearsal result/log/status/stage, audit plant result/log, exit tests logs/results, real-worker result/log/status, script diffs, and final scripts `run_audit.sh` (`ea86679…`) and `allocation_scope.py` (`0855597…`).
- **Changed blockers.** Refresh waits only for the Coordinator's "merged" for `e65f9afee`; no pause. **Review verdict:** Coordinator technical acceptance pending; **no launch is authorized by this tier-2 work**; D.3c P2 untouched and STOPs preserved. Next: receive "merged", run refresh A then B with final scripts, move their prep-check scope records, report each with pins/digests/prep and wrapper results; then Coordinator records the stage.
