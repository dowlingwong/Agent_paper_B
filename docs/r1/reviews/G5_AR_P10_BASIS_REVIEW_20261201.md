# Independent tier-E review of the G.5 autoresearch P10 basis

Task `local/20261201-05`. Reviewed commit `8379be149a27cea4677f2d3c65e317698292e6c9`
on base `dfd61335cc023e81760f9f21725a5116b57c84af`.

Reviewed artifact `docs/r1/reports/g5_ar_20261201/AR_P10_BASIS_20261201.md`, SHA-256
`d1297bf11e21ddf06c968b2f73c16a16fa2bd156b6883631c6e0be1f8f6cf99a`.
The scope is the P10 diagnostic and author decision sheet.

## Independent checks

- Matched all six cited input digests from Git blobs on the published base. Confirmed the D6
  chain from `summary.json` through `ASSEMBLY.json` to `runs.jsonl`, the `ENGINEERING_ONLY`
  label and run `g1b-ar-tasl-20261122-a`. The accepted REL-T1-G1B copy review names the
  receipt's seven required path and digest strings. The receipt and copy review agree on
  `does_not_qualify` for D21.
- Parsed all 460 engineering rows. The joint subset has 150 successful and finite rows. It
  has one row per configuration `c0`–`c4` and seed 3001–3030, equal train and split seeds,
  and matching run-ID suffixes. Independently paired by integer train seed and computed
  the bias-corrected Fisher excess kurtosis with decimal arithmetic and sample variance.

| Edit minus baseline | Pairs | G2 |
|---|---:|---:|
| c1 − c0 | 30 | +3.639873421 |
| c2 − c0 | 30 | +0.514992231 |
| c3 − c0 | 30 | −0.530721147 |
| c4 − c0 | 30 | +0.442822842 |

The normal-reference SE is 0.832745618 at n = 30. The archived `g5r_kurt.py` reproduces the
displayed values with zero invalid joint rows. Exactly one paired value exceeds 3, consistent
with the Gaussian recommendation when compared with the signed Houseprice and ETTh1
choices. The proposal treats this comparison as descriptive evidence for the decision.
The unit is documentation only. `git diff --check dfd61335 8379be14` passed. The review
used published engineering blobs and metadata.

## Authority and disposition

The [signed G.5 note P10](../authorizations/c3_t1_labels_20261128.md) describes the
pre-E5 laws as author declarations and defers the autoresearch declaration to the
completion record. [R1-G5-TAILS and R1-G5-TAILS-EXPANSION](../PLAN.md#10-open-decisions)
declare named nodes; neither chooses the autoresearch law. The single-edit comparison
supports option A. A law selection still affects how evidence is assembled.

[G5-ARPEND A, §2.13](../proposals/T1_G5_AUTHORIZATION_DRAFT_20261120.md) authorizes
the coordinator to publish the separately reviewed completion record and requires
the record to cite the P10 declaration by path and digest. Its publication clause
allows that publication without a further author decision once the cited prerequisites
exist. The signed note retains the author's decision on the autoresearch P10 law.
Following that decision, the canonical record and its exact digest still need their
own independent tier-E review before publication.

Verdict: ACCEPTED
