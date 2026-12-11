# Independent tier-E re-review — D.3c C5 runner, C6 Y audit, C8 sidecar placement (round 3)

> **Repository copy.** This is the independent reviewer's record, copied verbatim into
> `docs/r1/reviews/`. Scratch paths under `.d3c-review-c5c6c8-r3/` are the reviewer's
> local workspace and are not part of this commit. The reviewed code is on
> `compute-20261211-d3c-c5-c6-c8` at `717f54500c4a30dc8d184e4d3de195fef35406fa`.


**Task.** `compute/20261210-02` — D.3c code-diff sidecar engineering, units **C5** (runner),
**C6** (Y-audit adapter) and **C8** (A5 sidecar placement). Engineering only; no smoke,
production campaign, host lease/job, server or model call is covered by this review.

**Reviewer.** `reviewer-c5c6c8-r3`, a fresh independent subagent. I did not write the
deliverable and made **no change** to its branch, code or tests. The only files written are
this review and synthetic probes/logs under `.d3c-review-c5c6c8-r3/`. Tests and probes were
run from a pristine `git archive` extraction, not from the editable worktree.

**Date.** 2026-12-11 (UTC).

**Round context.** Round 2 (`.d3c-review-c5c6c8-r2/REVIEW.md`) rejected C5 and C6 and accepted
C8. The author then pushed `717f54500c4a30dc8d184e4d3de195fef35406fa` (“fix(r1): close the
re-review fail-opens on D.3c C5/C6”) on the same branch.

---

## Tip, base, tree and worktree state

| Item | Value |
|---|---|
| Branch | `compute-20261211-d3c-c5-c6-c8` |
| Reviewed tip | `717f54500c4a30dc8d184e4d3de195fef35406fa` |
| Tip tree | `276e6d92e833852700bdc4dca0022bc924943e15` |
| Base | `802dbc8340693ee622780bcd8ab68a267646f082` (accepted C4/C7/C9 interfaces) |
| Base tree | `ad2f69b4c520249d3a8e0354a02f39e616b8bb52` |
| Round-2 reviewed tip | `4dd071365c2424546255af986eb3fa740446080b` (tree `7255092e4eebeee7292b568c815ff7444949e7ba`) |
| Fix commit parent | `4dd071365c2424546255af986eb3fa740446080b` |
| `origin/compute-20261211-d3c-c5-c6-c8` | `717f54500c4a30dc8d184e4d3de195fef35406fa` |

**Cleanliness.** `.wt-d3c-c5c6c8` was clean at review time (`git status --porcelain` empty);
`HEAD` and `origin/...` both resolved to `717f54500...`. The base worktree `.wt-d3c-base`
was clean at `802dbc834...`.

**Extraction.** I did **not** reuse the pre-existing `tip-717f545/`; I extracted a fresh
archive into a new directory `tip-717f545-fresh/`:

```text
git -C .wt-d3c-c5c6c8 archive 717f54500c4a30dc8d184e4d3de195fef35406fa \
  | tar -x -C .d3c-review-c5c6c8-r3/tip-717f545-fresh
git -C .wt-d3c-c5c6c8 archive 717f54500c4a30dc8d184e4d3de195fef35406fa | shasum -a 256
00097d0242dceb5a5dc6128b3d15f860091660f8fc789f20b40126a370f3b641  -
```

The stale directory was left untouched. (It carries an untracked
`results/r1/pilot/E1b_rerun2_A_PARTIAL_memory_on_20261014/.DS_Store` that is not in the
commit, so it was not re-verified as a pristine archive.)

---

## What I ran

Focused suite (the card’s command), pristine tip:

```text
cd .d3c-review-c5c6c8-r3/tip-717f545-fresh && \
AR_HARNESS_ROOT=/Users/.../compute/.d3c-harness PYTHONPATH=. \
/Users/.../compute/.venv/bin/python -m pytest -q \
  r1/tests/test_d3c_runner.py r1/tests/test_d3c_audit.py \
  r1/tests/test_d3c_placement.py r1/tests/test_d3c_tree.py -p no:cacheprovider
51 passed in 23.77s
```

Broader D3c regression, all nine `r1/tests/test_d3c*.py`, pristine tip:

