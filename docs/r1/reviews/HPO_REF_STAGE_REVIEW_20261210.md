# Independent tier-E review — HPO-REF CPU stage unit

**Task:** `compute/20261210-01` — P1 HPO-REF preparation (CPU), inert preflight + stage note
**Deliverable branch:** `compute-20261210-hpo-ref` @ `14080a6cb`
**Base:** `76533ec88` (= `origin/main`)
**Reviewer:** fresh independent reviewer; I did not write the deliverable. I worked on the separate
review worktree/branch `review-20261210-hpo-ref-stage` and did not modify the deliverable branch.

I reviewed the six-file additive diff (`docs/r1/authorizations/HPO_REF_STAGE_DRAFT_20261210.md`,
`docs/r1/reports/hpo_ref_stage_20261210/{plan.json,preflight.json,SHA256SUMS}`,
`r1/c3/d3/hpo_stage.py`, `r1/tests/test_d3_hpo_stage.py`) against the task card, PLAN
`R1-D3-HPO-REF` / `R1-D3-PREDECL-R7`, revision 7 of the D.3 pre-declaration, and runbook §2 P1.
I inspected the code paths, recomputed the hashes I could recompute here, recomputed the grid
arithmetic, ran the new unit tests, and ran targeted synthetic checks. I did **not** start a campaign,
charge a worker run, make a manager call, re-hash the external deepthought OpenML cache, or run the
production launcher; those are code/record checks below, not live production.

## 1. Scope, grid and counts

The plan is the exact design: seven `D3.NODES`, two `D3.ARMS_HPO` (`RS`, `SMAC3`), eighteen
`D3.INSTANCE_SEEDS` 6201–6218, one repetition (index 0).

| Quantity | Expected | Observed in `plan.json` |
|---|---:|---:|
| Campaigns | 252 | 252 (126 RS + 126 SMAC3; 36 per node; every `(node, arm, seed)` exactly once) |
| Charged worker runs | 5,040 (`252 × 20`) | `expected.worker_runs = 5040` |
| RS draws maximum | 10,080 (`126 × 80`) | `expected.rs_draws_max = 10080` |
| SMAC3 asks | 2,520 (`126 × 20`) | `expected.smac_asks = 2520` |
| Primary terminal audit seed runs | 2,520 (`252 × 10`) | `expected.audit_runs = 2520` |

I independently recomputed `D3.NODES`, `D3.ARMS_HPO`, `D3.INSTANCE_SEEDS`, `D3.W`,
`D3.HPO_PROPOSAL_CAP`, `D3.K_AUDIT`, and `D3.REPETITIONS` from `r1/c3/d3_analysis.py:73-120`; the plan
and the note match. The smoke seeds 6301–6302 are disjoint from the production grid
(`hpo_stage.py:361-362`). Campaign ids are `HPO-REF__<arm>__<node>__s<seed>__r0`, all unique.

The note's wording "5,040 charged worker runs" and "2,520 audit seed runs" is only an upper bound /
primary-audit projection, not a hard count: an RS campaign may end at the 80-draw `proposal_cap` before
20 charged runs (pre-declaration §5.8; `hpo.d3_hpo_ref.hpo_ended_on`), and the stage also audits the
`Y(w)` snapshots and every kept incumbent (see M4). The arithmetic is right; the note should say "at
most 5,040" and should disclose the secondary audit runs.

## 2. Inert preflight

The recorded receipt is `docs/r1/reports/hpo_ref_stage_20261210/preflight.json` (sha256
`f40a31c4c8b735b6d8aecfadf357ef6630e6ac60725c77cfb52552a0bdad9cc4`). It says:

```
verdict: PASS
inert: true
worker_runs: 0
manager_calls: 0
```

Its `plan_sha256` (`2bca46f7…`) equals `plan.json["plan_sha256"]`, and its `code_commit` /
`harness_commit` equal the plan's. The `preflight()` code path (`hpo_stage.py:399-457`) runs
`_output_check`, `build_plan`, `note_approval`, `_smac_environment`, `_probe_python`,
`_current_worker_environment`, `_host_state` and `_check_constants`; none of those calls
`run_cpu_campaign`, `audit_cpu_campaign`, a worker, or a manager. The code is structurally inert, and
the new test `test_preflight_is_inert_and_seals_zero_usage` asserts the zero fields and the two-file
manifest. This part is sound, subject to the reproducibility defect B4 below.

