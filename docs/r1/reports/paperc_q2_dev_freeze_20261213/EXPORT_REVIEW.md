# Independent review of the Q2 development export

**Accepted for the development desk check only.** Writer reviewed the
[Compute export](https://github.com/dowlingwong/Agent_paper_B/tree/02e6f184fe27a44ffac4eb936932710f0fac6ea7/reports/20261213-11-q2-dev-export)
before fitting. The four tables match the [published development result](../paperc_digits_e2_fork_20261206/RESULT.md)
and [signed roster](../../authorizations/paperc_digits_e2_fork_20261205.md).
Authority is [R1-PAPERC-Q2-DEV-FREEZE](../../PLAN.md), limited to s54072–s54095.
The [design](https://github.com/dowlingwong/Agent_paper_B/blob/21f2f1cb784a596a87741a2741cac9baaca48931/docs/r1/proposals/PAPERC_Q2_DIGITS_E2_V2_20261213.md)
and [review](https://github.com/dowlingwong/Agent_paper_B/blob/86963992df7a6de8be7ce273a2e5d9ee58268c63/docs/r1/reviews/PAPERC_Q2_REVISION_REVIEW_20261213.md)
require a separate gate before sizing. No new access to sealed files, model call,
fresh cohort, test read or analysis of an alternative point.

## Provenance

Checked all seven export digests against SHA256SUMS, itself
`25a4214e5641686f7646d217d370b871837860323b10df8441f6382ede458802`.
Reviewed the exporter at SHA-256
`d97a68eb9a40b28fb87b3914afcba57a59303bd5783455dcf98cd8e9f234d5b9`.
Used independent Python 3.11.5 checks on the exported records and released
metadata at 9ba9d52deac8ae33849ecb316875fbcff9be4f1e. Left raw capture
verification with Compute and the [result review](../../reviews/PAPERC_DIGITS_E2_FORK_RESULT_REVIEW_20261206.md).

| Input | SHA-256 |
|---|---|
| Signed launch note | 93142c61a98fe4e6d346e566a369e1eedec84fcdf125755ac46443d8ca8d86af |
| Reference seal receipt in manifest | 5d7f6fd849470fd58e7dee99628f2fa2405b99007a47e7a511da50d6bd464a0f |
| Capture manifest | 569adf8efa73cda307af2ec3dd840c233049a8738abfd7e9125b41c9a2f9552a |
| roots.jsonl | f1a9c8267fea89aa7cc8ee4ad7f21bfe2e5b08618a25f1f5f88b5283dc4d69a9 |
| actions.jsonl | 996604e1f93379bec13db166e7b482cd29e9a41682c93e4f801aa0a3d1ef8b03 |
| targets.jsonl | d276d8fa572833ae184b4848ceeb297fde725d1fa47098eef9f26493924521f3 |
| branches.jsonl | 7dd651e4e0f27959bce3d012c1112171a5af44abdebad4fd1d53755b7fdb8c07 |

**Documentation correction for Compute.** The pinned manifest lists 113
unique paths. They match the 113 filenames excluding the manifest. The export
README reports 110 and the earlier review reports 112. All 96 referenced
point, join and repetition digests agree with the manifest. No source or
row is missing. Compare tables separately from summary.json on regeneration
because the latter includes the export time.

## Verification before fitting

- The exporter derives effective change from absence of an exclusion. The
  [reference extractor](../../../../paperC/src/paperc/e2_pilot.py) distinguishes
  repeats and effective no-ops before admitting both actions. All 24 selected
  points have finite measurements, two legal actions, a changed configuration
  and no exclusion. All 48 target records have distinct candidate and
  incumbent hashes. A tie in accuracy cannot establish a repeat.
- Matched the exact published seed and trial list, unique snapshots,
  probability 1/20, weight 20, budget debits and all five features. Matched
  the natural action file independently to the roots. Recomputed the posterior
  in binary64 from candidate minus incumbent and the pinned G2 digits prior.
  All 24 values and strict signs agree. Only s54090 keeps. The first-trial
  s54074 had both actions legal and a valid posterior.
- Joined both repetitions and two actions by unique keys. All 48 pairs
  share snapshot and prefix budget and have ten distinct audit seeds per
  pair. This checks shared state only. It cannot certify a new forced replay.
  All 96 branches reached the run limit with 908 suffix runs in total.
  Zero loss, scope rejections, cursor divergences or invalid branches.
  All 48 q, immediate and difference identities hold exactly.
- The between-root variances of the two-repeat means are 5.330089980869569e−6
  for terminal differences, 7.241691683318844e−5 for immediate differences
  and 5.572340110231889e−5 for their difference. All three and the three
  mean within-root variances reproduce the published result. No action
  or outcome was used to change the selection.
