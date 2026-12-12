# D.3c S3 final fixture — independent review

## Scope and identity

- Reviewed candidate: `daf3a993fea5356bb148cf2db0e801c535d4456f` (`docs(d3c): record no-skip final fixture receipt`).
- Base: `33e4625f6af8b04a4745f08508b0440cef783d47` (`origin/main`).
- Candidate tree: `65d37cfd91909de93562c6463149040ebad3a96f`.
- Launch harness: `100dd560a3819853aebe2d366eca581e0bd3014a`; tree `43d9078b2fa514efc3c1a982073d196cffd855aa`.
- Scoped implementation: `r1/tests/test_d3c_final_fixture_receipt.py`, `tools/d3c_final_fixture_receipt.py`, and `docs/r1/reports/d3c_final_fixture_20261212/`.
- Worker receipt: `docs/r1/reports/d3c_final_fixture_20261212/receipt.json`, sha256 `3b0a6262e17b3d028beeeeef4ec9669039b9ee043f69adaf30f29cccd513bd75` (verified).

The worker receipt records code commit `ce88ac6bee132eb1bf2f726ca29382be7ffe12b3` / tree `06aed93b1e167bb3ea3e4f3bc6c22a825d4137fa`. The reviewed candidate `daf3a993` is its evidence-only child, so I also regenerated a receipt from the exact candidate rather than treating the worker's code-commit receipt as sufficient.

## Findings

### F1 — Blocking: the static receipt hard-codes only the Python 3.11 AST golden

`test_static_verify_path_matches_the_reviewed_fixture` compares `normalized` to `EXPECTED["states"]["start"]["code_state_sha256"]` at line 155. That value is the Python 3.11 golden. The existing fixture already records interpreter-specific normalized goldens for Python 3.11, 3.12, and 3.13 in `r1/tests/test_d3c_fixed_smoke_fixture.py:24-54`.

I independently reproduced the harness's editable-code hash (`model/net.py`, `train.py`) under all three installed interpreters:

| Python | Normalized SHA-256 | Matches line 155's 3.11 golden? |
| --- | --- | --- |
| 3.11.5 | `0758f713222a99244fe96000d8a2de93fc7c9ce5fb37e1c67828e7ff9da130e5` | yes |
| 3.12.8 | `6dab2c2554b889f08c1398890eb40837fe4b2251091f77587fc4e859cf6ae368` | no |
| 3.13.1 | `65a3ac43482e74279fb9330126dbc8e5d29c787744ba42dd4075062bb1b53cd1` | no |

The raw-byte hash remains `1ccc44b49c4eb5a71a6eddef64581017f71b0c302a5a4db04d998aa019d07296` on all three, matching the existing fixture's explanation that `ast.dump` output is version-dependent. The 3.12 and 3.13 values exactly match the existing alternate goldens. `pytest` itself is not installed for those two interpreters, but the line-155 assertion is necessarily false there; the fresh-clone receipt command therefore fails on supported interpreters other than 3.11. Use the existing version-selected goldens (with a clear refusal for an unrecorded version) instead of duplicating the 3.11 value.

### F2 — Minor: the per-call provider conflates the synthetic train seed with a smoke instance seed

The campaign runs with `train_seed=BASELINE["train_seed"]` (101), and the provider receives that value as `instance_seed` but ignores it, always returning `smoke_verify_seed(0, call_index, ...)`. The test then asserts that the received value was 101. In the real smoke path, `LaunchSpec.verify_seeds` maps an actual smoke instance seed (`79001` or `79002`) to smoke index 0 or 1; 101 is not a smoke instance seed.

The current test still proves the stated S3 runtime property—two complete, funded verifies with distinct per-call pairs—so this is not independently blocking. It is nevertheless a semantic-fidelity defect in a final fixture: use smoke instance seed 79001 for the per-call fixture and derive the smoke index from the received instance seed, as the real adapter does.

### Evidence observation — Minor: the worker scene omits its referenced pytest log

The worker receipt contains `pytest_log_sha256`, but `docs/r1/reports/d3c_final_fixture_20261212/pytest.log` is not committed. That log hash cannot be recomputed from the candidate. The committed `pytest.exit` is 0, the receipt records 2 passed / 0 skipped, and both committed evidence-file hashes verify. My independent scene includes the log and verifies its hash, so this is an evidence-completeness note rather than a blocker.

## Correctness and fail-closed behavior

