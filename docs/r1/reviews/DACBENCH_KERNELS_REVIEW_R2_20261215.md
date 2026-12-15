# Independent R2 review — local/20261215-03 DACBench kernels (R1-BC-DACBENCH)

**Task ID.** `local/20261215-03` (runbook §4E order 1).
**Reviewed branch.** `origin/local-20261215-03-dacbench-kernels` at `68942868f60342c8cf7c5485c64031e7eedd6260`
(tree `96e2f4da4a81ccc9690407c337432ee6e62efcc4`).
**Commit chain.** base `origin/main` `2184bb167c768a9cc9df2f49f9a688c1a9b8c6c5` -> R1 tip
`701036981f1f64da58f0c7e0113edf2703d7b573` -> R2 fix `472e6bbcf08c938ed5f7f0f50875be82fb3ec232` ->
final style tip `68942868f60342c8cf7c5485c64031e7eedd6260`.
**Base-to-tip scope.** Only two added files: `r1/c3/dacbench.py` (747 lines) and
`r1/tests/test_dacbench_kernels.py` (396 lines); 1143 insertions, no pinned, production, data, sweep
or launch files changed.
**Prior R1 review.** `origin/review-20261215-03-dacbench-kernels` at
`d5f6f96e178ecee8ec88ee488208b47f2eebf629`, `docs/r1/reviews/DACBENCH_KERNELS_REVIEW_20261215.md`
(sha256 `74234e288edf3dadc84ceaf13fe4837f2a8d8cc27db56c8c95d7bb593b125311`); verdict
ACCEPTED WITH MINORS on `701036981`.
**Verdict.** **ACCEPTED**.

## Findings

No blocking, major or minor finding remains on the R2 tip. All three R1 minors are fixed without
weakening the test lane; R2 changes no mathematics except the default radii fix, and the final tip
only deletes a trailing blank line at EOF.

1. **R1 minor 1 — context-arm exact boundary tie now directly tested (fixed).**
   `test_paper_b_exact_screen_anchor_and_boundary_ties` (`r1/tests/test_dacbench_kernels.py:214-220`)
   calls `paper_b_screen("LO", 50, 4, (1, 8), (1/2, 1/2), (u_1 + u_8) / 2)`, the exact context
   boundary `g = E[u_r]`, and asserts `informed_execute == (False, True)`, `context_execute is False`
   (strict tie skips) and `advantage == (u_8 - u_1) / 4`. Independent probe reproduced the exact
   forecasts `u_1 = 0.03999999999999943`, `u_8 = 0.16904982159375997`, confirmed independent
   `D(g) = E[(u_r - g)_+] - (E[u_r] - g)_+` at prices `0.02, 0.10, 0.20, u_1, u_8, E[u_r]` and
   midpoints, and verified the mean-tie advantage exactly.
2. **R1 minor 2 — held-out ToySGD generality test no longer self-referential (fixed).**
   `test_modified_toysgd_held_out_horizon_rates_and_curvature`
   (`r1/tests/test_dacbench_kernels.py:369-387`) now builds an independent nested-loop recurrence
   over all `3^3 = 27` three-step sequences at `beta = 1/2, curvature = 2, x0 = 3`, compares every
   terminal loss with `enumerate_quadratic`, and derives `expected_first` from the independent table
   before comparing with `optimal_first_rates`. The manual first-update assertions are retained.
   Fixed; independent probe at the final tip matched all 27 terminal losses and the first-rate
   optimum.
3. **R1 minor 3 — `validate_kernel` default radii work for `n < 16` (fixed).**
   `validate_kernel(task, n, radii=None)` now checks `tuple(range(1, n + 1))`
   (`r1/c3/dacbench.py:189-197`) and the docstring states this; the test calls
   `db.validate_kernel(task, 6)` with no radii (`r1/tests/test_dacbench_kernels.py:68-69`).
   Independent probes passed for both tasks at `n = 1, 2, 3, 6, 10` with the default; `n = 20`
   completed in 0.020s (LO) / 0.005s (OM).

### R2 and final-tip diffs inspected

- `git diff 701036981..472e6bbcf` touches exactly `r1/c3/dacbench.py` and
  `r1/tests/test_dacbench_kernels.py` (2 files, 29 insertions, 5 deletions) and consists only of the
  three minor fixes above.
