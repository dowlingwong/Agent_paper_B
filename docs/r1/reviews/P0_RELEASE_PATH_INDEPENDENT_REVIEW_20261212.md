# Independent tier-E review: P0 release path and G.5 code-pin supersession

**Target.** `8d498bdc2a94da74360da5b11a5bdd257c4e3990`, tree `9bbb1629b9c92268ed79fe48f7218ba0864bdda6`, branch `local-20261212-01-release-path-supersession`.

**Published base.** `33e4625f6af8b04a4745f08508b0440cef783d47` (`origin/main` at review start), an ancestor of the target.

**Authority read.** Local task card `local/20261212-01`; A4 supplementary review §4; the signed post-freeze amendment and PLAN rows; the real C1 unit-5 CONFIRM row and committed chain-check evidence; the final candidate diff and tests.

**Execution limits.** No pytest or other suite was run. No candidate file was edited. No real label, evaluation value, protected partition, test release, or evaluation release was read or run. Checks were read-only inspection, `git diff --check`, hashes/JSON-shape inspection, and `py_compile` with its bytecode cache redirected outside the worktree.

## Checks performed

- `git diff --check 33e4625f..8d498bdc` passes; the published base is an ancestor.
- `py_compile` passes for `r1/c3/release.py`, `r1/c3/release_prerequisites.py`, `r1/c3/a4_freeze.py`, and the three changed test modules.
- The draft's implementation commit is `6a4c3bf774c0f4aea54358ca1f0c13af706ba1ca`; its code bytes are identical at the exact review tip. The draft digests match: `release.py` `4cb4667081a4968cc063f73652ac109294b83fbe44ef6063cfe9b3a34eb8fbd3`, `release_prerequisites.py` `f6ac319520cfd7b0fc129748f4088ba1cfa8d4a7ba1c62b44f3c15720b495a74`, `a4_contract.py` `8eebc6e83e28f28b9748796e79ea419fa0e3a183ec67077b5961e5c7a4070287`, and `a4_freeze.py` `c9bee210fc101a47ab00a8af769a690d7d3a1255599b81271ccb8e7b087cadc8`.
- The real C1 receipt has the expected top-level schema, 288 sweep-1 and 288 sweep-2 ledgers, 288 Git ledger bindings, 576 campaigns, all seven zero-valued failure counters, and the path/SHA-1/SHA-256 binding shape now accepted by `_valid_chain_input_bindings()`.
- The real receipt hash is `c96994c633c6fec6b4f4cfe101bf3b294215614b46cc5006ed19765b41789e02`; `binding-r9.json` hashes to `d17f4d22d1ef57aa903f6d0617b04b6a29b94b4071a62b02a4a8eaefbaf5092f`, matching the receipt.
- Current `dataset.py` (`60e8ac92…`) and `audit.py` (`efab80b2…`) differ from the signed chain receipt (`30a195e2…` and `31feb07a…`). The candidate's dependency comparison remains fail-closed on that drift; it does not silently accept the stale receipt.

## Findings

### High — the actual signed C1 chain checkout is rejected as unpublished

PLAN §10 `R1-POSTFREEZE-C1-UNIT5-CONFIRM` (`docs/r1/PLAN.md:2011`) explicitly names chain checkout `c1-chain-checkout-20261210` at `3c5d359779cd903bf1a280ca828fec8743137e49`. That commit is published as `refs/remotes/origin/c1-chain-checkout-20261210`, but it is intentionally not an ancestor of `HEAD` or `origin/main` (both ancestry checks return 1). The independent C1 reviews also describe this separate checkout as the required historical run tree.

The new live checker nevertheless requires the unit, chain, and sweep-2 commits all to be ancestors of both `HEAD` and `origin/main` (`r1/c3/release_prerequisites.py:253-259`). The sealed-proof checker repeats the main-line assumption by requiring the chain commit to be a strict ancestor of the test-row authority commit (`:856-857`). Therefore the real signed C1 prerequisite cannot pass even though its named branch is published and its file hashes are available. This is a permanent false refusal, not the intended dataset/audit drift STOP.

