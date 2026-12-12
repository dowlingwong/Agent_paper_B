# Independent tier-E review R2: P0 release path and G.5 code-pin supersession

**Target.** Implementation commit `7afb2cfcb23f02f4d3f231df99e2b016446acc03`, tree `0daef813d769ceb71947ea23c6fbce1eb432d2ca`, branch `review-20261212-01-release-path-supersession-r2`.

**Docs successor inspected.** `ad96064330ee7b101a69a1bff671fe124467cbcf`, tree `d0b21c4931e7b9cc95aff99964d3db3046438e3c`, a direct child of the implementation that changes only `docs/r1/proposals/C3_SWEEP2_G5_TAILS_CODE_PIN_SUPERSESSION_DRAFT_20261210.md`.

**Published base.** `33e4625f6af8b04a4745f08508b0440cef783d47` (`origin/main` at review time), an ancestor of the implementation.

**Scope and limits.** I reviewed the exact implementation delta, the current release/prerequisite modules, the focused regressions, the dry-run tool, the docs successor, the real signed C1 row/receipt metadata, and the prior tier-E findings in `0e4d48cc`. I did not edit code or the draft. I did not run the full `r1/tests` suite. The focused suite used pytest-owned synthetic repositories and partitions; its actual-shape test read only committed C1 metadata. The independent dry run used a throwaway clone and simulated local refs; it did not call `release()`, read a real label/evaluation partition, push main, or touch a host.

```json
{
  "schema": "r1_c3_independent_review_binding/v1",
  "verdict": "ACCEPTED WITH MINORS",
  "code_commit": "7afb2cfcb23f02f4d3f231df99e2b016446acc03"
}
```

## Static review and prior-finding closure

- **B2 — signed chain checkout binding: resolved.** Both live and sealed validation require the receipt's complete `code_bindings` map to equal `_chain_code_at(chain_commit)`. The real signed chain checkout is `3c5d359779cd903bf1a280ca828fec8743137e49`; its receipt map matches, including historical `dataset.py` `30a195e2…`, `audit.py` `31feb07a…`, and `release.py` `5b5f6d4f…`. The code no longer requires those historical audit/dataset bytes to equal execution-head bytes. It still requires all ten dependency files to be unchanged from the test-row authority commit to execution, and it requires execution `c1_rates` to equal signed unit-5 hash `b74551a42d6d86629a9bd148827b123ce83ab6951965a49c814868e5780f58d3`. The real chain, unit, and execution hashes are all that value.
- **B3 — signed A4 amendment annotation: resolved.** The sealed proof no longer demands byte equality with the unannotated `amendment_row_text()`. It retains the full-match amendment grammar and exact path/SHA-256 group checks. The real annotated row and the new annotated-row regression are accepted.
- **B4 — PRE-SELECT node set: resolved.** The sealed proof now mirrors `a4_freeze.check_record` with `set(p3_split.T0_NODES) | set(suites)`. The real PRE-SELECT has exactly 16 nodes, including `openml_wdbc`; the primary record's `t0_nodes` omits WDBC, as expected for the sensitivity-row case. The new regression rejects a PRE-SELECT that drops WDBC.
- **B5 — real-shape T0/T1 dry run: resolved.** `tools/release_path_real_shape_dry_run.py` exercises the real release-row, live-prerequisite, sealed-proof, and lock checkers for both tiers in a preserved throwaway clone. My independent rerun passed; evidence is below.
- **N1 — live supersession row exact text: resolved.** `check_prerequisites()` requires the canonical live decisions to equal exactly `[supersession_row_text(path, sha256, release_commit)]`. The new suffix-tamper regression refuses an editorial addition. The sealed proof retains its historical exact-text check.
- **N2 — clean STOP exception types: resolved.** `A4FreezeError` is converted to `ReleaseStop` in `prereg_frozen()` and non-historical `release_row()`, and to `PrerequisiteStop` in the live prerequisite checks. D8 `RuntimeError` is converted to a release/prerequisite STOP in both `release()` and `check_prerequisites()`.
- **Fail-closed behavior and signed conditions preserved.** Exact release-row grammar, all-or-nothing A4/supersession clauses, cross-tier tuple equality, published-main and clean-checkout checks, strict proof schemas, values-free receipt checks, evidence ordering, signed pin equality, and review-only commit validation remain in place. No protected read was moved ahead of a prerequisite check.
- **Docs successor: correct.** It names implementation `7afb2cfcb…`, leaves `code_review_commit` as the pending review-only child, retains the unsigned draft markers, states the one-push publication order, and requires the real-shape dry run. Its signature block has exactly 18 keys. All eleven pinned digests match the files at `7afb2cfcb…`: `release.py` `df803881ab972989aa22b0742e9c9cf8e0464af65fefb4bdc4bb2014ee1235fc`, `release_prerequisites.py` `0d80b93237700a993d331f6d52254132abfdcb6e0f603302f19f0541b7a403b7`, `a4_contract.py` `8eebc6e83e28f28b9748796e79ea419fa0e3a183ec67077b5961e5c7a4070287`, and `a4_freeze.py` `c9bee210fc101a47ab00a8af769a690d7d3a1255599b81271ccb8e7b087cadc8`, plus the seven unchanged original pins.

