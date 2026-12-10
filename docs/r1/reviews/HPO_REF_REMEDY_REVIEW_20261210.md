# HPO-REF remedy A — independent tier-E review

**Reviewed deliverable tip:** `d27fee8f6d1e08db15deba781cf7b3429a8e4433` (`compute-20261210-hpo-remedy`)
**Base:** `origin/main` `f09d73f19b1470de4467d15b4cf90609a0993201` (signed note `b2c4fa1f…`, paper commit `e97890db…`)
**Code-fix commit:** `59bcae484a415bcbcecfcc25556fd70aa99f9796` (`r1/c3/d3/hpo_stage.py` last changed)
**Review branch:** `review-20261210-hpo-remedy` (this commit)
**Prior state:** compute 179 STOP after 252/252 campaigns, no audit; prepared remedy A (full re-run, no resume)

## Independence and scope

I am a fresh independent tier-E reviewer. I did not write the deliverable. I worked only in this
checkout, changed no deliverable file, pushed nothing, SSH'd nowhere, started no campaign or job, and
read no sealed/test/evaluation label or file under a sealed path. I read the deliverable diff, the code,
the tests, the note and the record; I ran only local tests and read-only hash/git checks. The only file
I wrote is this review.

The full diff `origin/main...HEAD` changes exactly nine paths:
`r1/c3/d3/hpo_stage.py`, `r1/tests/test_d3_hpo_stage.py`, the re-issued note, the record, and five
files under `docs/r1/reports/hpo_ref_remedy_20261210/` (`RECORD.md`, `captures/{SHA256SUMS,plan.json,
preflight.json,preflight-stdout.txt,suite-comparison.txt}`). No analysis, design, frozen pin, signed
note, result or sealed path changed. `git diff --check origin/main...HEAD` rc 0.

## What I checked

### 1. Branch, base and scope

```
$ git rev-parse HEAD
d27fee8f6d1e08db15deba781cf7b3429a8e4433
$ git merge-base origin/main HEAD
f09d73f19b1470de4467d15b4cf90609a0993201
$ git diff --name-status origin/main...HEAD
A  docs/r1/authorizations/HPO_REF_STAGE_REISSUE_DRAFT_20261210.md
A  docs/r1/reports/hpo_ref_remedy_20261210/RECORD.md
A  docs/r1/reports/hpo_ref_remedy_20261210/captures/SHA256SUMS
A  docs/r1/reports/hpo_ref_remedy_20261210/captures/plan.json
A  docs/r1/reports/hpo_ref_remedy_20261210/captures/preflight-stdout.txt
A  docs/r1/reports/hpo_ref_remedy_20261210/captures/preflight.json
A  docs/r1/reports/hpo_ref_remedy_20261210/captures/suite-comparison.txt
M  r1/c3/d3/hpo_stage.py
M  r1/tests/test_d3_hpo_stage.py
```

`git diff f09d73f19..HEAD -- docs/r1/authorizations/hpo_ref_20261210.md docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md r1/c3/d3_analysis.py r1/c3/dataset.py` is empty:
the signed note, the frozen pre-declaration, the frozen analysis script and `dataset.py` are unchanged.
The branch added no `run/`, `STOP.json`, table, audit or result artefact.

### 2. The launcher fix

`_sigma_table()` now imports the pinned source from `r1.c3.d3_analysis` rather than using a helper
default:

```python
summary = REPO / D3.NOISE_SOURCE_PATH          # results/r1/noise/D28_REPAIR_20261027/summary.json
analysis_guard.refuse_sealed(summary)
if hashlib.sha256(summary.read_bytes()).hexdigest() != D3.NOISE_SOURCE_SHA256:
    raise StageStop(...)
table = noise_table(summary)                    # explicit path, not noise_table()
missing = [node for node in D3.NODES if node not in table]
if missing:
    raise StageStop(...)
sigma = {node: float(table[node]["sigma_node"]) for node in D3.NODES}
...
if hashlib.sha256(constants_path.read_bytes()).hexdigest() != D3_CONSTANTS_SHA256:
    raise StageStop(...)
frozen = json.loads(constants_path.read_text(encoding="utf-8"))["nodes"]
wrong = {node: (sigma[node], frozen[node]["sigma_node"]) for node in D3.NODES
         if float(frozen[node]["sigma_node"]).hex() != sigma[node].hex()}
if wrong:
    raise StageStop(...)
```

