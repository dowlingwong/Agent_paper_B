# D.3c X1 driver signature fix — independent review

**Task:** `local/20261213-08`  
**Candidate:** `local-20261213-08-d3c-x1-driver-signature` @ `9809c0d87187c68eabfda1cfacfb3306a48ed470`  
**Reviewer:** fresh agent `d3c-x1-reviewer` (did not write the unit)  
**FINAL VERDICT: ACCEPTED**

The reviewer checked the diff against combined tier-E review `90b3197e` and confirmed:

- X1 accepts the exact `d9adc780` draft after only `approved`, `signed_by` and `signed_utc` change; the three launch-bound fields remain `<pin>` and are resolved only through the note-hash-bound addendum.
- The real `signed_utc` lower bound is exercised by the regression: a current attestation passes and an attestation one second before signature is rejected while still inside the 24-hour age window.
- M1 requires a successful charged baseline and records outcome counts plus shortest run duration.
- M2 uses the pinned A1 prior in the fault stub.
- M3 marks summary and STOP records `ENGINEERING_ONLY` / `evidence_authority: false` and refuses output roots inside the paper checkout, harness checkout or node tree.
- The exact real-draft fixture differs only in the three signature fields; SHA-256 `a296fb092c9e7f64916dd334043be07f092a1f6a6cd6c7b2409242de70d7e700`.

Two test-only corrections were accepted after the first focused run: the fixture is copied byte-for-byte to `tmp_path` so the production protected-path guard remains intact, and the baseline-unit test stubs accounting only to isolate the new baseline guard. No production behavior changed.

## Verification

- Focused lane: **66 passed, 2 skipped**.
- All `r1/tests/test_d3c_*.py`: **202 passed, 3 skipped**.
- `git diff --check`: clean.
- No label, test-partition, evaluation-value or credential file was read; no host job was submitted.

The coordinator performs the final diff check and any launch-time matched suite under M9; this review does not authorize a smoke launch.
