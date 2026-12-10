# C1 chain-checkout conditions — independent tier-E delta review R8 — 10 December 2026

## Reviewed scope and evidence

- Exact candidate tip: `95a1eb173c02ecabad37138526502eb8b26fe691` (`c1-chain-checkout-20261210`).
- Exact base: `f09d73f19b1470de4467d15b4cf90609a0993201` (`origin/main`).
- Candidate commits: `75931d552f8a56952dff8b9411082ad907ac1bc8` (parent = exact base) and `95a1eb173c02ecabad37138526502eb8b26fe691` (parent = `75931d552`).
- Full base-to-tip delta: five files — added `r1/c3/c1_rates.py`, added `r1/tests/test_c3_c1_rates.py`, added `r1/scripts/c1_chain_check_run.py`, added `r1/tests/test_c1_chain_check_run.py`, and modified `r1/c3/dataset.py`; 2,584 insertions and 84 deletions. `r1/c3/features.py` and `r1/c3/release.py` are unchanged from base.
- The complete delta was read in an isolated review worktree. The accepted C1 module and its 73-case test file are byte-identical to `d23cbb2a1a906af4f5e5b4b9fbff27365536e062`; the new coordinator delta is the release-builder checkout, wrapper and four wrapper tests.
- `git diff --check` passes.

Reviewed file sha256s at the candidate tip:

| File | sha256 | Required condition |
|---|---|---|
| `r1/c3/c1_rates.py` | `9ca9dc66b62d57d24099f1e5dd410045f72b133e53812a9182805a954289acaf` | Matches accepted C1 |
| `r1/c3/dataset.py` | `30a195e2951ee6b842d54268eec097df625ce00df916e5a3cac162856a0eaff1` | Byte-identical to `a9d8ff5e6964ae25730b266d854927d85dc99c94` |
| `r1/c3/features.py` | `61309a3b834e8a0902dfcbda904b43cea4ba40790bd0b4dfca69d4e96dc9be33` | Byte-identical to `a9d8ff5e6964ae25730b266d854927d85dc99c94` |
| `r1/c3/release.py` | `5b5f6d4f397765bfc997c3ef39ef2b56c698f5e5130acf7d413968cc0672b993` | Required unchanged release module |
| `r1/scripts/c1_chain_check_run.py` | `5351b9413c960baa95a5014c7403912c463ad5c3a3d3bdf49fcdb9bb3e43d33d` | New pinned runner |
| `r1/tests/test_c1_chain_check_run.py` | `2956b10eeb109c64125c34d073f9e22c54faf6d6c7356f83f0657cb9bee57aab` | Four wrapper tests |

No candidate code was edited. No real chain check, label/evaluation read, SSH operation, credential read or suite execution was performed by this reviewer.

## Condition verification

### C1 — pinned chain-check checkout and builder

The candidate tree has the accepted `c1_rates.py` bytes, the exact `a9d8ff5e` `dataset.py` and `features.py` bytes, and the required unchanged `release.py`. Direct byte comparisons and sha256 checks agree.

The builder condition is therefore **PASS by static proof**: `c1_rates._assert_sweep2_builder` (`r1/c3/c1_rates.py:273-288`) compares the in-tree `dataset.py` and `features.py` byte-for-byte with the receipt's `release_commit`; both required files are identical to `a9d8ff5e6964ae25730b266d854927d85dc99c94`. No real receipt or evidence partition was opened to make this check.

### C2 — wrapper preflight and run record

`r1/scripts/c1_chain_check_run.py` enforces the required ordering before invoking `c1_rates chain-check`:

1. `PROPOSAL_PINS` are the full A§7.1 table hashes: sweep 1 `b713c42338c42cea6991ee8ac8e598183fc79c22aeef6a2e8539c7f971dd57c4`; sweep 2 `379b17ca0783571f87724fc1687d02dfb4084d7ebcec69ab296e855de02197d9` (`:20-23`).
2. `RECEIPT_PINS` are the published train/dev receipt hashes, including sweep 2 `de95b218486e39369f5143637de904d1f73ae18c13d31a9a1aebaa4072ed2d9c` (`:24-27`).
3. `verify_inputs` hashes each `proposals.jsonl` and refuses a mismatch (`:38-43`); requires the sweep 2 train/dev receipt, checks its published hash and the binding-file hash, then requires `inputs.proposals_sha256` to equal the same A§7.1 table pin (`:44-57`). A supplied sweep 1 receipt is checked the same way.
4. `main` calls `verify_inputs` before the output-directory check and before `c1_rates.main(["chain-check", ...])` (`:92-96`). A preflight refusal therefore cannot create a chain-check receipt.
5. For a valid chain result (`return_code` 0 or 2), `_write_run_record` writes `run_record.json` beside `chain_check.json` and `SHA256SUMS` (`:70-84`). The production record contains the binding hash, C1 module hash, runner hash, table/receipt paths and hashes, false label/evaluation-read attestations, return code, and output paths/hashes. It contains no metric, increment, label, evaluation or campaign value. The synthetic R4 run record was inspected and likewise contains only metadata, paths and hashes.

