# D.3c S3 final fixture — independent review

## Scope and identity

- Final reviewed candidate: `982a1779bd50599fb3e0120563c7f978daab90a5` (`docs(d3c): retain final fixture pytest log`).
- Final candidate tree: `bcc80b5360b94bd24d3f5fd54e6057ee92b393a1`.
- Original review target: `daf3a993fea5356bb148cf2db0e801c535d4456f`, tree `65d37cfd91909de93562c6463149040ebad3a96f`; its completed review verdict was `CHANGES REQUIRED` (review commit `c4c40dfa0bf9c9022189d04ddfac1b573696f78e`).
- Base: `33e4625f6af8b04a4745f08508b0440cef783d47` (`origin/main`).
- Launch harness: `100dd560a3819853aebe2d366eca581e0bd3014a`; tree `43d9078b2fa514efc3c1a982073d196cffd855aa`.
- Scoped implementation: `r1/tests/test_d3c_final_fixture_receipt.py`, `tools/d3c_final_fixture_receipt.py`, and `docs/r1/reports/d3c_final_fixture_20261212/`.
- Final worker receipt: `docs/r1/reports/d3c_final_fixture_20261212/receipt.json`, sha256 `99aaa501fc3bc296b1d572a7d2428da5835127e292ffbcb2143d8527a4454688` (verified).

The final worker receipt was generated at code commit `181f1a8cc86962fe35a0baec2555f21f0e3c3664` / tree `77c81597483cbc287d1fdd7136a6bfbba87a71f7`; final tip `982a1779b` descends from it through receipt-refresh commit `ee42862ca` and adds `pytest.log`. I independently regenerated a receipt from the exact final tip rather than treating the worker's code-commit receipt as sufficient.

## Findings and disposition

### F1 — Closed: static receipt now uses the Python-versioned AST goldens

The original target compared the normalized hash only to the Python 3.11 golden at line 155. Independent hashing on Python 3.12.8 and 3.13.1 produced `6dab2c...` and `65a3ac...`, so that assertion was a reproducible supported-interpreter portability regression.

The final candidate adds `NORMALIZED_STATES_BY_PYTHON` for 3.11, 3.12, and 3.13 and selects `NORMALIZED_STATES_BY_PYTHON[sys.version_info[:2]]["start"]`. I parsed that map directly from the final test file and independently reproduced the harness editable-code hash (`model/net.py`, `train.py`) under all three installed interpreters:

| Python | Normalized SHA-256 | Selected final golden matches? |
| --- | --- | --- |
| 3.11.5 | `0758f713222a99244fe96000d8a2de93fc7c9ce5fb37e1c67828e7ff9da130e5` | yes |
| 3.12.8 | `6dab2c2554b889f08c1398890eb40837fe4b2251091f77587fc4e859cf6ae368` | yes |
| 3.13.1 | `65a3ac43482e74279fb9330126dbc8e5d29c787744ba42dd4075062bb1b53cd1` | yes |

The raw-byte hash remains `1ccc44b49c4eb5a71a6eddef64581017f71b0c302a5a4db04d998aa019d07296` on all three. This closes the blocking finding.

### F2 — Closed: per-call fixture now uses declared smoke instance 79001

The original provider received synthetic train seed 101 while always returning smoke index 0, conflating a baseline train seed with a smoke instance seed. The final candidate runs the per-call fixture with `train_seed=namespaces.SMOKE_INSTANCE_SEEDS[0]` (79001) and asserts that the provider receives 79001 at call indices 2 and 3. The refreshed worker and independent receipts both record `instance_seed: 79001`.

The fixture provider still hard-codes smoke index 0 rather than performing a lookup, but index 0 is correct for the pinned and asserted instance 79001; the real adapter's instance-to-index mapping is separately covered by the per-call integration test. This is nonblocking and closes the reported mismatch.

### Evidence observation — Closed: worker pytest log is committed and hash-verified

The original worker receipt referenced a `pytest.log` hash without committing the log. The final tip force-tracks `docs/r1/reports/d3c_final_fixture_20261212/pytest.log`; its sha256 is `6e61e7fc6bc685a6a29271cd7c25342a061e5fc88ad286ee67c8640bdd37434a`, exactly matching the final worker receipt. The log contains `2 passed in 2.16s` and no skip text.

## Correctness and fail-closed behavior

- The new module skips before harness imports when `AR_HARNESS_ROOT` lacks `src`, and skips when the harness HEAD is not exactly `100dd560...`. The delta did not change these gates, so ordinary runs on another/unavailable harness do not add import or assertion failures from this module.
- On the exact launch harness, fixture digests are checked before either test runs. The static case checks the reviewed decisions, verify actions/seeds/pairs, worker and LLM counts, termination reason, raw hash, and version-selected normalized hash. The per-call case checks provider call indices and instance seed, exact distinct seed pairs, disjointness, two complete `r=2` verifies with four charged worker runs each, and 11 total worker runs.
- The receipt generator requires the exact harness, a tracked-clean candidate, a new output directory, and a clean detached fresh clone at the candidate commit. It rejects nonzero pytest exit, a missing passed summary, any case-insensitive `skipped` text in the log, or missing static/per-call evidence. A module-level or test-level skip therefore cannot yield a passing receipt.
- The fixture is synthetic and scripted; no host call or protected label/test/evaluation partition was used.

