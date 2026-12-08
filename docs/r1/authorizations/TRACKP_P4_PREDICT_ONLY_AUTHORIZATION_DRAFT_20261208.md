# Track P P.4 phase 2 A5 predict-only authorization draft

Task `local/20261208-01`. Approve the 13 frozen A5-family inference passes in the
[predict-only package][package]. The full-population arms are A5 (Kev-4B pooled, ratified
attempt 02), Kev-0.8B pooled, Qwen3.5-0.8B Base Sweep 2 only, and Qwen3.5-4B Base pooled.
The seven LONO arms hold out digits_mlp, openml_breast_w, openml_climate,
openml_credit_approval, openml_ionosphere, openml_sonar and tabular_mlp. The two LOSO
arms hold out MLAgentBench and MLGym. Each uses its selected checkpoint and temperature.
The two Qwen arms also seal the native bin-token logits from the same model forward passes.

Run on Ada (`ucrtasl`, account `zli538`) in the reviewed Track P venv, one RTX 6000 Ada
lease per process. Plan for 4.2–9.9 held device-hours at 32,674 forecasts. Report at
12 held device-hours under R1-NO-TIMEOUT. Admission requires the correct GPU class,
memory floor and visible UUID. An admission refusal leaves the attempt unused.
An admitted attempt stops on missing coverage, any artifact or inference-code mismatch,
an invalid vector, dev replay error over 0.001 in any of the four full arms, or card
loss. Use batches of 16 and the original phase-2 proposal order for the development
comparison. The signed tolerance must exceed the development measurement and be at
most 0.001. One fresh attempt per arm may follow a recorded infrastructure STOP with
verified card loss. Preserve both attempts and reconcile the job ID and receipt before repeating.
If the prior outcome is ambiguous, stop for disposition.

The input includes Sweep 2 search-phase ledgers for test proposals and the assembled
G.5 proposal features. Test ledgers contain search-seed outcomes used to reconstruct
campaign history. This stage uses neither fresh-seed audit labels nor evaluation values.
Seal the private predictions, Qwen logits and receipts before binding them into the
arms-frozen record. Test labels and evaluation values require separate release decisions
after the freeze.

```text
approved: false
run_id: trackp-p4-p2-a5-predict-20261208-a
code_commit: <reviewed executable commit on main>
inputs_manifest_sha256: 42b606768ab3ca975be4f0480760fd08db86ff669d1d70b7e32e86bc32762db8
scope: gate-source proposal features only; freeze before test label release
reporting_threshold_held_device_hours: 12
dev_replay_tolerance: <after the four-arm development measurement>
signed_by: <pending author>
```

The coordinator fills the reviewed executable commit, four-arm measured maximum
`<pending>`, measurement manifest SHA-256 `<pending>`, and positive tolerance margin
`<pending>`, then presents the exact note for the author's decision. After signature, publish the note at the path below and append
the decision under a dated author heading in PLAN §10. Use the SHA-256 of the published
signed note. Run `authorize` from the exact code checkout before any proposal feature
read for this inference stage.

```text
### <date> — P.4 phase 2 A5 predict-only authorization (author)

The author signs the reviewed P.4 phase 2 A5 predict-only addendum (<date and author
reply>). Run trackp-p4-p2-a5-predict-20261208-a at <reviewed executable commit> with
the bound inputs manifest and independent review <review commit>. Score the 13
frozen A5-family arms on Ada, including gate-source test proposal features. Verify
the four full arms against the phase-2 calibrated development probabilities and seal
the two Qwen native bin-token outputs with the 13 prediction files. Report at 12
held device-hours. Freeze these artifacts before any test label or evaluation-value
release.

| ID | Decision |
|---|---|
| R1-P4-PHASE2-A5-PREDICT-ONLY | Use the signed P.4 phase-2 A5 predict-only authorization `docs/r1/authorizations/trackp_p4_predict_only_20261208.md` (sha256 `<signed-note-sha256>`). |
```

[package]: ../proposals/trackp_p4_predict_only_20261208/PROTOCOL.md
