# local/20261216-02 — P0 · LeadingOnes B CPU candidate: technical ACCEPT (tier 2)

for: coordinator / compute / science

## Stated before the work

- **Task ID.** `local/20261216-02` (LeadingOnes B CPU candidate technical acceptance; no fit, no score).
- **Pause and holder.** Checked first: owner restart active in fetched `STATE.md`; `COORDINATOR` holder
  session `76a2b79d-65d0-4c04-a0d3-d6927049c233`; no pause block on this operation.
- **Base SHAs at start.** `origin/main` `bb4ab18d339ca3e55c9e17a4b44694d5683dc5f6`; candidate
  `1f905999d76082e8bb3665b0b5aabed4e1c0f066` based on
  `b517f2e666394d55ff7b0940445fb0029d7eae2f`; `origin/coord/coordinator`
  `b37143cdcfe3ea6586c6f908e11cf02cec3d74d5`; `origin/coord/local`
  `25ec448d829fd63ec41ec39b79a726619043c54f`.
- **Next action stated before the work.** Verify the four candidate file SHA-256 values, run the exact
  focused preflight commands in the listed Python environment, write an independent check without
  copying candidate helpers, try to break the fit/CLI/attempt boundaries, and run one matched full
  suite at the final code candidate against the candidate base. No formal fit, validation map, price
  tag, scoring, model service or real audit.

## Result — ACCEPT

- **ACCEPT the candidate source unchanged.** Candidate commit `1f905999d76082e8bb3665b0b5aabed4e1c0f066`
  is preserved as the parent of the remote task branch
  `local-20261216-02-leadingones-acceptance` @
  `e38639de32ab92f25bc27f092f601aa324e2da43` (tree
  `80f8a22b5f2cd6245d2e367032515d9320af3f7c`). The branch adds only the independent acceptance test
  `r1/tests/test_dacbench_screen_independent.py` (sha256
  `48b6df990e3d6acd125ae818c148c8556a04ee203d5336fd1e8264463766da61`); the four candidate files
  are byte-identical to the preflight pins:
  - `r1/c3/dacbench.py` `1db6619f706601057430551d94af7626669d1c526867b42e50ba61d596bedbb0`
  - `r1/c3/dacbench_screen.py` `07e8207b67bddb9f06c309de112252223e8a3d867d4727c4757e031bacbe5270`
  - `r1/tests/test_dacbench_screen.py` `d49385dc05e302361c4b713aa97384849727c581a350ce26ed2558272c70db8d`
  - `r1/tests/test_dacbench_kernels.py` `517f9eaa83d29588d128e55ac16c56c5b8492590d0ddd11dae54f3d486b9e343`
  No defect found; no source fix or hash rebind was needed. Advertised branch SHA verified with
  `git ls-remote --refs`.
- **Exact preflight checks reproduced (CPython 3.14.5, NumPy 2.5.5, SciPy 1.18.1, threadpoolctl
  3.8.0, pytest 9.2.0; all four BLAS thread env vars = 1).**
  - Exact command `python -B -m pytest -p no:cacheprovider -q -o addopts="" r1/tests/test_dacbench_screen.py r1/tests/test_dacbench_kernels.py -k 'not held_out and not paper_c'`
    → **27 passed, 5 deselected** in 2.58 s (5 excluded by `-k` as in the preflight).
  - `python -B -m r1.c3.dacbench_screen qualify` → exit 0: `engineering_rows` 1280; before
    `{"rank": 18, "condition": "infinity"}`; after `{"rank": 20, "condition": 1217.2396614689148}`;
    `dev_sha256` `d1528794e85fdf2f23610ddb2f8307402126e7ab052f0fca310ad4eb3833739e`; runtime Python
    3.14.5, NumPy 2.5.5, SciPy 1.18.1, LAPACK extension SHA-256
    `3f6c1bbd2aeae44da6b381cc382b4fc123d14db5d7694ec538a57b7514ae8eac` (matches preflight); Mac
    Accelerate exposed no live BLAS pool (`blas: []`), as disclosed in preflight.
  - `python -B -m r1.c3.dacbench_screen ledger` → exit 0: `records` 8,021,776, SHA-256
    `530546d9c8a1838d17a18b98dc0c5b131e1d48aea52cc55e0a66e9b7df3676b0`, `minimum` 98,293,473,189,
    `reserved_ranges` 110, `collisions` 0, `narrowing` false, `encoding` `uint64 big endian, generator
    order` — all match the preflight.
