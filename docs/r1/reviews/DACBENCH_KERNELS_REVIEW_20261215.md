# Independent review — local/20261215-03 DACBench kernels (R1-BC-DACBENCH)

**Task ID.** `local/20261215-03` (runbook §4E order 1).
**Reviewed branch.** `origin/local-20261215-03-dacbench-kernels` at `701036981f1f64da58f0c7e0113edf2703d7b573`
(tree `ab9aa1aede58d02b0c378eabebf9fedeb7126027`).
**Base.** `origin/main` at `2184bb167c768a9cc9df2f49f9a688c1a9b8c6c5` (verified as the single parent; the
branch adds only `r1/c3/dacbench.py` and `r1/tests/test_dacbench_kernels.py`).
**Verdict.** **ACCEPTED WITH MINORS**.

No blocking or major correctness finding. The shared kernel, the exact LeadingOnes/OneMax transition
laws, the finite-horizon DP, the Paper B screen and the modified-ToySGD fixture agree with the
archived study, reference oracle and runbook definitions. The findings below are minor test-coverage
and default-argument issues; none requires a change to the mathematical definitions.

## Findings

1. **Minor — the context-arm exact boundary tie is not directly tested.**
   `paper_b_screen` skips a tie with `context_execute = context_forecast > g`
   (`r1/c3/dacbench.py:539`), and the informed arm is tested at ties `g = u_1` and `g = u_8`
   (`r1/tests/test_dacbench_kernels.py:197-211`). No test sets `g = E[u_r] = (u_1 + u_8)/2`, the exact
   context-arm boundary. Independent probe at the reviewed tip with
   `db.paper_b_screen("LO", 50, 4, (1, 8), (F(1,2), F(1,2)), (u1+u8)/2)` returns
   `informed_execute=(False, True)`, `context_execute=False`, advantage
   `36551322374665677/1132936781260390400` (= `(u_8-u_1)/4 > 0`), which is the correct strict-tie
   behaviour. Add a direct assertion for this tie.

2. **Minor — the held-out ToySGD generality test is partly self-referential.**
   In `test_modified_toysgd_held_out_horizon_rates_and_curvature`
   (`r1/tests/test_dacbench_kernels.py:349-366`), `expected_first` is built by scanning records from
   `db.enumerate_quadratic`, then compared with `db.optimal_first_rates`, which enumerates through
   the same trajectory function. Apart from the manual first-update assertions at lines 353-358,
   held-out terminal losses are not checked against an independent recurrence/closed form (the only
   exhaustive closed-form check is curvature 1, `x0 = 1`). An independent recurrence probe over
   curvature `{1,2,5}`, `x0 in {1,3}`, momentum `{0, 1/10, 3/8, 3/5, 1}` and three-step rate sequences
   matched `quadratic_trajectory` exactly, so the implementation is correct; the test could assert
   that recurrence directly for the held-out fixture.

3. **Minor — `validate_kernel(task, n)` default radii fail for `n < 16` and this is undocumented.**
   The `radii=None` default uses `DEFAULT_RADII = (1, 2, 4, 8, 16)` (`r1/c3/dacbench.py:53,189-194`).
   Calling `db.validate_kernel("LO", 6)` raises
   `KernelError: radius r must be an integer in [1, 6], got 8` because the default includes illegal
   radii. The docstring does not state that the default requires `n >= 16` or that callers must pass
   `range(1, n+1)` for smaller `n`. Default the radii to `tuple(range(1, n+1))` or document the
   restriction.

## Tests run and environment

- Focused lane at the reviewed tip in detached worktree
  `.scratch/dacbench-kernels-review-20261215`:
  `/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/gate-prep-venv/bin/python -m pytest -q -p no:cacheprovider -rfE r1/tests/test_dacbench_kernels.py`
  -> **16 passed in 1.77s** (exit 0). Interpreter Python 3.11.5; pytest 7.4.0.
- Reference oracle from the same worktree:
  `python3 docs/r1/references/dacbench_oracles.py` -> exit 0 under Python 3.14.5; reproduced the
  exhaustive n=6 kernel check, the stated optimal-radius intervals, reversal tables, screen
  advantages and quadratic table. Reference file sha256:
  `dacbench_oracles.py` `0b9fcfcaf02adc9221422b92fa1c6fb9b595c735acfb21e036fd9dc9042d4b15`,
  `DACBench_study.md` `abe220b201d7be952fb5eba5023af08d36d9cd7fc7273566ae9f95c0c4eb3439`,
  runbook `efaed3379efc29b7f010a5649b72e77f460ccd30e5903c4b5bcd404ea7d791d8`.
