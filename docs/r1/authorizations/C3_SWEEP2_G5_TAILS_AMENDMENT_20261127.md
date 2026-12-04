# C3 preregistration amendment for the G.5 tail laws

**Approved: true.** Updated by `local/20261204-01`. This amendment updates the
[27 November candidate](../proposals/G5_TAILS_PREREG_AMENDMENT_DRAFT_20261127.md) using the published
consumer bytes at `8af98215ef10558d3aef944ba84ffe71ff260fa3`, the signed expansion
declarations and the recorded STOP dispositions.
The author signs the exact reviewed amendment for coordinator publication under
R1-G5-TAILS-CONSUMERS. The 21 November freeze remains the original preregistration binding.

## Change to the soft-target rule

In §3 and the builder binding for §6, use the existing Gaussian soft-target integration for T0 and
for each T1 Gaussian node. For a T1 Student-t audit label, integrate the Student-t over the same bins
at the same location, with its assembled degrees of freedom and scale `s * sqrt((nu - 2) / nu)`.
Here `s = sigma_node / sqrt(k_label)` in raw units. This preserves the standard deviation, per
R1-G5-TAILS-CONSUMERS. R1-G5-TAILS declares ν = 5 for `mlab_ogbn_arxiv` and
`mlgym_breakout_minatar`. The other five supplied main nodes use Gaussian.
R1-G5-TAILS-EXPANSION declares Gaussian for Titanic, which supplies the
primary table. The published sources
for these laws are the main and addendum notes and specs listed in the [release
procedure](../proposals/T1_TRAINDEV_RELEASE_BINDINGS_DRAFT_20261130.md#published-inputs).
Each supplied expansion node needs a source-bound declaration. Refuse missing
or conflicting bindings before building targets. Inert and divergent labels retain
their existing treatment. The actual label seed count, the preregistered split, and the existing
oracle, utility, comparisons, gate inference and release order retain their existing definitions.

The SFT G.5 train/dev reader, that same source in the arms-frozen training and calibration,
and the gate's oracle and A2 fit must compute the same bins. On a declared Student-t node missing or
contradictory label metadata stops those consumers. The generic T0 SFT reader remains on its existing
schema. The changes apply before T1 SFT, arms freeze and any gate read.

## Recorded exclusions

| Node | STOP and release disposition |
|---|---|
| `autoresearch_fixedtokens` | STOP 3 and STOP 9 under R1-G5-NODE8-EXCLUDED. Record the prior audit-value exposure and redaction. |
| `mlgym_metamaze` | Wave-1 timing STOP under R1-G1B-TIMEOUT. R1-G5-METAMAZE-EXCLUDED records the sealed exclusion and no audits. The signed launch law was Student-t with ν = 5. |
| `gc7rc_etth1` | Sealed G5-DIV A node STOP in the wave-2 checks. The signed launch law was Gaussian. [Compute seal record](../reports/g5_t1_release_inputs_addendum_3_20261203/RECORD.md) |
| `gc7rc_forestcover` | Wave-1 timing STOP under R1-G1B-TIMEOUT. R1-G5-FORESTCOVER-EXCLUDED records the sealed exclusion, no audits, and no descriptive 1GC value. The signed launch law was Gaussian. [Compute seal record](../reports/g5_t1_release_inputs_addendum_4_20261203/RECORD.md) |

These four nodes contribute zero labels or soft targets. The [release checklist](../proposals/T1_TRAINDEV_RELEASE_CHECKLIST_20261202.md)
records their verified metadata.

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
exact split binding in both signed release receipts. The primary set consists of
seven sealed main nodes and Titanic. The pinned split v2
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
The companion [train/dev procedure](../proposals/T1_TRAINDEV_RELEASE_BINDINGS_DRAFT_20261130.md)
lists the approved note and spec digests for the main run and each of the four addenda,
the committed REL-T1-G1B and split bindings, and the future receipt fields. The
reviewed release ledger carries verified seals, the S13 deviation, the four STOPs
and the node-8 exposure disclosure. The train/dev build and receipt digests are
post-release outputs. The
resolver's frozen key set below is exact. The amendment's own final SHA-256 is calculated
over the final signed file before the author row is written. Keep T1 SFT, arms freezing
and the gate read pending until the published binding passes its checks.

```
frozen: true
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
signed_by: the author, PLAN §10 R1-G5-TAILS-PREREG-AMEND
frozen_utc: 2026-12-04T03:27:12Z
```
