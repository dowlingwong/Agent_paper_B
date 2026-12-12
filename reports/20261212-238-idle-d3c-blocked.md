# Compute 20261212-238 — no runnable card; D.3c still blocked before the live driver, fixture receipt and signature; pool/host watch and journal reconciliation

**for: coordinator**

**Task IDs.** There is **no new Compute card** after `compute/20261211-01`; the coordinator queue
`origin/coord/coordinator` is at `91bf98cc` (round 02:30) and still ends at that card. `compute/20261210-02`
(D.3c engineering smoke) remains **blocked at authorization**: this round ran only its first,
read-only instruction ("check the smoke prerequisites first and report any missing one with its
owner"). Recurring `cluster/20261126-03` pool watch. Inherited takeover `compute/20261126-00`: kit c1
and the expansion G.1b launch are closed on `main` (merged `166db0eb`; G.1b 460/460 determinism
PASS); neither was restarted. No GPU lease, host job or submission was created this round.

**Base SHA.** `origin/main` `8864acebb96fec8b2b2a3b35ae3cef8b057c6bb9` ("Merge the coordinator
review of the D.3c drafts (changes required)", 02:01:06 +0100). Coordinator queue
`91bf98cc7f2282249c1b996c0f6ce66c17d05fae` ("coord: round 02:30", 02:24:54 +0100; its STATE entry
records that Writer applied S1–S8 and that re-review is deferred until Local's driver and final-fixture
receipt exist). Earlier dispatch `6c1b7a3cc` ("D.3c draft fixes carded", 02:01:13 +0100).
Report parent `origin/coord/compute` `9d7c8980429b89bbc77d4e50914c697345b90f71` (report 237,
01:50:41 +0100). Fetched again at `2026-12-12T01:26Z`; `main` unchanged, the coordinator STATE only.

**Deliverable branch.** `compute-20261212-round238`, based on `origin/coord/compute` `9d7c89804`.
Its tip adds this report and `reports/20261212-238-idle-d3c-blocked/`; `coord/compute` is advanced
by fast-forward, no history rewritten.

## Result (five lines)

- **No Compute card is runnable.** A4 is delivered and published pending the author's confirm row;
  HPO-REF and the theory diagnostics are merged and closed; D.3c has no signed note, no live driver
  and no launch card; Gemma attempt 3 is queued behind the D.3c smoke; the test release and full C1
  wait on the Local P0 release path and author signatures.
- **D.3c has five gating items left, none Compute-runnable:** merge of the Writer S1–S8 revision
  after coordinator re-review, the unbuilt live smoke driver (S2), the final fixture receipt on
  harness `100dd560` (S3), the Local P1–P5 pre-declaration re-bind, and the author signature +
  launch card. Policies, 29 paper pins, 4 harness pins and the seed-namespace record **PASS**.
- **All five hosts are reachable now, including TASL-2** (unreachable in report 237): TASL-2 idle
  (353 MiB used, 57 GiB RAM available, 320 GB free, no lease). TASL-7's GPU is occupied by
  `tianyu` `probe_server` (12,454 MiB, 86–91 %), so the proposer card is not free. Ada GPU 7 is
  empty; Ada load is high from other users (39.8).
- **Pool: 0 Paper B HTCondor jobs**; the only user job is `friemer` `760341.0` (running, not Paper
  B). No Paper B process or lease on any host. Nothing was submitted, resubmitted or edited.
- **A4 published bytes match report 237 exactly** and the record/host-check/review hashes are
  unchanged on `main`. The confirm row is still pending the author. The journal still holds
  `a4-record-20261212a` as `submitted`; its remote evidence is `DONE rc=0` at `00:42:43Z` with no
  live tmux session or process, so the next **recovery** phase should mark it `absent`.

## D.3c prerequisite audit (read-only; no run, no lease)

Current published state: `origin/main` `8864acebb`, harness pins for `100dd560` / `0af0a49c`.
The authoritative gap list is the coordinator review `bdcf0de7`
(`docs/r1/reviews/D3C_DRAFTS_CLAUDE_REVIEW_20261212.md`) and the cards `compute/20261210-02` /
`local/20261210-05`.

| # | Prerequisite | State now | Owner | Evidence |
|---|---|---|---|---|
| 1 | Scope Q1–Q8 and policies `counted_in_w` / `per_call` | **PASS** | author/coordinator | PLAN §10 11 Dec (b) and (d), `main`; pre-declaration slots filled |
| 2 | 29 paper pins at `8d7b1a3e` (tree `671e3c26…`), 4 harness pins at `100dd560` (tree `43d9078b…`) | **PASS** | writer/coordinator | review `bdcf0de7` §2; spot re-hash: `r1/c3/d3c_runner.py` `6cdd7e86…`, `sweep2/t1_tasl/g5_features.py` `b857da40…` match the pins on `main` |
| 3 | Seed-namespace checker byte-identical | **PASS** | coordinator | `docs/r1/reports/d3c_seed_namespaces_20261211.json` `ca8bdb13…` |
| 4 | Fixed fixture at `0af0a49c` (6 passed); on `100dd560` two fixture tests **skip** | **PASS at 0af0a49c / gap S3** | writer/local | review `bdcf0de7` §3; fixture manifest 12/12 |
| 5 | Smoke authorization draft fixes **S1–S8** | **NOT MERGED; re-review deferred** | coordinator → writer | `main` still has the pre-fix draft `892b0cb6…`; Writer revision `42927511…` is on `origin/writer-20261212-03-d3c-smoke-review-fixes` @ `d9adc780`; STATE 02:30 defers the re-review until items 6–7 exist so one review covers the draft, driver and fixture pins |
| 6 | Live D.3c smoke driver (S2: `HarnessCampaign`, A2/A3/A5 controllers, proposer client, sidecar lifecycle, TASL leases, stub endpoint, note-hash/`approved: true` refusal) | **ABSENT** | local (`local/20261210-05`) | no driver module on `main`; the revised draft's driver row is still `<pin>` "Pending implementation and independent Tier E review" |
| 7 | Final fixture receipt on harness `100dd560` (two funded verify calls, distinct pairs) | **ABSENT** | local | S3; the integrated test exercises one funded call today |
| 8 | Pre-declaration fixes **P1–P5** (re-bind `paper_code_candidate`/`tree`, cite matched suite, C6 cost, A5 failure contract, pending list) | **NOT APPLIED** | local | `main` still pins `paper_code_candidate: 53f38821…` (pre-merge branch commit; its `g5_features.py` is `2f0b609b…`, not the pinned `b857da40…`); `approved: false`, `frozen: false` |
| 9 | Author signature on the smoke note | **ABSENT** | author | no `docs/r1/authorizations/d3c_smoke_<date>.md` on any origin ref |
| 10 | Launch card with fresh attempt root and exact launch commit | **ABSENT** | coordinator | newest Compute card is still `compute/20261211-01`; no D.3c launch binding |
| 11 | A5 checkpoint/base staged and re-hashed on the smoke host | **NOT STAGED** | compute (after signature) | source exists on Ada at `/data1/zli538/paperb_p4_phase2_20261206/out/trackp-p4-p2-a5-20261206-a/full/pooled/kev-4b-lr0.0001-s0/attempt-02/stage_s/best`; pre-declaration §4 requires Compute to stage/rehash before any live sidecar use; not present on TASL-2 |

Two host facts the launch will need, reported now rather than at admission:

- **TASL-2** is free and reachable: RTX 4090 `GPU-4d623e76…`, 353 MiB / 24,564 MiB used, 0 %,
  57 GiB RAM available, 320 GB free on `/`, no `.lock` in `r1_tracks`/`r1_trackp` in the last 24 h,
  no tmux server. Its harness checkout at `/home/dowling/r1_tracks/work/autoresearch_harness` is
  at `9bb41680…` and **does not contain** `100dd560` or `0af0a49c`; the launch must fetch the
  pinned commits by SHA (or stage a checkout) before the smoke.
- **TASL-7** is reachable but its RTX 4090 is occupied by another user's `probe_server`
  (`tianyu`, PID `2842491`, 12,454 MiB, 86–91 %). The smoke binds the proposer to TASL-7; it may
  share only if the gemma proposer fits in the remaining ≈ 12 GiB, otherwise it waits. This is a
  host condition, not a STOP, and no one else's process was touched.

## Host and pool watch (`cluster/20261126-03`)

Snapshot at `2026-12-12T01:25Z`; full captures in `pool.txt` and `hosts.txt`.

| Host | Observation |
|---|---|
| deepthought | Load 1.15; 4 × TITAN X all 0 MiB / 0 %; `condor_q -submitter dwong` **0 jobs**; `condor_q -allusers` 1 running job `760341.0` (`friemer`), not Paper B |
| deepthought2 | Load 7.5; GPU 0 idle (3 MiB), GPU 1 `25,815 / 46,068 MiB` at 99 % by another user |
| TASL-2 | Idle; 353 / 24,564 MiB, 0 %; 57 GiB RAM available; 320 GB free; no lease, no tmux |
| TASL-7 | GPU `12,512 / 24,564 MiB`, 86–91 %; foreign `tianyu` `probe_server`; 409 GB free |
| Ada | 8 × RTX 6000 Ada; GPU 7 empty (5 MiB), GPU 4 near-empty (105 MiB), GPU 3 at 96 % by another user; load 39.8 (other users); `/data1` 2.1 TiB free; tmux only `hfup`, `perm`, `perm2`; no A4/A5 process |

No Paper B batch job was submitted, resubmitted or edited. No request was changed to obtain a slot.

## A4 publication and journal

- Published A4 objects on `origin/main` still hash exactly to report 237's values:
  record `2a47a64ecdf88be9f1d58ca0a06897c48e6475592d4c6d9130fd0ceaf8723c63`,
  host check `5f7a6c7585e3392da7bbe4d03808e05301768c59e70b59b5fc888649c6996028`,
  review `4eb3f2e7fc62a1ad76075c966056d36a903e1b197294c8e3e479717c34effb1c`,
  PRE-SELECT `15c33271693c95c3607eacaac203b450d51db5842155f4224864241a550a12f2`.
  `PLAN.md` has not changed; the `R1-A4-SUPPLEMENTARY-RECORD` confirm row is still open in
  `AUTHOR.md` ("Confirm the A4 supplementary record", 12 Dec).
- **Journal.** Round `bfd71bce…`, phase `work`, 372 records. `a4-record-20261212a` is still
  `submitted`; the render log ends `DONE rc=0`, `utc_end=2026-12-12T00:42:43Z`, and no tmux
  session or process remains. `a4-predict-20261211b` is still `submitted` and `a4-predict-20261211a` is `present`; the A4 run
  ended `DONE rc=0` at `00:35:02Z` and no process remains. The recorder accepts `absent` only in
  `phase=recovery`, so this round did not mutate them; the next recovery pass should reconcile
  them with this evidence.

## Tests and review

- **No code or evidence run this round**; the deliverable is a report plus read-only captures.
  `git diff --check` on the report branch passes.
- No new review is required for a status report. The D.3c documents keep their recorded verdicts:
  coordinator review `bdcf0de7` = **CHANGES REQUIRED** on the old draft, writer S1–S8 revision
  pending re-review; bundle review `529d7ff8` = ACCEPTED WITH CONDITIONS (B1/B2 closed on `main`).
- No `r1/tests` run: no code changed. Host checks used `hostname`, `nvidia-smi`, `free`, `df`,
  `find`, `git rev-parse`/`cat-file`, `condor_q`, `ps` only.

## What happens next

1. **Coordinator:** hold the single D.3c re-review until Local has the S2 driver and the
   `100dd560` fixture receipt, then review draft + driver + fixture pins together; keep the smoke
   note and launch addendum separate. No Compute card is needed until a signed note and launch
   card exist.
2. **Local:** after `local/20261212-01` (P0 release path), build the S2 live driver and the
   `100dd560` final fixture receipt, and apply P1–P5 to the pre-declaration.
3. **Author:** the only open A4 item is the supplementary-record confirm row; the D.3c smoke
   signature comes only after the re-review.
4. **Compute next round:** re-fetch the coordinator queue; if a D.3c launch card appears, first
   stage/re-hash the A5 artifacts on TASL-2, fetch the harness pins by SHA, then run the host /
   artifact checks, the label-free preflight and the eight Fashion-MNIST campaigns. Until then keep
   the pool watch; do not start a second A4 run; do not stage protected artifacts before the note
   is signed.

## Decided alone

- Ran the card's prerequisite check read-only and did not build, stage, launch or lease anything;
  the unsigned note and the unbuilt driver make any host step premature.
- Did not mark the journal `absent` in `phase=work`; the recorder correctly refuses that outside
  recovery.
- Did not re-run the A4 record checks or the D.3c fixture suite: their independent reviews and
  hashes are already on `main`, and this round had no code change.

## Needs

- **Coordinator:** route the Writer S1–S8 revision to re-review; card Local for P1–P5 + the live
  driver + the `100dd560` fixture receipt; keep the D.3c launch card unissued until the signature.
- **Author:** confirm the A4 supplementary record (existing AUTHOR.md row); later, sign the D.3c
  smoke note.
- **Nobody else now.** No Compute GPU is held.

## Journal and job IDs

| Key | Kind / host | State |
|---|---|---|
| `a4-record-20261212a` | tmux / `ada_server`, pane `2158327` | `DONE rc=0` at `00:42:43Z`; log `/data1/zli538/a4_record_20261212a/render.log`; no live session/process; journal still `submitted` → recovery should mark `absent` |
| `a4-predict-20261211a` / `a4-predict-20261211b` | tmux / `ada_server` | `DONE rc=0` at `00:35:02Z`; no live session/process; journal records open → recovery should reconcile |
| — | — | **No new intent, submission or remote ID this round** |

## Captures

`a4.txt`, `d3c.txt`, `queue.txt`, `pool.txt`, `hosts.txt`, `journal-tail.txt` under
`reports/20261212-238-idle-d3c-blocked/`. Hashes are in `reports/SHA256SUMS-238` and verified
with `sha256sum -c`.
