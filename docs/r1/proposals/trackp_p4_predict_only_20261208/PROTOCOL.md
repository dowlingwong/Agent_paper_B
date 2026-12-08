# P.4 phase 2 A5-family predict-only addendum

Task `local/20261208-01`. This is the desk package for the author decision required by
[II-P5][runbook]. The phase-2 grid selected and calibrated the models on released development
data. Its signed scope produced development predictions. This addendum proposes one
frozen-checkpoint inference pass for the 13 A5-family entries of the arms-frozen record.

## Proposal inputs and boundaries

- [INPUTS.json](INPUTS.json) pins the same Sweep 2 and G.5 feature tables as the phase-2
  data spec. Sweep 1 is used by the gate for repeat keys and is outside this inference roster.
  The P3 v2 manifest supplies instance assignments only. Full arms cover the eight T0
  nodes (including the WDBC sensitivity row) and the eight admitted G.5 nodes. A LONO
  arm covers its one T0 node. A LOSO arm covers the admitted nodes in its held-out suite.
  The existing autoresearch-suite STOP remains part of the freeze.
- Every proposal ID in those table populations gets 12 bins, including within-campaign
  duplicates, divergent trials and no-ops. No-ops get the deterministic inert vector.
  Non-no-ops use the pinned neutral prompt and the selected arm readout. Sweep 2 replays
  the declared campaign ledgers and root start configurations through the original phase-2
  caller's staging layout. It takes the prior campaign history and the current edit from
  that replay, and checks its features against the receipted proposal table. The published
  Sweep 2 EXTRACT manifest pins the campaign ledgers, root start configurations and mode
  manifests before parsing. The test-campaign ledgers include each proposal's own
  search-seed outcome (`val_score` or `parsed_metrics`, and `delta_vs_best`). Replay
  reads those outcomes when filtering rows and reconstructing subsequent history.
  The current prompt receives the current edit and prior history. The search-seed
  outcomes are distinct from the fresh-seed audit labels and evaluation values.
  See [Sweep 2 precondition 2][s2-basis], R1-S2-LABELS-TRAINDEV-RELEASE in
  [PLAN §10][plan] and the [A3 coverage precedent][a3]. G.5 uses
  D7-DIFF B from the assembled table and only earlier campaign rows for history. The
  receipt binds the realized prompt digest and the Sweep 2 campaign-file digests used.
- R1-G5-T1-TRAINDEV-SEALED-READER authorizes the reviewed protected train/dev assembly
  and integrity paths. R1-T1-LABELS-UNSEAL releases train/dev labels only.
  This addendum reads the previously assembled proposal tables and the declared T0
  campaign replay inputs. It has no G.5 sealed reader, label, test-release, or evaluation
  input. The use of test **proposal features** requires this addendum's signature and
  stays inside the data-host boundary. The exact prediction files and their receipts
  must be sealed and bound into the arms-frozen record **before any test label is unsealed**.
- The [pins][pins] bind the checkpoint tree, manifest, temperature and staged model
  files. The [PRE-SELECT records](preselect) are derived from the committed uncalibrated
  development selections and cover every pool/base candidate in the corresponding fold.
  The original temperature is applied on the 11 conditional non-inert bins exactly as
  in phase-2 calibration. No fitting, selection or calibration occurs in this pass.
- The two Qwen gate files use the selected linear heads. The runner also recomputes
  the native bin-token dot product from the belief state returned by the same forward
  pass. Each Qwen arm writes a private `qwen-bin-logits.json` with raw logits for
  rendered proposals and an explicit list of rule-inert IDs. The receipt binds that
  file before freeze. Later descriptive scoring applies an uncalibrated softmax in the
  declared bin order and uses the inert point mass for those IDs. Label and evaluation
  release decisions still govern that scoring.
