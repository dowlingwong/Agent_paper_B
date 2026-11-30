# local/20261130-12 — D.3b frozen learned-controller engineering integration

for: coordinator

- **Base:** `4facbb96aaeaec7d0b07ec8c4e0c9cd43e38fac4`.
- **Delivery:** `local-20261130-12-d3b-a5-serialized-view` at `1f04fb8dc1aac340a3bc6b193fce8338b3c03572`.
- **Result:** A5 consumes the Track P causal serialization for fresh E1 and E2
  forecasts through G1, uses the frozen A5 logits temperature once, and
  reuses the E1 forecast for unchanged E2 proposals. A3 loads the pinned
  LightGBM checkpoint and non-inert temperature. The client retains progress
  through partial replies. G7 reconciles forecast and fallback events and
  refuses a share above 1% across admitted attempts.
- **Review:** Tier E initially NOT ACCEPTED at `c018a715fabda89d832eeabb6fbed93794cbcc25`.
  The independent re-check **ACCEPTED** `d667fc34598b9949ffed24a41dd53974d5a44677`
  for engineering integration after the G1 entry, frozen provenance and event parity fixes.
- **Tests:** 63 focused cases passed at the accepted code commit. The rev 7
  namespace checker passed all 160 verify seeds. Git diff checks passed.

## Full suite comparison

`python -m pytest -q -p no:cacheprovider -rfE r1/tests`, Python 3.12
and harness `9bb416805175149eb87b71f28d77530572aa4bce`, with LightGBM off
the path and a fresh `TMPDIR` for each sequential full run.

| Snapshot | Passed | Failed | Errors | Skipped | Subtests passed |
|---|---:|---:|---:|---:|---:|
| Base `4facbb96` | 4997 | 252 | 6 | 168 | 71 |
| Delivery `1f04fb8d` | 5012 | 251 | 6 | 168 | 71 |

**Zero new failure or error IDs.** The base-only failure
`r1/tests/test_t1_g5_job.py::test_job_stops_and_refusals` did not recur on the
delivery run. This unit did not change G.5.

- [Base failure and error IDs](20261130-12-full-suite-base-ids.txt), SHA-256
  `71ab1c779ffcc2d162dc04e4159a315c26ef12258fc0081b22aa115b952acab6`.
- [Delivery failure and error IDs](20261130-12-full-suite-tip-ids.txt), SHA-256
  `f9f9ceb78e878a4cc9ab9a8503dbba8972cbfe592ceb8eb797973e9851400f8c`.

## Bindings and next action

| Artifact | SHA-256 |
|---|---|
| Frozen rev 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Verify namespace checker | `62a13172b028b315c92719da5fed184f0bbaa23739d44971259fcc07d9f9f6d2` |
| Frozen artifact binder and loader | `becf436f990e8247da06342fc369ff77746b968aa4c428f2e3ba42f8fd74264c` |
| D.3 sidecar client | `dd35e2e687927d36253635bdfb17f0fc028c96ab7caacb78d48d2eb256ce813e` |
| G1 adapter | `ca3988810dc6a0b3e07cf78d13d1d4917c18563ca7a18595a452d7dde8a62c76` |
| G7 assembly | `b8fe95d9d92c63950ca9fe2a60c6c2dc9d5ce81eed958adf352d11fe77ff3e8c` |
| Engineering preflight and smoke handoff | `db06061f791d76e5169d0eb69b78c88ef02ad1bdc13b7c1651e6b5a9f25e289c` |
| Independent review | `61dfe34a6ff092b85ac97066bce84e64a1db8b05dc90c58917691b7bea4ab552` |

The original absent-prompt and calibration desk gap in
`local/20261130-11` is resolved at the engineering boundary.
The [preflight and smoke handoff](https://github.com/dowlingwong/Agent_paper_B/blob/1f04fb8dc1aac340a3bc6b193fce8338b3c03572/docs/r1/proposals/D3B_LEARNED_PREFLIGHT_20261130.md)
gives the callable G1 smoke entry and the read-only `check-learned` commands.
Compute completes `compute/20261130-05` and verifies the Ada host pairing and
both processes' loader dependencies before the same-job smoke. The author
settles §13 item 16 and the §6 transport disposition. The subsequent launch
unit binds the signed note, canonical rev 7, arms freeze and exact forecast
artifacts, the same-job endpoint and lease, and the operator's accepted-attempt
receipt. The G1 deployment CLI holds stage b pending that unit. No job
submitted and no label partition opened.

Decided alone to use the SFT serializer and frozen calibration functions
directly, retain a single HTTP exchange with progress during the entire reply,
and check fallback parity on selected sealed chunks. The coordinator publishes
reviewed changes to main.