## 3. Hashes I recomputed

All of these were computed in the review worktree at `14080a6cb`:

| File | sha256 |
|---|---|
| `r1/c3/d3/hpo_stage.py` (launcher) | `f97fc26565c16288d792723a198f1187edcec3084c94491b04cd2b00f1ab8357` |
| `r1/c3/d3_analysis.py` (analysis) | `e10118d32203b77e35399c72ddd63f442dd3fb137b2f6f72830ffd69576c42bb` |
| `docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md` | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| `docs/r1/reports/hpo_ref_stage_20261210/plan.json` (file) | `bb3884f5da30d613ca0cb3a599a7ffb806c33fb6d644ae9e1c3af1daac74c13b` |
| `plan.json["plan_sha256"]` (canonical internal hash) | `2bca46f7d37d00ffc7305aa2c0662c804451fc883a8a02a167cd06686e0360df` |
| `docs/r1/reports/hpo_ref_stage_20261210/preflight.json` | `f40a31c4c8b735b6d8aecfadf357ef6630e6ac60725c77cfb52552a0bdad9cc4` |
| `docs/r1/reports/hpo_ref_stage_20261210/SHA256SUMS` | `8e431b9f97a596f95ec9acdddc74a8c173e20549277b6cf4efd396ae1124c739` |
| `r1/c3/d3_hpo_ref.py` (method/space unit; **not bound** — see B3) | `769f9768adc23aba6aca7f1330447f60f2e9921cd8b754bac5f9186cc077cebb` |
| `r1/c3/d3/hpo_runner.py` (campaign unit; **not bound** — see B3) | `bf317eec0125d236a463108219ee34cee82e3554658b6aa521df34ee2aeb1bbe` |

The note key block's `launcher_sha256`, `analysis_sha256`, `predeclaration_sha256`,
`data_cache_manifest_sha256`, `data_cache_tree_sha256`, `smac_pins_sha256`, `plan_sha256` and
`preflight_receipt_sha256` all equal the corresponding plan/analysis/launcher/receipt values. I also
recomputed the SMAC pins hash:

```
sha256_json(hpo.SMAC_PINS) == f2362f0c15703610ed9202343f635f16d3e55caac1de388ea8a7cf8812a6392c
```

The distinction between the note's `plan_sha256` (canonical internal plan hash `2bca46f7…`) and the
`plan.json` file hash (`bb3884f5…`) is implemented correctly: `build_plan` hashes the dict **before**
adding `plan_sha256` (`hpo_stage.py:391`), and the recomputation over the plan with `plan_sha256`
removed gives `2bca46f7…`. The report `SHA256SUMS` verifies for its two entries (`plan.json`,
`preflight.json`).

I could not re-hash the external OpenML cache (`/work/dwong/screen_fix_20261127/...`); the cache
manifest/tree and the five per-node hashes are internally consistent across the note, plan and
preflight. The plan's node cache hashes are `058343f9…`, `3dc7f6bb…`, `1dc25c43…`, `97951b0b…`,
`36d193ed…`; the tree is `3843b53c…`.

## 4. Configuration spaces and byte-identical G1 starts

`build_plan` calls `_node_space` for each of the seven nodes (`hpo_stage.py:342-357`), which calls
`hpo.load_node_space` and `hpo_runner._start_config`. `load_node_space`
(`r1/c3/d3_hpo_ref.py:251-303`) checks the pinned node config against `NODE_CONFIG_SHA256`, the
`DECLARED_SPACES` bounds, the `editable_symbols`/`allowed_ranges`/`allowed_values`/`active_keys`
proposal-schema fields, the model-type conditional keys, and the dataset-excluded `imputer` on the four
nodes where it is inactive. I recomputed all seven `configs/nodes/<node>.yaml` hashes from the harness
checkout at `9bb416805175149eb87b71f28d77530572aa4bce`: all matched `NODE_CONFIG_SHA256`.