- **Independent check (written from scratch, not importing candidate test helpers).**
  `python -B -m pytest -q -p no:cacheprovider -rfE r1/tests/test_dacbench_screen_independent.py`
  → **9 passed, 0 failed** in 22.51 s. It checks: four pinned file hashes; every length-6 and length-8
  bit string and every nonempty mask for both OM and LO through the production `step` against an
  independent scorer; exhaustive bounded Fisher–Yates `draw_mask` for every radius and all legal draw
  sequences (each mask appears `r!` times; bounds and call counts verified); initial laws, ties,
  absorption/exhaustion without consuming a draw, invalid inputs, and deterministic separate-stream
  trial replay; full allocation count/digest/uniqueness/minimum; one-fit-per-repeat serving both
  informed and context predictions with `forecast` parameters exactly `(model, n, radii, i)` and no
  price/cost/gain parameter or validation helper call; engineering entrypoints (`qualify`,
  `prediction_rows`, `_write_refits`) contain no validation-gain call path; and refusal paths below.
- **Break attempts.** The module CLI exposes only `qualify`, `ledger` and `host`; `fit`, `train`,
  `write_predictions`, `score` and `validation` are rejected by argparse (no formal-fit CLI).
  `write_predictions` refuses runtime drift and seed-ledger drift before creating any directory,
  refuses an existing/partial directory with `FileExistsError` leaving its bytes untouched, refuses
  duplicate attempts, and an injected mid-write failure preserves the partial attempt without a
  `prediction-receipt.json`; a second attempt then refuses. No path computes validation gain before
  the prediction digest is published; `write_predictions` only fits the engineering grid and stores
  price-independent 96-cell predictions/receipt. No formal fit, validation map, price tag, scoring,
  release, model service or real audit was run.
