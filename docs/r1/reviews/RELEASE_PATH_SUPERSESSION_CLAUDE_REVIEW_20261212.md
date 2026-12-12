# Independent tier-E review: release path and G.5 code-pin supersession (Claude)

Code-Commit: `d20e7f506c4c7e0d5f2ccc47c7d70f01c6d20e60` (implementation commit `435a76aadbd0dc5dcffabb37964ed3feb527ff1e`; branch `local-20261212-01-release-path-supersession`; base `origin/main` `33e4625f6af8b04a4745f08508b0440cef783d47`)
Verdict: **CHANGES REQUIRED — do not sign the supersession at `435a76aad`.** The code is fail-closed: none of 21 synthetic attacks released, and nothing here reads labels. But a dry run against the real main state shows that the first test release can never pass. Four defects cause this. Three are in `release_prerequisites.py`, so a signature now would pin bytes that must change.

Scope and limits: fresh clone, synthetic fixtures and metadata only. No label, evaluation value, protected partition, sealed file or host job was read or started. The dry run (§3) ran in a throwaway clone whose `origin` URL was set to a nonexistent path. It "published" by moving a local `refs/remotes/origin/main`. Nothing was pushed except this review branch. I wrote this independently of the worker review `98a9cce3`; I read that review only to check whether its commit can serve as `code_review_commit` (§2, B1).

## 1. What was verified and holds

- **Digests.** All eleven draft pins equal the bytes at `435a76aad` and at tip `d20e7f506`. `435a76aad..d20e7f506` changes only the draft and the worker review. Seven pins are unchanged from main. `release_prerequisites.py` is new on the branch. `release.py` is `4cb46670…` on the branch and `5b5f6d4f…` on main. `base_preregistration_sha256` (`aa1a961b…`) and `original_amendment_sha256` (`edcd696a…`) equal the files on main. The original amendment's `release_sha256` is `5b5f6d4f…`. The supersession replaces only `release_sha256` and adds `a4_contract_sha256`, `a4_supplementary_sha256` and `release_prerequisites_sha256`. It loosens no original pin.
- **No label read on this branch.** `release_prerequisites.py` reads only committed metadata through `_committed`, `_committed_at` and `git show`. `release()` now runs `check_prerequisites` and `check_prerequisite_proof` *before* it reads `proposals.jsonl` or `label_block.jsonl`, and before the `traindev` partition opens (the reads moved below the checks). D8 (`require_d8_confirmation`, also re-run inside `check_prerequisites`), the one-shot output directory, `_published_clean` (cited paths now include the A4, chain and supersession files), the integrity check and the HEAD-unchanged check are all retained.
- **Release-row grammar.** `row_pattern(tier, "test")` is a `fullmatch`. The A4 and supersession clause is all-or-nothing (`row_text` refuses partial arguments), and it is mandatory once `R1-A4-STAGED-FREEZE` is present. The row must bind the confirmed primary record `4818c70b…`. T0 and T1 must carry the identical eight-tuple (`_a4_cross_tier`). The generated clause is exactly the one in `A4_SUPPLEMENTARY_RECORD_CLAUDE_REVIEW_20261212.md` §4 (text in §5 below).
- **Ordering.** Before the test row, the live check requires the primary record to be committed and these rows to be introduced: STAGED, A4 amendment, supersession, A4 confirm and AUTH. Through `check_publication` → `_enforce_pre_release`, it also requires the record, host check, review, amendment, authorization, PRE-SELECT and supersession files to be committed. The sealed proof repeats all of this at the test-row commit.
- **Lock path.** `test_released` (which lifts `guard_raw_label_path`) now requires the row on published main *and* the full `check_prerequisites`. A test row published before A4 is confirmed therefore lifts no lock.

## 2. Blocking findings

