# Stage record · LeadingOnes B · fit and price-independent prediction storage (v3, 16 Dec 2026)

Stage 20261216-b-leadingones-fit-v3. Paper B only. New version after the legacy case 20261216-dacbench-b-cpu-stage-v1 (digest 26776e82…, design finding BLOCKED for missing launch
details; no review, no run). It supersedes case 20261216-b-leadingones-fit-v1 (digest 35f0a488…, manifest c03aa758…, ruling REVISE; that manifest is retired and was never run). Reason: three gaps listed by Science, answered in section 1a.
Nothing here re-opens that case, the gate, C1, D.3 or Paper C. Execution terms assembled by the Coordinator; the scientific text is the pinned draft of 0cdeba2d, unchanged.

## 1. Operation requested (exactly this)

One attempt, one serial CPU lane on deepthought2: `operator_fit.py.txt` (sha256 in the manifest) calls `write_predictions` at source commit 1f905999d76082e8bb3665b0b5aabed4e1c0f066.
It draws 2,621,440 fit-split offers, makes 32 ridge refits and stores raw and final price-independent forecasts for both radii on 96 evaluation cells per refit (3,072 rows). Then publish `screen.jsonl`, `prediction-receipt.json`, `SHA256SUMS` and
`attempt-01.terminal.json` with their digests in one prediction-only commit on research main.
Not requested: the 49,152 replay offers, validation gains or maps, price tags, labels, scoring, any release or protected read. Scoring needs its own clearance after the prediction commit is verified.

## 1a. Changes against v1, one per Science point

**Point 1, exposure.** The pinned definitions file has SHA-256 312625b3559fb3f7925817a26437ef09195f2a57b25c0225a597b2da4406d234, recomputed from research main; it is the digest named in the draft.
The five deselected tests ran later in the matched full suites. They are, in `r1/tests/test_dacbench_kernels.py`: `test_paper_c_onemax_reversal_fixture_and_regret` (n = 10), `test_paper_c_strict_reversal_levels_and_ties` (n = 8, 20),
`test_paper_c_low_opportunity_control_has_no_strict_conflicts` (n = 50; its 16 is a radius), `test_paper_c_action_radii_order_and_budget_adapter` (n = 6, 10) and `test_modified_toysgd_held_out_horizon_rates_and_curvature` (quadratic recursion, no bit string).
All 32 tests of both candidate files and the 9 independent tests were rerun under `lengthguard.py.txt`, which records each length reaching the kernels, the fit features, the initializer or the scorer and aborts before any computation at 16 or 32.
Result: 41 passed, lengths seen 1–8, 10, 20, 50, no hit; a deliberate call at length 16 was stopped. A text search of the candidate, kernel, review, definition, draft and report branches finds 16/32 only in the grid declaration and the draft's roster table.
So no recorded B validation cell, gain or tag was computed by the project's code. This is a statement about recorded code and reports; the closed form is public, and nobody is asked to certify private arithmetic.

**Point 2, completion.** The operator now checks every child before it writes DONE: refits 0–31 in order, all 2,621,440 offers in exact refit/cell/root order with legal radius and gain range, the training digest of each refit recomputed, finite coefficients, rank 18 before and 20 after,
all 3,072 forecast rows recomputed from the stored fit and compared byte for byte, the exact output field set, finite raw values and 12-decimal final values inside [0, n − i], no missing or extra row. Then SHA256SUMS is written, files become 0400 and the directory 0500, modes and digests
are re-read, and only then the terminal record says DONE. Any failure records FAILED with the partial files locked. `operator_test.py.txt` ran it end to end on development lengths only (evaluation grid replaced, engineering seeds): the good run passes; a second start, wrong digest,
visible GPU, wrong admission sum, non-quota view and wrong coverage are refused; nine altered copies (dropped, extra, swapped, changed or extended forecast rows, changed or shortened training, wrong rank, changed coefficient) are all caught.

