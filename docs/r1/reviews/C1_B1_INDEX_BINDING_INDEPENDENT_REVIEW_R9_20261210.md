# C1 B1 sweep-1 path binding — independent tier-E re-review R9 — 10 December 2026

## Exact scope and evidence

- Original C1 branch tip: `459ca166b7f2c9c34de84f35e2ab5521cea08058` (`local-20261210-02-c1-unit5`), parent `d23cbb2a1a906af4f5e5b4b9fbff27365536e062`.
- Chain-checkout branch tip: `3c5d359779cd903bf1a280ca828fec8743137e49` (`c1-chain-checkout-20261210`), parent `95a1eb173c02ecabad37138526502eb8b26fe691`.
- Both branches retain exact base `f09d73f19b1470de4467d15b4cf90609a0993201`.
- The B1 delta on each branch is only `r1/c3/c1_rates.py` (+19/-4) and `r1/tests/test_c3_c1_rates.py` (+49/-0). No other production or test file changed.
- The B1 module and test bytes are identical across both branches:
  - `r1/c3/c1_rates.py`: `b74551a42d6d86629a9bd148827b123ce83ab6951965a49c814868e5780f58d3`
  - `r1/tests/test_c3_c1_rates.py`: `209c01b6de757b6e31ab95d1f5c8fdfef75e057aba425f97a6416e4b59b32d64`
- The complete B1 diff was read in an isolated review worktree based on the chain tip. `git diff --check` passes on both branch deltas.
- Chain-builder bytes remain unchanged and correct: `dataset.py` `30a195e2951ee6b842d54268eec097df625ce00df916e5a3cac162856a0eaff1` and `features.py` `61309a3b834e8a0902dfcbda904b43cea4ba40790bd0b4dfca69d4e96dc9be33`, both byte-identical to `a9d8ff5e6964ae25730b266d854927d85dc99c94`; `release.py` remains `5b5f6d4f397765bfc997c3ef39ef2b56c698f5e5130acf7d413968cc0672b993`.

No candidate code was edited. No pytest or other suite, real chain check, label/evaluation read, SSH operation or credential access was performed.

## B1 condition verification

`_index_binding` now accepts `paper_root` (`r1/c3/c1_rates.py:332-367`), and `load_source` passes `binding.paper_root` at the call site (`:587-588`).

1. **Sweep 1 path equality removed:** the function no longer requires the sealed `build.json` path to equal the supplied path. This permits the recorded `/ceph` provenance path and a supplied file in the replay paper root.
2. **Both supplied sweep-1 files confined to the paper root:** the resolved supplied index and classification must each satisfy `Path.resolve().is_relative_to(paper_root.resolve())` (`:345-346`, `:360-361`). Resolved-path comparison also rejects symlink escapes.
3. **SHA binding retained:** the supplied index must still match `sweep_index.sha256` (`:349-350`), and the supplied classification must still match `classification.sha256` (`:362-363`).
4. **Pinned and supplied paths recorded:** sweep-1 bindings now carry `sweep_index_paths` and `classification_paths`, each with the original pinned string and supplied path (`:365-366`).
5. **Sweep 2 unchanged:** the `elif` retains exact pinned/supplied path equality (`:347-348`), followed by the same SHA and schema checks.

The three added regressions (`r1/tests/test_c3_c1_rates.py:684-730`) directly cover `/ceph` pinned paths with in-root supplied files and path recording, refusal of an outside-root index, refusal of an outside-root classification, and unchanged sweep-2 path equality. Static enumeration confirms 76 C1 cases, up from 73.

## Focused and builder evidence