## Original-target commands and results

1. Literal delegated command, including its trailing `.`:

   ```sh
   AR_HARNESS_ROOT=/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/harness-100dd560 PYTHONDONTWRITEBYTECODE=1 python -m pytest -q -p no:cacheprovider -rfE r1/tests/test_d3c_final_fixture_receipt.py r1/tests/test_d3c_per_call_integration.py .
   ```

   Result: exit 2 during broad repository collection, with 30 unrelated errors (missing `causal_branch`, `hypothesis`, `paperc`, `torch`, and an existing duplicate-module mismatch) and 9 skips. The trailing `.` caused repository-wide collection before the focused tests executed. I did not repeat the broad run; no full suite was executed and the worktree remained clean.

2. Original-target focused run, limited to the two named files:

   ```sh
   AR_HARNESS_ROOT=/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/harness-100dd560 PYTHONDONTWRITEBYTECODE=1 python -m pytest -q -p no:cacheprovider -rfE r1/tests/test_d3c_final_fixture_receipt.py r1/tests/test_d3c_per_call_integration.py
   ```

   Result: **3 passed in 4.55s**, exit 0, no skips.

3. Non-launch/unavailable harness control:

   ```sh
   AR_HARNESS_ROOT=/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/review-harness-not-present PYTHONDONTWRITEBYTECODE=1 python -m pytest -q -p no:cacheprovider -rfE r1/tests/test_d3c_final_fixture_receipt.py r1/tests/test_d3c_per_call_integration.py
   ```

   Result: **2 skipped in 0.02s**, exit 5 because this isolated selection executed no tests. The modules skipped rather than failing collection/import; in an ordinary full-suite run other tests supply the collected tests.

4. Original-target independent fresh-clone receipt:

   ```sh
   PYTHONDONTWRITEBYTECODE=1 python tools/d3c_final_fixture_receipt.py --harness /Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/harness-100dd560 --output /Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/d3c-s3-review-receipt-20261212
   ```

   Result: exit 0; fresh clone HEAD `daf3a993fea5356bb148cf2db0e801c535d4456f`, tracked-clean; `2 passed in 2.01s`, no skips. Static seeds `[201, 202]`, 6 worker runs. Per-call seeds `[[79203, 79204], [79205, 79206]]`, disjoint, 11 worker runs. Receipt sha256 `585ca091516460efd48e829226fd09642c85d6590c016f7b2d94469ad9cbe189`.

## Final-tip delta recheck

The scoped delta `daf3a993..982a1779b` changes only the final-fixture test, refreshed receipt/artifacts, and added pytest log; `tools/d3c_final_fixture_receipt.py` is unchanged. `git diff --check` passed.

1. Final-tip focused run (same two-file command as above): **3 passed in 4.71s**, exit 0, no skips.
2. Final-tip worker integrity: receipt sha256 `99aaa501fc3bc296b1d572a7d2428da5835127e292ffbcb2143d8527a4454688`, `static.json` sha256 `f63391c04e046d7b5a3dbdbfae9f0a13462caf66e43adc2dd8a9456cee953766`, `per-call.json` sha256 `1182645f34a4b5c49c5f061d918dc5054cc76c651ce00756d1c6de9da0da7879`, and `pytest.log` sha256 `6e61e7fc6bc685a6a29271cd7c25342a061e5fc88ad286ee67c8640bdd37434a` all verify. The receipt records 2 passed / 0 skipped, static seeds `[201,202]` / 6 runs, per-call seeds `[[79203,79204],[79205,79206]]` / 11 runs, and provider instance seed 79001.
3. Final-tip independent fresh-clone receipt:

   ```sh
   PYTHONDONTWRITEBYTECODE=1 python tools/d3c_final_fixture_receipt.py --harness /Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/harness-100dd560 --output /Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/d3c-s3-review-receipt-982a1779b-20261212
   ```

   Result: exit 0; fresh clone HEAD `982a1779bd50599fb3e0120563c7f978daab90a5`, tree `bcc80b5360b94bd24d3f5fd54e6057ee92b393a1`, tracked-clean; pytest log `2 passed in 2.51s`, exit 0, no skips. Static seeds `[201, 202]`, 6 worker runs. Per-call seeds `[[79203, 79204], [79205, 79206]]`, disjoint, 11 worker runs, provider instance seed 79001. Receipt sha256 `33528f028ecc56b9e5d814916a295faed35b41316575d61dc0f826528d9d9df6`.

   Independent evidence hashes: `static.json` = `68ceb2847980ad96d35d66913c78f2324523df5047532457228f7d9cdcac2741`; `per-call.json` = `4db454e98dc9622774625880077ade896388062200af0c7680179dfb32279fae`; `pytest.log` = `6e15604428c2efc9e2f5689f4892acc27be3ff21bf44715637d907fb4e0a9e90`.

## Conclusion

The final tip closes the blocking Python-portability finding and the smoke-instance mismatch, and its worker receipt/log/evidence hashes verify. The exact final candidate independently reproduces the required no-SKIP fresh-clone receipt with two funded, distinct per-call verify pairs and the unchanged static verify-path fixture. No candidate code or evidence was edited.

FINAL VERDICT: ACCEPTED @ 982a1779bd50599fb3e0120563c7f978daab90a5
