# D.3c launch-binding addendum r6 — `d3c-smoke-20261213b` attempt 4, launch-04c (final change set for Gate B)

**Task.** `compute/20261213-10`. **Stage.** `d3c_smoke`, engineering only.
**Signed note.** `D3C_SMOKE_AUTHORIZATION_20261213.md`, sha256 `519ff57ea324680a3dac75a616ebb6a9dddc000df178e8e8347bc03f5ffb0440`.
**Launch commit.** `c2bdf9aa8d2b6072f76d903c53140727d22e0ed5`; harness `100dd560a3819853aebe2d366eca581e0bd3014a`.
**Independent reviews.** `review-20261213-d3c-combined-claude` @ `5ec5761d29eebb8a5702499056a2e714a9a092c8`
(option A, CHANGES REQUIRED), `1b3900b44527a24871e2acc354c176b3da656e3a` (M-1 ACCEPT; driver
`83d68cce…`), `b5209768afb8e0b97af63b085d7ab7ee47bf5009` (revision B ACCEPT with L4-1..L4-3) and
`a3ab0f61` (consolidated pin-supersession fix ACCEPT; driver `95aeb575…`, sidecar `d62fa66a…`).
**Supersedes.** `D3C_SMOKE_LAUNCH_ADDENDUM_20261213D.md` (sha256 `7abcfb20…`) and the unpublished
addendum E2 draft. The signed note, harness, pins, launch id, hardware class and attempt-1..3 seals
are unchanged.
**Status.** Final change set for Gate B; not published. No worker lease, no sidecar, no campaign and
no protected read is part of this preparation. A fresh TASL-7 proposer is started under the `gpu0`
lease with the reviewed health adapter `02e74522…` immediately before this report; its attestation is
bound in `runtime-04c.json`.

**Basis of this retry.** `launch-03` stopped at the driver's real-sidecar fixture cross-check
(`STOP.json` `6c86e2f7…`, seal `19b6a505…`) before any admission, campaign or model answer. The cause
was a driver/evidence-binding defect: the driver at `e277cf48` compared the real call-21 runtime/A5
fixture with the focused call-20 synthetic/test-constant digests. The fix adds a separate
`d3c_launch_fixture/v1` receipt built offline from the same fixed E1 record call (21), runtime sigma,
A5 pin digest and host-pool tokenizer by a code path independent of the sidecar, and binds it here.
The driver first checks fixture identity (call index, record hash, sigma, model digest) and only then
compares the four byte digests. **The receipt guards against version drift and the wrong fixture, not
against defects shared by the builder and the sidecar.** Prior-attempt rows carry their own
`paper_commit`, which must be an ancestor of the launch commit; pins, harness commit and hardware
class stay equal.

**Consolidated pin supersession (R1-D3C-PIN-SUPERSESSION-2).** The signed note's
`r1/c3/d3c_smoke.py` pin `d44cb10f…` is superseded by `95aeb575913005ec4b42add79f16e74fbb2542b286e3b48ccb0fb0b07594b525` at `c2bdf9aa8d2b6072f76d903c53140727d22e0ed5`. The
sidecar launcher is revision B without the hard-coded paper commit and with a live-HEAD check:
`ac192057befe2d2ebf10f6af03e02ab121bc35cdcb901f18b1fc248de0106857` → `d62fa66a0885fd25458c41353fc7c4ef1f55115dfce509a3868a415f52dd5851`. The addendum's `pin_supersessions` map lists **only** the sidecar key,
with the exact `from_sha256`/`to_sha256` transition and the published PLAN row. The driver key is not
in `spec.pins`, so no driver supersession entry is needed. Every other pin, the harness, the A5
deployment, the worker runtime, the cgroup scope, the receipts and the prior attempts are unchanged.

**Preparation receipts at the launch commit.** The final-fixture receipt was regenerated at
`c2bdf9aa8d2b6072f76d903c53140727d22e0ed5` on harness `100dd560a3819853aebe2d366eca581e0bd3014a` (sha256 `4d80dc9747ea8fdc7471e36ea93496cc58048ad7586ec809ce59fe168778c340`);
the focused lanes passed with zero skips; the matched full suite (base `8d7b1a3e`, tip
`c2bdf9aa8d2b6072f76d903c53140727d22e0ed5`) has no new FAILED/ERROR id (receipt `a3d63c5436f8f73f34f179f53fec24362824336c254b7a128c858d5e0beb31eb`);
and the `d3c_launch_fixture/v1` receipt was rebuilt offline at the same commit with the trackp-gpu
interpreter on TASL-2 (sha256 `b5e55caedbfea2eb60a09ed1f7e9ec236b8e60b02b6345a24d90d3e285ceb31d`). No worker lease, GPU worker, sidecar start, campaign
or protected read was used.

