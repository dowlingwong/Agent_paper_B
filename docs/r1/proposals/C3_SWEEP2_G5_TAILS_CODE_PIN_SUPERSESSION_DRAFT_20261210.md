# Draft amendment for the G.5 release-code pins

**Unsigned.** Proposed companion to the [staged A4 amendment](C3_SWEEP2_PREREG_AMENDMENT_A4_STAGED_DRAFT_20261210.md). This draft needs the reviewed implementation commit, the replacement code digest and the author's signature.

## Scope

Under R1-A4-STAGED-FREEZE, the release checker must verify either the confirmed A3/A5 record and a published A4 supplementary record, or the confirmed A3/A5 record and the signed A4 omission. Both routes require a change to `r1/c3/release.py`. The current G.5 tail-law resolver checks that file against the original signed `release_sha256` in `release.G5_TAILS_CODE_PINS`.

This amendment supersedes the code-pin binding of [R1-G5-TAILS-PREREG-AMEND](../authorizations/C3_SWEEP2_G5_TAILS_AMENDMENT_20261127.md) for all prospective partition access and release execution. The original signed amendment has SHA-256 `edcd696a2f170f8859b62b89e492a527bda2520824bd4e071587056dfb57fd1d` and implementation commit `8af98215ef10558d3aef944ba84ffe71ff260fa3`. Its existing scientific and data bindings continue to govern the soft targets, gate, split, populations and release conditions. Existing receipts and the confirmed A3/A5 record retain the original binding. This amendment grants neither a label release nor a gate read.

## Effective code pins for the new release path

| Key | Path | Candidate SHA-256 |
| --- | --- | --- |
| `gate_sha256` | `r1/c3/gate.py` | `a3f7d002b54829c1fa40b7b18a1e2f4c5327749f20ae3ab7e0751b68c009cf23` |
| `gate_input_builder_sha256` | `r1/c3/gate_input_builder.py` | `0feed789e5e98b005995b4e0e933f3ef33ef1efcede02591e4f2df29bbf62c6e` |
| `labels_sha256` | `r1/c3/labels.py` | `8f2d55696a92e3c0c0df3f192e134530bf48ee07b3f7c23dd8c5fa86d1398792` |
| `arms_freeze_sha256` | `r1/c3/arms_freeze.py` | `2676cff80a52f727d9a30576124956010d22836e08663ef76cadeb1b12c18ecd` |
| `arms_constants_sha256` | `r1/c3/arms_constants.py` | `ec0c8aa5b180ef6d878361ac1f9caad0560674c67fdf3c7429b048ee6251f7ef` |
| `sft_data_sha256` | `r1/c3/train/sft_data.py` | `148d4ab37f8d8c6aa688a59a4c02cce6f1ce37c1c7b4767a008f44965ff1816f` |
| `fold_analysis_sha256` | `r1/c3/fold_analysis.py` | `954799103727bfcf384ac7896f59808dbbf1a80d9a2875a8327c7eb124d0b995` |
| `release_sha256` | `r1/c3/release.py` | `<reviewed replacement release.py digest>` (supersedes `5b5f6d4f397765bfc997c3ef39ef2b56c698f5e5130acf7d413968cc0672b993`) |
| `a4_contract_sha256` | `r1/c3/a4_contract.py` | `<reviewed shared runner/checker contract digest>` |
| `a4_supplementary_sha256` | `<reviewed A4 supplementary checker module path>` | `<reviewed new A4 checker module digest>` |
| `release_prerequisites_sha256` (if separate) | `<reviewed release prerequisite checker module path>` | `<reviewed release prerequisite checker digest, if a separate module>` |

The A4 supplementary checker lives in a new module. The exact published implementation commit binds that module and the release prerequisite checker. Bind the prerequisite checker with its own key when it is implemented in a separate module. Return any additional proposed change to a signed pin for review and signature before release.

## Resolver and publication conditions

