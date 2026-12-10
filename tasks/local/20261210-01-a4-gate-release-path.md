# local/20261210-01 — P0 A4 and the offline gate: amendment, authorization, supplementary freeze, release checks

Author-approved work order (10 Dec, runbook §2 on main 76533ec88). D.3b and Step5 are closed. Governing rows: R1-A4-STAGED-FREEZE,
R1-BX-D9, R1-POSTFREEZE-READS-CHOICES, R1-STAGE-APPROVAL, R1-STEP-ORDER. **No test or evaluation label is read in this task.**

Deliver on task branches, each for independent review:
1. **A4 preregistration amendment draft** (A4 = Track X pick, zero-shot, isotonic-calibrated): what is frozen, the calibration data
   (authorized train/dev only), checker, record format, and the omission path if A4 is not frozen before release.
2. **A4 authorization draft** for the supplementary freeze (inputs, compute needed and where, outputs, hashes), for the author's signature.
3. **Executable supplementary freeze**: an A4-only arms-frozen assembler/checker in the style of `docs/r1/arms_frozen/C3_ARMS_FROZEN_20261208.md`
   (0d15df33 checker), dry-run on development data; state exactly which step needs Compute (inference/calibration host).
4. **Test-release binding**: `r1/c3/release.py` currently binds one arms-frozen record (L136/L165). Extend the test-release row grammar
   to bind both records (A3+A5 record 4818c70b… and the A4 supplementary record), or the signed A4 omission; plus a **release
   prerequisite checker** that lists and verifies every precondition (both records or omission, units 3–5 bound or omitted, unit-5 chain
   check committed, gate code pins) and refuses otherwise. Tests; full suite base vs tip.
**Prerequisite owners:** Local — items 1–4; Coordinator — reviews, bring the A4 amendment/authorization, the supplementary-freeze confirm
and the signed test/evaluation release to the author; Author — those signatures; Compute — A4 inference/calibration run if needed, then
the single preregistered gate read after release. Report blockers with the owner named; continue local/20261210-02 meanwhile.