I recomputed the actual files and values:

```
$ sha256sum results/r1/noise/D28_REPAIR_20261027/summary.json \
            docs/r1/reports/d3_g2_20261127/d3_constants.json \
            r1/c3/d3_analysis.py
3d12ce058c584d862b683bf9e0c79b8c1f7609343c7b62b839c00c4a83c34310  results/r1/noise/D28_REPAIR_20261027/summary.json
4f5f686be8f0210bcb27dfe0968296d68cf54e7266fb72c9038e741163776a93  docs/r1/reports/d3_g2_20261127/d3_constants.json
e10118d32203b77e35399c72ddd63f442dd3fb137b2f6f72830ffd69576c42bb  r1/c3/d3_analysis.py
```

`_sigma_table()` returns all seven `D3.NODES` values; each equals the frozen G2 constant exactly
(`float.hex()` equality), e.g. `openml_climate = 0.005471612522515804`,
`openml_sonar = 0.046392368714306215`. `D3.NODES` is exactly the seven nodes
(`digits_mlp`, `openml_breast_w`, `openml_climate`, `openml_credit_approval`,
`openml_ionosphere`, `openml_sonar`, `tabular_mlp`). The G2 constants sha is also the pin in the
frozen revision-7 pre-declaration (`docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md`).

I reproduced the pre-fix failure with the old call shape:

```
$ ... python -c 'from r1.c3.dataset import noise_table; from r1.c3 import d3_analysis as D3; ...'
pre-fix behaviour: KeyError 'openml_climate'
```

The default E1 table has `openml_blood_transfusion`, `openml_credit_g`, `openml_qsar_biodeg`,
`openml_wdbc` and the others, but not `openml_climate`; the old comprehension therefore raised
`KeyError`, exactly as compute 179 reported. The new code refuses the E1 table with `StageStop`
(`"lacks the D.3 nodes"`), not with a substituted value. The hash guard cannot be bypassed by the
default because the call now always passes the explicit pinned path; the `missing` check covers all
seven nodes; the constants comparison is exact, not a tolerance; and each failure raises `StageStop`.
The only exception types not converted are a malformed pinned JSON/`sigma_node` key (`KeyError`/
`ValueError`), but the pinned bytes are sha256-guarded, so those cannot occur without a hash mismatch
first. This is not a swallowed exception or a value substitution.

The new `sigma_source` preflight check is wired into `preflight()` and its detail is written to
`preflight.json`. A failure is recorded as a `FAIL` check and `preflight()` then raises
`StageStop("preflight FAIL: … sigma_source …")`; the stage cannot pass preflight with a bad table.

### 3. Tests (run locally)

```
$ AR_HARNESS_ROOT=/tmp/pbw-harness-pin-9bb41680 PYTHONDONTWRITEBYTECODE=1 \
  /Users/wongdowling/Documents/agent_paper_B-workers/compute/.venv/bin/python -B -m pytest \
  -q -p no:cacheprovider r1/tests/test_d3_hpo_stage.py
......................                                                   [100%]
22 passed in 1.83s

$ ... pytest -q -p no:cacheprovider r1/tests/test_d3_hpo_stage.py -k sigma -v
4 passed, 18 deselected in 1.10s

$ ... pytest -q -p no:cacheprovider r1/tests/test_d3_hpo_ref.py \
  r1/tests/test_d3_hpo_runner.py r1/tests/test_d3_analysis.py r1/tests/test_d3_outcome_table.py
127 passed, 2 skipped, 18 subtests passed in 5.41s
```

