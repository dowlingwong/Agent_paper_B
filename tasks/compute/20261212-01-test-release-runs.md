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
