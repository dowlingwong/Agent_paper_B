# HPO-REF remedy-A preparation after the compute 179 STOP

**Task.** `compute/20261210-01` — HPO-REF preparation, STOP-remedy section:
"(1) fix `_sigma_table()` … (2) audit every other input the audit/analysis phase reads …
(3) a re-issued note draft … (4) tier-E review; full suite base vs tip."
This record is the engineering preparation only. **No production run, no relaunch and no
audit was started from this branch.**

**Base.** `origin/main` `f09d73f19b1470de4467d15b4cf90609a0993201` (signed note
`b2c4fa1f…`, paper commit `e97890db…`). **Queue.** `origin/coord/coordinator`
`3fb4a43feaf4017184beb4c20d8e328fd2eb2c35` ("HPO-REF STOP — remedy prep carded, author
decision"). **Report parent.** `origin/coord/compute`
`a02d1db4b1bae4ab3cc2d8f85e58568254616252` (report 179).

**Deliverable branch.** `compute-20261210-hpo-remedy`, based on `f09d73f1`.
Its commits are the code fix, the re-issued draft note, this record, and the docs-only post-review
fixes for the tier-E minors. The launch checkout
used for the inert preflight is detached at `f2e134ced83e859811b4c505326794a7e9ea9fbf`
(the note-draft commit); later commits on the branch are `docs/`-only.

## Result (five lines)

- **Root cause fixed.** The production launcher called `dataset.noise_table()` with its
  default argument, the 22 Oct E1 summary, which has no `openml_climate`; all 252 campaigns
  had sealed and the launcher then stopped before the first audit (compute 179). The launcher
  now reads the pinned D28 summary and refuses any other content.
- **Preflight guard added.** `_sigma_table()` checks the D28 sha256
  (`3d12ce05…`), requires all seven D3 nodes, and compares every `sigma_node` bit for bit
  against the frozen G2 constants file (`4f5f686b…`). The inert preflight records a
  `sigma_source` check; stage `stage-20261210g` passes with `verdict: PASS`, `inert: true`,
  `worker_runs: 0`, `manager_calls: 0`.
- **Regression test added.** A test reproduces the exact E1-default failure (no
  `openml_climate`) and requires a `StageStop`; the bug would have been caught by it. Three
  further tests cover the frozen-value match, a wrong D28 sha256 and the preflight wiring.
- **Re-issued draft note prepared.** It binds the fixed launcher (`b6babb5d…`), the new
  canonical plan (`7d831adc…`), the new preflight receipt (`f3bc87c1…`), the fresh stage
  directory `stage-20261210g`, and discloses the STOP and the 3.2185 charged worker-CPU-h.
  `approved: false`; only the author's remedy-A row can sign it.
- **No run, no GPU, no sealed read, no relaunch.** The stopped scene from attempt 1 is
  untouched; this work added no campaign, audit, worker run or manager call.

## Root cause

`_sigma_table()` is called once per stage, after the campaign phase and before the first
audit, to standardise `Y / sigma_node`. On `main` it was:

```python
table = noise_table()          # dataset.noise_table(summary_path=REPO / E1_SUMMARY)
```

The default is `results/r1/pilot/E1_20261022T214606Z/summary.json`. That table predates the
OpenML pool extension and has no `openml_climate`; the first `sigma[campaign["node"]]`
lookup for an `openml_climate` campaign raised `KeyError: 'openml_climate'`. The inert
preflight never called this stage-level helper and the engineering smoke used only
`digits_mlp` and `openml_breast_w`, so neither caught it. The pinned D.3 source is
`r1.c3.d3_analysis.NOISE_SOURCE_PATH` =
`results/r1/noise/D28_REPAIR_20261027/summary.json`, sha256 `3d12ce05…`; it has all seven
nodes and reproduces the D.3a `sigma_node` values exactly.

## Fix (single launcher file)

`r1/c3/d3/hpo_stage.py`:

- Adds `D3_CONSTANTS_PATH` / `D3_CONSTANTS_SHA256` for the frozen G2 constants file
  `docs/r1/reports/d3_g2_20261127/d3_constants.json` (`4f5f686b…`).
- Rewrites `_sigma_table()` to: refuse the sealed path; hash-check the pinned D28 summary;
  call `dataset.noise_table(summary_path)` with that explicit path; refuse a missing D3
  node; hash-check the frozen constants file; and require each computed `sigma_node` to
  equal the frozen D.3a value by `float.hex()` (exact IEEE-754 equality). Any failure raises
  `StageStop`, which the run writes into `STOP.json`; no value is substituted.
- Adds `_sigma_source_check()` and a preflight `sigma_source` check, and writes its detail
  (paths, sha256s and the seven values) into `preflight.json`.
- Does **not** change `r1/c3/d3_analysis.py` (its sha256 stays the frozen rev-7 §9
  `e10118d3…`), the pre-declaration, the outcome schema, the grid, seeds, cache, workers or
  host.

`r1/tests/test_d3_hpo_stage.py`: four tests.

| Test | What it pins |
|---|---|
| `test_sigma_table_matches_the_frozen_d3a_values` | all seven nodes and exact values; equality with the frozen constants file |
| `test_sigma_table_refuses_the_e1_default` | the exact production failure: an E1 table without `openml_climate` raises `StageStop`, not `KeyError` |
| `test_sigma_table_refuses_a_wrong_noise_source_sha` | a changed D28 summary is refused |
| `test_preflight_records_a_sigma_source_failure` | a failing sigma table makes preflight `FAIL` with a `sigma_source` check, so the stage cannot pass preflight |

## Audit of the other audit/analysis inputs

The same failure class is "a helper reads an unbound default instead of the frozen source".
The run path was read end to end; the only such default was `_sigma_table()`.

| Input / helper | Where it is read | Finding |
|---|---|---|
| `sigma_node` | `_sigma_table()` → `g6` audit `--sigma` and `hpo.build_table` | **was the bug**; now D28 sha256 + exact frozen-value check |
| Campaign start configuration | `build_plan` → `node_inputs.start_config_sha256`; `hpo_runner` checks `expected_start_sha256` | explicit per-campaign hash; no default |
| Harness | `_pinned_harness`, `plan["harness_commit"]`, `hpo.HARNESS_PIN` | pinned commit checked at preflight and launch |
| Pre-declaration | `build_plan` → `PREDECL_SHA256`, note field | frozen rev-7 sha256 checked against a constant |
| Analysis script | `build_plan` → `ANALYSIS_SHA256`, note field; `_verify_signed` re-checks | frozen rev-7 §9 sha256; unchanged by this fix |
| Campaign worker | `_probe_campaign_worker` / `WORKER_PINS`; re-probed at launch | explicit package versions; a difference is a STOP |
| Audit worker | `_probe_audit_python` / `AUDIT_PINS`; `_same_worker` at launch | explicit Python/SciPy/sklearn/NumPy/pandas pins |
| SMAC3 environment | `_smac_environment` / `hpo.SMAC_PINS` | exact distributions; no fallback version |
| OpenML cache | `_cache_manifest`, `data_cache_tree_sha256`, per-node hashes | tree and manifest sha256; campaigns and audits pass the expected hash |
| Audit subprocess | `hpo_audit_exec --sigma … --cache … --expected-worker …` | receives sigma, cache and worker identity explicitly; reads no noise default |
| `d3_outcome_table.sigma_from_noise_source` | not called by HPO-REF | explicit `D3.NOISE_SOURCE_PATH` and sha256 check |
| Later `d3_analysis analyse --hpo-ref` | `main()` → `verify_sigma_against_noise_source(d3a["sigma_node"])`, then `analyse()` → `check_pair(d3a, hpo)` | `check_pair` requires `hpo["sigma_node"] == d3a["sigma_node"]` exactly and the same `noise_source_sha256`, so the HPO header is validated transitively against the pinned D28 through the directly verified D.3a header; it does not re-derive the HPO values separately. The HPO header is produced only by the verified `_sigma_table()` and its sealed table sha256 is recorded. The frozen section-9 script is unchanged (`e10118d3…`); no rev-7 supersession is needed for this remedy. |

`dataset.noise_table()` keeps its historical E1 default for legacy callers; changing that
default would change other stages' tables and is outside this card. The HPO stage no longer
relies on it.

## Inert preflight (stage-20261210g)

| Item | Value |
|---|---|
| Host | deepthought (`dwong`), CPU only |
| Checkout | `/work/dwong/hpo_ref_stage_20261210/code-remedy`, detached `f2e134c` |
| Command | `python -m r1.c3.d3.hpo_stage preflight --repo …/code-remedy --harness /work/dwong/d3-audit-harness-20261128 --note …/HPO_REF_STAGE_REISSUE_DRAFT_20261210.md --data-cache-root /work/dwong/screen_fix_20261127/data_cache_20261127T134927Z --worker-python /ceph/dwong/r1_prepare_20261025/venv/bin/python --audit-python … --workers 8 --out …/stage-20261210g` |
| Driver | `/work/dwong/hpo_ref_smac_20261210/bin/python` |
| Verdict / usage | `PASS`; `inert: true`; `worker_runs: 0`; `manager_calls: 0` |
| `preflight.json` | sha256 `f3bc87c1f2276b3d4ece6bb4487e13b63f2e07f79266b3e6eba38fd609474738` |
| `plan.json` | sha256 `f78d6ffb28848cf76e087c55bddb94becf41b014b70dfa40be5e39978612acec` |
| Canonical `plan_sha256` | `7d831adc567c1ecbe2e2b8d0b24ab3f084c567516174404e757d45df9f76c51e` |
| Checks | `output`, `note_and_pins`, `note_approval`, `smac_environment`, `worker_environment`, `audit_environment`, `host`, `constants`, **`sigma_source`** — all `PASS` |

`sigma_source` detail recorded in the receipt:

```json
{"constants_path": "docs/r1/reports/d3_g2_20261127/d3_constants.json",
 "constants_sha256": "4f5f686be8f0210bcb27dfe0968296d68cf54e7266fb72c9038e741163776a93",
 "noise_source_path": "results/r1/noise/D28_REPAIR_20261027/summary.json",
 "noise_source_sha256": "3d12ce058c584d862b683bf9e0c79b8c1f7609343c7b62b839c00c4a83c34310",
 "sigma_node": {"digits_mlp": 0.006613322803772441,
                "openml_breast_w": 0.006242116126275927,
                "openml_climate": 0.005471612522515804,
                "openml_credit_approval": 0.014616679475904568,
                "openml_ionosphere": 0.042374963971105996,
                "openml_sonar": 0.046392368714306215,
                "tabular_mlp": 0.0035613789827285583}}
```

The receipt and plan bytes are committed under
`docs/r1/reports/hpo_ref_remedy_20261210/captures/` with their own `SHA256SUMS`
(4/4 verify, including the suite comparison). The preflight made no campaign, audit or manager call and took no CPU lease.

## Re-issued draft note

`docs/r1/authorizations/HPO_REF_STAGE_REISSUE_DRAFT_20261210.md`, sha256
`387960d24f6c9bb998b5ddff5e91994e924422cb8aa09ad546d28d8c22ed9167` at the committed
tip (the key block was filled from the stage-20261210g preflight after the preflight
checkout). It is a copy of the signed 10 Dec note with only the remedy-A changes:

| Field | Value |
|---|---|
| `approved` / `signed_by` | `false` / `<pending>` — the author's row is required |
| `paper_commit` | `f2e134ced83e859811b4c505326794a7e9ea9fbf` (the preflight checkout) |
| `launcher_sha256` | `b6babb5df75de6c64306be9f77d2a3461a3ac173e4292bf123ee39e81f7116bb` |
| `plan_sha256` | `7d831adc567c1ecbe2e2b8d0b24ab3f084c567516174404e757d45df9f76c51e` |
| `preflight_receipt` | `/work/dwong/hpo_ref_stage_20261210/stage-20261210g/preflight.json` |
| `preflight_receipt_sha256` | `f3bc87c1f2276b3d4ece6bb4487e13b63f2e07f79266b3e6eba38fd609474738` |
| Scope / grid / seeds / host | unchanged: 252 campaigns, W = 20, seven T0 nodes, 6201–6218, deepthought CPUs 0–23 |

It adds a "Re-issue after the compute 179 STOP (remedy A)" section: all 252 campaigns sealed
(5,040/5,040 worker successes, 0 failures, 3.218482943 worker-CPU-h), the launcher then
stopped with `KeyError: 'openml_climate'`, no audit/table/contrast exists, the stopped scene
is preserved and verified 11,757/11,757, and this re-issue is a full fresh re-run (no resume).
It also adds an explicit signing instruction: the signed copy changes the title and replaces the
opening "re-issued draft"/"This file authorizes nothing" wording, so the signed copy never carries the
stale draft prose that the STOP report disclosed. The unsigned draft itself keeps that wording
consistently with `approved: false`. The production-launch paragraph now says the signed copy must have
`approved: true` and `signed_by: author` (the draft key block itself stays `false`/`<pending>`). The
first attempt's 3.2185 CPU-h stays charged and reported; the fresh re-run is projected at
≈ 9.0–13.7 CPU-h total, bounded at ≈ 37.5 h.

## Tests and checks

| Check | Result |
|---|---|
| `pytest r1/tests/test_d3_hpo_stage.py` | **22 passed** |
| `pytest r1/tests/test_d3_hpo_ref.py test_d3_hpo_runner.py test_d3_analysis.py test_d3_outcome_table.py` | **127 passed, 2 skipped, 18 subtests passed** |
| Full `r1/tests`, base `f09d73f1` vs code tip (code identical to `59bcae484`) | **same 136 FAILED/ERROR IDs, zero new**; base 5446 passed / 133 failed / 3 errors, tip 5450 passed / 133 failed / 3 errors (the 4 new tests pass); `captures/suite-comparison.txt` |
| `git diff --check`, docs-only after the code commit | clean |
| Sealed inputs | no test/evaluation/T1 label or sealed path read; no campaign or audit run |

## Required hashes

| Item | SHA-256 |
|---|---|
| Deliverable code commit (`r1/c3/d3/hpo_stage.py` last changed) | `59bcae484a415bcbcecfcc25556fd70aa99f9796` |
| `r1/c3/d3/hpo_stage.py` | `b6babb5df75de6c64306be9f77d2a3461a3ac173e4292bf123ee39e81f7116bb` |
| `r1/tests/test_d3_hpo_stage.py` | `de25b3212dfa5e360be8356d89011f4fb63d8ca5f8636e681060c0b071412de9` |
| Re-issued draft note | `273c796437a8ff7aa348909d436da140f2d38f5fd8b9f2f93047fad801e30e45` |
| `captures/preflight.json` | `f3bc87c1f2276b3d4ece6bb4487e13b63f2e07f79266b3e6eba38fd609474738` |
| `captures/plan.json` | `f78d6ffb28848cf76e087c55bddb94becf41b014b70dfa40be5e39978612acec` |
| Canonical `plan_sha256` | `7d831adc567c1ecbe2e2b8d0b24ab3f084c567516174404e757d45df9f76c51e` |
| D28 noise summary | `3d12ce058c584d862b683bf9e0c79b8c1f7609343c7b62b839c00c4a83c34310` |
| Frozen G2 constants file | `4f5f686be8f0210bcb27dfe0968296d68cf54e7266fb72c9038e741163776a93` |
| Frozen rev-7 analysis script (unchanged) | `e10118d32203b77e35399c72ddd63f442dd3fb137b2f6f72830ffd69576c42bb` |
| `captures/suite-comparison.txt` | `7c9535dff4e08d78299c65d509f3243858c9084752c52414dbbdd56d135448b4` |

## Review

Tier-E independent review: `review-20261210-hpo-remedy` @
`9e897d0654c7caa9bbf75e36ef3be70a5b72d1ad`,
`docs/r1/reviews/HPO_REF_REMEDY_REVIEW_20261210.md` sha256
`0ec421131828998e1a94ec806872bf6a7f92a986c1ca72267fe76c833c960061`:
**ACCEPTED WITH MINORS @ `d27fee8f6`** (M1–M3 documentation/wording; N1–N2 test/root-resolution
nits). M1–M3 are fixed in the post-review commit on this branch: this record names the existing
`check_pair(d3a, hpo)` transitive sigma check (M1), the note points at the correct second copy of the
stage-20261210g receipt/plan (M2), and the note adds the signing instruction that removes the stale
draft/“authorizes nothing” prose from a signed copy (M3). N1–N2 are left as disclosed nits because
changing the test or code would change the preflight/note binding for no evidence gain. The recheck
verdict on the fixed tip is in the `coord/compute` report.

## What happens next

1. **Coordinator:** take the STOP remedy to the author as remedy A (one line), then publish
   the signed note and the release row. Do not launch attempt 1.
2. **Author:** sign the re-issued note after the reviewed unit and the coordinator's check.
3. **Compute after signature:** launch exactly once with `--stage-dir
   /work/dwong/hpo_ref_stage_20261210/stage-20261210g`, `--note` the signed copy, `--jobs 8`,
   CPUs 0–23; report per batch; seal; independent review; then the single `d3_analysis
   analyse --hpo-ref` run. Any STOP: report, do not relaunch without the coordinator.
4. **Blocked / unchanged:** `compute/20261210-02` D.3c stays at its six prerequisites
   (report 166). A4 item 9 waits for Local's runner and coordinator admission. Gemma
   attempt 3 waits behind HPO-REF and D.3c.
5. **Next round should check:** the author's remedy decision, the signed note's publication,
   and whether D.3c prerequisites or A4 item 9 became ready. No Paper B job should be
   running; this round submitted none.

**Decided alone:** fixed only the launcher (not `dataset.noise_table`'s legacy default or the
pinned analysis script), used the frozen G2 constants file as the independent expected-value
source, kept the note unsigned and the stage directory fresh, and disclosed the read-side
analysis gap rather than changing a signed pin.
