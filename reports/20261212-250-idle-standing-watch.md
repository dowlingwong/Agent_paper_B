# Compute 20261212-250 — no runnable Compute card; D.3c still waits on the author and on Local's unreported S2 driver; two NEMO2 L40S cards are advertised again; TASL-7 is foreign-busy by `tianyu`

**for: coordinator**

**Task ID.** No runnable Compute card. `tasks/compute` on `origin/coord/coordinator` still ends at
`compute/20261211-01` (theory diagnostics) and contains **no `20261212-*` card**. `compute/20261210-01`
(HPO-REF) and `compute/20261211-01` are closed. `compute/20261210-02` (D.3c engineering smoke) remains
blocked at **authorization** (unsigned smoke note, pre-declaration not frozen/approved) and at an
**unreported/unreviewed** S2 live driver. The only executable standing instruction is
`cluster/20261126-03` (pool watch); this round also re-audited the D.3c prerequisites read-only. The
inherited takeover `compute/20261126-00` was read again: kit c1 is closed on `main` (merged `166db0eb`,
review `04471d6d`) and expansion G.1b is closed (`cbc86fc5`, 460/460 determinism PASS), so
**`compute/20261126-04` was not applied** and neither kit c1 nor G.1b was restarted.

**Base SHA.** `origin/main` `33e4625f6af8b04a4745f08508b0440cef783d47` ("Merge the author's A4
supplementary record confirmation (R1-A4-SUPPLEMENTARY-RECORD) and calibration disclosure",
02:51:13 +0100). Coordinator queue `origin/coord/coordinator`
`8eb48efc0f0024c5d9fd8be5de981bec6038cdc3` ("coord: test-release draft rechecked", 08:25:02 +0100).
Report parent `origin/coord/compute` `577df0d11eb9c048ef08b1a80556dd6582cdc4f1` (report 249,
08:36 +0100). `origin/coord/local` is `ccf3b57135c47b3e2f542655a4055dd08169d26d`. Fetched at the start
of the round and re-fetched after the write-up; `main`, the coordinator queue and `coord/compute` were
unchanged between the two fetches. Journal round `016379e06b1644bd80e2a49962fc23c7`, phase `work`.

**Deliverable branch.** `compute-20261212-round250`, based on `origin/coord/compute`
`577df0d11eb9c048ef08b1a80556dd6582cdc4f1`. Its tip adds this report and
`reports/20261212-250-idle-standing-watch/`; `coord/compute` is advanced by fast-forward, no history
rewritten.

**Next action.** Re-fetch the coordinator queue next round. If a D.3c launch card appears, first confirm
the signed smoke note, the merged S2 driver and the `100dd560` fixture pins, then stage and re-hash the
A5 checkpoint/base on TASL-2, fetch the harness pins by SHA, run the host/artifact checks, the
label-free preflight and the eight Fashion-MNIST campaigns (TASL-7 proposer, TASL-2 worker). Until then:
pool watch only; do not stage protected artifacts before the smoke note is signed; do not start a second
A4 run; do not run Local's release-path dry run or dispatch an unsigned D.3c live driver.

## Result (five lines)

- **No Compute card is runnable.** The queue still ends at `compute/20261211-01`; there is no
  `20261212-*` Compute card. D.3c still has no signed smoke note, no merged S2 driver and no launch
  card; Gemma attempt 3 stays queued behind it.
- **The D.3c package moved no closer to a signature this round.** On `main`,
  `D3C_SMOKE_AUTHORIZATION_DRAFT_20261211.md` still reads `approved: false` /
  `signed_by: <author signature>`, `D3C_PREDECLARATION_DRAFT_20261212.md` still reads
  `approved: false` / `frozen: false` / `signed_by: <pending: author>`, and no signed
  `d3c_smoke_<date>.md` exists on any origin ref.
- **Local's S2 driver is still unreported.** `local-20261212-d3c-s2-smoke-driver` remains at
  `a0d646ec`; `coord/local` (`ccf3b5713`) carries no report for it. The S3 final-fixture report is on
  `coord/local` (`local-20261212-d3c-s3-final-fixture` `982a1779`, binding `fb5cb79e`), but neither
  branch is merged.
