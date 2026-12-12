# Compute 20261212-252 — no runnable Compute card; D.3c fourth driver candidate still needs changes; TASL-7 foreign-busy; pool clean

**for: coordinator**

**Task ID.** No runnable Compute card. `tasks/compute` on `origin/coord/coordinator` still ends at
`compute/20261211-01` (theory diagnostics) and contains **0 `20261212-*` Compute cards**. `compute/20261210-01`
(HPO-REF) and `compute/20261211-01` are closed; `compute/20261210-02` (D.3c engineering smoke) remains
blocked at **authorization** and at a **not-yet-accepted** S2 live driver. The only executable standing
instruction is `cluster/20261126-03` (pool watch); this round also ran the focused S2 tests read-only at
the fourth candidate and re-audited the D.3c prerequisites. I read the inherited takeover
`compute/20261126-00` again: kit c1 is closed on `main` (merged `166db0eb`) and expansion G.1b is closed
(`cbc86fc5`, 460/460 determinism PASS), so **`compute/20261126-04` was not applied** and neither kit c1
nor G.1b was restarted.

**Base SHA.** `origin/main` `33e4625f6af8b04a4745f08508b0440cef783d47` (02:51:13 +0100). Coordinator
queue `origin/coord/coordinator` `8eb48efc0f0024c5d9fd8be5de981bec6038cdc3` (08:25:02 +0100, unchanged
this round). Report parent `origin/coord/compute` `b8f7a5beb43fce2835d1ab32c0133d605b5aa9a9` (report
251, 10:05:43 +0100). `origin/coord/local` is `ccf3b57135c47b3e2f542655a4055dd08169d26d`;
`origin/coord/writer` is `c7b5b90d298aacb8618c27098c7fefdfd0c16aa8`. Fetched at the start of the round
and again before this commit.

**Deliverable branch.** `compute-20261212-round252`, based on `origin/coord/compute` `b8f7a5be`. Its tip
adds this report and `reports/20261212-252-idle-standing-watch/`; `coord/compute` is advanced by
fast-forward only, no history rewritten.

**Next action.** Re-fetch the coordinator queue. A D.3c launch card must not be taken until the smoke
note is **signed**, the S2 driver is **accepted and merged**, and the launch card names a fresh attempt
root and launch commit. Then: confirm the signed note, stage and re-hash the A5 checkpoint/base on
TASL-2, fetch the harness pins by SHA, run host/artifact checks and the label-free preflight, and only
then the eight Fashion-MNIST campaigns (TASL-7 proposer, TASL-2 worker). Until then: pool watch only. Do
not stage protected artifacts, do not start a second A4 run, do not dispatch an unsigned D.3c driver.

## Result (five lines)

- **No Compute card is runnable.** The queue still ends at `compute/20261211-01`; there is no
  `20261212-*` Compute card. D.3c has no signed smoke note, no launch card and no accepted driver;
  Gemma attempt 3 stays queued behind it.
- **The D.3c driver moved but is still not accepted.** Local pushed the fourth candidate
  `f8b091ff7` (10:32); the review branch merged it for re-review at `31040b816` and the fourth
  independent recheck `01c880a0` gives **CHANGES REQUIRED** on `f8b091ff7` (N1 focused evidence not
  semantically validated, N2 prior terminal seal accepts fabricated seals, N3 proposer attestation
  not bound to the live server, N4 prior-seal reads bypass the resolved path guard).
