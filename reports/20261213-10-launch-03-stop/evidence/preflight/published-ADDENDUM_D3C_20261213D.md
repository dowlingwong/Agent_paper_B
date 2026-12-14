# D.3c launch-binding addendum r3 — `d3c-smoke-20261213b` attempt 3 (published)

**Task.** `compute/20261213-10`. **Stage.** `d3c_smoke`, engineering only.
**Signed note.** `D3C_SMOKE_AUTHORIZATION_20261213.md`, sha256 `519ff57ea324680a3dac75a616ebb6a9dddc000df178e8e8347bc03f5ffb0440`.
**Launch commit.** `e277cf48dbfa0ea811329f457e19ee3ff13c19b7`; harness `100dd560a3819853aebe2d366eca581e0bd3014a`.
**Independent review.** `review-20261213-d3c-combined-claude` @ `fe1af60f34c5f1990ef1940524570ce9747be56d`
(the unchanged launch unit and pins; the attempt-3 binding is checked at Gate B and recorded by the coordinator).
**Supersedes.** `D3C_SMOKE_LAUNCH_ADDENDUM_20261213C.md` (sha256 `17430fcd…`) for attempt 3 only; the
signed note, launch commit, harness, review commit and pins are unchanged.

**Status.** Published by the coordinator on 14 Dec 2026 after Gate A (static path and hash walk, 45/45 PASS) and Gate B
(`review-20261213-d3c-combined-claude` @ `a371691ae9e5b9019e6cb548a1792d9fb656a895`, ACCEPT; this text carries its fix G-1).
**Basis of this retry.** Neither earlier STOP was an infrastructure loss under the signed note's §7 clause: both were
launch-binding or preparation defects found before any admission, campaign or model load, and neither produced an outcome. This
retry rests on the coordinator's authorization (R1-COORDINATOR-EXPERIMENT-AUTHORITY, PLAN §10 13 Dec (f); rows R1-D3C-LAUNCH-02
and R1-D3C-LAUNCH-03) and follows the note's retry procedure: all eight campaigns, same hardware class (TASL-2,
`GPU-4d623e76…`, RTX 4090), both earlier seals bound, fresh root. **launch-01** (2026-12-13T21:28:29Z) stopped 1 s after start in
`load_deployment`: the driver ran under the worker venv without `lightgbm`, and the A5 base directory held an extra `.cache/`
entry (moved aside, not deleted). **launch-02** (2026-12-13T22:41:28Z) stopped 12 s after start as described below. Held GPU time
counted across attempts so far: ≈2.1 GPU-h (TASL-7 proposer under the gpu0 lease since 2026-12-13T20:44:44Z; worker lease 0.11 s).

This addendum binds a fresh attempt `launch-03` after the attempt-2 binding-defect STOP. The
launch spec is `815c073400928d5573506ab3d9fdcf9c61f085cc9c9110aa67ef457ec6ae0afd` (attempt 3,
root `launch-03`); the runtime is `9b02cf104fe5a507033f16db4214322d7b7a1eabaddb7011b4cf0a399524113b`.
The launch-02 STOP was a binding defect, not an outcome: `runtime-02` passed `--launch` and
`--record` to the launch-02 files but its sidecar argv still passed the stale
`--runtime …/runtime.json` (`4f49be58…`, launch-01), so the sidecar's own pin check exited 1
before health, admission, service or model load. `runtime-03` repoints every path named by the
sidecar argv — `--launch` to `launch-03.json`, `--runtime` to `runtime-03.json`, `--record` to a
fresh `…-launch-03.json` intent, and a fresh ownership token — while the paper checkout, launcher,
pins, A5 deployment, worker runtime and worker argv stay byte-identical. `prior_attempts` binds
both sealed attempts in order: `launch-01` (`STOP.json`
`f65d58a19e031003bcf06c04a87f17e2a92369eee9bb5fa47594509d1145d489`, seal
`a1f287e18400cc92e4e462640105341b2d37b987724152e510f156be4e382b49`) and `launch-02`
(`STOP.json` `5a3cadd6b525ba14e3ce223eb288a9e133f4a03cdfe1baae00b0dbcd0d2e028e`, seal
`9b26a1f393c96c3ade97f4fb6f82eadfc5155b7c0c27514b5bc88c7c778c336e`). No lease, sidecar,
campaign or protected read is part of this preparation.

```json
{
  "schema": "r1_d3c_launch_binding/v1",
  "note_sha256": "519ff57ea324680a3dac75a616ebb6a9dddc000df178e8e8347bc03f5ffb0440",
  "launch_spec_sha256": "815c073400928d5573506ab3d9fdcf9c61f085cc9c9110aa67ef457ec6ae0afd",
  "independent_review_commit": "fe1af60f34c5f1990ef1940524570ce9747be56d",
  "launch_id_and_fresh_attempt_root": "d3c-smoke-20261213b:/home/dowling/r1_tracks/d3c_smoke_20261213a/attempts/d3c-smoke-20261213b/launch-03",
  "driver_sha256": "d44cb10f11953c87c22d85747f6cb5ab3e1015dac29d8cf059fd46c3d046d0f4",
  "final_fixture_receipt_path": "/home/dowling/r1_tracks/d3c_smoke_20261213a/launch-binding/final-fixture-receipt.json",
  "final_fixture_receipt_sha256": "372092d7adcdd173507ad8239b7f5c9fef4387b0ca0866050e495dfbdf210205",
  "matched_suite_receipt_path": "/home/dowling/r1_tracks/d3c_smoke_20261213a/launch-binding/matched-suite.json",
  "matched_suite_receipt_sha256": "17a885080f8a1904e6166930cf69af78172ecaf519b9240a58d3a8e386b1374f",
  "prior_attempts_path": "/home/dowling/r1_tracks/d3c_smoke_20261213a/launch-binding/prior-attempts-v3.json",
  "prior_attempts_sha256": "fa957de4643d2a1223e8448337cadd4ac97fabdec9a744a57f1954519caa2242",
  "paper_file_pins_sha256": "20ca7054b676f2f29fc8b2abc8c8e71b5128d5c8e7e58450e97bbd1e8d92a506",
  "harness_file_pins_sha256": "77475347dca9d73239a22fa0e83f28ded7e0751f1fd328495a745ba6ec56f4b2",
  "snapshot_policy_path": "/home/dowling/r1_tracks/d3c_smoke_20261213a/launch-binding/snapshot-policy.json",
  "snapshot_policy_sha256": "cf5a3d383edc08243e63a86901a9d65abf1632ec8b75f1bd9a8c55df785f19d9"
}
```