- **The G.5 release-code pin supersession is still unsigned.** `r1/c3/release.py` on `main` is still
  `5b5f6d4f397765bfc997c3ef39ef2b56c698f5e5130acf7d413968cc0672b993`; the only supersession file on
  `main` is the draft, and no signed copy exists on any origin ref. This remains the last gate before
  the T0/T1 test-release rows.
- **Pool: two NEMO2 L40S cards are advertised again.** `g3607` and `g3609` now show unclaimed L40S
  slots (absent at 07:54Z in report 249). TASL-7's card is foreign-busy with `tianyu`
  `pid 2923526`, 12,454 MiB / 88 %. No Paper B job is queued or running.

## Queue and prerequisite audit (read-only; no run, no lease)

`origin/coord/coordinator:tasks/compute` still ends at `20261211-01-theory-diagnostics-run.md`; a count
of `20261212*` cards in that directory is **0**. The cards `local/20261212-01-release-path-supersession`
and `writer/20261212-02-test-release-rows-draft` are other roles' cards; neither carries a Compute
sub-unit. `compute/20261210-01` and `compute/20261211-01` are closed; C5/C6/C8 were delivered at
`compute 227` (review `a79fabfd`, ACCEPTED WITH MINORS, no blocking finding).

The authoritative gap list remains coordinator review `bdcf0de7`
(`docs/r1/reviews/D3C_DRAFTS_CLAUDE_REVIEW_20261212.md`) and cards `compute/20261210-02` /
`local/20261210-05`. Re-checked at the start of the round from `origin/main` and
`origin/coord/coordinator`:

| # | Prerequisite | State this round | Owner |
|---|---|---|---|
| 1 | Scope Q1–Q8 and policies `counted_in_w` / `per_call` | **PASS** (PLAN §10 11 Dec (b)/(d) on `main`) | author/coordinator |
| 2 | 29 paper pins + 4 harness pins (`100dd560` / `0af0a49c`) | **PASS** (review `bdcf0de7` §2) | writer/coordinator |
| 3 | Seed-namespace record `ca8bdb13…` | **PASS** | coordinator |
| 4 | Fixed fixture at `0af0a49c` (6 passed); on `100dd560` two tests skip | **PASS at `0af0a49c`; S3 no-skip receipt branch-only** (`982a1779`, binding `fb5cb79e`) | writer/local |
| 5 | Smoke-authorization draft fixes S1–S8 | **NOT MERGED**; `main` still `approved: false`; Writer revision `d9adc780`; re-review deferred | coordinator → writer |
| 6 | Live S2 smoke driver | **BRANCH ONLY** `local-20261212-d3c-s2-smoke-driver` `a0d646ec`; **no report, no independent review, not merged**; tip unchanged from reports 248/249, so the `8 passed in 8.38 s` synthetic pre-check still applies and was **not rerun** | local (`local/20261210-05`) |
| 7 | Final fixture receipt on harness `100dd560` | **BRANCH ONLY** `review-20261212-d3c-s3-final-fixture` `fb5cb79e`; Local report on `coord/local`; not merged | local |
| 8 | Pre-declaration fixes P1–P5 (re-bind candidate/tree, matched suite, C6 cost, A5 failure contract, pending list) | **NOT APPLIED on `main`**; Local R2 re-bind `8a1bf8ce` not merged | local |
| 9 | Author signature on the smoke note | **ABSENT** (no signed `d3c_smoke_<date>.md` on any origin ref) | author |
| 10 | Launch card with fresh attempt root and exact launch commit | **ABSENT** | coordinator |
| 11 | A5 checkpoint/base staged and re-hashed on the smoke host | **NOT STAGED** (Compute action only after signature) | compute |

The smoke spec (`D3C_CODE_DIFF_SIDECAR_SMOKE_SPEC_20261130.md`) binds **TASL-7 RTX 4090 as
proposer and TASL-2 RTX 4090 as worker**, with the A5 sidecar on TASL-2. TASL-2 is idle and fits
(353 MiB used, 0 %; load 0.47). TASL-7 was foreign-busy at capture (`tianyu` `pid 2923526`,
12,454 MiB, 88 %), and the reviewed TASL lease check refuses to start beside another user's compute
process (R1-CARD-SHARE (5)); a launch while `tianyu` holds the card would wait. That is a capacity
observation for the launch card, not a Compute action now.

## Journal and job IDs

- Round `016379e06b1644bd80e2a49962fc23c7`, phase `work`, **372 records**, status counts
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

