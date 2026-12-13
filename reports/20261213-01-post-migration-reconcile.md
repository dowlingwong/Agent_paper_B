# Compute 20261213-01 — post-migration reconciliation: journal, jobs, receipts, hosts (read-only; nothing submitted)

**for: coordinator**

## Stated before the work

- **Task ID.** `compute/20261213-01` (P0, read-only, no submission). Planning revision
  `codex/paper-bc-restart-dec13` `d24a0159efe51d4ca382e2299a9fb592050d93fa`, read in an isolated
  detached checkout; execution authority `origin/main` `70ba7fcee49eb864c6e2a22463c60bade2f50821`
  (**HELD**); queue `origin/coord/coordinator` `10c9834e262b673335b6ee30a1b7406a73516064`
  (13 Dec 01:51:24 +0100, first-round worker-start record); reports base `origin/coord/compute`
  `571699bf9d52258e8fa028393226baaf80fc04d7` (report 273).
- **Deliverable branch.** `compute-20261213-01-post-migration-reconcile`, based on
  `origin/coord/compute` `571699bf9`; its tip is the commit carrying this report. Work was done in a
  fresh clean worktree; the assigned research worktree was not modified.
- **Next action stated before the work.** Re-fetch `origin`; re-read the live Compute queue and the
  13 Dec cards; reconcile the supervisor journal against published reports 255–273 and the live hosts
  (deepthought, deepthought2, TASL-2, TASL-7, Ada), HTCondor, leases and charges read-only; check the
  last reported deepthought pytest process by identity; re-verify the three attempt-2 receipts and
  record branch `c8d4a6e8`; confirm the Step5 key/endpoint metadata; capture free CPU/GPU per host;
  submit nothing. Do not open a test/evaluation partition, do not run the gate read, C1 rates or the
  A4 secondary read.

No other report for this task existed on `origin/coord/compute`, and no branch for it existed on
`origin`. This is the first delivery.

## Result (five lines)

- **All 85 tmux intents recorded since 9 Dec are terminal, and no Paper B session or process runs on
  any host.** Nothing was submitted this round: no tmux session, no HTCondor job, no GPU/CPU lease.
  The only `dwong` queue entry is a **foreign Paper A job** (`760362`, `pa-19-ft-20261207-r52`), which
  started at 01:53Z on `c03-001-110`; it is not Paper B work and was left alone.
- **Journal and reports 255–273 agree; there is no lost acknowledgement in either direction.** The
  journal contains exactly the six release intents (three attempt-1, three attempt-2) and nothing
  after `2026-12-12T18:43:31Z`; a reverse scan of the 154 reports dated 9–13 Dec finds no Paper B
  session absent from the journal (only two name-level variants the journal itself records).
- **The attempt-2 scene is intact.** The three receipts re-hash on their hosts to
  `5cdc1989…` / `ac08fce0…` / `18f2fb90…`, identical to the copies in record branch
  `compute-20261212-268-release-record` = `c8d4a6e8` (present on `origin`); its diff against
  `70ba7fce` is exactly five added files under `docs/r1/reports/release_20261212/`.
- **The last reported deepthought pytest process is ours by account but is not a Paper B job.** PID
  `3951598`, owner `dwong`, started 2026-11-23 01:57:16 (19 d 23 h old), ppid 1, cwd
  `/work/dwong/rel-sweep1-compat-20261122`, running `c3_fake_llama_server.py` from a
  `/tmp/pytest-of-dwong/pytest-146/` fixture; it still runs and was **not touched**.
- **Host capacity is available on four of five hosts, but not where the last report looked.** Pool
  GPU advertising changed since report 273: `g4402` now offers H200s and `g3606` L40S; deepthought has
  3 of 4 TITAN X free, TASL-2/TASL-7 their 4090, Ada 6 of 8 RTX 6000 Ada; deepthought2's two L40S are
  physically held by another user. No card authorizes a Paper B batch job yet.

## Journal versus published reports (255–273)

