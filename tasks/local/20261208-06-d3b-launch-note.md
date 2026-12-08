# local/20261208-06 — D.3b launch note: final draft for the author's signature (Paper B FIRST PRIORITY)

Prepare now, filling everything except the smoke receipt and the measured capacity (Compute is running the official smoke at
`e00be06169abf36a9e6d8cf181ab4f38991b3b45`):
- The canonical note `docs/r1/authorizations/d3b_YYYYMMDD.md` exactly as `r1/c3/d3/d3b_launch.py` parses it (one ```text key block; approved,
  signed_by, a6_entered: false, R1-D3B-SIDECAR route, run ID, harness pin, constants, rev 7 pins, paper_commit = e00be061…, the launch-commit
  review path (coordinator is routing `D3B_LAUNCH_COMMIT_REVIEW_20261208.md`), arms_frozen = `docs/r1/arms_frozen/C3_ARMS_FROZEN_20261208.md`
  sha256 4818c70b…, environment receipt 7aa7918a…, deployment manifest hash, smoke receipt placeholder).
- Scope exactly as the author directed (8 Dec): 7 T0 CPU nodes, D.3a instances 6201–6218, A3 + A5 × 126 = 252 campaigns in 14 chunks, W = 20,
  call cap 80, rule layer/screen/threshold/KG verify as A2, a6_entered = false, R1-D3B-UNCONDITIONAL; terminal audits on deepthought; the
  frozen analysis runs once; the results table the author asked for (A3 and A5 vs D.3a A0 and A2: final gain + interval, training runs, LLM
  calls, prompt tokens, completion tokens, skipped runs, keeps, distinct configurations, Kev sidecar GPU time).
- Disclosed deviations: smoke m2 (measured sidecar wraps FrozenA5Loader), m3 (fresh-E2 trigger), m5 (production 20G systemd scope not
  exercised by the smoke), the R1-D3B-ENV differences, the kernel-pin scope.
- The exact PLAN §10 row text `R1-D3B-LAUNCH` the gate requires (note path + sha256 + paper commit), and draft dated-heading prose.
- A capacity section with placeholders for the smoke's measured per-campaign wall / proposer / worker / Kev sidecar GPU time.
No code change unless the gate format requires it (then route for review). The coordinator routes the review.

## Launch-commit review merged (8 Dec 18:50)
`docs/r1/reviews/D3B_LAUNCH_COMMIT_REVIEW_20261208.md` (sha256 `1a0a77029ddfb99529402b071d1b465c4f792c2888a93790bdc4d7f087c92389`; `Code-Commit: e00be061…`, `Verdict: ACCEPTED`) is on main. Use it as the note's `review_path` / `review_sha256` with `paper_commit` e00be06169abf36a9e6d8cf181ab4f38991b3b45.

## Launch-commit review 2 (8 Dec 19:50)
The launch now binds `paper_commit` ee80538c2ce5d21ee5118b7f9a5a3c0a1a9d14d3 with `review_path` `docs/r1/reviews/D3B_LAUNCH_COMMIT_REVIEW_2_20261208.md` (sha256 `8a3420335697a8dba4927cb75f014317805765641296bf744b7852195131cd05`; merged on main). Update the note draft accordingly; smoke receipt + capacity still pending.

## Smoke PASS (8 Dec 20:00) — finish the note
Official smoke PASS: run `d3b-smoke-eng-20261208c` at ee80538c, receipt sha256 `3774fc4e96b729eb8358574125845a1b04b8cc3b6325d13a6579548036dbc8ac` (record branch `compute-20261208-01-d3b-smoke-pass` @ 85be524f; Claude review + production capacity estimate from D.3a records in progress). Bind the receipt in the note/deployment/manifest drafts now (re-hash; SHA256SUMS), leave only the capacity numbers to fill from the review, and draft the dated PLAN prose + `R1-D3B-LAUNCH` row exactly as the gate parses. Publish on a branch; the coordinator routes the final note review.
