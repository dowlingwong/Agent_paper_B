# Step5 blinded dev test — independent FREEZE.json acceptance (Claude)

**Reviewed:** `compute-20261210-step5-infer-freeze` @ `3447f499a465952cc28078c351ffb4260625292a`. That commit is
`origin/main` `b6a7e461` plus Compute record 162, `docs/r1/reports/step5_infer_freeze_20261210/`. I also read the
relay amendment on `compute-20261209-step5-air-outer` @ `660bb7be2491667a892420f19e5ba9d5eb9050c0`.
**Accepted producer:** `7d77b4de3410daa6b5658b3b0f36f4c6783ea5e6`, accepted in my recheck 7 (`fbfdfe3e`).
**Method:**
- I used committed bytes only, in my scratch clone.
- I opened only the hash-only receipts committed under `captures/`: `FREEZE.json`, `RUN.json`,
  `READY_FOR_FREEZE.json`, `summary.json`, the logs and the hash lists.
- I read no prediction vector, attempt payload, target, label, sealed or evaluation value, and no credential.
- I called no external API.
- The checks below recompute digests from those bytes and from the code at `7d77b4de`.

## Verdict in brief

I accept **`FREEZE.json` SHA-256 `5cdb43dc53fe7fe81ef0cc666f335e41e2f9d7ba79a6b73871a4610e8221f395`** for scoring.

**What checks out:**
- The freeze binds the clean `7d77b4de` code, the relay config, the frozen prompt serialization, the roster,
  the dev inputs, the dev-ID and Qwen4-124 ID sets, and the smoke receipt.
- The relay endpoint is the only deviation from the accepted configuration.
- All 181 rows are terminal exactly once, and the 7 `invalid_output` rows were neither retried nor repaired.
- Cost and served-model accounting are consistent.
- Nothing in infer or freeze reads targets.

**Two conditions apply to the record and readout.** Neither blocks `score`.

## (1) Bindings

| Binding | FREEZE / RUN value | Check |
|---|---|---|
| `FREEZE.json` bytes | `5cdb43dc…` | `shasum -c captures/SHA256SUMS`: all 10 files OK; the same digest appears in `run-files.sha256`, `remote-paths.txt` and the `infer-freeze.log` line |
| Producer code (8 files) | `step5_dev_blind.py` `040a2e23…`, `qwen4_pilot.py` `c8c8779d…`, `kev_decision_value.py` `991df8dd…`, `rules.py` `308926c9…`, `arms.py` `4af42c43…`, `metrics.py` `3c361096…`, `labels.py` `8f2d5569…`, `types.py` `8c235dc6…` | Each one equals `git show 7d77b4de:<file> | sha256` (recomputed). `RUN.json.code` is the same as `FREEZE.code`, so `freeze()`'s run-to-freeze code check passed |
| Config | identical in `FREEZE.config` and `RUN.config`; canonical digest `3da8a04e…` | Recomputed with the producer's `canonical_json` and found equal. The file SHA `c52a8902…` is a data-host value that I cannot recompute from committed bytes |
| Config fields | `requested_model` `step-5`, `reasoning_effort` `low`, `max_tokens` 1024, `temperature` 0.0, `top_p` 1.0, `timeout_seconds` 120, `max_transport_attempts` 2, CNY, `max_cost` 30, prices 7.00 / 0.70 / 20.00 per million | Equal to protocol §1, §3 and §8 at `7d77b4de`. The **only** difference is `endpoint` = `https://co.air-outer.com/v1`, as the author's amendment at `660bb7be` records |
| Prompt serialization | `f8958d67…` | equal to the frozen value |
| Roster / dev inputs / dev IDs / Qwen4-124 IDs | `dd10715a…` / `6e9f4355…` / `105473b7…` / `993b17e5…` | equal to the module constants at `7d77b4de` |
| Smoke receipt | `RUN.smoke_receipt_sha256 = [8bb40cb0…]`; a single receipt, which passed; served `step-5`; 1 request, 0 failed | Equal to the live-file hash in `run-files.sha256`. The smoke cost of CNY 0.003615 = (305 × 7 + 74 × 20) / 1e6 |
| Run record | `run_sha256` `3259fb0d…` | equals the committed `RUN.json` |

## (2) Rows and the invalid-output policy