- `origin/coord/compute` reports 255–273 are all present (19 files). They are: attempt-1 STOP (255),
  read-only proof (256), six blocked/reconciliation reports (257–262), four round-closes (263–266),
  attempt-2 complete (267), C3–C5 record edits (268), and round-closes 269–273.
- The journal holds 85 intents from `2026-12-09T01:23:10Z` onward. **73** are named verbatim in a
  report; the other 12 are older (9–10 Dec) jobs documented under name variants: `step5-r6-*` in 132,
  the HPO SMAC-env/preflight/smoke attempts in 168/170, and `c1-chain-check-…a/b/c` in 184. No job is
  undocumented.
- In the 255–273 window the journal has exactly: `test-release-t0-20261212a` (11:49:38Z),
  `test-release-diag-20261212a` (12:33:34Z), `test-release-diag-20261212b` (12:33:44Z),
  `test-release-t0-attempt2-20261212` (18:37:29Z), `test-release-t0-sweep2-attempt2-20261212`
  (18:41:34Z), `test-release-t1-g5-attempt2-20261212` (18:43:31Z). **No intent follows.**
- A reverse scan of all 154 Compute reports dated 9–13 Dec for `tmux` session names returned only names
  already in the journal, except two name-level variants that the journal itself records: the attempt-04
  outer waiter `a04-launch-wait` (named inside the a04 intent's `remote_id`; the production session was
  created later) and `step5-optionb-fullsuite-0a60f2ed` (the journal key carries the `-20261209` suffix).
  Both are absent live. Remaining hits are prose (`server`, `session`, `driver`, `created`, …) or the
  Coordinator's own `paperb-coordinator`. **No unrecorded submission.**
- Every journal `submitted` row is now absent live. The full per-job table (85 rows) is Appendix A and
  `evidence/job_table.csv`; the terminal state is verified by the live host check below, not by the
  old PID alone.
- **Charges reconcile.** The only monetary line since 9 Dec is the Step5 relay:
  smoke CNY `0.003615` + infer/freeze CNY `1.340184` = **CNY 1.343799** of the CNY 30 cap (reports
  157/162). Device/CPU use on closed work: D.3b cumulative held 16.341 h (coordinator STATE, 10 Dec
  00:00), A4 predict 3.5258 held device-h (report 237), HPO-REF 3.2185 worker-CPU-h (report 179);
  both test-release tiers are CPU-only (0 GPU-h). No charge can accrue from a stopped job, and none
  is running.
- **Leases.** No lease is held. TASL-2 and TASL-7 carry stale zero-byte lock files dated 27 Nov–3 Dec
  with no holding process; they are recorded, not deleted. Ada uses no lease. HTCondor holds no Paper B
  job.

## Attempt-2 receipts and record (read-only re-verification)

| Item | Host path / ref | SHA-256 |
|---|---|---|
| sweep1 test receipt | `deepthought:/work/dwong/s2_release_20261123/release_sweep1_traindev/sweep1/test/RECEIPT.json` (7,133 B, 12 Dec 19:38) | `5cdc19898aef648ca741ab8d0490cdeb707b5d40a8f341868481a11705c26248` |
| sweep2 test receipt | `deepthought:/work/dwong/s2_release_20261122/release_sweep2_traindev_v2/sweep2/test/RECEIPT.json` (7,169 B, 12 Dec 19:42) | `ac08fce035839c5d7a42e3798db76e8559f388cd44c119824d9c5adf0ed956be` |
| g5/T1 test receipt | `tasl2:/home/dowling/r1_tracks/t1_tasl/release_driver_t1-traindev-release-20261206-neg-inf-a1/work/release/g5/test/RECEIPT.json` (9,617 B, 12 Dec 10:45) | `18f2fb908b5de321a246ab29dda3b34bd1f78c394b90bb514ba702a6df022465` |
| `RELEASE_20261212.md` at `c8d4a6e8` | `docs/r1/reports/release_20261212/` | `770fb23186870826f9bb294c2e5c9d58d4247231729d22cc2eb369a1f75368ad` |
| `SHA256SUMS` at `c8d4a6e8` | same | `d0e933210a655f3c9e9986ab32d956a94dd695f6513000722f061df0cf53c914` |
| Record branch | `origin/compute-20261212-268-release-record` | `c8d4a6e87d78dd336815d55a995bd0314054becf` |

