# local/20261207-04 — Gemma context pilot: classify a baseline infrastructure failure as infrastructure (development; code fix)

**Defect** (Compute STOP record `compute-20261207-03-gemma-retry-stop` @ cf64a810, manifest 42/42): attempt-01 `gemma4_31b-33210101-original-r1`
stopped at the **baseline** run (`s000_baseline`, worker cgroup join EACCES, outcome `infrastructure_failure`, 0 calls/executions/audits). The
campaign raised `V2DiffCampaignError` before any proposer call, so `_CampaignGate.before_call` never raised `_InfrastructureLoss`, and the
`except` in `r1/scripts/qwen4_cifar_pilot.py` (~L344–350) recorded `stop_kind: "review"`. `retry_record` (~L205–216) then refuses the
PROTOCOL-permitted infrastructure retry. The host-side cgroup fix is validated (preflight 17/17 and both sandbox smokes PASS in two roots).

**Fix (smallest change, with tests):**
1. Classify `stop_kind = "infrastructure"` when the stop happens after the ledger's latest charged or baseline record has outcome kind
   `infrastructure_failure` (i.e. the gate's `infrastructure_failed` state), not only when an `_InfrastructureLoss` is in the cause chain.
2. For the existing attempt-01 (already written as `review`), add a narrow, evidence-derived acceptance in `retry_record`: a predecessor
   with `stop_kind: "review"` is accepted only if its own pinned record shows `search.calls == 0`, no executed proposals, no audits, and its
   ledger's only record is the baseline with outcome `infrastructure_failure`. Do not edit the predecessor's `attempt.json`; the retry
   record names the derived classification and its evidence hashes.
3. Tests for both paths, including refusal when the predecessor made any call or the baseline failure was not infrastructure. Qwen4 Exp 3
   records stay as they are (completed; their pinned module hash is unaffected).
Full suite base vs merge; independent tier-E review. Then the coordinator re-admits with a new pinned commit and Compute relaunches
attempt 2 with a fresh preflight/smoke under the PROTOCOL (one infrastructure retry; both attempts' costs counted). Development only; no
canonical plan change; no test/evaluation access.