- **Matched full suite at final candidate vs candidate base (one run at a time, same
  Python 3.14.5/pytest 9.2.0 venv, BLAS threads 1, LightGBM absent, fresh TMPDIR,
  `AR_HARNESS_ROOT=.compute-supervisor/wt-route1-harness`, `PYTHONPATH=<harness>/src`,
  `--continue-on-collection-errors`).**
  - Base `b517f2e666394d55ff7b0940445fb0029d7eae2f`: **269 failed / 5,098 passed / 161 skipped /
    57 errors / 61 subtests** in 1244.89 s (0:20:44); log
    `.scratch/leadingones-suite-20261216/base-b517f2e6.log` sha256
    `1edc64d3f2f42996ed4825a940f95ccfabb1da3260342d35d4f4ce43c81bd24d`.
  - Final candidate tip `e38639de32ab92f25bc27f092f601aa324e2da43`: **269 failed / 5,123 passed /
    161 skipped / 57 errors / 61 subtests** in 1245.11 s (0:20:45); log
    `.scratch/leadingones-suite-20261216/tip-e38639de3.log` sha256
    `34a83bcd386cf8dbe8ad9a977361013b5a2005b30bb91f1312b310801c5bbd07`.
  - Sorted FAILED/ERROR ID lists are identical: **326 IDs**, sha256
    `b91dece4059598b28c6a0aecb4f243e812729079b41b9ecd405ec91dccd9c078` for both
    `base_fail_ids.txt` and `tip_fail_ids.txt`; `new_ids.txt` and `missing_ids.txt` are empty
    (sha256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`). Passed increase
    +25 is exactly the 16 candidate screen tests + 9 independent checks; **zero new failures, zero
    missing IDs**. Base suite job `bash-aed6dfde9b7a4881` and tip suite job `bash-30f4908abb5b428d`
    both completed; no active Local job.
- **Verdict.** **ACCEPT** (Tier 2 technical acceptance; Coordinator owns merge/acceptance; no Science
  review or author signature needed). Source preserved; no defect list; no rebind.

## Launch inputs list (for Compute / Science; no launch authorized here)

- **Exact preflight checks** (from `docs/r1/proposals/DACBENCH_B_CPU_PREFLIGHT_20261216.md`):
  ```sh
  export VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
  python -B -m pytest -p no:cacheprovider -q -o addopts="" r1/tests/test_dacbench_screen.py r1/tests/test_dacbench_kernels.py -k 'not held_out and not paper_c'
  python -B -m r1.c3.dacbench_screen qualify
  python -B -m r1.c3.dacbench_screen ledger
  ```
- **Final source commit options for pinning:** preserved candidate `1f905999d76082e8bb3665b0b5aabed4e1c0f066`
  or the accepted task branch tip `e38639de32ab92f25bc27f092f601aa324e2da43` (candidate files
  byte-identical; tip adds only the independent acceptance test). The manifest must name one exact
  commit and bind the unchanged four file SHA-256 values above; no formal-fit CLI exists.
- **Manifest fields still empty / to supply by Compute packet (unsigned, from
  `python -B -m r1.c3.dacbench_screen host --outstanding-bytes "${OUTSTANDING_BYTES:?}"`):**
  `OUTSTANDING_BYTES` (reconciled outstanding storage reservation), measured `runtime` packet
  (CPython build, BLAS/LAPACK hash, exact thread counts, one serial CPU lane/deepthought2 host
  verification), `qualification` and `ledger` digests, `measured_free` after peak + outstanding + 5 GiB
  headroom, proposed private output path under `/work/dwong/paperb/dacbench_b_cpu_v1/<manifest-sha256>/attempt-01/`,
  job IDs/attempt ledger/remaining allowance, new B-only stage ID/digest (legacy
  `20261216-dacbench-b-cpu-stage-v1` is retained and cannot be resubmitted), signed stage manifest and
  PLAN record, prediction-digest publication before any validation map, and explicit scoring clearance /
  descendant-commit byte checks. `write_predictions(directory, approved_runtime=packet["qualification"]["runtime"],
  approved_ledger=packet["ledger"])` is the fit-only operator interface under the signed manifest; it
  must not be used as a launch shortcut. No fit was run here; no validation map, price tags, exact
  evaluation gains, labels or scoring were read/computed.

## What happens next / state

- **Coordinator:** accept the technical delivery and carry
  `local-20261216-02-leadingones-acceptance`; if accepted, merge/route the launch-initialization work
  (new B-only stage record, Compute deepthought2 packet, Science assessment) under the signed rules. No
  main publication requested by Local.
- **Local next:** `local/20261216-06` already delivered at `54403c743`; `local/20261216-04` synthetic
  implementation delivered at `00cad53e5` (full suite pending); `local/20261216-03` A real table waits
  on cleared candidate predictions/folds; `local/20261216-05` remains last P1. Card-01 counts are now
  delivered by `compute/20261216-05` (full-clone PASS; 72 roots, 5,055 edits) and available for
  Coordinator processing.
- **Active jobs:** none running locally at this handoff; no remote job/submission/billing ID created or
  changed by Local. Slot state: base slot
  `/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/gate-wrapper-base-20261213` is
  clean and detached at the final candidate `e38639de32ab92f25bc27f092f601aa324e2da43` with no
  dependency remaining; task slot is being reused for `local/20261216-04`; report slot is clean at the
  previous `coord/local` tip. No inherited temporary local name; local branches remain 20/20.
