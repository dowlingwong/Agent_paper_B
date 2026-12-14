# Independent review — compute/20261213-10, option A launch fixture

- Reviewer: independent tier-E reviewer (`reviewer-launch-fixture`); I did not write this change.
- Review checkout: `/Users/wongdowling/Documents/agent_paper_B-workers/compute/.wt-review-launch-fixture`
- Branch: `review-20261214-10-launch-fixture`
- Reviewed tip: `8b7ba65f383da9d1184b682ae820b417cdfad346`
- Diff base: `e277cf48dbfa0ea811329f457e19ee3ff13c19b7`
- Scope: code diff, pinned-file claim, local unit tests, and the copied remote-accepted evidence.
- Limits: no remote host, lease, GPU, model, or protected data; nothing installed and no code/test/evidence/pin file modified. The actual `d3c_launch_fixture/v1` artifact and the signed launch-binding addendum are not in this checkout or in the copied evidence; they are therefore **unverified** (see §6).

## 1. Verdict

**ACCEPT WITH MINORS.** I found no blocking correctness or security issue in the code change.

The change is focused and does what the task requires:

- it adds an offline `d3c_launch_fixture/v1` builder (`build_launch_fixture_receipt`) that reuses the fixed E1 record, the pinned A2 constants sigma and the pinned A5 digest, and does **not** start or call the sidecar;
- it validates the receipt as an exact schema/key set and binds `record_sha256` to the runtime E1 pin and `model_digest` to the A5 pin;
- it checks the four identity fields first (`call_index`, `record_sha256`, `sigma_node`, `model_digest`), with a field-naming message, and only then the four byte digests;
- it adds `launch_fixture_receipt_path` / `launch_fixture_receipt_sha256` to the addendum's exact key set, validates the hash and non-empty path, and fails closed when either is absent;
- the old live-vs-focused-evidence digest comparison (the launch-03 failure) is replaced, not weakened; the focused evidence's own shape/digest checks remain.

## 2. Blocking issues

**None.**

## 3. Minors / non-blocking findings