The record's own `SHA256SUMS` lists exactly these three receipts and `RELEASE_20261212.md` with the
same hashes; `git diff --name-status 70ba7fce c8d4a6e8` is exactly the five `A` entries below. No
pinned file and no code file is touched.

```
A docs/r1/reports/release_20261212/RECEIPT_g5_test.json
A docs/r1/reports/release_20261212/RECEIPT_sweep1_test.json
A docs/r1/reports/release_20261212/RECEIPT_sweep2_test.json
A docs/r1/reports/release_20261212/RELEASE_20261212.md
A docs/r1/reports/release_20261212/SHA256SUMS
```

## Last reported deepthought pytest process, by identity

| Field | Value |
|---|---|
| PID / PPID | `3951598` / `1` (orphaned) |
| Owner | `dwong` (uid 12100) |
| Started | `Mon Nov 23 01:57:16 2026`, elapsed 19 d 23 h 57 m at capture |
| Command | `/ceph/dwong/r1_prepare_20261025/venv/bin/python3 /work/dwong/rel-sweep1-compat-20261122/r1/scripts/c3_fake_llama_server.py -m /tmp/pytest-of-dwong/pytest-146/test_control_dryrun_end_to_end0/work/fixture.gguf --host 127.0.0.1 --port 36985 -ngl 99 -c 4096 --alias dryrun-manager -np 1` |
| cwd | `/work/dwong/rel-sweep1-compat-20261122` |
| Verdict | **Ours by account, but a leftover pytest fixture from an old release-compat suite; not a Paper B run, not this task's job. Still running; left untouched.** |

It is a loopback-only fake manager on port 36985. Whether to clear it is a housekeeping decision for
the owner of that old tree; this round neither signalled nor stopped it.

## Step5 key and relay-config state (metadata only; no credential read)

| Item | Observation |
|---|---|
| `/home/dwong/STEP_API_KEY` | `mode=600 size=36 mtime=2026-12-09 17:51:24 +0100 owner=dwong` — mode 600, unchanged since 9 Dec; content not read |
| `/ceph/dwong/qwen4_20261206/step5-config-air-outer-20261209.json` | sha256 `c52a8902ed1be2d968b2df4784a7fa9ca9404afa4b42b798845ad9b4ae81ff6d` (matches report 157), mode 644, mtime 9 Dec 18:51 |
| Endpoint (published, report 157) | `https://co.air-outer.com/v1`, requested model `step-5` |
| Spend | CNY `1.343799` of the CNY 30 cap (smoke + infer/freeze, reports 157/162); **0 paid requests this round** |

## Host reconciliation (read-only, 2026-12-13T00:54–00:56Z)

Inventory and occupancy are reported separately. "Free" means no Compute job and no foreign compute
process observed; it is not a reservation.

| Host | CPUs (total / usable now) | RAM avail | Disk free | GPU inventory | GPU occupancy now | Paper B work | Free GPU |
|---|---|---|---|---|---|---|---|
| deepthought | 40 / 40 (load 1.64) | 425 GiB | `/work` 675 G, `/ceph` 332 T | 4 × GTX TITAN X 12 GB | GPU0 99 MiB foreign (`friemer` PID 2527536, 11:05Z); GPU1–3 3 MiB, 0 % | none; no tmux server | GPU 1–3 |
| deepthought2 | 128 / 128 (load 8.38) | 898 GiB | `/work` 675 G, `/ceph` 332 T | 2 × L40S 46 GB | both 12,294 MiB, 92 %/99 %, by `bmaier` (PIDs 725240/726300) | none; only foreign `mem_sample_G1_jobA/B` tmux from 20 Oct | **none** |
| TASL-2 | 32 / 28 (CPUs 8–11 excluded; load 0.10) | 58 GiB | 295 G | 1 × RTX 4090 24 GB | 394 MiB (desktop), 0 % | none; no tmux server | the 4090 |
| TASL-7 | 24 / 24 (load 0.02) | 59 GiB | 407 G | 1 × RTX 4090 24 GB | 48 MiB, 0 % | none; no tmux server | the 4090; foreign `ollama serve` (PID 2272) is idle on it |
| Ada | 96 / 96 (load 13.55) | 412 GiB | `/data1` 2.1 T | 8 × RTX 6000 Ada 48 GB | GPU0/1 15,380/15,674 MiB, 60 %/71 %, by `kegeng` (PIDs 651894/652716); GPU2–7 5 MiB | none; `perm`/`perm2` are the zhixu LIBERO-PeRM relay, not ours | GPU 2–7 |

