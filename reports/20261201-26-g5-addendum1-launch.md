# Compute round 20261201-26 — G.5 addendum 1 `mlgym_titanic` launched; main proposer sealed; addenda 2–4 wait serial

**Task.** `compute/20261201-08` — run G.5 expansion addenda 1–4 serially from their own clean launch bases while
node 8 `autoresearch_fixedtokens` waits on STOP 15. This round starts addendum 1 only; the card requires one at a
time because G.5 has one worker slot and one `-np 1` proposer.

**Result: no STOP. G.5 addendum 1 `mlgym_titanic` `campaigns-wave1` is running on TASL-2 CPUs 12–15
from launch base `88edb84f`, with its own proposer on TASL-7 and its own server record. The idle main-run
proposer (`c3_t1_labels_20261128/server-1`) was stopped cleanly and sealed so the single TASL-7 card could
serve the addendum. No other addendum was started, no node 8 work was started, and no duplicate exists.**

**Base.** `origin/main` `2bece5e3cf659c2b4332b94a178f95b5ef6ddfc7`; queue
`origin/coord/coordinator` `1d22770c5677d1a0368c91d9d41e02913e01da44` (STATE 18:25 CET; the new card
`tasks/compute/20261201-08-g5-addenda.md`); `origin/coord/compute` `5fad5cf850d50ed1ad0eb673cef1407d0172f9c6`
(round 25).
**Report branch.** `coord-compute-report-20261201-26`, based on `origin/coord/compute` `5fad5cf85`; this report
is its tip.

## Queue and inherited state

- **Kit c1 is not next.** `experiment/20261126-01` / `compute/20261126-04` finished on 26 Nov (disposition PASS,
  independent review ACCEPTED, branch `compute-kit-c1-disposition-20261126` @ `0503953f…`, merged `166db0eb`).
  Expansion G.1b is complete for all four nodes (460/460, determinism PASS, merged `cbc86fc5`); its note and
  launch card are consumed. The conditional instruction in `tasks/compute/20261126-00-takeover.md` is historical.
- **Ready card:** `compute/20261201-08` (G.5 addenda 1–4, serial). The addenda notes are published with
  `approved: true`; the four launch bases are published ancestors of `main`.
- **Node 8 remains blocked by STOP 15:** `G5_AR_PREREQUISITES_<YYYYMMDD>.md` is still absent from `origin/main`
  (`git ls-tree -r --name-only origin/main -- docs/r1/reports | grep G5_AR_PREREQUISITES` returns none). The AR
  P10 basis/decision sheet is merged (`ebdc40b4d`), but the completion record is not. Compute did not invent it.
- `compute/20261201-01` … `-07` are finished and reported. Nothing else on the Compute queue is runnable.

## Addendum 1 preflight — base `88edb84f`

A fresh linked worktree was created on TASL-2 at
`/home/dowling/r1_tracks/t1_tasl/paper_g5_add1_20261201` from `paper_g5_launch_20261128`; `origin/main` was
fetched to `2bece5e3` in the shared repository before the checks.

| Check | Value |
|---|---|
| HEAD / launch base | `88edb84f3c252fc75b760f2650170a14462379f0` — *Prepare the published G.5 titanic addendum launch base* |
| HEAD published | `git merge-base --is-ancestor HEAD origin/main` PASS |
| Tracked state | `git status --porcelain -uno` empty |
| Note | `docs/r1/authorizations/c3_t1_labels_20261128_addendum_1.md` sha256 `c30dc6573427863855ba1bce180cbdbab37fec1fb1ca30df13899e72823441e7` |
| Spec | `sweep2/t1_tasl/g5_tasl_addendum_mlgym_titanic_20261128.json` sha256 `2b68a4f40212acbc30a84867486e07ae6485efd4134a4cb778392f2e9f50ad5b` |
| Strict `g5_tasl.py check-note` | `{"ok": true, "K": 10, "mode": "strict"}` |
| `g5_tasl.py validate … --launch` | rc 0; `launch_blockers: []`; options A; run id `c3_t1_labels_20261128_addendum_1` |
| Node / deployment | `mlgym_titanic`, CPU-only TASL-2 CPUs **12–15**, `torch312`, harness `d2ce4701…` |
| Paper commit in note | `9b044b59f58109b3d1e4eb1822623160958b1d95` |

## Proposer handover — main server-1 sealed, addendum-1 server started

The main G.5 run's proposer was idle (no campaign or audit job anywhere) and held the TASL-7 card. The addendum
note requires TASL-7 to serve the proposer **under the addendum's own run ID and spec digest**, so the main
server was stopped and sealed before the addendum server started. This is recorded here as a handover, not a
main-run change: nodes 1–7 of the main run keep their sealed server record; node 8 will need a fresh main-run
server once its AR record is published.

