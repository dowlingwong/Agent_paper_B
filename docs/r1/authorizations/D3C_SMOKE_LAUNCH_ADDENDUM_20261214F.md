# D.3c launch-binding addendum r7 — `d3c-smoke-20261213b` attempt 5, launch-05 (final change set for Gate B)

**Task.** `compute/20261213-10`. **Stage.** `d3c_smoke`, engineering only.
**Signed note.** `D3C_SMOKE_AUTHORIZATION_20261213.md`, sha256 `519ff57ea324680a3dac75a616ebb6a9dddc000df178e8e8347bc03f5ffb0440`.
**Launch commit.** `c2bdf9aa8d2b6072f76d903c53140727d22e0ed5`; harness `100dd560a3819853aebe2d366eca581e0bd3014a`.
**Independent review.** `review-20261213-d3c-combined-claude` @ `a3ab0f61f58c5d6e904f7464e4081d607de523cb` (consolidated pin-supersession fix ACCEPT; driver `95aeb575913005ec4b42add79f16e74fbb2542b286e3b48ccb0fb0b07594b525`, sidecar `d62fa66a0885fd25458c41353fc7c4ef1f55115dfce509a3868a415f52dd5851`).
**Supersedes.** `D3C_SMOKE_LAUNCH_ADDENDUM_20261214E3.md` (sha256 `19323800175b1f65221c98f42846a37b4fd52f55a0943289f2fb61ef41b54e3e`), which is unpublished. The signed note, harness, pins, launch id, hardware class and attempt-1..4 seals are unchanged.
**Status.** Final change set for Gate B; not published. No worker lease, sidecar, campaign or protected read is part of this preparation. A fresh TASL-7 proposer is started under the `gpu0` lease with the reviewed health adapter `02e74522…` immediately before this report; its attestation is bound in `runtime-05.json`.

**Basis of this retry.** `launch-04c` stopped in the first charged worker run's `preexec` (`STOP.json` `a22eb8f5…`, seal `5408cb73…`): the worker child could not join `…/d3c-smoke-worker-…scope/ar_…/cgroup.procs` with EACCES because the driver ran in `session-2145.scope` while the run cgroup was under `user@1008.service/app.slice/…`; their common ancestor `user-1008.slice` is root-owned. The sidecar loaded and passed the fixture; 0/8 campaigns, no admission, no model call. This is an infrastructure placement defect, not an outcome.

**Placement fix (option A, no pinned-file change).** The launch shell/driver now runs in a fresh delegated driver scope `d3c-smoke-launch05-driver-20261214a.scope` under `app.slice`; the 8 GiB worker cgroup is a fresh sibling delegated scope `d3c-smoke-worker-launch05-20261214a.scope` under the same `app.slice`. The common ancestor of the driver and every run cgroup is therefore the user-writable `app.slice`, which is what the join requires, while the driver and sidecar stay outside the worker's 8 GiB host-memory limit. `worker_cgroup_parent` and `own_pids` are rebound in `runtime-05.json`; the exact create commands are recorded there. Gate A now includes a live no-GPU fork+join probe that creates a throwaway child cgroup under the worker scope and forks a child through the SAME `isolation.join_cgroup_preexec` path; it passed.

**Preparation receipts at the launch commit.** The final-fixture receipt was regenerated at `c2bdf9aa8d2b6072f76d903c53140727d22e0ed5` on harness `100dd560a3819853aebe2d366eca581e0bd3014a` (sha256 `4d80dc9747ea8fdc7471e36ea93496cc58048ad7586ec809ce59fe168778c340`); the `d3c_launch_fixture/v1` receipt is `b5e55caedbfea2eb60a09ed1f7e9ec236b8e60b02b6345a24d90d3e285ceb31d`; the matched full suite (base `8d7b1a3e`, tip `c2bdf9aa8d2b6072f76d903c53140727d22e0ed5`) has no new FAILED/ERROR id (receipt `a3d63c5436f8f73f34f179f53fec24362824336c254b7a128c858d5e0beb31eb`). The checkouts `launch-04c/paper` and `launch-04c/harness` are clean at those commits. No worker lease, GPU worker, sidecar start, campaign or protected read was used.