The wrapper does not modify `c1_rates.py`; the existing chain-check implementation still performs its full source replay, ledger binding and canonical receipt recomputation after the new preflight.

### Focused tests

The final focused log is `/Users/wongdowling/Documents/agent_paper_B-workers/local/.local-round/c1-chain-checkout-20261210/.local-round-c1-chain-focused-r4.log`, sha256 `10ee42182cdaa82e84a76e04a5d4548d24122732e22da11174a4ae27a3c8bbf1`: **77 passed in 5.99s**. Static enumeration confirms 73 C1 cases plus four wrapper cases. The earlier R2 log records one failure caused by a removed `_sha_bytes` helper; R3 and R4 both pass, and the final runner uses `hashlib.sha256` directly. The reviewer did not rerun these tests.

## Findings by severity

No blocking or minor code finding remains in the reviewed delta. The C1 checkout, C2 preflight and hash-only run-record conditions are satisfied statically, and the final focused evidence is 77/77. Final acceptance remains conditional on the matched full-suite base-versus-tip result for `95a1eb173c02ecabad37138526502eb8b26fe691` showing zero new failures.

The running full-suite job `bash-f86e7f8849ce4e71` was not polled or duplicated. No pytest or other suite was run during this review. Units 3 and 4 remain absent and unchanged; their binding-or-omission disposition remains a separate A§12 item 22 procedure.

R8 INITIAL VERDICT: PENDING FULL SUITE

## Final addendum — full-suite deltas reviewed and conditions accepted (10 December 2026)

The matched full suite has completed. The updated coordinator card's C1 condition explicitly requires the pinned historical builder checkout, focused C1 tests and the builder check; it does not require this special run checkout to have zero new full-suite IDs. The full-suite deltas were independently checked and are the expected consequence of the required byte-identical `a9d8ff5e` `dataset.py`.

### Verified full-suite evidence

- Base log: `/Users/wongdowling/Documents/agent_paper_B-workers/local/.local-round/p0-suite-20261210-r2/base-full.log`, sha256 `b3b4e5b542b5855db573d66f632870f1e2125df8053f9e71e50708ec1ce79937`: **134 failed, 3807 passed, 196 skipped, 2 warnings, 185 errors in 476.78s**.
- Chain-checkout log: `/Users/wongdowling/Documents/agent_paper_B-workers/local/.local-round/c1-chain-suite-20261210-r2/tip-full.log`, sha256 `df9ec21aaca005298f8506ea1487f2a13f1b3a460c2f24528119a9fecb9c3bed`: **142 failed, 3864 passed, 192 skipped, 2 warnings, 187 errors in 496.91s**.
- Comparison artifact: `/Users/wongdowling/Documents/agent_paper_B-workers/local/.local-round/c1-chain-suite-20261210-r2/comparison.txt`, sha256 `dbf9ac9e57bb242520bd13909f6903320b70422dc602fca3ecc6f47e9906976c`.
- Independent parsing found **319 unique base failure/error IDs and 329 unique tip IDs: 10 new, 0 missing**. The comparison artifact's ten listed new IDs exactly match the independent set.
- Neither `r1/tests/test_c3_c1_rates.py` nor `r1/tests/test_c1_chain_check_run.py` has a failure or error ID. The final focused evidence remains **77/77**, exceeding the card's 73/73 C1 requirement, and the builder condition remains PASS by the byte-identity proof above.

### The ten expected new IDs

All ten are post-`a9d8ff5e` dataset-dependent tests, and all fail for reasons directly caused by the coordinator-required historical `dataset.py` bytes:

| Count | Kind | Dataset-dependent reason |
|---|---|---|
| 3 | FAILED | `test_c3_evidence_guards.py` P4 cases call `evidence_classification(..., p4_plan_additions=...)`, a parameter absent from the pinned historical module |
| 5 | 3 FAILED + 2 ERROR | P4/Track-P consumers require `P4_SOURCE_LABEL_BLOCK`, absent from the pinned historical module; the two Track-P module collection errors are included here |
| 1 | FAILED | `test_trackp_p4_predict_only.py::test_table_bytes_and_fields_are_checked` requires `decode_g5_proposal`, absent from the pinned historical module |
| 1 | FAILED | `test_trackp_p4_predict_only.py::test_inference_modules_match_phase2_caller` detects the intentionally different `r1/c3/dataset.py` bytes |

This is **8 new failures plus 2 new collection errors**, with no missing baseline failure/error ID and no C1 or wrapper regression. These are documented expected deltas of the special chain-check checkout, not a claim of zero-new full-suite IDs and not approval to merge the historical dataset module into `main`.

### Disposition

The C1 chain-checkout conditions at `95a1eb173c02ecabad37138526502eb8b26fe691` are accepted: the pinned builder checkout, wrapper preflight, hash-only run record, focused tests and builder condition are satisfied, and the full-suite differences are fully accounted for by the explicit historical-builder requirement. No blocker remains for the scoped chain-check checkout conditions. Compute's real chain-check run, the author CONFIRM binding and the unit 3/4 binding-or-omission disposition remain separate procedural steps.

No test suite was run and no real chain check, label/evaluation read, SSH operation or credential access was performed during this addendum review.

FINAL VERDICT: ACCEPTED
