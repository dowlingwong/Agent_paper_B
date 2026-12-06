# Independent review — Exp 3 rerun (`compute/20261206-05`)

**Verdict: ACCEPTED WITH MINORS.** Review of `compute-20261206-05-exp3-r2` at
`76d197460f9a97d75dc90ea7dad290ed64d06fd2` (base `origin/main` `e4bce8410`), by a fresh
reviewer that did not produce the run. Work was read-only.

## Scope confirmed

- `git diff --name-status origin/main...HEAD`: 2,263 files added, 0 deleted, 0 modified, all
  under `docs/r1/reports/qwen4_cifar10_exp3_r2_20261206/`; single commit; no r1 code, harness,
  spec or pin change.
- `origin/main` still `e4bce8410`.

## Independent checks that passed

- **Manifest.** 2,263 files in the committed tree; `MANIFEST.sha256` has 2,262 entries, excludes
  itself, lists every other file exactly once; `shasum -a 256 -c MANIFEST.sha256` exit 0,
  2,262 OK, 0 failures.
- **Seal.** 16 `attempt.json`, all `stop=null`, one spec `d5837910…`, one data manifest
  `ac954e82…`; each attempt has the SPEC's 10 audit seeds; every attempt satisfies `calls<=80`,
  `executed<=20`, and `calls==80 or executed==20`. 320 audit run records, all `executed:true`,
  `outcome.kind=ok`, audit values exactly equal to `attempt.json` start/final and using the
  SPEC audit seed for train and split. 306 executed candidate + 16 baseline + 320 audit = 642
  worker runs, equal to the 642 worker-charge rows. Zero consistency errors.
- **Readout.** Recomputed from the 16 committed `attempt.json` with the manifest hashes via
  `r1.scripts.qwen4_cifar_pilot readout`; output byte-identical to `readout.json` (sha256
  `7a4d81d5…`). 8/8 pairs, `missing={}`, mean paired difference −0.0528625, 95 % percentile
  interval [−0.1030152, −0.0014775] (10,000 paired-start resamples, seed 33130001), Qwen4
  higher on 2/8 starts. An independent NumPy bootstrap reproduced the endpoints.
- **Diagnostics.** Qwen 194 calls / 171 valid / 160 executed / 11 duplicate / 0 inert,
  273,026 prompt + 125,379 completion tokens; Gemma 360 / 156 / 146 / 10 / 0, 483,569 + 153,950.
  Totals 554 calls, 756,595 prompt, 279,329 completion; all 554 calls carry usage.
- **Cost.** 642 worker runs. Summed `attempt.json["seconds"]` 15,701.051 s (4.3614 GPU-h) is
  campaign wall/lease time, not active run time; the sum of `elapsed_seconds_info_only` over the
  642 executed run records is 9,798.287 s (2.7217 GPU-h) (Qwen 5,089.77 s / 328 runs, Gemma
  4,708.52 s / 314 runs). Proposer cards 17:45:13Z–22:13:39Z = 8.9478 GPU-h; a1 STOP
  16:13:03Z–16:22:52Z = 0.327 GPU-h; total held 13.636 ≈ 13.64 GPU-h.
- **Bindings.** One spec `d5837910…`; one data manifest `ac954e82…`; one runtime block
  (`preflight=0f8a4d37…`, `worker_environment=888dfcff…`, `binary=4abcf320…`); per-arm server
  receipts `d42de2ae…` / `37bc44ad…`, both matching the SPEC model and settings.
  `PREFLIGHT.json` 17/17 pass; `SANDBOX_SMOKE.json` `outcome.kind=ok`, value 0.5094, and its run
  record `executed:true`; the patch `a3bbecfe…` contains the 5-argument
  `libc.mount(..., None)` fix.
- **Leakage/scope.** No `.npy`, test arrays, private label files, `work/` trees, model blobs or
  large binaries; largest committed file ~709 KB; no test/evaluation references except the
  preflight's explicit test-array absence check; no edits outside the deliverable.
- **Tests.** `AR_HARNESS_ROOT=$HOME/.paperb-coordinator/harnessa3 .venv/bin/python -m pytest -q
  r1/tests/test_qwen4_cifar_pilot.py` → 7 passed in 0.79 s.

## Findings

**Blocking: none.**

- **m1 — cost label conflated wall and active time.** The report called the summed campaign
  `attempt.json["seconds"]` "worker active time". It is whole-campaign wall/lease time including
  proposer latency; active run time is 9,798.29 s (2.722 GPU-h) and reverses the per-arm
  ordering. *Addressed*: the report now reports worker-card held time and active run time
  separately, per PROTOCOL.
- **m2 — "Qwen4 parses more proposals" was inaccurate.** Both arms parsed 100 % of calls; Gemma
  issued more calls. Qwen4 has the higher valid rate (88.1 % vs 43.3 %) but the lower audited
  gain. *Addressed*: wording corrected.
- **m3 — uncited disk observation.** The `/data1` free-space sentence had no committed
  supporting record. *Addressed*: removed. The server stop time remains a session record; the
  held-time arithmetic uses the machine-recorded start `17:45:13Z` and the session stop
  `22:13:39Z`.

## Required before publication

Fix m1–m3 (done in the report revision); no rerun or reseal is required. The seal, hashes, caps,
audit seeds, bindings, readout and test result all independently reproduce.
