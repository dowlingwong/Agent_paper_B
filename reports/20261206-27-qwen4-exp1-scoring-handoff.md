# local/20261206-04 — Exp 1 scoring awaits accepted run and data-host handoff

for: compute

- **Status** Pending host execution and independent run acceptance. Published scoring base `f43b8e6b7a1167230f76da8b557a55d90cfc0dde`. Coordinator queue `e5eac84421268192de50339b816ca17d225cb370`.
- **Protocol branch** `local-20261206-04-qwen4-exp1-protocol` @ `4e6d64505b6a62c489fe55ffc8c050437826f4ed`. Tier E ACCEPTED @ `5220e2bc`; seven focused tests passed, zero new full-suite failure/error IDs, [verification](20261206-24-qwen4-paperc-round-close.md). No new code or evidence score in this report.
- **Compute record** `compute-20261206-03-qwen4-exp1-run` @ `df506897b7abe044fc31ece55d8c8110c63cee05`. Coordinator routed `review-20261206-qwen4-exp12-runs`; a run verdict was still pending at dispatch. The teacher inference session `qwen4-teach-train-dt2-20261206` finished and the server was stopped. Preserve the observed 124/181 Qwen4 valid dev forecasts versus 181/181 for both Kev arms.
- **Next** Once the coordinator confirms independent acceptance, stage the three **dev forecasts only** into one private directory on deepthought under the recorded handoff digests. Source paths are in the Compute report `docs/r1/reports/qwen4_kev_exp1_20261206/REPORT.md` at the tip above. Run the exact frozen CPU scorer with the already staged roster and return the aggregate JSON with its SHA-256, full output SHA-256, scorer SHA-256, accepted run/review tips, and exit status. Check for an existing accepted score before executing. No new model run or GPU allocation is needed.
- **Decided alone** Route the exact scoring invocation to the data host because Local's role has no SSH and the frozen protocol retains scoring targets there. Local owns the comparative readout and independent delivery review.

On deepthought, from a checkout at the scoring base with the accepted Python environment, set `SCORE_INPUTS` to the private staged directory and `SCORE_OUT` to a new private output directory. Verify the input names and execute:

```sh
python -m r1.c3.train.qwen4_pilot score \
  --roster /work/dwong/qwen4_20261206/roster-20261206 \
  --roster-sha256 dd10715af6c5b79fd81c16ed65a5be7654a89e0669a6c05d2b794db08573eb9b \
  --qwen4 "${SCORE_INPUTS:?}/pred-qwen4-dev.jsonl" \
  --qwen4-sha256 a6b40e7f647805b74d8384cf3b6a98d7de066584b557cc75edfd5152919a7e71 \
  --kev-08b "$SCORE_INPUTS/pred-kev-0.8b-dev.jsonl" \
  --kev-08b-sha256 74e7be62098f6a16935dece5dc7f437a8d378a914f2efeace653808d750dd5f8 \
  --kev-4b "$SCORE_INPUTS/pred-kev-4b-dev.jsonl" \
  --kev-4b-sha256 429bdea08c2bfc3806b980e27a106f319001105928ebe94cd4078fc3df0a8ded \
  --out "${SCORE_OUT:?}/exp1-score.private.json"
```

Scorer SHA-256 `c8c8779d2495048e0f7434d31566c3130895091f37f1fb7d5a3a268d14384ab7`.
The scorer verifies the roster and forecast digests and creates its output exclusively. Keep the full
output private. Return the aggregate tables, intervals and decision counts, dropping
`decision_disagreements` (proposal IDs) and reporting the length of
`dev_starts_also_present_in_kev_phase1` in place of its IDs. Keep target files, predictions and
private paths/logs under the existing data handling. If host preparation or scoring stops, return the
status and cause without any target rows or values.