- Additional independent probes (all passed) compared `solve` against the oracle on **every**
  `Q_h^*(i,r)` entry for `n=50, A=(1,2,4,8,16), h=1..40` on both tasks, on `n=20` full-radius
  `h=10`, and on `n=10` anchors; compared `mean_uncapped_mutations` exactly with the oracle; checked
  LeadingOnes/OneMax closed forms against `transition` for all `n <= 10`; checked quadratic
  trajectories against an independent recurrence.

## What was verified

- **Scope and delivery.** Base-to-tip diff is exactly two added files (745-line module, 375-line
  test); one commit on main `2184bb16`; no production, pinned, data, launch or sweep files changed;
  no new data or B/C sweep introduced. Implementation is standard-library only, CPU-only, exact
  `Fraction` arithmetic; `sample_*` helpers use explicit deterministic seeds and are documented as
  scoring/fixture-only in the module docstring (with explicit fixture warnings on
  `sample_rls_step`). No hidden suffix, flip mask or candidate is an input to `solve`,
  `paper_b_screen`, `optimal_radii`, `regret` or `expected_retained_increment`.
- **Shared bit-string kernel.** One `transition`/`_transition_items` kernel is used by both Paper B
  (through `expected_retained_increment` in `paper_b_screen`) and Paper C (`solve`). LeadingOnes
  improvement probability `p_i(r)`, conditional jump masses `p/2^k` and terminal mass
  `p*2^{1-(n-i)}`, and the OneMax hypergeometric law all match the runbook/study and exhaustive
  n=6 enumeration over all strings and flip subsets. Normalization, nonnegative probability,
  monotone support, absorbing `n`, 0-based action-index-to-radius mapping, horizon/budget checks and
  uniform initial score distributions were checked.
- **Paper B screen.** `u_1 = 0.03999999999999943`, `u_8 = 0.16904982159375997`; strict `u_r > g`
  tie skipping; `D(g) = E[(u_r-g)_+] - max(E[u_r]-g,0)` agrees with anchors: `D(0.02)=0`,
  `D(0.10)=105553116266497/3518437208883200 ≈ 0.030000000000000283`, `D(0.20)=0`; informed ties at
  `u_1`/`u_8` skip correctly; context exact mean tie also skips correctly in the probe.
- **Paper C DP.** `V_0(i)=i`, exact `Q_h^*`/`V_h`, complete maximizer sets including ties,
  disjoint-maximizer strict reversals and `V_h - Q_h^*` regret match the oracle. `OM n=10, i=4, h=2`:
  myopic `(10,)`, optimal `(8,)`, `Q(8)=488/75`, `Q(10)=32/5`, gap/regret `8/75`, strict reversals
  `(4,)`; matched `LO n=10` has none. `OM n=20` full radius `h=10` strict reversals `(8,9,10,11)`;
  `LO n=20` none. `n=50, A=(1,2,4,8,16)` at `h=2,3,5,10,20,40` has no strict conflicts on either
  task, and all tie sets are retained/non-empty.
- **Modified ToySGD.** `f(x)=x^2/2`, `x_0=1`, `v_0=0`, true initial gradient; manual first updates
  for rates `1/4` (`v_1=1/4`, `x_1=3/4`) and `3/4` (`v_1=3/4`, `x_1=1/4`); all four two-step
  sequences match `x_2=(1-alpha_1)(1-alpha_2)-beta*alpha_1`; immediate choice 0.75; exact boundary
  `beta=3/8` tie and opposite sides on an 81-point `[0,1]` sweep; `beta=3/5` values
  `0.034453125` (start 0.75) and `0.000703125` (start 0.25); held-out rates/curvature/horizon
  enumeration (27 sequences at `k=2, x0=3, h=3`) and independent recurrence verified.
- **Writer/20261215-02 coordination.** The task card `tasks/writer/20261215-02-dacbench-definitions.md`
  exists on `origin/coord/coordinator`, but no `writer-20261215-02*` branch or DACBench definitions
  note was present on `origin/coord/writer` at review time. This review therefore uses the runbook
  §4E, archived study and oracle definitions; no conflict could be assessed until Writer delivers,
  as the Local card anticipated ("do not wait — flag any conflict").

## Remaining local temporary names

None. No local branch was created; `refs/heads/*` count remained 20 throughout. The detached
review worktrees under `.scratch/` are removed after the review branch is pushed. The shared dirty
checkout and author branch were not modified.