**History.** `launch-01` (`STOP.json` `f65d58a1…`, seal `a1f287e1…`), `launch-02`
(`STOP.json` `5a3cadd6…`, seal `9b26a1f3…`) and `launch-03` (`STOP.json` `6c86e2f7…`, seal
`19b6a505…`) are bound in `prior-attempts-v4.json`, each with `paper_commit`
`e277cf48dbfa0ea811329f457e19ee3ff13c19b7`. The `launch-04` and `launch-04b` preparations stopped
before any attempt root was created (binding/pin defects); they are not prior attempts and have no
seal.

**Final binding.** The launch spec is `6bfa55f650f5efda08fe402b252394b19cd5fdd5291f142c7110bcb9aeeff4d3` (attempt 4, root `launch-04`); the runtime is
`4098dd5740d8e6b9446193258633095de81de0e84512641dd6f71acfc0e3f458`. The sidecar argv names `launch-04c.json`, `runtime-04c.json`, the fresh
`…-launch-04.json` intent, the clean `launch-04c/paper` at `c2bdf9aa8d2b6072f76d903c53140727d22e0ed5`, the accepted launcher
`d62fa66a0885fd25458c41353fc7c4ef1f55115dfce509a3868a415f52dd5851` and a fresh ownership token. The only paper pin that changes is
`r1/c3/d3c_smoke.py` (`95aeb575913005ec4b42add79f16e74fbb2542b286e3b48ccb0fb0b07594b525`).

```json
{
 "driver_sha256": "95aeb575913005ec4b42add79f16e74fbb2542b286e3b48ccb0fb0b07594b525",
 "final_fixture_receipt_path": "/home/dowling/r1_tracks/d3c_smoke_20261213a/launch-binding/launch04c/final-fixture-receipt.json",
 "final_fixture_receipt_sha256": "4d80dc9747ea8fdc7471e36ea93496cc58048ad7586ec809ce59fe168778c340",
 "harness_file_pins_sha256": "77475347dca9d73239a22fa0e83f28ded7e0751f1fd328495a745ba6ec56f4b2",
 "independent_review_commit": "a3ab0f61f58c5d6e904f7464e4081d607de523cb",
 "launch_fixture_receipt_path": "/home/dowling/r1_tracks/d3c_smoke_20261213a/launch-binding/launch04c/launch-fixture-receipt.json",
 "launch_fixture_receipt_sha256": "b5e55caedbfea2eb60a09ed1f7e9ec236b8e60b02b6345a24d90d3e285ceb31d",
 "launch_id_and_fresh_attempt_root": "d3c-smoke-20261213b:/home/dowling/r1_tracks/d3c_smoke_20261213a/attempts/d3c-smoke-20261213b/launch-04",
 "launch_spec_sha256": "6bfa55f650f5efda08fe402b252394b19cd5fdd5291f142c7110bcb9aeeff4d3",
 "matched_suite_receipt_path": "/home/dowling/r1_tracks/d3c_smoke_20261213a/launch-binding/launch04c/matched-suite.json",
 "matched_suite_receipt_sha256": "a3d63c5436f8f73f34f179f53fec24362824336c254b7a128c858d5e0beb31eb",
 "note_sha256": "519ff57ea324680a3dac75a616ebb6a9dddc000df178e8e8347bc03f5ffb0440",
 "paper_file_pins_sha256": "2a2864810e15c5ac7a3a1143862d09542386a153361f99765a070efe1514c327",
 "pin_supersessions": {
  "sidecar": {
   "from_sha256": "ac192057befe2d2ebf10f6af03e02ab121bc35cdcb901f18b1fc248de0106857",
   "plan_row": "R1-D3C-PIN-SUPERSESSION-2",
   "to_sha256": "d62fa66a0885fd25458c41353fc7c4ef1f55115dfce509a3868a415f52dd5851"
  }
 },
 "prior_attempts_path": "/home/dowling/r1_tracks/d3c_smoke_20261213a/launch-binding/prior-attempts-v4.json",
 "prior_attempts_sha256": "0f9d8f46ccf1301d071ed8175f710f99cfc76ece9f69cd8198669109adfec3e1",
 "schema": "r1_d3c_launch_binding/v1",
 "snapshot_policy_path": "/home/dowling/r1_tracks/d3c_smoke_20261213a/launch-binding/snapshot-policy.json",
 "snapshot_policy_sha256": "cf5a3d383edc08243e63a86901a9d65abf1632ec8b75f1bd9a8c55df785f19d9"
}
```
