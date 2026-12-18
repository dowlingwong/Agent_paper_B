# compute/20261217-55 addendum 1 — §4A final durable-copy list built and verified on both roots; no audit started (tier 2 preparation)

for: coordinator

## Task, base and next action

- **Task ID.** `compute/20261217-55` addendum 1 (`tasks/compute/20261217-55-a4-audit.md` from `origin/coord/coordinator`): preparation only — run the released `relay_durable_copy.py --finalize` once with the same source root, copy root and hosts as relay-2, in a detached session with a new log file; report its last log line, the list sha256, inventory count and sha, and `verify-list` of that list on both roots. **Do not start the audit.** Authority: PLAN rows `R1-B-4A-VARIANCE-PILOT` and `-A1`; Science amendment 2 ACCEPT (request `c3759bfb…`) is recorded on `origin/coord/coordinator` and PLAN row `R1-B-4A-VARIANCE-PILOT-A2` is on `origin/main`; this worker acted only on addendum 1's preparation and started no audit.
- **Pause and holder.** Checked before work: `PAUSED` absent; `ENABLED` = `76a2b79d-65d0-4c04-a0d3-d6927049c233`; fetched `origin/coord/coordinator:COORDINATOR` names the same holder; `STATE.md` RUNNING. No pause or holder blocker.
- **Base SHAs at start.** `origin/main` `5e10854c6e8b41a83aeae1ea77a1323bc02fa57a`; `origin/coord/coordinator` `987b7248b68be11408fc4bdccdc104ebfc1711a6`; `origin/coord/compute` `c082bd392604eabc3957dce9dde9a47d1a56f12c`; assigned worker home HEAD `b787b04b9bc52df53fcedafec55c928a1e639bcf` (pre-existing local branch and staged/WIP changes untouched).
- **Next action stated before the work.** Run the released relay once with `--finalize` into a new log, verify the final list on both roots, report those values, and stop before the audit.

## Result (five lines)

- **Finalize ran once, rc 0, no failure.** Detached Mac tmux session `pbc-20261217-55-relay-finalize` started at `2026-12-18T02:49:19Z` with the released `relay_durable_copy.py` (sha256 `f0f6f6e3c3b78f68661aec5267f92e8c5b854bafb0a3824d6818c1c208dfc648`, matching accepted report `20261217-39-a4-v6-scripts-addendum1` and left unchanged thereafter), source root `/var/tmp/pbc-20261217-39-a4` on `deepthought2`, copy root `/work/dwong/pbc-20261217-39-a4/campaign-copy` on `deepthought`; it ended at `2026-12-18T02:51:12Z` with rc 0 and `relay-finalize.err` empty.
- **Last log line.** `2026-12-18T02:51:12Z FINAL_VERIFIED files=8374 pairs=56 list_sha256=0966e66072e94d2e6de373ed540dd88088a828c816e3a6508f8ad2efe7fbbc09` (shared records copied first: `SHARED_VERIFIED files=92 list_sha256=b3bfdcce968f547aff44958879a26d209b4e80d8af6b4f94645c4dfee02587e0 attempt=1`).
- **Final list.** `durable-copy/records.sha256` sha256 **`0966e66072e94d2e6de373ed540dd88088a828c816e3a6508f8ad2efe7fbbc09`** on both roots; inventory count **8,374**; inventory sha256 **`60de7290370f98e9aab93a071849473fa4087282af1b480c2797d9951dba54dd`**; `durable-copy/FINAL.json` status `verified`, schema `paperb_a4_durable_copy_final/v1`, `finished_pairs: 56`, `file_count: 8374`, `finalized_utc: 2026-12-18T02:51:06Z`, sha256 **`2fa702d80b369010534c69b43502ca02b586bd0e8540641b898010934353ea84`** on both roots.
- **Independent `verify-list` on both roots PASS.** Source (`deepthought2`): rc 0, `ok: true`, `count: 8374`, `inventory_count: 8374`, `list_sha256: 0966e660…`, `inventory_sha256: 60de7290…`. Copy (`deepthought`): rc 0, `ok: true`, same count, list sha and inventory sha.
- **No audit started; pre-start scene preserved.** Both roots still have **no `audit/` directory**; the failed attempt's `audit-root.lock`, scope record and logs are untouched; anchor `pbc-a4-anchor-3` remains open on `deepthought2` (pane PID 2067985); `forecast-digests.json` on the source still has sha256 `d87db102bf8381e0f240db8806e3af2fc1ecb4469f0e779ad873b930cdeb786a`; pins, STOPs, attempts and limits unchanged. The remote `scripts/durable_copy.py` used for `build-final-list` has sha256 `c38fbc02e9335dd35f5c1e5d9356988a03d6d418a48fa102b6e524fd16dab6f1`, matching the published root digest.