1. **`call_index` and `sigma_node` are not bound offline before the sidecar call.** `_validate_launch_fixture_receipt` only ties `record_sha256` and `model_digest` to pins; it accepts any positive-int `call_index` and any positive finite `sigma_node`. Both are checked against the live-built identity in `_check_launch_fixture` (so a wrong receipt fails closed), but only after `_exercise_real_sidecar_fixture` has already invoked the sidecar. Suggested hardening: in `_validate_launch_fixture_receipt`, also check `receipt["call_index"] == the pinned E1 record's step` and `receipt["sigma_node"] == the pinned A2 constants sigma` (or have `build_launch_fixture_receipt` assert both). Not a correctness defect: the live identity check does catch both.
2. **The identity-ordering test does not actually pin the ordering.** In `test_launch_fixture_identity_stops_when_the_focused_call20_is_bound`, the receipt and live rows have identical four digest fields; only identity differs. If `_check_launch_fixture` compared digests first, the digests would match and the test would still pass with the same identity message. The production code is correctly ordered (verified by inspection), but the regression test does not defend it. Strengthening: also change one digest field in the call-20 receipt and assert the identity message (not the digest message).
3. **`_world`'s synthetic launch fixture is value-inaccurate.** It uses `sigma_node: 0.05` and fake digests (`f`/`1`/`2`/`3` × 64), whereas the real fixed E1 record is call 21 and the real A2 sigma is `0.004375999475774913`. `_world` is coherent with the validator (and the synthetic full-run tests use `live=False`, so `_check_launch_fixture` is never reached), but no test drives a *built, value-accurate* call-21 receipt through `run_smoke`. The direct unit tests do cover `_check_launch_fixture` and `_validate_launch_fixture_receipt`.
4. **No fail-closed test for the addendum's new keys.** The exact `ADDENDUM_KEYS` check and the new hash/path checks are correct, but no test removes `launch_fixture_receipt_path` / `launch_fixture_receipt_sha256` (or supplies a bad hash/schema/key set) and asserts a `SmokeStop`. A one-line negative test would make the fail-closed behaviour explicit.
5. **The offline builder is an undocumented hidden flag.** `--build-launch-fixture` is intercepted in `main()` before the real argparse, so `python -m r1.c3.d3c_smoke --help` does not show it. The launch runbook should document the exact invocation. Also, the builder does not refuse an `--output` inside the launch checkout (which the live driver's clean-checkout check would then reject as dirty) or inside a path the driver's `_json_pin` would refuse to read as protected; it only refuses an existing file/sealed destination.
6. **The four-digest comparison is largely a code/version-skew check.** Both the offline receipt and the live fixture are produced by the same `_fixed_fixture_parts` helper from the same pinned record/sigma/digest (and `load_deployment` already enforces `deployment.digest == spec.pins["a5_model"]`), so in the happy path the identity check carries the pin binding and the four digests mainly detect drift between the receipt-building code/tokenizer cache and the launch-time code. This is the design the task asked for (a separate offline expected fixture), but it should not be described as an independent sidecar-output check.
7. **Traceability nit.** `docs/r1/authorizations/D3C_SMOKE_AUTHORIZATION_20261213.md` still records the pre-fix driver hash `d44cb10f…` (which is indeed the base blob). The addendum must be regenerated to bind the new `101d4bb…`; the authorization table is not updated in this commit. This is an operational/traceability item, not a code defect. The addendum schema also remains `r1_d3c_launch_binding/v1` even though the required key set changed; consider `/v2` or an explicit note.

## 4. What I independently checked

### 4.1 Diff, pinned files, and hashes

Commands and results (review checkout):

```text
$ git diff --stat e277cf48dbfa0ea811329f457e19ee3ff13c19b7..HEAD
 r1/c3/d3c_smoke.py         | 120 ++++++++++++++++++++++++++++++++-----
 r1/tests/test_d3c_smoke.py |  56 ++++++++++++++++++++-
 2 files changed, 163 insertions(+), 13 deletions(-)

$ git diff --raw e277cf48dbfa0ea811329f457e19ee3ff13c19b7..HEAD
:100644 100644 eb8561a4b 3cc757a2b M  r1/c3/d3c_smoke.py
:100644 100644 f07bb0882 b10c2f9f8 M  r1/tests/test_d3c_smoke.py
```

Only these two paths changed; there is one commit in the range. `git diff --check` is clean.

Hashes:

| Path | SHA-256 |
|---|---|
| `r1/c3/d3c_smoke.py` at HEAD | `101d4bb386115c7f1599156e224a4195fca717088d69ae1cf00062f810a1b241` |
| `r1/c3/d3c_smoke.py` at base `e277cf4` | `d44cb10f11953c87c22d85747f6cb5ab3e1015dac29d8cf059fd46c3d046d0f4` |
| `r1/tests/test_d3c_smoke.py` at HEAD | `c95c2f9e373250caeb96fc5ff43b47dab792781061d7f69bf72380a2a775b383` |
| `r1/tests/test_d3c_smoke.py` at base `e277cf4` | `cce70d9506e3bdf0a452d217b4fafaa35e9acfa8bc6e452e6f8f7927d2bc4a9f` |
| A2 constants `docs/r1/reports/arms_t1_20261206/a1_a2_constants.json` | `6cb2199b2aee3ce6491cafcd1785269ca1e4e07b797381b00ee8cb2f6536965c` |
| fixed E1 record `r1/tests/fixtures/d3c_fixed_smoke/e1_record.json` | `f9948ba0979266154cb7ef7121ef2fdf8b07af87c55f2da2c24775549a8b859a` |

The reported new driver SHA-256 **is** the actual SHA-256 of the file at HEAD. The fixed E1 record's `step` is the integer `21`, and the A2 `mlgym_fmnist` sigma is `0.004375999475774913`, matching the new test's real-sigma row (but not `_world`'s `0.05`, see §3.3).

Pin definitions found:

- `r1/c3/d3c_smoke.py:947-951` hashes every entry of the runtime `paper_file_pins` and `harness_file_pins` maps against the files.
- `r1/c3/d3c_smoke.py:1062-1063` requires `paper_file_pins` to cover at least `r1/c3/d3c_smoke.py`, `r1/c3/d3c_control.py`, `r1/c3/d3c_runner.py`.
- `docs/r1/authorizations/D3C_SMOKE_AUTHORIZATION_20261213.md:93` and `:111` pin `r1/c3/d3c_smoke.py` at `d44cb10f…` (the base blob) and list it as the live D.3c smoke driver; the test file is not listed as a pinned research file.
- The actual runtime JSON containing the full `paper_file_pins` map and the signed addendum are external to this checkout, so a pin of `r1/tests/test_d3c_smoke.py` in the external map cannot be ruled out from here. Within the checkout, the only file in the diff that is a *required* `paper_file_pins` member is `r1/c3/d3c_smoke.py`; the other changed file is a test.

No other pinned file changed in the diff: `d3c_control.py`, `d3c_runner.py`, `d3c_outcome.py`, the harness (`100dd560…`), the A2 constants and the E1 record are all outside the diff and their hashes/commits are unchanged. The sealed `./paper` tree confirms the tip files: `./paper/r1/c3/d3c_smoke.py` = `101d4bb…` and `./paper/r1/tests/test_d3c_smoke.py` = `c95c2f9e…`.

### 4.2 Code behaviour

- **Sidecar-free receipt construction.** `build_launch_fixture_receipt` → `_fixed_fixture_parts` → `build_constants`, `serialize.pool_tokenizers(local_files_only=True)`, `F.build_online_t1_from_record`, `hashlib.sha256`. There is no `load_deployment`, no `ProcessSidecar`, no `d3c_sidecar` call, no lease/admission, and no sidecar URL/network use in this path. `d3c_smoke` imports `d3c_sidecar` at module load, but the builder path does not invoke it.
- **Identity fields and types.** `LAUNCH_FIXTURE_IDENTITY_FIELDS = ("call_index", "record_sha256", "sigma_node", "model_digest")`, exactly the requested order. `call_index` is rejected unless a non-bool `int >= 1`; `sigma_node` is rejected unless a non-bool finite `int/float > 0`; `record_sha256` and the four digest fields must be 64-hex; `model_digest` must equal `spec.pins["a5_model"]`; `record_sha256` must equal `runtime["fixture_e1_record_sha256"]`; `pass` must be `True`.
- **Identity before digests, precise message.** `_check_launch_fixture` loops the four identity fields first and raises `"the real sidecar fixture identity differs at <field>: launch receipt <expected>, live <real>"`; only then does it loop `features_bytes_sha256`, `prompt_bytes_sha256`, `model_input_bytes_sha256`, `cache_key`. The old message ("differs from the focused readiness evidence") is gone.
- **Exact schema/key-set validation.** `LAUNCH_FIXTURE_KEYS` is the exact 10-key set (`schema`, `pass`, four identity, four digests); `set(receipt) != LAUNCH_FIXTURE_KEYS` is a `SmokeStop`, as is a wrong `schema` or `pass`.
- **Addendum fail-closed.** `ADDENDUM_KEYS` now contains `launch_fixture_receipt_path` and `launch_fixture_receipt_sha256`; `load_launch_binding` requires the exact key set, validates the new SHA as 64-hex, and rejects an empty new path. An old addendum without them stops before any attempt root or sidecar work.
- **No weakening/removal.** The four-digest live comparison was replaced (the intended fix), but the focused `feature_bytes` evidence still must be a `d3c_focused_check/v1` with 64-hex digests and `call_indices == [20, 21, 79, 80]`/`tokenizer_scope == "host"`; the final-fixture and matched-suite checks are untouched. `validate_bindings` still checks the addendum driver hash against the actual driver file, so the addendum must carry `101d4bb…`.
- **No unrelated changes.** All hunks are the launch-fixture constants, validator, identity threading, builder/CLI, and the three tests plus the `_world`/existing-test updates.
- **No protected-partition read.** The E1 record is read through `synthetic_fixture=True`, which only permits the reviewed `r1/tests/fixtures/d3c_fixed_smoke` tree under the repo; constants and the receipt use the normal protected-path guard; no dataset/eval/label path is read.
- **Extra failure modes (question 6).** In the live path `load_deployment` already raises if `deployment.digest != spec.pins["a5_model"]`, and `_check_launch_fixture` would additionally stop at `model_digest` because the live identity is built with `deployment.digest` while the receipt is validated against the A5 pin. For the E1 record, `validate_runtime_files` checks the file against `runtime["fixture_e1_record_sha256"]`, and the live identity hashes the actual file; a changed file would stop at `validate_runtime_files` or at `record_sha256` in the identity check. I found no path where the receipt is accepted with either mismatch.

### 4.3 Local, read-only tests actually run

Python used: `/Users/wongdowling/Documents/agent_paper_B-workers/compute/.venv/bin/python` (3.12.8, pytest 9.2.0, numpy 2.5.5), with `AR_HARNESS_ROOT` pointed at read-only harness checkouts at the required commits. `PYTHONDONTWRITEBYTECODE=1` and `PYTHONPYCACHEPREFIX=/tmp/...` were used; `git status` stayed clean.

```text
$ python3 -m py_compile r1/c3/d3c_smoke.py r1/tests/test_d3c_smoke.py
OK (Python 3.14.5)
$ <venv>/python -m py_compile r1/c3/d3c_smoke.py r1/tests/test_d3c_smoke.py
OK (Python 3.12.8)

$ pytest -q -p no:cacheprovider r1/tests/test_d3c_smoke.py -k launch_fixture
3 passed, 41 deselected

$ pytest -q -p no:cacheprovider r1/tests/test_d3c_smoke.py
43 passed, 1 skipped in 25.65s
# skip: r1/tests/test_d3c_smoke.py:1069 "Linux process metadata only" (macOS host);
# the remote Linux smoke-driver lane reports 44 passed, consistent with 43+1 macOS skip.

# Focused lanes, reproduced locally:
$ pytest -q -p no:cacheprovider -rfE r1/tests/test_d3c_fixed_smoke_fixture.py   # harness 0af0a49c
5 passed
$ pytest -q -p no:cacheprovider -rfE r1/tests/test_d3c_per_call_integration.py   # harness 100dd560
1 passed
$ pytest -q -p no:cacheprovider -rfE r1/tests/test_d3c_c4_features.py
18 passed
$ pytest -q -p no:cacheprovider -rfE r1/tests/test_d3c_audit.py
12 passed
$ (harness 100dd560) pytest -q -p no:cacheprovider -rfE \
    tests/trackg/test_trackg_noise_floor.py::test_load_node_checks_the_pins \
    tests/trackg/test_trackg_noise_floor.py::test_data_link_is_left_out_of_the_pin_and_the_data_manifest_is_checked
2 passed
$ (harness 100dd560) pytest -q -p no:cacheprovider -rfE \
    tests/trackg/test_trackg_t0_identity.py::test_no_base_file_differs_and_no_t0_module_imports_trackg \
    tests/trackg/test_trackg_t0_identity.py::test_normalisation_touches_only_the_documented_fields
2 passed
```

The three new tests are real, non-tautological unit tests of the new logic (subject to the ordering-test weakness in §3.2):

- `test_launch_fixture_identity_stops_when_the_focused_call20_is_bound` binds a call-20 receipt against a call-21 live row and asserts the identity STOP;
- `test_launch_fixture_accepts_matched_identity_and_rejects_a_digest` passes a matched pair and rejects a changed `features_bytes_sha256`;
- `test_launch_fixture_receipt_must_bind_this_record_and_a5_model` passes a valid receipt and rejects a changed runtime E1-record pin and a changed A5 model pin.

The `_world` update is coherent with the new addendum keys and receipt (all `_run` tests reach `_validate_launch_fixture_receipt` and pass), though its receipt is synthetic/placeholder-valued (§3.3).

**Local limitation:** the real offline builder could not be run here because `huggingface_hub` is not installed:

```text
ModuleNotFoundError: No module named 'huggingface_hub'
  at r1/c3/train/serialize.py:69, via _fixed_fixture_parts
```

So I did not reproduce the actual four receipt digests, and I did not run the builder CLI end to end. This is an environment limitation, not a code finding. The remote `smoke-driver` lane (44 passed) includes the three new tests on the host; the remote `fixture-launch` lane (1 passed) is the separate per-call integration test.

### 4.4 Copied remote-accepted evidence (read-only)

Files checked in `/Users/wongdowling/Documents/agent_paper_B-workers/compute/.rb-evidence-launch-fixture`.

Suite summaries (last line of each log):

```text
suite/base-suite.log: 58 failed, 5959 passed, 145 skipped, 28 warnings, 6 errors, 71 subtests passed in 367.75s (0:06:07)
suite/tip-suite.log:  58 failed, 6362 passed, 138 skipped, 28 warnings, 6 errors, 71 subtests passed in 486.13s (0:08:06)
```

These exactly match the expected counts. I also parsed the terminal `FAILED`/`ERROR` lines from both logs: base = 58 FAILED + 6 ERROR = 64 unique IDs, tip = 58 + 6 = 64 unique IDs; both ID sets exactly equal `compare.json`'s `base_failure_error_ids` / `tip_failure_error_ids`; `tip − base` and `base − tip` are both empty; `compare.json` has `"new_failure_error_ids": []`. So the zero-new-failures claim is verified from the logs, not only from the JSON flag.

Focused lanes (all seven logs):

```text
focused/fixture-static.log    5 passed
focused/fixture-launch.log    1 passed
focused/feature-bytes.log    18 passed
focused/audit-readiness.log  12 passed
focused/smoke-driver.log     44 passed
focused/noise-floor.log       2 passed
focused/t0-identity.log       2 passed
```

All seven show "passed" and no skip mention; the summaries match `compare.json`'s `focused` block and `driver.log`'s `FOCUSED_COUNTS` (all `"skipped": false`). The local runs above also reproduce 5/1/18/12/2/2 and 43+1-macOS for the driver lane.

Evidence hashes I recomputed (SHA-256, actual vs sealed `SHA256SUMS`):

| File | Sealed | Actual | Result |
|---|---|---|---|
| `driver.log` | `80c9010403fef6cf2bde77b876edaf0bd17446617edd8dffc4f18ef822b6b105` (60-line prefix) | `e1db1257d6bcb68826e3c8d8ba669e4d3c7f6c3d6ec32fafa0ea0891ba8bab6d` (full 61 lines) | prefix match |
| `run-record.txt` | `6cb2815aff3df44e20d5c69a1f321441f7d66304e8ba2c036bda85bad364a96f` | same | match |
| `suite/base-suite.log` | `2eec9fde8337e3dc6f9dcfeb0794b6286d6d9eb6e25f77a7115b9e81e40813ae` | same | match |
| `suite/tip-suite.log` | `2e585b93d1d886548f4a24efe17797552d8eb39038ebb496fffa328b97657c7e` | same | match |
| `suite/compare.json` | `694b9cea0c4918a05eb842a4554a6b1af45b4e3d64fa96f060100aec4d94e2ad` | same | match |
| `focused/audit-readiness.log` | `661c08cfc688c5d67763ac43c93ab7bb6b3b8a318afa5347e77aaaa6e87373cf` | same | match |
| `focused/feature-bytes.log` | `80cb615b2c424488baa365feb3bdb8326f89a3181efe5de241cb0e60798e0fe3` | same | match |
| `focused/fixture-launch.log` | `9a6e34bed5eb9890bf813ac8fb052bed1e198a4b3b22bd8bec59a069b5da5fe4` | same | match |
| `focused/fixture-static.log` | `e972d9aa1f197b4e3910053ce624c59c8c16a177445af8a0ae425f16bd212e65` | same | match |
| `focused/noise-floor.log` | `449f48faab28952069f2e297454c2a3b0f42069bcbc27c7b2b56439fc80297ed` | same | match |
| `focused/smoke-driver.log` | `018f826574689276a18defa9f046f577c2f2cfd45f729b568bb4604cf7f36a68` | same | match |
| `focused/t0-identity.log` | `471c77f65875e4c272e08d0f1104f654c2ee63bed8cefdd055594fbb60385d29` | same | match |

`./DONE` and `./SHA256SUMS` are deliberately not in the seal (they are written after/around it).

The `driver.log` discrepancy is exactly the expected append, not corruption: the file has 61 lines; the sealed hash is the SHA-256 of the first 60 lines (`sed '$d' driver.log | sha256sum` = `80c90104…`), and the only extra line is `D3C_LAUNCHFIXTURE_DONE 2026-12-14T02:14:22Z` (also the content of `DONE`). The last line is the post-seal DONE marker.

Provenance cross-checks:

- `run-record.txt`: tip `8b7ba65f383da9d1184b682ae820b417cdfad346`, `tip_tree 71989e1dd264845e6859b00ebc995da019cde4a8`; the review checkout's `HEAD^{tree}` is `71989e1d…`, matching. `base 8d7b1a3e…` and `harness 100dd560…`, `static_harness 0af0a49c…` match `compare.json` and the pinned lanes.
- The seal's `./paper` tree is content-identical to the review `HEAD` for all 727 checked `r1/` files (2 nested `SHA256SUMS` files are not in the seal, apparently excluded to avoid self-reference); the seal's `./base` tree matches commit `8d7b1a3e` for all 698 checked `r1/` files (same 2 exclusions). The seal's `./harness` and `./harness_static` trees match the local harness checkouts at `100dd560` and `0af0a49c` for all non-`.git` files (only `.git/config`, hooks, index, pack/ref internals differ/are absent, as expected between clones).

## 5. Exact commands used for the main checks

```text
git -C <review> status --short --branch
git -C <review> log --oneline -5
git -C <review> diff --stat e277cf48dbfa0ea811329f457e19ee3ff13c19b7..HEAD
git -C <review> diff --raw e277cf48dbfa0ea811329f457e19ee3ff13c19b7..HEAD
git -C <review> diff --check e277cf48dbfa0ea811329f457e19ee3ff13c19b7..HEAD
sha256sum r1/c3/d3c_smoke.py r1/tests/test_d3c_smoke.py
git show e277cf48dbfa0ea811329f457e19ee3ff13c19b7:r1/c3/d3c_smoke.py | sha256sum
git show e277cf48dbfa0ea811329f457e19ee3ff13c19b7:r1/tests/test_d3c_smoke.py | sha256sum
git grep -n "driver_sha256" ; git grep -n "paper_file_pins\|harness_file_pins"
python3 -m py_compile r1/c3/d3c_smoke.py r1/tests/test_d3c_smoke.py
<venv>/python -m pytest -q -p no:cacheprovider r1/tests/test_d3c_smoke.py -k launch_fixture
<venv>/python -m pytest -q -p no:cacheprovider r1/tests/test_d3c_smoke.py
<focused-lane pytest commands in §4.3>
sha256sum <evidence files> ; grep -n " \./driver\.log$" SHA256SUMS
sed '$d' driver.log | sha256sum        # 80c90104…
python3 (parse FAILED/ERROR lines from suite logs; compare to compare.json)
python3 (hash every sealed ./paper, ./base, ./harness, ./harness_static entry against local trees)
```

## 6. Remote-accepted evidence — what is verified vs inferred

Verified from the copied evidence:

- base/tip suite counts and the exact 64 failure/error IDs;
- zero new/missing failure IDs;
- all seven focused lane PASS counts and no skips;
- the evidence files' hashes (except the known driver.log post-seal append);
- the reviewed tip commit/tree and harness/static-harness commits;
- the sealed `./paper` tree contains the reviewed driver (`101d4bb…`) and test (`c95c2f9e…`).

Inferred / not directly verified:

- the remote Linux `smoke-driver` lane's 44 passed: I only ran 43 passed + 1 macOS-only skip locally; the remote log itself says 44 passed;
- the final `d3c_s2_matched_full_suite/v1` receipt object (with `schema`, `zero_new_failures`, `focused_checks` evidence paths) is **not** in the copied evidence; `suite/compare.json` is the raw comparison, not that receipt. The underlying counts/IDs are verified, but the final receipt artifact itself is unverified;
- the actual `d3c_launch_fixture/v1` artifact (and its four digests) is not in the diff or the copied evidence; I could not build it locally because `huggingface_hub` is missing;
- the actual signed launch-binding addendum is not in the checkout/evidence, so I could not verify that it has been regenerated with `launch_fixture_receipt_path`, `launch_fixture_receipt_sha256`, and `driver_sha256 = 101d4bb…`. The driver will fail closed until it is.

## 7. Recommendation

Accept the code change; it closes the launch-03 failure mode and the tests/logic are sound. Before an actual launch, the coordinator/operator must (a) regenerate the signed addendum with the two new keys and `driver_sha256 = 101d4bb386115c7f1599156e224a4195fca717088d69ae1cf00062f810a1b241`, (b) build the real `d3c_launch_fixture/v1` receipt with `--build-launch-fixture` on the launch host using the host tokenizer cache, (c) bind that artifact's path+SHA-256 in the addendum, and (d) keep the receipt and addendum outside the launch checkout/protected paths. Those are operational prerequisites, not code changes.