I recomputed the seven start hashes from the harness node files (`config_sha256` of the rendered
editable files) and compared them both with `plan.json` and with the released D.3b outcome table
`docs/r1/reports/d3b_final_20261210/r1_d3_outcome_v2.json`:

| Node | Start hash | Matches plan | Matches D.3b G1 |
|---|---|---|---|
| `digits_mlp` | `d8b8c17bc348…` | yes | yes |
| `openml_breast_w` | `d1116a36fa55…` | yes | yes |
| `openml_climate` | `ffd8dcd00837…` | yes | yes |
| `openml_credit_approval` | `ffd8dcd00837…` | yes | yes |
| `openml_ionosphere` | `ffd8dcd00837…` | yes | yes |
| `openml_sonar` | `d1116a36fa55…` | yes | yes |
| `tabular_mlp` | `b869a8ecad3b…` | yes | yes |

`plan.json` also records the full space-key lists; they match `load_node_space`. This part is sound. The
new test `test_build_plan_has_the_matched_grid_and_matched_starts` only checks internal plan
consistency, not the D.3b/harness comparison; my independent comparison above is the stronger check.

## 5. Production fail-closed checks

`_verify_signed` (`hpo_stage.py:509-539`) does check: `approved: true` / `signed_by: author`
(`note_approval`), stage/label/phase/arms/nodes/instances/W/cap/repetitions/audit/host/workers, the
note's `plan_sha256`, the receipt's `verdict: PASS`, `inert: true`, `worker_runs: 0`, the receipt's
`plan_sha256`, the receipt's sha256 and path, `paper_commit == plan.code_commit`, the launcher hash,
the analysis hash, the pre-declaration hash, the cache tree/manifest hashes, and the SMAC pins hash;
it then checks the launch checkout's tracked `r1/` cleanliness and `paper_commit` ancestry;
`run_stage` checks `jobs` is 1..16 and that `run/` does not already exist before creating anything.
That is a solid base, but it has the following real gaps; B1–B4 are production-blocking or must be
fixed before signature.

## 6. Accounting, STOPs and audit

The 18.53 % STOP is implemented as `rate > 0.1853` (`hpo_stage.py:584-592`), exactly rev-7 §10's
"above 18.53 %" and the note's "at or below 18.53 %" success. The infrastructure rule is implemented in
`hpo.d3_hpo_ref.run_attempts` and `hpo_runner.run_cpu_campaign`: an `InfrastructureFailure` writes
`infrastructure.json` in the lost attempt directory and restarts the campaign in a fresh
`attempt-NNN/`; attempts are unlimited, nothing of the lost attempt is charged, and no date or
wall-clock limit decides (`hpo_stage.py` has no time limit; the only timeout is the pre-declared 600 s
per T0 worker run in `_evaluator`). STOP writes `STOP.json`, no table, no contrast, and preserves the
scene (`hpo_stage.py:624-633`). `_check_constants` enforces the 252/5,040/2,520/2,520/10,080
arithmetic (`hpo_stage.py:460-467`). This matches rev-7 §10 / R1-NO-TIMEOUT / R1-CARD-SHARE in the
code. The note's resource/manager wording has the defects M1 and M4 below.

## 7. Unit tests

Command I ran (exact):

```
cd /Users/wongdowling/Documents/agent_paper_B-workers/compute/.wt-hpo-ref-review-20261210
AR_HARNESS_ROOT=/Users/wongdowling/Documents/agent_paper_B-workers/compute/.wt-hpo-ref-20261210/.harness-9bb41680 \
  /Users/wongdowling/anaconda3/bin/python -m pytest r1/tests/test_d3_hpo_stage.py -q
```

Result: **`8 passed in 2.63s`**. No failure.

I also ran the two related pre-existing suites:

```
8 passed in 2.63s   (test_d3_hpo_stage.py)
1 failed, 29 passed, 2 skipped in 2.55s   (test_d3_hpo_ref.py + test_d3_hpo_runner.py)
```

