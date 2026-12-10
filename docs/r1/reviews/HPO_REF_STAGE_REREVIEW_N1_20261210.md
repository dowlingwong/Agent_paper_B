# HPO-REF CPU stage — N1 delta re-review

**Task:** `compute/20261210-01` — P1 HPO-REF preparation (CPU), inert preflight + stage note
**New tip:** `b5bf358244b9464e91e54dffadcd9cf2f12681e2` (`compute-20261210-hpo-ref`; docs-only descendant)
**Code commit:** `d49b362600b93c1359a9ad092fb569a627afd650` (launcher `5ee09201…`)
**Prior verdict:** NOT ACCEPTED @ `4d0969cd7` (N1: probe/runtime identity mismatch)
**Reviewer:** fresh independent tier-E reviewer; I did not write the deliverable. I modified no
deliverable file, ran no remote job, started no campaign, charged no worker run, and made no
manager/LLM call. I read the delta commits and the new record; I did not re-run production.

## Scope

I reviewed `4d0969cd7..b5bf35824` (the N1 probe fix, the regression test, and the fresh
preflight/note binding), re-ran the stage suite, and recomputed the new hash chain. The delta after
`4d0969cd7` contains the code change (`r1/c3/d3/hpo_stage.py`, `r1/tests/test_d3_hpo_stage.py`) and
docs-only record changes; no other production code changed.

## N1 closure — CLOSED

`_probe_worker_runtime` now resolves the interpreter the audit actually runs:

```python
command = shutil.which("python3", path=env["PATH"])
_require(command is not None, f"python3 is not available beside {python}")
_require(Path(command).parent == python.parent,
         f"python3 resolves to {command}, not beside {python}")
raw = subprocess.check_output([command, "-B", "-c", code], ...)
```

so the recorded `worker_python` is the `python3` path (`sys.executable` of that invocation), exactly
the path `r1.c3.audit.worker_runtime` resolves from the same `PATH`. The fresh plan and receipt record
`audit_worker.worker_python = /ceph/dwong/r1_prepare_20261025/venv/bin/python3`; the note's
`audit_python` remains the named `.../venv/bin/python` passed to `--audit-python`, and
`_subprocess_audit` runs the recorded `worker_python` (the `python3` sibling), so the audit's
expected/observed identity agrees. The lead's read-only deepthought check reports
`audit.worker_runtime(probe, "python3 train.py", env)` = `.../venv/bin/python3` with `MATCH True`; the
code path is consistent with that result. The new
`test_worker_probe_resolves_the_path_python3` pins the behaviour. N1 is closed.

## New hash chain — consistent

| Item | Observed at `b5bf35824` |
|---|---|
| `r1/c3/d3/hpo_stage.py` | `5ee0920142e311984e621952ba725c950e3aaed106ec15e0f478aa8663b27ff2` = note `launcher_sha256` = plan; same at code commit `d49b362` |
| report `plan.json` file | `b7e8b4bdb850fd31c69fb5690afa83e96083576cbb200c038168e778f3f07bb0`, matching `SHA256SUMS` |
| `plan.json["plan_sha256"]` (recomputed without the field) | `0a31b4857fcee87465ad49c092c9948a36d7c4e33fff5e2aa77078170ac0d59e` = note = receipt |
| report `preflight.json` | `ddea02ee4480f75bea8401f952861e80714912541dce04c052a8d2a39450260e`, matching `SHA256SUMS` and the note |
| receipt | `verdict: PASS`, `inert: true`, `worker_runs: 0`, `manager_calls: 0`, `code_commit: d49b362`, `harness_commit: 9bb4168` |
| note key block | `paper_commit: d49b362`, `preflight_receipt: /work/dwong/hpo_ref_stage_20261210/stage-20261210e/preflight.json`, plan/cache/SMAC/pre-declaration/analysis hashes all matching the plan |
| receipt `audit_worker` | Python 3.13.15, scikit-learn 1.8.0, NumPy 2.4.4, pandas 3.0.3, SciPy 1.17.1, `worker_python = .../venv/bin/python3`; equals `plan["audit_worker"]` |

`git diff --name-only d49b362..b5bf358` is docs-only (`docs/r1/authorizations/…`,
`docs/r1/reports/hpo_ref_stage_20261210/{plan.json,preflight.json,SHA256SUMS}` and the superseded
copy). `_is_ancestor`, `_docs_or_tests_only` and `_repo_state` pass at this tip, and the lead's
read-only `_verify_signed(plan, receipt, stage, temp_signed_copy)` passed at `b5bf358` with the signed
copy at a different path, so the signed-note, stage-dir, receipt and docs-only descendant checks hold.

## Tests

```
AR_HARNESS_ROOT=$PWD/.harness-9bb41680 \
  /Users/wongdowling/anaconda3/envs/hupdate/bin/python -m pytest \
  r1/tests/test_d3_hpo_stage.py -q
# 15 passed in 1.43s
```

Re-running the three named suites gives `1 failed, 44 passed, 2 skipped in 2.54s`; the one failure is
the same pre-existing
`r1/tests/test_d3_hpo_runner.py::test_g6_default_runner_uses_the_bound_openml_cache`
(`PackageNotFoundError: scikit-learn` in this local `hupdate` interpreter), unrelated to the delta.
This is the same environmental failure class recorded in the prior review.

## Residual (non-blocking)

The §7.2 basis also names `uv.lock` `dd42d018…`; the HPO record still does not include that digest.
The probe/receipt/plan instead record and re-probe the five version pins and the full installed
`package_list_sha256`, which is the runtime identity the audit actually checks. I record this as a
documentation/provenance gap, not a production blocker. The note's `audit_python` key names the
`.../venv/bin/python` input while `audit_worker.worker_python` resolves to the `.../venv/bin/python3`
sibling; that is the intended PATH-resolved identity and is consistent across plan/receipt.

## Verdict

N1 is fixed, the fresh preflight/receipt/plan/note hash chain is consistent, the docs-only descendant
checks pass, and the stage tests pass. No remaining production-blocking issue was found.

FINAL VERDICT: ACCEPTED @ b5bf358244b9464e91e54dffadcd9cf2f12681e2
