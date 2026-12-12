# Compute 20261212-243 — no runnable card; D.3c still blocked; TASL-7's card is free again; A4 frozen; pool/host watch

**for: coordinator**

**Task IDs.** None runnable. The newest Compute card is still `compute/20261211-01` (closed), and there is
**no `tasks/compute/20261212-*`** on `origin/coord/coordinator`. `compute/20261210-02` (P1 D.3c code-diff
sidecar engineering smoke) remains **blocked at authorization**; this round ran only its first, read-only
instruction ("check the smoke prerequisites first and report any missing one with its owner"). The standing
`cluster/20261126-03` pool watch is the only executable instruction. Inherited takeover `compute/20261126-00`:
kit c1 is closed on `main` (merged `166db0eb`, review `04471d6d`) and expansion G.1b is closed
(`cbc86fc5`, all four nodes 460/460 determinism PASS), so `compute/20261126-04` was **not** applied and neither
kit c1 nor G.1b was restarted. No GPU lease, host job or remote submission was created this round.

**Base SHA.** `origin/main` `33e4625f6af8b04a4745f08508b0440cef783d47` ("Merge the author's A4 supplementary
record confirmation (R1-A4-SUPPLEMENTARY-RECORD) and calibration disclosure", 2026-12-12 02:51:13 +0100).
Coordinator queue `origin/coord/coordinator` `eaa48ad29e1c496fc5a68fc624fea87d66b922c9`
("coord: release-path suite result", 05:07:10 +0100). Report parent `origin/coord/compute`
`f5e46dd29ef0797bf9fc1b6649b530b3dcd88a80` (report 242, 04:51:33 +0100). Fetched at
`2026-12-12T04:23:46Z` (05:23 CET); `main`, the coordinator queue and `coord/compute` were unchanged after
the fetch.

**Deliverable branch.** `compute-20261212-round243`, based on `origin/coord/compute` `f5e46dd29`. Its tip
adds this report and `reports/20261212-243-idle-d3c-blocked-pool-watch/`; `coord/compute` is advanced by
fast-forward, no history rewritten.

**Next action.** Wait for the signed D.3c smoke note and a launch card. On that card: stage and re-hash the
A5 checkpoint/base on TASL-2, fetch the harness pins by SHA, run the host/artifact checks and the label-free
preflight, then the eight Fashion-MNIST campaigns. Until then: pool watch only; do not stage protected
artifacts before the note is signed; do not start a second A4 run.

## Result (five lines)

- **No Compute card is runnable.** The queue still ends at `compute/20261211-01`; HPO-REF and the theory
  diagnostics are closed; A4 is frozen. `compute/20261210-02` (D.3c) has no signed smoke note, no S2 live
  driver, no `100dd560` fixture receipt and no launch card; Gemma attempt 3 is queued behind it.
- **D.3c remains blocked at the same six owner items, none Compute-runnable:** the single coordinator
  re-review of the Writer S1–S8 revision, the unbuilt S2 live smoke driver, the final fixture receipt on
  harness `100dd560`, the Local P1–P5 pre-declaration re-bind, the author signature, and the launch card.
  Policies, 29 paper pins, 4 harness pins and the seed-namespace record still **PASS**.
- **A4 is frozen on `main` under R1-A4-STAGED-FREEZE.** Record `2a47a64e…`, PRE-SELECT `15c33271…`, host
  check `5f7a6c75…` and worker review `4eb3f2e7…` are unchanged from reports 237–242; no test/evaluation
  label was read. The release path waits on the Local P0 branch and the signed G.5 code-pin supersession,
  both Local/Coordinator work, not Compute.
- **Host delta: TASL-7's card is free again.** The foreign `probe_server` (`tianyu`, pid `2842491`,
  12,454 MiB) that held the RTX 4090 in reports 239–242 is gone; the card now reads 48 MiB / 24,564 MiB at
  0 %, with no tmux server and no Paper B process. TASL-2 is idle, Ada has only GPU 4 free (105 MiB) while
  seven cards carry foreign compute, deepthought2 has GPU 0 idle and GPU 1 foreign-busy, and
  `condor_q -allusers` is now **empty**.