The one failure is
`test_d3_hpo_runner.py::test_g6_default_runner_uses_the_bound_openml_cache`; its own synthetic
`expected_worker` is built from `metadata.distributions()` without the filtering/dedup that
`r1.c3.audit.worker_runtime` applies, so it is a pre-existing test-environment issue, not a
deliverable change. The deliverable does not touch that test or `r1/c3/d3/audit.py`. This does,
however, confirm that the audit worker-environment check is brittle and that the stage's audit
preflight is the important guard (B2).

## Findings

Severities: **Blocking** = the deliverable cannot be accepted/signed/merged as-is; **Major** = a real
defect or fail-closed gap that must be fixed; **Minor** = correctness/accounting/documentation issue
that must be fixed but is not by itself blocking.

### B1 — Blocking: the signed note at the new filename is never read by production

The note's signing instruction is to **copy** it to
`docs/r1/authorizations/hpo_ref_<YYYYMMDD>.md` and set `approved: true` / `signed_by: author`
(`HPO_REF_STAGE_DRAFT_20261210.md:3-7`). But the plan binds `note_path` to the **draft** path
`docs/r1/authorizations/HPO_REF_STAGE_DRAFT_20261210.md` (`plan.json:2430`), `run` accepts only
`--stage-dir` and `--jobs` (`hpo_stage.py:652-654`), `run_stage` reads `plan.json`/`preflight.json`
from the stage dir (`hpo_stage.py:546-548`), `_verify_signed` resolves `plan["note_path"]` and nothing
else (`hpo_stage.py:510-511`, `_resolve_note` at 496-500), and `note_approval(require_signed=True)`
then refuses because that draft still says `approved: false` (`hpo_stage.py:163-170`). There is no
path by which an author-signed copy at `hpo_ref_<date>.md` can be read. Following the note's own
signing instruction therefore leaves production permanently refusing, while signing the draft in
place contradicts the note's workflow and its "draft" filename.

This is a real production-blocking workflow inconsistency, not a wording issue.

**Minimal fix:** add `--note` to `run` and thread it through `run_stage(..., note_path=...)` /
`_verify_signed(..., note_path=...)`, defaulting to `plan["note_path"]`, so the signed published copy
is read; keep checking its `plan_sha256`, `preflight_receipt_sha256`, `preflight_receipt` and pins.
Alternatively, change the note to sign the bound draft path in place and remove the copy instruction;
the `--note` fix is preferable because it preserves the dated publication convention. Add a test that a
signed copy at a different path is accepted and that the unsigned draft is refused.

### B2 — Blocking: the preflight PASS records an audit environment that is not the frozen §7.2 e1 basis

Rev-7 §7.2 is explicit: every D.3 audit, on deepthought, uses the e1 basis — Python 3.13.15,
scikit-learn 1.8.0, NumPy 2.4.4, pandas 3.0.3, SciPy 1.17.1, `uv.lock` `dd42d018…` — and "a difference
is a STOP" (`D3_PREDECLARATION_DRAFT_20261129_R7.md:484-496`). The P8 record names the e1 interpreter
`/ceph/dwong/r1_prepare_20261025/venv/bin/python` and the same four package versions
(`D3A_P8_HOST_20261128.md:18-20`). The note itself says "The audit follows §7.2"
(`HPO_REF_STAGE_20261210.md:123`).

The recorded preflight `audit_worker` is instead the **SMAC venv**:

```
worker_python: /work/dwong/hpo_ref_smac_20261210/bin/python3
worker_prefix: /work/dwong/hpo_ref_smac_20261210
worker_versions: scikit-learn 1.6.1, numpy 2.4.4, scipy 1.18.1, pandas 2.2.2
```