## Tests and independent dry-run evidence

- `git diff --check 33e4625f..7afb2cfcb` passes. The specified published base is an ancestor, and the worktree code matched the implementation commit during review.
- Focused command: `AR_HARNESS_ROOT=/Users/wongdowling/.paperb-coordinator/harness9b python -m pytest -q -p no:cacheprovider -rfE r1/tests/test_c3_release_prerequisites.py r1/tests/test_c3_release.py r1/tests/test_c3_a4_freeze.py`.
- Focused result on Python 3.11.5 with LightGBM absent: **137 passed in 774.71s (12m 54s), exit 0**. This includes the B2 side-branch drift and execution-hash regressions, B3 annotation regression, B4 WDBC regression, N1 exact-text regression, and N2 STOP-type regression.
- Independent command: `python tools/release_path_real_shape_dry_run.py --implementation 7afb2cfcb23f02f4d3f231df99e2b016446acc03 --draft-commit ad96064330ee7b101a69a1bff671fe124467cbcf --output-root /Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/p0-review-r2-dry-runs`.
- Dry-run scene: `/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/p0-review-r2-dry-runs/20261212T044430Z`. Exit 0; empty stderr. Simulated signed-copy SHA-256 `985f1e4867aa07599d3743cd8c70298975d847bff04dca920344bfedaff4dc62`; simulated test-row commit `ae6ad3f05dadc46668dafe054e063490b0fbf8e4`.
- T0: prerequisites **PASS**, sealed proof **PASS**, `test_released=true`, A4 `supplementary`, unit-5 chain `committed`.
- T1: prerequisites **PASS**, sealed proof **PASS**, `test_released=true`, A4 `supplementary`, unit-5 chain `committed`.
- Protected partition accesses: **0** (`protected_partition_accesses: []`). The scene used only a nonexistent remote URL and local `refs/remotes/origin/main`; nothing was pushed by the dry run.

## Minor

**Low — direct chain/unit-5 equality is implicit rather than asserted.** `_chain_code_bindings()` checks execution `c1_rates` against the signed unit-5 hash and checks the receipt's `code_sha256` separately, but it does not directly assert `signed_chain["c1_rates"] == unit5_sha256`. The actual signed chain checkout, unit commit, and execution head all contain `b74551a4…`, so the current signed evidence is consistent and this is not a release blocker. Adding the direct equality would be useful defense-in-depth for a future inconsistent signed checkout; if the pinned code is changed for that, obtain a new exact-tip review before signature.

## Verdict

No blocking defect remains in the exact implementation or docs successor. The focused suite and independent real-shape T0/T1 dry run pass, and the signed C1/A4/supersession conditions are preserved. The minor above does not affect the current signed bytes. The matched full-suite gate and author signature still precede publication; this record does not itself sign or publish the supersession.

FINAL VERDICT: ACCEPTED WITH MINORS @ 7afb2cfcb23f02f4d3f231df99e2b016446acc03