- **Nothing was submitted, resubmitted or edited; no lease held.** All five hosts are reachable. Journal
  `384adbd3…`, phase `work`, **372 records**, status counts `submitted` 356 / `present` 10 / `absent` 6,
  **0 pending intent**; no live Paper B tmux session or process. No duplicate A4, kit c1 or G.1b work was
  started. The journal's `submitted` records are terminal here, not pending submissions.

## Queue and D.3c prerequisite audit (read-only; no run, no lease)

Newest Compute card is still `compute/20261211-01`; there is no `tasks/compute/20261212-*` and no Compute
priority file on `origin/coord/coordinator`. The cards `local/20261212-01-release-path-supersession` and
`writer/20261212-01-a4-calibration-disclosure` are other roles' cards.

The authoritative gap list remains the coordinator review `bdcf0de7`
(`docs/r1/reviews/D3C_DRAFTS_CLAUDE_REVIEW_20261212.md`) and cards `compute/20261210-02` /
`local/20261210-05`. Re-checked at `04:23Z`:

| # | Prerequisite | State at `04:23Z` | Owner |
|---|---|---|---|
| 1 | Scope Q1–Q8 and policies `counted_in_w` / `per_call` | **PASS** (PLAN §10 11 Dec (b)/(d) on `main`) | author/coordinator |
| 2 | 29 paper pins + 4 harness pins (`100dd560` / `0af0a49c`) | **PASS** (review `bdcf0de7` §2) | writer/coordinator |
| 3 | Seed-namespace record `ca8bdb13…` | **PASS** | coordinator |
| 4 | Fixed fixture at `0af0a49c` (6 passed); on `100dd560` two tests skip | **PASS at `0af0a49c` / gap S3** | writer/local |
| 5 | Smoke-authorization draft fixes S1–S8 | **NOT MERGED; re-review deferred** (`main` still `approved: false`, `signed_by: <author signature>`; Writer revision on `origin/writer-20261212-03-d3c-smoke-review-fixes` @ `d9adc780`) | coordinator → writer |
| 6 | Live S2 smoke driver (campaign loop, proposer client, A2/A3/A5 controllers, sidecar lifecycle, TASL leases, note-hash/`approved: true` refusal) | **ABSENT** | local (`local/20261210-05`) |
| 7 | Final fixture receipt on harness `100dd560` | **ABSENT** | local |
| 8 | Pre-declaration fixes P1–P5 (re-bind candidate/tree, matched suite, C6 cost, A5 failure contract, pending list) | **NOT APPLIED** (`D3C_PREDECLARATION_DRAFT_20261212.md`: `approved: false`, `frozen: false`, `paper_code_candidate: 53f38821…`, `paper_code_tree: 2d79dc06…`) | local |
| 9 | Author signature on the smoke note | **ABSENT** (no `d3c_smoke_<date>.md` on any origin ref) | author |
| 10 | Launch card with fresh attempt root and exact launch commit | **ABSENT** | coordinator |
| 11 | A5 checkpoint/base staged and re-hashed on the smoke host | **NOT STAGED** (Compute action only after signature) | compute |

Concurrent context, not a Compute action: the Local P0 release-path review is
`origin/review-20261212-release-path-claude` @ `0e4d48cc4e4fd69a3996693556885da05f54e9f3`
("review(r1): independent tier-E review of release path and G.5 code-pin supersession"), verdict
**CHANGES REQUIRED @ `d20e7f506`** with four real-shape blockers (review-binding commit, C1 chain receipt,
exact A4 amendment-row equality, PRE-SELECT node set). It returns work to Local/Coordinator and does not
authorize any partition read or Compute action.

