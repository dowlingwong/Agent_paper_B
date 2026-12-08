# Track P P.4 phase 2 A5 predict-only authorization reissue B

Task `local/20261208-04`. Run `trackp-p4-p2-a5-predict-20261208-a` at
`127898913820e203cf84acbc692bcd4817238ba7` ended in a protocol STOP. The Sweep 2
table source shadowed the kernel-settings source, so receipt assembly raised
`KeyError('sha256')` after scoring and before writing predictions, native logits
or completion receipts. Preserve the stopped attempts under their original run ID.
The 0.534046 held device-hours for the four production arms remain recorded with run A. [Original authorization][prior]
[Compute STOP record][stop]

This authorization covers a fresh run `trackp-p4-p2-a5-predict-20261208-b` at the
corrected code commit below. Run the 13 frozen A5-family inference passes in the
[predict-only package][package]. The full-population arms are A5 (Kev-4B pooled, ratified
attempt 02), Kev-0.8B pooled, Qwen3.5-0.8B Base Sweep 2 only, and Qwen3.5-4B Base pooled.
The seven LONO arms hold out digits_mlp, openml_breast_w, openml_climate,
openml_credit_approval, openml_ionosphere, openml_sonar and tabular_mlp. The two LOSO
arms hold out MLAgentBench and MLGym. Each uses its selected checkpoint and temperature.
The two Qwen arms also seal the native bin-token logits from the same model forward passes.
Every forward uses the reviewed full or tail FLA kernel assignment for its selected base,
bound in the inputs manifest. Every attempt records the assignment, source digest and
observed configs. An unknown tuner, a changed config or an autotune line causes a STOP.
The pinned replay checks cover the measured full-arm development shapes, including
`B=16, NB=7` and `B=3, NB=2` for Kev-4B. Test-row and fold forecasts are outputs
of the pinned settings. Record this scope at freeze.

Run on Ada (`ucrtasl`, account `zli538`) in the reviewed Track P venv, one RTX 6000 Ada
lease per process. Plan for 4.2–9.9 held device-hours at 32,674 forecasts. Report at
12 held device-hours under R1-NO-TIMEOUT. Admission requires the correct GPU class,
memory floor and visible UUID. An admission refusal leaves the attempt unused. After
scoring and before writing predictions, require the process to have a CUDA context
only on the leased GPU and record the PID and UUID.
An admitted attempt stops on missing coverage, any artifact or inference-code mismatch,
an invalid vector, dev replay error above the signed tolerance (0.0001; reviewed ceiling 0.001) in any of the four full arms, or card
loss. Use batches of 16 and the original phase-2 proposal order for the development
comparison. Set the signed tolerance to `min(0.001, max(10 * measured_max, 0.0001))`,
where `measured_max` is the maximum across the four development replays. Require
a positive margin before signature. One fresh attempt per arm may follow a recorded infrastructure STOP with
verified card loss. Preserve both attempts and reconcile the job ID and receipt before repeating.
If the prior outcome is ambiguous, stop for disposition.

The input includes Sweep 2 search-phase ledgers for test proposals and the assembled
G.5 proposal features. Test ledgers contain search-seed outcomes used to reconstruct
campaign history. This stage uses neither fresh-seed audit labels nor evaluation values.
Seal the private predictions, Qwen logits and receipts before binding them into the
arms-frozen record. Test labels and evaluation values require separate release decisions
after the freeze.

```text
approved: true
run_id: trackp-p4-p2-a5-predict-20261208-b
code_commit: eba246c2a8788a862f0577f4c9b5ad0622fac1a3
inputs_manifest_sha256: 1447c8793cdbbfe8055330a2b03d3b3ed010fe4e4abbbaf382d7bff461cbe50f
scope: gate-source proposal features only; freeze before test label release
reporting_threshold_held_device_hours: 12
dev_replay_measured_max: 0.0
dev_replay_measurement_manifest_sha256: b780654f529d48491fae8777585b140cfba05464d24d777a2e230afa926023f7
dev_replay_tolerance: 0.0001
dev_replay_tolerance_margin: 0.0001
signed_by: author, 8 Dec 2026, in the coordinator session: "签 A5 预测 -b：按修复审阅重签（code eba246c2，其余与 -a 相同）+ 推 main"
```

All four pinned development replays compared 371 rows per arm. Each reproduced the
sealed phase-2 logits bit for bit with zero autotune lines and maximum calibrated
probability error 0.0. The [measurement manifest][measurement] binds each full arm's
projection digest (`dev_prompts_sha256`), measurement
receipt SHA-256, executable commit, inputs SHA-256, `dev_prompt_sha256`, reviewed settings
digest and zero autotune lines. At freeze assembly, record equality between
that prompt digest and the same arm's production `dev_replay.dev_prompt_sha256` for all
four full arms. A missing digest or mismatch stops assembly.

After signature, publish the note at the path below and append
the decision under a dated author heading in PLAN §10. Use the SHA-256 of the published
signed note. Run `authorize` from the exact code checkout before any proposal feature
read for this inference stage.

```text
### <date> — P.4 phase 2 A5 predict-only reissue B (author)

The author signs the reviewed P.4 phase 2 A5 predict-only reissue B (<date and author
reply>). Run trackp-p4-p2-a5-predict-20261208-b at
eba246c2a8788a862f0577f4c9b5ad0622fac1a3 with the bound inputs manifest and executable
review <accepted-executable-review>. Score the 13
frozen A5-family arms on Ada, including gate-source test proposal features. Verify
the four full arms against the phase-2 calibrated development probabilities and seal
the two Qwen native bin-token outputs with the 13 prediction files. Report at 12
held device-hours. Apply the 0.0001 development replay tolerance and freeze these
artifacts before any test label or evaluation-value release.

| ID | Decision |
|---|---|
| R1-P4-PHASE2-A5-PREDICT-ONLY-B | Use the signed P.4 phase-2 A5 predict-only authorization `docs/r1/authorizations/trackp_p4_predict_only_b_20261208.md` (sha256 `<signed-note-sha256>`). |
```

[package]: ../proposals/trackp_p4_predict_only_20261208/PROTOCOL.md
[measurement]: ../proposals/trackp_p4_predict_only_20261208/dev-replay-measurement.json
[prior]: trackp_p4_predict_only_20261208.md
[stop]: https://github.com/dowlingwong/Agent_paper_B/blob/dd4844cab80b8006bd43b5f345f0ef257e871dad/docs/r1/reports/a5_predict_only_stop_20261208/RECORD.md
