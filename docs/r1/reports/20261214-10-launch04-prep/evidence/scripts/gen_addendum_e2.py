#!/usr/bin/env python3
"""Render the D.3c launch-04 addendum E draft from a values JSON file."""
import json
import sys
from pathlib import Path

vals = json.loads(Path(sys.argv[1]).read_text())
out = Path(sys.argv[2])

block = {
    "schema": "r1_d3c_launch_binding/v1",
    "note_sha256": vals["note_sha256"],
    "launch_spec_sha256": vals["launch_spec_sha256"],
    "independent_review_commit": vals["independent_review_commit"],
    "launch_id_and_fresh_attempt_root": vals["launch_id_and_fresh_attempt_root"],
    "driver_sha256": vals["driver_sha256"],
    "final_fixture_receipt_path": vals["final_fixture_receipt_path"],
    "final_fixture_receipt_sha256": vals["final_fixture_receipt_sha256"],
    "matched_suite_receipt_path": vals["matched_suite_receipt_path"],
    "matched_suite_receipt_sha256": vals["matched_suite_receipt_sha256"],
    "launch_fixture_receipt_path": vals["launch_fixture_receipt_path"],
    "launch_fixture_receipt_sha256": vals["launch_fixture_receipt_sha256"],
    "prior_attempts_path": vals["prior_attempts_path"],
    "prior_attempts_sha256": vals["prior_attempts_sha256"],
    "paper_file_pins_sha256": vals["paper_file_pins_sha256"],
    "harness_file_pins_sha256": vals["harness_file_pins_sha256"],
    "snapshot_policy_path": vals["snapshot_policy_path"],
    "snapshot_policy_sha256": vals["snapshot_policy_sha256"],
}