(`preflight.json:2-11`). That is not a match: sklearn 1.6.1 ≠ 1.8.0, pandas 2.2.2 ≠ 3.0.3, and SciPy
1.18.1 ≠ 1.17.1; the receipt does not record the audit Python version at all. The preflight's
`audit_environment` check (`hpo_stage.py:434`, `_current_worker_environment` at 253-262) merely records
the launcher process's own environment; it never probes or compares the e1 interpreter. `_verify_signed`
only re-binds the receipt (`hpo_stage.py:514-517`), and `hpo_runner.audit_cpu_campaign` passes the
receipt's `audit_worker` to `g6.harness_runner` (`hpo_runner.py:310-320`). The production stage would
therefore either audit with the SMAC venv (off the frozen §7.2 basis, so a STOP under §7.2) or — if the
`python3` resolved by `run_config`'s `worker_runtime` is a different interpreter — stop at the first
audit after all 5,040 worker runs. The preflight must not PASS either way.

**Minimal fix:** add an explicit audit interpreter/environment input (e.g. `--audit-python
/ceph/dwong/r1_prepare_20261025/venv/bin/python`), probe it against the §7.2 pins (Python 3.13.15,
sklearn 1.8.0, NumPy 2.4.4, pandas 3.0.3, SciPy 1.17.1 and the `uv.lock` digest), record it in the
preflight/plan, and make the audit runner use that interpreter (replace the audit `run_command` with
the e1 Python, or invoke `r1/c3/d3/audit_launcher.py` under the e1 env). Alternatively, obtain a signed
author amendment to §7.2 before any preflight PASS. Do not sign this note with the current audit env.

### B3 — Major (fail-closed gap): the campaign unit and method unit are not pinned, and the launch checkout may be any descendant

The note names `r1/c3/d3/hpo_runner.py` as the campaign unit and `r1/c3/d3_hpo_ref.py` as the method /
space / accounting unit (`HPO_REF_STAGE_DRAFT_20261210.md:45-47`). The launcher imports both
(`hpo_stage.py:36-37`, and calls `hpo_runner.run_cpu_campaign` at 483 and
`hpo_runner.audit_cpu_campaign` at 596). Neither file has a sha256 in the note key block
(`HPO_REF_STAGE_DRAFT_20261210.md:15-27`), in `plan.json` (`build_plan` records only
`d3_analysis.py`, the launcher, the pre-declaration, the cache and SMAC: `hpo_stage.py:323-340`,
`367-390`), or in `preflight.json`. `_verify_signed` therefore does not check them (`hpo_stage.py:509-539`).
At launch it only rejects an unclean tracked `r1/` (`_repo_state` at 104-109, `--untracked-files=no`)
and accepts **any descendant** of `paper_commit` (`_is_ancestor` at 537-538). The note's claim that the
launch checkout is "that commit or a docs-only descendant" (`HPO_REF_STAGE_DRAFT_20261210.md:59`) is
not enforced.

Concrete consequence: a later commit that changes `hpo_runner.py` or `d3_hpo_ref.py` — or adds
production code imported by them — passes every launch check as long as the working tree is clean, the
launcher hash still matches, and `paper_commit` is an ancestor. That is a real fail-open path for the
reviewed campaign/method code, contrary to the note's binding. It is not merely theoretical: the
deliverable tip itself is a descendant of `paper_commit` with an `r1/tests` change, showing the
ancestor check is broader than "docs-only".

**Minimal fix:** bind `hpo_runner_sha256` and `d3_hpo_ref_sha256` (better, a `r1/c3` code-tree hash,
since `hpo_runner` imports `audit.py`, `adapter.py`, `snapshots.py`, `features.py`, etc.) in the note
key block, plan and preflight, and check them in `_verify_signed`; re-run the inert preflight and copy
the new receipt. In addition (or instead), enforce the note's docs-only claim with
`git diff --name-only <paper_commit>..HEAD -- r1/c3` empty, or require `HEAD == paper_commit`; if tests
are allowed, restrict the exception to `r1/tests/`. Add a test with a clean later commit that changes
`hpo_runner.py` and assert refusal.

### B4 — Major (reproducibility): the documented preflight command cannot produce the recorded PASS

The note's preflight command uses

```
--repo /work/dwong/hpo_ref_stage_20261210/code
--out  /work/dwong/hpo_ref_stage_20261210
```

