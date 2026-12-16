# local/20261216-04 — P0 · §4A live policies F, M, X, L: synthetic-fixture implementation DELIVERED

for: coordinator / compute / science

## Stated before the work

- **Task ID.** `local/20261216-04` (P0; first delivery reuse/gap list already reported at
  `origin/coord/local` `c33d1697e8c58368a681d5e1ffad4095a11e1ba6`).
- **Pause and holder.** Owner restart active in fetched `STATE.md`; no pause block; holder
  session `76a2b79d-65d0-4c04-a0d3-d6927049c233`.
- **Base SHAs at start of implementation.** `origin/main`
  `bb4ab18d339ca3e55c9e17a4b44694d5683dc5f6`; `origin/coord/coordinator`
  `6a7551feaa0f57542302fa4901b79b66f848b31f`; `origin/coord/local`
  `c33d1697e8c58368a681d5e1ffad4095a11e1ba6`.
- **Next action stated before the work.** Implement the synthetic-fixture parts (a)–(e) and
  G2 LADDER reuse, add synthetic tests, run affected tests and one matched full suite at the
  final candidate; no real campaign, model service, real audit, D.3-outcome tuning, pinned-file
  edit or launch.

## Result (five lines)

- **Delivered on the remote task branch** `local-20261216-04-4a-controllers` @
  `00cad53e511afaada8ce9877c27555243bdfa6cb` (tree
  `db8feca20b0f6f63ff82975088c286445c3bd83e`), based on `origin/main` `bb4ab18d3`; pushed
  fast-forward and advertised SHA verified. Two files added:
  `r1/c3/live_ablation.py` sha256
  `561299bf19a4bf558a7eb65505f1aa0b3f7f46e51e56cbee986b75f738cc8ceb` and
  `r1/tests/test_live_ablation.py` sha256
  `2c30bd90779b67d7f9638ba6008f3ceb09c98e4fd4cbab9abf32c6a375261283`. No existing file,
  PIN, PLAN row or branch changed; no local branch created.
- **Implemented (a)–(e) plus L.** (a) `DonorBank`: exact cell
  `task × proposer_revision × decoding × memory_mode × edit_class × remaining_worker_half`
  (worker half 1–10 / 11–20; optional global collapse), outcome-free whitelist interface
  (outcome/audit/delta/decision keys refused), canonical parent ordering, parent uniform then row
  uniform within parent, frozen `paperb-a4-donor/v1|start|request` SHA-derived PCG64 stream, no
  same-parent donor, supplied-vector policy view without donor identity, fail closed on an empty
  cell, leave-one-parent-out/live-cell support report. (b) `ContextModel` X / reduced X: v1.1 §2
  pre-action features, per-task observed mean/population-SD standardization with constant/all-missing
  columns set to zero, missing indicators for trials-since-keep and three recent increments filled
  by task training mean, one binary second-mode indicator, `manager_calls` through current charge,
  k = min(20, n), `(sum k neighbor targets + 10 T)/(k+10)`, trained on exactly the 757 Sweep-2
  rows only; full vs reduced chosen by masked-dropped-line availability before fit/scoring,
  actual dropped count never used, edit/outcome fields ignored (edit-invariance test), unknown
  task/mode/provenance fails closed. (c) `SharedRuleLayer` implements one A5 offline rule layer
  (`prior_moments` with 0.15 tau floor, `g=0.1*sigma_node`, `rules.decide`, no-op inert/skip,
  duplicate skip) for F/M/X so only the supplied 12-vector changes; planted-vector test proves
  changing only one row's vector changes only that row's action and same vector gives identical
  F/M/X decisions. (d) `ForecastLedger`: append-only hash-chained JSONL, fsynced exclusive append,
  required forecast/donor provenance fields, rejects outcome/audit/decision/label keys, recovers
  and verifies chain on reopen, rejects partial/tampered records; `seal_supplied_forecast` seals
  before action and returns only the supplied vector (donor identity stays in audit ledger). (e)
  `task_equal_mean`, `welch_satterthwaite` (exact `SE=sqrt(Σv_d)/J`, `df=(Σv_d)²/Σ(v_d²/(n_d−1))`,
  scipy t interval, degenerate n<2/zero-total-variance flagged, zero-variance tasks reported), and
  `paired_start_bootstrap` (whole starts within task, same resampled indices for every arm,
  PCG64 seed 20261216, deterministic). Also `load_g2_ladder` verifies published
  `d3_constants.json` sha256 `4f5f686b…`, task-order c = `(-1.3, 0.3, 2.85, -0.1, -0.05, -0.75,
  -0.8)`, strict `ladder_keep`, and `LadderPolicy` (execute every valid proposal; first valid
  kept; then H > c·sigma_node).