The revised resolver checks the existing signed amendment, the separate supersession and the exact author decision on published main before protected partition access. It requires exactly the signed key set in the signature block below. Include `release_prerequisites_sha256` if and only if the reviewed implementation puts that checker in a separate module. Each effective code pin must match the file at `implementation_commit` and the corresponding committed file in the execution checkout. The `original_amendment_sha256` must match the digest in the published R1-G5-TAILS-PREREG-AMEND row. An absent, unsigned, ambiguous or mismatched binding is a STOP. Historical receipt verification still checks each receipt against its original author row and code provenance. Preserve the original `g5_tail_amendment_sha256` as the tail-law binding shared by the G.5 train/dev and test partitions. Bind the supersession separately in each new test-release row and its execution receipt, leaving the historical receipt bytes intact.

The revised resolver governs every partition read, including train/dev. The `release.py` change is merged to main only together with or after the published signed supersession. Until then, A4 PRE-SELECT and calibration, C1 and every other train/dev reader execute at a commit whose `release.py` is byte-identical to the signed original SHA-256 `5b5f6d4f397765bfc997c3ef39ef2b56c698f5e5130acf7d413968cc0672b993`.

Before signature, exercise both release routes on synthetic inputs, including refusal of a stale or unpublished pin, a changed or swapped record and any late A4 attachment. Compare the full `r1/tests` suite against the executable base with zero new failing IDs and obtain independent tier-E acceptance at the exact implementation tip. A signed test-release row and the remaining post-freeze prerequisites still precede either test release.

## Draft signature and decision text

This is the block for the future signed publication. Fill the placeholders at signature and omit the prerequisite-checker key if that check lives in another pinned file.

```text
frozen: true
base_preregistration_sha256: aa1a961ba8eb4ab5c45579ea194260597ea3c2a804c731c92ed4ee778d7d7cc5
original_amendment_sha256: edcd696a2f170f8859b62b89e492a527bda2520824bd4e071587056dfb57fd1d
implementation_commit: <reviewed published implementation commit>
code_review_commit: <independently accepted review commit>
gate_sha256: a3f7d002b54829c1fa40b7b18a1e2f4c5327749f20ae3ab7e0751b68c009cf23
gate_input_builder_sha256: 0feed789e5e98b005995b4e0e933f3ef33ef1efcede02591e4f2df29bbf62c6e
labels_sha256: 8f2d55696a92e3c0c0df3f192e134530bf48ee07b3f7c23dd8c5fa86d1398792
arms_freeze_sha256: 2676cff80a52f727d9a30576124956010d22836e08663ef76cadeb1b12c18ecd
arms_constants_sha256: ec0c8aa5b180ef6d878361ac1f9caad0560674c67fdf3c7429b048ee6251f7ef
sft_data_sha256: 148d4ab37f8d8c6aa688a59a4c02cce6f1ce37c1c7b4767a008f44965ff1816f
fold_analysis_sha256: 954799103727bfcf384ac7896f59808dbbf1a80d9a2875a8327c7eb124d0b995
release_sha256: <reviewed replacement release.py digest>
a4_contract_sha256: <reviewed shared runner/checker contract digest>
a4_supplementary_sha256: <reviewed new A4 checker module digest>
release_prerequisites_sha256: <reviewed release prerequisite checker digest, if a separate module>
signed_by: <author signature>
frozen_utc: <YYYY-MM-DDTHH:MMZ>
```

Proposed PLAN §10 row for the coordinator to publish with the signed bytes.

> `R1-G5-TAILS-CODE-PIN-SUPERSESSION` — Use the reviewed and signed G.5 release-code pin supersession `<published amendment path>` (sha256 `<signed amendment digest>`) with implementation commit `<published implementation commit>` under R1-A4-STAGED-FREEZE. Apply its effective code pins to all prospective partition access and release execution, including both the A4 inclusion and omission routes. Continue to bind the original G.5 tail-law amendment for the scientific specification and historical receipts. Test and evaluation release require their own signed rows.
