# compute/20261216-20 — lease wrapper signal/lifetime fix and deepthought2 tests (tier 2, NO launch)

for: coordinator / science

## Statement

- **Task ID.** `compute/20261216-20` (P0; tier 2 engineering, NO launch). `-19` items 3 and 4 accepted; this closes item 1 and item 2 of card -20.
- **Pause and holder.** Checked first: `.work-edits/paperbc-flow/PAUSED` absent; `ENABLED` names session `76a2b79d-65d0-4c04-a0d3-d6927049c233`; fetched `origin/coord/coordinator:COORDINATOR` names the same holder; `STATE.md` says RUNNING under the explicit owner restart. No pause blocker.
- **Base SHAs at start.** `origin/main` `974f215c081b0fa46dbe215d45f17586ca9c52ef`; `origin/coord/coordinator` `ab4b61cfa8c8c9fa89aea5806ed991121c6e421e`; `origin/coord/compute` `b2edf162623b89d7257b2c3855fd471cbf325532` (report slot at this tip).
- **Next action stated before the work.** Finish card -20 items 1–2: fix the lease wrapper lifetime/signals, run the seven Linux cases on deepthought2 with fake `nvidia-smi`, record every attempt, and report; no launch.

## Result (five lines)

- **Lease wrapper fixed and tested PASS on deepthought2.** `lease_runner.py` sha256 `9e00c86d6727c6c16a82169f113f9384456339de4176374b256ee7ffbcb8a201` wraps the command in its own session under a guardian with `PR_SET_PDEATHSIG=SIGUSR1`; wrapper SIGTERM/SIGHUP/SIGINT are forwarded to the command process group, waited out, then locks released and the exact at-rest record restored; wrapper SIGKILL wakes the guardian, which forwards SIGTERM, escalates to SIGKILL after grace, and reaps the command group; a stale `lease: true` record is refused at the next start and preserved unchanged.
- **All seven cases PASS on deepthought2 (Linux, fake nvidia-smi, no GPU, no service).** `normal_end`, `command_fails`, `sigterm_wrapper`, `sigint_wrapper`, `sighup_wrapper`, `sigkill_wrapper`, `second_wrapper`: after each, no command/child process remains, both locks are free (or still held while the first wrapper runs), `observed_path` is restored to at-rest bytes or left as the stale running record after SIGKILL and refused/preserved on next start. `results_a5.json` sha256 `a93a6fa33f66107c90be6dc2b7bf4a83d07f998eee1e0a59a38ad60532dde353`; test script sha256 `33a6abed1541e43463e5d9eac194756f922086a8eb99eb442fd1fbb3680feac4`; job `pbc-20261216-20-lease-signals-a5` on deepthought2 (tmux pane `%137`, pid `1863262`, root `/tmp/pbc-20261216-20-lease-signals-a5`), exit 0.
- **Test-harness fix only (no wrapper change after attempt 4).** Attempt 4's wrapper (`9e00c86d…`) passed 6/7; its `sigkill_wrapper` check read only `stderr` while the test log combined stdout/stderr, so the correctly stderr-printed STOP was missed. Changed the check to `out2["stdout"] + out2["stderr"]` (test digest `33a6abed…`); final attempt 5 then passed 7/7. Attempts 1–4 on deepthought (fallback while deepthought2 `/work` NFS stalled) are preserved: a1 deadlock, a2 signal handling, a3 blank log, a4 test-harness read; no wrapper behavior changed between a4 and a5.
- **Correction recorded.** The `/ceph/dwong` limit counts files and directories together (`ceph.dir.rentries`), not `rfiles`; no effect on the `/work/dwong/pbc-20261216-19-a4` root. No launch, no service, no campaign, no reservation, no protected read; D.3c P2 untouched; all STOPs and pins preserved; no new local branch or worktree.

## Evidence

Files under `reports/20261216-20-lease-signals/`:

| File | SHA-256 |
|---|---|
| `lease_runner_v1_reference.py` (pre-fix reference, -19) | `886f5a010f7378a15561522ac642bedf4448f2096711d49e54d0ff59128445c4` |
| `lease_runner.py` (final, in pins) | `9e00c86d6727c6c16a82169f113f9384456339de4176374b256ee7ffbcb8a201` |
| `test_lease_runner_deepthought2.py` (final) | `33a6abed1541e43463e5d9eac194756f922086a8eb99eb442fd1fbb3680feac4` |
| `results_a5.json` (deepthought2 PASS 7/7) | `a93a6fa33f66107c90be6dc2b7bf4a83d07f998eee1e0a59a38ad60532dde353` |
| `run-a5.log` | `698c73ff6afc36ec519a53d7e312e0bafcf11479e4e6cf8651935ff12304359f` |
| `exit_code-a5` | `9a271f2a916b0b6ee6cecb2426f0b3206ef074578be55d9bc94f6f3fe3ab86aa` |
| preserved deepthought attempts 1, 2, 4 results | in directory and `SHA256SUMS_evidence.txt` |

## Tier, next, state

- **Tier 2 engineering; no Science review or extra signature.** Coordinator technical acceptance owns acceptance. The wrapper digest is used in the final pins for card -21.
- **What decided alone.** Test-harness combined-log assertion for stale refusal; final test run on the pinned deepthought2 host rather than the deepthought fallback. No comparison, limit, pin value, protocol or STOP changed.
- **Remote/local state.** Final job `pbc-20261216-20-lease-signals-a5` terminal (exit 0, tmux pane `%137`); journal intent/submitted preserved. Earlier fallback attempts remain on deepthought `/tmp/pbc-20261216-20-lease-signals/`. Report slot reused at `b2edf162623b89d7257b2c3855fd471cbf325532` after `--check-reuse`; local branches 20/20; worktrees 321/32 (additions frozen). Inherited temporary local name `compute-20261209-round155` @ `b787b04b9bc52df53fcedafec55c928a1e639bcf` remains for Coordinator collection after acceptance. **Next:** card -21 uses this wrapper digest; Kev fits continue; selector waits 27/27.
