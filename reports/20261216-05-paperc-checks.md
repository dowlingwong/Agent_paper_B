# local/20261216-05 — P1 · Paper C tier 1 exact counterexamples, fixtures and exposure audit DELIVERED (exploratory)

for: coordinator / science

## Stated before the work

- **Task ID.** `local/20261216-05` (P1, last in Local's order; Paper C local tier 1 development arithmetic and exposure audit; exploratory finding only).
- **Pause and holder.** No pause block in fetched `STATE.md`; holder session `76a2b79d-65d0-4c04-a0d3-d6927049c233`.
- **Base SHAs at start.** `origin/main` `bb4ab18d339ca3e55c9e17a4b44694d5683dc5f6`; Paper C ruling digest `3e4cdc01…` (`reports/20261216-paperc-theory-design-ruling.md`); relevant coordinator snapshot `0ae076b637` at the work boundary.
- **Next action stated before the work.** Encode the ruling §3 exact-rational counterexamples (totals and gap identity), reproduce the runbook known fixtures with the accepted kernels, complete a reading-only exposure audit for the §4 candidate validation grids, and write a short exploratory finding; no validation-grid map, GPU, SGD-DL, continuation data or training; ≤1 spare CPU core / 10 CPU-minutes.

## Result (short exploratory finding)

- **Delivered on remote task branch** `local-20261216-05-paperc-checks` @
  `f8621f3759b3cf0f22ecf82dbccc8cb4c4f85a41` (tree
  `b21cad13bdea9ea435ab838cf8b95aec86e221fe`), based on `origin/main` `bb4ab18d3`; pushed
  fast-forward and advertised SHA verified. One new file `r1/c3/paperc_checks.py` sha256
  `7754968de4c885420ef556396a1f0d9033fec9f11a429b2369051c04c4a1a090`. No existing file,
  PIN, PLAN row or branch changed; no local branch created. Run command:
  `python -B -m r1.c3.paperc_checks` (venv CPython 3.14.5, one core) → rc 0, `mismatches=[]`,
  output sha256 `737f3a80d985d7057f8005363288269779d8aa920f338b4209e6b294ca77c6f0`, stderr empty
  sha256 `e3b0c442…`; real 1.88 s / user 1.83 s (well under the 10 CPU-minute cap; one spare core).
- **Exact-rational counterexamples (all stated totals and gap identity reproduced; no mismatch).**
  Nonadditive objective: exact totals 5/2 vs 2 (myopic certain-2 total 2, gap 1/2; immediate means
  2 vs 3/2). Endogenous price: optimal 2 vs take-now 1 (gap 1). Shared cap: save 2 vs greedy 1
  (gap 1). Proposal feedback: skip 2 vs take 1 (gap 1). Edit interaction: skip+edit 2 vs install
  1 (gap 1). Useful information: pay-1 reveal optimal 3 vs no-reveal 2 (gap 1); reveal-after-guess
  negative control 1 vs 2 (gap 1, information has zero decision value). Insufficient state: visible
  fair bit informed optimum 1 vs always-guess-zero 1/2 (true gap 1/2); pooled history assigns each
  guess 1/2 and reports spurious zero gap (0 vs true 1/2). Tie boundary: maximizing sets overlap
  (`G={first,second}`, `L_h={second}`, intersection second) yet choosing first loses 1. Continuation
  and occupancy: optimal B total 2 vs greedy A total 1; first optimal gap 1; switching once to B
  then greedy loses 1 (total 0); occupancy gap identities hold (2 at downstream B path), and
  charging B's downstream gap to greedy A would break the identity (1+2=3≠1). Boundary mismatch:
  correct terminal 1/0 boundary reports gap 1 when b loses 1; constant-zero boundary falsely reports
  gap 0; unequal starting populations (means 1 vs 0) create payoff difference 1 with zero action
  gap. All exact Fraction gap identities `J*-J_policy = E_b sum d_t` verified; zero text repairs.
- **Known fixtures with accepted kernel** (main `r1/c3/dacbench.py` sha256 `1db6619f…`, commit `68942868…`).
  n=10 OM full radii at (i=4,h=2): myopic radius 10, optimal radius 8, Q8=488/75, Q10=32/5,
  gap=8/75; matched LO no strict reversal. n=20 full radii h=10: OM strict conflicts exactly
  `[8,9,10,11]`; LO none. n=50 radii `(1,2,4,8,16)`: zero strict conflicts for LO and OM at
  h=2,3,5,10,20,40. n=20 OM full radii h=10 expected values reproduced:
  E[B10]=15.2389415131, E[P_{a10*} B9]=15.2597613776, E[V10]=15.2772970150; first-gap share
  96.73%, single-intervention share 54.28%, score-eight differences +0.00072130 and -0.00063249;
  matched LO first gap 0 (ratio undefined). ToySGD beta=3/5 four sequences exact terminal losses
  1089/12800, 9/12800, 441/12800, 961/12800 matching closed form; boundary 3/8 tie both rates,
  below 3/8 only 3/4, above 3/8 only 1/4. All target comparisons true; no target mismatch.
- **Exposure audit (reading only; no validation map computed).** Answer: **no evidence that the §4
  candidate validation grids (`n∈{14,22}`, full radii or `(1,2,5,9)`, `H∈{4,7,12}`; ToySGD
  `c∈{3/4,5/4}`, `A∈{(1/5,4/5),(1/6,1/2,5/6)}`, `β∈{1/7,2/7,4/7,6/7}`, `H∈{3,5}`) have ever
  been computed in any branch or report.** The grids appear only as prospective design text in
  `docs/r1/proposals/DACBENCH_DEFINITIONS_20261215.md` and the Paper C design/stage drafts
  (`writer/20261215-02`, `writer/20261216-01`, commits `402230fe3`/`64f8e25e0`); all-remote-ref
  searches for strict conflict/reversal markers hit only definitions, `dacbench_oracles.py`,
  the runbook and `r1/c3/dacbench.py`; earlier validation artifacts under `paperC/esyn/` and
  `oracle_v3` are unrelated ESYN/oracle development, not the §4 candidate grid. No computed
  grid, map, outcome table or result file was found; the audit did not compute any grid value.

## Constraints / state

- Scope kept exploratory; Paper B and Paper C separate; no validation-grid map, GPU, SGD-DL,
  continuation data, model training, label/forecast value, gain or ranking output; D.3c remains P2.
  This is a local tier-1 arithmetic/finding deliverable, not a C stage or validation clearance.
- No Local job active; no remote job/submission/billing ID created. Task slot carries the card 05
  branch at `f8621f375`; report slot carries this report; local branches remain 20/20; no
  inherited temporary local name.
