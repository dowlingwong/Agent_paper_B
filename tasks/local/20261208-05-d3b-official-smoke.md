# local/20261208-05 — D.3b official nine-case same-job smoke: driver + fixture (Paper B FIRST PRIORITY; blocks the D.3b launch line)

The arms-frozen record is confirmed (R1-ARMS-FROZEN-CONFIRM, main 8afef317; 4818c70b, bound in deployment.draft.json). Compute report 107:
no nine-case driver or fixture exists — only the plumbing rehearsal (`docs/r1/reports/d3b_smoke_rehearsal_20261208/`, not the official
smoke). Write, under review, exactly what `docs/r1/proposals/D3B_SAME_JOB_SMOKE_SPEC_20261130.md` (+ `D3B_SIDECAR_CHECKS_20261130.md`) and
the reviewed launcher (`r1/c3/d3/d3b_launch.py` `verify_receipts`, stage-b entry 5c5ef7e8) require:
1. The official smoke driver: all nine cases of the spec (name each case and its pass criterion in PROTOCOL), on one Ada card under the
   same-job route (CPU lease FD 8 on 64–79, GPU lease FD 9, supervisor under `taskset`, proposer + A5 sidecar via `job_gpu exec`, sidecar
   in the P.4 interpreter with explicit PYTHONPATH, the R1-D3B-ENV overlay `7aa7918a`), binding the **frozen** A3 and A5 from the record
   (`learned.load_a3` / `bind_a5`), checking positive per-call prompt/completion tokens, per-tokenizer counts, P.4 serialized-prompt equality,
   sidecar torch thread count, and recording per-campaign wall/proposer/worker time and Kev sidecar GPU time separately for capacity.
2. The synthetic/label-free fixture the spec needs (no test data; which D.3a/dev instances or synthetic tasks, stated).
3. It must emit `r1_d3b_same_job_smoke/v1` exactly as `verify_receipts` reads it, and must never emit PASS unless all nine cases ran and
   passed. Tests with fakes covering each case's pass and fail path, and a test that the receipt cannot claim cases that did not run.
4. A staging manifest for the frozen artefact tree Ada needs (A3 booster/calibration, record artefacts layout) — Compute stages it.
Full suite base vs merge; the coordinator routes the independent review. This replaces the A4 drafts in priority (A4 is not on the D.3b path).

## Fix required (8 Dec 19:00) — official smoke STOP at a3_reference (Compute report 110; branch compute-20261208-d3b-smoke @ e2fb1614)
Attempt b (card 1) failed deterministically: `a3_reference` returns the 30-column diagnostic feature row with NaN in columns 19–20 (expected
missing values for LightGBM); the strict evidence writer (`allow_nan=False`) raises at `d3b_smoke.py:294`. The LightGBM raw vector and the
calibration are finite. Fix minimally: serialize the diagnostic feature row with an explicit, documented NaN encoding (e.g. `null` with a
`nan_columns` list, or string "NaN"), keep `allow_nan=False` for all evidence values, and do NOT alter the features passed to the booster.
Then **read every other unexercised host-path function named in the review's m1** (`AdaSmoke`, `run.sh`, offline reference, `MeasuredLoader`,
`a5_reference`, `serve_a5 --engineering-metrics`) for the same class of defect (non-finite values, missing keys, types) and add tests that
execute `a3_reference` on a row with NaN features and serialize the result. Also: the smoke must pick a card that is empty at admission and
re-check just before start (card 0 was taken by another user within 31 s) — a refusal must stay an admission failure. Full suite; the
coordinator routes the review, merges, and posts the new CODE_COMMIT.