## Jobs, journal keys, remote IDs and state

| Key | Host / kind | Remote ID / logs | Final state |
|---|---|---|---|
| `pbc-20261217-55-relay-finalize` | Mac / tmux | session `pbc-20261217-55-relay-finalize`, pane `0.0` PID `45929`; logs `work-rbc-55/logs/relay-finalize.{log,out,err,rc}` | ended **rc 0** at `02:51:12Z`; session gone |
| `pbc-a4-anchor-3` | deepthought2 / tmux | pane `0.0` PID `2067985`; intent+submitted in journal | **left open** as instructed |

No HTCondor job. Intent and submitted records for the relay are in the Compute journal (`round.json`). No process of ours remains on `deepthought2` or `deepthought` besides the idle anchor session.

## Evidence and key hashes

Attached in `reports/20261218-55-a4-final-copy-list/`:

- `relay-finalize.log` — full relay log ending `FINAL_VERIFIED files=8374 pairs=56 …`; `relay-finalize.rc` — `0`; `relay-finalize.err` — empty.
- `verify_source.json` and `verify_copy.json` — independent `verify-list` outputs on the two roots (rc 0, `ok: true`, 8,374 entries, same inventory sha).
- `source_FINAL.json` and `copy_FINAL.json` — byte-identical `FINAL.json` receipts (863 bytes each, sha256 `2fa702d8…`).
- `source_final_and_sha.txt` and `copy_final_and_sha.txt` — remote `records.sha256` and `FINAL.json` sha256 sums.
- `post_source_state.txt` and `post_copy_state.txt` — post-finalize root state: no `audit/`, new `records.sha256`/`records.filelist`/`FINAL.json`, anchor still alive, forecast digest sha unchanged.

## Slots, branches and inherited temporary name

- Reused the compute report slot `/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-report-round-close-z-20261215T204536Z` at fetched `origin/coord/compute` tip `c082bd392604eabc3957dce9dde9a47d1a56f12c` after `worktree_budget.py --check-reuse` passed; clean detached HEAD. Zero new worktrees and zero new local branches; no worktree added, removed or pruned. Shared counts: worktrees **321/32** (full, additions frozen); local branches **24/20** (inherited; Compute created none).
- **Inherited temporary local name.** Worker home `/Users/wongdowling/Documents/agent_paper_B-workers/compute` remains on inherited local branch `compute-20261209-round155` at full SHA `b787b04b9bc52df53fcedafec55c928a1e639bcf` (pre-existing; untouched, not released; needed as worker home; old staged/WIP changes preserved). Remaining dependency for Coordinator collection after acceptance: card `-55` resolution/acceptance; no code branch delivered.

## Review verdict, tests and what happens next

- **Tier 2 preparation under existing tier 3 authority.** The addendum is preparation only; the released relay and remote `durable_copy.py` hashes match their published values. No code, pin, seed, threshold, configuration or budget changed. No full suite was needed; the required checks were script-hash verification, the relay's own final build/copy/verify on both roots, and independent `verify-list` on both roots.
- **Review verdict.** Coordinator technical acceptance pending. **Next:** the Coordinator verifies the pre-start conditions named in the Science amendment-2 handoff and may then release the unchanged audit command once under `pbc-20261217-55-audit-b`; no audit was started here. Preserve the anchor, scope record, lock file, failed-attempt records, pins and all STOPs.