The harness is the clean pin `9bb416805175149eb87b71f28d77530572aa4bce` (Python 3.12.8, pytest 9.2.0).
The four new tests cover: the exact seven values and constants match; the E1-default failure becomes
`StageStop`; a wrong D28 sha becomes `StageStop`; and a failing sigma table makes preflight `FAIL` with
a `sigma_source` check. The E1-default test would have failed on the pre-fix launcher (old code raised
`KeyError`, not `StageStop`). The claimed "22 passed" is correct.

### 4. Hashes, note binding and ancestry

I recomputed every row of the record's "Required hashes" table from the committed bytes:

| Item | Recorded | Observed |
|---|---|---|
| `r1/c3/d3/hpo_stage.py` | `b6babb5d…` | `b6babb5df75de6c64306be9f77d2a3461a3ac173e4292bf123ee39e81f7116bb` |
| `r1/tests/test_d3_hpo_stage.py` | `de25b321…` | `de25b3212dfa5e360be8356d89011f4fb63d8ca5f8636e681060c0b071412de9` |
| re-issued note | `387960d2…` | `387960d24f6c9bb998b5ddff5e91994e924422cb8aa09ad546d28d8c22ed9167` |
| `captures/preflight.json` | `f3bc87c1…` | `f3bc87c1f2276b3d4ece6bb4487e13b63f2e07f79266b3e6eba38fd609474738` |
| `captures/plan.json` | `f78d6ffb…` | `f78d6ffb28848cf76e087c55bddb94becf41b014b70dfa40be5e39978612acec` |
| canonical `plan_sha256` | `7d831adc…` | recomputed `7d831adc567c1ecbe2e2b8d0b24ab3f084c567516174404e757d45df9f76c51e` |
| D28 summary | `3d12ce05…` | `3d12ce058c584d862b683bf9e0c79b8c1f7609343c7b62b839c00c4a83c34310` |
| G2 constants | `4f5f686b…` | `4f5f686be8f0210bcb27dfe0968296d68cf54e7266fb72c9038e741163776a93` |
| analysis script | `e10118d3…` | `e10118d32203b77e35399c72ddd63f442dd3fb137b2f6f72830ffd69576c42bb` |
| `captures/suite-comparison.txt` | `7c9535df…` | `7c9535dff4e08d78299c65d509f3243858c9084752c52414dbbdd56d135448b4` |

`shasum -a 256 -c docs/r1/reports/hpo_ref_remedy_20261210/captures/SHA256SUMS` reports
`preflight.json: OK`, `plan.json: OK`, `preflight-stdout.txt: OK`, `suite-comparison.txt: OK` (4/4).
The canonical plan hash recomputes from `plan.json` with the field removed, exactly
`sha256_json(plan)`. The D28 and G2 hashes are the literal constants in the code and the frozen
pre-declaration.

The note's bound fields verify: `launcher_sha256 = b6babb5d…` (matches the code and plan),
`plan_sha256 = 7d831adc…`, `preflight_receipt = /work/dwong/hpo_ref_stage_20261210/stage-20261210g/preflight.json`,
`preflight_receipt_sha256 = f3bc87c1…`, `paper_commit = f2e134ced…`, `approved: false`,
`signed_by: <pending>`, `analysis_sha256 = e10118d3…`, and the unchanged cache/SMAC/pre-declaration/
worker pins. The receipt has `verdict: PASS`, `inert: true`, `worker_runs: 0`, `manager_calls: 0`,
`code_commit: f2e134ced…`, `harness_commit: 9bb41680…`, and all nine checks `PASS` including
`sigma_source`; its `sigma_source` detail carries the two pinned paths/hashes and the seven values.

