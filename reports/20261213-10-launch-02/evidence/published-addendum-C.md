# D.3c launch-binding addendum r2 — `d3c-smoke-20261213b` attempt 2 (draft for coordinator publication)

**Task.** `compute/20261213-10`. **Stage.** `d3c_smoke`, engineering only.
**Signed note.** `D3C_SMOKE_AUTHORIZATION_20261213.md`, sha256 `519ff57ea324680a3dac75a616ebb6a9dddc000df178e8e8347bc03f5ffb0440`.
**Launch commit.** `e277cf48dbfa0ea811329f457e19ee3ff13c19b7`; harness `100dd560a3819853aebe2d366eca581e0bd3014a`.
**Independent review.** `review-20261213-d3c-combined-claude` @ `fe1af60f34c5f1990ef1940524570ce9747be56d`.
**Supersedes.** `D3C_SMOKE_LAUNCH_ADDENDUM_20261213B.md` (sha256 `e0b87f6e…`) for attempt 2 only; the
signed note, launch commit, harness, review commit and pins are unchanged.

This addendum binds a fresh attempt `launch-02` after the attempt-1 infrastructure STOP. The
launch spec is `1a4cecbe333f12397c32b5a8fefd0b264a02e224d7088fc85b7b86cf8d292ff2` (attempt 2,
root `launch-02`); the runtime is `39839dfeb14f392fd789c20c5f4e9b50952949ba1f83b2c3855cafb30dc9e5cb`.
The only runtime delta is the sidecar argv's `--launch`/`--record` paths (launch-02 files; the
launch-01 files stay byte-identical) and the already-bound driver interpreter
`/home/dowling/r1_trackp/venvs/trackp-gpu/bin/python3` (lightgbm 4.7.0, NumPy 2.4.4, torch
2.6.0+cu124); the launch-spec `notes` record the same interpreter. The A5 base directory was
restored to exactly the 13 pinned files by moving `.cache/` to
`/home/dowling/r1_trackp/models/_d3c_cache_aside_20261213/` (never deleted; 13/13 rehash PASS).
`prior_attempts` binds the sealed `launch-01` STOP (`STOP.json`
`f65d58a19e031003bcf06c04a87f17e2a92369eee9bb5fa47594509d1145d489`, seal
`a1f287e18400cc92e4e462640105341b2d37b987724152e510f156be4e382b49`). No lease, sidecar,
campaign or protected read is part of this preparation.

```json
{
  "schema": "r1_d3c_launch_binding/v1",
  "note_sha256": "519ff57ea324680a3dac75a616ebb6a9dddc000df178e8e8347bc03f5ffb0440",
  "launch_spec_sha256": "1a4cecbe333f12397c32b5a8fefd0b264a02e224d7088fc85b7b86cf8d292ff2",
  "independent_review_commit": "fe1af60f34c5f1990ef1940524570ce9747be56d",
  "launch_id_and_fresh_attempt_root": "d3c-smoke-20261213b:/home/dowling/r1_tracks/d3c_smoke_20261213a/attempts/d3c-smoke-20261213b/launch-02",
  "driver_sha256": "d44cb10f11953c87c22d85747f6cb5ab3e1015dac29d8cf059fd46c3d046d0f4",
  "final_fixture_receipt_path": "/home/dowling/r1_tracks/d3c_smoke_20261213a/launch-binding/final-fixture-receipt.json",
  "final_fixture_receipt_sha256": "372092d7adcdd173507ad8239b7f5c9fef4387b0ca0866050e495dfbdf210205",
  "matched_suite_receipt_path": "/home/dowling/r1_tracks/d3c_smoke_20261213a/launch-binding/matched-suite.json",
  "matched_suite_receipt_sha256": "17a885080f8a1904e6166930cf69af78172ecaf519b9240a58d3a8e386b1374f",
  "prior_attempts_path": "/home/dowling/r1_tracks/d3c_smoke_20261213a/launch-binding/prior-attempts-v2.json",
  "prior_attempts_sha256": "d6ed968adebac0fd6172577bc001a9220547cd6297ba811cfddedee6b41aeb67",
  "paper_file_pins_sha256": "20ca7054b676f2f29fc8b2abc8c8e71b5128d5c8e7e58450e97bbd1e8d92a506",
  "harness_file_pins_sha256": "77475347dca9d73239a22fa0e83f28ded7e0751f1fd328495a745ba6ec56f4b2",
  "snapshot_policy_path": "/home/dowling/r1_tracks/d3c_smoke_20261213a/launch-binding/snapshot-policy.json",
  "snapshot_policy_sha256": "cf5a3d383edc08243e63a86901a9d65abf1632ec8b75f1bd9a8c55df785f19d9"
}
```