| Item | Value |
|---|---|
| Main server before stop | orchestrator pid 3096384, `llama-server` pid 3096456, started 2026-11-28T20:43:13Z |
| Stop | `SIGTERM` to 3096384 at ~17:51:28Z; `server_rc 0`, `stopped_utc 2026-12-01T17:51:31Z`, `stop_signal 15` |
| Main `server_end.json` | sha256 `1dce08a794edab050db19266f7db5c39a7c37c09555964d70bd5bbdab1078b95` |
| Main `server-1` seal | `/home/dowling/r1_tracks/t1_tasl/sealed_g5_proposer/c3_t1_labels_20261128/server-1` |
| Main `server.tar` | sha256 `4e24c23d86310a58c875984c5d261001eb444248be44dc0be0918e7228fcf7cd` |
| Main `SEAL_RECEIPT.json` | sha256 `1bc8da23b86b33fc19195586cebee34a74f6a28d04ca74c1f8432f9353f6309d`; span 248,898 s |
| Addendum-1 proposer | TASL-7 tmux `g5-add1-proposer-20261201`; orchestrator pid 3511656, `llama-server` pid 3511764 |
| Addendum-1 server dir | `/home/dowling/r1_tracks/t1_tasl/proposer_g5/c3_t1_labels_20261128_addendum_1/server-1` |
| Addendum-1 `server_record.json` | sha256 `2d20b23315b8e9f7bb8df6d8d8019a8091e4cf2c828e37d5183aa3f336f5f3cd` (identical copy on TASL-2) |
| Server identity | run id `c3_t1_labels_20261128_addendum_1`; spec sha `2b68a4f4…`; model `2959c1b0…`; `started_utc 2026-12-01T17:51:57Z`; `/health` `{"status":"ok"}`; GPU 21,565 MiB |

## Addendum-1 worker launch — `campaigns-wave1`

| Item | Value |
|---|---|
| Journal | intent + submitted, task `compute/20261201-08`, host TASL-2, kind tmux, key `g5-add1-mlgym-titanic-c1-20261201` |
| Session | TASL-2 tmux `g5-add1-mlgym-titanic-c1-20261201` (created 17:53:27Z); pane `255174` |
| Processes | `g5_tasl.py run` `255281`; engine `audit_g5 campaign` `255795` |
| Attempt | `runs/c3_t1_labels_20261128_addendum_1/mlgym_titanic/campaigns-wave1/attempt-1`; `started_utc 2026-12-01T17:53:36Z`, pid 255281 |
| Node log | `runs/c3_t1_labels_20261128_addendum_1/_logs/mlgym_titanic-20261201T175327Z-255174.node.log` sha256 `34b18961890c9824c24ad3d818383a7dd9458e470a3a38d3f53bc4207cf2dac4` |
| Command | `t1_tasl_node.sh g5 <addendum spec> mlgym_titanic <addendum note> campaigns-wave1 <server record> --enable`, `G5_TASL_ENABLE_REAL=1` |
| Wrapper scope | `run-rb9ec9d66b808471eb096a1674be9eb1d.scope`; `taskset` affinity of engine `255795` = **12-15** |
| Server record in the attempt | `out/server_record.json` sha256 `2d20b233…` (same as the copied record) |
| Data setup | `AR_DATA manifest_sha256=c8ccedd0… files=3` (`mlgym_titanic`) |
| Progress at ~17:55Z | `campaign/instance_1_history/campaign_ledger.jsonl` present; no STOP/refusal; GPU 358 MiB, 0 % (CPU node) |
| First proposal (~17:58Z) | two ledger entries: baseline `0.814607`, then `decision: kept`, `best_after 0.837079`; server reachable; no refusal |

The first manager call completed and its proposal was kept, so the addendum-1 proposer record, endpoint and
campaign engine are proven end to end before this report is filed. `_refusals/` is empty.

**S13 leases confirmed live for the whole job so far.** `fuser` on TASL-2 at 17:55Z names pid **255281** on all
four: `gpu0.lock`, `cpus-0-3.lock`, `cpus-4-7.lock`, `cpus-12-15.lock`. The addendum code took all three signed
S13 leases plus its census CPU-set lease itself (`g5_job.py:1401`); no separate operator holder was needed.

## Addenda 2–4 preflight — checks PASS, not launched

While addendum 1 runs (one worker slot), the remaining three launch bases were prepared as separate clean
worktrees on TASL-2 and their published note/spec pairs were checked read-only. Nothing was launched and no
proposer/lease was taken for them.