```text
2 failed, 156 passed in 19.78s
FAILED r1/tests/test_d3c_fixed_smoke_fixture.py::test_controlled_fixture_exercises_e1_skip_verify_e2_and_duplicate_skip
FAILED r1/tests/test_d3c_outcome.py::test_accepted_harness_fixture_accounting_matches_c7
```

Same command pattern at base `.wt-d3c-base` (the base worktree has only the five pre-existing
`test_d3c*.py` files):

```text
2 failed, 105 passed in 9.16s
FAILED r1/tests/test_d3c_fixed_smoke_fixture.py::test_controlled_fixture_exercises_e1_skip_verify_e2_and_duplicate_skip
FAILED r1/tests/test_d3c_outcome.py::test_accepted_harness_fixture_accounting_matches_c7
```

The two failure lines are byte-identical at base and tip:

```text
E  r1.c3.d3c_outcome.D3COutcomeError: d3c:A0:mlgym_fmnist__s71013:
   start configuration hash differs from the baseline ledger state
```

They are pre-existing fixture/harness-state failures, not caused by this deliverable.
`105 + 51 = 156`, exactly the new focused tests, so no old D3c test regressed. **This is not
a full-suite or host result and I do not claim one.**

`py_compile` on the four implementation and four test files: `py_compile_ok` (venv Python
3.12.8; repo `requires-python >=3.11`).

Focused tests include the five new tests added by the fix (46 → 51): production-no-hasher,
forged admission, verify-no-snapshot, two-arm `audit_all`, and identical-path run ids.

Per-file sha256 of the reviewed tip:

```text
b2faf8db86295bda239a01599e42f90823293bf26b40e6157ecf87bb2e7b59c9  r1/c3/d3c_runner.py
dc7493f26c53187a95248d14e0afed90bf1f7004bfd86f18481498c5c479825e  r1/c3/d3c_audit.py
2e5d82fe5281e2862882ae793b3307ce3d83f964b3e8939739b1015acedf6743  r1/c3/d3c_placement.py
863bb247e31d65aeaa74d5ae56de9c18e71a237b19bf14aa5a87043bc3e591cd  r1/c3/d3c_tree.py
ba6878e37537e0d4eba009db08814301c5b4826cd560aa2c79cd841f15095e85  r1/tests/test_d3c_runner.py
8f3312a530c09efa1c09950f6b4a94cd353b6437fcd5cb0a5ed993307f8ae43d  r1/tests/test_d3c_audit.py
4f030472337768c8e09fbebb25c6cc2b2bd70cc164db17005e250ecdd38590a4  r1/tests/test_d3c_placement.py
e4b4137ef0b54e0a0954c3d15357f186c72c1bd9c2b172f4bf82fa0e08c6e795  r1/tests/test_d3c_tree.py
```

Synthetic probes (all run in-process from the pristine extraction, under temp dirs):

```text
probes/probe_r3.py           20 [OK], 0 exceptions
probes/probe_verify_r3.py    VERIFY: ACCEPTED; worker_runs 20; 4 verify rows reused
probes/probe_residuals.py    stage-relabel and None-seconds residuals documented below
```

Exact probe/output excerpts are quoted under the findings.

---

## C5 — D.3c runner (`r1/c3/d3c_runner.py`)

### Prior-finding closure

