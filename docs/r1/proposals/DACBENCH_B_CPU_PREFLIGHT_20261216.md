# LeadingOnes B · engineering handoff for the next stage review

**16 December 2026 · BLOCKED for execution.** The fitting code is a candidate for technical
review. No stage approval, formal fit, validation map, resource reservation or external job
exists in this handoff. Keep the owner pause, all completed reads, the original contrast families
and D.3c STOPs intact. This optional control must not delay the primary edit intervention.

## Scope of the next decision

Reuse the [original B design](https://github.com/dowlingwong/Agent_paper_B/blob/0cdeba2ddd1626a6036d22f1b8d3a2551674bb0c/docs/r1/proposals/DACBENCH_B_CPU_STAGE_20261216.md)
and [definitions v1.1](DACBENCH_DEFINITIONS_20261215.md). Preserve legacy B case
`20261216-dacbench-b-cpu-stage-v1`, digest
`26776e82479956535389437e4868574e9e07988da881ebd3558de3357af6b304`.
The original finding accepted the comparison and blocked the missing implementation and launch
details. Under [the current authority](../../../canon/SCIENTIFIC_AUTHORITY.md) use a new B-only
stage ID after reconciliation. Send one complete packet to Science. Keep C independent.

Request only fit and price-independent prediction storage in one serial CPU attempt, subject to
the outstanding items below. Use 32 refits and 2,621,440 training offers. Predict both radii on
96 cells for each refit. Keep the 49,152 replay offers, all price tags, exact evaluation gains,
labels and scoring outside this operation. Preserve the joint criterion on the exact mean-price
straddles and both individual verdicts from the draft. The control measures one-step screening.
It cannot support a claim about terminal gain.

## Candidate and engineering checks

The [candidate source](https://github.com/dowlingwong/Agent_paper_B/commit/1f905999d76082e8bb3665b0b5aabed4e1c0f066)
is `1f905999d76082e8bb3665b0b5aabed4e1c0f066`, based on
`b517f2e666394d55ff7b0940445fb0029d7eae2f`. Preserve the exact source on the task branch.
Local owns the final matched tests, independent check of the actual step and technical handoff.
Rebind any changed source before the scientific decision.

| File | SHA-256 |
|---|---|
| r1/c3/dacbench.py | `1db6619f706601057430551d94af7626669d1c526867b42e50ba61d596bedbb0` |
| r1/c3/dacbench_screen.py | `07e8207b67bddb9f06c309de112252223e8a3d867d4727c4757e031bacbe5270` |
| r1/tests/test_dacbench_screen.py | `d49385dc05e302361c4b713aa97384849727c581a350ce26ed2558272c70db8d` |
| r1/tests/test_dacbench_kernels.py | `517f9eaa83d29588d128e55ac16c56c5b8492590d0ddd11dae54f3d486b9e343` |

Run these checks at the candidate commit with CPython 3.14.5, NumPy 2.5.5, SciPy 1.18.1,
threadpoolctl 3.8.0 and pytest 9.2.0. Use the same environment for the checks and eventual fit.

```sh
export VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
python -B -m pytest -p no:cacheprovider -q -o addopts="" r1/tests/test_dacbench_screen.py r1/tests/test_dacbench_kernels.py -k 'not held_out and not paper_c'
python -B -m r1.c3.dacbench_screen qualify
python -B -m r1.c3.dacbench_screen ledger
```

27 targeted tests passed on the Mac. Five unrelated or held-out tests were excluded. For lengths
6 and 8 the tests enumerate every bit string and every nonempty mask for both objectives, inject
the mask into the same step used for sampling and enumerate the bounded Fisher–Yates draws for
every radius. They check retained strings, conditional initialization, absorption, ties,
exhaustion, list order, replay and the prediction interface. The independent generation of
development draws and the ridge comparison are engineering checks only.

The development probe used 1,280 engineering offers. DGELSD used binary64, relative cutoff
`1e-14` and ridge `1e-6` on nonconstant terms. The observed ranks were 18 before and 20 after
augmentation. Record infinite condition for the first and about 1,217.24 for the second.
The Mac SciPy LAPACK extension SHA-256 was
`3f6c1bbd2aeae44da6b381cc382b4fc123d14db5d7694ec538a57b7514ae8eac`.
Thread limits were set. The Mac Accelerate backend did not expose a live thread count.
Use the actual Linux build and measured thread count for a launch pin.

The deterministic seed ledger is the concatenation of unsigned big-endian 64-bit words emitted
by `allocation()` before sorting. CPython Random receives the full 63-bit nonnegative integer.
Order is fit then evaluation, repeat, cell, root, suffix/offer/mask, then interval by step.
8,021,776 unique seeds, SHA-256
`530546d9c8a1838d17a18b98dc0c5b131e1d48aea52cc55e0a66e9b7df3676b0`.
No collision in 110 checked envelopes covering the published B and C registry, extension, claims,
D.3 assignments, reserved ranges and D.3c. The minimum was 98,293,473,189. Compute must reconcile
any additional protected assignment metadata before use. Never inspect a protected payload for
this check or narrow a seed.

## Remaining operator evidence

1. **Compute** verifies the proposed deepthought2 host, CPython build, BLAS, one serial CPU lane,
   no GPU or model calls, current assignments, storage reservations, remaining allowance, job
   IDs and attempts. The proposed private path is
   `/work/dwong/paperb/dacbench_b_cpu_v1/<manifest-sha256>/attempt-01/`.
   Resolve it from the approved manifest digest. Do not write to the Mac or Git for a formal run.
   Use the same environment and the command below with the reconciled byte count. The check
   writes no attempt and prints unsigned metadata. A missing count or unsupported host stops it.

   ```sh
   python -B -m r1.c3.dacbench_screen host --outstanding-bytes "${OUTSTANDING_BYTES:?}"
   ```

   On the Mac the metadata check used 9.68 CPU seconds. An engineering sample of 5,120 offers
   used 0.247 CPU seconds including serialization and fitting. Linear scaling gives roughly 126 CPU
   seconds and 49 MiB of training records. Peak process RSS observed across checks was 366 MiB.
   For planning allow 15 CPU minutes, 2 GiB RAM and 1 GiB peak writes for fitting and checks.
   These are estimates, not authorized caps. Require the peak plus outstanding writes and
   5 GiB free. Recost on the target if the environment changes.

2. **Local and Coordinator** reconcile the candidate, matched tests, independent review, actual
   host packet, exact operator invocation and seal path. Attach the signed manifest and PLAN
   record when applicable. The fit interface is
   `write_predictions(directory, approved_runtime=packet["qualification"]["runtime"], approved_ledger=packet["ledger"])`
   under the existing authorized operator. It checks drift and creates the attempt exclusively.
   It has no authority to verify a signature, release data or start itself. The command-line
   interface exposes only engineering checks. Do not use the function as a launch shortcut.
3. **Science** reviews the exact complete stage and remaining allowance before any formal fit.
   Preserve failed attempts. After authorized fitting, seal all private records, publish only
   permitted prediction bytes and their digest, then verify chronology. Require the reviewed
   supplement, explicit scoring clearance and descendant-commit byte checks before any validation
   calculation. Keep one-use releases and the subsequent result verdict separate.
