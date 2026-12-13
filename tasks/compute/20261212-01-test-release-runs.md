# Compute 20261212-01 — P0: run the signed T0/T1 test releases (R1-S2/T1-LABELS-TEST-RELEASE, main 70ba7fce)

Signed: PLAN §10 "12 December 2026 (c)" (author) on main 70ba7fcee49eb864c6e2a22463c60bade2f50821; draft/run order:
docs/r1/proposals/C3_TEST_RELEASE_ROWS_DRAFT_20261212.md (43a13fdb…) "Before production" + "Run order after publication" — follow it exactly.
- Execution checkout: published main 70ba7fce (or a later published main that descends from it with the 11 supersession-pinned files, the 10
  C1 chain dependency files and c1_rates.py unchanged); `r1/c3/release.py` byte-identical to 7afb2cfc's; clean `git status`; fetch
  `origin/c1-chain-checkout-20261210` in every checkout that runs release or readers.
- Order: `test` stage for `sweep1` → `sweep2` (T0) → `g5` (T1, access-logged assembly within the signed T1 scope). Each run must pass its
  train/dev receipt + source-integrity checks and write its test receipt.
- ANY refusal: STOP that release, preserve the check/receipt, report; no retry without new authorization.
- Report per run: command, commit, receipt path + sha256, check results, timing. Print NO label/outcome values, no gate/C1 numbers. Do NOT
  run the gate read, C1 rates or any analysis — those are separate cards after both tiers' receipts exist (primary gate read ONCE).
- Evidence: receipts to git per the release writer's paths (or ~/PaperB_evidence/<date>/test-release/ with SHA256SUMS per the storage protocol).

## AUTHOR AUTHORIZATION — attempt 2 (12 Dec ~19:45, coordinator session, quoted in full)
"批准测试发布第 2 次尝试：sweep1 用已发布执行检出 70ba7fce 作 --paper-root、AR_HARNESS_ROOT 用审计 harness 6adf3859，其余不变；第 1 次 STOP 现场保留；随后按签署顺序跑 sweep2（T0）和 g5（T1），再遇拒绝即停并报告"
Execute now: keep the attempt-1 STOP scene untouched; fresh attempt 2 for sweep1/test with --paper-root = the clean published execution
checkout at 70ba7fce and AR_HARNESS_ROOT = the audited harness 6adf3859; everything else identical to attempt 1. Then sweep2/test (T0),
then g5/test (T1). Any refusal: STOP and report — no attempt 3 without new authorization.
**main is deliberately held at 70ba7fce while the releases run** (a new PLAN commit would make 70ba7fce ≠ published main and re-trigger
the attempt-1 refusal). If origin/main moves anyway before a run starts, STOP and report instead of running.
The coordinator records this authorization as a PLAN §10 row AFTER the three release runs finish. Report per run as the card says; print no
label/evaluation values.

## Coordinator tier-E record review (review-20261212-test-release-record-claude @ 38cb0232): ACCEPT WITH CONDITIONS — do now
- C3: report the run times (mtimes) and complete outputs of every diagnostic script that touched release_checks outside release()
  (e.g. diag_sweep2_legacy.py, the sweep1 diagnostic of report 256) — or state they never ran. Values must not be printed; PASS/hash/exception
  text only.
- C4: fix the commit typo in RELEASE_20261212.md (and report 267): 7afb2cfcb23b02f4… → 7afb2cfcb23f02f4d3f231df99e2b016446acc03; refresh SHA256SUMS.
- C5: replace the record's acceptance paragraph with "Acceptance: pending/per the author's ruling (PLAN §10 row R1-TEST-RELEASE-ATTEMPT-2)";
  cite the evidence by commit ad2c7837.
- New rule (author's "再遇拒绝即停"): ANY refusal — including your own invocation error — is a STOP and a report. No diagnostic scripts on raw
  blocks outside release() without a card line.
Push the corrected five files under docs/r1/reports/release_20261212/ on a branch from main 70ba7fce; the coordinator lands them with the PLAN row
in one push after the author's ruling. Main stays at 70ba7fce until then.

## 13 Dec (coordinator b0c505ad): attempt 2 COMPLETE — nothing to run
Three receipts sealed (5cdc1989… / ac08fce0… / 18f2fb90…), record c8d4a6e8. Do not rerun, resubmit or read any partition. This card closes
when the author rules and the coordinator pushes the record. Your next cards: compute/20261213-01, then compute/20261213-02.

## CLOSED 13 Dec: author ruling → PLAN §10 13 Dec (a) R1-TEST-RELEASE-ATTEMPT-2 (+ -DEVIATIONS, R1-GATE-RECEIPTS-AND-ARTIFACT-PUSH); record merged, main bad5a811.