- `git diff 472e6bbcf..68942868f` is exactly one deletion: the trailing blank line at EOF of
  `r1/c3/dacbench.py` (line 748). No test or logic change.
- `git diff --check 2184bb167..68942868f` is clean (exit 0), and
  `git diff --check 472e6bbcf..68942868f` is clean as well.
- Final-tip hashes: `r1/c3/dacbench.py`
  `1db6619f706601057430551d94af7626669d1c526867b42e50ba61d596bedbb0` (at 472e6bbcf it was
  `d7dff26e45eabaea648fc28cb0505ec396de5473949992099f5e0c9bbe841eb1`, differing only by that EOF
  blank line); `r1/tests/test_dacbench_kernels.py`
  `517f9eaa83d29588d128e55ac16c56c5b8492590d0ddd11dae54f3d486b9e343`.

## Tests run and environment

- Detached worktree `.scratch/dacbench-kernels-rereview-20261215` at the final tip
  `68942868f60342c8cf7c5485c64031e7eedd6260` (clean), command:
  `/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/gate-prep-venv/bin/python -m pytest -q -p no:cacheprovider -rfE r1/tests/test_dacbench_kernels.py`
  -> **16 passed in 3.90s** (exit 0). Interpreter Python 3.11.5; pytest 7.4.0; no skips, xfails or
  errors in the `-rfE` report. The same lane at `472e6bbcf` was **16 passed in 3.46s** (exit 0), so
  the style commit changes no test result.
- Reference oracle at the final tip: `python3 -B docs/r1/references/dacbench_oracles.py` -> exit 0
  under Python 3.14.5; stdout sha256
  `61fe2e5bedb54407ca2f9e715ff3690b0c148c5a82777154a52ca5543a1eccda` (identical to the 472 run).
- Reference hashes verified unchanged from R1: `dacbench_oracles.py`
  `0b9fcfcaf02adc9221422b92fa1c6fb9b595c735acfb21e036fd9dc9042d4b15`; `DACBench_study.md`
  `abe220b201d7be952fb5eba5023af08d36d9cd7fc7273566ae9f95c0c4eb3439`; runbook
  `efaed3379efc29b7f010a5649b72e77f460ccd30e5903c4b5bcd404ea7d791d8`.
- Independent probes at the final tip (all passed) compared `transition` with the oracle for every
  `n <= 10`, state and radius; compared every `Q_h^*` and `V_h` entry, optimal sets, regrets and
  strict reversals with the oracle for `n=50, A=(1,2,4,8,16), h=1..40` on both tasks,
  `n=20` full radii `h=10` on both tasks, `n=10` full radii `h=2` on both tasks, and
  `n=8, A=(1,2,3,5,8), h=4` on both tasks; compared `mean_uncapped_mutations` exactly with the
  oracle for LO/OM at `n=2,10,20,50` (greedy and optimal); checked exact initial score laws and
  normalization for `n=1..12` (exhaustive through `n=8`); checked the B screen anchors, boundaries
  and independent `D(g)`; and checked modified ToySGD two-step values against the oracle at
  `beta=1/10, 3/8, 3/5`, the exact `3/8` boundary with opposite sides and tie, the `beta=3/5`
  values `0.034453125` / `0.000703125`, and independent recurrences on additional held-out
  curvatures, rate grids and horizons.

## What was verified on the final tip

- **Scope and delivery.** Branch adds only `r1/c3/dacbench.py` and
  `r1/tests/test_dacbench_kernels.py` over `2184bb167`; no pinned, production, data, sweep or launch
  file changed; no new data or B/C sweep added. Standard-library only, CPU-only, deterministic exact
  `Fraction` arithmetic; `sample_*` helpers have explicit seeds and are documented as
  scoring/fixture-only. Exact APIs (`transition`, `solve`, `paper_b_screen`,
  `expected_retained_increment`, `leadingones_expected_increment`, `onemax_expected_increment`,
  `optimal_radii`, `regret`, `mean_uncapped_mutations`, ToySGD functions) expose no hidden suffix,
  flip mask, candidate or optimal label as controller observation.