**Point 3, resources.** The earlier checkout job `pbc-20261216-03-dacbench-b-env` ended by itself at 03:28:40Z and the packet job at 03:24:06Z (STATUS DONE). Checked on the host at 03:51Z: no project tmux session and no such process. The journal has no entry in status intent. Formal fit attempts before v2 ran: 0 (see 1b for the v2 attempt).
Charges: CPU only; no GPU, model call or money. Remaining allowance of this stage: 1 attempt, 0 retries. No other project job holds a write reservation there; 1 GiB stays reserved for unrelated report writes.
Admission is live and quota-aware: free space is read on `/work/dwong`, whose quota is 200 GiB (total reported 214,748,364,800 B; a larger total is refused as the wrong view), and at least 7 GiB must be free (measured 37,167,824,896 B). The terminal record stores CPU seconds, peak RSS, bytes written and free space before and after.

## 1b. Attempt under v2, cause and the single change in v3

**What happened.** v2 (ACCEPT, digest 697749cb…, manifest 6ee1dc79…) was started once on 16 December, 04:00:09Z, and refused after 10 s with `runtime drift` (rc 1). `write_predictions` stops at that check before it creates its output directory. The terminal record says FAILED,
no files, 0 bytes, 0.93 CPU seconds. No offer was drawn, no fit made, no forecast written or seen. That attempt is spent and is not reused. Its directory, clone and logs stay untouched (report: `coord/compute` `reports/20261216-07-leadingones-fit-stop.md`).

**Cause.** The environment had not changed. NumPy and SciPy each bring one OpenBLAS. `threadpool_info` lists the two in an order that differs between processes, and the pinned source compares the list in order. Measured on the host with the same interpreter and checkout:
16 fresh processes gave each order 8 times; all fields and both library digests were equal in all 16, and the order was stable inside each process. The fixed order in the v2 manifest would have refused about every second start. This was an omission in the Coordinator's binding, not a scientific change.

**Change.** Source commit, interpreter, libraries, seeds, grids, counts, checks, sealing, allowance and scientific terms are the same. Only the operator's admission differs. Before anything is created it now requires equality of every runtime field and of both library entries (name, version, binary digest),
ignoring only their order; a repeated identical reading in the same process; and the approved seed ledger. It then passes that verified reading to `write_predictions`, whose own checks remain active. The receipt therefore records the order actually seen. A mismatch now refuses before the attempt directory exists.

**Evidence.** `operator_test.py.txt` on development lengths: reversed library order completes; a changed library digest, a missing library, a changed field and a changed seed ledger refuse with nothing created; all v2 checks and nine altered copies behave as before.
On the host the v3 operator ran 20 times with `PAPERB_ADMISSION_ONLY=1`, which returns after admission: 20 of 20 admitted, nothing created, no fit. The output directory for the v3 manifest does not exist. The formal run must not set that variable.

**Accounting.** Attempts started so far: 1 (v2, refused before computation). This record asks for one new attempt under a new manifest, zero retries. Charges so far: under one CPU second for the attempt; admission readings are CPU only. Free space at 04:00Z: 37,164,679,168 B.

## 2. Scientific terms (from the pinned draft and definitions v1.1; no change)

- Question: at which prices does seeing the offered radius before paying improve a one-step execute/skip decision? Control for Paper B question 2; one-step screening only, no terminal-gain claim.
- Population: evaluation lengths 16 and 32, lists (1,3) and (2,7), every score below n. Fit lengths 10, 20, 50 with lists (1,4), (1,8). The arms share one fit; the context arm averages the two clipped forecasts.
- Primary, at the exact mean price on strict straddles: 95% intervals over 32 whole refits (10,000 resamples) for context − informed squared error and informed − context net payoff. Both lower endpoints must be positive. An upper endpoint at or below
  zero contradicts that component; otherwise inconclusive. Both verdicts are always reported. An empty configuration makes the test unavailable. Other prices are diagnostic.
- Failures: never replace, impute or retry a scientific result. Adverse results, ties and empty units are kept.