| Prior finding | Round-3 status |
|---|---|
| **C5-F1b major** — snapshot tree not bound to the recorded code state by default | **CLOSED for the supported runner path.** `run_campaign` (`:691-692`) and `run_launch` (`:764-765`) raise `D3CRunnerError("a production snapshot needs a code-state hasher; refusing a fail-open tree")` when `spec.stage == STAGE` and the hasher is `None`. A negative default-path test exists: `test_d3c_runner.py:413-420`. Probe confirms both entry points refuse **before** a scene/attempt root exists. One minor class-level residual remains (N1 below). |
| **C5-F5b major** — forged PASS worker admission accepted | **CLOSED.** `require_worker_admitted` (`:417-450`) now re-derives from `required_mib`, `total_mib`, `free_mib`, `lease_held`, `foreign.count`, `foreign.unknown_memory_count` and `max_foreign_processes`, recomputes `reasons`/`verdict`, and raises unless the record matches its own recomputation. `_check_worker_binding` (`:667-678`) still binds host/GPU/required memory. Forged-PASS test: `test_d3c_runner.py:422-435`. Probes below cover each field. |
| **C5-F10 minor** — pin set short of the spec | **OPEN, minor (accepted).** `REQUIRED_PINS` (`:70-74`) still has 10 names; the spec (`docs/r1/proposals/D3C_CODE_DIFF_SIDECAR_SMOKE_SPEC_20261130.md:10`) also names proposer file/server/schema, environment, fixture and sidecar adapter/head/calibration pins. No change in this fix. |
| **C5-F11 minor** — C5 reads not guarded by forbidden-name filter | **OPEN, minor (accepted).** `_safe_file` (`:117-124`) refuses sealed paths, final-component symlinks and >64 MiB files, but not C7’s `label|evaluation|test_block|split|sealed` name filter (`d3c_outcome.py:101`). The module docstring still says it opens no label/test/evaluation value. |
| **C5-F12 minor** — missing negative tests | **PARTIAL, minor.** Added: production default-path refusal (`:413`), forged PASS (`:422`), verify state with no earlier pre-run tree (`:437`). Still missing: a `run_launch` default-path test, and any committed test of the reused-verify branch (the `and reused_from is None` line, `:516`); our synthetic verify probe covers it. |

### Evidence / probes

Production default path:

```text
c5_default_production_run:
  raised D3CRunnerError: a production snapshot needs a code-state hasher;
  refusing a fail-open tree; no output dir
c5_default_production_launch:
  raised D3CRunnerError: a production snapshot needs a code-state hasher;
  refusing a fail-open tree; no attempt root
```

Forged/inconsistent admissions (each expected to fail, and did):

```text
c5_forged_lease:              RunnerStop: ... does not recompute to its own verdict
c5_forged_low_free:           RunnerStop: ... does not recompute to its own verdict
c5_forged_foreign_count:      RunnerStop: ... does not recompute to its own verdict
c5_forged_unknown_memory:     RunnerStop: ... does not recompute to its own verdict
c5_forged_missing_max_foreign:RunnerStop: ... does not recompute to its own verdict
c5_forged_reasons_not_recomputed:
                              RunnerStop: ... does not recompute to its own verdict
c5_forged_required_below_spec:RunnerStop: worker admission reserved less memory
                              than the launch declares
c5_honest_admission:          honest PASS re-derives
c5_genuine_fail:              RunnerStop: ... not admitted: ['the per-card lease is not held']
```

(For `c5_forged_missing_max_foreign`, a foreign count of 1 with the field deleted defaults
to `max_foreign_processes=0` and is refused; fail-closed, not fail-open.)

Verify-run path with a real hasher (20 charged runs + 4 verify rows; C7 accepts):

```text
VERIFY: ACCEPTED; worker_runs 20
VERIFY: snapshots 20
  s005_verify_c1 reused_from s005 role pre_run_code state 3e8ceaf6
  s005_verify_c2 reused_from s005 role pre_run_code state 3e8ceaf6
  s005_verify_i1 reused_from s004 role pre_run_code state 4cefe3f0
  s005_verify_i2 reused_from s004 role pre_run_code state 4cefe3f0
VERIFY: C7 accepts
```

`T.copy_tree` destination guard (round-2 X-F2 residual):

```text
c5_copy_inside_source_absolute:
  D3CTreeError: D3c snapshot target must not be inside its source tree
```

### C5 remaining / new findings

**C5-N1 — MINOR (defense-in-depth, not the supported path): the hasher gate is at the
orchestration entry points, not in `SnapshotRecorder`.** A caller using the exported
`SnapshotRecorder`/`build_campaign_record` directly can still record a production snapshot
with no hasher. Probe:

```text
c5_recorder_direct_no_hasher:
  accepted a production snapshot with no hasher
  (code_state=cced28c6dc3f..., tree=266fa7185d06...)
```

The gate also trusts `spec.stage`. A directly constructed/relabelled `LaunchSpec`
(`dataclasses.replace(prod_spec, stage=SMOKE_STAGE)`, A0) sealed a production roster
without a hasher and skipped the C7 block:

```text
RESULT: ACCEPTED without hasher; sealed= True
```

