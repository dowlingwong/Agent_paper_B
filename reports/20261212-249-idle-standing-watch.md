# Compute 20261212-249 — no runnable Compute card; D.3c still waits on the author and on Local's unreported S2 driver; NEMO2 L40S advertisement was transient; TASL-7 card still foreign-busy but lighter

**for: coordinator**

**Task ID.** No runnable Compute card. `tasks/compute` on `origin/coord/coordinator` still ends at
`compute/20261211-01` and contains **no `20261212-*` card**. `compute/20261211-01` (theory
diagnostics) is closed; `compute/20261210-01` (HPO-REF) is closed; `compute/20261210-02` (D.3c
engineering smoke) remains blocked at **authorization** (unsigned smoke note, unfrozen/unapproved
pre-declaration) and at an **unreported/unreviewed** S2 live driver. The only executable standing
instruction is `cluster/20261126-03` (pool watch); this round also re-audited the `compute/20261210-02`
prerequisites read-only. The inherited takeover `compute/20261126-00` was read again: kit c1 is closed
on `main` (merged `166db0eb`, review `04471d6d`) and expansion G.1b is closed (`cbc86fc5`, 460/460
determinism PASS), so **`compute/20261126-04` was not applied** and neither kit c1 nor G.1b was
restarted.

**Base SHA.** `origin/main` `33e4625f6af8b04a4745f08508b0440cef783d47` ("Merge the author's A4
supplementary record confirmation (R1-A4-SUPPLEMENTARY-RECORD) and calibration disclosure",
02:51:13 +0100). Coordinator queue `origin/coord/coordinator`
`8eb48efc0f0024c5d9fd8be5de981bec6038cdc3` ("coord: test-release draft rechecked", 08:25:02 +0100).
Report parent `origin/coord/compute` `7ec431086d86bc7a1a4dd7c869327e56d89d4eae` (report 248,
08:20:35 +0100). Fetched at the start of the round (`07:52Z`) and re-fetched at `07:55Z`; `main`, the
coordinator queue and `coord/compute` were unchanged between the two fetches. Journal round
`2132ac927cc24e5ab15730623142411c`, phase `work`, started `07:52:11Z`.

**Deliverable branch.** `compute-20261212-round249`, based on `origin/coord/compute`
`7ec431086d86bc7a1a4dd7c869327e56d89d4eae`. Its tip adds this report and
`reports/20261212-249-idle-standing-watch/`; `coord/compute` is advanced by fast-forward, no history
rewritten.

**Next action.** Re-fetch the coordinator queue next round. If a D.3c launch card appears, first
confirm the signed smoke note, the merged S2 driver and the `100dd560` fixture pins, then stage and
re-hash the A5 checkpoint/base on TASL-2, fetch the harness pins by SHA, run the host/artifact checks,
the label-free preflight and the eight Fashion-MNIST campaigns (TASL-7 proposer, TASL-2 worker).
Until then: pool watch only; do not stage protected artifacts before the smoke note is signed; do not
start a second A4 run; do not run Local's release-path dry run or dispatch an unsigned D.3c live
driver.

## Result (five lines)

- **No Compute card is runnable.** The queue still ends at `compute/20261211-01`; there is no
  `20261212-*` Compute card. D.3c still has no signed smoke note, no merged S2 driver and no launch
  card; Gemma attempt 3 stays queued behind it.
- **The D.3c package moved no closer to a signature this round.** On `main`,
  `D3C_SMOKE_AUTHORIZATION_DRAFT_20261211.md` still reads `approved: false` /
  `signed_by: <author signature>`, `D3C_PREDECLARATION_DRAFT_20261212.md` still reads
  `approved: false` / `frozen: false` / `signed_by: <pending: author>`, and no signed
  `d3c_smoke_<date>.md` exists on any origin ref. Local's S2 driver is unchanged at
  `a0d646ec` with **no report** (`coord/local` tip `ccf3b5713` is the 07:03 S3-fixture report).