(`HPO_REF_STAGE_DRAFT_20261210.md:83-88`), and the receipt/plan confirm the repo is
`/work/dwong/hpo_ref_stage_20261210/code` (`preflight.json:90`; `plan.json` `note_path` relative).
`_output_check` requires the output directory **not to exist** (`hpo_stage.py:289-297`,
`_require(not out.exists(), ...)` at 294). But the output dir is the repo's parent: it necessarily
exists, and it contains `code/`. I reproduced the check with a temporary directory whose `code/` child
was under the proposed `out`:

```
StageStop: the output directory already exists: .../hpo_ref_stage_20261210
```

So the documented preflight cannot yield the recorded `output: PASS` receipt. Either the actual
preflight used a different, fresh output directory (in which case the note's command, receipt path and
`run --stage-dir` are wrong), or the receipt was not produced by the documented command. The report's
two-line `SHA256SUMS` (only `plan.json`/`preflight.json`) is consistent with a small fresh directory,
not with the parent that contains `code/`; the note's "A second copy with the same bytes" does not
resolve which stage directory was actually used. This makes the inert preflight non-reproducible and
undermines the "fresh output path" claim the note makes (`:76-78`).

**Minimal fix:** use a dedicated fresh stage directory outside the checkout, e.g.
`--out /work/dwong/hpo_ref_stage_20261210/stage` (repo remains `/work/.../hpo_ref_stage_20261210/code`),
and update the note's `preflight_receipt`, the production `--stage-dir`, and the report copy
accordingly; re-run the inert preflight and copy the resulting `plan.json`, `preflight.json` and
`SHA256SUMS`. Add a regression test for `_output_check` with a repo inside the proposed out.

### M1 — Major: `stage.json` reports `manager_calls` as the proposal count

`run_stage` writes

```
"manager_calls": sum(int(r["proposals"]) for r in rows)
```

(`hpo_stage.py:617`). `proposals` is the RS draw + SMAC ask count per row; for the full design this
would be in the thousands, while the stage makes **zero** manager calls (there is no manager/LLM in
HPO-REF; `campaign_summary` sets `llm_calls: 0`). The preflight correctly says `manager_calls: 0`
(`preflight.json:87`, `hpo_stage.py:440`), and the note says "Worker runs and manager usage are
reported separately" and "No LLM call is made" (`:52-53`), so the stage's headline field directly
contradicts both. The card requires separate worker-run and manager reporting; this is an accounting
misreport, not a cosmetic name.

**Minimal fix:** write `"manager_calls": 0` and add a separate `"proposals": sum(...)` field (or
rename the sum to `proposals`); add a test asserting both values on a completed stage.

### M2 — Major: the frozen pre-declaration and analysis pins are not checked at preflight/launch

`build_plan` checks the note's `predeclaration_sha256` against the file at the R7 path
(`hpo_stage.py:308-315`) but does **not** check the file against the frozen
`d3_outcome_table.PREDECLARATION_SHA256` (`259605…`). It checks `analysis_sha256` against the note
(`hpo_stage.py:323-326`) but not against rev-7 §9's frozen `e10118d3…`
(`D3_PREDECLARATION_DRAFT_20261129_R7.md:662-665`). `hpo.build_table` checks the pre-declaration pin
only at the very end (`r1/c3/d3_hpo_ref.py:811-821`), after all 252 campaigns and audits; the analysis
hash is not checked against §9 anywhere in the production path. Current values are correct, but a
replaced pre-declaration/analysis file with a correspondingly updated note would PASS the preflight and
spend the full 5,040-run stage before failing (pre-declaration) or run with an unreviewed analysis.
This is a "pin that is not actually checked" against the frozen source.

**Minimal fix:** in `build_plan`/`_verify_signed`, require
`predecl_sha == d3_outcome_table.PREDECLARATION_SHA256` and
`analysis_sha == e10118d32203b77e35399c72ddd63f442dd3fb137b2f6f72830ffd69576c42bb`, and add tests
for both refusals. Keep the note's fields but do not let them override the frozen source.

### M3 — Major: the campaign worker interpreter is recorded but not re-checked at launch