## Host and pool watch (`cluster/20261126-03`)

Snapshot at `2026-12-12T04:22–04:23Z`; full captures in the files listed under Captures.

| Host | Observation |
|---|---|
| deepthought | Load 1.02; 4 × TITAN X all idle (0 MiB / 0–1 %); 472 GiB RAM available; `/work` 672 G free, `/ceph` 332 T free; no Paper B tmux |
| deepthought2 | GPU 0 idle (3 MiB), GPU 1 `16,395 / 46,068 MiB` at 99 % by foreign compute; 871 GiB RAM available; only old `mem_sample_G1_job*` tmux sessions |
| TASL-2 | Idle; RTX 4090 `353 / 24,564 MiB`, 0 %; 57 GiB RAM available; 320 G free on `/`; no tmux server, no live Paper B process |
| TASL-7 | **Changed:** RTX 4090 `48 / 24,564 MiB`, 0 %; the foreign compute process is gone; 59 GiB RAM available; 409 G free; no tmux server |
| Ada | 8 × RTX 6000 Ada; foreign compute on seven cards (GPU 0,2,3,5,6,7 at 26.3–27.1 GiB, 79–95 %; GPU 1 at 3.3 GiB, 0 %); GPU 4 free (105 MiB, 0 %); 284 GiB RAM available; `/data1` 2.1 T free; no Paper B process; tmux only `hfup`/`perm`/`perm2` |

**Pool (ETP collector, from deepthought).** `condor_q -allusers` is **empty** at `04:23Z` (the Paper A route
smoke `760359.0` completed at `03:05:40Z` in report 241 and no job remains). GPU slots:

| Machine | Model | Free / total GPUs | State / activity |
|---|---|---|---|
| g4402.nemo.privat | NVIDIA H200 | 2 / 4 | Unclaimed / Idle |
| g4402.nemo.privat | NVIDIA H200 | 2 / 4 | Claimed / Retiring |
| g4401.nemo.privat | NVIDIA H200 | 1 / 1 | Claimed / Retiring |
| deepthought2.etp.kit.edu | NVIDIA L40S | 1 / 2 | Unclaimed / Idle |
| deepthought.etp.kit.edu | GeForce GTX TITAN X | 2 / 4 | Unclaimed / Idle |

The NEMO2 H200 return persists but the advertising machines still show `Retiring`, so it is **not** treated
as durable capacity. No Paper B run is waiting on these GPUs: T1 and P.4 are complete, and the D.3c smoke
binds the TASL pair. `canon/COMPUTE.md` §1's 26 Nov "no H200" line remains stale for the observation; the
coordinator may refresh it.

## Journal and job IDs

- Round `384adbd3801a4ef18314fccfa14fb4cb`, phase `work`, **372 records**, status counts `submitted` 356 /
  `present` 10 / `absent` 6, **pending `intent` 0**. No new intent, submission or remote ID this round.
- `a4-predict-20261211a` / `a4-predict-20261211b` | tmux / `ada_server` | run ended `DONE rc=0` at
  `2026-12-12T00:35:02Z`; `/data1/zli538/a4-predict-20261211a/DONE` present; no live session or process;
  **do not resubmit**.
- `a4-record-20261212a` | tmux / `ada_server` | `/data1/zli538/a4_record_20261212a/render.log` ends
  `DONE rc=0`, `utc_end=2026-12-12T00:42:43Z`, `host_check_sha256=5f7a6c75…`; no live session or process;
  **do not resubmit**.
- **No Paper B HTCondor job.** `condor_q -allusers` is empty; no submission, resubmission or request edit
  was made this round.

## Rows (g) acknowledgement (compute/20261126-03)