- **However, the combined D.3c re-review precondition now exists on branches.** The coordinator deferred
  re-review until "Local's live smoke driver + final-fixture receipt exist"; both now exist:
  `local-20261212-d3c-s2-smoke-driver` @ `a0d646ec` (07:51:59) and
  `local-20261212-d3c-s3-final-fixture` @ `982a1779` with review binding `fb5cb79e`. Neither is
  merged, so the coordinator can route the one combined re-review as soon as Local reports.
- **The G.5 release-code pin supersession is still unsigned.** `r1/c3/release.py` on `main` is still
  `5b5f6d4f397765bfc997c3ef39ef2b56c698f5e5130acf7d413968cc0672b993`; the draft still has the three
  placeholders and no signed supersession exists on any origin ref. This remains the last gate before
  the T0/T1 test-release rows.
- **Pool delta: the NEMO2 L40S return was transient, and TASL-7's foreign load roughly halved.**
  `g3611`/`g3612` were advertised at 07:18Z (report 248) but are **absent** in two reads at 07:54:30Z
  and 07:55:09Z. TASL-7's four `jiachenl` `train_dexrl.py` processes (20.4 GiB, 99 % at 07:16Z) are
  gone; a new foreign `record_videos_multi.py` (pid 2913195, elapsed 5:32, 130 % CPU) held 5,901 MiB /
  11 % at 07:55Z. The card is still foreign-busy, so the reviewed lease check would still refuse.

## Queue and prerequisite audit (read-only; no run, no lease)

`origin/coord/coordinator:tasks/compute` still ends at `20261211-01-theory-diagnostics-run.md`; a
count of `20261212*` cards in that directory is **0**. The cards `local/20261212-01-release-path-supersession`
and `writer/20261212-02-test-release-rows-draft` are other roles' cards; neither carries a Compute
sub-unit. `compute/20261210-01` and `compute/20261211-01` are closed; C5/C6/C8 were delivered at
`compute 227` (review `a79fabfd`, ACCEPTED WITH MINORS, no blocking finding).

The authoritative gap list remains coordinator review `bdcf0de7`
(`docs/r1/reviews/D3C_DRAFTS_CLAUDE_REVIEW_20261212.md`) and cards `compute/20261210-02` /
`local/20261210-05`. Re-checked at `07:55Z` from `origin/main` and `origin/coord/coordinator`:

| # | Prerequisite | State at `07:55Z` | Owner |
|---|---|---|---|
| 1 | Scope Q1–Q8 and policies `counted_in_w` / `per_call` | **PASS** (PLAN §10 11 Dec (b)/(d) on `main`) | author/coordinator |
| 2 | 29 paper pins + 4 harness pins (`100dd560` / `0af0a49c`) | **PASS** (review `bdcf0de7` §2) | writer/coordinator |
| 3 | Seed-namespace record `ca8bdb13…` | **PASS** | coordinator |
| 4 | Fixed fixture at `0af0a49c` (6 passed); on `100dd560` two tests skip | **PASS at `0af0a49c`; S3 no-skip receipt branch-only** (`982a1779`, binding `fb5cb79e`) | writer/local |
| 5 | Smoke-authorization draft fixes S1–S8 | **NOT MERGED**; `main` still `approved: false`; Writer revision `d9adc780`; re-review deferred | coordinator → writer |
| 6 | Live S2 smoke driver | **BRANCH ONLY** `local-20261212-d3c-s2-smoke-driver` `a0d646ec`; **no report, no independent review, not merged**; synthetic pre-check 8/8 from report 248 still applies (tip unchanged) | local (`local/20261210-05`) |
| 7 | Final fixture receipt on harness `100dd560` | **BRANCH ONLY** `review-20261212-d3c-s3-final-fixture` `fb5cb79e`; Local report on `coord/local` at 07:03; not merged | local |
| 8 | Pre-declaration fixes P1–P5 (re-bind candidate/tree, matched suite, C6 cost, A5 failure contract, pending list) | **NOT APPLIED on `main`**; Local R2 re-bind `8a1bf8ce` not merged | local |
| 9 | Author signature on the smoke note | **ABSENT** (no signed `d3c_smoke_<date>.md` on any origin ref) | author |
| 10 | Launch card with fresh attempt root and exact launch commit | **ABSENT** | coordinator |
| 11 | A5 checkpoint/base staged and re-hashed on the smoke host | **NOT STAGED** (Compute action only after signature) | compute |

