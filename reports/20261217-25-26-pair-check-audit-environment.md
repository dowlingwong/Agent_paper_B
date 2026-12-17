# local/20261217-25 + local/20261217-26 — §4A pair check gaps and audit environment (tier 2)

for: coordinator / compute / science

## Stated before the work

- **Task IDs.** `local/20261217-25` (pair check: measurement and duplicate rows) and `local/20261217-26` (audit environment pins and skipped-trial seeds), both tier 2 engineering; D.3c remains P2 and untouched. Base of both: `origin/main` `7ca6d3a609baa2fd426e26f867c6360ad803cc79` (the `-23` merge), per card `-26`; one branch tip, one matched suite for both.
- **Pause and holder.** Checked first: no `.work-edits/paperbc-flow/PAUSED`; `ENABLED` names session `76a2b79d-65d0-4c04-a0d3-d6927049c233`; fetched `origin/coord/coordinator:COORDINATOR` names the same Claude Code session; `STATE.md` records the explicit owner restart of 16 Dec. No pause blocker.
- **Base SHAs at start.** `origin/main` `7ca6d3a609baa2fd426e26f867c6360ad803cc79`; `origin/coord/coordinator` `dfdf02768`; `origin/coord/local` `7ca514b7c2c343a61b67c3a8903f26e39d15c3a1` (after the `-25` report). The earlier `-25` report/branch `4eaf731f1` was already delivered; per card `-26`, the combined branch below is based on `7ca6d3a60` and contains both units.
- **Next action stated before the work.** Add pre-keep measurement equality and duplicate `(trial, epoch)` refusal to the pair check; take skipped-trial proposer seeds from `events.jsonl`; validate audit worker/data-cache/thread pins and pass expected worker, cache stager and thread caps to the real `harness_runner` before any output directory; add planted tests; put `-25` and `-26` on one branch tip and run one matched full suite; report with pin fields and an example, push, fetch the queue.

## Result (five lines)

- **A — every audit fit would have been refused.** `a4_audit_runner.run_audit_plan` built `G6.harness_runner(scratch)` without `expected_worker` (empty runtime record vs pinned worker) and without a pinned cache stager; the old host/workerd calls let one fit use 11–14 CPU-s and 1,680 fits exceed the 4.3 CPU-hour ceiling. The release now requires explicit pin inputs `audit_worker` (four items), `audit_data_caches` (campaign cache root + tree digest per OpenML task) and `audit_thread_vars` (all four thread variables = `"1"`), validates them with `validate_audit_environment`, probes the worker with released `r1.c3.audit.worker_runtime` before creating the output directory, passes `expected_worker` and a `prepare_cache` stager (tree-digest check before copy and after each run) to the real `G6.harness_runner`, and sets the four thread variables in each fit child. `validate_pins` accepts and validates the new fields; campaigns keep their own thread environment unchanged. No released file was changed.
- **B — skipped trials.** A real Gemma ledger has `decision=skipped`, `worker_mode=control_plane` rows with no `extra.manager`; the pair check treated them as `proposer_seed_missing`. `r1/c3/a4_pair_check.py` now reads the sealed `events.jsonl` request record (`llm_call`, `llm_call_failed`, in file order, revisions included) and compares each trial's ordered seed list; a request event without a recorded seed still raises `proposer_seed_missing`, and differing/reordered lists raise `proposer_seed_mismatch`. Scripted rows without events still fall back to their recorded manager seed.
- **A planted/real-harness coverage.** Valid pins pass `PB.validate_pins`; missing `audit_worker`, changed `worker_versions`, changed `worker_python`, wrong `package_list_sha256`, wrong cache root, a missing/different thread variable, a wrong cache tree digest, and a failing worker probe all refuse before the output directory exists. A test using the real `G6.harness_runner` with monkeypatched `r1.c3.audit.run_config` shows `journal_identity["expected_worker"]` equals the pinned `audit_worker`, `prepare_cache` is passed, the cache is copied, and a tampered copied cache raises. The earlier fake runner no longer hides the defect.
- **B planted coverage.** A skipped trial with the same `llm_call` seed in both arms passes; a different seed stops (`proposer_seed_mismatch`); an `llm_call_failed` request with `seed: null` stops (`proposer_seed_missing`); two request events (a revision) with the same ordered seeds pass and reversed order stops.
- **Delivery and tests.** Combined remote branch `local-20261217-26-a4-audit-environment` @ `d0d69ae29a290c09ef740e211be3095cb8578486` (base `7ca6d3a60`, containing `701560c89` = `-25` and `d0d69ae29` = `-26`), pushed from detached HEAD, advertised SHA verified. Affected tests on final tip: **118 passed in 56.57 s** (log `.scratch/card26-suite-20261217/targeted-precommit.log` sha256 `02af7fb6f2b54e22cd3b7de498bad9fde8cefe637ed43eabbb180b63be3b65fc`). One matched full suite for both units: **136 failed / 5,460 passed / 169 skipped / 56 errors / 61 subtests passed in 1,341.84 s (22:21)**; sorted unique FAILED/ERROR IDs **192 = 192**, canonical C-sorted set identical to base receipt (`c18ed17764d8661dd5bfc5c279ff6468dd407ad16952281edca1c4a731d819e6`; 0 new, 0 missing; base `136 failed / 5,441 passed`, +19 passes = +10 accepted `-24` tests on main, +1 `-23` test, +2 `-25` tests and +6 `-26` tests); log sha256 `ef987ffd1624b37142a03c34c546299299a738bd8e1616ebd20b3bb0138e4e07`; fresh `TMPDIR=/tmp/pb-local-card26-suite.klBVcY`; Python 3.14.5 venv `venv-bc-20261216`; thread limits 1; LightGBM absent; `--continue-on-collection-errors`; one run at a time. Tier 2 engineering: Coordinator technical acceptance; no Science review, formal review loop, author signature, protected read, model/service call, launch or remote job requested or created; D.3c P2 untouched.