`LaunchSpec.from_launch` restricts `SMOKE_STAGE` to the smoke node/seeds, so this is **not
reachable from a parsed/signed launch**, and it is not a regression (no gate existed before).
Recommended (non-blocking): move the check into `SnapshotRecorder.__init__`, or have
`build_campaign_record` require a hasher-bound recorder. Files: `d3c_runner.py:467-475`
(no gate), `:692`, `:765`.

No other C5 fail-open was found. The prior major defects in the snapshot/verify path
(post-run tree reuse, missing elapsed, charge override, snapshot completeness) remain fixed.

---

## C6 — Y audit adapter (`r1/c3/d3c_audit.py`)

### Prior-finding closure

| Prior finding | Round-3 status |
|---|---|
| **C6-F1b major** — audit run ids collide across two campaigns sharing a start tree under default `audit_all(..., cache=None)` | **CLOSED.** `HarnessTreeRunner` now keys the run directory by node, tree digest, a 12-hex hash of the **resolved campaign-specific tree path**, and seed (`:390-397`). The two-arm regression test is `test_d3c_audit.py:300-330` (identical start-tree bytes, `cache` omitted → default `None`). Probe: 2 rows, 40 run dirs, 40 unique run ids. The 59-char id matches the harness `_RUN_ID_RE` (`^[A-Za-z0-9][A-Za-z0-9_.\-]{0,127}$`). |
| **C6-F5 major→minor** — GPU model copied, not compared to a device/lease | **OPEN, minor (accepted).** `expected_gpu_model` is compared to `campaign["gpu_model"]` at `:272-276`, but it is still a caller-supplied assertion. `HarnessTreeRunner` carries `limits` (`:377`) but never reads `limits.gpu_uuids` or a lease. No change in this fix. |
| **C6-F6 minor** — runner-supplied `seconds` not finite/non-negative validated | **CLOSED for numeric values.** `audit_tree` now rejects bool/non-numeric/non-finite/negative `seconds` at `:199-205`; `Cache` already did so at loading (`:135-138`). Probes: `-1.0`, `nan`, `inf` → `AuditStop: ... malformed seconds`, STOP scene preserved. Residual minor below (None/missing → 0.0; no committed test). |
| **C6-F7 minor** — no forbidden label/test filter; `audit_all` seal | **PARTIAL, minor (accepted).** `audit_all` verifies the root seal (`:329-330`) and `_read_json`/`T.manifest` guard sealed/non-regular/oversized files, but the C7 forbidden-name filter is still absent (`d3c_outcome.py:101`) and `audit_tree` only checks `is_dir()` (`:181-182`). Module docstrings still imply more than is enforced. |
| **C6-F8 minor** — adapter/tamper tests | **PARTIAL, improved.** The two-arm `audit_all` test and identical-path test were added; the new `seconds` validation has no committed test. The `test_identical_trees_at_different_paths_do_not_collide` test (`:333-347`) is misnamed: its two trees differ in bytes (`"final"` vs `"start"`), so it would pass without the path key; the two-arm test is the real regression test. |

### Evidence / probes

Two campaigns with identical start-tree bytes, default `cache=None`:

```text
c6_two_arms_default_audit_all:
  two campaigns, shared start tree, cache=None: 2 rows, 40 run dirs,
  40 unique run ids;
  sample=d3c_audit_mlgym_fmnist_8822220396be5c48_1e396ff80da0_s72121
```

Same tree path audited twice is still refused (expected, “no reuse”):

```text
c6_same_tree_path_twice:
  AuditStop: audit run directory exists (no reuse):
  .../d3c_audit_mlgym_fmnist_ef2c606e11535fef_054d920d5462_s101
```

Runner `seconds` validation:

```text
c6_negative_seconds_rejected: AuditStop: D3c audit mlgym_fmnist seed 72121 has malformed seconds
c6_nan_seconds_rejected:      AuditStop: D3c audit mlgym_fmnist seed 72121 has malformed seconds
c6_negative_seconds_stop_scene:
  AuditStop: ... malformed seconds; STOP.json preserved
```

### C6 remaining / new findings