- Original-branch focused log: `/Users/wongdowling/Documents/agent_paper_B-workers/local/.local-round/c1-unit5-20261210/.local-round-c1-b1-focused.log`, sha256 `eddd438b662f9c0078980947f94d9c1144c52e6f267068f627d61c70afd8b3a2`: **76 passed in 5.70s**.
- Chain-branch focused log: `/Users/wongdowling/Documents/agent_paper_B-workers/local/.local-round/c1-chain-checkout-20261210/.local-round-c1-chain-b1-focused.log`, sha256 `dcd0a29e93e26c58b3ec07f1aeb90abc6bf856572fef74a091729b8077738b3a`: **80 passed in 5.76s**.
- The chain result is the expected 76 C1 cases plus four unchanged wrapper cases. The builder condition remains **PASS** by the byte-identity proof above; `_assert_sweep2_builder` will accept the pinned `a9d8ff5e` dataset/features bytes.

The reviewer verified these existing logs and hashes but did not rerun them.

## Findings and verdict

No blocking or minor finding remains in the B1 delta. The implementation matches the coordinator's B1 condition, preserves SHA binding and sweep-2 path equality, records both path provenances, and has focused passing evidence on both branches.

The prior full-suite acceptances apply to parent tips `d23cbb2a1` and `95a1eb173`, not to these new B1 tips. Final acceptance of the new bytes remains conditional on the matched full-suite result: zero new failures for the original branch, and no deltas beyond the already documented historical-dataset set for the chain checkout.

R9 INITIAL VERDICT: PENDING FULL SUITE

## Final addendum — B1 matched suites verified and accepted (10 December 2026)

The matched full suites for the exact B1 tips have completed and were independently checked.

### Verified evidence

- Original B1 log: `/Users/wongdowling/Documents/agent_paper_B-workers/local/.local-round/c1-b1-suite-20261210/orig-full.log`, sha256 `f9adc15974f4f3308648b72791a693b78036c4091fe3596cbe387f9689c04c1a`: **134 failed, 3883 passed, 196 skipped, 2 warnings, 185 errors in 487.28s**.
- Chain B1 log: `/Users/wongdowling/Documents/agent_paper_B-workers/local/.local-round/c1-b1-suite-20261210/chain-full.log`, sha256 `5839f2d09fca6ad6f0b036088adbe593796907c03efb4f941365f1f63c2222ac`: **142 failed, 3867 passed, 192 skipped, 2 warnings, 187 errors in 461.78s**.
- Comparison artifact: `/Users/wongdowling/Documents/agent_paper_B-workers/local/.local-round/c1-b1-suite-20261210/comparison.txt`, sha256 `7d62a5a639cea5448753ffd028bd28c3b4067bcc01960e09d8912e2016e356e5`.
- Base reference: `f09d73f19b1470de4467d15b4cf90609a0993201`, **134 failed, 3807 passed, 196 skipped, 185 errors**, 319 unique failure/error IDs.

Independent parsing confirms:

1. **Original B1 tip `459ca166b7f2c9c34de84f35e2ab5521cea08058`:** 319 unique failure/error IDs, exactly equal to the base set — **0 new, 0 missing**. The 76 additional passes match the 76 C1 cases.
2. **Chain B1 tip `3c5d359779cd903bf1a280ca828fec8743137e49`:** 329 unique failure/error IDs — **10 new, 0 missing**. The ten-ID set is exactly identical to the previously accepted historical-dataset delta set at parent `95a1eb173`; no additional delta appeared.
3. The chain pass count increased by exactly three from the parent chain run, matching the three new B1 regressions, while failures, errors and skips stayed unchanged.
4. Neither B1 log contains a failure/error ID for `r1/tests/test_c3_c1_rates.py` or `r1/tests/test_c1_chain_check_run.py`.

### Disposition

The B1 bytes and conditions are accepted at both exact tips. The original branch meets the zero-new-failure full-suite condition. The chain checkout retains only the ten expected historical-`dataset.py` deltas already documented and accepted in R8, with no B1 regression. No blocker remains.

Compute's real chain-check run, the author CONFIRM binding and the unit 3/4 binding-or-omission disposition remain separate procedural steps. No test suite was run and no real chain check, label/evaluation read, SSH operation or credential access was performed during this addendum review.

FINAL VERDICT: ACCEPTED
