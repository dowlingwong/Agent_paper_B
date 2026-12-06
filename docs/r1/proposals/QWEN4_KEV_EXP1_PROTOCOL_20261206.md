# Qwen4 and Kev immediate-edit forecast pilot

`local/20261206-04` · development only · base `1171f19f69f00b35d453e65c98d894f81dd9f47e`.

## Frozen comparison

Predict the immediate audited change of a logged Sweep 2 proposal from its
pre-execution state and edit. Compare Qwen4, the selected frozen Phase 1
Kev-0.8B and Kev-4B checkpoints, and the task's mean Sweep 2 training-label
distribution. Every model sees the same Track P v2 prompt projection and bin
order. Kev uses its native model wrapper with the selected Stage S weights
and a raw softmax at temperature 1. Qwen4 sees the same four prompt fields
in `teacher_messages` with numerical bin indices. The Track P serializer
applies a common history cutoff using its pinned tokenizer pool and verifies
replayed features against the receipted table. Only previous trials appear
in the history. The data engine joins audit targets and observed trial
deltas into separate scoring files.

Use [Qwen4 Q4_K_M GGUF][teacher] from `ggml-org/Qwen4-35B-A3B-GGUF`
revision `d41263c4956a3c8eaec6b6f3b7139b0f82fb7f2e`, text only. Verify each
part before serving:

| Part | SHA-256 |
| --- | --- |
| `Qwen4-35B-A3B-Q4_K_M-00001-of-00003.gguf` | `3541f3a49fa532033534566924d059f408365636fb0bb7e43743e3a1868e972c` |
| `Qwen4-35B-A3B-Q4_K_M-00002-of-00003.gguf` | `5adee87dac6970b651dae0221d822f8ffbe99f3dbd49b9f654c750ae091a0634` |
| `Qwen4-35B-A3B-Q4_K_M-00003-of-00003.gguf` | `70d8ede707bb6c36bdd91c3d728b76378e61a991177cdcc7b65bee70dde5f5e7` |

Use single-sequence requests with context 8,192, at most 256 generated tokens,
thinking off, greedy decoding, seed 20261206, no tools and no conversation
state. Use fresh requests for each row and one forecast attempt per row.
Compute records the exact serving build, command, effective settings and
GGUF checksums before collection. A label-free synthetic smoke verifies
thinking is off, the context has headroom, and all 12 bins can be returned
in a valid JSON array. Host transport/setup may be fixed before collection
and documented. A change to the pinned model, prompt or decoding protocol
requires the same review before dev scoring.

The machine predictions interchange is one JSONL record per attempt, either
`{"proposal_id":"…","probabilities":[…]}` or
`{"proposal_id":"…","invalid":"invalid_output"}`. The producer attaches the
ID from its request, through the same join for each arm. Other allowed failure
codes are `request_failed` and `truncated`. Require a bare JSON array of 12
finite values in [0,1] with sum within 0.001 of 1 from the teacher, renormalize
an accepted array once, and refuse malformed or truncated responses. The
canonical prediction interchange requires the sum within 0.000001. Report
invalid and missing forecasts as coverage losses. Duplicate or unexpected
IDs stop the scoring.

For each Kev arm use seed 0 at the selected Phase 1 learning rate,
with its Stage S best checkpoint and pointer temperature 1. This
chooses one of the three retained seeds by a rule independent of
its dev result. Follow the [successful Phase 1 seals][phase1] through
the job record and arm pin to the selected full-grid checkpoint.
Before forecasts, verify the pinned checkpoint tree, model manifest,
base and adapter/head bytes and use BF16 as in the Phase 1 Ada
configuration. Record the model and tokenizer identifiers in the Compute
receipt. Do not apply Stage S's separate fitted dev temperature.

## Prepare and freeze the roster