The synthetic fixture masks this by setting `chain_commit = unit_commit` on the synthetic main line (`r1/tests/test_c3_release_prerequisites.py:40,95-101`). The actual-shape test parses the real row and receipt but does not call `_c1_unit5_status()` or the proof path (`:331-348`), so it does not exercise this ancestry requirement.

**Required change:** preserve the signed branch/commit provenance for the separate chain checkout—capture the branch named by the signed row and verify the commit on that published ref, or equivalently verify the signed commit object and its bound file hashes without requiring main-line ancestry. Apply the same rule in live and sealed-proof validation. Keep the current dataset/audit drift refusal. Add a regression using a published side-branch chain commit, preferably exercising the actual signed row shape end to end.

### Medium — production validation does not bind the full receipt to the signed chain commit

`_c1_unit5_status()` verifies the signed unit code at `unit_commit`, dataset/release bytes at `chain_commit`, and dataset/features equality with the sweep-2 commit (`r1/c3/release_prerequisites.py:260-271`). It does not compare the receipt's complete `code_bindings` map—or even `c1_rates.py`—with `chain_commit`. `_chain_status()` instead compares the receipt with the current/test-row execution code (`:547-550`). The actual-shape test manually asserts `receipt["code_bindings"] == _chain_code_at(chain_commit)` (`r1/tests/test_c3_release_prerequisites.py:339-340`), but that assertion is not enforced by the production live or proof path.

In a future tree where current dependencies are reconciled with the receipt, a receipt whose signed chain-checkout provenance differs could pass. Bind the complete receipt dependency map to the signed chain commit in both live and sealed-proof validation, then separately enforce the intended current-execution drift policy.

### Low — remove/re-add attribution has no regression test

`_row_commit()` now walks canonical historical PLAN states and stops at the first absence after locating the current row (`r1/c3/release_prerequisites.py:155-174`), which addresses the prior raw-line/blame decoy issue and appears to choose the latest contiguous re-introduction. The fenced-decoy case is covered (`r1/tests/test_c3_release_prerequisites.py:323-328`), but no test removes and re-adds an identical canonical row. Add that cycle test so the intended latest-reintroduction commit cannot regress.

## Prior findings verified resolved

- The real `R1-POSTFREEZE-C1-UNIT5-CONFIRM` ID and prose grammar are now recognized.
- The real receipt's path/SHA-1 leaves and zero-valued failure counters are accepted.
- Historical dataset/audit drift is refused rather than silently treated as an omission, once the separate-checkout publication issue above is corrected.
- Live supersession validation now requires `implementation_commit == row["release_commit"]` (`r1/c3/release_prerequisites.py:1204-1205`).
- Supersession calendar UTC is parsed live (`:1206-1211`).
- The release HEAD must be an ancestor of published main (`:1160-1163`).
- A4 primary-record and staged/amendment/supersession/confirm ordering is enforced before the test row (`:1185-1193`).
- Sealed A4 publication metadata is compared with the confirmation row (`:1039-1043,1136-1137`).
- Both supplementary and omission routes have synthetic release-and-read end-to-end tests (`r1/tests/test_c3_release_prerequisites.py:471-500`), and failed prerequisites are tested not to open protected partitions (`:454-468`).
- The T0 review clause is checked literally, T1 shares the tuple, and all tuple components have mismatch coverage.

## Verdict

**CHANGES REQUIRED @ `8d498bdc2a94da74360da5b11a5bdd257c4e3990`.**

The candidate is fail-closed, but the actual signed C1 chain-checkout provenance is incompatible with the new main-line ancestry requirement. Correct that publication model, bind the full receipt to the signed chain commit, and obtain a new exact-tip tier-E review. This review does not authorize filling `code_review_commit` or signing/publishing the supersession.

## Re-check addendum — exact tip `7d4c33b6142c24aaf85506e1b9cca9c22bce7d2b`

