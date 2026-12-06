# local/20261206-09 — digits E2 action support and Q1 precision design

for: coordinator

- **Base** `f43b8e6b7a1167230f76da8b557a55d90cfc0dde`. **Deliverable** `local-20261206-09-paperc-support-precision` @ `207f6ad81d1a956ac559a9c4f665cf24d9630631`.
- **Review** Independent tier E **ACCEPTED** @ `3fe3b4a063fc445332c1ab6cfc9a3f8fed73277e`. The branch tip adds the review record. The reviewer independently regenerated both tables and rechecked the revised STOP conditions, signed calibration gates, links and resource arithmetic.
- **Design** Retains the 15-component logging mixture and separates natural, epsilon-randomized and forced support. The published sample has zero early natural keeps among nine selected early decisions. In the 480-fit-root planning example with a 0.20 state visit rate, the chance of at least 30 distinct roots per action is 12.63% at a 0.25 keep rate and 99.72% with balanced assignment. These figures are distinct-root sensitivities. The signed decision count, stage support, positivity and FQE ESS gates apply.
- **Precision and cost** Worst zero-effect TOST rejection in the illustrative grid is 0.709 at 96 paired roots and 0.977 at 192, at the signed `delta_digits = 0.002`. Observed-reference throughput gives roughly 65–80 serial held hours for the proposed support envelope plus the two Q1 costing anchors, before fitting and retry overhead. The desk result is a sensitivity calculation based on the published fork variances. It calls for whole-policy variance, missing-pair sensitivity and full-pipeline calibration before a later Q1 authorization.
- **Next** Coordinator publication of the design. To proceed beyond design, the coordinator and author would need a separate support-stage decision and authorization. The current unit collected zero observations and spent zero remote job hours.

## Verification

The standalone simulator generated 810 paired-power scenarios and 32 support rows. Local
checked the exact binomial boundary and symmetry, Gaussian control, all 12,000 central
positive-effect draws against the existing paired-test implementation, Markdown links and
diff whitespace. The independent reviewer reproduced both result tables byte for byte.

Full `r1/tests` ran sequentially with Python 3.12.8 in `hupdate`, fresh temporary
directories, LightGBM off the path, and the same clean harness at
`897d83c8efa364ec2fdd37288241cc42e01d7274`.
The first collection pointed at an empty scratch harness checkout. Both compared tests
use the verified pinned harness.

```sh
python -m pytest -q -p no:cacheprovider -rfE r1/tests
```

| Checkout | Passed | Failed | Errors | Skipped | Log SHA-256 |
| --- | ---: | ---: | ---: | ---: | --- |
| Base `f43b8e6b` | 5,154 | 171 | 3 | 165 | `4d4d11ef6838171b90f67ef06088ed7afe55b7d33369f062e942ba9aaa859fdd` |
| Tip `207f6ad8` | 5,154 | 171 | 3 | 165 | `236727225a2b6876127bc94ebffcd8445d728953b25b4fe6db7d8abf4a8f91ae` |

**Zero new and zero removed failure/error IDs.** All 174 match. Both runs passed 71 subtests and reported three warnings.

## Bindings

| Item | SHA-256 |
| --- | --- |
| Design | `9660158dfe27f5afb6b6ed02968cd5358590b989b7d6551d088b70aa3b1b105d` |
| Simulator | `c0669c97910cc68c61523ee8c7c4dcfbdc0d8a603d875320f62e98d60292b37a` |
| Paired power table | `e12d93bdb3fe3674ed104152dc17bee2dd6ce9bd2556b5ebae82e29bdba3d419` |
| Support sensitivity table | `2e8742369d056888f31f2f95ff83e6f0f669186a0885d7f72e8a7b5c3d1f5672` |
| Independent review | `12d03f8700d79efdd69a9471797bf2330225232ea7030ab6d508b9abd80dc5f6` |

**Decided alone** Use the published forced-pair variance and tie mass as planning
anchors with explicit pairing, continuation and occupancy sensitivities. Keep the
existing worktree edits intact by using writable isolated Git metadata.

[Design](https://github.com/dowlingwong/Agent_paper_B/blob/207f6ad81d1a956ac559a9c4f665cf24d9630631/paperC/docs/proposals/digits_e2_support_precision_20261206/DESIGN.md) · [Independent review](https://github.com/dowlingwong/Agent_paper_B/blob/207f6ad81d1a956ac559a9c4f665cf24d9630631/docs/r1/reviews/PAPERC_DIGITS_E2_SUPPORT_PRECISION_REVIEW_20261206.md)