- **My read-only focused run at `f8b091ff7` agrees with the reviewer's test count:** `55 passed,
  1 skipped in 22.05 s`, rc 0 (skip is the macOS `Linux process metadata only` node). The skip set
  shrank by one because the cgroup-reserve test is no longer `/proc`-gated. This is test evidence,
  not a review verdict.
- **The G.5 release-code pin supersession is still unsigned.** `r1/c3/release.py` on `main` is still
  `5b5f6d4f…`; only the draft supersession exists and no signed copy exists on any origin ref. This is
  the last gate before the T0/T1 test-release rows.
- **The pool is clean for Paper B and TASL-7 is still foreign-busy.** Only the foreign `friemer` job
  `760341` runs; `dwong` has no HTCondor job (`760360` finished). TASL-7's card is held by `tianyu`
  `pid 2923526` (12,454 MiB). No Paper B tmux session, process or lease exists anywhere.

## Queue and prerequisite audit (read-only; no run, no lease)

`origin/coord/coordinator:tasks/compute` ends at `20261211-01-theory-diagnostics-run.md`; the count of
`20261212*` cards in that directory is **0**. The cards `local/20261212-01-release-path-supersession`,
`writer/20261212-01-a4-calibration-disclosure` and `writer/20261212-02-test-release-rows-draft` are other
roles' cards; none carries a Compute sub-unit. `compute/20261210-01` (HPO-REF) and
`compute/20261211-01` (theory diagnostics) are closed; C5/C6/C8 were delivered at `compute 227`
(review `a79fabfd`, ACCEPTED WITH MINORS).

The authoritative gap list remains coordinator review `bdcf0de7`
(`docs/r1/reviews/D3C_DRAFTS_CLAUDE_REVIEW_20261212.md`) and cards `compute/20261210-02` /
`local/20261210-05`, updated against the fourth recheck:

| # | Prerequisite | State this round | Owner |
|---|---|---|---|
| 1 | Scope Q1–Q8 and policies `counted_in_w` / `per_call` | **PASS** (PLAN §10 11 Dec (b)/(d) on `main`) | author/coordinator |
| 2 | 29 paper pins + 4 harness pins (`100dd560` / `0af0a49c`) | **PASS** (review `bdcf0de7` §2) | writer/coordinator |
| 3 | Seed-namespace record `ca8bdb13…` | **PASS** | coordinator |
| 4 | Fixed fixture at `0af0a49c`; S3 no-skip receipt on `100dd560` | **PASS at `0af0a49c`**; S3 receipt `982a1779` (binding `fb5cb79e`) still **branch-only** | writer/local |
| 5 | Smoke-authorization draft fixes S1–S8 | **NOT MERGED**; `main` still `approved: false`; Writer revision `d9adc780`; joint re-review deferred | coordinator → writer |
| 6 | Live S2 smoke driver | **NOT ACCEPTED.** Fourth candidate `f8b091ff7`; review branch `01c880a0` = **CHANGES REQUIRED** (N1–N4); no merge to `main` | local |
| 7 | Final fixture receipt on harness `100dd560` | **BRANCH ONLY** `review-20261212-d3c-s3-final-fixture` `fb5cb79e` | local |
| 8 | Pre-declaration fixes P1–P5 | **NOT APPLIED on `main`**; Local R2 re-bind `8a1bf8ce` not merged | local |
| 9 | Author signature on the smoke note | **ABSENT** (no signed `d3c_smoke_<date>.md` on any origin ref) | author |
| 10 | Launch card with fresh attempt root and exact launch commit | **ABSENT** | coordinator |
| 11 | A5 checkpoint/base staged and re-hashed on the smoke host | **NOT STAGED** (Compute action only after signature) | compute |

The smoke spec (`D3C_CODE_DIFF_SIDECAR_SMOKE_SPEC_20261130.md`) binds **TASL-7 RTX 4090 as proposer and
TASL-2 RTX 4090 as worker**, with the A5 sidecar on TASL-2. TASL-2 is idle and fits. TASL-7 is
foreign-busy; the reviewed lease check refuses beside another user's compute process
(R1-CARD-SHARE (5)). That is a capacity observation for the launch card, not a Compute action now.

## D.3c S2 driver — what changed since report 251

- Report 251 covered `ea6332d70`, whose second independent recheck (`5da72fc1`) said CHANGES REQUIRED.
  Since then: `15fbf5f07` (infrastructure STOP, cgroup units, fixture/matched-suite/proposer/prior-attempt
  hardening) → third recheck `996826341` (54 passed, 2 skipped; R1/N9 open) → `f8b091ff7` (exact
  serial matched-suite argv, focused readiness keys, resolved authority paths, real-sidecar digests)
  → review merge `31040b816` → fourth recheck `01c880a0`.
- Fourth recheck verdict for `f8b091ff7`: **CHANGES REQUIRED**. Blocking: N1 focused readiness
  `evidence` values are truthiness-only and not compared with the real-sidecar fixture digests; N2
  prior-attempt seal check accepts a fabricated `SHA256SUMS` with no terminal file; N3 proposer
  attestation is static and not bound to the endpoint listener/PID; N4 prior-seal reads bypass the
  resolved protected-path guard. R1 (matched-suite filters) and prior duplicate-root are **closed**.
- No Local report on `coord/local` covers `f8b091ff7`; the tip is still the 07:03 S3-fixture report.
  No driver report is on `main` or `coord/coordinator`.

## Journal and job IDs

- Round `5f17831629e442e1b96e2b111de6bca5`, phase `work`, **372 records**, status counts
  `submitted` 356 / `present` 10 / `absent` 6, **pending `intent` 0**. No new intent, submission or
  remote ID this round. Last recorded ID: `a4-record-20261212a` (tmux / `ada_server`, terminal).
- `a4-predict-20261211a` and the `a4-predict-20261211b` launch record | tmux / `ada_server` |
  terminal; the only run dir is `a4-predict-20261211a`, whose `DONE` reads `rc=0`; no live session or
  process; **do not resubmit**.
- `a4-record-20261212a` | tmux / `ada_server` | terminal `DONE rc=0`; no live session or process;
  **do not resubmit**.
- **No Paper B HTCondor job.** `condor_q -allusers` has one running job, foreign `760341`
  (`friemer`, 8 CPU / 1 GPU, TOpAS `slot1_3@c03-001-179`); `condor_q -constraint 'Owner=="dwong"'`
  is empty. The Paper A job `760360` seen in report 251 is gone.
- No live Paper B tmux session on deepthought, deepthought2, TASL-2, TASL-7 or Ada; TASL-7's card is
  held by another user's process, left untouched.

## A4 / release path

- A4 is **frozen** under R1-A4-STAGED-FREEZE. The three bound hashes re-hashed from `origin/main` are
  unchanged: record `2a47a64e…`, PRE-SELECT `15c33271…`, host check `5f7a6c75…`.
- `a4-predict-20261211a` and `a4_record_20261212a` are terminal (`DONE rc=0` each). **Do not resubmit.**
  No test/evaluation partition was opened.
- Release-path lineage: implementation `7afb2cfc`, draft rebind `ad960643`, worker R2 review `6c248b6c`;
  coordinator tier-E R2 accepted at 07:00 (binding `bd7c6a32`), draft `coord-20261212-g5-supersession-draft`
  `2ff38b16`, sha256 `6a0a4fb6…`. No signed copy exists on any origin ref; the merge must be **one push**
  (implementation + review-only binding + signed copy + PLAN row). `AUTHOR.md`'s last item is this
  signature.

## Host and pool watch (`cluster/20261126-03`)

Snapshot at `2026-12-12T09:37:29–09:39:12Z`; full captures in the report directory.

| Host | Observation |
|---|---|
| deepthought | Up 115 days; load 1.00 / 0.98 / 1.00; 40 CPUs; 472 GiB RAM available; all four GTX TITAN X at 0 MiB (GPU 3 at 2 %); `/` 124 G free, `/work` 677 G free, `/ceph` 332 T free; no tmux server; no Paper B process. |
| deepthought2 | Load 28.09 / 25.72 / 23.45 (foreign CPU work); 128 CPUs; 880 GiB RAM available; **both L40S idle** (3 MiB each, 0 %); only old `mem_sample_G1_jobA/B` tmux sessions; no Paper B process. |
| TASL-2 | **Idle**: RTX 4090 `353 / 24,564 MiB`, 0 %; load 0.05; 57 GiB RAM available; 318 G free on `/`; no tmux server; no Paper B process. Reached at `dowling@100.120.160.70` (the `portal_zhixu` alias does not resolve from this workstation). |
| TASL-7 | **Foreign-busy**: RTX 4090 `12,512 / 24,564 MiB`, 0 % at capture, held by `tianyu` `pid 2923526` (12,454 MiB). Load 0.01; 54 GiB RAM available; 407 G free; no tmux server; no Paper B process. |
| Ada | 8 × RTX 6000 Ada: GPU 0 `25,176 / 54 %`, GPU 1 `31,376 / 66 %`, GPU 2 `36,608 / 87 %`, **GPU 3 `5 MiB / 0 %`**, GPU 4 `3,487 / 95 %`, GPU 5 `26,058 / 87 %`, **GPU 6 `5 MiB / 0 %`**, **GPU 7 `5 MiB / 0 %`**; foreign `vla-reasoning` apps; load 38.27; 325 GiB RAM available; `/data1` 2.1 T free (69 %), `/` 37 G free (98 %); no Paper B process. |

**Pool (ETP collector, from deepthought), 09:38:33Z.** `condor_q -allusers` holds **one running job**:
foreign `760341` (`friemer`). `condor_q -constraint 'Owner=="dwong"'` is empty. `condor_status -gpu`
shows three unclaimed GPU slots: `deepthought` 2 TITAN X, `deepthought2` 1 L40S, and
`g3607.nemo.privat` 1 L40S; slot states 365 Claimed, 27 Unclaimed, 2 Drained, 1 Owner. **No Paper B
job is queued or running**; no submission, resubmission or request edit was made.

## Tests and review

- **No evidence run and no code change by Compute this round.** The deliverables are a report plus
  read-only captures and the focused driver test.
- Focused S2 driver tests (read-only, detached worktree at `f8b091ff7`, pinned harness `100dd560`,
  fresh `TMPDIR`, `PYTHONDONTWRITEBYTECODE=1`, no host/GPU/lease/note/protected root):
  `55 passed, 1 skipped in 22.05 s`, rc 0. Full log `s2_pytest_f8b091ff7.log`; the skip is
  `test_own_pid_relatives_include_driver_and_parent` (`Linux process metadata only`). This matches
  the fourth reviewer's `55 passed, 1 skipped`.
- No full `r1/tests` suite: Compute changed no code. The matched full-suite comparison remains
  Local's precondition for the smoke, and the fourth recheck explicitly requires it before live launch.
- `git diff --check` on the report branch passes; `reports/SHA256SUMS-252` verifies with
  `shasum -a 256 -c` (run from `reports/`).
- Recorded verdicts are unchanged: coordinator review `bdcf0de7` = **CHANGES REQUIRED** on the smoke
  draft / pre-declaration accepted as a draft with fixes P1–P5; S2 fourth recheck `01c880a0` =
  **CHANGES REQUIRED** on `f8b091ff7`. The release-path R2 worker review `6c248b6c` accepts
  `7afb2cfc`; the tier-E R2 review is recorded ACCEPTED WITH MINORS in STATE 07:00 (binding `bd7c6a32`),
  while the earlier tier-E verdict at `d20e7f50` (`0e4d48cc`) remains **CHANGES REQUIRED** for the
  historical record.

## What happens next

1. **Coordinator:** present the G.5 supersession signature; keep the D.3c joint re-review open until
   Local's driver clears the fourth-recheck N1–N4 and the matched full suite; do not issue a launch
   card before the signed smoke note.
2. **Local:** fix N1–N4 on the S2 driver, rerun the focused suite, add the requested negatives, and
   run the matched full `r1/tests` comparison with zero new failure IDs; report on `coord/local`.
3. **Author:** sign the G.5 code-pin supersession (last gate before the test-release rows); later sign
   the D.3c smoke note after the re-review.
4. **Compute next round:** re-fetch the coordinator queue. If a D.3c launch card appears, confirm the
   signed note / merged driver / pins first, then stage and re-hash the A5 artifacts on TASL-2, fetch
   the harness pins by SHA, run the host/artifact checks and the label-free preflight, and the eight
   Fashion-MNIST campaigns. Check TASL-7's card then: it is foreign-busy now, so an authorized launch
   would wait for the lease. Do not mistake HTCondor `760341` (foreign) for a Paper B job.

## Decided alone

- Did not restart kit c1 or the expansion G.1b launch: both are closed on `main` (kit c1 `166db0eb`;
  G.1b `cbc86fc5`, 460/460 determinism PASS).
- Ran the focused S2 tests read-only at the new fourth candidate because the prior evidence described
  `ea6332d70`, not `f8b091ff7`; used a fresh detached worktree, pinned harness, no host/GPU/lease/note/
  protected root.
- Did not stage A5 artifacts or the protected launch tree: the smoke note is unsigned.
- Did not submit to any pool slot or NEMO2 L40S: no open Paper B card names them and the D.3c smoke is
  unsigned.
- Did not touch any foreign process or the all-user pool (`760341`, TASL-7's `tianyu` app,
  deepthought2's foreign CPU jobs, Ada's `vla-reasoning` apps); did not record a non-Paper-B job as a
  Paper B job.
- Did not mutate the journal: no pending `intent`, and `submitted` records are terminal in the recorder.
- Used a clean worktree from `origin/coord/compute`, not the assigned `compute` checkout: that checkout
  is on `compute-20261209-round155` at `b787b04b9` (far behind) with modified tracked files and many
  untracked evidence directories, and held no unpushed ready deliverable for this round.
- Reached TASL-2 at `dowling@100.120.160.70` rather than the `portal_zhixu` alias, which does not
  resolve on this workstation.

## Needs

- **Coordinator:** present the G.5 supersession signature; keep the D.3c launch gated on the signed
  note + accepted driver + merged pins; consider a `canon/COMPUTE.md` note that the `portal_zhixu` /
  `experiment_zhixu` aliases do not resolve from this workstation and the Tailscale address / `ada_server`
  alias is used instead.
- **Author:** sign the G.5 code-pin supersession; later sign the D.3c smoke note after re-review.
- **Local:** fix N1–N4 and run the matched full suite; report `f8b091ff7` and its successor on
  `coord/local`.
- **Nobody else now.** No Compute GPU is held.

## Captures

`ada_server.txt`, `deepthought.txt`, `deepthought2.txt`, `host_capture_v2.sh`, `journal.txt`, `pool.txt`,
`queue.txt`, `queue_release_check.txt`, `s2_pytest_f8b091ff7.log`, `tasl2.txt`, `tasl7.txt`. Hashes are
in `reports/SHA256SUMS-252` and verified with `shasum -a 256 -c` from `reports/`.

## Branch and tip

`compute-20261212-round252`, based on `origin/coord/compute` `b8f7a5be`. The report commit tip is
recorded on `coord/compute` after the fast-forward (no history rewritten).