- **Shared kernel.** One `transition`/`_transition_items` kernel serves B and C. LO improvement
  probability, conditional jump masses and terminal mass, and the OM hypergeometric masses match
  the runbook, study, oracle and exhaustive `n=6` enumeration; normalization, nonnegativity, monotone
  support and absorbing `n` hold. Zero-based action-index-to-radius mapping (including permuted
  radius order), budget validation, terminal handling and uniform initialization by score are
  correct.
- **Paper B screen.** Strict `u_r > g` execution with ties skipped in both arms; `D(g)` agrees with
  the independent formula and anchors `D(0.02)=0`, `D(0.10)≈0.030`, `D(0.20)=0`, informed ties at
  `u_1`/`u_8`, and context exact mean tie skips with advantage `(u_8 - u_1) / 4`.
- **Paper C DP.** `V_0(i)=i`, exact `Q_h^*`/`V_h`, complete maximizer sets with ties, strict
  disjoint-maximizer reversals, regret `V_h - Q_h^*` and values match the oracle:
  `OM n=10, i=4, h=2`: myopic `(10,)`, optimal `(8,)`, `Q(8)=488/75`, `Q(10)=32/5`, gap/regret
  `8/75`, strict reversal `(4,)`; matched `LO n=10` has none. `OM n=20` full radii `h=10` strict
  reversals `(8,9,10,11)`; `LO n=20` none. `n=50, A=(1,2,4,8,16)` has no strict conflicts on either
  task at `h=2,3,5,10,20,40`; tie sets are complete and non-empty.
- **Modified ToySGD.** True initial gradient, `v_{t+1}=beta v_t + alpha_t c x_t`,
  `x_{t+1}=x_t-v_{t+1}`, raw terminal loss `c x_h^2/2`; manual first updates, all four two-step
  sequences against `x_2=(1-a1)(1-a2)-beta a1`, exact boundary `beta=3/8` tie and opposite sides,
  and `beta=3/5` values agree with the study and oracle.

## Writer/20261215-02 coordination

Writer/20261215-02 definitions are now delivered (they were not present at R1):
`docs/r1/proposals/DACBENCH_DEFINITIONS_20261215.md` on
`origin/writer-20261215-02-dacbench-definitions` at
`402230fe30e96bb38d801d1d6a216e38e4f4738a` (sha256
`63eaf01f33c75cc4983bed77438e3fe278a0bb870103318cfd4e668e5261586e`), with handoff report
`reports/20261215-02-dacbench-definitions.md` on `origin/coord/writer` at
`261a354d89cb08477bc8499e839751037daae521` (sha256
`22b5582ca6044e1f9ec3c674eb3cdcb1b390bea556dd1502035173abaaf3888e`). The report itself records
that Local's corrected kernel matched the checked definitions with no conflict.

Independent comparison of the design note against runbook §4E, the study, the oracle and the
reviewed tip found **no definition conflict**: shared LO/OM state, transition and initial laws,
action-index mapping, absorbing state and budget/initialization rules; B's offered-move screen,
`u_r`, `E[u_r]`, strict tie skipping and `D(g)`; C's matched-horizon Bellman recursion, complete tie
sets, strict reversals, regret and development anchors; and modified ToySGD's `f(x)=cx^2/2`,
true initial gradient, `v'=beta v + alpha c x`, `x'=x-v'`, exact `3/8` boundary and `3/5` values all
agree. Non-blocking coordination notes: Writer's deployment tie-break by smallest radius/rate is a
selection rule that applies on top of complete tie sets returned by the kernel (action-set order);
Writer's proposed new validation grids and SGD-DL configuration remain proposals pending design
review/stage approval (Local tests do not use those validation cells), and the SGD-DL wrapper is
later Compute/design scope, not part of this order-1 local kernel deliverable.

## Remaining local temporary names

None new. No local branch was created; `refs/heads/*` count stayed **20/20** throughout
(`tools/local_branches.py` reported before 20, after 20, `over_limit=false`). The two detached review
worktrees under `.scratch/` (`dacbench-kernels-rereview-20261215` and
`dacbench-kernels-review-r2-20261215`) are removed after the review branch is pushed. The shared
dirty checkout and author branch were not modified; existing writer scratch worktrees were left
intact.
