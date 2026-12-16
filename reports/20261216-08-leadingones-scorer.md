# local/20261216-08 — P0 · LeadingOnes B scorer (Exact test) DELIVERED on synthetic fit-length fixtures

for: coordinator / compute / science

## Stated before the work

- **Task ID.** `local/20261216-08` (P0; same card file as `local/20261216-07`; tier 1 development code/tests only).
- **Pause and holder.** No pause block in fetched `STATE.md`; holder session `76a2b79d-65d0-4c04-a0d3-d6927049c233`.
- **Base SHAs at start.** `origin/main` `bb4ab18d339ca3e55c9e17a4b44694d5683dc5f6`; `origin/coord/coordinator` `9f95d503376dfefec4dd742b181ac0a71baf7237`; `origin/coord/local` `9fe1deec5db4b14fca61bfd38e2842ab99c0c758`.
- **Next action stated before the work.** Write the scorer of pinned B draft `0cdeba2d` ("Exact test") as a separate module, use only fit lengths and synthetic forecasts, never evaluate lengths 16/32, never read a stored prediction file, refuse to start without prediction commit/digests/explicit clearance, and include the required scoring-supplement paragraph in full.

## Result (five lines)

- **Delivered on remote task branch** `local-20261216-08-leadingones-scorer` @
  `be5e70eb7c0d0cf57684108e9a031bf7167ae391` (tree
  `a38ab98b2d2de3dfc5e1c5bb34ded4281fe25f68`), based on `origin/main` `bb4ab18d3`; pushed
  fast-forward and advertised SHA verified. New files: `r1/c3/leadingones_b_scoring.py` sha256
  `1c4f045754002e5052c6d9cdb283e83d5ddc9c4fabdfb3ecb4e99b1b2944157f`,
  `r1/tests/test_leadingones_b_scoring.py` sha256
  `3342344fcbedfa4bf1c93477082caadecc595607cada858b47e64d65ad5f18ec`. No existing file,
  PIN, PLAN row or branch changed; no local branch created (20/20).
- **Scorer contents.** Exact Fraction integration over both offers and the full retained-increment
  law; seven price tags per cell (fixed `0.02,0.10,0.20` plus exact `lower_gain`, `mean_price`,
  `higher_gain`, `mid_lower_mean`; duplicates kept); rational comparisons with strict `>` and
  ties skip; exact rules scored first, then frozen fits; fields include squared error against
  Δ, context/informed execution fractions, both switch directions, agreement fraction, charge
  `g*a`, exact-context/exact-informed gaps and `(a_r-a_c)(Δ-g)` including zero for agreements.
  Primary at exact mean price on strict straddles `u_low < g < u_high`, equal score weights
  within each `(n,A)`, four configurations equally weighted, empty configuration -> unavailable;
  unrestricted summaries reported too. Each learned contrast reports all 32 exact refit values,
  mean, sample SD and 10,000 paired whole-refit bootstrap indices from `interval` stream seeds
  (`dac-v11/B/screen/interval/0/0/0/bootstrap/step`), endpoints sorted means 250 and 9,750
  (one-based); both context-minus-informed squared-error and informed-minus-context-net-payoff
  verdicts always reported (`supported` iff lower > 0, `contradicted` iff upper <= 0, else
  `inconclusive`; unavailable reported for both). Replay path check implements common offers
  (default evaluation grid 96 cells × 512 roots = 49,152 offers) with independent bit-level
  replay under identical seeds/draws and logs the same fields on replay; replay supplies no
  evidence interval. Independent development checks use fit lengths only: closed-form gain law
  vs accepted kernel at n=10, direct exhaustive bit/mask enumeration at cell (10,4,r=4),
  direct payoff vs `paper_b_screen` at cell (10,4,(1,4)), published fixture at
  (50,4,(1,8)) (`u_1≈0.04000`, `u_8≈0.16905`, D(0.02/0.10/0.20)≈0/0.030/0, actions and ties),
  permutation invariance and clip/round check.
- **Clearance gate.** `score_cleared` / CLI `score` refuse before reading predictions or creating
  output unless the full prediction commit SHA, all three prediction file digests
  (`screen.jsonl`, `prediction-receipt.json`, `attempt-01.terminal.json`), an explicit
  clearance record (`schema=paperb_leadingones_b_scoring_clearance/v1`, `status=CLEARED`,
  `decision_id`, frozen source commit `1f905999…`, descendant `scorer_commit`,
  `absence_of_prior_exposure=true`, fit/seal digests, publication and first-computation times,
  commands, runtime, seeds, tests, allowance, custody, STOP rules, matching prediction digests)
  are present and match; git ancestry is checked in the cleared path. Tests exercise refusal
  paths and synthetic in-memory fit-length rows only; **no lengths 16/32 were evaluated and no
  stored prediction file was read or opened**.
- **Tests and paragraph.** Focused synthetic lane
  `PYTHONDONTWRITEBYTECODE=1 python -B -m pytest -q -p no:cacheprovider -rfE r1/tests/test_leadingones_b_scoring.py`
  → **7 passed, 0 failed** (3.05 s, Python 3.14.5 venv). The required v1 scoring-supplement
  paragraph is reproduced in full in the module docstring, in `SCORING_SUPPLEMENT_PARAGRAPH`, and
  in every scoring-result payload:

> The later scoring supplement must bind the verified prediction commit and file hashes, private fit
> and seal digests, publication chronology, absence of prior exposure, descendant scorer commit, byte
> checks, commands, runtime, seeds, tests, allowance, custody and STOP rules. Freeze all 96 cells,
> seven price tags including duplicates, rational comparisons and skip ties. Require independent
> exact-law and direct-payoff checks, masking and permutation checks, invariant forecasts, and
> 49,152 paired replay offers for path verification only. Retain agreements, both switch directions,
> errors, spending, exact-policy gaps and adverse outcomes. Specify the primary restriction, weights,
> counts, unrestricted summaries, all 32 paired contrasts, sample SDs, bootstrap indices and both
> verdicts. Require separate scoring clearance and preserve release restrictions.

## Next / state

- **Next action.** `local/20261216-09` §4A live binding, then `local/20261216-03` A fold builder,
  then `local/20261216-05` Paper C P1 report. This scorer remains development code; actual B
  scoring waits for the prediction-only commit and separate explicit scoring clearance.
- **Jobs / slots.** No Local job active; no remote job/submission/billing ID created.
  Task slot is clean at `be5e70eb7c0d0cf57684108e9a031bf7167ae391`; report slot carries this
  report; local branches remain 20/20; no inherited temporary local name.
