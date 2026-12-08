# P.4 phase 2 arm pins and arms-freeze decision draft

Task `local/20261207-03` · published base `f2d018fff83039b6b3decc55ffd03cb4358ad92b`.

**Draft for coordinator assembly.** The signing proposal covers the P.4 portion of the arms-frozen
record. Publication follows assembly and verification of the full record, including the other arms,
constants and amendment bindings. Keep the existing read and launch boundaries in force.

## Proposed freeze text

Bind A5 to [Kev-4B pooled][primary], the reviewed full-grid choice from common uncalibrated
development predictions. It uses seed 0 at learning rate 0.0001 and temperature fitted on the
declared non-inert development rows. The selected checkpoint and temperature come from
`full/pooled/kev-4b-lr0.0001-s0/attempt-02`, one of the fresh attempts ratified by
R1-P4-PHASE2-RETRY-A. Preserve the first attempt as an infrastructure STOP.

Bind the other Kev base and the two Qwen controls from the full-population selection as
secondary arms under R1-ARMS-DECISIONS. The primary readout of each Qwen control is the fresh
LayerNorm plus linear head under R1-CONTROL-READOUT. The bin-token readout is a separate
secondary descriptive reporting row. Bind its exact readout definition, implementation digest and
source checkpoint pins at or before the arms-frozen record using the [predict-only inputs manifest][inputs].
The resulting row follows the applicable post-freeze release. The P.4 exports provide the Qwen
linear-head pins. Read A5 on the native Kev readout used for selection. Its reporting in the readout
comparison is descriptive.

Record the `suite:autoresearch` STOP for the preregistered leave-one-suite-out report under
R1-BX-D8-CONFIRM-V31 and the signed P.4 note. The admitted T1 roster has no autoresearch suite
after the node 8 exclusion. Retain the two descriptive MLAgentBench and MLGym fold arms required
by the freeze checker and their selected checkpoints. Record the P.4 learning curves as a secondary development diagnostic.
Use the full-grid selection for the primary arm and the corresponding fold selections for A5
in each computable fold.

## Pin roster

Each link points to a `trackp_p4_arm_pin/v3` file with one selected and calibrated grid run.
Fold companion pins retain the other calibrated Kev fit in each fold. The A5 fold entries use
the fold's `primary_kev` choice. The freeze identifiers use the consumer's `lono:` and `loso:`
spelling, while the P.4 receipts use `node:` and `suite:`.

| Population | Primary or fold A5 | Full secondaries or fold companion |
| --- | --- | --- |
| Full | [Kev-4B pooled][primary] | [Kev-0.8B pooled](full/kev-0.8b.json), [Qwen-0.8B sweep2_only](full/qwen3.5-0.8b-base.json), [Qwen-4B pooled](full/qwen3.5-4b-base.json) |
| digits_mlp | [Kev-4B sweep2_only](node-digits_mlp/kev-4b.json) | [Kev-0.8B sweep2_only](node-digits_mlp/kev-0.8b.json) |
| openml_breast_w | [Kev-0.8B sweep2_only](node-openml_breast_w/kev-0.8b.json) | [Kev-4B pooled](node-openml_breast_w/kev-4b.json) |
| openml_climate | [Kev-4B pooled](node-openml_climate/kev-4b.json) | [Kev-0.8B pooled](node-openml_climate/kev-0.8b.json) |
| openml_credit_approval | [Kev-4B sweep2_only](node-openml_credit_approval/kev-4b.json) | [Kev-0.8B sweep2_only](node-openml_credit_approval/kev-0.8b.json) |
| openml_ionosphere | [Kev-4B sweep2_only](node-openml_ionosphere/kev-4b.json) | [Kev-0.8B pooled](node-openml_ionosphere/kev-0.8b.json) |
| openml_sonar | [Kev-0.8B pooled](node-openml_sonar/kev-0.8b.json) | [Kev-4B sweep2_only](node-openml_sonar/kev-4b.json) |
| tabular_mlp | [Kev-4B pooled](node-tabular_mlp/kev-4b.json) | [Kev-0.8B pooled](node-tabular_mlp/kev-0.8b.json) |
| MLAgentBench | [Kev-4B pooled](suite-MLAgentBench/kev-4b.json) | [Kev-0.8B pooled](suite-MLAgentBench/kev-0.8b.json) |
| MLGym | [Kev-4B pooled](suite-MLGym/kev-4b.json) | [Kev-0.8B pooled](suite-MLGym/kev-0.8b.json) |

## Bindings and next decision

`data_sha256` binds the fold/variant training build manifest used in selection and calibration.
`best_manifest.sha256` binds the selected checkpoint's `stage_s/best/manifest.json`, as checked by
the D.3b binder. The [coordinator correction][card] supersedes the mapping stated in item 2 of the
original learning review's handoff instructions, under “What remains before the A5 artifacts bind into
the arms-frozen record.” The checkpoint-tree hash covers the sorted relative file paths and their
SHA-256 digests in the grid seal. The phase-2 temperature lives under the selected attempt's
`calibrated/` directory. The private checkpoint and temperature paths in the pin are relative to the
P.4 run root. The paths in `sources` are relative to the repository root.

The Ada host config and model registry match the signed data-caller snapshot. Staged file digests
come from that registry, which the launcher checks before a fit, and match the 72 published
learning-cell completion receipts for the same four models. Each pin includes a representative
receipt for its arm. This package verifies the private checkpoint identities from the reviewed
grid seal and calibration exports. Compute must verify the staged bytes when assembling the
full freeze record.

Verify the package with `shasum -a 256 -c MANIFEST.sha256` from this directory. Assemble the
A5-family PRE-SELECT records and prediction files for all 13 freeze entries under the
[predict-only package][protocol]. The primary and secondary arms cover the gate-source proposal
tables. Each fold covers its held-out nodes. This includes test proposal features and needs the
separate P.4 prediction signature. Freeze the resulting file hashes before requesting any test
label or evaluation release. The required proof checks and the single primary gate read follow the
signed plan. D.3b may proceed under either gate verdict after its accepted same-job smoke and
separate launch authorization.

[primary]: full/kev-4b.json
[card]: https://github.com/dowlingwong/Agent_paper_B/blob/e20ffa801dd334b26d5c05f7f6af209ca386f5b2/tasks/local/20261207-03-p4-arm-pin.md

[inputs]: ../../proposals/trackp_p4_predict_only_20261208/INPUTS.json
[protocol]: ../../proposals/trackp_p4_predict_only_20261208/PROTOCOL.md
