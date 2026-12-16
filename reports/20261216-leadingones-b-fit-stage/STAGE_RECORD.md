# Stage record · LeadingOnes B · fit and price-independent prediction storage (v1, 16 Dec 2026)

Stage 20261216-b-leadingones-fit-v1. Paper B only. New version after the legacy case 20261216-dacbench-b-cpu-stage-v1 (digest 26776e82…, design finding BLOCKED for missing launch
details; no review, no run). Nothing here re-opens that case, the gate, C1, D.3 or Paper C. Execution terms assembled by the Coordinator; the scientific text is the pinned draft of 0cdeba2d, unchanged.

## 1. Operation requested (exactly this)

One attempt, one serial CPU lane on deepthought2: `operator_fit.py.txt` (sha256 in the manifest) calls `write_predictions` at source commit 1f905999d76082e8bb3665b0b5aabed4e1c0f066.
It draws 2,621,440 fit-split offers, makes 32 ridge refits and stores raw and final price-independent forecasts for both radii on 96 evaluation cells per refit (3,072 rows). Then publish `screen.jsonl`, `prediction-receipt.json` and
`attempt-01.terminal.json` with their digests in one prediction-only commit on research main.
Not requested: the 49,152 replay offers, validation gains or maps, price tags, labels, scoring, any release or protected read. Scoring needs its own clearance after the prediction commit is verified.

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
| Signed manifest and commands | `manifest.json`, sha256 c03aa758869fab8d0407fa8b08f23e10586d3e0810eca3a569b9cf375a0b0218; section 4. Your ACCEPT on this digest is the approval; the Coordinator then records it as a PLAN §10 row before dispatch |
| Solver build, runtime | CPython 3.14.5, NumPy 2.5.5, SciPy 1.18.1 (DGELSD), two OpenBLAS binaries and LAPACK bound by digest, one live thread. The code refuses any drift |
| Seed ledger and collisions | 8,021,776 seeds, sha256 530546d9…, 110 reserved ranges, 0 collisions, no narrowing; reproduced on Mac and Linux. Extra published metadata listed by Compute, checked by the Coordinator: the E2 fork manifest has a largest integer of 4,293,729,839 and the D.3c namespace file 20,261,123, both below the smallest stage seed 98,293,473,189; the integer seed blocks declared in `screen_seeds.py` are far below that bound too; `training-seeds-v3.txt` holds 32 SHA-256 identifiers, no integer seed |
| Host identity, seal path | deepthought2, host digest 56a5efe2…; `/work/dwong/paperb/dacbench_b_cpu_v1/<manifest sha256>/attempt-01`, created exclusively, mode 0700, files 0400 after the run |
| Resource estimates, allowance | planned 15 CPU min, 2 GiB RAM, 1 GiB writes; 1 attempt, 0 automatic retries, 0 GPU, 0 model calls. Free space is bound by a 200 GB quota (about 35 GiB free), not by the 631 GB volume; required 1 GiB outstanding + 1 GiB peak + 5 GiB |
| Exhaustive step injection and bounded-draw sampler qualification at lengths 6 and 8 | done in the candidate tests and again in an independent test written from scratch (Local, e38639de: 9 passed); covers both objectives, all strings, all masks, every bounded draw |
| Independent engineering check | Local ACCEPT (20261216-02): attempts to break fit, CLI and attempt boundaries failed; matched full suite 326 = 326 failing ids, zero new |

Disclosures: engineering checks used only development lengths. The engineering `qualify` digest differs between Mac and Linux (d1528794… and 09f1d216…) because the solver builds differ in the last digits; only the Linux build is bound.
Augmented condition number 1,217.24, rank 18 before and 20 after the ridge, as expected from the known cubic dependence. The tests and the operator were exercised with stubs only; the formal fit has never been run.

## 4. Commands

Fresh full clone on local disk, detached at the source commit, clean. All four thread variables = 1, `CUDA_VISIBLE_DEVICES` empty. Files copied from the reviewed commit to a directory outside the checkout.

    cd <checkout>
    /work/dwong/paperb/dacbench_b_cpu_v1/venv-20261216-03/bin/python -B <dir>/operator_fit.py.txt <dir>/manifest.json c03aa758869fab8d0407fa8b08f23e10586d3e0810eca3a569b9cf375a0b0218

Before: journal intent, no other job using the path, free-space check. After: compare the published bytes with the terminal receipt. Any refusal, drift, partial directory or infrastructure loss = STOP, keep everything, report; the directory named by the digest makes a second start impossible.
Notification at 60 CPU minutes; no wall-clock limit decides an outcome (R1-NO-TIMEOUT).

## 5. Custody and order

`training.jsonl` and `fits.jsonl` stay sealed on the host; only digests are published. Nobody computes a validation gain, map or tag before the prediction commit is on main and verified by the Coordinator.
Scoring code may be written meanwhile on synthetic fixtures and development lengths only.

## 6. Asked of Science

One decision on this exact operation and digest. Please also list, in the handoff, everything the scoring supplement must contain, so that it can be prepared in one pass.
