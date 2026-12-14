# Evidence — compute/20261213-10 D.3c route 1

- Paper code branch `compute-20261214-10-data-link` @ `6cfa88bf8e66f50972851a72717f9cf3fb72c59f`.
- Harness branch `compute-20261214-d3c-data-link` @ `51c4a1695ad04b2a0bf87f3bc017d9ffffc59b09`.
- Independent review branch `review-20261214-route1` @ `0f32d7fa3296f5343a0876cda93c63a761c9291b`; `REVIEW.md` sha256 `6498f899e8ea927707bb4e1d62a26a7a77f7a2ba8459a1a18fdfc690de859531`.
- `original-run.log`, `original-focused/`, `original-paper-base.log`, `original-paper-tip.log`, `original-harness-base.inprogress.log`: copied from TASL-2 `/home/dowling/r1_tracks/d3c_route1_suites_20261214a` while the original job was still running the harness full suite (job `d3c-route1-suites-20261214a`, pane pid 2206636). The original job was not resubmitted.
- `corrected-paper-base.log` (reused byte-identical), `corrected-paper-tip.log`, `corrected-paper-compare.json`, `corrected-progress.log`, `corrected-run-record.txt`, `corrected-DONE`: from TASL-2 `/home/dowling/r1_tracks/d3c_route1_paper_tip_b_20261214a`; the corrected paper-tip rerun finished DONE 2026-12-14T12:26:40Z, EXIT_CODE=0, new FAILED/ERROR ids `[]`, missing `[]` (job `d3c-route1-paper-tip-b-20261214a`, pane %15 pid 2317412). The rerun adds only the pre-existing `origin/c1-chain-checkout-20261210` remote ref and tests the same tree `1beb3af7d18bdd8ac9fd8fd4febce5cadda02417`; harness root was `fe04114`.
- Both running jobs continue after this report; terminal states/logs and `compare.json` must be collected next round. No GPU, lease, model call, campaign or protected read was used.