- The new module skips before harness imports when `AR_HARNESS_ROOT` lacks `src`, and skips when the harness HEAD is not exactly `100dd560...`. Thus ordinary runs on another/unavailable harness do not add import or assertion failures from this module.
- On the exact launch harness, fixture digests are checked before either test runs. The static case checks the reviewed decisions, verify actions/seeds/pairs, worker and LLM counts, termination reason, and start code-state hashes. The per-call case checks provider call indices, exact distinct seed pairs, disjointness, two complete `r=2` verifies with four charged worker runs each, and 11 total worker runs.
- The receipt generator requires the exact harness, a tracked-clean candidate, a new output directory, and a clean detached fresh clone at the candidate commit. It rejects nonzero pytest exit, a missing passed summary, any case-insensitive `skipped` text in the log, or missing static/per-call evidence. A module-level or test-level skip therefore cannot yield a passing receipt.
- The fixture is synthetic and scripted; no host call or protected label/test/evaluation partition was used.

## Commands and results

1. Literal delegated command, including its trailing `.`:

   ```sh
   AR_HARNESS_ROOT=/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/harness-100dd560 PYTHONDONTWRITEBYTECODE=1 python -m pytest -q -p no:cacheprovider -rfE r1/tests/test_d3c_final_fixture_receipt.py r1/tests/test_d3c_per_call_integration.py .
   ```

   Result: exit 2 during broad repository collection, with 30 unrelated errors (missing `causal_branch`, `hypothesis`, `paperc`, `torch`, and an existing duplicate-module mismatch) and 9 skips. The trailing `.` caused repository-wide collection before the focused tests executed. I did not repeat the broad run; no full suite was executed and the worktree remained clean.

2. Focused run, limited to the two named files:

   ```sh
   AR_HARNESS_ROOT=/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/harness-100dd560 PYTHONDONTWRITEBYTECODE=1 python -m pytest -q -p no:cacheprovider -rfE r1/tests/test_d3c_final_fixture_receipt.py r1/tests/test_d3c_per_call_integration.py
   ```

   Result: **3 passed in 4.55s**, exit 0, no skips.

3. Non-launch/unavailable harness control:

   ```sh
   AR_HARNESS_ROOT=/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/review-harness-not-present PYTHONDONTWRITEBYTECODE=1 python -m pytest -q -p no:cacheprovider -rfE r1/tests/test_d3c_final_fixture_receipt.py r1/tests/test_d3c_per_call_integration.py
   ```

   Result: **2 skipped in 0.02s**, exit 5 because this isolated selection executed no tests. The modules skipped rather than failing collection/import; in an ordinary full-suite run other tests supply the collected tests.

4. Python portability probes: `python3.12 -m pytest ...::test_static_verify_path_matches_the_reviewed_fixture` and the Python 3.13 equivalent could not start because those interpreters lack `pytest` (exit 1, `No module named pytest`). The dependency-free hash reproduction above used the same editable paths and harness hash construction and produced the existing 3.12/3.13 goldens, proving the line-155 mismatch.

5. Independent fresh-clone receipt:

   ```sh
   PYTHONDONTWRITEBYTECODE=1 python tools/d3c_final_fixture_receipt.py --harness /Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/harness-100dd560 --output /Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/d3c-s3-review-receipt-20261212
   ```

   Result: exit 0; fresh clone HEAD `daf3a993fea5356bb148cf2db0e801c535d4456f`, tracked-clean; pytest log `2 passed in 2.01s`, exit 0, no skips. Static seeds `[201, 202]`, 6 worker runs. Per-call seeds `[[79203, 79204], [79205, 79206]]`, disjoint, 11 worker runs. Independent receipt sha256: `585ca091516460efd48e829226fd09642c85d6590c016f7b2d94469ad9cbe189`.

   Independent evidence hashes: `static.json` = `bef86974cc6e9843fec841a9c5ed5bca36d27084707e68695ad4bdeb5afeb4cc`; `per-call.json` = `c4f34bb96f1466df76079213dc6ce4db0e884c76dbdd41525cee655e781a5e00`; `pytest.log` = `b4de944119e44e0a3ee9b66fe6dce4bf224106b28a2d00a282bccbb24e9fbc51`.

6. Worker evidence integrity: verified receipt sha256 `3b0a6262...`, `static.json` sha256 `14b254acf15f71369d13b39dde4593683688ad52f6282aaf27ac936915f80711`, and `per-call.json` sha256 `182dc954fb341ccfa0923187db134c50beabd98884412a7caad36ccd5b6c526b`; all match the worker receipt. `git diff --check` on the scoped base-to-candidate diff passed.

## Conclusion

The exact candidate passes the S3 runtime receipt on Python 3.11 and the fail-closed/no-SKIP logic is sound. F1 is a reproducible supported-interpreter portability regression, so the current target should not be accepted until the versioned AST goldens are used. F2 and the omitted worker log are nonblocking improvements/observations. No candidate code or evidence was edited.

FINAL VERDICT: CHANGES REQUIRED @ daf3a993fea5356bb148cf2db0e801c535d4456f