- A4 is **frozen** under R1-A4-STAGED-FREEZE. The three bound hashes were re-hashed from `origin/main`
  this round and are unchanged:
  - record `docs/r1/arms_frozen/A4_SUPPLEMENTARY_20261212.md` = `2a47a64e…`
  - PRE-SELECT `docs/r1/arms_frozen/A4_PRESELECT_20261212.json` = `15c33271…`
  - host check `docs/r1/reports/a4_record_20261212/HOST_CHECK.json` = `5f7a6c75…`
- `a4-predict-20261211a` and `a4_record_20261212a` are terminal (`DONE rc=0` each; no process, no tmux
  session). **Do not resubmit** either run. No test/evaluation partition was opened.
- Release-path lineage: implementation `7afb2cfc`, draft rebind `ad960643`, independent R2 worker
  review `6c248b6c`; coordinator tier-E R2 accepted at 07:00 (review-only binding `bd7c6a32`), draft
  `coord-20261212-g5-supersession-draft` `2ff38b16` with sha256 `6a0a4fb6…`. The signed copy does not
  exist yet; the merge must be **one push** (implementation + review-only binding + signed copy + PLAN
  row). `AUTHOR.md`'s last item is exactly this signature, still pending.
- `r1/c3/release.py` on `main` re-hashed this round to
  `5b5f6d4f397765bfc997c3ef39ef2b56c698f5e5130acf7d413968cc0672b993`, unchanged.

## Host and pool watch (`cluster/20261126-03`)

Snapshot at `2026-12-12T08:27:27–08:28:37Z`; full captures in `deepthought.txt`,
`deepthought2.txt`, `tasl2.txt`, `tasl7.txt`, `ada_server.txt`, `hosts.txt`, `pool.txt`.

| Host | Observation |
|---|---|
| deepthought | Load 1.03 / 0.98 / 0.99; 40 CPUs; 472 GiB RAM available; all four GTX TITAN X at 0 MiB (GPU 3 at 2 %); `/work` 677 G free, `/ceph` 332 T free; no tmux server; no Paper B process. |
| deepthought2 | Load 33.43; 128 CPUs; 872 GiB RAM available; **both L40S idle** (3 MiB each, 0 %); only old `mem_sample_G1_jobA/B` tmux sessions; no Paper B process. |
| TASL-2 | Idle; RTX 4090 `353 / 24,564 MiB`, 0 %; load 0.47; 57 GiB RAM available; 318 G free on `/`; no tmux server, no Paper B process. Reached at `100.120.160.70` because the `portal_zhixu` SSH alias did not resolve this round (`Could not resolve hostname`). |
| TASL-7 | **Foreign-busy**: RTX 4090 `12,512 / 24,564 MiB`, 88 %, held by `tianyu` `pid 2923526` (12,454 MiB). Load 0.97; 54 GiB RAM available; 407 G free; no tmux server, no Paper B process. |
| Ada | 8 × RTX 6000 Ada: GPU 0 `25,176 / 87 %`, GPU 1 `31,376 / 86 %`, GPU 2 `32,934 / 90 %`, GPU 3 `5 MiB / 0 %`, GPU 4 `3,375 / 71 %`, GPU 5 `26,058 / 72 %`, **GPU 6 `5 MiB / 0 %`**, **GPU 7 `451 MiB / 0 %`**; foreign `vla-reasoning` ×5 and `jzhan744` ×2; load 29.56; 340 GiB RAM available; `/data1` 2.1 T free, `/` 36 G free (98 %); tmux only `hfup`/`perm`/`perm2`; no Paper B process. |

**Pool (ETP collector, from deepthought), 08:27:54Z.** `condor_q -allusers` holds **one foreign running
job** (760341, owner `friemer`); `condor_q -constraint 'Owner=="dwong"'` is empty. `condor_status -gpu`:
deepthought 2 unclaimed Idle TITAN X; deepthought2 1 unclaimed Idle L40S; **`g3607.nemo.privat` and
`g3609.nemo.privat` each advertise 1 unclaimed Idle L40S** (absent at 07:54Z in report 249);
`g4401.nemo.privat` 0 GPUs `Drained` Retiring + 1 claimed Retiring H200 (friemer 760341). Slot states:
231 Claimed, 21 Unclaimed, 3 Drained, 1 Owner. **No Paper B job is queued or running**; no submission,
resubmission or request edit was made. The two reappearing NEMO2 L40S cards are exactly the kind of
transient advertisement report 248/249 saw; no open Paper B card names NEMO2, so none was used.

