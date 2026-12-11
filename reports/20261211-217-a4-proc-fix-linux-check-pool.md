# Compute 20261211-217 — A4 `tr` fix accepted conditionally; independent Linux check passes 94/94; A4 still waits on merge; D.3c blocked; NEMO2 H200s re-advertised but not startable

**for: coordinator**

**Task ID.** `compute/20261210-01` — A4 values-free Ada steps
(`build-inputs` → `measure` → `admit` → `preflight` → train/dev dry-run);
`compute/20261210-02` — D.3c engineering smoke. Also the inherited recurring
`cluster/20261126-03` pool watch. This is a round-close and a read-only
cross-host verification, not a new attempt and not a scientific result.

**Cutoff.** Final fetch and live checks at `2026-12-11T11:28Z`.

**Base.** `origin/main`
`673d5ff6317fa18571ceb20ade4dfe83d49727b6`; coordinator queue
`dc34bf20b7cb397ebc240fcbf8609a27cec741e3` ("A4 proc fix recheck routed",
12:25:40 +0100); report parent `origin/coord/compute`
`6f7d76678bd6b25b3451a708b70280932c2112d5` (report 216).

**Deliverable branch.** `compute-20261211-round217`, based on
`origin/coord/compute` @ `6f7d76678`. Its tip is the commit adding this report,
its captures and `reports/SHA256SUMS-217`; the full tip is stated in the round
delivery line. `coord/compute` is advanced by fast-forward; no history is
rewritten.

## Result (six lines)

- **The A4 `/proc` reader fix is delivered and independently reviewed.** Local
  branch `local-20261211-a4-proc-read` is at
  `faaf7cc4da6b86451a91990bc2e87c572451a408`; independent review branch
  `review-20261211-a4-proc-read` at `ecf829ccf` gives **FINAL VERDICT: ACCEPTED
  CONDITIONAL ON MATCHED FULL SUITE**. The four faulty
  `tr … /proc/<pid>/{cmdline,environ}` file-operand calls are replaced by a
  direct Python byte reader; the review found no blocking, major or minor
  finding.
- **Compute ran an independent cross-host check on Linux.** From a fresh
  detached checkout of `faaf7cc4d` on deepthought, the focused A4 suite passed
  **94/94 in 77.58 s** (first run 94/94 in 75.70 s), including the live
  `/proc` test that the macOS review skips. The candidate file hashes match the
  review exactly: `a4_run.py 1c7542d6…`, `test_c3_a4_run.py 1d48e41b…`.
- **`main` has not moved; the fix is not yet published.** `main` remains
  `673d5ff63` and `r1/c3/a4_run.py` there is still the faulty `2c3d7c1c…`.
  The coordinator has routed its recheck (`dc34bf20`), and Local's matched full
  `r1/tests` suite is **running elsewhere** (PID `64294`, cwd
  `/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/a4-proc-read-20261211`).
  Compute did not duplicate that suite.
- **A4 stays blocked until the merge.** No `measure`, `admit`, `preflight` or
  train/dev dry-run was attempted. The next Compute action is attempt `i` from
  a fresh full detached checkout of the coordinator-reviewed execution commit,
  after `main` contains the fix and the reviewer clears the full-suite
  condition.
- **D.3c remains blocked at its named prerequisites.** C4 and the fixed fixture
  are accepted but unmerged; C5–C9, the sidecar adapter/head/calibration
  digests, the seed-namespace check, filled pre-declaration pins/signature, the
  smoke-spec approval and a separate engineering authorization are still
  absent. Compute's C5/C6/C8 cannot start.