`git merge-base --is-ancestor 59bcae484 f2e134ced` succeeds, and
`git show f2e134ced:r1/c3/d3/hpo_stage.py | sha256sum` is `b6babb5d…`, so the note's
`paper_commit` is a descendant of the code commit and contains the fixed launcher bytes. The current
tip's launcher and test-file hashes are identical to `f2e134ced`; `git diff --name-status
f2e134ced..HEAD` is docs-only.

The note diff against the signed `docs/r1/authorizations/hpo_ref_20261210.md` contains only the
intended remedy changes: the re-issue title/opening paragraph, the new `approved: false` /
`signed_by: <pending>` key block, the new `paper_commit`/`launcher_sha256`/`preflight_receipt`/
`preflight_receipt_sha256`/`plan_sha256`, the new `stage-20261210g` paths, the new STOP-disclosure
section, the sigma-table sentence in the preflight section, and the corrected production-launch
approval wording (`approved: true` / `signed_by: author`). The scope, grid, seeds, W, proposal cap,
repetitions, audit K, host, workers, CPU block, cache/SMAC/worker/analysis/pre-declaration pins are
unchanged.

### 5. Audit of the other audit/analysis inputs

I read the run path end-to-end. The audit receives sigma, cache and worker identity explicitly
(`_subprocess_audit` → `hpo_audit_exec --sigma --cache --expected-worker`), `hpo.build_table` takes
`sigma_node` as an argument, and `d3_analysis` verifies the D.3a header against the pinned D28. The
other pinned inputs (start configs, harness, pre-declaration, analysis script, campaign/audit workers,
SMAC pins, cache tree/manifest) are explicitly hashed or version-checked; I found no other
unbound-default read on the HPO-REF audit/analysis path. `dataset.noise_table()`'s historical E1
default remains for legacy callers (other stages), which the record discloses as out of scope for this
card; the HPO stage no longer calls it without a path. `d3_outcome_table.sigma_from_noise_source` is
not called by HPO-REF.

The record's residual-gap row is **incomplete**, not the code: see M1 below. The described direct
re-derivation of the HPO header is absent, but the frozen script does validate the HPO `sigma_node`
transitively via `check_pair(d3a, hpo)`. The gap as described therefore does **not** block this remedy;
the frozen analysis sha `e10118d3` must not change and did not change, and no rev-7 supersession is
needed merely to close this row.

### 6. Suite comparison

The capture says base `f09d73f1` vs tip `f68dab6c9` (code bytes equal `59bcae484`; later commits
docs-only). I verified the tip code bytes equal the current code (`b6babb5d` launcher, `de25b321`
tests) and `git diff f68dab6c9..HEAD` is docs-only.

The raw logs named in the capture still exist and their digests match the capture:

```
$ sha256sum /tmp/pbw-suite-base-9bb41680.log /tmp/pbw-suite-tip-9bb41680.log
3df1b2ae…  /tmp/pbw-suite-base-9bb41680.log
f0218fec…  /tmp/pbw-suite-tip-9bb41680.log
$ grep -E '^(FAILED|ERROR) ' base.log | sort > /tmp/base_ids.txt
$ grep -E '^(FAILED|ERROR) ' tip.log  | sort > /tmp/tip_ids.txt
$ diff /tmp/base_ids.txt /tmp/tip_ids.txt
(empty; rc 0)
$ tail -1 base.log; tail -1 tip.log
133 failed, 5446 passed, 165 skipped, 3 warnings, 3 errors, 71 subtests passed in 777.88s (0:12:57)
133 failed, 5450 passed, 165 skipped, 3 warnings, 3 errors, 71 subtests passed in 777.87s (0:12:57)
```

The two failure/error sets are exactly 136 IDs each (133 FAILED + 3 ERROR), identical, zero new and
zero fixed; the tip has four more passes, the four new stage tests. All 136 IDs in the capture are
unique and resolve to existing test modules/functions at the tip. The claimed "same 136
FAILED/ERROR IDs, zero new" is fully supported. The raw logs are not committed, but their digests are
in the capture and I verified them.

### 7. No run, no signed-pin change, STOP disclosure

The preflight receipt is inert (`worker_runs: 0`, `manager_calls: 0`, `verdict: PASS`) and the branch
contains no run/audit/table artefact. The signed note `hpo_ref_20261210.md` is byte-identical to
base (`b2c4fa1f…`); the frozen pre-declaration, analysis script and D28/G2 files are unchanged; no
existing pin constant was edited.

I checked the STOP disclosure against the committed report/captures on the STOP branch
(`report 179` at `a02d1db4b`, deliverable `1d4a2ad58`):

- `campaigns.json`: 252 campaigns, 5,040 worker successes, 0 failures, 0 zero-success campaigns,
  `3.2184829430555557` worker-hours (`3.218482943` rounded) — matches the record and the note.
- `run-SHA256SUMS.txt`: 11,757 lines, zero `run/audits/` entries and zero
  `outcome_table`/`stage.json` entries — matches "11,757/11,757, no audit".
- `STOP.json`: `KeyError: 'openml_climate'`, `records: 252`, `status: STOP`, and the stopped stage is
  `stage-20261210f`; the fixture traceback points at the old `_sigma_table()` comprehension.
- `prod-20261210a.rc` = 1; the scene and no-relaunch statements are consistent with the report.

The record's five-line result and the note's STOP-disclosure numbers are therefore correct where
checkable.

## Findings

### M1 — The record's "residual gap" row omits the existing transitive HPO-sigma check (docs only)

`r1/c3/d3_analysis.py` `main()` calls `verify_sigma_against_noise_source(d3a["sigma_node"])`
(line 892), then `analyse()` calls `check_pair(d3a, hpo)` (line 805). `check_pair` requires
`d3a["sigma_node"] == hpo["sigma_node"]` exactly (dict equality) and the same
`noise_source_sha256` (lines 476-479). So the frozen analysis *does* validate the HPO header's sigma
against the D28 source transitively through the verified D.3a header; it does not perform a separate
direct re-derivation, but it is not an unvalidated read. The record's row says only that
`validate_table(hpo)` checks keys/positivity and "does not re-derive the HPO values", then recommends
a rev-7 supersession to close the gap. That overstates the gap and could prompt an unnecessary change
to a frozen script. Correct the row to name `check_pair(d3a, hpo)` and drop/qualify the
"rev-7 supersession" recommendation. Not blocking: the launcher writes the exact frozen values and the
analysis still validates them transitively; the frozen analysis sha `e10118d3` is unchanged.

### M2 — The note's "second copy" path is wrong (fix before signature)

Note lines 149-151: "A second copy with the same bytes is kept under
`docs/r1/reports/hpo_ref_stage_20261210/` for review." That directory still holds the old
stage-20261210f receipt `83a3628a…` and plan `b1694cd6…`; the new stage-20261210g receipt is
`docs/r1/reports/hpo_ref_remedy_20261210/captures/preflight.json` (`f3bc87c1…`) and the new plan is
`…/captures/plan.json` (`f78d6ffb…`). The hash-bound key block and the record's captures section are
correct; only this sentence points at the wrong copy. It could send the author/reviewer to the
superseded receipt. Not blocking, but should be corrected before signature.

### M3 — The record overclaims that the stale opening prose is fixed; a literal signed copy would reintroduce it

Record lines 164-167 say the re-issued note "fixes the signed note's stale opening prose (which said
'draft' and 'authorizes nothing' beside approved: true)". The note at the reviewed tip still says
"# … re-issued **draft** authorization" (line 1) and "This file authorizes nothing" (line 4). It is
consistent only while `approved: false`; the signing instruction (lines 5-9) says to copy the file,
set `approved: true`, fill `signed_by: author` and record the stage approval, but does not tell the
author to change the title/opening. A literal signed copy would again show "draft"/"authorizes
nothing" beside `approved: true` — the exact defect the STOP report disclosed. Add an explicit
"update the title/opening on signature" instruction (or otherwise remove the stale prose), and reword
the record's claim. Not blocking for the unsigned draft, but it should be fixed before the author
signs.

### N1 — The frozen-value test reads the constants path relative to the process CWD

`test_sigma_table_matches_the_frozen_d3a_values` uses `Path(hpo_stage.D3_CONSTANTS_PATH)`, while
production resolves it as `REPO / D3_CONSTANTS_PATH`. The documented runner is from the repo root, so
the test passes today; using `REPO / hpo_stage.D3_CONSTANTS_PATH` would make it location-independent.

### N2 — `_sigma_table()` validates the imported tree, not the preflight's `repo_root`

`preflight()` passes `repo_root` to `build_plan`, but `_sigma_table()` resolves the D28/constants via
the module-level `REPO`. In the documented invocation these are the same checkout, so this is not a
current failure; if `--repo` ever named a different tree from the imported package, the sigma check
would validate the wrong tree while the plan's `code_commit` came from `repo_root`. Passing the root
through, or asserting `REPO == repo_root`, would remove the ambiguity.

## Verdict

The remedy-A code fix is correct and minimal: it refuses the E1 default, hash-checks and reads exactly
the pinned D28 summary, covers all seven D3 nodes, matches the frozen G2 values exactly, and turns
failures into `StageStop`; the preflight guard and the tests are effective. The re-issued note binds the
new launcher, plan, receipt and fresh stage directory and is correctly unsigned; the STOP disclosure is
accurate; the base-vs-tip suite comparison is verified from the raw logs (same 136 IDs, zero new); no
production run, audit, relaunch or signed-pin change occurred. The three minor documentation/wording
findings above should be fixed before signature, but none blocks the remedy.

FINAL VERDICT: ACCEPTED WITH MINORS @ d27fee8f6d1e08db15deba781cf7b3429a8e4433

## Recheck at d098cf622

**Recheck tip:** `d098cf62246d34947148b286565233e59709e747` (`compute-20261210-hpo-remedy`, commit
`d3(hpo-ref): fix remedy review minors M1–M3 (docs only)`, 2026-12-10 12:30:56 +0100)
**Prior reviewed tip:** `d27fee8f6d1e08db15deba781cf7b3429a8e4433`
**Review branch:** `review-20261210-hpo-remedy` (this commit)
**Independence:** unchanged; I did not write the deliverable, ran no job, pushed nothing, and read no
sealed/test/evaluation label or sealed path.

The compute worker asked me to recheck the M1–M3 fixes. I verified the post-review commit is docs-only,
that the launcher/tests/captures are byte-identical, that each minor is actually closed, that the note's
bound key block is unchanged, and that the record's updated hash and review references are correct.

### 1. The fix commit is docs-only and the bound bytes did not move

```
$ git diff --name-status d27fee8f6..d098cf622
M  docs/r1/authorizations/HPO_REF_STAGE_REISSUE_DRAFT_20261210.md
M  docs/r1/reports/hpo_ref_remedy_20261210/RECORD.md
```

Only the note and the record changed. Byte-identical at both tips:

```
r1/c3/d3/hpo_stage.py              b6babb5df75de6c64306be9f77d2a3461a3ac173e4292bf123ee39e81f7116bb
r1/tests/test_d3_hpo_stage.py      de25b3212dfa5e360be8356d89011f4fb63d8ca5f8636e681060c0b071412de9
captures/preflight.json            f3bc87c1f2276b3d4ece6bb4487e13b63f2e07f79266b3e6eba38fd609474738
captures/plan.json                 f78d6ffb28848cf76e087c55bddb94becf41b014b70dfa40be5e39978612acec
captures/preflight-stdout.txt      fc9021be95a86fb41377aff04830f4ba68d6777171b053747ca08b53a0a3f030
captures/suite-comparison.txt      7c9535dff4e08d78299c65d509f3243858c9084752c52414dbbdd56d135448b4
```

The committed `captures/SHA256SUMS` still verifies 4/4 from the committed bytes. No code, test,
capture, plan/receipt binding or frozen file changed.

### 2. M1 closed — the record now names the transitive HPO-sigma check

`RECORD.md`'s "Later `d3_analysis analyse --hpo-ref`" row now reads:

> `main()` → `verify_sigma_against_noise_source(d3a["sigma_node"])`, then `analyse()` →
> `check_pair(d3a, hpo)` … `check_pair` requires `hpo["sigma_node"] == d3a["sigma_node"]` exactly and
> the same `noise_source_sha256` … The frozen section-9 script is unchanged (`e10118d3…`); no rev-7
> supersession is needed for this remedy.

That matches the code: `main()` calls `verify_sigma_against_noise_source(d3a["sigma_node"])` at
`r1/c3/d3_analysis.py:892`; `analyse()` calls `check_pair(d3a, hpo)` at line 805; `check_pair` loops
over `("predeclaration_sha256", "noise_source_sha256", "sigma_node", "repetitions")` and raises
`D3InputError` on any inequality at lines 476–478. The overstatement and the rev-7-supersession
recommendation are gone. M1 is **CLOSED**. The frozen analysis script remains
`e10118d32203b77e35399c72ddd63f442dd3fb137b2f6f72830ffd69576c42bb`, unchanged.

### 3. M2 closed — the note points at the correct second copy

The note's `stage-20261210g` receipt paragraph now says the second copy of the receipt and the plan is
at `docs/r1/reports/hpo_ref_remedy_20261210/captures/preflight.json` and
`docs/r1/reports/hpo_ref_remedy_20261210/captures/plan.json`. Those committed bytes hash to
`f3bc87c1…` and `f78d6ffb…` respectively, matching the note's `preflight_receipt_sha256` and
`plan_sha256`; `SHA256SUMS` verifies 4/4. The old `docs/r1/reports/hpo_ref_stage_20261210/` copy is no
longer claimed. M2 is **CLOSED**.

### 4. M3 closed — the note instructs the signer to remove the stale prose

The note now adds, before the key block:

> On the signed copy, also change the title to `# HPO-REF CPU stage — authorization (EVIDENCE)` and
> replace the title's `re-issued draft`/opening `This file authorizes nothing` wording with the signed
> statement below, so a signed copy never shows draft prose beside `approved: true`:
>
> > This file authorizes the HPO-REF CPU stage under R1-HPO-REF-STAGE as re-issued in remedy A.