text = f"""# D.3c launch-binding addendum r5 — `d3c-smoke-20261213b` attempt 4, revision B (candidate for Gate B)

**Task.** `compute/20261213-10`. **Stage.** `d3c_smoke`, engineering only.
**Signed note.** `D3C_SMOKE_AUTHORIZATION_20261213.md`, sha256 `{vals["note_sha256"]}`.
**Launch commit.** `{vals["paper_commit"]}`; harness `100dd560a3819853aebe2d366eca581e0bd3014a`.
**Independent reviews.** `review-20261213-d3c-combined-claude` @ `5ec5761d29eebb8a5702499056a2e714a9a092c8`
(option A, CHANGES REQUIRED) and `1b3900b44527a24871e2acc354c176b3da656e3a` (M-1 ACCEPT; the final driver
`83d68cce…`). Gate B on this attempt-4 binding is requested before publication; its commit is recorded by
the coordinator when the note is published.
**Supersedes.** `D3C_SMOKE_LAUNCH_ADDENDUM_20261213D.md` (sha256 `7abcfb20…`) for attempt 4 only; the
signed note, harness, pins, launch id, hardware class and attempt-1..3 seals are unchanged.

**Status.** Draft, not published. Prepared under the coordinator's 14 Dec ~05:30 "launch-04 preparation
go"; **no lease, no sidecar, no model load, no worker lease and no campaign** are part of this preparation.
The proposer attestation bound below is the last recorded `2a538b5f…` receipt (the proposer was released at
`2026-12-14T00:38:53Z`); it is refreshed on TASL-7 after Gate B ACCEPT and immediately before the launch, and
the runtime/launch/addendum hashes are then updated with that single change set.

**Basis of this retry.** `launch-03` stopped at the driver's real-sidecar fixture cross-check
(`STOP.json` `6c86e2f7…`, seal `19b6a505…`) before any admission, campaign or model answer. The cause was a
driver/evidence-binding defect: the driver at `e277cf48` compared the real call-21 runtime/A5 fixture with
the focused call-20 synthetic/test-constant digests. It was not an interpreter or tokenizer difference and
not a scientific outcome. The signed note's `r1/c3/d3c_smoke.py` pin `d44cb10f…` is superseded by
`83d68cce061b2e7d9c6a3cc79e85b8f4cec98d9c3621bda2eb5618ac52dbbd7d` at `{vals["paper_commit"]}`
(PLAN §10 14 Dec (b), R1-D3C-DRIVER-SUPERSESSION). The fix adds a separate `d3c_launch_fixture/v1`
receipt built offline from the same fixed E1 record call (21), runtime sigma, A5 pin digest and host-pool
tokenizer by a code path independent of the sidecar, and binds it by sha256 in this addendum. The driver
first checks fixture identity (call index, record hash, sigma, model digest) and only then compares the
four byte digests, so a mismatch names the wrong fixture instead of a generic digest error. **The receipt
guards against version drift and the wrong fixture, not against defects shared by the builder and the
sidecar.** Prior-attempt rows now carry their own `paper_commit`, which must be an ancestor of the launch
commit; pins, harness commit and hardware class stay equal.

**Gate A finding and candidate revision.** The prepared launch-04 binding passed Gate A's path and hash walk
but its sidecar launcher's own `verify()` refused with `wrong launch`: `runtime/d3c_sidecar_launcher.py`
(sha256 `ac192057…`) hard-codes `PAPER = e277cf48…`, the launch-03 commit. The launch-04 driver fix
requires launch commit `2bd42a46…`, so the launcher cannot start against it. This candidate copies the
launcher with only that one constant changed to `2bd42a46…` (new sha256 `42086633…`; one-line diff) and
repoints `runtime-04b` / `launch-04b` at it. The driver, harness, paper file pins, A5 deployment, worker
runtime, cgroup scope, receipts and prior attempts are unchanged. The new launcher and `launch-04b`
`pins.sidecar` require independent review and a coordinator launch-binding row before use; nothing was
launched.

**Preparation receipts at the launch commit.** The final-fixture receipt was regenerated at
`{vals["paper_commit"]}` on harness `100dd560` (sha256 `{vals["final_fixture_receipt_sha256"]}`); the
focused lanes passed with zero skips; the matched full suite (base `8d7b1a3e`, tip
`{vals["paper_commit"]}`) has no new FAILED/ERROR id (receipt `{vals["matched_suite_receipt_sha256"]}`);
and the `d3c_launch_fixture/v1` receipt was rebuilt offline at the same commit with the trackp-gpu
interpreter on TASL-2 (sha256 `{vals["launch_fixture_receipt_sha256"]}`), byte-identical to the option-A
receipt. No lease, GPU, model load, sidecar start, campaign or protected read was used.

This addendum binds a fresh attempt `launch-04` after the launch-03 STOP. The launch spec is
`{vals["launch_spec_sha256"]}` (attempt 4, root `launch-04`); the runtime is `{vals["runtime_sha256"]}`.
`runtime-04` repoints every path named by the sidecar argv — `--launch` to `launch-04.json`, `--runtime`
to `runtime-04.json`, `--record` to a fresh `…-launch-04.json` intent, the paper checkout to the clean
`launch-04/paper` at `{vals["paper_commit"]}`, and a fresh ownership token — while the launcher, pins,
A5 deployment, worker runtime, cgroup scope, hardware class and attempt-1..3 scenes stay byte-identical;
the only paper pin that changes is `r1/c3/d3c_smoke.py`. `prior_attempts` binds all three sealed attempts
in order, each with `paper_commit` `e277cf48dbfa0ea811329f457e19ee3ff13c19b7`:
**launch-01** (`STOP.json` `f65d58a1…`, seal `a1f287e1…`), **launch-02** (`STOP.json` `5a3cadd6…`, seal
`9b26a1f3…`) and **launch-03** (`STOP.json` `6c86e2f7…`, seal `19b6a505…`). No lease, sidecar, campaign
or protected read is part of this preparation.

```json
{json.dumps(block, indent=2, sort_keys=True)}
```
"""

out.write_text(text, encoding="utf-8")
import hashlib
print(json.dumps({"output": str(out), "sha256": hashlib.sha256(out.read_bytes()).hexdigest()},
                 indent=1, sort_keys=True))