Stage only the published Sweep 2 train/dev release, the receipted Sweep 2 proposals
table and its audited replay index/ledgers, the pinned Sweep 1 v3
proposals table, and the bound metadata and Stage S rows for the exact two
Kev checkpoints. The release guard, P3 split hash, table digest and audited
index digest are checked before replay. The existing partition has 850
train and 422 dev label rows before exclusions. Restrict both rosters to
audited material proposals on the seven primary nodes. Report WDBC and
other ineligible rows in the exclusions sidecar. PRE-DUP excludes dev
proposals whose configuration-pair keys appear anywhere on a Sweep 1
or Sweep 2 training start. Also exclude dev keys present in either Kev checkpoint's
Sweep 1 fit or selection data. Group and resample starts by signed P3
instance ID, with memory modes kept together. Disclose any retained seed
identities also used by a Kev run after the exact proposal-key filter,
so the development readout can distinguish overlap of starts from overlap
of proposed configuration pairs.

The CLI takes each pinned Phase 1 seal directory, its extracted
`arm_pin.json` and the matching Stage S data directory. Extract only
`out/arm_pin.json` from the sealed `out.tar` for this preparation step.
The original job recorded hashes of `sft_data.json`, `rows.jsonl` and
the split identity, so a detached copy is admissible if those bytes
match. Both train and dev exposure are collected from all verified
rows, including `val_seen`. The output manifest binds the job and arm
pin, the exact chosen checkpoint and the exposure counts. A missing
or unverified data artifact stops preparation.

Run from the task checkout on the data host with the audited harness and
Track P tokenizer dependencies available:

```sh
python -m r1.c3.train.qwen4_pilot prepare \
  --release-root /work/dwong/s2_release_20261122/release_sweep2_traindev_v2 \
  --table /work/dwong/s2_audit_20261122/table \
  --paper-root /work/dwong/s2_audit_20261122/paper \
  --index /work/dwong/s2_audit_20261122/paper/results/r1/evidence/C3_sweep2_batch_s2ev-20261119-a/C3_sweep2_index_s2ev-20261119-a.json \
  --sweep1-table "$PINNED_SWEEP1_V3_TABLE" \
  --kev-08b "$KEV_08B_SEAL" "$KEV_08B_ARM_PIN" "$KEV_08B_SFT_DATA" \
  --kev-4b "$KEV_4B_SEAL" "$KEV_4B_ARM_PIN" "$KEV_4B_SFT_DATA" \
  --out "$FRESH_ROSTER_DIR"
```

Record the SHA-256 of `manifest.json` before model calls. The manifest
binds `train.inputs.jsonl`, `dev.inputs.jsonl`, `train.targets.jsonl`,
`dev.targets.jsonl` and `exclusions.jsonl`. Verify and transfer
only the input JSONL matching each inference job. The teacher training
predictions can be the first job. Keep the scoring targets on the data
host and hand off predictions by digest. No development data rows
or generated predictions belong on the public task branch.

## Score after independent acceptance

After the freeze, use `python -m r1.c3.train.qwen4_pilot score` with
`--roster`, `--roster-sha256`, `--qwen4`, `--kev-08b`, `--kev-4b`,
each arm's matching `--<arm>-sha256` from Compute's accepted receipt,
and a fresh `--out` file.
Use the existing unscaled Track P RPS and task train means. Score
all arms and pairwise differences on the all-arm valid intersection,
with per-task row/start denominators, missingness and the frozen
roster counts. Pooled scores weight rows equally. Equal-task scores
give each task with a paired comparison equal weight. Report any task
lost from the common valid intersection and interpret low coverage
as a limitation. For uncertainty use 2,000 within-task bootstrap
draws of whole search starts, joint across arms, seed 20261206 and
percentile 95% intervals. Interpret single-start intervals as having no
observable between-start variation. Report run-decision disagreement
at the common price of 0.1 times node noise and keep disagreement
conditional on both arms running using the same logged trial delta.
The scorer uses the existing prior-moment conversion, tau floor and
Bayes threshold. The keep check is descriptive and uses a trial delta
only after the forecasts have been fixed.

Compute supplies the independent run record, per-arm inference costs
and all prediction digests. Local provides the scored development readout.
Canonical arms, test labels, evaluation values and the gate are outside
this pilot's scope.

[teacher]: https://huggingface.co/ggml-org/Qwen4-35B-A3B-GGUF/tree/d41263c4956a3c8eaec6b6f3b7139b0f82fb7f2e
[phase1]: ../authorizations/TRACKP_P4_PHASE2_A5_AUTHORIZATION_DRAFT_20261130.md