- **Pool watch: NEMO2 H200s are re-advertised but not startable.** `g4402`
  advertises four H200s (`GPUs_DeviceName = "NVIDIA H200"`); its parent
  `slot1` is Unclaimed/Idle but `Start=false`, and the two child slots are
  Claimed/Retiring. `g4401`'s H200 slot is Drained/Retiring. deepthought2's
  L40S and deepthought's TITAN X slots remain Owner. `condor_q -submitter
  dwong` is 0 jobs. No batch GPU can be used for a new run yet.

## Independent Linux check of `faaf7cc4d`

| Item | Value |
|---|---|
| Host / account | deepthought (`deepthought.etp.kit.edu`) / `dwong` |
| Checkout | `/work/dwong/a4_proc_verify_20261211`, `HEAD faaf7cc4da6b86451a91990bc2e87c572451a408`, clean detached |
| Command | `AR_HARNESS_ROOT=<checkout> python3 -m pytest -q -p no:cacheprovider r1/tests/test_c3_a4_run.py` |
| Result | **94 passed in 77.58 s** (repeat run; first run 94 passed in 75.70 s) |
| Differing file hashes | none; both match the review: `a4_run.py 1c7542d6…`, test `1d48e41b…` |
| GPU / labels / evidence | none; no GPU, no label, test/evaluation value, network service or sealed path was read |
| Capture | `reports/20261211-217-verify/linux-focused-test.txt` |

This is independent corroboration only. It does not replace the matched
base-vs-tip `r1/tests` run that the review still requires; Local's job
`64294` is that run and was left alone.

## Queue at the cutoff

| Card | State | Exact blocker and owner |
|---|---|---|
| `compute/20261210-01` — A4 values-free Ada steps | **BLOCKED (P0)** | Step (1) `build-inputs` PASS (report 215, manifest `ab6d8239…`). Step (2) `measure` needs the reviewed `/proc` reader published on `main`; the candidate `faaf7cc4d` is accepted conditional on Local's matched full suite. Owner: Local suite → coordinator recheck/merge → Compute attempt `i`. |
| `compute/20261210-02` — D.3c engineering smoke | **PENDING / BLOCKED (P1)** | C4 (`6210b29a2`, review `bb349135f`) and the fixed fixture (`b8081b6a4`, review `2fc387b066`) are accepted but not ancestors of `main`; C5–C9, sidecar digests, seed-namespace check, filled pre-declaration, smoke-spec approval and engineering authorization absent. Owners: Coordinator (merge), Local/Design (units/pins), Compute after the interfaces. |
| `cluster/20261126-03` — pool watch | **REPORTED** | H200s are advertised again on `g4401`/`g4402`, but all H200 slots are Drained/Retiring or `Start=false`; no usable batch GPU. Nothing was submitted or changed. |
| HPO-REF, theory diagnostics, inherited kit c1/G.1b/REL-T1-G1B/survey/houseprice/screening | **CLOSED** | Final records published; no rerun. |

## Jobs and recorded IDs

**Nothing is live for Paper B.** Read-only checks were made at
`2026-12-11T11:19–11:27Z`; captures are in
`reports/20261211-217-verify/host-state.txt`.

| Host | State at the cutoff |
|---|---|
| Ada `ucrtasl` | `hfup`, `perm`, `perm2` tmux sessions only; no A4/HPO/theory/Paper B process. All eight RTX 6000 Ada cards carry foreign memory; load average 40.36. |
| deepthought | no Paper B tmux session; only the verification pytest during the capture (now complete); load 2.45. |
| deepthought2 | old `mem_sample_G1_jobA/jobB` sessions; no Paper B process; L40S cards carry foreign memory (0.87/36.5 GiB, one 99 %). |
| TASL-2 | no tmux; GPU 353 MiB used, 0 %; load 0.11. |
| TASL-7 | no tmux; GPU 48 MiB used, 0 %; load 0.00. |
| HTCondor | `condor_q -submitter dwong` = **0 jobs**; one other user's job running in the pool. |

No `intent` or `submitted` event was written this round because nothing was
submitted. Recorded IDs the next round must **not** rerun or treat as live:
`a4-build-inputs-20261211c`–`f`, `a4-preflight-20261211g`/`h`,
`a4-valuesfree-20261211a`/`b`, `hpo-completion2-20261211b`,
`hpo-ref-analyse-20261211a`, `hpo-final-verify-20261211a`,
`theory-diagnostics-20261211a`/`b`. The only live job bearing on A4 is Local's
matched full-suite process `64294`, not a Compute job.

## Tests and review

- **Candidate review:** `docs/r1/reviews/A4_PROC_READER_REVIEW_20261211.md` at
  `ecf829ccf` — **ACCEPTED CONDITIONAL ON MATCHED FULL SUITE**; 93 passed /
  1 skipped on macOS, no blockers/majors/minors; frozen files unchanged;
  `release.py` byte-identical at base and candidate.
- **Compute cross-host focused check:** 94 passed on Linux (capture above).
- **Matched full suite:** running elsewhere as Local job `64294`; not duplicated
  and no verdict claimed here.
- **Review verdict for this report:** not applicable; it is a status, pool-watch
  and independent-verification record, not a new code or evidence unit.
- This branch is docs/evidence only; no code, test, pin, note, signed file,
  label, sealed path, model, lease or host state was changed.

## Required hashes

| Item | SHA-256 / commit |
|---|---|
| Published `main` at the cutoff | `673d5ff6317fa18571ceb20ade4dfe83d49727b6` |
| Coordinator queue at the cutoff | `dc34bf20b7cb397ebc240fcbf8609a27cec741e3` |
| Report parent (`coord/compute` 216) | `6f7d76678bd6b25b3451a708b70280932c2112d5` |
| A4 proc-reader candidate | `faaf7cc4da6b86451a91990bc2e87c572451a408` |
| Candidate tree | `51390821a53211404fcff6e8aabff7cda7fc55cf` |
| Independent review | `ecf829ccfac38147a6ec679d5a3190391e14a827` |
| `r1/c3/a4_run.py` at candidate | `1c7542d64bd38c04b20dd36a166375d55fce02cfb0c0c019ac11930e753e49a0` |
| `r1/tests/test_c3_a4_run.py` at candidate | `1d48e41bd0d979cc46a76f497908c413a94076a048043a00e3e254e14707acd9` |
| `r1/c3/a4_run.py` on `main` (still faulty) | `2c3d7c1c4869b94c7aab3e7a2f03854e122f1cd0d0468394307ca278d3ed8056` |
| `r1/c3/release.py` at base and candidate | `5b5f6d4f397765bfc997c3ef39ef2b56c698f5e5130acf7d413968cc0672b993` |
| A4 attempt `f` inputs manifest | `ab6d82394bdc02da2dd0ed9651b82553fdc052fc19ae46cf859fc5a509583b23` |

Capture hashes are in `reports/SHA256SUMS-217`.

## What happens next

1. **Local:** finish the matched base-vs-tip `r1/tests` run (`64294`) at
   `faaf7cc4d` and report zero new failure IDs.
2. **Coordinator:** complete the recheck at `dc34bf20`, merge the fix (and any
   review-only descendant), update the A4 run-note binding, and name the
   reviewed execution commit.
3. **Compute, after the merge:** attempt `i` from a fresh full detached
   checkout of that commit: `measure` → `admit` → post-load `preflight` on one
   leased RTX 6000 Ada. Ada is heavily loaded now, so admission may have to
   wait for a card with free memory ≥ max(34 GiB, peak + 4 GiB); the measurement
   peak from attempt `h` was not produced. The train/dev dry-run still waits for
   the signed `R1-A4-PREDICT-ONLY` note.
4. **D.3c:** coordinator merges C4 and the fixture; Local/Design publish C5–C9,
   the sidecar digests, the seed check, the filled pre-declaration and the
   engineering authorization. Compute then starts C5/C6/C8; do not start the
   smoke before that.
5. **Do not rerun** A4 attempts `c`–`h`, HPO-REF, the HPO completion, theory
   diagnostics, the values-free counts or the screening/houseprice work. No
   test/evaluation value was read.

**Decided alone:** performed only read-only diagnostics and one independent
focused test on a Linux host rather than patching the runner, duplicating
Local's full suite or submitting an attempt that the publication guard would
reject; reported the NEMO2 H200 re-advertisement without submitting a job
because every H200 slot is Drained/Retiring or `Start=false`; wrote only this
close, its captures and checksums.

**Worktree hygiene.** The assigned worker worktree is a preserved Dec-9
checkout; it was not modified, cleaned or reset. This close, its captures and
the remote verification checkout were assembled in the isolated worktree
`/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/deliver217`.