- Before completing each of the four full arms, compare every pinned PRE-DUP phase-2
  development prediction by proposal ID. Verify the committed calibration receipt
  and its `predictions_sha256`, then compare with the staged calibrated probabilities
  from the original run on the data host. The runner refuses any non-development
  ID, missing reference ID, invalid vector or bin error above the signed tolerance
  (ceiling 0.001). Score the original primary dev IDs first in phase-2 proposal-ID
  order, in batches of 16 with the pinned model collation. Include rule-inert dev
  prompts in those batches, then apply their inert point masses. Score the remaining
  prompts separately. Record the reference digest, count and maximum error in the
  private receipt. The runner checks the inference modules byte-for-byte against
  the phase-2 caller before reading proposal features.

## Coverage and proposed Run II clarification

`INPUTS.json` binds [A3's committed per-population counts][a3] as the expected counts.
Each full arm covers 6,658 proposals. The seven LONO counts in roster order are
684, 596, 600, 585, 610, 637 and 684. The MLAgentBench and MLGym LOSO counts are 541
and 1,105. Each file must match its exact ID set and count.

For the coordinator's Run II handoff, the current II.2 `set(P) == ids($T2)` example
checks the Sweep 2 case. With T1 in the freeze, use the union of Sweep 2 and the
admitted G.5 proposal IDs for each full arm, or project that union onto the held-out
nodes for a fold. Check the ID set and the signed expected count in both cases.

## Ada resource estimate

The committed counts give 32,674 forecasts across the 13 arms. For one RTX 6000 Ada
lease per process, batches of 16 and the conservative 0.25–0.75 seconds per forecast
planning rate, this is about
2.27–6.81 forward GPU-hours before removing no-ops from the forward count. Add five
minutes of model setup per lease and 25% contingency for 4.2–9.9 held device-hours.
The planning assumptions are subject to accepted synthetic timing on the eligible host.
The roster sizing ceiling is 37,680 forecasts and about 11.2 held device-hours with
the same assumptions. Report at 12 held device-hours under R1-NO-TIMEOUT. Take an idle
suitable card first and retain the memory-floor and occupancy checks. Report forecast
counts and per-arm held device-hours. Submit after the coordinator publishes the
approved note and issues the Compute card.

## Development replay measurement before signature

### Kernel settings provenance

The primary Kev-4B uses the published L1 match (`8c982ea8…`). The other
three full arms use byte-for-byte copies of their `kernel-settings.json` files
from [Compute report 90][captures]. Each capture reproduced all 371 sealed
development logit rows bit for bit and matched the calibrated probabilities
with zero error. Each record binds the exact module-qualified names and Triton
launch parameters for the full and tail assignments, its checkpoint and
temperature, the dev-prompt digest and the sealed reference digests.
`INPUTS.json` binds all four settings files and all four selected raw
development-logit digests from the original phase-2 grid seal.

The capture run `trackp-p4-p2-a5-dev-replay-20261208-kernel-capture` is complete.
Its trace, lease and completion receipts remain with that run. Use the pinned
measurement below for the next three arms.

### Measure all four arms with the reviewed settings

After independent acceptance of the settings and Compute dispatch, measure the
three newly bound full arms as a development engineering check on Ada. The
completed, zero-autotune Kev-4B receipt in [Compute report 90][captures] remains
eligible for the four-arm measurement manifest because its settings binding and
dev inference are unchanged. Record the original commit and inputs digest for
that receipt and the new ones for the three new measurements. The published phase-2 note and release pins
supply the provenance of the existing train/dev SFT artefacts. This check is outside
the signed evidence grid and issues no gate forecast. The coordinator's Compute card
must bind the reviewed executable, scope and admission before either command.

For each full arm, use the existing selected fit's pinned phase-2 train/dev
`sft_data.json` and `rows.jsonl` on the Ada data host. The separate preparation
command projects the primary development prompts in the original order, checks
their membership against the pinned build and strips targets. It validates that the
source is the selected train/dev artefact. The ensuing inference mode reads only
this digest-bound dev-only projection and the corresponding hash-pinned calibrated
development probabilities. The CLI refuses a replay root in this mode. It never
reads either combined feature table, any test-campaign ledger, or the source SFT
rows file. Reconcile this run ID and each arm's attempt directory and job journal
before submission. It writes its private receipts under `trackp-p4-p2-a5-dev-replay-20261208-pinned`,
separate from the production prediction root. Publish only aggregate errors,
counts and receipt digests.

```bash
PY=/data1/zli538/paperb_p4_20261127/venv/bin/python
ENTRY="$CODE/r1/scripts/htcondor/trackp_p4/p4_predict_only.py"
unset PYTORCH_CUDA_ALLOC_CONF FLA_CACHE_MODE FLA_CONFIG_DIR
export PATH="/home/zli538/.local/bin:$PATH"
export AR_HARNESS_ROOT HF_HOME="$ASSETS/hf" HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 TRITON_PRINT_AUTOTUNING=1
"$PY" -IB "$ENTRY" prepare-dev-replay --arm "$ARM"
CUDA_VISIBLE_DEVICES="$GPU_UUID" "$PY" -IB "$ENTRY" predict --arm "$ARM" --attempt 1 \
  --assets "$ASSETS" --harness "$AR_HARNESS_ROOT" --dev-replay-only \
  --dev-prompts-sha256 "$DEV_PROMPTS_SHA256"
```

Publish a single measurement manifest for the four full arms. Each entry binds the
arm, the projection digest printed by preparation (`dev_prompts_sha256`), the
SHA-256 of that arm's measurement `complete.json`, its executable commit
and inputs SHA-256, `dev_prompt_sha256`,
`n_compared`, `max_abs_error`, the recorded settings digest and zero autotune
lines, and the card UUID and held device-hours from the
measurement. Check every entry against its source receipt and bind the SHA-256
of the manifest's exact bytes in the note.

The [completed bindable manifest][measurement] carries the aggregate values
from [Compute report 91][four-arm] with the four projection digests copied
from the corresponding hashed completion receipts. The pinned development
run compared 371 rows per arm with 0.0 maximum probability error, bit-identical
sealed logits and zero autotune lines for every arm.

Let `measured_max` be the largest of the four measured `max_abs_error` values.
Use `min(0.001, max(10 * measured_max, 0.0001))` as the signed tolerance and
record the margin `tolerance - measured_max`. A measurement above 0.001 is a
protocol STOP. A result at the ceiling gives zero margin and requires a
disposition before signature.

## Handoff after publication

Set `CODE` to a clean checkout at the exact reviewed commit named by the signed note.
Set `REPLAY_ROOT` to the clean phase-2 caller checkout with the declared campaign staging,
`ASSETS` to its checked registry files and phase-1 tokenizer cache, and `AR_HARNESS_ROOT` to
the unchanged reviewed harness checkout. Stage the original artifacts under
`/data1/zli538/paperb_p4_phase2_20261206` with the table/index paths from `INPUTS.json`.
For each full arm retain the selected cell's original `calibrated/predictions.json` at
its pinned run path for dev replay.
Use regular files at these paths. Reconcile existing attempt directories and job IDs before any
submission. Use the existing Ada account and runtime environment, with offline Hugging Face
access and the existing tokenizer cache.

```bash
PY=/data1/zli538/paperb_p4_20261127/venv/bin/python
ENTRY="$CODE/r1/scripts/htcondor/trackp_p4/p4_predict_only.py"
unset PYTORCH_CUDA_ALLOC_CONF FLA_CACHE_MODE FLA_CONFIG_DIR
export PATH="/home/zli538/.local/bin:$PATH"
export AR_HARNESS_ROOT HF_HOME="$ASSETS/hf" HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 TRITON_PRINT_AUTOTUNING=1
"$PY" -IB "$ENTRY" authorize
CUDA_VISIBLE_DEVICES="$GPU_UUID" "$PY" -IB "$ENTRY" predict --arm "$ARM" --attempt 1 \
  --replay-root "$REPLAY_ROOT" --assets "$ASSETS" --harness "$AR_HARNESS_ROOT"
```

The authorize command reads checkout and publication metadata. On a refusal, record
the STOP before launch. Each admitted process uses `<run>/<arm>/attempt-01` and writes
the lease receipt before the completion receipt. Attempt directories appear only after
the GPU class, free memory, visible UUID and occupancy checks pass. Preserve a resource
refusal in the launcher log and reconcile the preflight before using that attempt number.
An admitted failure preserves its directory and records its class. Only an infrastructure
STOP with verified card loss permits `--attempt 2` for the same arm after fresh admission
and reconciliation of the original job. A missing or ambiguous receipt requires a
disposition. There is no third attempt. A protocol STOP (including mismatched dev scores,
digests, coverage or invalid vectors) stays pending for the coordinator.

Each of the 13 arms forces the reviewed full or tail assignments for its own
base before a batch forward. The two Kev-0.8B LONO arms (breast_w and sonar)
use the Kev-0.8B settings. The other seven folds use the Kev-4B settings.
Each fold retains its own selected checkpoint and temperature. An unknown
Triton autotuner, a changed config, or any autotune log line causes a STOP.
After scoring and before writing predictions, check the process against all
cards and require its only CUDA context to be on the leased GPU. Receipts bind
the source, assignments, observed settings, trace digest and PID/GPU UUID.

The reproduction evidence covers the measured development shapes, including
`B=16, NB=7` for the Kev-4B full batches and `B=3, NB=2` for its tail.
Test-row and fold forecasts are outputs of the pinned configs. The phase-2
reproduction claim applies only to the four measured full-arm dev projections.
Record this scope in the arms-frozen record.

Verify the 13 matching completion receipts, the four dev replay checks and the two
Qwen bin-token digests. Rehash and seal the private output tree on the data host.
Publish aggregate counts, GPU-hours, job IDs and digests only. Stage the private
predictions, Qwen logits, pins and PRE-SELECT records under the arms-frozen artifact
root. The predict-only run directory is a sibling of the existing phase-2 output tree.
Use the exact arm identifiers, including colons in fold names.

Before assembling the freeze, rehash the measurement manifest against the signed
note. For each of the four full arms compare the manifest's `dev_prompt_sha256`
with `dev_replay.dev_prompt_sha256` in the matching sealed production
`complete.json`. Require equality and record both digests, the production receipt
digest and a PASS verdict per arm in the freeze evidence. A missing digest or
mismatch stops assembly. The four signed probability replay checks also must
pass.

The coordinator assembles and independently checks the full freeze. Test and evaluation
release still require their own signed decision binding that freeze. D.3b needs its
separate smoke and launch decision.

[captures]: https://github.com/dowlingwong/Agent_paper_B/blob/b6756738f83b17d48e83bada7322ae163e2b6bf0/docs/r1/reports/a5_pinned_dev_20261208/RECORD.md
[four-arm]: https://github.com/dowlingwong/Agent_paper_B/blob/63d61341f04db47f3b21f10bbca7a2e284479a60/docs/r1/reports/a5_four_arm_pinned_dev_20261208/RECORD.md
[measurement]: dev-replay-measurement.json

[runbook]: ../../runbooks/DEEPTHOUGHT_T0_ARMS_RUNBOOK_20261123.md#ii1-preconditions-any-failure-is-a-stop
[pins]: ../../reports/trackp_p4_arm_pins_20261207/ARMS_FREEZE_DRAFT.md
[s2-basis]: ../../reports/s2_audit_20261121/PRECONDITION2_20261122.md
[a3]: ../../reports/arms_t1_20261206/fit-summary.json
[plan]: ../../PLAN.md#10-open-decisions