**Limitation of the launch-fixture receipt.** The `d3c_launch_fixture/v1` receipt guards against version drift and the wrong fixture, not against defects shared by the builder and the sidecar.

**Gate B.** `review-20261213-d3c-combined-claude` @ `1663f1a0db5c2c35891e84d4422ef61a940def6d` ACCEPT (placement reading accepted: sibling delegated scopes under `app.slice`; worker 8 GiB cap, swap 0 and CPUs 0–7 kept; driver and sidecar outside the cap); fix F-1 (this limitation sentence) applied by the coordinator. Run the wrapper inside `tmux -L d3c-l05` (own PID `2125973`).

**History.** `launch-01` (`f65d58a1…`, seal `a1f287e1…`), `launch-02` (`5a3cadd6…`, seal `9b26a1f3…`) and `launch-03` (`6c86e2f7…`, seal `19b6a505…`) on `e277cf48…`, and `launch-04c` (`a22eb8f5…`, seal `5408cb73…`) on `c2bdf9aa…`, are bound in `prior-attempts-v5.json`. The `launch-04` and `launch-04b` preparations stopped before any attempt root was created and are not prior attempts.

**Final binding.** The launch spec is `6ffe7c3350388ed773a80bb043cc651538ff82f7591d04ea09dff9cb9dc4b838` (attempt 5, root `launch-05`); the runtime is `c857b71b4ccd04df12d9dc7f6d4d9433ba565cd8139eb9864224e224b9f0a594`. The sidecar command names `launch-05.json`, `runtime-05.json`, the fresh `…-launch-05.json` intent, the clean `launch-04c/paper` at `c2bdf9aa8d2b6072f76d903c53140727d22e0ed5`, the accepted launcher `d62fa66a0885fd25458c41353fc7c4ef1f55115dfce509a3868a415f52dd5851` and a fresh ownership token. `pin_supersessions` lists only the sidecar transition for attempts 1–3; attempt 4 already carries the launch pins.

```json
{
 "driver_sha256": "95aeb575913005ec4b42add79f16e74fbb2542b286e3b48ccb0fb0b07594b525",
 "final_fixture_receipt_path": "/home/dowling/r1_tracks/d3c_smoke_20261213a/launch-binding/launch05/final-fixture-receipt.json",
 "final_fixture_receipt_sha256": "4d80dc9747ea8fdc7471e36ea93496cc58048ad7586ec809ce59fe168778c340",
 "harness_file_pins_sha256": "77475347dca9d73239a22fa0e83f28ded7e0751f1fd328495a745ba6ec56f4b2",
 "independent_review_commit": "a3ab0f61f58c5d6e904f7464e4081d607de523cb",
 "launch_fixture_receipt_path": "/home/dowling/r1_tracks/d3c_smoke_20261213a/launch-binding/launch05/launch-fixture-receipt.json",
 "launch_fixture_receipt_sha256": "b5e55caedbfea2eb60a09ed1f7e9ec236b8e60b02b6345a24d90d3e285ceb31d",
 "launch_id_and_fresh_attempt_root": "d3c-smoke-20261213b:/home/dowling/r1_tracks/d3c_smoke_20261213a/attempts/d3c-smoke-20261213b/launch-05",
 "launch_spec_sha256": "6ffe7c3350388ed773a80bb043cc651538ff82f7591d04ea09dff9cb9dc4b838",
 "matched_suite_receipt_path": "/home/dowling/r1_tracks/d3c_smoke_20261213a/launch-binding/launch05/matched-suite.json",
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
 "prior_attempts_path": "/home/dowling/r1_tracks/d3c_smoke_20261213a/launch-binding/launch05/prior-attempts-v5.json",
 "prior_attempts_sha256": "72e5d632c2d788754baff08a80900830214c655e7674a0397db6e88557fd5fea",
 "schema": "r1_d3c_launch_binding/v1",
 "snapshot_policy_path": "/home/dowling/r1_tracks/d3c_smoke_20261213a/launch-binding/launch05/snapshot-policy.json",
 "snapshot_policy_sha256": "cf5a3d383edc08243e63a86901a9d65abf1632ec8b75f1bd9a8c55df785f19d9"
}
```