## New pin fields and one example for Compute

Add these top-level fields to the final pins file (values below are the measured deepthought worker/cache from `origin/coord/compute:reports/20261217-27-auditenv-and-selector-stop/evidence/auditenv-a1/result.json`; `d3.route.environment` and `d3.data_cache_root` already exist and must agree):

```json
{
  "audit_worker": {
    "worker_python": "/ceph/dwong/r1_prepare_20261025/venv/bin/python3",
    "worker_prefix": "/ceph/dwong/r1_prepare_20261025/venv",
    "worker_versions": {
      "numpy": "2.4.4",
      "pandas": "3.0.3",
      "scikit-learn": "1.8.0",
      "scipy": "1.17.1"
    },
    "package_list_sha256": "a089bbf1fc7522a596631f4dd9535a18866336ff18edbbae14932106d94f16d3"
  },
  "audit_data_caches": {
    "root": "/work/dwong/screen_fix_20261127/data_cache_20261127T134927Z",
    "tree_sha256": {
      "openml_breast_w": "c07486003c351332ada3af669be284a94d929dba0568f7f6f87c2cd2ec0c623d",
      "openml_climate": "20bae0312d3750efc45632fe893e7b6a2719a907e3bfad46b47af5b8ad900c96",
      "openml_credit_approval": "f8560292acaba9713915f19307ea85c34d95c8a636463cef977bd134f6fa679a",
      "openml_ionosphere": "d6c036c746ef15dccd56637c1fa166430612bb6c95bc133ba217b4b2b0239635",
      "openml_sonar": "7946ab0063d6a627c59f3f9363a976377f7277fc4a02490a69a0517ca76f3cb3",
      "openml_wdbc": "0050c06b866ce8663b4b91654274d381115341a63151639509ac2dc8cc55a2a1"
    }
  },
  "audit_thread_vars": {
    "OMP_NUM_THREADS": "1",
    "MKL_NUM_THREADS": "1",
    "OPENBLAS_NUM_THREADS": "1",
    "NUMEXPR_NUM_THREADS": "1"
  }
}
```

- `audit_worker` must have exactly those four keys; `worker_versions` must equal `d3.route.environment.packages`; `worker_python`/`worker_prefix` must agree with `d3.route.environment.python`/`prefix` (and `package_list_sha256` with `d3.route.environment.package_list_sha256` if that optional field is present).
- `audit_data_caches.root` must equal `d3.data_cache_root`; `tree_sha256` must cover every OpenML task in the plan (extra tasks such as `openml_wdbc` are allowed). The cache is staged from `<root>/<node>/data_cache`.
- `audit_thread_vars` must contain exactly the four variables, each `"1"` (integer `1` accepted and normalised).
- **Compute invocation:** the audit runner CLI now takes `--pins PATH`; the pins-derived inputs are validated before any output directory or fit. Pass the final pins path (for example `--pins /work/.../pins-full.json`) and the existing `--constants`, `--plan`, `--out`, `--harness-root`, `--harness-commit` arguments. `run_audit_plan(..., pins=...)` accepts the same pins mapping or path; explicit `audit_worker`/`audit_data_caches`/`audit_thread_vars`/`route_environment` kwargs remain available for tests. Without these inputs the runner refuses before the output directory.