The preflight probes the `--worker-python` and records `worker` (executable, prefix, versions,
`package_list_sha256`) in the receipt (`hpo_stage.py:433`, `_probe_python` at 229-250). At production,
`run_stage` passes only `plan["worker_python"]` (`hpo_stage.py:567-571`), and
`hpo_runner.run_cpu_campaign` only checks that the path is an absolute executable file (`hpo_runner.py:200-209`);
it does not re-probe the packages or compare the receipt's `worker` identity. A changed interpreter (or
package set) at the same path would pass launch silently and change the campaign results, even though
the note lists "worker pin mismatch" as a STOP (`HPO_REF_STAGE_DRAFT_20261210.md:116`). The audit path
does check its expected worker (`hpo_runner.py:310-320`), so the asymmetry is clear.

**Minimal fix:** re-probe `plan["worker_python"]` at `run_stage` start and compare it with
`receipt["worker"]` (the same four fields the audit uses), failing before `run/` is created; add a
test. Alternatively record a hash of the interpreter/package set in the note/plan and check it.

### M4 — Major (test coverage): the new tests bypass the very guards they should protect

The eight tests pass, but:
- `test_run_stage_uses_campaign_and_audit_runners` and `test_run_stage_stop_preserves_the_scene`
  monkeypatch `_verify_signed` to a lambda (`test_d3_hpo_stage.py:159`, `:195`), so the actual
  signature/plan/receipt/launcher/analysis/pre-declaration/cache/SMAC/paper_commit/ancestor/`r1`-clean
  checks are never exercised by the run-flow tests.
- `test_run_stage_requires_a_signed_note` only reaches the `approved: true` refusal; it does not test
  `signed_by`, a valid signed note, a tampered plan/receipt/launcher, a non-ancestor `paper_commit`, a
  dirty `r1`, or the new `--note` path.
- There is no test for `manager_calls` (M1), the unpinned `hpo_runner`/`d3_hpo_ref` (B3), the audit
  environment (B2), the frozen pre-declaration/analysis pins (M2), the worker re-probe (M3), or
  `_output_check` with a repo inside `out` (B4).
- The real `Smac3Backend` / `build_configspace` path is not exercised by the stage preflight or these
  tests; the earlier HPO-REF report itself says the real backend is untested
  (`docs/r1/reports/d3_hpo_ref_20261127/D3_HPO_REF_20261127.md:150-151`), and the SMAC tests use
  `FakeSmac`, which returns only active keys (`test_d3_hpo_ref.py:46-73`). The preflight only checks
  installed versions (`hpo_stage.py:432`); it does not construct a Scenario or ask/tell once.
- `test_build_plan_has_the_matched_grid_and_matched_starts` checks plan-internal consistency, not
  the D.3b/harness comparison; the latter I did by hand (§4 above).

**Minimal fix:** add targeted tests for each guard (signed/unsigned note, note path, tampered
plan/receipt/launcher, non-ancestor, dirty/untracked `r1`, changed `hpo_runner`/`d3_hpo_ref`, audit env,
`manager_calls=0`, frozen pins, out-in-repo) and an inert real-SMAC backend smoke (one ConfigSpace,
one ask/tell, no worker) to the preflight. This is a required condition for a fail-closed claim.

### m1 — Minor: untracked files under `r1/` are ignored by the "clean r1" check

`_repo_state` uses `git status --porcelain --untracked-files=no -- r1`
(`hpo_stage.py:107`), so an untracked production file under `r1/` is not "dirty". The note says
"with `r1/` clean" (`:59`, `:105`). Fix: use `--untracked-files=all` (or omit the flag) for the `r1`
check; add a test.

### m2 — Minor: the hostname and user are recorded but not asserted

`_host_state` records `socket.gethostname()` but the preflight never asserts `deepthought`; it also
does not record/check the note's user `dwong` (note `:35`, `:67`). A 40-CPU host other than
deepthought would PASS. Fix: assert the hostname (and user, if the note is binding) in
`_host_state`/`_check_constants`; add a test.

### m3 — Minor: audit-total and worker-max wording

