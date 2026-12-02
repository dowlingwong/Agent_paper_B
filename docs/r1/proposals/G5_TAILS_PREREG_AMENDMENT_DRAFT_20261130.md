# Draft C3 preregistration amendment for the G.5 tail laws

**Approved: false.** Updated by `local/20261202-04`. This draft updates the
[27 November candidate](G5_TAILS_PREREG_AMENDMENT_DRAFT_20261127.md) using the published
consumer bytes at `8af98215ef10558d3aef944ba84ffe71ff260fa3` and the signed expansion declarations and node-8 STOP disposition.
The author signs the exact reviewed amendment for coordinator publication under
R1-G5-TAILS-CONSUMERS. The 21 November freeze remains the original preregistration binding.

## Change to the soft-target rule

In §3 and the builder binding for §6, use the existing Gaussian soft-target integration for T0 and
for each T1 Gaussian node. For a T1 Student-t audit label, integrate the Student-t over the same bins
at the same location, with its assembled degrees of freedom and scale `s * sqrt((nu - 2) / nu)`.
Here `s = sigma_node / sqrt(k_label)` in raw units. This preserves the standard deviation, per
R1-G5-TAILS-CONSUMERS. R1-G5-TAILS declares ν = 5 for `mlab_ogbn_arxiv` and
`mlgym_breakout_minatar`. The other five supplied main nodes use Gaussian. Under
R1-G5-NODE8-EXCLUDED, `autoresearch_fixedtokens` appears only as STOP on record
(STOP 3 and STOP 9). It contributes no label or soft target. Under R1-G5-TAILS-EXPANSION, MetaMaze uses Student-t with ν = 5 and
Titanic, ETTh1 and Forest Cover use Gaussian. The main and addendum notes and specs below
are the published sources for those declarations. A later added node follows its approved
note. Each supplied expansion node needs a source-bound declaration. Refuse missing
or conflicting bindings before building targets. Inert and divergent labels retain
their existing treatment. The actual label seed count, the preregistered split, and the existing
oracle, utility, comparisons, gate inference and release order retain their existing definitions.

The SFT G.5 train/dev reader, that same source in the arms-frozen training and calibration,
and the gate's oracle and A2 fit must compute the same bins. On a declared Student-t node missing or
contradictory label metadata stops those consumers. The generic T0 SFT reader remains on its existing
schema. The changes apply before T1 SFT, arms freeze and any gate read.

## Candidate bindings

| Role | Path | SHA-256 |
|---|---|---|
| Original frozen preregistration | `docs/r1/authorizations/C3_SWEEP2_ANALYSIS_PREREG_20261121.md` | `aa1a961ba8eb4ab5c45579ea194260597ea3c2a804c731c92ed4ee778d7d7cc5` |
| Original builder | `r1/c3/gate_input_builder.py` at the original freeze | `f67ee5e753381991600e91c76f09418f783a9e56517e12ce1203fd0cb5b9f808` |
| `gate_sha256` | `r1/c3/gate.py` | `a3f7d002b54829c1fa40b7b18a1e2f4c5327749f20ae3ab7e0751b68c009cf23` |
| `gate_input_builder_sha256` | `r1/c3/gate_input_builder.py` | `0feed789e5e98b005995b4e0e933f3ef33ef1efcede02591e4f2df29bbf62c6e` |
| `labels_sha256` | `r1/c3/labels.py` | `8f2d55696a92e3c0c0df3f192e134530bf48ee07b3f7c23dd8c5fa86d1398792` |
| `arms_freeze_sha256` | `r1/c3/arms_freeze.py` | `2676cff80a52f727d9a30576124956010d22836e08663ef76cadeb1b12c18ecd` |
| `arms_constants_sha256` | `r1/c3/arms_constants.py` | `ec0c8aa5b180ef6d878361ac1f9caad0560674c67fdf3c7429b048ee6251f7ef` |
| `sft_data_sha256` | `r1/c3/train/sft_data.py` | `148d4ab37f8d8c6aa688a59a4c02cce6f1ce37c1c7b4767a008f44965ff1816f` |
| `fold_analysis_sha256` | `r1/c3/fold_analysis.py` | `954799103727bfcf384ac7896f59808dbbf1a80d9a2875a8327c7eb124d0b995` |
| `release_sha256` | `r1/c3/release.py` | `5b5f6d4f397765bfc997c3ef39ef2b56c698f5e5130acf7d413968cc0672b993` |

## Binding and review before publication