- `rows` 181 = `valid` 174 + `failures.invalid_output` 7.
- `summary.json` gives 181 attempt rows and 181 unique proposal IDs.
- `freeze()` itself refuses missing, duplicate or invalid-vector rows, and anything other than exactly one
  terminal row per planned ID. It passed.
- **No retry and no repair.**
  - `api_requests` 181 equals `rows`, and `transport_retries` = 181 − 181 = 0. Every row therefore had exactly
    one request.
  - `freeze()` additionally refuses a format failure that is followed by another attempt. The 7 rows are terminal
    `invalid_output` on their only attempt.
  - The interchange stores no vector for them.
  - They count as failures (`row_failure_rate` 7/181 = 0.0387) and are excluded from every paired contrast,
    never imputed, as protocol §4 and §6 require.
- **Coverage by task.** The valid counts are 15/19, 16/16, 28/29, 29/29, 23/23, 25/27 and 38/38, which sum to 174.
  The losses are 4 in `digits_mlp`, 2 in `sonar` and 1 in `climate`.
- **§9 and stop thresholds.** The protocol defines no numeric row-failure threshold. §6 "Pre-declared coverage
  reading" says low coverage is "not by itself a failed run" and is read from the frozen counts. 3.87% is far
  below Exp 1's roughly 30%. Every task keeps at least 15 valid rows, so no RPS per-task cell falls below the
  5-row public threshold from coverage alone.
- No STOP boundary is breached. There is no `RUN_STOPPED`, and `READY_FOR_FREEZE.json` shows 181 rows.

## (3) Cost, cap and served model

- **Cost.** The dev cost (138,947 × 7 + 18,197 × 20) / 1e6 = CNY 1.336569. Adding the smoke's CNY 0.003615 gives
  **CNY 1.340184**, which equals `FREEZE.cost`, `READY.cost` and the log's `cost_cny` plus the smoke. Cached tokens
  are 0.
  - `usage_complete` is `true` and `cost_is_estimate` is `false`.
  - The total is 4.5% of the CNY 30 cap. `freeze()` refuses any total above the cap.
- **Served model.** `requested_model` and `served_model` are both `step-5`.
  - `freeze()` refuses a completed attempt whose `actual_model` differs from the smoke's served model. The
    log's `served_models` is `["step-5"]`.
  - *Limitation (disclosed in the amendment):* through an author relay, `model` is the ID the relay returns. The
    receipts show what the relay reported, not which upstream model actually ran.
- **Relay billing.** The author confirmed that relay billing equals the smoke receipt ("Step5 扣费核对一致") before
  `infer`, as the amended §9 requires.

## (4) No target read before score

- `infer` and `freeze` at `7d77b4de` call `load_roster`. That function reads `manifest.json`,
  `train.inputs.jsonl` and `dev.inputs.jsonl`, and touches the target files only with `exists()`. I reviewed this
  in the original review and in rechecks 1–7; the code is byte-identical here.
- The only paths that read targets or labels are inside `score`, after its freeze checks.
- `FREEZE.targets_read` is `false`.
- The capture wrapper `capture_remote.sh` copies the hash-only receipts and logs. It hashes `predictions.jsonl`,
  `failures.jsonl` and `attempts.jsonl`, and counts attempt outcomes and IDs. It opens no target, label or release
  file. Its first run hit a path bug and copied nothing private; that is recorded.
- **The key.** It was loaded from `/home/dwong/STEP_API_KEY` (mode 600) into the run shell only. The logs show only
  `KEY_MODE 600 dwong` and `KEY_PRESENT True`, never the value. The producer read it from the environment, as the
  protocol requires.

## Conditions

- **C1 — merge the relay amendment into the record line before the readout is committed.** `660bb7be` (protocol
  §1, the relay amendment) is **not** an ancestor of `3447f499` or of `origin/main`. At `3447f499`, protocol §1
  still names `https://api.stepfun.com/v1` and config `f62c8fb1…`, while `FREEZE.config.endpoint` is the relay.
  Merge `compute-20261209-step5-air-outer` together with this record, so the protocol on the record line matches
  the frozen config.