## 3. The blocking points of the earlier finding, one by one

| Missing then | Now |
|---|---|
| Exact launch commit, driver and test digests | source 1f905999; 11 source files bound by SHA-256 in `manifest.json`; the operator rechecks HEAD, clean tree and all bytes |
| Signed manifest and commands | `manifest.json`, sha256 70a1c23886e43001c2cf972d494655fa1dfff479e2ef5904ab7d2696a6943839; section 4. Your ACCEPT on this digest is the approval; the Coordinator then records it as a PLAN §10 row before dispatch |
| Solver build, runtime | CPython 3.14.5, NumPy 2.5.5, SciPy 1.18.1 (DGELSD), two OpenBLAS binaries and LAPACK bound by digest, one live thread. The code refuses any drift |
| Seed ledger and collisions | 8,021,776 seeds, sha256 530546d9…, 110 reserved ranges, 0 collisions, no narrowing; reproduced on Mac and Linux. Extra published metadata listed by Compute, checked by the Coordinator: the E2 fork manifest has a largest integer of 4,293,729,839 and the D.3c namespace file 20,261,123, both below the smallest stage seed 98,293,473,189; the integer seed blocks declared in `screen_seeds.py` are far below that bound too; `training-seeds-v3.txt` holds 32 SHA-256 identifiers, no integer seed |
| Host identity, seal path | deepthought2, host digest 56a5efe2…; `/work/dwong/paperb/dacbench_b_cpu_v1/<manifest sha256>/attempt-01`, created exclusively, mode 0700, files 0400 after the run |
| Resource estimates, allowance | planned 15 CPU min, 2 GiB RAM, 1 GiB writes; 1 attempt, 0 automatic retries, 0 GPU, 0 model calls. Free space is bound by a 200 GB quota (about 35 GiB free), not by the 631 GB volume; required 7 GiB |
| Exhaustive step injection and bounded-draw sampler qualification at lengths 6 and 8 | done in the candidate tests and again in an independent test written from scratch (Local, e38639de: 9 passed); covers both objectives, all strings, all masks, every bounded draw |
| Independent engineering check | Local ACCEPT (20261216-02): attempts to break fit, CLI and attempt boundaries failed; matched full suite 326 = 326 failing ids, zero new |

Disclosures: engineering checks used only development lengths. The engineering `qualify` digest differs between Mac and Linux (d1528794… and 09f1d216…) because the solver builds differ in the last digits; only the Linux build is bound.
Augmented condition number 1,217.24, rank 18 before and 20 after the ridge, as expected from the known cubic dependence. No formal fit has been computed; the v2 start refused at admission (1b).

## 4. Commands

Fresh full clone on local disk, detached at the source commit, clean. All four thread variables = 1, `CUDA_VISIBLE_DEVICES` empty. Files copied from the reviewed commit to a directory outside the checkout.

    cd <checkout>
    /work/dwong/paperb/dacbench_b_cpu_v1/venv-20261216-03/bin/python -B <dir>/operator_fit.py.txt <dir>/manifest.json 70a1c23886e43001c2cf972d494655fa1dfff479e2ef5904ab7d2696a6943839

Before: journal intent, no other job using the path, free-space check. After: compare the published bytes with the terminal receipt. Any refusal, drift, partial directory or infrastructure loss = STOP, keep everything, report; the directory named by the digest makes a second start impossible.
Notification at 60 CPU minutes; no wall-clock limit decides an outcome (R1-NO-TIMEOUT).

## 5. Custody and order

`training.jsonl` and `fits.jsonl` stay sealed on the host; only digests are published. Nobody computes a validation gain, map or tag before the prediction commit is on main and verified by the Coordinator.
Scoring code may be written meanwhile on synthetic fixtures and development lengths only.

## 6. Asked of Science

One decision on this exact operation and digest. Section 1b is the only change against the accepted v2; source commit, runtime contents, seeds and scientific terms are those already assessed. The scoring supplement will follow the list in the v1 ruling.