After independent acceptance, the coordinator publishes this amendment as
`docs/r1/authorizations/C3_SWEEP2_G5_TAILS_AMENDMENT_20261127.md`, sets the signature fields, and records this exact form in an author
decision table in PLAN §10. The digest is that of the final frozen amendment, and the implementation
commit is a published ancestor containing the code pinned above. Candidate implementation commit
`8af98215ef10558d3aef944ba84ffe71ff260fa3` contains all eight exact pinned files.

`R1-G5-TAILS-PREREG-AMEND` reads:
> Use the reviewed G.5 tail-law amendment `docs/r1/authorizations/C3_SWEEP2_G5_TAILS_AMENDMENT_20261127.md` sha256 `<amendment digest>` with implementation commit `<implementation commit>`.

The resolver verifies the identical published author row, the amendment digest, the original frozen
preregistration and builder, and the code pins at both the implementation commit and the current
checkout. Keep the original preregistration and receipt bytes. Historical T0 train/dev rows verify
against their original binding and cannot publish a fresh release under it from the amended checkout.
The first T0 test release and new T1 releases cite the original preregistration followed by a
separate G.5 tail-law amendment path and SHA-256. Their receipts carry the original `prereg_sha256`
and the separate `g5_tail_amendment_sha256`. An arms-frozen record
continues to cite the original preregistration and adds the effective amendment as
`g5_tail_amendment` with its path and digest. The shared check applies to `arms_constants` and
`d3_constants`. Retain the original binding in the already-frozen D.3 rev 7 constants record.
The gate statistic and verdict code retains its existing SHA.

The G.5 gate input reader `release.builder_source` uses the build SHA, proposals digest and
exact split binding in both signed release receipts. With all candidate addenda admitted,
the supplied set has nine nodes: seven sealed main nodes plus Titanic and MetaMaze. The
two 1GC outputs follow the descriptive sibling path under R1-G5-S9. The pinned split v2
is the partition map. The reviewed release roster determines which assignments supply
labels. The builder receives verified tail declarations, and folds carry the selected
nodes' declarations. R1-BX-D8-CONFIRM-V31 applies partial-T1 coverage to the
aggregate gate and requires disclosure of the labelled node count. The supplied
set has no labelled node in the autoresearch suite. The declared
leave-one-suite-out analysis therefore STOPs under that row before computing
a fold statistic. SFT and arms fits bind the same build metadata from the
G.5 train/dev partition when needed for noninitial T1 nodes. A mismatched or missing declaration
stops the target computation.

The signed release conditions, D8 gate guard, reading order and one-time gate read continue to apply.
The companion [train/dev procedure](T1_TRAINDEV_RELEASE_BINDINGS_DRAFT_20261130.md)
lists the approved note and spec digests for the main run and each of the four addenda,
the committed REL-T1-G1B and split bindings, and the future receipt fields. The
reviewed release ledger carries the verified run seals, the S13 deviation and the
node-8 STOP and exposure disclosures. The addendum seals and train/dev build and
receipt digests are pending. The
resolver's frozen key set below is exact. The amendment's own final SHA-256 is calculated
over the final signed file before the author row is written. Keep T1 SFT, arms freezing
and the gate read pending until the published binding passes its checks.

```
frozen: false
base_preregistration_sha256: aa1a961ba8eb4ab5c45579ea194260597ea3c2a804c731c92ed4ee778d7d7cc5
original_gate_input_builder_sha256: f67ee5e753381991600e91c76f09418f783a9e56517e12ce1203fd0cb5b9f808
gate_sha256: a3f7d002b54829c1fa40b7b18a1e2f4c5327749f20ae3ab7e0751b68c009cf23
gate_input_builder_sha256: 0feed789e5e98b005995b4e0e933f3ef33ef1efcede02591e4f2df29bbf62c6e
labels_sha256: 8f2d55696a92e3c0c0df3f192e134530bf48ee07b3f7c23dd8c5fa86d1398792
arms_freeze_sha256: 2676cff80a52f727d9a30576124956010d22836e08663ef76cadeb1b12c18ecd
arms_constants_sha256: ec0c8aa5b180ef6d878361ac1f9caad0560674c67fdf3c7429b048ee6251f7ef
sft_data_sha256: 148d4ab37f8d8c6aa688a59a4c02cce6f1ce37c1c7b4767a008f44965ff1816f
fold_analysis_sha256: 954799103727bfcf384ac7896f59808dbbf1a80d9a2875a8327c7eb124d0b995
release_sha256: 5b5f6d4f397765bfc997c3ef39ef2b56c698f5e5130acf7d413968cc0672b993
signed_by: PENDING
frozen_utc: PENDING
```