- **C2 — complete the §9 smoke note in the readout.** §9 asks the operator to record whether `completion_tokens`
  includes reasoning tokens. The record gives the author's billing equality but not that item. The smoke reported
  only 74 completion tokens under `reasoning_effort=low`. Either state the finding, or state that it is unknown
  through the relay. This has no effect on the cap: even double the reported completion tokens would stay under
  CNY 2 of the CNY 30 cap.

## (5) The score step

`score` refuses unless all of the following hold, in this order, before any target or label is opened:
1. The SHA-256 of `FREEZE.json` equals `--freeze-sha256`.
2. The schema is `…-freeze/1` and `targets_read` is `false`.
3. `FREEZE.code` equals the scorer's `code_hashes()`, so `score` must run from code identical to `7d77b4de`.
4. The `RUN.json`, `predictions.jsonl`, `failures.jsonl` and `attempts.jsonl` bytes equal the digests in the freeze.
5. The Qwen4 dev predictions equal `a6b40e7f…` and the Kev-4B dev predictions equal `429bdea0…`.
6. The roster manifest and inputs re-verify, the prompt digest equals the freeze, Qwen4 reproduces the 124-ID set
   `993b17e5…`, and Kev-4B covers the 181-ID set `105473b7…`.

Only then does it read the labels:
- `train.targets.jsonl` and `dev.targets.jsonl`, each bound by the manifest hash;
- the released Sweep 2 **train/dev** fresh-seed labels through `arms_freeze.load_traindev` with the pinned receipt
  `de95b218…`. That loader refuses any receipt that is not `traindev` or that has evaluation rows. No test,
  evaluation or sealed partition is opened.

It writes the private score, which is row-level and stays on the data host, and the allowlisted public summary,
and prints `reference_check`. The readout quotes `reference_check.ok`, which expects Kev-4B − mean pooled RPS of
+0.002732 within 1e-6.

The score command uses the same clean `7d77b4de` checkout as `infer`, with the data-host interpreter named in the amendment's pre-smoke checks. The record does not name the interpreter `infer` used; any interpreter whose `numpy` reproduces the scorer suffices, because the code binding covers the module bytes only. Outputs go to
`/work`, because `/ceph/dwong` is over quota. The `--out` and `--public-out` paths must not exist yet.

```sh
cd <clean 7d77b4de checkout>; test -z "$(git status --porcelain)"; git rev-parse HEAD   # 7d77b4de3410daa6b5658b3b0f36f4c6783ea5e6
export PYTHONPATH=<clean 7d77b4de checkout>
/ceph/dwong/r1_prepare_20261025/venv/bin/python3 -m r1.c3.train.step5_dev_blind score \
  --roster /ceph/dwong/qwen4_20261206/roster-decision-20261207 \
  --run-dir /work/dwong/step5_20261209/run-infer-20261210a \
  --freeze-sha256 5cdb43dc53fe7fe81ef0cc666f335e41e2f9d7ba79a6b73871a4610e8221f395 \
  --release-root /work/dwong/s2_release_20261122/release_sweep2_traindev_v2 \
  --qwen4 /ceph/dwong/qwen4_20261206/preds/pred-qwen4-dev.jsonl \
  --kev4b /ceph/dwong/qwen4_20261206/scoring-inputs/pred-kev-4b-dev.jsonl \
  --out /work/dwong/step5_20261209/step5-score-private-20261210a.json \
  --public-out /work/dwong/step5_20261209/step5-score-public-20261210a.json
```

Commit only the public JSON and the printed `scored` line (private and public SHA-256, denominators,
`reference_check`). The private score stays on the data host. After scores are visible, protocol §5 forbids any
change to the prompt, model, decoding, roster or predictions, and any re-run of rows.

FINAL VERDICT: ACCEPTED WITH CONDITIONS — FREEZE.json 5cdb43dc53fe7fe81ef0cc666f335e41e2f9d7ba79a6b73871a4610e8221f395 accepted for score (binds clean 7d77b4de code, relay config 3da8a04e with endpoint the only deviation, prompt f8958d67, roster dd10715a, dev inputs 6e9f4355, smoke 8bb40cb0; 181/181 terminal, 174 valid, 7 invalid_output unretried and counted as failures; CNY 1.340184 of 30 reconciles; served step-5; no target read); conditions C1 merge the relay amendment 660bb7be into the record line and C2 complete the §9 reasoning-token note in the readout, neither blocking score @ 3447f499a465952cc28078c351ffb4260625292a