**C6-N2 — MINOR: missing/`None` runner seconds is silently charged as 0.0.**
`audit_tree` substitutes `0.0` when `row.seconds is None` (`:202-203`), and
`HarnessTreeRunner` does `float(getattr(result, "elapsed", 0.0) or 0.0)` (`:413`).
Probe: `Run(seconds=None)` is accepted as `[0.0]`; a runner result with `elapsed=None`
also yields `0.0`. This understates audit `worker_seconds` instead of STOPping, unlike
C5’s missing-elapsed STOP (`d3c_runner.py:501-502`). It is an accounting gap, not a
correctness fail-open; recommended fix next touch: treat `None`/missing as STOP or
require an explicit value; add the missing negative test.

**C6-F5/F6/F7 residuals:** as in the table — GPU model still an operator assertion; no
forbidden-name filter; docstrings overstate.

No new C6 integration fail-open was found: default `audit_all` now audits the normal
two-campaign/shared-start-tree roster without a warm cache.

---

## C8 — A5 sidecar placement (`r1/c3/d3c_placement.py`)

**No regression.** `d3c_placement.py` sha256 is exactly the round-2 accepted
`2e5d82fe5281e2862882ae793b3307ce3d83f964b3e8939739b1015acedf6743`;
`test_d3c_placement.py` is also unchanged (`4f030472...`). The focused placement tests pass
inside the 51-passed run.

| Prior finding | Round-3 status |
|---|---|
| C8-F1 major — `fixed_card` on worker card | **CLOSED** (unchanged from r2). |
| C8-F2 major — lease/digest optional | **CLOSED for the fail-open; residual minor accepted.** `lease_path` is required (`:82-84`) but never opened/bound; `_evaluate` checks only `lease_held` (`:233-234`). |
| C8-F3 major — zero worker reserve | **CLOSED** (unchanged). |
| C8-F4 minor — receipt not revalidated | **CLOSED** (unchanged; `_validate_record` recomputes). |
| C8-F5 minor — sealed path / unused imports | **CLOSED** (unchanged). |
| C8-F6 minor — missing fail-open tests | **CLOSED** (unchanged). |

**C8: no new finding.** The one residual is the previously accepted minor
(`lease_path` stored but not read).

---

## Cross-cutting

| Check | Result |
|---|---|
| `git diff --stat 802dbc834..717f54500` | **8 files changed, 2919 insertions(+), 0 deletions** — all eight are the C5/C6/C8 implementation and test files. |
| Fix commit `4dd07136..717f54500` | 5 files, +199/−24, all within the deliverable (`d3c_audit.py`, `d3c_runner.py`, `d3c_tree.py`, `test_d3c_audit.py`, `test_d3c_runner.py`). |
| Accepted C4/C7/C9 files | **UNCHANGED**: `r1/c3/d3c_outcome.py`, `d3c_namespaces.py`, `d3c_features.py`, `d3c_sidecar.py`, `analysis_guard.py` all diff-empty vs base. |
| Changes outside deliverable | **None.** `git diff --name-status 802..717` lists only the eight added files. |
| Unintended deletions | **None.** `git diff --diff-filter=D 802..717` is empty; the fix commit has only `M` entries. |
| History rewrite / force-push | **None.** Parent chain is `802 → 7f140aa6f → 4dd071365 → 717f54500`; the round-2 tip `4dd071365` is the direct parent of the reviewed tip, and `origin/...` equals `717f54500`. |
| X-F1 (symlinked-directory digest) | **CLOSED** (unchanged from r2). |
| X-F2 (copy race / destination guards) | **CLOSED for the residual.** New `copy_tree` guards at `d3c_tree.py:141-153` refuse a target inside the source (probe above). The “target contains source” branch (`:152-153`) is unreachable because an ancestor target necessarily exists and the earlier “no overwrite” check fires first; harmless dead code. No committed test for the new guard (minor test gap). |
| X-F3 (docstrings overstate enforcement) | **PARTIAL, minor (accepted).** `d3c_tree.py:12-15` still says no label/test/evaluation file may be read, and `d3c_runner.py:6-7` still says the finished campaign is validated with C7 while smoke is structurally validated only. |
| X-F4 (accepted-file conflicts) | **CONFIRMED none.** Broader D3c failures are the same two as base. |

---

## Remaining / new findings (all units)

