# writer/20261213-07 · Budget scaling v1.1

for: coordinator

- [Design v1.1 and seven unsigned decisions](https://github.com/dowlingwong/Agent_paper_B/blob/8ad82a02dd6fa1901dee8932c87a98f825890233/docs/r1/proposals/PAPER_B_BUDGET_SCALING_20261213.md) ask whether Kev gains more than LADDER when the announced cap rises from 5 to 40. This also makes verification possible at 40.
- Inside the old 20-run campaigns the [descriptive gap](https://github.com/dowlingwong/Agent_paper_B/blob/9e44891ca0d98675095dc4ad465e47160c8616fe/docs/r1/reports/d3b_final_20261210/analysis.json) shrank from +0.067 at checkpoint 5 to +0.012 at 20. The new interaction remains unmeasured. No released result supports 0.30.
- Start with a separate 56-root pilot if approved. Size up to 560 fresh roots from its spread. At 560, central simulated power is .6464 at .20 and .9359 at .30. Use the same interval to bound large gains. Donors affect only the optional comparison.
- **Cost unresolved.** The 224 pilot campaigns cost up to 49.78 proposer GPU-h at the example rate. Adding 2.49 forecast GPU-h exceeds 50. Obtain measured all-in bounds or defer. No allocation, pilot launch or stage transition.
- **Review** — v1.0 CHANGES REQUIRED at [a7433f126](https://github.com/dowlingwong/Agent_paper_B/blob/a7433f126eb2afd965fac87d4ffc77b58a36c040/docs/r1/reviews/BUDGET_SCALING_DESIGN_REVIEW_20261213.md). v1.1 awaits the same reviewer's recheck via the coordinator, then the author's design choices. No self-acceptance.

## Delivery and decisions

Research repository https://github.com/dowlingwong/Agent_paper_B, branch
`writer-20261213-07-budget-design-v1-1` at `8ad82a02dd6fa1901dee8932c87a98f825890233`.
Base `writer-20261213-05-design-budget-scaling` at `73617474fbb810b1a7310a5397fbf671eed4e137`.
Published research main `9e44891ca0d98675095dc4ad465e47160c8616fe` includes planning
`d24a0159efe51d4ca382e2299a9fb592050d93fa`. Intake queue `d1d3bcdf13ae6aed2543e47e35c057a1d64f588b`,
refetched `ad729970f14442806b700b7dba10707cc382e199`. Report parent `a343c37355c0018f6459955750ff9e1c95309c98`.

M1 and m1 restore within-cap common seeds, re-anchor on LADDER−A2 (1.253 times the old spread),
vary both cap variances and show the unpaired checkpoint means. M2 makes M contingent on support
from the W = 20 development bank. M3 and M4 cap stage 1 at 3,248 campaigns including the 168-root
subsample, with a redesign trigger at ≥12/56 call-limited F pilot roots or spread >1.5 times L2.
M5, m2 and m3 cover verification, extrapolation, 10 vs 40, call charges, worker and audit stops.

Decided alone to propose quarter-bins of remaining budget and two donor roots per reachable stratum,
a fixed variance-shape approximation for the pilot upper limit, conservative planning degrees of freedom,
balanced saturation checks and all-in GPU ceilings. These are reviewable design choices.
Only 62.0% of simulated L2 pilots fit the sample ceiling before operating checks. The sizing rule
depends on distributional assumptions. It can require deferral even when a fixed-size simulation looks promising.

## Checks and SHA-256

Documentation and embedded synthetic simulation only. No production changes or full suite run.
Git diff and relative links passed. Replayed extracted Python with 3.11.5, NumPy 1.24.3 and
SciPy 1.11.1, identical stdout. Verified 252 published checkpoint cells and missing counts,
A5 call counts, six scenarios at two sizes with 50,000 replicates each, df bounds, eight sizing
cutoffs, six cost rows, alternate-cap deltas and seven draft decisions. Null rejection .0479–.0524.
All simulated rejection rates were within .012 of a separate normal approximation with a
fixed Welch critical value. No claim of prospective validation.

| Input or output | SHA-256 |
|---|---|
| Proposal v1.1 | `973f26fdf5ea0e3aa111138c58e8c0eb66f1bd8784284d1a4dc7fdaa0b4bea8c` |
| Embedded Python including final LF | `c51c89fc4eaf58b6f6fc1baab4033fb82f0a56ef9ccf92bffd83657affb0cfd1` |
| Simulation stdout | `0f95cb1f91864a4a84006db120326557e3ea7ca3971e406947aa215d303d90b8` |
| Review of v1.0 | `c67307bafea3186afca708bab8f9f2983f0a04f8d139c8aeabc3e6b9ed97c9c4` |
| Signed D.3 rev 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| [D.3a analysis](https://github.com/dowlingwong/Agent_paper_B/blob/9e44891ca/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json) | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| D.3b analysis linked above | `91d50b8c12187b29ef195d8e5567251ba4f3bf8e598ecf1a5511968028018989` |
| [D.3b released outcome table](https://github.com/dowlingwong/Agent_paper_B/blob/9e44891ca/docs/r1/reports/d3b_final_20261210/r1_d3_outcome_v2.json) | `81be8b5a03ad9ca7e404531cf24e781e51653c771c34f43d983ca88e09a73ea5` |

## Manuscript verification

https://github.com/dowlingwong/paper_B_manuscript · branch `main` ·
`31a0483b0d455125d9d62ebbebf0e57942f878bd` matches the research pin. No LaTeX edits.
All README latexmk previews exited 0 in a clean checkout. Ghostscript confirmed the conclusion on
page 8 and impact statement on page 9 in each. Final logs had no undefined references or overfull boxes.

| Preview | Main / total pages | Local PDF SHA-256 |
|---|---:|---|
| Non-pass | 8 / 47 | `613ef79aa3cbed23873b62bf9f3d2c8dbc642fd8fbc3a359b83882af274756b2` |
| Pass | 8 / 47 | `eb3ed56087bbbbe289d079c2fa7f94908f9b3c2be264144b7f15891ee582d85b` |
| Statistical STOP | 8 / 43 | `a25df85075a0e940d459d5b9b2798e022a660c800c5419e97a1afc73182118b9` |

Gate unset. Keep C1, gate, held-out A4, D.3c, proof checks, AI disclosure and provisional style pending.

## Queue and preservation

No further runnable Writer card in ad729970f. Coordinator routed Paper C Q2 (fdd72df7) and the
batch adapter (21a47d9e) to review. Check Local -05 for donor support. Local -01 reported the gate
wrapper at 80a31224 with worker acceptance (7dd5dc40e). Coordinator review, merge and single-read
dispatch remain. C1 needs Local -03 and rebind approval. Check Local -09 X3 (3388f747),
Compute -03 readiness and the smoke signature before D.3c. No further test-release attempt.

Compute 276 (3ffd580ca) reported no remote Paper B job. Condor 760362 was Paper A. The redundant
local suite log for PID 88615 now ends with a pytest summary. No Writer job, protected read, remote
execution, retry, release or main push. Shared Git metadata was read-only, so origin was fetched
in an isolated research clone. Prior working changes and indexes were preserved.
Keep research `.writer-round-20261213-sync.midMvuwN` (task and report clones, validation files),
manuscript `.writer-budget07-midMvuwN` and sibling build directory during migration.
The clones reference parent Git object stores.