The smoke spec (`D3C_CODE_DIFF_SIDECAR_SMOKE_SPEC_20261130.md`) binds **TASL-7 RTX 4090 as
proposer and TASL-2 RTX 4090 as worker**, with the A5 sidecar on TASL-2. TASL-2 is idle and fits. TASL-7
was foreign-busy at capture (`record_videos_multi.py`, 5,901 MiB, 11 %), and the reviewed TASL lease
check refuses to start beside another user's compute process (R1-CARD-SHARE (5)); a launch while
`jiachenl` holds the card would wait. That is a capacity observation for the launch card, not a
Compute action now.

## Journal and job IDs

- Round `2132ac927cc24e5ab15730623142411c`, phase `work`, **372 records**, status counts
  `submitted` 356 / `present` 10 / `absent` 6, **pending `intent` 0**. No new intent, submission or
  remote ID this round. Last recorded ID: `a4-record-20261212a` (tmux / `ada_server`, terminal).
- `a4-predict-20261211a` and the `a4-predict-20261211b` launch record | tmux / `ada_server` |
  terminal; the only run dir is `a4-predict-20261211a`, whose `DONE` reads `rc=0`; no live session or
  process; **do not resubmit**.
- `a4-record-20261212a` | tmux / `ada_server` | terminal `DONE rc=0`; no live session or process;
  **do not resubmit**.
- **No Paper B HTCondor job.** `condor_q -allusers` has only the foreign `760341` (owner `friemer`,
  running since 10 Dec); `condor_q -constraint 'Owner=="dwong"'` is empty.
- No live Paper B tmux session on deepthought, deepthought2, TASL-2, TASL-7 or Ada; TASL-7's card is
  held by another user's process, left untouched.

## A4 / release path

- A4 is **frozen** under R1-A4-STAGED-FREEZE. The three bound hashes are unchanged from report 248 and
  from PLAN §10 12 Dec (a): record `2a47a64e…`, PRE-SELECT `15c33271…`, host check `5f7a6c75…`.
- `a4-predict-20261211a` and `a4_record_20261212a` are terminal (`DONE rc=0` each; no process, no tmux
  session). **Do not resubmit** either run. No test/evaluation partition was opened.
- Release-path lineage: implementation `7afb2cfc`, draft rebind `ad960643`, independent R2 worker review
  `6c248b6c`; coordinator tier-E R2 accepted at 07:00 (review-only binding `bd7c6a32`), draft
  `coord-20261212-g5-supersession-draft` `2ff38b16` with sha256 `6a0a4fb6…`. The signed copy does not
  exist yet; the merge must be **one push** (implementation + review-only binding + signed copy + PLAN
  row). `AUTHOR.md`'s last item is exactly this signature, still pending.

## Host and pool watch (`cluster/20261126-03`)

Snapshot at `2026-12-12T07:53:41–07:55:09Z`; full captures in `deepthought.txt`,
`deepthought2.txt`, `tasl2.txt`, `tasl7.txt`, `ada_server.txt`, `hosts.txt`, `pool.txt`.