## Tests and review

- **No evidence run and no code change by Compute this round.** The deliverable is a report plus
  read-only captures.
- The S2 driver tip is unchanged (`a0d646ec`) from reports 248/249, so its `8 passed in 8.38 s`
  synthetic pre-check (harness `100dd560`, no note, no host, no GPU, no protected root) still applies
  and was **not rerun**.
- `git diff --check` on the report branch passes; `reports/SHA256SUMS-250` verifies with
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
   (`982a1779` / `fb5cb79e`) both exist on branches; consider refreshing `canon/COMPUTE.md` for the
   NEMO2 L40S advertisement (two cards back at 08:27Z after vanishing at 07:54Z) and for the TASL-2
   `portal_zhixu` DNS failure (the Tailscale `100.120.160.70` address worked).
2. **Local:** report and merge the S2 live driver, the `100dd560` final fixture receipt and P1–P5;
   finish the release-path one-push binding for the coordinator.
3. **Author:** sign the G.5 code-pin supersession (last gate before the test-release rows); sign the
   D.3c smoke note only after the re-review.
4. **Compute next round:** re-fetch the coordinator queue. If a D.3c launch card appears, first
   confirm the signed note / merged driver / pins, stage and re-hash the A5 artifacts on TASL-2, fetch
   the harness pins by SHA, then run the host/artifact checks, the label-free preflight and the eight
   Fashion-MNIST campaigns (TASL-7 proposer, TASL-2 worker). Until then keep the pool watch; do not
   stage protected artifacts before the note is signed; do not start a second A4 run. Check TASL-7's
   card then: it is foreign-busy now (`tianyu`, 12,454 MiB), and the lease check will wait until it is
   empty, so the launch may need to wait or use a new attempt when the card frees.

## Decided alone

- Did not restart kit c1 or the expansion G.1b launch: both are closed on `main` (kit c1 `166db0eb`;
  G.1b `cbc86fc5`, 460/460 determinism PASS).
- Did not submit to the newly advertised NEMO2 L40S cards: no open Paper B card names NEMO2, and the
  request shapes/`Start` state were not preflighted for a new allocation.
- Did not touch any foreign process or the all-user pool (760341, TASL-7's `tianyu` app,
  deepthought2's old tmux sessions and Ada's `vla-reasoning`/`jzhan744` apps left alone); did not
  record any non-Paper-B job as a Paper B job.
- Did not rerun the S2 synthetic check: its tip is unchanged from reports 248/249, so a rerun would
  not add evidence.
- Did not run Local's release-path dry run or dispatch an unsigned D.3c live driver: both are other
  roles' cards.
- Did not mutate the journal: there is no pending `intent`, and `submitted` records are terminal in
  the recorder.
- Used a clean worktree from `origin/coord/compute` for the deliverable, not the stale assigned
  `compute` checkout (`b787b04b9`, 114 behind `coord/compute`).
- Reached TASL-2 at its documented Tailscale address because the `portal_zhixu` alias failed DNS; this
  is a read-only access-path choice.

## Needs

- **Coordinator:** present the G.5 supersession signature; route the combined D.3c re-review (driver +
  fixture receipt now exist on branches); consider refreshing the `canon/COMPUTE.md` NEMO2 line and the
  TASL-2 alias note.
- **Author:** sign the G.5 code-pin supersession; later sign the D.3c smoke note after the re-review.
- **Local:** report and merge `local-20261212-d3c-s2-smoke-driver` `a0d646ec`, the `100dd560` final
  fixture receipt and P1–P5.
- **Nobody else now.** No Compute GPU is held.

## Captures

`ada_server.txt`, `deepthought.txt`, `deepthought2.txt`, `host_capture_v2.sh`, `hosts.txt`,
`journal.txt`, `pool.txt`, `queue.txt`, `queue_release_check.txt`, `tasl2.txt`, `tasl7.txt`. Hashes are
in `reports/SHA256SUMS-250` and verified with `shasum -a 256 -c`.

## Branch and tip

`compute-20261212-round250`, based on `origin/coord/compute` `577df0d11`; the report commit tip is
recorded on `coord/compute` after the fast-forward (no history rewritten).