The record no longer claims the unsigned draft already fixed the stale prose; it now says the signed
copy changes the title and replaces the opening wording, while the unsigned draft keeps that wording
consistently with `approved: false`. The instruction is explicit and resolves the STOP-disclosed
defect for a literal signed copy. M3 is **CLOSED**.

### 5. The bound key block and hash chain are unchanged

I extracted the fenced `text` key block from both tips and compared it byte for byte: **identical**
(33 lines, no diff). The note text outside the key block changed only in the signing-instruction
paragraph and the M2 copy-location sentence. The note's sha256 is now
`273c796437a8ff7aa348909d436da140f2d38f5fd8b9f2f93047fad801e30e45`, exactly the record's updated
"Required hashes" row; `paper_commit f2e134ced…`, `launcher_sha256 b6babb5d…`,
`plan_sha256 7d831adc…` and `preflight_receipt_sha256 f3bc87c1…` are unchanged, so the
preflight/plan binding still holds.

The record's Review section correctly names the prior review: review branch
`review-20261210-hpo-remedy` @ `9e897d0654c7caa9bbf75e36ef3be70a5b72d1ad`, REVIEW.md sha256
`0ec421131828998e1a94ec806872bf6a7f92a986c1ca72267fe76c833c960061`, and the prior verdict
**ACCEPTED WITH MINORS @ d27fee8f6**. No new finding arose in the recheck.

### Remaining findings

- **M1, M2, M3:** closed at `d098cf622`.
- **N1 (test CWD-relative constants path)** and **N2 (`_sigma_table` resolves via module `REPO` rather
  than the preflight `repo_root`)**: left as disclosed nits. They do not affect the current documented
  invocation or the bound bytes; changing the test or code would move the launcher/preflight binding
  without evidence gain. Acceptable as disclosed.

The M1–M3 fixes are documentation-only, accurate, and do not disturb the code, tests, captures or the
note's bound key block. The prior verdict is superseded by:

FINAL VERDICT: ACCEPTED @ d098cf62246d34947148b286565233e59709e747