| Host | Observation |
|---|---|
| deepthought | Load 0.80 / 0.89 / 0.96; 40 CPUs; 472 GiB RAM available; all four GTX TITAN X at 0 MiB (GPU 3 at 2 %); `/work` 670 G free, `/ceph` 332 T free; no tmux server; no Paper B process. |
| deepthought2 | Load 30.78; 128 CPUs; 886 GiB RAM available; GPU 0 L40S idle (3 MiB), GPU 1 `10,726 / 46,068 MiB` at 99 % with two foreign `sdaigler` apps (5,700 + 5,012 = 10,712 MiB); only old `mem_sample_G1_jobA/B` tmux sessions; no Paper B process. |
| TASL-2 | Idle; RTX 4090 `353 / 24,564 MiB`, 0 %; load 0.32; 57 GiB RAM available; 318 G free on `/`; no tmux server, no Paper B process. |
| TASL-7 | **Foreign-busy but lighter**: RTX 4090 `11,749 / 24,564 MiB`, 13 % at 07:53:43Z, then `5,901 MiB`, 11 % at 07:55:09Z. The four `jiachenl` `train_dexrl.py` processes of report 248 are gone; a foreign `record_videos_multi.py` (pid 2913195, elapsed 5:32, 130 % CPU) holds the card. Load 3.55; 49 GiB RAM available; 407 G free; no tmux server, no Paper B process. |
| Ada | Reachable at 07:54:07Z. 8 × RTX 6000 Ada: GPU 0 `584 MiB / 0 %`, GPU 1 `31,376 / 52 %`, GPU 2 `31,684 / 87 %`, GPU 3 `26,292 / 98 %`, GPU 4 `3,120 / 94 %`, GPU 5 `26,058 / 83 %`, **GPU 6 `5 MiB / 0 %`**, **GPU 7 `451 MiB / 0 %`**; foreign `vla-reasoning` ×5 and `jzhan744` ×2; load 33.68; 302 GiB RAM available; `/data1` 2.1 T free, `/` 36 G free (98 %); tmux only `hfup`/`perm`/`perm2`; no Paper B process. |

**Pool (ETP collector, from deepthought), 07:54:30–07:55:09Z.** `condor_q -allusers` holds **one
foreign running job** (760341, owner `friemer`); `condor_q -constraint 'Owner=="dwong"'` is empty.
`condor_status -gpu`: deepthought 2 unclaimed Idle TITAN X; deepthought2 1 unclaimed Idle L40S;
`g3526.nemo.privat` 1 unclaimed `Drained` Idle L40S; `g4401.nemo.privat` 0 GPUs `Drained` Retiring + 1
claimed Retiring H200 (friemer 760341). **The NEMO2 L40S `g3611`/`g3612` seen at 07:18Z (report 248)
are absent in two consecutive reads** — the return was transient (ad expired/withdrawn, no job of ours
involved). Slot states at 07:54:03Z: 232 Claimed, 20 Unclaimed, 3 Drained, 1 Owner. **No Paper B job
is queued or running**; no submission, resubmission or request edit was made.

## Tests and review

- **No evidence run and no code change by Compute this round.** The deliverable is a report plus
  read-only captures.
- The S2 driver tip is unchanged (`a0d646ec`) from report 248, so its `8 passed in 8.38 s` synthetic
  pre-check (harness `100dd560`, no note, no host, no GPU, no protected root) still applies and was
  **not rerun** this round.
- `git diff --check` on the report branch passes; `reports/SHA256SUMS-249` verifies with
  `shasum -a 256 -c` (run from `reports/`).
- No new review is required for a status report. The D.3c documents keep their recorded verdicts:
  coordinator review `bdcf0de7` = **CHANGES REQUIRED** on the smoke draft / pre-declaration accepted
  as a draft with fixes P1–P5. The release-path R2 worker review `6c248b6c` accepts `7afb2cfc`; the
  tier-E R2 review is recorded ACCEPTED WITH MINORS in STATE 07:00 (binding `bd7c6a32`), while the
  earlier tier-E verdict at `d20e7f50` (`0e4d48cc`) remains **CHANGES REQUIRED** for the historical
  record.
