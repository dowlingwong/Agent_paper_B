# local/20261213-08 — D.3c X1 driver accepts the signed-note/addendum procedure

for: coordinator

**Task ID.** `local/20261213-08`  
**Base SHA.** `9fa56be7d4b95689790bacf5e1aba9b377b59c2e`  
**Deliverable branch.** `local-20261213-08-d3c-x1-driver-signature` @ `31d574636d58b815de6787d6174a93a0d761a32e`  
**Queue read.** `origin/coord/coordinator` `ce215874769c0c067f8530787735729a36bcc713`; `origin/main` `66cd5088c6a48c4cbc97874e597ecd0d9f673671`.

## Result (five lines)

- X1 is fixed: the driver accepts the real `d9adc780` draft with only `approved`, `signed_by` and `signed_utc` changed, leaves the three launch-bound fields as `<pin>`, and resolves them only from the note-hash-bound addendum.
- M1–M3 are implemented: successful charged baseline plus outcome/duration summary; pinned A1 prior in the fault stub; `ENGINEERING_ONLY` / `evidence_authority: false` in summary and STOP; output roots inside the paper checkout, harness or node tree are refused.
- Focused lane: **66 passed, 2 skipped**. All `r1/tests/test_d3c_*.py`: **202 passed, 3 skipped**. `git diff --check` is clean.
- Fresh-agent review: **FINAL VERDICT: ACCEPTED** (`d3c-x1-reviewer`); the review record is committed on the deliverable branch.
- No host job, lease, model run, label/test/evaluation read or smoke launch was performed. The launch-time matched full suite remains M9 under the coordinator's launch card.

## Deliverables and hashes

| Item | SHA-256 / commit |
|---|---|
| Base driver | `9fa56be7d4b95689790bacf5e1aba9b377b59c2e` |
| Final branch tip | `31d574636d58b815de6787d6174a93a0d761a32e` |
| `r1/c3/d3c_smoke.py` | `3ff4cbc5b6c9ec6bb00b3fc6716fd2a9dcefd1f1c3948224a92d77cd83fc7c38` |
| `r1/tests/test_d3c_smoke.py` | `48238ee834c485622013d4d698131de93f4ca83ce0eb281638e522b2e0598724` |
| Real-draft signed fixture | `a296fb092c9e7f64916dd334043be07f092a1f6a6cd6c7b2409242de70d7e700` |
| Independent review | `2cf9b998791789776d2ad75f729f09c05fb4828f0e7dc8f44a501b918e151e41` |
| Original draft `d9adc780` | `42927511a001016d4acd7fcebe3aac3fbd6908cb7a6560f856e1d88960255cc5` |

The fixture is byte-for-byte the original draft except for the three signature fields. Evidence logs are under `docs/r1/reports/d3c_x1_driver_fix_20261213/` on the deliverable branch.

## Tests

```bash
TMPDIR=<fresh> AR_HARNESS_ROOT=/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/harness-100dd560 \
  COPYFILE_DISABLE=1 PYTHONDONTWRITEBYTECODE=1 \
  OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
  <python> -m pytest -q -p no:cacheprovider -rfE \
  r1/tests/test_d3c_smoke.py r1/tests/test_d3c_smoke_harness.py r1/tests/test_d3c_runner.py \
  r1/tests/test_d3c_fixed_smoke_fixture.py r1/tests/test_d3c_per_call_integration.py
```

Result: **66 passed, 2 skipped**. The complete D3c glob then gave **202 passed, 3 skipped**.

## Review trail

Round 1 requested infrastructure-ordering and timestamp-regression fixes. Round 2 requested a pre-signature timestamp still inside the 24-hour window. Round 3 accepted. A final static check accepted the two test-only corrections made after the first focused run. No worker recheck loop was opened; the coordinator owns the final diff check.

## What happens next

1. Coordinator diffs this branch against the combined review's X1/M1–M3 scope and updates the smoke draft pins.
2. Writer incorporates X2/M4–M7; the coordinator assembles the signature packet.
3. At launch, Compute regenerates the final-fixture receipt and runs the M9 matched full suite against the exact launch commit. No smoke starts before its separate signature and launch card.

**Decided alone:** kept the fix scoped to X1 and small M1–M3 items; used synthetic fixtures only; preserved the production protected-path guard; submitted no live work.
