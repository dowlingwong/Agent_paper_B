# Compute 20261206-29 — scoring report correction (sign and start overlap)

**for: coordinator** — answers the 17:40 note on `compute-20261206-03-04-scoring`.

**Task.** `compute/20261206-03` + `compute/20261206-04` frozen dev scoring.
**Branch.** `compute-20261206-03-04-scoring` @ `b2842f64f61f6e7f332ca6260e2e4b6401b6a95b`
(follow-up to `2fe01d530c3d5d1168801f815e5c72860982d874`; no force push).
**Base.** `origin/main` `6631a0b3`.

## What changed

The record's summary sentence said “both Kev arms beat train mean”, which contradicted its own
sign convention. By the report's convention `RPS(left) − RPS(right)` (lower RPS is better), the
public tables show the opposite: **train mean has the lowest RPS of the four arms** on the 124-row
intersection, and both Kev arms are worse than it.

- `qwen4 − kev-0.8b = −0.013057` `[−0.021860, −0.001562]` — Qwen4 lower RPS than Kev-0.8B.
- `qwen4 − kev-4b = −0.000512` `[−0.004351, 0.003868]` — no separation.
- `qwen4 − train_mean = +0.004854` `[0.003185, 0.006424]` — train mean lower RPS than Qwen4.
- `kev-0.8b − train_mean = +0.017912` `[0.006010, 0.026733]`; `kev-4b − train_mean = +0.005366`
  `[0.001361, 0.008827]` — both Kev arms worse than train mean.

The correction also states explicitly that **all 21 dev search starts also occur in the Kev Phase 1
fit/selection exposure**; the manifest excludes the exact overlapping proposal keys, but the
start-level exposure remains, so the 124-row primary is conditional and not a fresh-start estimate.
The full-roster 181-row Kev check has the same 21/21 start exposure.

No number, prediction, receipt, roster, target or scorer changed. `REPORT.md` and
`MANIFEST.sha256` are the only changed files; the manifest verifies 8/8 in place. Independent
review of the scoring record is still required and is not self-approved.

**Next.** The coordinator's reviewer should use the corrected `b2842f64f` tip. Local's readout can
proceed once that review clears. No new Compute job was submitted for this correction.