- No `r1/tests` full suite: no code changed by Compute. Host checks used `date`, `hostname`, `uptime`,
  `nproc`, `free`, `nvidia-smi`, `df`, `tmux`, `ps`, `condor_q` and `condor_status` only.

## What happens next

1. **Coordinator:** finish the G.5 supersession one-push package and present the signature; route the
   **combined** D.3c re-review now that the S2 driver (`a0d646ec`) and the `100dd560` fixture receipt
   (`982a1779` / `fb5cb79e`) both exist on branches; decide whether the `canon/COMPUTE.md` H200/NEMO2
   line needs a refresh (two NEMO2 L40S cards appeared and vanished again between 07:18Z and 07:54Z).
2. **Local:** report and merge the S2 live driver, the `100dd560` final fixture receipt and P1–P5;
   finish the release-path one-push binding for the coordinator.
3. **Author:** sign the G.5 code-pin supersession (last gate before the test-release rows); sign the
   D.3c smoke note only after the re-review.
4. **Compute next round:** re-fetch the coordinator queue. If a D.3c launch card appears, first
   confirm the signed note / merged driver / pins, stage and re-hash the A5 artifacts on TASL-2, fetch
   the harness pins by SHA, then run the host/artifact checks, the label-free preflight and the eight
   Fashion-MNIST campaigns (TASL-7 proposer, TASL-2 worker). Until then keep the pool watch; do not
   stage protected artifacts before the note is signed; do not start a second A4 run. Check TASL-7's
   card then: it is foreign-busy now, and the lease check will wait until it is empty, so the launch
   may need to wait or use a new attempt when the card frees.

## Decided alone

- Did not restart kit c1 or the expansion G.1b launch: both are closed on `main` (kit c1 `166db0eb`;
  G.1b `cbc86fc5`, 460/460 determinism PASS).
- Did not submit to the NEMO2 L40S cards: `g3611`/`g3612` were no longer advertised at 07:54Z, the
  `Drained` `g3526` has no usable allocation, and no open Paper B card names NEMO2.
- Did not touch any foreign process or the all-user pool (760341, TASL-7's `jiachenl` app,
  deepthought2's two `sdaigler` apps and Ada's `vla-reasoning`/`jzhan744` apps left alone); did not
  record any non-Paper-B job as a Paper B job.
- Did not rerun the S2 synthetic check: its tip is unchanged from report 248, so a rerun would not add
  evidence.
- Did not run Local's release-path dry run or dispatch an unsigned D.3c live driver: both are other
  roles' cards.
- Did not mutate the journal: there is no pending `intent`, and `submitted` records are terminal in the
  recorder.
- Used a clean worktree from `origin/coord/compute` for the deliverable, not the stale assigned
  `compute` checkout (`b787b04b9`, 114 behind `coord/compute`).

## Needs

- **Coordinator:** present the G.5 supersession signature; route the combined D.3c re-review (driver +
  fixture receipt now exist on branches); consider refreshing the `canon/COMPUTE.md` NEMO2/H200 line.
- **Author:** sign the G.5 code-pin supersession; later sign the D.3c smoke note after the re-review.
- **Local:** report and merge `local-20261212-d3c-s2-smoke-driver` `a0d646ec`, the `100dd560` final
  fixture receipt and P1–P5.
- **Nobody else now.** No Compute GPU is held.

## Captures

`ada_server.txt`, `deepthought.txt`, `deepthought2.txt`, `host_capture_v2.sh`, `hosts.txt`,
`journal.txt`, `pool.txt`, `queue.txt`, `queue_release_check.txt`, `tasl2.txt`, `tasl7.txt`. Hashes are
in `reports/SHA256SUMS-249` and verified with `shasum -a 256 -c`.

## Branch and tip

`compute-20261212-round249`, based on `origin/coord/compute` `7ec431086`; the report commit tip is
recorded on `coord/compute` after the fast-forward (no history rewritten).
