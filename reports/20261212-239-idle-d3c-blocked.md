# Compute 20261212-239 — no runnable card; D.3c still blocked before the driver, fixture receipt and signature; NEMO2 H200s advertised again; pool/host watch

**for: coordinator**

**Task IDs.** There is **no new Compute card** after `compute/20261211-01`. The coordinator queue
`origin/coord/coordinator` is at `d6ad5b8c5` ("coord: fix Writer card name", 02:51:36 +0100) and still ends at that
card. `compute/20261210-02` (D.3c engineering smoke) remains **blocked at authorization**: this round ran only its
first, read-only instruction ("check the smoke prerequisites first and report any missing one with its owner").
Recurring `cluster/20261126-03` pool watch. Inherited takeover `compute/20261126-00`: kit c1 and the expansion G.1b
launch are closed on `main` (merged `166db0eb`; G.1b 460/460 determinism PASS); neither was restarted. No GPU lease,
host job or submission was created this round.

**Base SHA.** `origin/main` `33e4625f6af8b04a4745f08508b0440cef783d47` ("Merge the author's A4 supplementary record
confirmation (R1-A4-SUPPLEMENTARY-RECORD) and calibration disclosure", 02:51:13 +0100). Coordinator queue
`d6ad5b8c5ec56a481d2717b830c58fe4d712e74f` ("coord: fix Writer card name", 02:51:36 +0100). Earlier dispatch
`f16703c0c` ("coord: A4 frozen", 02:51:25 +0100). Report parent `origin/coord/compute`
`cd786be8c6862ea5f0590d428d9508436aff86a6` (report 238, 02:26:31 +0100). Last fetched at
`2026-12-12T02:07Z` (03:07 CET, after the coordinator's 03:07 round); `main` and the coordinator queue are unchanged
since 02:51, and no `20261212-*` Compute card exists.

**Deliverable branch.** `compute-20261212-round239`, based on `origin/coord/compute` `cd786be8c`. Its tip adds this
report and `reports/20261212-239-idle-d3c-blocked/`; `coord/compute` is advanced by fast-forward, no history
rewritten.

## Result (five lines)

- **No Compute card is runnable.** The queue still ends at `compute/20261211-01`; HPO-REF and the theory diagnostics
  are closed, and A4 is frozen. D.3c has no signed smoke note, no live driver and no launch card; Gemma attempt 3
  is queued behind the D.3c smoke; the test release waits on the Local P0 release path.
- **D.3c has six gating items left, none Compute-runnable:** merge of the Writer S1–S8 revision after coordinator
  re-review, the unbuilt live smoke driver (S2), the final fixture receipt on harness `100dd560` (S3), the Local P1–P5
  pre-declaration re-bind, the author signature, and the launch card. Policies, 29 paper pins, 4 harness pins and the
  seed-namespace record **PASS**.
- **A4 is frozen on `main` under R1-A4-STAGED-FREEZE:** published record, host check, PRE-SELECT and both review
  hashes match report 238 exactly; no test/evaluation release row was read. The release path now waits on the signed
  G.5 code-pin supersession and the reviewed release branch, both on the Local P0 card — not on Compute.
- **Pool watch: the NEMO2 H200s are advertised again.** From deepthought at 02:00Z the ETP pool shows `g4402.nemo.privat`
  4 × H200 (2 free in an `Unclaimed/Idle` slot; 2 in a `Claimed/Retiring` slot) and `g4401.nemo.privat` 1 × H200
  claimed by an all-user job (`760341.0`). The busy NEMO2 slots carry **`Retiring`** activity and g4401's parent is
  `Drained`. This contradicts `canon/COMPUTE.md` §1 (no H200 on 26 Nov); it is reported as an observation, not treated
  as stable capacity.
- **Nothing was submitted, resubmitted or edited; no lease held.** All five hosts are reachable; TASL-2 is idle,
  TASL-7's GPU is held by one foreign process, Ada carries foreign compute on all eight cards, and the only pool job is
  not Paper B. Journal: 372 records, **0 pending intent**; the A4 record run ended `DONE rc=0`; no duplicate A4 run.

## D.3c prerequisite audit (read-only; no run, no lease)

Current published state: `origin/main` `33e4625f6`, harness pins for `100dd560` / `0af0a49c`. The authoritative gap
list is the coordinator review `bdcf0de7` (`docs/r1/reviews/D3C_DRAFTS_CLAUDE_REVIEW_20261212.md`) and the cards
`compute/20261210-02` / `local/20261210-05`.

| # | Prerequisite | State now | Owner | Evidence |
|---|---|---|---|---|
| 1 | Scope Q1–Q8 and policies `counted_in_w` / `per_call` | **PASS** | author/coordinator | PLAN §10 11 Dec (b) and (d), `main`; pre-declaration slots filled |
| 2 | 29 paper pins at `8d7b1a3e` (tree `671e3c26…`), 4 harness pins at `100dd560` (tree `43d9078b…`) | **PASS** | writer/coordinator | review `bdcf0de7` §2; spot re-hash: `r1/c3/d3c_runner.py` `6cdd7e86…`, `sweep2/t1_tasl/g5_features.py` `b857da40…` match the pins on `main` |
| 3 | Seed-namespace checker byte-identical | **PASS** | coordinator | `docs/r1/reports/d3c_seed_namespaces_20261211.json` `ca8bdb13…` |
| 4 | Fixed fixture at `0af0a49c` (6 passed); on `100dd560` two fixture tests **skip** | **PASS at 0af0a49c / gap S3** | writer/local | review `bdcf0de7` §3; fixture manifest 12/12 |
| 5 | Smoke authorization draft fixes **S1–S8** | **NOT MERGED; re-review deferred** | coordinator → writer | `main` still has the pre-fix draft `892b0cb6…`; Writer revision `42927511…` is on `origin/writer-20261212-03-d3c-smoke-review-fixes` @ `d9adc780`; STATE 02:30 defers the re-review until items 6–7 exist so one review covers the draft, driver and fixture pins |
| 6 | Live D.3c smoke driver (S2: `HarnessCampaign`, A2/A3/A5 controllers, proposer client, sidecar lifecycle, TASL leases, stub endpoint, note-hash/`approved: true` refusal) | **ABSENT** | local (`local/20261210-05`) | no live driver module on `main`; `r1/c3/d3c_runner.py` is the C5 runner, not the S2 campaign driver; the revised draft's driver row is still `<pin>` "Pending implementation and independent Tier E review" |
| 7 | Final fixture receipt on harness `100dd560` (two funded verify calls, distinct pairs) | **ABSENT** | local | S3; the only fixture review on `main` is `D3C_FIXED_SMOKE_FIXTURE_INDEPENDENT_REVIEW_20261211.md`; no `100dd560` receipt exists |
| 8 | Pre-declaration fixes **P1–P5** (re-bind `paper_code_candidate`/`tree`, cite matched suite, C6 cost, A5 failure contract, pending list) | **NOT APPLIED** | local | `main` still pins `paper_code_candidate: 53f38821…` and `paper_code_tree: 2d79dc06…`; `approved: false`, `frozen: false` |
| 9 | Author signature on the smoke note | **ABSENT** | author | no `docs/r1/authorizations/d3c_smoke_<date>.md` on any origin ref; the draft still has `approved: false` and `<author signature>` |
| 10 | Launch card with fresh attempt root and exact launch commit | **ABSENT** | coordinator | newest Compute card is still `compute/20261211-01`; no D.3c launch binding |
| 11 | A5 checkpoint/base staged and re-hashed on the smoke host | **NOT STAGED** | compute (after signature) | source exists on Ada at `/data1/zli538/paperb_p4_phase2_20261206/out/trackp-p4-p2-a5-20261206-a/full/pooled/kev-4b-lr0.0001-s0/attempt-02/stage_s/best` (`heads.safetensors` `df9271c8…`, `manifest.json` `395c313d…`); not present on TASL-2. Pre-declaration §4 requires Compute to stage/rehash before any live sidecar use |

Two host facts the launch will need, re-checked this round rather than at admission:

- **TASL-2** is free and reachable: RTX 4090 `GPU-4d623e76…`, 353 MiB / 24,564 MiB used, 0 %, 57 GiB RAM available,
  320 GB free on `/`, no tmux server, no Paper B process. Its harness checkout at
  `/home/dowling/r1_tracks/work/autoresearch_harness` is at `9bb41680…` and **does not contain** `100dd560` or
  `0af0a49c`; the launch must fetch the pinned commits by SHA (or stage a checkout) before the smoke.
- **TASL-7** is reachable but its RTX 4090 is held by one foreign compute process (12,454 MiB, 99 %). The smoke binds
  the proposer to TASL-7; it may share only if the gemma proposer fits in the remaining ≈ 12 GiB, otherwise it waits.
  This is a host condition, not a STOP, and no one else's process was touched.

## A4 freeze and the release path

- Published A4 objects on `origin/main` still hash exactly to report 237/238's values:
  record `docs/r1/arms_frozen/A4_SUPPLEMENTARY_20261212.md` `2a47a64e…`,
  host check `docs/r1/reports/a4_record_20261212/HOST_CHECK.json` `5f7a6c75…`,
  worker review `docs/r1/reviews/A4_SUPPLEMENTARY_RECORD_REVIEW_20261212.md` `4eb3f2e7…`,
  PRE-SELECT `docs/r1/arms_frozen/A4_PRESELECT_20261212.json` `15c33271…`.
- PLAN §10 **12 Dec (a)** adds `R1-A4-SUPPLEMENTARY-RECORD` and `R1-A4-CALIBRATION-DISCLOSURE`; A4 is frozen under
  R1-A4-STAGED-FREEZE. `AUTHOR.md` now marks the confirmation row **CLOSED**.
- The release path is not Compute-ready: the signed G.5 code-pin supersession
  (`C3_SWEEP2_G5_TAILS_CODE_PIN_SUPERSESSION_DRAFT_20261210.md`) is still absent, and the release branch lineage needs
  its full review. `check_publication` stopping at that absent row is the expected state. No test/evaluation label was
  read this round.

## Host and pool watch (`cluster/20261126-03`)

Snapshot at `2026-12-12T02:00–02:01Z`; full captures in `pool.txt` and `hosts.txt`.

| Host | Observation |
|---|---|
| deepthought | Load 1.0; 4 × TITAN X all 0 MiB / 0 %; `condor_q -submitter dwong` **0 jobs**; 472 GiB RAM available; no tmux |
| deepthought2 | Load 7.3; GPU 0 idle (3 MiB), GPU 1 `25,815 / 46,068 MiB` at 99 % by another user; 882 GiB RAM available |
| TASL-2 | Idle; 353 / 24,564 MiB, 0 apps; 57 GiB RAM available; 320 GB free; no tmux |
| TASL-7 | GPU `12,512 / 24,564 MiB`, 99 %; one foreign compute app (12,454 MiB); 409 GB free; no tmux |
| Ada | 8 × RTX 6000 Ada; foreign compute apps on all 8 cards (11,405 MiB total; lowest GPU 4 at 105 MiB); load 39.7 (other users); `tmux` only `hfup`, `perm`, `perm2`; no Paper B process; `/` 98 % (36 GB free), `/data1` 2.1 TiB free |

**Pool (ETP collector, from deepthought).** `condor_q -submitter dwong` is empty; the only all-user job is
`760341.0` on `g4401.nemo.privat` (not Paper B). GPU slots:

| Machine | Model | Free / total GPUs | State / activity |
|---|---|---|---|
| g4402.nemo.privat | NVIDIA H200 | 2 / 4 | Unclaimed / Idle |
| g4402.nemo.privat | NVIDIA H200 | 2 / 4 | Claimed / Retiring |
| g4401.nemo.privat | NVIDIA H200 | 0 / 1 | Drained / Retiring |
| g4401.nemo.privat | NVIDIA H200 | 1 / 1 | Claimed / Retiring (job `760341.0`) |
| deepthought2.etp.kit.edu | NVIDIA L40S | 1 / 2 | Unclaimed / Idle |
| deepthought.etp.kit.edu | GeForce GTX TITAN X | 2 / 4 | Unclaimed / Idle |

TOpAS collector (`c03-001-140.gridka.de`): `c03-001-159` advertises Tesla V100S-PCIE-32GB in `Unclaimed/Idle` slots;
`c03-001-167` advertises A100-PCIE-40GB, mostly `Claimed/Busy`. The 26 Nov card's "no H200, H100 or A100 at all"
line is therefore stale for the H200. **No run is waiting on these H200s**: T1/P.4 are complete, and the D.3c smoke
binds the TASL pair, not the pool. The coordinator may want to refresh `canon/COMPUTE.md` §1/§6 once the return is
stable; the `Retiring` state means the observation should not be read as durable capacity yet.

## Journal and job IDs

- Round `d3a56c35…`, phase `work`, **372 records**, status counts `submitted` 356 / `present` 10 / `absent` 6,
  **pending `intent` 0**. No new intent, submission or remote ID this round.
- `a4-record-20261212a` | tmux / `ada_server` | log `/data1/zli538/a4_record_20261212a/render.log` ends
  `DONE rc=0`, `utc_end=2026-12-12T00:42:43Z`; no live tmux session or process. The record re-rendered
  `2a47a64e…` and host check `5f7a6c75…`, matching `main`.
- `a4-predict-20261211a` / `a4-predict-20261211b` | tmux / `ada_server` | run ended `DONE rc=0` at `00:35:02Z`;
  no live session or process.
- `submitted` is a terminal journal state here, not a pending submission: the recorder only reconciles `intent`
  records and this round found none, so the journal was left unchanged.

## Tests and review

- **No code or evidence run this round**; the deliverable is a report plus read-only captures. `git diff --check`
  on the report branch passes.
- No new review is required for a status report. The D.3c documents keep their recorded verdicts: coordinator review
  `bdcf0de7` = **CHANGES REQUIRED** on the old draft, Writer S1–S8 revision pending re-review; bundle review
  `529d7ff8` = ACCEPTED WITH CONDITIONS (B1/B2 closed on `main`); A4 coordinator review `daa2dd90` = ACCEPTED WITH
  MINORS; A4 worker review `4eb3f2e7` = ACCEPTED.
- No `r1/tests` run: no code changed. Host checks used `hostname`, `id`, `uname`, `uptime`, `nvidia-smi`, `free`, `df`,
  `tmux`, `ps`, `pgrep`, `ls`, `find`, `git rev-parse`/`cat-file`, `condor_q`, `condor_status`, `tail` only.

## What happens next

1. **Coordinator:** hold the single D.3c re-review until Local has the S2 driver and the `100dd560` fixture receipt,
   then review draft + driver + fixture pins together; keep the smoke note and launch addendum separate. Update the
   COMPUTE.md capacity line if the NEMO2 H200 return persists. No Compute card is needed until a signed note and
   launch card exist.
2. **Local:** after `local/20261212-01` (P0 release path + supersession), build the S2 live driver and the `100dd560`
   final fixture receipt, and apply P1–P5 to the pre-declaration.
3. **Author:** sign the D.3c smoke note only after the re-review; the A4 confirm row is closed.
4. **Compute next round:** re-fetch the coordinator queue; if a D.3c launch card appears, first stage/re-hash the A5
   artifacts on TASL-2, fetch the harness pins by SHA, then run the host/artifact checks, the label-free preflight and
   the eight Fashion-MNIST campaigns. Until then keep the pool watch; do not stage protected artifacts before the
   note is signed; do not start a second A4 run.

## Decided alone

- Ran the card's prerequisite check read-only and did not build, stage, launch or lease anything; the unsigned note
  and the unbuilt driver make any host step premature.
- Did not treat the NEMO2 H200 advertisements as usable capacity for any run: no card names the pool, T1/P.4 are
  closed, and the machines show `Retiring`.
- Did not mutate the journal: there is no pending `intent`, and `submitted` records are terminal in the recorder.

## Needs

- **Coordinator:** route the Writer S1–S8 revision to re-review once Local's driver and fixture receipt exist; card
  Local for P1–P5 + the S2 driver + the `100dd560` fixture receipt; decide whether to refresh the COMPUTE.md H200 line.
- **Author:** sign the D.3c smoke note after the re-review.
- **Nobody else now.** No Compute GPU is held.

## Captures

`a4.txt`, `d3c.txt`, `hosts.txt`, `journal-tail.txt`, `pool.txt`, `queue.txt` under
`reports/20261212-239-idle-d3c-blocked/`. Hashes are in `reports/SHA256SUMS-239` and verified with
`sha256sum -c`.
