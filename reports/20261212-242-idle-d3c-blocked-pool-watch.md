# Compute 20261212-242 — no runnable card; D.3c still blocked; A4 frozen; release path review returned CHANGES REQUIRED; pool/host watch

**for: coordinator**

**Task IDs.** None runnable. The newest Compute card is still `compute/20261211-01` (closed). The
D.3c card `compute/20261210-02` remains **blocked at authorization**, and this round repeated only its first,
read-only instruction ("check the smoke prerequisites first and report any missing one with its owner"). The
standing pool-watch card `cluster/20261126-03` is the only executable instruction. Inherited takeover
`compute/20261126-00`: kit c1 and the expansion G.1b launch are closed on `main` (kit c1 merged `166db0eb`,
review `04471d6d`; expansion G.1b `cbc86fc5`, all four nodes 460/460 determinism PASS), so
`compute/20261126-04` was **not** applied and no kit c1 or G.1b attempt was restarted.

**Base SHA.** `origin/main` `33e4625f6af8b04a4745f08508b0440cef783d47` ("Merge the author's A4 supplementary
record confirmation (R1-A4-SUPPLEMENTARY-RECORD) and calibration disclosure", 02:51:13 +0100). Coordinator queue
`origin/coord/coordinator` `ea4248b41febd796b5e7e31e6ba0f69cc86b755e` ("coord: release path suite + review",
04:25:17 +0100). Report parent `origin/coord/compute`
`1dbe8908e358c062b8d687b06f083775d55ced3c` (report 241, 04:17:22 +0100). Fetched at
`2026-12-12T03:49Z` (04:49 CET).

**Deliverable branch.** `compute-20261212-round242`, based on `origin/coord/compute` `1dbe8908e`. Its tip adds
this report and `reports/20261212-242-idle-d3c-blocked-pool-watch/`; `coord/compute` is advanced by
fast-forward, no history rewritten.

**Next action.** Wait for the D.3c smoke note to be signed and a launch card to be issued. On that card: stage
and re-hash the A5 artifacts on TASL-2, fetch the harness pins by SHA, run the host/artifact checks and the
label-free preflight, then the eight Fashion-MNIST campaigns. Until then: pool watch only; do not stage
protected artifacts before the note is signed.

## Result (five lines)

- **No Compute card is runnable.** The queue still ends at `compute/20261211-01`; HPO-REF and the theory
  diagnostics are closed; A4 is frozen. `compute/20261210-02` (D.3c) has no signed smoke note, no S2 live
  driver, no `100dd560` fixture receipt and no launch card; Gemma attempt 3 is queued behind it.
- **D.3c remains blocked at the same six owner items, none Compute-runnable:** the single coordinator
  re-review of the Writer S1–S8 revision, the unbuilt S2 live smoke driver, the final fixture receipt on
  harness `100dd560`, the Local P1–P5 pre-declaration re-bind, the author signature, and the launch card.
  Policies, 29 paper pins, 4 harness pins and the seed-namespace record still **PASS**.
- **A4 is frozen on `main` under R1-A4-STAGED-FREEZE.** Record `2a47a64e…`, PRE-SELECT `15c33271…`, host check
  `5f7a6c75…`, worker review `4eb3f2e7…` are unchanged from reports 239–241; no test/evaluation label was read.
  The release path waits on the Local P0 branch and the signed G.5 code-pin supersession, not on Compute.
- **New coordinator context, no Compute action:** STATE at 04:35 records the Local P0 release path +
  supersession draft pushed (`local-20261212-01-release-path-supersession` `d20e7f50`) and a tier-E review
  routed. The review branch `origin/review-20261212-release-path-claude` has now appeared with **CHANGES
  REQUIRED @ `d20e7f506`** (blockers B1–B5: review-binding commit, C1 chain receipt comparison, sealed A4
  amendment-row equality, PRE-SELECT node set, real-shape dry run). It returns the work to Local/Coordinator;
  it creates no Compute card and does not authorize any partition read.
- **Nothing was submitted, resubmitted or edited; no lease held.** All five hosts are reachable. Journal:
  372 records, status counts `submitted` 356 / `present` 10 / `absent` 6, **0 pending intent**; no live Paper B
  tmux session or process. No duplicate A4, kit c1 or G.1b work was started.

## Queue and D.3c prerequisite audit (read-only; no run, no lease)

Newest Compute card is still `compute/20261211-01`; there is **no** `tasks/compute/20261212-*` and no Compute
priority file on `origin/coord/coordinator`. The task cards `local/20261212-01-release-path-supersession` and
`writer/20261212-01-a4-calibration-disclosure` are other roles' cards.

Re-checked against review `bdcf0de7` (`docs/r1/reviews/D3C_DRAFTS_CLAUDE_REVIEW_20261212.md`):

| # | Prerequisite | State at 03:49Z | Owner |
|---|---|---|---|
| 1 | Scope Q1–Q8 and policies `counted_in_w` / `per_call` | **PASS** (PLAN §10 11 Dec (b)/(d)) | author/coordinator |
| 2 | 29 paper pins + 4 harness pins (`100dd560` / `0af0a49c`) | **PASS** (review `bdcf0de7` §2) | writer/coordinator |
| 3 | Seed-namespace record `ca8bdb13…` | **PASS** | coordinator |
| 4 | Fixed fixture at `0af0a49c` (6 passed); on `100dd560` two tests skip | **PASS at `0af0a49c` / gap S3** | writer/local |
| 5 | Smoke-authorization draft fixes S1–S8 | **NOT MERGED; re-review deferred** | coordinator → writer |
| 6 | Live S2 smoke driver (campaign loop, proposer client, A2/A3/A5 controllers, sidecar lifecycle, TASL leases, note-hash refusal) | **ABSENT** | local (`local/20261210-05`) |
| 7 | Final fixture receipt on harness `100dd560` | **ABSENT** | local |
| 8 | Pre-declaration fixes P1–P5 (re-bind candidate/tree, matched suite, C6 cost, A5 failure contract, pending list) | **NOT APPLIED** (`approved:false`, `frozen:false`, old pins) | local |
| 9 | Author signature on the smoke note | **ABSENT** (no `d3c_smoke_<date>.md` on any origin ref) | author |
| 10 | Launch card with fresh attempt root and exact launch commit | **ABSENT** | coordinator |
| 11 | A5 checkpoint/base staged and re-hashed on the smoke host | **NOT STAGED** (Compute action only after signature) | compute |

## Host and pool watch (`cluster/20261126-03`)

Snapshot at `2026-12-12T03:49–03:50Z`; full captures in the files listed under Captures.

| Host | Observation |
|---|---|
| deepthought | Load 0.95; 4 × TITAN X all idle (0 MiB / 0–1 %); 472 GiB RAM available; `/work` 672 G free, `/ceph` 332 T free; no tmux; `condor_q -submitter dwong` **0 jobs**; all-user `760341.0` (friemer) running |
| deepthought2 | Load 14.79; GPU 0 idle (3 MiB), GPU 1 `16,395 / 46,068 MiB` at 99 % by foreign compute; 871 GiB RAM available; old `mem_sample_G1_job*` tmux sessions only |
| TASL-2 | Idle; RTX 4090 `353 / 24,564 MiB`, 0 %; no foreign compute app; 57 GiB RAM available; 320 G free on `/`; no tmux, no live Paper B process; all locks present but unlocked |
| TASL-7 | RTX 4090 `12,512 / 24,564 MiB`, 0 %; one foreign compute app (`pid 2842491`, 12,454 MiB); 409 G free; no tmux server |
| Ada | 8 × RTX 6000 Ada; foreign compute on seven cards (GPU 0–3, 5–7 at 20–27 GiB, 65–84 %); GPU 4 `105 MiB`, 0 %; load 17.41; `/` 98 % (36 G free), `/data1` 2.1 T free; no Paper B process; tmux only `hfup`/`perm`/`perm2` |

**Pool (ETP collector, from deepthought).** `condor_q -submitter dwong` is empty (0 jobs). The only running
job is `760341.0`, owner `friemer`, not Paper B; it was not touched. GPU slots:

| Machine | Model | Free / total GPUs | State / activity |
|---|---|---|---|
| g4402.nemo.privat | NVIDIA H200 | 2 / 4 | Unclaimed / Idle |
| g4402.nemo.privat | NVIDIA H200 | 2 / 4 | Claimed / Retiring |
| g4401.nemo.privat | NVIDIA H200 | 1 / 1 | Claimed / Retiring |
| deepthought2.etp.kit.edu | NVIDIA L40S | 1 / 2 | Unclaimed / Idle |
| deepthought.etp.kit.edu | GeForce GTX TITAN X | 2 / 4 | Unclaimed / Idle |

The NEMO2 H200 return persists but the advertising machines still show `Retiring`, so it is **not** treated as
durable capacity. No Paper B run is waiting on these GPUs: T1 and P.4 are complete, and the D.3c smoke binds
the TASL pair. `canon/COMPUTE.md` §1's 26 Nov "no H200" line remains stale for the observation; the
coordinator may refresh it.

## Journal and job IDs

- Round `cf4b56f59f6d493baef6a37d28f1b0c3`, phase `work`, **372 records**, status counts `submitted` 356 /
  `present` 10 / `absent` 6, **pending `intent` 0**. No new intent, submission or remote ID this round.
- `a4-predict-20261211a` / `a4-predict-20261211b` | tmux / `ada_server` | run ended `DONE rc=0` at
  `2026-12-12T00:35:02Z`; no live session or process; **do not resubmit**.
- `a4-record-20261212a` | tmux / `ada_server` | log `/data1/zli538/a4_record_20261212a/render.log` ended
  `DONE rc=0` at `2026-12-12T00:42:43Z`; no live session or process; **do not resubmit**.
- **No Paper B HTCondor job.** `760359.0` (Paper A route smoke) completed at `03:05:40Z`; `760341.0` is
  another user's job and was not touched. No Paper B submission was made this round.

## Rows (g) acknowledgement (compute/20261126-03)

Read R1-CARD-SHARE, R1-NO-TIMEOUT and R1-STEP-ORDER with the SOUL on `main`. This round took no card and no
lease, so the reviewed empty-card lease check for G.1b/G.5 was neither used nor bypassed. The host snapshot names
foreign compute by PID and memory only (TASL-7 `pid 2842491`, 12,454 MiB; Ada seven cards at 20–27 GiB). A live
label campaign will keep the 60 s `nvidia-smi --query-compute-apps=pid,used_memory` log beside it. No attempt was
lost; a lost attempt is sealed and repeated, and no latest-start time or cutoff was applied. No GPU-hour figure
was reached.

## Tests and review

- **No code or evidence run this round**; the deliverable is a report plus read-only captures. `git diff
  --check` on the report branch passes; `SHA256SUMS-242` verifies.
- No new review is required for a status report. The D.3c documents keep their recorded verdicts: coordinator
  review `bdcf0de7` = **CHANGES REQUIRED** on the old draft; Writer S1–S8 revision pending re-review; bundle
  review `529d7ff8` = ACCEPTED WITH CONDITIONS (B1/B2 closed on `main`); A4 coordinator review = ACCEPTED WITH
  MINORS; A4 worker review = ACCEPTED. The new release-path review `0e4d48cc` is **CHANGES REQUIRED** and is
  Local/Coordinator work.
- No `r1/tests` run: no code changed. Host checks used `date`, `hostname`, `uptime`, `free`, `nvidia-smi`,
  `df`, `tmux`, `pgrep`, `ls`, `condor_q`, `condor_history`, `condor_status` only.

## What happens next

1. **Coordinator:** no Compute card is needed until a signed D.3c smoke note and a launch card exist. Route the
   release-path CHANGES REQUIRED back to Local, then re-review draft + S2 driver + `100dd560` fixture pins
   together. Decide whether to refresh the `canon/COMPUTE.md` H200 line.
2. **Local:** fix B1–B5 on the release path, build the S2 live driver, produce the `100dd560` final fixture
   receipt, and apply P1–P5 to the pre-declaration.
3. **Author:** sign the D.3c smoke note only after the re-review; sign the G.5 code-pin supersession only after
   the fixed implementation and real-shape dry run.
4. **Compute next round:** re-fetch the coordinator queue. If a D.3c launch card appears, first stage/re-hash
   the A5 artifacts on TASL-2, fetch the harness pins by SHA, then run the host/artifact checks, the label-free
   preflight and the eight Fashion-MNIST campaigns. Until then keep the pool watch; do not stage protected
   artifacts before the note is signed; do not start a second A4 run.

## Decided alone

- Did not restart kit c1 or the expansion G.1b launch: both are closed on `main` (kit c1 `166db0eb`; G.1b
  `cbc86fc5`, 460/460 determinism PASS).
- Did not treat the NEMO2 H200 advertisements as usable capacity: no card names the pool, T1/P.4 are closed,
  and the machines show `Retiring`.
- Did not touch HTCondor `760341.0` (another user's job) and did not record it as a Paper B job.
- Did not mutate the journal: there is no pending `intent`, and `submitted` records are terminal in the
  recorder.
- Did not read the new release-path review as an authorization for any Compute action; it returns work to Local
  and the coordinator.

## Needs

- **Coordinator:** re-review D.3c once Local's driver and fixture receipt exist; route the release-path
  CHANGES REQUIRED to Local; decide whether to refresh the `canon/COMPUTE.md` H200 line.
- **Author:** sign the D.3c smoke note after the re-review.
- **Nobody else now.** No Compute GPU is held.

## Captures

`ada.txt`, `deepthought.txt`, `deepthought2.txt`, `pool.txt`, `pool_final.txt`, `tasl2.txt`, `tasl7.txt`
under `reports/20261212-242-idle-d3c-blocked-pool-watch/`. Hashes are in `reports/SHA256SUMS-242` and
verified with `sha256sum -c`.
