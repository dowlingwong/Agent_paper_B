# D.3c code-diff sidecar smoke — prerequisite check

**Task ID.** `compute/20261210-02` — P1 D.3c code-diff sidecar engineering smoke.
**Base.** `76533ec88` (published `main`, 10 December 2026 work order).
**Status: PENDING — prerequisites are not met. No smoke was started, no host lease was taken, no job was submitted.**

The card asks for the prerequisite check first and a report of each missing item with its owner. This record is
that check. The engineering smoke itself is blocked; the task stays pending and is not reported as finished.

## Checks

| # | Prerequisite | Source | Result |
|---|---|---|---|
| 1 | G.5 released the node pair (`mlgym_fmnist` is in the signed T1 release) | smoke spec §Scope checkpoint; R1-D3-ORDER | **PASS**. T1 train/dev release `compute/20261206-07` is **PASS** (one attempt, no STOP); 703 released label rows across seven main nodes incl. `mlgym_fmnist`, plus addendum 1. `docs/r1/reports/t1_traindev_neg_inf_20261206/REPORT.md`. |
| 2 | Arms-frozen record available and the A3/A5 entries frozen | smoke spec; R1-D3B-UNCONDITIONAL | **PASS**. `docs/r1/arms_frozen/C3_ARMS_FROZEN_20261208.md`, merged at `3177f02d7`, file sha256 `4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178`. Contains the frozen A3 calibration/model pins and the A5 family. Its own `arms_freeze check` needs the arms artefact root and was not re-run on this Mac; the merged record was PASS at merge (`3177f02d7`). |
| 3 | D.3c pre-declaration binds the smoke: pins, roster, analysis and smoke receipt | pre-declaration draft | **MISSING / PENDING**. `docs/r1/authorizations/D3C_PREDECLARATION_DRAFT_20261130.md` (sha256 `588c7d6e19e2fd0e2e1e659a9d41851c1c4858b9a83751a8bd57cd8993d22b4a`) still has `<pending>` for `arms_frozen_record_sha256`, `g5_completion_and_cross_host_receipts`, `paper_and_harness_pins` (reviewed code-diff controller, runner and smoke), `analysis_sha256`, `smoke_receipt_sha256` and `signed_by`. Owner: **Local/Design** fills; **coordinator** publishes; **author** signs the separate engineering authorization. |
| 4 | Reviewed code-diff closed-loop units C1–C9 | scoping memo §2 | **MISSING**. `docs/r1/proposals/D3C_SCOPING_MEMO_20261127.md` lists every unit as absent from the published code: C1 controller hook in the v2-diff loop, C2 worker-run budget + call cap, C3 diff rule layer / A0 duplicates, C4 online T1 featurizer, C5 D.3c runner (TASL pair, leases, no resume, seal), C6 Y audit, C7 outcome table/accounting/analysis, C8 A5 sidecar placement on TASL, C9 seed-namespace check. No D3c implementation or runner branch exists on `origin`; `git ls-tree origin/main` has only the memo, the draft and the smoke spec. Owner: **Local** (code, with Compute for the run), tier E, each needs its own review. |
| 5 | Fixed fixture for smoke acceptance check 1 (parse/apply/no-op/duplicate/E1/verify/E2) | smoke spec acceptance 1 | **MISSING**. No D3c fixture on `main`; it is part of unit C1/C3 above. Owner: **Local**. |
| 6 | Sidecar adapter/head/calibration digests for the code-diff path | smoke spec pins | **MISSING**. `r1/c3/d3_sidecar.py` is the D.3b forecast client (`d3_sidecar_failures/v2`); the D.3b G9 desk check (`docs/r1/proposals/D3B_SIDECAR_CHECKS_20261130.md`) records that the A5 loader path still needs a reviewed wrapper and leaves §13 item 16 open. The D.3c code-diff sidecar identity is not bound. Owner: **Local/Compute**. |
| 7 | Seed-namespace validation against the complete current registry | pre-declaration; review `docs/r1/reviews/D3C_PREDECLARATION_DRAFT_REVIEW_20261130.md` | **MISSING / PENDING**. The tier-E review accepted the drafts but states the implementation still needs the check against the complete current namespace inventory and actual node seed mapping before signature. Owner: **Local**. |
| 8 | Host availability for the proposed placement: TASL-7 proposer, TASL-2 worker | smoke spec; R1-HOST-FREE | **AVAILABLE at a read-only snapshot, not reserved and not a smoke pass**. `2026-12-10T01:18:46Z` TASL-7: GPU 0, 24,564 MiB total, 48 MiB used, 0 % util. `2026-12-10T01:19:37Z` TASL-2: GPU 0, 24,564 MiB total, 353 MiB used, 0 % util. No lease was taken because the pins above are missing. |

## What the smoke still needs

The card's remaining steps ("implement with Local where code is needed" and "run the engineering smoke") cannot
start from published `main`: the controller/runner/analysis units and the bound fixture do not exist, and the
pre-declaration that must bind the smoke has six unfilled fields. Nothing was run, so there is no STOP and no
resource charge to report. The scene is not opened.

## Next action and owner

1. **Local** carries the D.3c code units (C1–C9) and the fixture through their tier-E reviews; **Compute** reviews
   the runnable parts and confirms the TASL lease/runtime path when a reviewed launcher exists.
2. **Local/Design** fills the D.3c pre-declaration pins (checks 3, 6, 7); **coordinator** publishes; **author**
   signs the separate engineering authorization.
3. **Compute** re-runs this prerequisite check at the review commit, takes the TASL leases only then, and runs the
   eight-campaign smoke in a fresh attempt directory.

**Decided alone:** wrote this prerequisite check on a separate task branch; took no lease and submitted no job.