**New target.** `7d4c33b6142c24aaf85506e1b9cca9c22bce7d2b`, tree `fecbbe94b8d0aee52c411533aed901f2580afe66`. Published base remains `33e4625f6af8b04a4745f08508b0440cef783d47`.

**Execution limits.** No pytest or suite was run. The worker reports 6 affected focused tests passed, followed by 2 corrected side-branch tests passed; the final matched base/tip suite remains the coordinator's merge gate. No candidate file was edited and no protected value was read.

### Verification of the prior findings

- **Separate chain-checkout publication — resolved.** `_published_chain_commit()` now requires `refs/remotes/origin/c1-chain-checkout-20261210` to resolve exactly to the signed chain commit and verifies the commit object exists (`r1/c3/release_prerequisites.py:231-239`). It is called in live validation (`:270`) and sealed-proof validation (`:869`), replacing the incorrect main-line ancestry requirement. The real ref resolves to `3c5d359779cd903bf1a280ca828fec8743137e49`, exactly as signed at `docs/r1/PLAN.md:2011`.
- **Full receipt-to-chain commit binding — resolved.** Live validation now requires the receipt's complete `code_bindings` map to equal `_chain_code_at(chain_commit)` (`r1/c3/release_prerequisites.py:551-552`), and sealed-proof validation repeats the equality (`:975-976`). Independent hashes of all ten files at `3c5d3597…` match the committed receipt map, including historical `dataset.py` `30a195e2…`, `audit.py` `31feb07a…`, and `release.py` `5b5f6d4f…`.
- **Dataset/audit drift remains fail-closed.** After the historical chain map is verified, `_chain_code_bindings()` still refuses the current execution/test-row dependency drift; the fix does not weaken that STOP.
- **Side-branch regression — resolved.** `_chain_evidence()` now creates a parentless side-branch commit with the same tree, publishes it only through `refs/remotes/origin/c1-chain-checkout-20261210`, and keeps `sweep2_release_commit` on the main line (`r1/tests/test_c3_release_prerequisites.py:36-46,98-104`). This exercises the separate-checkout publication model rather than masking it.
- **Remove/re-add attribution regression — resolved.** `test_row_commit_tracks_the_current_remove_and_readd_run()` adds, removes, and re-adds the identical canonical row and requires the re-add commit (`r1/tests/test_c3_release_prerequisites.py:334-340`). Together with the fenced-decoy test, this covers both prior attribution concerns.
- **Digest rebinding — verified.** The draft now names implementation commit `435a76aadbd0dc5dcffabb37964ed3feb527ff1e`; code bytes are unchanged through exact tip `7d4c33b6`. `release_prerequisites.py` hashes to `111993f4a9d437c5f12c0c34c306cd4d1b5f5f31059eba2b9de24041b8f2bb06`, matching the draft table and fenced block. The other pins remain unchanged and matching.
- **Non-suite checks.** `git diff --check` passes, the published base is an ancestor, and `py_compile` passes for the changed production and test modules.

### Remaining finding

**Low — one stale explanatory commit hash in the unsigned draft.** `docs/r1/proposals/C3_SWEEP2_G5_TAILS_CODE_PIN_SUPERSESSION_DRAFT_20261210.md:62` still says the pins were filled from `6a4c3bf77`. The authoritative draft table, fenced signature block, header, and proposed PLAN row all correctly use `435a76aad…` (`:3,25,45,57,66`). This is a non-blocking documentation nit: it does not alter any signed key, digest, or release check.

### Final verdict

**ACCEPTED WITH MINORS @ `7d4c33b6142c24aaf85506e1b9cca9c22bce7d2b`.**

This addendum supersedes the earlier changes-required verdict for this exact tip. The only later permitted candidate changes are (1) merging this review record and (2) filling `code_review_commit` in the unsigned supersession draft with the tip of `review-20261212-01-release-path-supersession` that contains this addendum. No production code, test, pin, or authority change is permitted under this acceptance. The matched full-suite gate and author signature still precede publication.