**HTCondor (deepthought schedd, 00:56:46Z):** 599 slots — 1 Owner, 570 Claimed, 22 Unclaimed,
6 Drained. GPU-capable slots advertised:

| Slots | GPU | State | Note |
|---|---|---|---|
| `deepthought` ×1 (2-GPU slot) | GTX TITAN X | Unclaimed Idle | physically: GPU0 has the foreign 99 MiB process; GPU1–3 otherwise free |
| `deepthought2` ×1 | L40S | Unclaimed Idle | physically both L40S are held by `bmaier`; the slot is not usable as free capacity |
| `g3606` ×1 (+1 drained) | L40S | Unclaimed Idle | |
| `g4402` ×2 single-GPU (+3 single-GPU drained, +1 four-GPU drained) | H200 143 GB | Unclaimed Idle | **the pool advertises NEMO2 H200 again**, unlike report 273 |

**`dwong`'s HTCondor queue holds one job, and it is not Paper B.** Cluster `760362` (`Cmd
/work/dwong/paper-a-pa19/pa-19-ft-20261207-r52/run.sh`, `Iwd` that directory, requirements
`CloudSite == topas`, 1 CPU, 4,096 MB) was submitted 2026-12-13 01:52:34 and started 01:53:16 on
`slot1_22@c03-001-110`; it is **running** (JobStatus 2). Its whole staging directory was created at
01:51–01:52 today; there is no `dwong` crontab. It is Paper A work under the shared account, not
submitted by this worker, and is left untouched. It should not be counted as a Paper B job or charge.
The other queue entry is `friemer` `760341`, another user.

## Assigned worktree preservation

The assigned research worktree is on branch `compute-20261209-round155` at
`b787b04b9bc52df53fcedafec55c928a1e639bcf`. Its index/worktree state is unchanged from the migration
description: **318 `AD`, 2 `MM` (`AUTHOR.md`, `STATE.md`), 550 `??`; 320 staged entries, 5,526
insertions / 39 deletions staged**. Nothing was reset, cleaned, pruned, checked out over or committed
there. All deliverables were produced in a fresh clean worktree from `origin/coord/compute`. The
state is recorded in `evidence/assigned-worktree-state.txt`.

## Discrepancies and items for the coordinator

1. **Ada account.** `canon/COMPUTE.md` says Ada user `dowling`; the live login is `zli538` (uid 1008,
   home `/data1/zli538`). This is a fact correction for the coordinator's next `COMPUTE.md` update;
   the work paths used by past runs are under `/data1/zli538`.
2. **Pool changed since 273.** H200 slots on `g4402` and an L40S on `g3606` are advertised again;
   report 273 said no NEMO2 GPU was listed. Capacity is time-varying; no Paper B card authorizes a
   batch job yet. The next card (`compute/20261213-02`) permits at most 2 GPU-hours of **engineering**
   probes only.
3. **Paper A job `760362`** is using the shared `dwong` HTCondor identity while Paper B is held. It is
   not ours to cancel; the coordinator may want to confirm with the Paper A owner that concurrent
   accounting is intended.
4. **Orphaned pytest fixture `3951598`** (19 days old, ppid 1) is the only long-lived `dwong` process
   on deepthought. Not a Paper B run; left running by instruction. Housekeeping only.
5. **Stale TASL lock files** (zero bytes, 27 Nov–3 Dec, no holder) are still present on TASL-2 and
   TASL-7. They are not deleted; a future launch must not treat a lock file as a live lease.

## Queue state and what happens next

| Item | State after this round | Runnable by Compute? |
|---|---|---|
| `compute/20261213-01` post-migration reconciliation | **delivered by this report** | done |
| `compute/20261213-02` batch host adapter, monitor, isolation/recovery (≤2 GPU-h, non-evidence) | next in order; depends on `-01`, which is now met | **yes, next round** |
| `compute/20261212-01` test releases | attempt 2 complete; three receipts and record verified again; **nothing to run** | no — waits for the author's ruling and the coordinator's one push |
| `compute/20261210-02` D.3c engineering smoke | blocked on the combined coordinator tier-E review and then the author's smoke signature | no |
| Standing `cluster/20261126-03` pool watch | ran this round (pool section above) | done |
| Kit c1 and expansion G.1b (`compute/20261126-00`) | **closed long ago**: kit c1 disposition merged `166db0eb`; G.1b 460/460 determinism PASS merged `cbc86fc5` | not applicable; no G.1b start is due |
| Primary gate read, C1 rates, A4 secondary read | still uncarded to Compute and excluded from automation | no |

**Next round:** take `compute/20261213-02` in a fresh clean worktree, on non-evidence fixtures only,
and deliver a branch + report with the test matrix and a fresh-agent review. Re-fetch the queue first;
keep `compute/20261212-01` and `compute/20261210-02` pending in that order.

## Review

This is a read-only reconciliation message, not a code or evidence unit; no independent review was
commissioned for the message itself. Every claim above is reproducible from the evidence files and
the exact refs named; the coordinator's own inspection (which re-verifies receipts and hosts) is the
intended check.

## Appendix A — every recorded tmux intent since 2026-12-09 (85)

Terminal state is the live check (no session and no matching process on the recorded host at
2026-12-13T00:54–00:56Z), in addition to any journal marker. Older jobs documented under name
variants are noted in the "Journal versus reports" section.

| # | UTC time | Task | Host | Remote key (job ID) | Verified terminal state |
|---:|---|---|---|---|---|
| 1 | 2026-12-09T01:23:10Z | `compute/20261208-01` | Ada | `d3b-prod-20261208-a-a03` | ended; absent live |
| 2 | 2026-12-09T02:25:18Z | `compute/20261209-01` | Ada | `step5-fullsuite-20261209a` | ended; absent live |
| 3 | 2026-12-09T02:32:50Z | `compute/20261209-01` | Ada | `step5-fullsuite-base-20261209a` | ended; absent live |
| 4 | 2026-12-09T03:21:57Z | `compute/20261209-01` | Ada | `step5-r1-fullsuite-20261209a` | ended; absent live |
| 5 | 2026-12-09T04:03:19Z | `compute/20261209-01` | Ada | `step5-final-fullsuite-20261209a` | ended; absent live |
| 6 | 2026-12-09T04:39:54Z | `compute/20261209-01` | Ada | `step5-fullhist-20261209a` | ended; absent live |
| 7 | 2026-12-09T04:45:24Z | `compute/20261209-01` | Ada | `step5-final-fullsuite-669e3ec81` | ended; absent live |
| 8 | 2026-12-09T05:06:28Z | `compute/20261209-01` | Ada | `step5-base-full-5c62ca5f-20261209a` | ended; absent live |
| 9 | 2026-12-09T05:46:08Z | `compute/20261209-01` | Ada | `step5-optionb-fullsuite-0a60f2ed-20261209` | ended; absent live |
| 10 | 2026-12-09T06:20:49Z | `compute/20261209-01` | Ada | `step5-r6-fullsuite-20261209` | ended; absent live |
| 11 | 2026-12-09T06:21:39Z | `compute/20261209-01` | Ada | `step5-r6-fullsuite-20261209b` | ended (journal records rc) |
| 12 | 2026-12-09T06:37:15Z | `compute/20261209-01` | Ada | `step5-r6-daa1d1929-fullsuite-20261209` | ended; absent live |
| 13 | 2026-12-09T07:24:25Z | `compute/20261209-01` | Ada | `step5-p14-fullsuite-20261209` | ended; absent live |
| 14 | 2026-12-09T09:13:40Z | `compute/20261208-01` | Ada | `d3b-prod-20261208-a-a04` | ended; absent live |
| 15 | 2026-12-09T12:24:37Z | `compute/20261208-01` | Ada | `d3b-a05-prep-dryrun-20261209` | ended (journal: session ended/exited) |
| 16 | 2026-12-09T12:25:11Z | `compute/20261208-01` | Ada | `d3b-a05-prep-dryrun-20261209-b` | ended; absent live |
| 17 | 2026-12-09T12:26:11Z | `compute/20261208-01` | Ada | `d3b-a05-prep-dryrun-20261209-c` | ended; absent live |
| 18 | 2026-12-09T13:06:11Z | `compute/20261208-01` | Ada | `d3b-prod-20261208-a-a05` | ended; absent live |
| 19 | 2026-12-09T19:31:53Z | `compute/20261208-01` | DT | `d3b-audit-b-checkout-20261209a` | ended; absent live |
| 20 | 2026-12-09T19:36:05Z | `compute/20261208-01` | DT | `d3b-audit-b-checkout-20261209b` | ended; absent live |
| 21 | 2026-12-09T21:06:45Z | `compute/20261208-01` | Ada | `d3b-admission-checks-20261210` | ended; absent live |
| 22 | 2026-12-09T21:35:08Z | `compute/20261208-01` | Ada | `d3b-audit-stage-20261210a` | ended; absent live |
| 23 | 2026-12-09T21:38:14Z | `compute/20261208-01` | DT | `d3b-terminal-audit-20261210a` | ended; absent live |
| 24 | 2026-12-09T21:39:21Z | `compute/20261208-01` | DT | `d3b-terminal-audit-20261210b` | ended; absent live |
| 25 | 2026-12-09T21:41:13Z | `compute/20261209-01` | DT | `step5-audit-estimate-smoke-20261210a` | ended; absent live |
| 26 | 2026-12-09T22:37:46Z | `compute/20261208-01` | DT | `d3b-finish-preflight-20261210a` | ended; absent live |
| 27 | 2026-12-09T22:38:52Z | `compute/20261208-01` | DT | `d3b-finish-20261210a` | ended; absent live |
| 28 | 2026-12-09T22:39:57Z | `compute/20261208-01` | DT | `d3b-m4-20261210a` | ended (journal: session ended/exited) |
| 29 | 2026-12-09T22:40:10Z | `compute/20261208-01` | DT | `d3b-m4-20261210b` | ended (journal: session ended/exited) |
| 30 | 2026-12-09T22:40:52Z | `compute/20261208-01` | DT | `d3b-m4-20261210c` | ended (journal: session ended/exited) |
| 31 | 2026-12-09T22:46:48Z | `compute/20261209-01` | DT | `step5-infer-freeze-20261210a` | ended; absent live |
| 32 | 2026-12-09T23:38:39Z | `compute/20261209-01` | DT | `step5-score-20261210a` | ended; absent live |
| 33 | 2026-12-09T23:41:56Z | `compute/20261209-01` | DT | `step5-score-20261210b` | ended; absent live |
| 34 | 2026-12-10T00:56:15Z | `compute/20261210-01` | DT | `hpo-ref-smac-env-20261210` | ended; absent live |
| 35 | 2026-12-10T00:57:33Z | `compute/20261210-01` | DT | `hpo-ref-smac-env-20261210b` | ended; absent live |
| 36 | 2026-12-10T01:01:40Z | `compute/20261210-01` | DT | `hpo-ref-smac-env-20261210c` | ended; absent live |
| 37 | 2026-12-10T01:02:14Z | `compute/20261210-01` | DT | `hpo-ref-preflight-20261210` | ended; absent live |
| 38 | 2026-12-10T01:04:11Z | `compute/20261210-01` | DT | `hpo-ref-preflight-20261210b` | ended; absent live |
| 39 | 2026-12-10T01:34:58Z | `compute/20261210-01` | DT | `hpo-ref-preflight-20261210c` | ended; absent live |
| 40 | 2026-12-10T02:41:41Z | `compute/20261210-01` | DT | `hpo-ref-smoke-20261210a` | ended; absent live |
| 41 | 2026-12-10T02:49:14Z | `compute/20261210-01` | DT | `hpo-ref-smoke-20261210b` | ended; absent live |
| 42 | 2026-12-10T03:03:47Z | `compute/20261210-01` | DT | `hpo-ref-smoke-20261210c` | ended; absent live |
| 43 | 2026-12-10T03:13:53Z | `compute/20261210-01` | DT | `hpo-ref-preflight-20261210f` | ended; absent live |
| 44 | 2026-12-10T09:15:35Z | `compute/20261210-01` | DT | `hpo-ref-prod-20261210a` | ended; absent live |
| 45 | 2026-12-10T12:07:30Z | `compute/20261210-01` | DT | `hpo-ref-smoke5-20261210a` | ended; absent live |
| 46 | 2026-12-10T13:18:54Z | `local/20261210-02` | DT | `c1-chain-check-20261210a` | ended (journal records rc) |
| 47 | 2026-12-10T13:20:46Z | `local/20261210-02` | DT | `c1-chain-check-20261210b` | ended; absent live |
| 48 | 2026-12-10T13:24:13Z | `compute/20261210-01` | DT | `hpo-ref-prod-20261210b` | ended; absent live |
| 49 | 2026-12-10T13:26:53Z | `local/20261210-02` | DT | `c1-chain-check-20261210c` | ended; absent live |
| 50 | 2026-12-10T14:26:00Z | `local/20261210-02` | DT | `c1-chain-check-20261210d` | ended; absent live |
| 51 | 2026-12-10T14:28:14Z | `local/20261210-02` | DT | `c1-chain-check-20261210e` | ended; absent live |
| 52 | 2026-12-10T14:29:46Z | `local/20261210-02` | DT | `c1-chain-check-20261210f` | ended; absent live |
| 53 | 2026-12-10T21:56:50Z | `compute/20261210-01` | DT | `hpo-ref-completion-20261210a` | ended; absent live |
| 54 | 2026-12-10T23:31:21Z | `compute/20261210-01` | Ada | `a4-preflight-build-20261211a` | ended; absent live |
| 55 | 2026-12-10T23:33:44Z | `compute/20261210-01` | Ada | `a4-preflight-build-20261211b` | ended (journal records rc) |
| 56 | 2026-12-11T00:09:27Z | `compute/20261210-01` | DT | `hpo-completion2-fullcheck-20261211a` | ended; absent live |
| 57 | 2026-12-11T00:32:08Z | `compute/20261210-01` | DT | `hpo-completion2-20261211b` | ended; absent live |
| 58 | 2026-12-11T01:44:42Z | `compute/20261210-01` | DT | `hpo-ref-analyse-20261211a` | ended; absent live |
| 59 | 2026-12-11T02:20:28Z | `compute/20261210-01` | DT | `hpo-final-verify-20261211a` | ended; absent live |
| 60 | 2026-12-11T03:04:18Z | `compute/20261211-01` | DT | `theory-diagnostics-20261211a` | ended; absent live |
| 61 | 2026-12-11T03:07:12Z | `compute/20261211-01` | DT | `theory-diagnostics-20261211b` | ended; absent live |
| 62 | 2026-12-11T04:23:55Z | `compute/20261210-01` | Ada | `a4-valuesfree-20261211a` | ended; absent live |
| 63 | 2026-12-11T04:25:26Z | `compute/20261210-01` | Ada | `a4-valuesfree-20261211b` | ended; absent live |
| 64 | 2026-12-11T06:15:46Z | `compute/20261210-01` | Ada | `a4-build-inputs-20261211c` | ended; absent live |
| 65 | 2026-12-11T06:51:48Z | `compute/20261210-01` | Ada | `a4-build-inputs-20261211d` | ended; absent live |
| 66 | 2026-12-11T06:58:12Z | `compute/20261210-01` | Ada | `a4-build-inputs-20261211e` | ended; absent live |
| 67 | 2026-12-11T09:25:41Z | `compute/20261210-01` | Ada | `a4-build-inputs-20261211f` | ended; absent live |
| 68 | 2026-12-11T10:06:07Z | `compute/20261210-01` | Ada | `a4-preflight-20261211g` | ended; absent live |
| 69 | 2026-12-11T10:08:20Z | `compute/20261210-01` | Ada | `a4-preflight-20261211h` | ended; absent live |
| 70 | 2026-12-11T12:03:45Z | `compute/20261210-01` | Ada | `a4-preflight-20261211i` | ended; absent live |
| 71 | 2026-12-11T12:16:20Z | `compute/20261210-01` | Ada | `a4-build-inputs-20261211j` | ended; absent live |
| 72 | 2026-12-11T13:00:11Z | `compute/20261210-01` | Ada | `a4-build-inputs-20261211k` | ended; absent live |
| 73 | 2026-12-11T15:27:33Z | `compute/20261210-01` | Ada | `a4-build-inputs-20261211l` | ended; absent live |
| 74 | 2026-12-11T20:53:02Z | `compute/20261210-01` | Ada | `a4-dryrun-20261211a` | ended; absent live |
| 75 | 2026-12-11T20:57:46Z | `compute/20261210-01` | Ada | `a4-dryrun-20261211b` | ended; absent live |
| 76 | 2026-12-11T20:58:51Z | `compute/20261210-01` | Ada | `a4-dryrun-20261211c` | ended; absent live |
| 77 | 2026-12-11T21:01:28Z | `compute/20261210-01` | Ada | `a4-predict-20261211b` | ended; absent live |
| 78 | 2026-12-11T21:11:39Z | `compute/20261210-01` | Ada | `a4-predict-20261211a` | present at journal time; ended since |
| 79 | 2026-12-12T00:42:27Z | `compute/20261210-01` | Ada | `a4-record-20261212a` | ended; absent live |
| 80 | 2026-12-12T11:49:38Z | `compute/20261212-01` | DT | `test-release-t0-20261212a` | ended; absent live |
| 81 | 2026-12-12T12:33:34Z | `compute/20261212-01` | DT | `test-release-diag-20261212a` | ended (journal: session ended/exited) |
| 82 | 2026-12-12T12:33:44Z | `compute/20261212-01` | DT | `test-release-diag-20261212b` | ended; absent live |
| 83 | 2026-12-12T18:37:29Z | `compute/20261212-01` | DT | `test-release-t0-attempt2-20261212` | ended; absent live |
| 84 | 2026-12-12T18:41:34Z | `compute/20261212-01` | DT | `test-release-t0-sweep2-attempt2-20261212` | ended; absent live |
| 85 | 2026-12-12T18:43:31Z | `compute/20261212-01` | TASL-2 | `test-release-t1-g5-attempt2-20261212` | ended; absent live |

## Appendix B — evidence files and hashes

Files under `reports/20261213-01-post-migration-reconcile/evidence/`. `SHA256SUMS` in this directory
lists them.

| File | Content |
|---|---|
| `host_capture.sh` | the exact read-only capture commands |
| `host-deepthought.txt`, `host-deepthought2.txt`, `host-tasl2.txt`, `host-tasl7.txt`, `host-ada_server.txt` | raw host inventory/occupancy captures |
| `pool.txt` | HTCondor totals and GPU-capable slots, 00:56:46Z |
| `receipts.txt` | receipt and record hashes, host paths, record diff |
| `step5.txt` | key/config metadata and the published charge line |
| `assigned-worktree-state.txt` | assigned worktree refs and index counts |
| `job_table.csv`, `job_table.md` | all 85 journal intents with host, key, terminal state and report mention |
| `captured_at.txt` | capture timestamps |