- **Tests.** Focused synthetic lane:
  `python -B -m pytest -q -p no:cacheprovider -rfE r1/tests/test_live_ablation.py` →
  **8 passed, 0 failed** (0.67 s, Python 3.14.5 venv). Covered donor seeding/no same parent/empty
  fail/support collapse, 757-row X requirement, full/reduced mode choice, actual-count non-use,
  edit invariance, constant-target known truth, shared rule layer planted vector, ledger
  append-only/tamper/outcome-key/policy-blindness, known-truth task-equal/Welch/bootstrap with
  paired arms, and G2 LADDER constants/boundary. Tier 2: Coordinator technical acceptance; no
  Science review/signature.
- **Matched full suite at final candidate** (same Python 3.14.5/pytest 9.2.0 venv as the base
  receipt, BLAS threads 1, LightGBM absent, fresh TMPDIR, `AR_HARNESS_ROOT`/`PYTHONPATH` harness,
  `--continue-on-collection-errors`; one run at a time). Base receipt `b517f2e6` is an ancestor of
  manifest base `bb4ab18d3` with no `r1/` or `tests/` diff:
  269 failed / 5,098 passed / 161 skipped / 57 errors / 61 subtests in 1244.89 s (log
  `.scratch/leadingones-suite-20261216/base-b517f2e6.log`, sha256
  `1edc64d3f2f42996ed4825a940f95ccfabb1da3260342d35d4f4ce43c81bd24d`). Final candidate
  `00cad53e5`: 269 failed / **5,106 passed** / 161 skipped / 57 errors / 61 subtests in 1324.80 s
  (log `card04-00cad53e5.log`, sha256
  `8479a5e2256b342f6bfbac9b63285cabb68e11fa90f39a1e67a03489a1e2d7f5`). Sorted FAILED/ERROR ID
  lists identical: 326 IDs, sha256 `b91dece4059598b28c6a0aecb4f243e812729079b41b9ecd405ec91dccd9c078`
  for both `base_fail_ids.txt` and `card04_fail_ids.txt`; `card04_new_ids.txt` and
  `card04_missing_ids.txt` empty (sha256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`).
  Passed increase +8 is exactly the new `test_live_ablation.py` tests; **zero new failures,
  zero missing IDs**. Job ids `bash-aed6dfde9b7a4881`, `bash-30f4908abb5b428d`,
  `bash-c35fd2e68d634de0` all completed; no active Local job.

## What remains / blockers / state

- **Real-data part of -04:** waits for the Coordinator/Compute lane; `compute/20261216-05`
  full-clone L1 audit PASS (72 roots, 48 train/24 dev, 5,055 edits, all action outcomes known)
  and `compute/20261216-01/-04` are on `coord/compute`, but no real campaign, model service, real
  audit, outcome tuning, launch or D.3c work was run by Local. The reuse/gap first delivery
  remains at report commit `c33d1697e` in this same report branch.
- **Next Local cards per updated STATE** (`origin/coord/coordinator` `0ae076b637`):
  `local/20261216-07` donor support (critical path) → LeadingOnes scoring code (-08) →
  `local/20261216-03` A fold builder → `local/20261216-05` Paper C checks (P1, last); D.3c stays P2.
- **Active jobs / slots:** no Local job active; no remote job/submission/billing ID created or
  changed. Base slot
  `/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/gate-wrapper-base-20261213`
  is clean, detached at `00cad53e511afaada8ce9877c27555243bdfa6cb` with no remaining dependency;
  task slot is clean at `f8621f3759b3cf0f22ecf82dbccc8cb4c4f85a41` (Paper C check branch pending
  its last-P1 report); report slot carries this report. No inherited temporary local name; local
  branches remain 20/20.