## Planted before → after

| Area | Planted case | Before | After |
|---|---|---|---|
| audit worker | no `expected_worker`/no `audit_worker` pin | `harness_runner(scratch)` had no expected worker; real host worker runtime mismatch at fit time | refuse before output directory; real `harness_runner` receives `expected_worker = audit_worker` |
| audit worker | wrong package digest / worker versions | not checked before host run | `validate_pins`/probe refuse before output directory; test probe sees pinned digest |
| audit cache | wrong cache tree digest | host/pilot `data_cache` fallback, no digest check | pre-output `tree_digest` check, before-copy and post-run checks refuse; tampered copy refused |
| audit threads | missing/wrong/extra thread variable | uncontrolled host environment (11–14 CPU-s/fit) | pin validation refuses before output directory; fit child sets all four variables to `"1"` |
| skipped trial | same event seeds both arms | `proposer_seed_missing` STOP | passes |
| skipped trial | different/reordered event seeds | `proposer_seed_missing`/no seed comparison | `proposer_seed_mismatch` STOP |
| skipped trial | request event without seed | not treated as request | `proposer_seed_missing` STOP |

## Files and hashes at `d0d69ae29`

- `r1/c3/a4_pair_check.py` `09b865e4b80ed6cebd68a7512bf893cdc708528ce176c7c49a85073f6d8f8edf`
- `r1/c3/a4_audit_runner.py` `8ea8fcd99c1690b0e3aa2f259ce8a7bce1b424a7a2b5fa613fc0fc226fae56a5`
- `r1/c3/a4_pilot_batch.py` `8a78be21e25bcd41f5a633f10f1f2d11b1294399b8c2930af23483682a764cc1`
- `r1/tests/test_a4_pilot_batch.py` `e39d997c3d4d0e9f5623563d124b814410796b2b21c25dcc91b1c22ed07729fa`
- `r1/tests/test_a4_confirmation_three_arms.py` `0a0b34c4e39cd9241b6b8968b80258d885b5280f067661505a13556c805c2000`

## Slots, branches and jobs

- **Task slot:** `/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/gate-wrapper-base-20261213` clean/detached at `d0d69ae29a290c09ef740e211be3095cb8578486` (the combined `-25`/`-26` branch tip), reused after `-23` acceptance on main `7ca6d3a60`; its ignored bytecode caches were preserved to `.scratch/preserved-pycache-20261217-card26-base` and `--check-reuse` passed at the final tip after push; dependency: Coordinator technical acceptance and publication. The `-25` branch `local-20261217-25-a4-pair-check-measurement` @ `4eaf731f164f2d9230ecb93aca393a96dff6c11e` and its report remain as delivered; task slot `/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/gate-wrapper-recovery-20261213` remains clean/detached at `4eaf731f1`. Report slot `/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/local-report-20261213-90-storage-inventory` carries this report on fetched `origin/coord/local` `7ca514b7c2c343a61b67c3a8903f26e39d15c3a1`; dependency: Coordinator collection after acceptance. No worktree was added, removed, pruned or force-removed; local branches remain **20/20**, worktrees **321/32**. **Inherited temporary local name.** The assigned worktree `/Users/wongdowling/Documents/agent_paper_B-workers/local` remains on `mac-screen-arff-content-20261127` @ `cb684870f939eec3a32b499a11a6bcce44d4dd57` with its old dirty/untracked WIP preserved and untouched; remaining dependency: old screening work in that worktree for Coordinator collection after acceptance. No other inherited local name.
- **Jobs and next.** Background full-suite job `bash-12e57b4de9f14998` finished (exit 0; pytest rc 1 recorded in `final.status` because of known base failures); no active Local job after this report; no remote job, submission or billing ID created or changed. Next: Coordinator accepts and publishes `d0d69ae29` (containing both `-25` and `-26`); Compute fills the three pin fields above, passes `--pins`, and reruns the real-worker audit check after acceptance. No further ready Local card at the fetched queue, so a quiet round ends without an idle report or push. Publication to `main` belongs to the Coordinator.