**B1. `code_review_commit: 98a9cce3…` cannot pass `check_supersession`.** `a4_freeze.verify_code_review_commits` requires the review-only commit to contain exactly one review whose structured binding is fenced ```` ```json ```` with schema `r1_c3_independent_review_binding/v1`, an accepted verdict and `code_commit` equal to the implementation commit. The review's last non-blank line must also be `FINAL VERDICT: ACCEPTED…`. `P0_RELEASE_PATH_INDEPENDENT_REVIEW_20261212.md` meets none of these conditions: it has no JSON binding, it accepts tip `7d4c33b6` rather than `435a76aad`, and its last line is prose. Reproduced in the dry run: `A4FreezeError: A4 review commit lacks one accepted binding to the exact execution code commit`. Every partition read would also stop, because `prereg_frozen` → `maybe_check_supersession` raises. **Fix:** after the code fixes below, a tier-E review of the new implementation commit must be committed as a *review-only* child of that commit. It changes only `docs/r1/reviews/*.md`, carries the JSON binding and ends with the `FINAL VERDICT` line. That commit goes in `code_review_commit`. Note that this review cannot serve, because its branch descends from `d20e7f506`, which also changes the draft under `docs/r1/proposals/`.

**B2. The unit-5 chain receipt is compared to execution-head code, contradicting the signed C1 row.** On real data, `check_prerequisites` stops with `the unit-5 chain receipt binds stale or different audit code`. `_chain_code_bindings` requires the receipt's `code_bindings` to equal the bytes at the execution head for all ten `CHAIN_CODE_NAMES` (only `release` is exempt). But R1-POSTFREEZE-C1-UNIT5-CONFIRM signs a *separate* chain checkout (`3c5d3597…`). Its `dataset.py` is the sweep-2 release bytes (`30a195e2…`) and its `release.py` is `5b5f6d4f…`. Main had already moved before the chain check: `dataset.py` is `60e8ac92…` (commits of 29 Nov – 6 Dec) and `audit.py` is `efab80b2…` (`b03b8e01`, `4acf13ba`). The other seven modules are identical. No main-line execution head can satisfy this rule, so the release can never pass. The worker review kept this rule as "drift fail-closed", but no signed text requires it. The C1 row binds only the unit-5 bytes and the checkout's own hashes. `435a76aad` already adds the right check: receipt `code_bindings` must equal `_chain_code_at(chain_commit)`. **Fix (live and sealed paths):** keep the test-row→execution immutability of the ten modules. Then require receipt `code_bindings == _chain_code_at(chain_commit)` and require `c1_rates` at the execution head to equal the signed unit-5 hash. Drop the per-module execution-head equality and the `release` supersession exception, which becomes unnecessary.

**B3. The sealed proof requires the A4 amendment row to equal `amendment_row_text()` byte for byte.** The real `R1-A4-SUPPLEMENTARY-FREEZE` row carries the signed annotation `; accepted draft 13dce2d2… @ writer 28adcf51, header line only changed`. The live check (`_amendment_pattern`) allows it, but the sealed proof refuses: `the sealed A4 amendment authority row differs from the test row`. `release()` calls `check_prerequisite_proof` before it writes the receipt, so the release refuses. **Fix:** delete the exact-text comparison in `check_prerequisite_proof`. The `_amendment_pattern` fullmatch and the path/sha group checks that follow it remain. Add a regression with the annotated row, which `test_signed_amendment_row_allows_accepted_draft_annotation` already builds.

**B4. The sealed proof validates PRE-SELECT against a different node set than the confirmed record used.** The proof uses `primary["t0_nodes"]` ∪ T1 suites, which is 7 + 8 nodes. `a4_freeze.check_record`, which accepted the host check, uses `p3_split.T0_NODES` ∪ suites, which is 8 + 8 nodes. The confirmed `A4_PRESELECT_20261212.json` covers 16 nodes, including `openml_wdbc`. The primary record's `t0_nodes` omits `openml_wdbc`, although its `rule_arms` vectors include it. Result: `the sealed A4 PRE-SELECT is invalid: PRE-SELECT detail does not cover the signed node set exactly`. **Fix:** mirror `check_record` and use `set(p3_split.T0_NODES) | set(suites)`. Only node names were compared; no values were read. *For the author:* the A4 PRE-SELECT carries a per-node entry for `openml_wdbc`, a node outside the primary record's `t0_nodes`. This is consistent with the confirmed record and the gate's `wdbc_sensitivity` run, but it should appear in the A4 secondary-read report.

**B5. A real-shape dry run is required before signature.** The synthetic fixtures use the plain amendment row, synthetic node sets and a chain checkout whose code equals main, so they mask B2–B4. Before signature, run a dry run at the fixed implementation tip and record the result: a throwaway clone, a simulated signed copy plus the PLAN rows of §5, both test rows, then `release_row` → `check_prerequisites` → `check_prerequisite_proof` for T0 and T1 (method in §3). It must PASS on the real records with zero partition access. Add regressions for B2–B4 to `test_c3_release_prerequisites.py`.

## 3. Real-shape dry run (throwaway clone, no labels)

Setup: main `33e4625f` merged with `d20e7f506`. Signed copy = the draft with the `**Unsigned.**` header replaced and `signed_by`/`frozen_utc` filled. The §5 supersession row was added in a dated author section, then T0 and T1 test rows generated by `release.row_text` binding the real records. Throughout, "published" means a local `refs/remotes/origin/main` move only.

| Step | Result |
| --- | --- |
| `check_supersession` with `code_review_commit` `98a9cce3` | STOP (B1) |
| Same with a review-only child of `435a76aad` carrying a JSON binding | PASS; `prereg_frozen`, `check_amendment` and `release_pin_allowed` PASS |
| `release_row` T0/T1 (test) | PASS (real C1 row parsed; chain checkout verified on its published side branch) |
| `check_prerequisites` T0/T1 | STOP (B2) |
| Same, B2 patched in-process | PASS (units 3/4 omitted, unit 5 C1_CONFIRM, chain committed with pass=true, A4 supplementary, supersession bound) |
| `check_prerequisite_proof` | STOP (B3); after the B3 patch, STOP (B4); after the B4 patch, **PASS for T0 and T1** |
| `test_released` T0/T1 (unpatched) | `False` (fail-closed) |

So B1–B4 are the complete set of blockers that this path exposed.

## 4. Adversarial synthetic attacks (my own tests, outside the repo)

Every case started from the branch's passing supplementary world, then asserted that **both** `test_released(...)` is `False` **and** `release_row(writing=True)` + `check_prerequisites` raise a STOP. All 21 refused. The pytest tally is 20 passed, 1 failed, 0 skipped. The one "failure" is the D8 case. `test_released` returned `False` and `check_prerequisites` refused, but `analysis_guard.require_d8_confirmation` raises a bare `RuntimeError`, which is outside the exception classes my harness accepted (`ReleaseStop`, `PrerequisiteStop`, `A4FreezeError`). The refusal is real; see N2. The cases:

- Wrong A4 record sha in the test row.
- Wrong supersession sha in the test row.
- Synthetic (non-confirmed) primary record in the test row.
- Duplicate T0 test rows.
- A4 clause dropped while STAGED is present.
- Supersession row only in a non-author dated section.
- Confirm row only inside a fenced block.
- Duplicated supersession row.
- Missing supersession row.
- Confirm row added after the test row.
- Supersession row added after the test row.
- A4 record re-committed (same bytes) after the test row.
- Omission record published alongside the supplementary record.
- Pinned file (`a4_freeze.py`) drifted after signature.
- Uncommitted `release_prerequisites.py` bytes.
- Supersession bytes not on published main.
- Supersession text containing `approved: false`.
- Supersession key set with an extra key or a missing `release_prerequisites_sha256`.
- T1 row with a different A4 tuple.
- D8 confirmation row absent.

## 5. What the author signs (after B1–B5)

**Merge order.** Do not merge this branch to main before the signature. If `release.py` 4cb46670 reaches main without the signed row, two things break:

- `release_pin_allowed` sees a changed `release.py` with no supersession. Every receipted reader (`open_partition`, which `release_row(expected=receipt)` uses) then STOPs. That covers C1, the P.4 SFT data and A4/D3 train/dev reads.
- `prereg_frozen` → `_g5_tails_prereg` raises `the G.5 tail-law amendment does not bind r1/c3/release.py`, which affects `arms_freeze` and every new release.

These stops are fail-closed, but they halt all train/dev work. Merging *after* the signature is not possible either: `check_supersession` needs the implementation and review commits to be ancestors of `origin/main`. Publish everything in **one push**, with commits in this order:

1. Merge the fixed implementation commit together with its review-only binding commit.
2. Add the signed copy.
3. Add the PLAN row.

Test-release rows come later, in their own signed push. After the signature, any edit to the eleven pinned files stops **all** partition access until a new supersession is signed. That includes `sft_data.py`, `labels.py`, `arms_freeze.py`, `a4_freeze.py` and `release_prerequisites.py`.

**Signed-copy path:** `docs/r1/authorizations/C3_SWEEP2_G5_TAILS_CODE_PIN_SUPERSESSION_20261212.md`. Requirements:

- The literal strings `**Unsigned.**` and `approved: false` must not appear anywhere in the copy. The checker does a whole-file substring test, so the draft's header and any prose quoting them must go.
- The signature block must be the file's last fenced block.
- The block has exactly the 18 keys of the draft block.
- `implementation_commit` and `code_review_commit` per B1.

**PLAN row `R1-G5-TAILS-CODE-PIN-SUPERSESSION`.** Generate it with `a4_freeze.supersession_row_text(path, sha256, implementation_commit)`. The sealed proof requires this exact text. It must sit in a dated author section of §10. Shape, with the two values filled from the signed copy and the fixed commit:

```text
| R1-G5-TAILS-CODE-PIN-SUPERSESSION | Use the reviewed and signed G.5 release-code pin supersession `docs/r1/authorizations/C3_SWEEP2_G5_TAILS_CODE_PIN_SUPERSESSION_20261212.md` (sha256 `<SIGNED_COPY_SHA256>`) with implementation commit `<IMPLEMENTATION_COMMIT>` under R1-A4-STAGED-FREEZE. Apply its effective code pins to all prospective partition access and release execution, including both the A4 inclusion and omission routes. Continue to bind the original G.5 tail-law amendment for the scientific specification and historical receipts. Test and evaluation release require their own signed rows. |
```

**Test-release rows (later, both tiers).** Insert this clause after the primary-record clause. Both tiers carry the identical tuple, and the release step is cited `@ <IMPLEMENTATION_COMMIT>`. The code requires the supersession's `implementation_commit` to equal the row's release commit.

```text
, after the arms-frozen record `docs/r1/arms_frozen/C3_ARMS_FROZEN_20261208.md` (sha256 `4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178`) and the signed A4 disposition record `docs/r1/arms_frozen/A4_SUPPLEMENTARY_20261212.md` (sha256 `2a47a64ecdf88be9f1d58ca0a06897c48e6475592d4c6d9130fd0ceaf8723c63`) under the A4 preregistration amendment `docs/r1/authorizations/C3_SWEEP2_PREREG_AMENDMENT_A4_STAGED_20261210.md` (sha256 `139339a65afb5b760ee32e4f8bfaf8ede5a5a79fa101d7123cd7ef47839617f9`) and the G.5 code-pin supersession `docs/r1/authorizations/C3_SWEEP2_G5_TAILS_CODE_PIN_SUPERSESSION_20261212.md` (sha256 `<SIGNED_COPY_SHA256>`)
```

**Signature sentence** (fill after the fixes; the current values are draft `add627ab…`, implementation `435a76aad`, which are not to be signed):

> 签 G.5 代码钉替换（R1-G5-TAILS-CODE-PIN-SUPERSESSION）：草案 sha256 `<DRAFT_SHA256>`，实现提交 `<IMPLEMENTATION_COMMIT>`，审阅提交 `<CODE_REVIEW_COMMIT>`；按审阅一次推送合并代码、签署件与 PLAN 行到 main。

## 6. Draft wording fixes (`C3_SWEEP2_G5_TAILS_CODE_PIN_SUPERSESSION_DRAFT_20261210.md`)

1. Delete "Include `release_prerequisites_sha256` if and only if the reviewed implementation puts that checker in a separate module." and "…and omit the prerequisite-checker key if that check lives in another pinned file." `SUPERSESSION_BASE_KEYS` always requires the key. Replace with: "The signature block has exactly the eighteen keys below; any other key set is a STOP."
2. Replace "The `release.py` change is merged to main only together with or after the published signed supersession." with: "The implementation commit, its review-only binding commit, the signed copy and the PLAN row are published to main in one push. A merge of `release.py` without the signed row stops every partition read."
3. Add: "The signed copy must not contain the strings `**Unsigned.**` or `approved: false`, and the signature block is its last fenced block."
4. `code_review_commit`: state the eligibility rule from B1 and replace `98a9cce3…`.
5. Add the post-signature freeze sentence from §5. After the code fixes, rebind every digest and commit to the new implementation commit.

## 7. The C1 chain-checkout change `435a76aa`

It is **necessary and correct in direction**. The signed chain commit `3c5d3597…` is deliberately off the main line, so the old ancestry test was a permanent false STOP. The new check confirms that the commit object exists, that it equals the published `origin/c1-chain-checkout-20261210`, and that the receipt's code map equals that checkout's. The dry run confirms it on real data. Non-blocking refinements:

- (a) Take the branch name from the signed row instead of hardcoding it.
- (b) Equality with a mutable branch tip means a later push to that branch breaks every historical test-receipt reader. Prefer `merge-base --is-ancestor <chain> <ref>` or a protected tag.
- (c) The release and reader checkouts on the Compute host must fetch that branch; write this into the runbook.

## 8. Non-blocking

- N1. Live `check_supersession` matches only the row prefix (`…STAGED-FREEZE\..+`), while the sealed proof requires exact text. Make `check_prerequisites` require `supersession_row_text(...)` equality too, so the lock lifts on the same criterion that the release enforces.
- N2. `A4FreezeError` escapes unconverted from `prereg_frozen` and `check_prerequisites`. It is fail-closed, but callers that catch only `ReleaseStop` crash instead of refusing cleanly. Wrap it.
- N3. Non-writing `release_row` without a receipt (`d3_gate_output`, `c1_rates._t0_test_release_state`, `p4_phase2`) now skips the G.5 resolver and prerequisites. Partition access still goes through `open_partition` (pins via `check_supersession`, test via the sealed proof), so nothing opens wrongly. But `_t0_test_release_state` can report `released` for a row whose prerequisites fail. Consider the `for_lock` semantics there.

## 9. Tests run (d20e7f506, `/Users/wongdowling/anaconda3/bin/python3.11`, pytest 7.4.0, harness9b)

- New and touched modules: `test_c3_release_prerequisites.py` 40, `test_c3_release.py` 60, `test_c3_a4_freeze.py` 32. **132 passed, 0 failed, 0 skipped.**
- Adversarial (§4): 20 passed, 1 failed, 0 skipped. All 21 cases refused; the failure is the exception-class artefact explained in §4.
- Release-caller modules (`test_c3_arms_freeze`, `test_c3_a4_run`, `test_c3_evidence_guards`, `test_c3_evidence_attestation_stop`, `test_c3_evidence_seed_isolation`, `test_c3_sweep2_audit`, `test_s9_split_v2_supply`, `test_t1_g5_seal`, `test_trackp_sft`, `test_kev_decision_value`) on branch vs base `33e4625f`: identical on both, 302 passed, 7 failed, 3 errors, 2 skipped. The failing and erroring IDs are the same set on base and branch, so there are **zero new failing IDs**. The failures and errors are in `test_c3_arms_freeze` (3 F + 3 E), `test_c3_sweep2_audit` (1 F) and `test_t1_g5_seal` (3 F), all of which already fail on main. The 2 skips are environmental: torch is absent, and one test requires Linux `/proc`; neither is a test this review requires. Note for the coordinator: `test_t1_g5_seal::test_reader_locks` ("DID NOT RAISE") also fails on main; it deserves a separate look. The full `r1/tests` base comparison that the draft requires was not run here.

FINAL VERDICT: CHANGES REQUIRED @ d20e7f506c4c7e0d5f2ccc47c7d70f01c6d20e60