| ID | Severity | Unit | Finding | File:line |
|---|---|---|---|---|
| C5-N1 | minor (defense-in-depth) | C5 | Hasher gate is only at `run_campaign`/`run_launch`; direct `SnapshotRecorder`/`build_campaign_record` use, or a directly relabelled `LaunchSpec` (smoke stage, production roster), records/seals without a hasher. Not reachable from `from_launch`/`load_launch`. | `d3c_runner.py:467-475`, `:692`, `:765` |
| C5-F10 | minor | C5 | Pin set still short of the smoke spec (proposer file/server/schema, environment, fixture, sidecar adapter/head/calibration). | `d3c_runner.py:70-74` |
| C5-F11 | minor | C5 | `_safe_file` lacks the C7 forbidden label/test/evaluation name filter; docstring overstates. | `d3c_runner.py:117-124` |
| C5-F12 | minor test gap | C5 | No `run_launch` default-hasher test; no committed reused-verify-branch test. | `test_d3c_runner.py:413-448` |
| C6-N2 | minor | C6 | Missing/`None` seconds silently becomes `0.0` (understates audit `worker_seconds`); no committed test for the new validation. | `d3c_audit.py:202-203`, `:413` |
| C6-F5 | minor | C6 | GPU model still a caller assertion; `limits.gpu_uuids`/lease never inspected. | `d3c_audit.py:272-276`, `:377` |
| C6-F7 | minor | C6 | No C7 forbidden-name filter in `_read_json`/manifest; `audit_tree` does not `refuse_sealed` its tree argument; docstrings overstate. | `d3c_audit.py:65-78`, `:181-182`; `d3c_tree.py:97-118` |
| C6-F8 | minor test-quality | C6 | `test_identical_trees_at_different_paths_do_not_collide` uses different-byte trees, so it does not exercise the path-key fix; the two-arm test does. | `test_d3c_audit.py:333-347` |
| C8-F2r | minor (accepted) | C8 | `lease_path` required but never opened/bound; `lease_held` is the actual check. | `d3c_placement.py:82-84`, `:233-234` |
| X-F2t | minor test gap | tree | No committed test for the new `copy_tree` inside-source guard (probe passes). | `d3c_tree.py:141-153` |

No blocking or major finding remains in C5, C6 or C8.

---

## Required changes before acceptance

**None blocking.** The two round-2 majors (C5-F1b, C5-F5b) and the C6-F1b major are fixed
and regression-tested; C8 is unchanged from its accepted state.

Non-blocking recommended minors for the next touch:

1. **C5-N1:** enforce the production hasher in `SnapshotRecorder.__init__` (or
   `build_campaign_record`) and/or re-validate `spec.stage` against the roster, so the
   defense-in-depth gate cannot be bypassed by direct construction.
2. **C6-N2:** treat missing/`None` audit `seconds` as a STOP (or require an explicit value)
   and add a negative test for the new validation.
3. **C5-F10/F11/F12, C6-F5/F7/F8, X-F2t:** expand the pin set / forbidden-name filter,
   add the missing tests, and correct the two overstating docstrings. These were already
   accepted as minor in round 2 except for the new test gaps.

---

## Explicit confirmation

I performed **no** D.3c smoke or production campaign, **no** host lease or host job, **no**
server or model call, and I read **no** label, test-partition or evaluation value. The only
executions were: `git`/`tar` extraction and status, `pytest` on the synthetic D3c test
suites, `py_compile`, and small synthetic in-process probes using fake campaigns/runners
under temporary directories. No GPU, harness host job, service or campaign was started. The
deliverable branch, its files and its tests were not modified; the only files written are
under `.d3c-review-c5c6c8-r3/`.

---

## FINAL VERDICT

- **C5: ACCEPTED WITH MINORS** — C5-F1b and C5-F5b are closed with negative tests; C5-F10/
  F11/F12 and C5-N1 are non-blocking minors.
- **C6: ACCEPTED WITH MINORS** — C6-F1b is closed (two-arm `audit_all`, default cache=None,
  40 unique run ids); C6-F5/F6/F7/F8 residuals are non-blocking minors.
- **C8: ACCEPTED** — file and tests unchanged from the round-2 accepted state; one accepted
  minor (`lease_path`) remains.
- **OVERALL: ACCEPTED WITH MINORS.**
