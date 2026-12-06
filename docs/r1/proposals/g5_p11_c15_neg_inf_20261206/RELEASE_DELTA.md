# T1 train/dev release package delta for the `neg_inf` reading

Task `local/20261206-03`, under R1-T1-DIVERGENT-READING-B. Proposed for review and one author signature. Continue using the 4 December signed release package and the separately published canonical-digest correction. The signed G.5 spec, launch note, addenda, split, tail-law amendment, sealed reader and existing release cells retain their original bytes and scope.

## Preflight substitutions

Use the new executable-diff base `<published-fix-commit>` and the C15 candidate-code manifest `<candidate-code-manifest-sha256>` that the author cell binds. Compare the candidate files and the executable paths listed in [SPEC.md](SPEC.md) against the published checkout. Replace the old coverage manifest and its digest in the 4 December package’s preflight with the independently accepted new coverage record’s copy and digest. Require both the accepted synthetic coverage against these candidate bytes and the carried-forward label-free metadata coverage. Confirm the original signed reader row digest and all eight canonical node-spec preflights, the exact roster, the split, both original and addendum note hashes, the tail-law amendment and absence of the T1 test-release row. Run the new metadata-only authority check from the checkout using the published executable base and accepted companion commit:

```bash
"$PY" -B docs/r1/proposals/g5_p11_c15_neg_inf_20261206/authority.py "$FIX_BASE" "$ACCEPTED_TIP"
```

The check binds the author cell to the C15 spec, this delta and the candidate-code manifest, then verifies the readings amendment against the original spec and note. Both assembly and release integrity load the same published amendment. The prior command’s main and Titanic note/spec arguments and preflight checks apply. The corrected 5 December driver’s direct assembly invocation and mandatory import and node-spec checks apply. Before dispatch, the coordinator and reviewer check the exact production package with the accepted coverage pins filled. The used attempt is preserved. The next attempt uses a fresh private output directory and a dedicated Compute card. A refusal stops the attempt and keeps its local record with private logs and sanitized reporting.

## Consumer audit

| Consumer | Amended row handling |
|---|---|
| Release and integrity | `verify_evidence` binds the same exact amendment, checks build provenance before replay and checks the regenerated table bytes and audit label block. `release` hashes the original bytes and uses `dataset.load_table` for proposal membership and partition join. `r1/c3/release.py` and the original signed release authority remain unchanged. |
| SFT and P.4 | `sft_data.load_table` accepts strict JSON and keeps the original file hashes. P.4 phase 2 decodes the verified G.5 rows through the shared `dataset.decode_g5_proposal` before fitting or rendering prompts. `serialize_t1`'s standalone table path gets the same numerical rows through `arms_freeze.load_table_rows`. Both render divergence in history as “no valid metric”. The generic sweep replay, SFT test replay and phase-1 test paths use T0 inputs. The signed `sft_data.py` loader returns wire rows to its callers. Future G.5 numerical callers must decode them through the shared helper after checking the original byte pins. |
| Gate, A0, A2 and oracle | `release.builder_source` uses `dataset.load_table`, which decodes `"-Infinity"` only on a campaign-divergent G.5 row and converts missing features back to NaN. A0 charges execution and does not keep. A2 and oracle still apply their execution decisions, and the keep comparison on −∞ is false. Gate outputs aggregate finite rewards and counts. |
| Audit labels and consumer targets | The audit label is paired from the separate label seeds and joins by proposal ID. The audit disposition can differ from the campaign’s. `labels.action_target` charges a run with no keep credit when Δ̂ is −∞. G.5 does not pass its table sentinel into the label or evaluation blocks. |
| D.3 analysis | `d3_analysis.load_table` reads its stage-specific terminal audit JSON, not the G.5 proposal table. The D.3b arm freeze uses training inputs through the same shared dataset reader. The D.3 constants fit reads only the signed T0 sweep-2 table. |

Record the R1-T1-DIVERGENT-READING-B choice and its timing in the manuscript’s deviations table. The author chose `neg_inf` after seeing campaign-level counts and before reading proposal values for this decision. The amended proposal JSON encodes negative infinity as the string `"-Infinity"` and missing numeric features as `null`.

## Proposed PLAN §10 author cells

Publish [READINGS_AMENDMENT_DRAFT.md](READINGS_AMENDMENT_DRAFT.md) at `docs/r1/authorizations/T1_G5_READINGS_AMENDMENT_20261206.md` with exactly two substitutions, `approved: true` and `signed_by: author`. Compute its final SHA-256 from the published bytes.

| ID | Decision |
|---|---|
| R1-G5-S8-READINGS-AMENDMENT | Amend R1-G5-SIGNATURE S8 under R1-T1-DIVERGENT-READING-B with the signed readings amendment `docs/r1/authorizations/T1_G5_READINGS_AMENDMENT_20261206.md` sha256 `<signed-amendment-sha256>`. The amended proposal JSON encodes negative infinity as the string `"-Infinity"` and missing numeric features as `null`. |
| R1-G5-P11-C15-NEG-INF | Under R1-G5-P11 and R1-T1-DIVERGENT-READING-B, authorize synthetic-only C15 re-coverage per `docs/r1/proposals/g5_p11_c15_neg_inf_20261206/SPEC.md` sha256 `<reviewed-SPEC-sha256>`, reviewed companions at `<accepted-companion-tip>`, executable-diff base `<published-fix-commit>`, candidate-code manifest sha256 `<candidate-code-manifest-sha256>`, and release-package delta sha256 `<reviewed-RELEASE_DELTA-sha256>`. Carry forward the accepted label-free metadata lane and require independent acceptance of the new synthetic execution before the exact production package review and any train/dev rerun. |
