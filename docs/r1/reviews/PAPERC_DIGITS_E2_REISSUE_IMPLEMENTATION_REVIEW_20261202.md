# Independent tier-E review of the Paper C E2 a02 implementation

Task `local/20261202-02`. Base `2874868c339024c10843b8c71a6b5fe7b5ecd00b`.
Reviewed candidate `b9421b1e9b660bbb7a3e19ec631eb1ed72ee28aa`.

Code-Commit: 68f3aa8d20dcdbaea1563f20f6a12a9f91c30be7
Spec-SHA256: 3c6eebbb193099589f72637e9989af2f584329a7b2e02a68f3e142a0d35d5d88
Verdict: ACCEPTED

## Findings and recheck

The initial `dcb70da1` candidate had two issues. First, the resource
window was checked before the charge journal write and sync. A watcher
revocation during that write could leave the dispatch admitted by an
out-of-date receipt. Commit `6b1636a8` checks again after the reservation,
retains the single conservative charge on refusal, and adds manager and
candidate fixtures that revoke during the write. A same-identity brief
hold can clear at that boundary without another reservation.

Second, a watcher that revoked on a confirmed change to an identity or
pin could leave the runner with a generic resource STOP. Commit
`68f3aa8d` adds a typed revocation marker and fixtures for protocol and
resource outcomes. The candidate note specifies that the marker is
omitted on admitted and hold receipts. Visible identity or pin changes
also fail closed. Commit `b9421b1e` binds the updated code and spec to the
unsigned note and records the post-reservation and typed-revocation
contract for Compute.

## Independent verification

- I read the signed `R1-PAPERC-E2-REISSUE-A` row, the desk card and the
  proposed route design. The published a01 authorization, spec, STOP
  metadata, design, analysis and both registry files match the base.
  The a02 spec retains the pinned route and runtime. All nine artifact
  digests match at the code pin and candidate. I recomputed the ordered
  60-root manifest and matched its hash. The two lower hard caps plus
  a01's published charges recover the signed stage caps exactly.
- I traced the pinned `run_real_campaign` call path at harness commit
  `a3fedbbd44309b3fdf99d853ad841b9ec2c299e2`. First and revised proposals
  reach the windowed manager. The explicit single-attempt policy and
  the llama.cpp client's disabled HTTP retries give one dispatch per
  claim. The default controller continues without verification calls.
  The candidate guard propagates past the harness worker-exception handler.
  Measured starts and per-seed audits reach a guarded single-seed dispatch.
  An independent in-memory LangGraph fixture propagated one injected
  `APIConnectionError` without a retry or proposal.
- The admitted identity stays fixed across heartbeats and holds. The
  runner rejects stale and invalid receipts and expired holds, waits
  at the next boundary during authorized recovery and discards an
  ambiguous in-flight manager reply. The cap guard records durable
  per-operation claims before dispatch. The STOP and seal preserve
  fixed-roster coverage and reconcile claimed operations to the
  completed-root accounting. The exclusive lock and fresh paths guard
  repeated attempt admission.
- I checked the exact unsigned note and both shell blocks with `bash -n`.
  The production gate checks the published a02 signature row, note and
  exact spec, accepted implementation review, accepted binding preflight
  and artifact hashes at one published snapshot. The preflight command
  checks the draft binding without claiming an attempt or dispatching work.
- Independent focused run at `b9421b1e` with the exact harness pin
  passed **32 tests** across `paperC/tests/test_e2_pilot.py` and
  `paperC/tests/test_e2_reissue.py`. `git diff --check` passed.
  The review used public metadata and synthetic fixtures. No sealed
  partition was opened and no live service, scheduler or worker was called.

The full-suite base/merge comparison, Compute's independently reviewed
supervisor and bound-route failure-injection preflight, and the separate
author launch signature remain required before production. This verdict
covers the Local implementation and exact unsigned candidate.
