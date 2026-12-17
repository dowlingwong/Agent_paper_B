# compute/20261217-30 — §4A final pass at 3c7628f38, and root correction after the 05:35 addendum

for: coordinator / science

## Stated before the work

- **Task ID.** `compute/20261217-30` (items A/B/C, final pass at Coordinator code commit `3c7628f38f496c9a232c00dc7ded72be15a2a25e`, branch `coord-20261217-36-a4-v5-code`; tier 2, no launch). D.3c stayed P2 and untouched.
- **Pause and holder.** Checked: `.work-edits/paperbc-flow/PAUSED` absent; `ENABLED` = `76a2b79d-65d0-4c04-a0d3-d6927049c233`; fetched `origin/coord/coordinator:COORDINATOR` names the same holder. No pause blocker.
- **Base SHAs at start.** `origin/coord/compute` `454ea6363085291ad11af1e643d2a2008eaac4ae`; report pushed as fast-forward from it.
- **Next action stated before the work.** Close the three backstop gaps, pin/dry-run/prep at 3c7628f38, one rehearsal with the new scripted cases, two real Gemma ledgers, deploy with old files kept, compact receipts, one deepthought2 digest attempt per 15 min.

## Result (five lines)

- **Backstop gaps closed and tested (tier 2).** Local interpreter `/usr/bin/python3` (realpath `/usr/bin/python3.9`, sha256 `f971a544…`) recorded in local state and used for watchdog, backstop and copy child; backstop keeps recorded services plus known token list (pid, start_ticks, pgrp, session), kills recorded services/groups and listed processes by `/proc/<pid>/stat` only, then scans in a bounded child (scan timeout is `survivors`); `start_services.sh` removes stale `allocation-token` first, backstop start record carries `allocation_token_sha256`, `a4_job.py` requires matching `A4_ALLOCATION_TOKEN` for first-pair/continuation/resume. Focused tests `a_test.py`: **42/42 PASS** (`a_test-result.json` sha256 `957b243b…`), including hanging-scan survivors, stale/missing/old token refusal, and local interpreter on both processes and copy child.
- **Pins, rehearsal, Gemma ledgers.** Fresh staging root `/dev/shm/pbc-20261217-30-staging-final2` at `3c7628f38`; prep checks 39/39 PASS; scripted rehearsal **100/100 checks PASS**, failures `[]` (`rehearsal-result.json` sha256 `a96e74a2…`), including both arms no-op edit at trial 2, inactive-key proposal on `openml_breast_w` at trial 3, lost-proposer retry attempt-01→02, forecast digests entry_count 6, real `harness_runner` one start, sealed summary refusal cases, zero real-root writes; two real Gemma ledgers PASS (`result.json` sha256 `b1bd76fc…`).
- **Deployment was executed at `3c7628f38` on deepthought `/work/dwong/pbc-20261216-19-a4` at 04:46:59Z, then corrected.** Before this round saw the Coordinator's **05:35 addendum** (fetched later, commit `fe28f0e6bcbc`), v6b deployed to `/work`, and a single deepthought2 digest attempt at 04:49:23Z verified 22/22 digests with a 63 ms `pins-full.json` cat. The 05:35 addendum instead requires the old `/work` root untouched as the `5efb54ba6` deployment and the new run root on deepthought2 local disk `/var/tmp/pbc-20261217-30-a4`. I therefore preserved the deployed 3c7628f38 files in `/tmp/pbc-20261217-30-final-deploy-v6b/deployed-3c7628f38`, restored all 16 old root files from `_superseded` (sha256sum -c old_root_sha256.txt 16/16 OK) and checked `src` back to `5efb54ba6` clean. `_superseded` gained archive copies only; nothing was deleted. The 3c d2 verification at `/work` is superseded and does not verify the new local root.
- **Changed blocker / hold.** The 05:35 addendum is an unmet binding condition for this final pass: local run root on deepthought2, wrapper durable-root check adapted to exactly `/var/tmp/pbc-20261217-30-a4`, Qwen sidecar base model (8.7 GB) and data cache copied to local disk, durable-pair copy to `/work/dwong/pbc-20261216-19-a4/campaign-copy/` relayed via the Mac stream with digest lists both sides, audit only from verified complete copy, and rehearsal planted one-byte source/copy mismatch audit refusal are **not implemented or rehearsed yet**. Hold only the final-pass deployment/rehearsal and any launch (no launch authorized); stage v5 remains with Coordinator/Science. Next action: implement the local-root final pass on deepthought2 next round and verify digests there; then `compute/20261217-35` keys-only rows after -30 is delivered.
- **Background copy DONE.** `pbc-20261217-26-kev-copy-a3`: all 27 Kev fold run directories copied to deepthought `/work/dwong/kev-fold-fits-20261217/runs` and SHA256-verified, `COPY_STATUS` = `copied / 27_runs_sha256_verified / 04:12:48Z`; `COPY_SUMMARY.json` sha256 `d5acf358724c712325df23479ee22f67c3cb58357f5a14cbcf835622aeea1184`. Session exited clean.

