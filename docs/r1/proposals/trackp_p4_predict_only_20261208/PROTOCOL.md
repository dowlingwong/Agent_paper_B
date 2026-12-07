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
  manifests before parsing. G.5 uses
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
- The secondary Qwen bin-token analysis has its source checkpoint identities and exact
  readout rule in `INPUTS.json` at or before freeze. It is an additional descriptive
  analysis, outside the 13 prediction files. Its stage and applicable release govern any
  eventual readout. The two Qwen entries for this addendum use the selected linear heads.

## Ada resource estimate

Under the declared rosters, the upper sizing count is 5,760 T0 proposals
(8 nodes × 18 instances × 2 memory modes × 20 trials) and 1,920 T1 proposals
(8 nodes × 12 instances × 20 manager calls). Counting the four full arms plus
seven T0 folds and two disjoint T1 folds gives at most 37,680 forecast slots before
no-ops and missing proposal rows reduce the number of GPU forwards.

Use one RTX 6000 Ada lease per process and batch size 1. A planning rate of 0.25–0.75 seconds
per prompt gives 2.62–7.85 forward GPU-hours. Allowing five minutes of model setup per lease
and 25% contingency gives approximately 4.6–11.2 held device-hours. These are assumptions
pending accepted synthetic timing on the eligible host. Propose a 12 held-device-hour reporting
threshold under R1-NO-TIMEOUT. Take an idle suitable card first and retain the existing
memory-floor and occupancy checks. Report forecast count and per-arm held device-hours.
Submit nothing until the coordinator publishes the approved note and issues the Compute card.

## Handoff after publication

Set `CODE` to a clean checkout at the exact reviewed commit named by the signed note.
Set `REPLAY_ROOT` to the clean phase-2 caller checkout with the declared campaign staging,
`ASSETS` to its checked registry files and phase-1 tokenizer cache, and `AR_HARNESS_ROOT` to
the unchanged reviewed harness checkout. Stage the original artifacts under
`/data1/zli538/paperb_p4_phase2_20261206` with the table/index paths from `INPUTS.json`.
Use regular files at these paths. Reconcile existing attempt directories and job IDs before any
submission. Use the existing Ada account and runtime environment, with offline Hugging Face
access and the existing tokenizer cache.

```bash
PY=/data1/zli538/paperb_p4_20261127/venv/bin/python
ENTRY="$CODE/r1/scripts/htcondor/trackp_p4/p4_predict_only.py"
export AR_HARNESS_ROOT HF_HOME="$ASSETS/hf" HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
"$PY" -IB "$ENTRY" authorize
CUDA_VISIBLE_DEVICES="$GPU_UUID" "$PY" -IB "$ENTRY" predict --arm "$ARM" \
  --replay-root "$REPLAY_ROOT" --assets "$ASSETS" --harness "$AR_HARNESS_ROOT"
```

The authorize command reads only the checkout and publication metadata. On a refusal,
record the STOP without launching. For each of the 13 identifiers in `INPUTS.json`,
a fresh process writes a private `predictions.json` and a `complete.json` binding the
authority, model and input digests, predictions SHA-256, count and coverage verdict.
A failed attempt keeps its directory. Reconcile the journal and authorization before any retry.
Stop on missing coverage, any artifact mismatch, an invalid probability vector or resource
refusal. Verify the 13 matching completion receipts, rehash their prediction files and
seal the output tree on the data host. Publish aggregate counts, GPU-hours, job IDs and
digests only. Stage private prediction files, pins and PRE-SELECT values under the
arms-frozen artifact root. Record the approved inference code commit and each file hash.

The coordinator assembles and independently checks the full freeze. Test and evaluation
release still require their own signed decision binding that freeze. D.3b needs its
separate smoke and launch decision.

[runbook]: ../../runbooks/DEEPTHOUGHT_T0_ARMS_RUNBOOK_20261123.md#ii1-preconditions-any-failure-is-a-stop
[pins]: ../../reports/trackp_p4_arm_pins_20261207/ARMS_FREEZE_DRAFT.md