Read R1-CARD-SHARE, R1-NO-TIMEOUT and R1-STEP-ORDER with the SOUL on `main`. This round took no card and no
lease, so the reviewed empty-card lease check for G.1b/G.5 was neither used nor bypassed. The host snapshot
names foreign compute by PID, memory and utilisation only (TASL-7 had no foreign process at this snapshot;
Ada seven cards at 26–27 GiB). A live label campaign will keep the 60 s
`nvidia-smi --query-compute-apps=pid,used_memory` log beside it. No attempt was lost; a lost attempt is
sealed and repeated, and no latest-start time or cutoff was applied. No GPU-hour figure was reached.

## Tests and review

- **No code or evidence run this round**; the deliverable is a report plus read-only captures. `git diff
  --check` on the report branch passes; `SHA256SUMS-243` verifies with `sha256sum -c`.
- No new review is required for a status report. The D.3c documents keep their recorded verdicts:
  coordinator review `bdcf0de7` = **CHANGES REQUIRED** on the old smoke draft / pre-declaration accepted as
  a draft with fixes P1–P5; Writer S1–S8 revision pending re-review; bundle review `529d7ff8` = ACCEPTED
  WITH CONDITIONS (B1/B2 closed on `main`); A4 coordinator review = ACCEPTED WITH MINORS; A4 worker review
  = ACCEPTED. The release-path review `0e4d48cc` = **CHANGES REQUIRED** and is Local/Coordinator work.
- No `r1/tests` run: no code changed. Host checks used `date`, `hostname`, `uptime`, `free`, `nvidia-smi`,
  `df`, `tmux`, `pgrep`, `ls`, `condor_q`, `condor_status` only.

## What happens next

1. **Coordinator:** no Compute card is needed until a signed D.3c smoke note and a launch card exist. Route
   the release-path CHANGES REQUIRED back to Local, then re-review the D.3c draft + S2 driver + `100dd560`
   fixture pins together. Decide whether to refresh the `canon/COMPUTE.md` H200 line.
2. **Local:** fix the release-path blockers, build the S2 live driver, produce the `100dd560` final fixture
   receipt, and apply P1–P5 to the pre-declaration.
3. **Author:** sign the D.3c smoke note only after the re-review; sign the G.5 code-pin supersession only
   after the fixed implementation and real-shape dry run.
4. **Compute next round:** re-fetch the coordinator queue. If a D.3c launch card appears, first stage/re-hash
   the A5 artifacts on TASL-2, fetch the harness pins by SHA, then run the host/artifact checks, the
   label-free preflight and the eight Fashion-MNIST campaigns. Until then keep the pool watch; do not stage
   protected artifacts before the note is signed; do not start a second A4 run.

## Decided alone

- Did not restart kit c1 or the expansion G.1b launch: both are closed on `main` (kit c1 `166db0eb`;
  G.1b `cbc86fc5`, 460/460 determinism PASS).
- Did not treat the NEMO2 H200 advertisements as usable capacity: no card names the pool, T1/P.4 are closed,
  and the machines show `Retiring`.
- Did not touch any foreign process or the all-user pool (now empty) and did not record any non-Paper-B job
  as a Paper B job.
- Did not mutate the journal: there is no pending `intent`, and `submitted` records are terminal in the
  recorder.
- Did not read the release-path review as an authorization for any Compute action; it returns work to Local
  and the coordinator.

## Needs

- **Coordinator:** re-review D.3c once Local's driver and fixture receipt exist; route the release-path
  CHANGES REQUIRED to Local; decide whether to refresh the `canon/COMPUTE.md` H200 line.
- **Author:** sign the D.3c smoke note after the re-review; later sign the G.5 code-pin supersession.
- **Nobody else now.** No Compute GPU is held.

## Captures

`a4.txt`, `d3c.txt`, `deepthought.txt`, `deepthought2.txt`, `journal-tail.txt`, `pool.txt`, `queue.txt`,
`tasl2.txt`, `tasl7.txt`, `ada.txt` under
`reports/20261212-243-idle-d3c-blocked-pool-watch/`. Hashes are in `reports/SHA256SUMS-243` and verified
with `sha256sum -c`.