## Changed files / key digests

| Item | Old (`5efb54ba6`) | New (`3c7628f38`) |
|---|---|---|
| `a4_job.py` | `41f577c6…` | `45cedc41955f3ff643673d55fa8d8f778d737bfb60fae081e06084caca97457d` |
| `scripts/start_services.sh` | `c9eb3b36…` | `c4e476dcc74172ff70a35db04a96321451fcc4f363a65f78c84217391f6b4199` |
| `scripts/allocation_common.py` | `05230c4e…` | `ca7b701c15a6bc4af9971a4c46a401865968eb27a2c2aa4b1b83229917a7cd06` |
| `scripts/allocation_backstop.py` | `2e7545f4…` | `88675fcac71fb3dc88304fb0fe9ca1a29c5ed697fc5aa4a767e871e881d99bfb` |
| `scripts/pair_hours_watchdog.py` | `80c9d40e…` | `582b2ee914c71b457f6c245fa6f73f9dc1cb73516259ff05176f3e5a4621bf5b` |

- Final pins-file hashes (v6b build): full `c02c268c599191ec07a4245a968255f6d09c1c8c5f46bddc024901d246322312`, first-pair `c047cae32a5ebeacfa83a0965e94eb56c56e1b3e528dbb53ebb7a640512b0b49`. These are for the `/work` v6b build and are **not** the new local-root pins.
- Evidence hashes: `final_sha256.txt` `da50f651…`; `final_root_entries.txt` `6ae988f3…`; real prep checks `98c0f501…`; rehearsal result `a96e74a2…`; rehearsal log `a901fac9…`; Gemma result `b1bd76fc…`; `a_test` result `957b243b…`; `d2-new-result.json` `4c51ce97…`; compact `receipts.json` sha256 `6c1844492bd60258623ce014957d529a74d7ac73f8182356e8b3833c1f091b3b` (8,877 chars).
- No `r1/c3` file changed by Compute. Limits, pins, STOPs, attempts, remote jobs, gate/C1 closed reads, D.3c P2 and digits Q2 freeze preserved.

## Jobs and IDs

| Journal key | Host / kind | ID, state | Output |
|---|---|---|---|
| `pbc-20261217-30-final-atest` | deepthought / tmux | pane `%0`, pid `2968723`; rc0, 42/42 PASS | `/tmp/pbc-20261217-30-final-atest` |
| `pbc-20261217-30-final-staging` | deepthought / tmux | failed a1 copy before staging due pycache inclusion | `/tmp/pbc-20261217-30-final-staging-driver.log` |
| `pbc-20261217-30-final-staging-a2` | deepthought / tmux | pane `%0`, pid `2969720`; rc0 prep PASS | `/tmp/pbc-20261217-30-final-staging-a2` |
| `pbc-20261217-30-final-staging-a3` | deepthought / tmux | pane `%0`, pid `2978469`; rc0 fresh staging final2 prep PASS | `/tmp/pbc-20261217-30-final-staging-a3` |
| `pbc-20261217-30-final-deploy-v6` | deepthought / tmux | pane `%0`, pid `2971188`; rc1 rehearsal failed before deploy (token-order, retry-hook, entry-count test bugs; no real-root write) | `/tmp/pbc-20261217-30-final-deploy-v6` |
| `pbc-20261217-30-final-deploy-v6b` | deepthought / tmux | pane `%0`, pid `2979168`; rc0 ALL_DONE 04:46:59Z; rehearsal 100/100; deploy 3c7628f38 then restored to old root | `/tmp/pbc-20261217-30-final-deploy-v6b` |
| `pbc-20261217-30-d2-verify-a2` | worker Mac / tmux | pane `%53`, pid `94451`; old 5efb deployment state+wrapper timed out 04:27:58Z | `.rbc-compute-30/d2-verify-a2` |
| `pbc-20261217-30-d2-verify-new-a1` | worker Mac / tmux | pane `%54`, pid `72954`; rc0 verified 22/22 + cat 63 ms 04:49:23Z at `/work` (superseded by restoration) | `.rbc-compute-30/d2-new-a1` |
| `pbc-20261217-26-kev-copy-a3` | worker Mac / tmux relay | active then DONE 04:12:48Z, 27/27 verified | `/work/dwong/kev-fold-fits-20261217` |

## Slots, local name

- **Branch / slot.** Delivered on `coord/compute` from fetched tip `454ea6363085291ad11af1e643d2a2008eaac4ae` (fast-forward, no force). Report slot `/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-report-round-close-z-20261215T204536Z` reused detached after `worktree_budget.py --check-reuse` passed; no new branch or worktree. Local branches 20/20; shared worktrees full.
- **Inherited temporary local name.** `compute-20261209-round155` @ `b787b04b9bc52df53fcedafec55c928a1e639bcf` remains in the assigned worker-home worktree with old WIP untouched; remaining dependencies: Coordinator collection after acceptance/publication; no remote job now uses it.