| Run | Launch base | Note sha256 | Spec sha256 | `check-note` | `validate --launch` |
|---|---|---|---|---|---|
| addendum 2 `mlgym_metamaze` | `4ee43037c06efc7398bf4b698489c0648ae3eb0d` | `093780b66438e44c8aa73883fb6c93779b65d01f599e84e55fc207d9a5497824` | `4112e44995dedf1136d1c926c57c9d9bd052a07be339cd0d93a134e070d0f85d` | PASS strict, K = 10 | rc 0, no blockers |
| addendum 3 `gc7rc_etth1` | `e9441f03128bf6ed7291b854e70773f4c1dd5fba` | `903eb07a42affdd6f660847388ef3b318da3b50e62d0aed4a4ce8cfe05e1093b` | `6c3323cae31c1f4e9433412143538dc3045323364f7b29b8d77c003464592758` | PASS strict, K = 10 | rc 0, no blockers |
| addendum 4 `gc7rc_forestcover` | `f96069d0df2633a35402dd5dc85abf1f8885a6b3` | `085126933b9cc013f159d76ba7010f9d11acaf9252704554eabea6f8923f0e12` | `2834327aac53e5172cef3dce4aafd4f646903c0c3f4af7dc86adfbc7551b1a78` | PASS strict, K = 10 | rc 0, no blockers |

Each base is a published ancestor of `origin/main` (`2bece5e3`) and its worktree is tracked-clean. The working
paths are `~/r1_tracks/t1_tasl/paper_g5_add2-20261201`, `…/paper_g5_add3-20261201` and
`…/paper_g5_add4-20261201`; addendum 1 uses `…/paper_g5_add1-20261201`.

## Hosts and running work (read-only)

- **TASL-2:** the addendum-1 campaign is the only Paper B job; load 0.25 before launch; the four leases held by
  pid 255281; no other tmux session.
- **TASL-7:** addendum-1 proposer only; `llama-server` 21,565 MiB; no audit chunk; main server-1 sealed and gone.
- **deepthought:** pool read at 17:53Z — 2 GPU slots (2 × TITAN X, 1 × L40S), both `Owner`/`Idle`; `condor_q
  dwong` 0 jobs (all users 1 running). No submission, no request edited.
- **Ada (`ucrtasl`):** read at 17:58Z over the `ada_server` jump — no `zli538` Paper B process; all eight cards
  carry other users' memory/utilisation. Nothing of ours runs there.
- **deepthought2:** load 7.22 at 17:58Z; no `dwong` HTCondor job in the queue read. Paper C/D.3a work is complete
  and idle here.
- **Node 8:** not launched; `G5_AR_PREREQUISITES_*` absent on `origin/main`.

## GPU-hours

The addendum-1 run has no sealed `g5_tasl_job_record/1` yet, so its meter is 0. The main G.5 meter is unchanged
at **213,265.9 GPU-s = 59.241 GPU-h over 29 records**, 13.94 % of the 425 GPU-h reporting threshold. The TASL-7
proposer card is separately metered; the addendum-1 span started 17:51:57Z and is running.

## Tests and review

No repository code or data deliverable changed in this round, so no `r1/tests` suite was run and no new
independent review is required for a launch under an already reviewed note/spec. The addendum 1 note, spec,
launch base and review are published and were re-checked by the strict `check-note` and `validate --launch`
above. No sealed output was opened.

## Decided alone

Stopped and sealed the idle main-run proposer to free TASL-7's single card for the addendum, as the addendum note
requires its own proposer run ID; started only addendum 1 (one worker slot, one `-np 1` proposer); did not start
node 8 or addenda 2–4; did not touch another user's process or file; no request edited.

## What happens next

1. **Addendum 1** waits for `campaigns-wave1` to end (`NODE_EXIT=0`, no STOP), then: `seal-attempt` the chunk,
   `wave-checks --wave 1`, then `audits-wave1` from the same base and server record; then `campaigns-wave2`,
   `audits-wave2`, `seal-node`. Report each launch/seal on `coord/compute`.
2. **Then addendum 2** `mlgym_metamaze` from its own base `4ee43037`, addendum 3 `gc7rc_etth1` from `e9441f03`,
   addendum 4 `gc7rc_forestcover` from `f96069d0` — one at a time, each with its own proposer and S13 leases.
   All three preflights already PASS (section above); only the launches remain.
3. **Node 8** goes after the running addendum attempt finishes and the AR completion record is published
   (`compute/20261201-08` says finish the running addendum attempt, then node 8). Node 8 will need a fresh main-run
   proposer (server-2) on TASL-7; server-1 is sealed.
4. **Next round must check:** TASL-2 tmux `g5-add1-mlgym-titanic-c1-20261201`, pid 255281, attempt
   `campaigns-wave1/attempt-1`, node log, `_refusals/`, the four leases, and the addendum-1 proposer `/health`
   (pid 3511656 / 3511764). **Do not relaunch** while that session exists; do not duplicate the addendum.
5. **Idle/blocked:** addenda 2–4 wait on addendum 1; node 8 waits on STOP 15; T1 release/P.4 phase 2/arms freeze
   wait on G.5. No other compute card is runnable.