The note's "5,040 charged worker runs" (`:50`) is the maximum; an RS campaign that ends on the 80-draw
cap has fewer than 20 charged runs (`hpo.d3_hpo_ref.hpo_ended_on`; `ended_on=proposal_cap` is a valid
row). The "2,520 audit seed runs" (`:52`) is the primary terminal audit only; `audit_cpu_campaign`
also audits the `Y(w)` snapshots and every kept incumbent (`hpo_runner.py:289-320`;
`g6.audit_campaign` audits `w5/10/15/20` and the final; `audit_cpu_campaign` audits every keep), and
the P8 record itself gives the secondary `Y(w)` range as ≈3.0–5.7 h and says the kept-incumbent audits
are "not yet bounded" (`D3A_P8_HOST_20261128.md:67-69`). Fix the note to say "at most 5,040" and
"primary terminal audit 2,520; Y(w)/kept audits additional and unbounded"; report the secondary audit
seed-run count or projection separately. This is an accounting/disclosure issue, not a code
correctness issue.

### m4 — Minor: the preflight command is not self-contained

The preflight command uses `--worker-python <reviewed worker python>` (`:87`) rather than the exact
recorded path `/home/dwong/anaconda3/bin/python3` (the receipt's `worker.executable`). Combined with
the missing audit env in the key block, the command cannot be reproduced from the note alone. Fix:
put the exact worker path (and its package pin) in the note/command, and add the e1 audit path once B2
is fixed.

### m5 — Minor: `_verify_signed` does not check `preflight_receipt["manager_calls"] == 0`

It checks `inert is True` and `worker_runs == 0` (`hpo_stage.py:515-516`) but not the receipt's
`manager_calls` (the preflight writes 0). A signed receipt with a nonzero manager count would pass.
Fix: check `manager_calls == 0` too.

### m6 — Minor: preflight does not check `paper_commit` against the plan's code commit

`build_plan` records `code_commit = _repo_state(repo_root)` but never compares the note's
`paper_commit`; only `_verify_signed` does (`hpo_stage.py:523`). A note with a wrong `paper_commit`
can PASS the preflight and then fail production. Fix: check it in `build_plan`/`_check_constants`.

## Required fixes before the coordinator may merge / the author may sign

1. B1: make the signed note path readable (`run --note` or sign the bound path in place) and test it.
2. B2: probe and bind the §7.2 e1 audit interpreter; do not sign with the SMAC venv as the audit env.
3. B3: bind `hpo_runner`/`d3_hpo_ref` (ideally a code-tree hash) and enforce the docs-only/`HEAD`
   condition; re-run the preflight.
4. B4: use a fresh stage directory outside `code/`, re-run the preflight, and update the note's
   receipt/stage-dir commands and the report copy.
5. M1–M3: fix `manager_calls`, the frozen pre-declaration/analysis checks, and the worker re-probe.
6. M4 and m1–m6: add the guard tests and the minor hardening/accounting fixes.
7. Re-run `r1/tests/test_d3_hpo_stage.py` (and the related HPO suites) after the fixes; copy the new
   PASS receipt and plan into the report directory.

## Summary

The design and arithmetic are largely right: the 252-campaign grid, 5,040/10,080/2,520/2,520 counts,
the configuration spaces, the byte-identical G1 starts (matched against the released D.3b table), the
inert preflight path, the 18.53 % STOP, the infrastructure-retry rule, and the hash distinction
between the canonical plan hash and the plan file hash all check out. The eight new tests pass.

However, the unit is not acceptable as-is: the documented signing workflow produces a signed note that
production never reads (B1); the preflight PASS is based on an audit environment that differs from the
frozen rev-7 §7.2 e1 basis (B2); the campaign/method code is not pinned and any clean descendant commit
passes the launch check (B3); and the documented preflight command cannot produce the recorded PASS
(B4). The `manager_calls` accounting is also wrong (M1), and several fail-closed pins are not enforced
(M2–M3). These require code/record changes and a re-run of the inert preflight before the author can
sign and the coordinator can merge.

FINAL VERDICT: NOT ACCEPTED @ 14080a6cb
