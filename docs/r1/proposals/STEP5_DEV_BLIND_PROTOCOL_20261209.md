# Step5 immediate-edit forecast — blinded development protocol

**Status:** author parameters recorded; the author's relay endpoint and its config are recorded in §1. Audit and cost estimate PASS at the accepted execution commit; **the synthetic smoke is still held because `STEP_API_KEY` is not visible in the checked `deepthought` process environments**. No paid request has been sent and no target or label file has been read.
**Task branch:** `exp/step5-dev-blind-20261209`.
**Base commit:** `04de87637c377080a5b77553ebc835851aae2a04`.
**Implementation commit at preparation:** `150bf476045168cd386457e44e68bf0aa49c10b1`.
**Accepted execution commit:** `7d77b4de3410daa6b5658b3b0f36f4c6783ea5e6` (review `fbfdfe3e`, ACCEPTED).
**Scope:** Paper B development diagnostic only; 181 released dev edits, never the 757 train rows, test rows, evaluation values, canonical arms or a formal gate.

This protocol reuses the frozen [Qwen4/Kev Exp 1 protocol](QWEN4_KEV_EXP1_PROTOCOL_20261206.md), its [run record](../reports/qwen4_kev_exp1_20261206/REPORT.md), the [accepted scoring record](../reports/qwen4_kev_scoring_20261206/REPORT.md), and the [Kev-4B decision-value record](../reports/kev_decision_value_20261207/REPORT.md). Where this file is silent, those records and `canon/COMPUTE.md` apply.

## 1. Author-supplied execution parameters

The author supplied the following values on 9 Dec 2026.

| Parameter | Frozen value | Status |
|---|---|---|
| Execution host | `deepthought` | selected |
| API host and region | `https://co.air-outer.com/v1` (author relay, not `api.stepfun.com`) | selected 9 Dec, supersedes the earlier StepFun host |
| Account-available model | `step-5` | selected |
| Total cost cap | CNY 30.00, including smoke and retries | selected |
| Private config path (data host) | `/ceph/dwong/qwen4_20261206/step5-config-air-outer-20261209.json` | recorded on data host |
| Private config file SHA-256 | `c52a8902ed1be2d968b2df4784a7fa9ca9404afa4b42b798845ad9b4ae81ff6d` | recorded on data host |
| Private config canonical digest | `3da8a04e72afb3c8bac0ae91878f5a05d3979e07a165e9a81e27d0c639cc3f79` | recorded on data host |
| Earlier StepFun config (superseded) | `/ceph/dwong/qwen4_20261206/step5-config-cn-20261209.json`, SHA-256 `f62c8fb1661a540ba1605921e1a462d6bb461c0791b21221bf39626d98d1ecbf` | kept unchanged as the earlier record |
| `STEP_API_KEY` | author-injected process environment | **not visible in either checked `deepthought` process on 9 Dec 2026** |

`STEP_API_KEY` is injected by the author into the execution-process environment. The producer checks only `bool(os.environ.get("STEP_API_KEY"))`; it never reads a secrets file and never writes the key, `Authorization` header, raw request headers or raw response text to a receipt or log. The key was absent from the Mac process and from both the non-login and login-shell `deepthought` processes checked on 9 Dec 2026. Paid execution remains blocked until the author exposes it to the run shell and a fresh presence check passes.

### Relay-endpoint amendment (9 Dec 2026, author)

Author: "STEP_API_KEY建好了, 在/home/dwong下面，model name是step-5， url is https://co.air-outer.com/v1".

The author replaced the StepFun direct endpoint with the relay `https://co.air-outer.com/v1`. A new private config was written at the data-host path above by copying `step5-config-cn-20261209.json` and changing **only** `endpoint`; `requested_model`, reasoning effort, token cap, temperature, top-p, timeout, transport attempts, currency, total cap and prices are unchanged. The code is unchanged at the accepted execution commit; only the config differs, so the earlier config remains the byte record for the StepFun route.

The relay is an author-supplied service, not a StepFun-operated region. The code still refuses redirects, checks the returned model ID against the passing smoke and logs the served model ID; the smoke receipt is the evidence of what the relay actually served. The §9 dashboard check now compares the relay's billed amount with the receipt, while the cap arithmetic still uses the author-supplied StepFun-list prices above.

Pre-smoke checks at `7d77b4de`, under the data-host interpreter `/ceph/dwong/r1_prepare_20261025/venv/bin/python3` with `PYTHONPATH` set to a clean sparse checkout (`git status --porcelain` empty):

| Check | Result | SHA-256 |
|---|---|---|
| `audit` (roster manifest and train/dev inputs only; no target or label read) | PASS, 181 dev rows; code hashes include `step5_dev_blind.py` `040a2e23…` | `e2552afec96ccaf8ee7329d0a3a6a338652ac8a25d5b791d7a130a3d4cfdab46` |
| `estimate` (offline worst case, `paid_requests_sent=0`) | CNY 13.772752 worst case; 364 requests, 902,576 prompt and 372,736 completion token upper bounds; cap CNY 30 unchanged | `d626d931d4b427888be40b63bdf0e4735f5aad3832e468fc4ceb0ad3522db55b` |

Audit and estimate ran with no API key and sent zero paid requests. The synthetic smoke (`smoke --allow-paid`), and every later step, stays held until the key-presence gate passes.

## 2. Frozen roster, inputs and prompt projection

The data-host roster is `/ceph/dwong/qwen4_20261206/roster-decision-20261207` on `deepthought`. The older `/work/dwong/qwen4_20261206/roster-20261206` path no longer exists; the two surviving roster copies were byte-checked.

| Item | Frozen value |
|---|---|
| Roster manifest SHA-256 | `dd10715af6c5b79fd81c16ed65a5be7654a89e0669a6c05d2b794db08573eb9b` |
| Train input SHA-256 | `df983c813a81bf149327c15a42fde40607374c3a737d01b519ee842e84adb35f` |
| Dev input SHA-256 | `6e9f43553195db6a3501eec07e3081779c908d06bad67a271bf8b5e902664580` |
| Dev ID-set SHA-256 | `105473b7b3fa13b5d8dd6896ed2bc8fa27facc93c535253e90b9b3ab5d351720` |
| Original Qwen4-valid 124 ID-set SHA-256 | `993b17e59bf986211b0baddf8bd5893296c770940ca1befea849f6d708fe6ea1` |
| Serialized dev messages SHA-256 | `f8958d67224e4523ec232cb43e941e35484a03cb079579c3bda9398dacb21515` |
| Qwen4 dev predictions SHA-256 | `a6b40e7f647805b74d8384cf3b6a98d7de066584b557cc75edfd5152919a7e71` |
| Kev-4B dev predictions SHA-256 | `429bdea08c2bfc3806b980e27a106f319001105928ebe94cd4078fc3df0a8ded` |

The roster contains 757 train and 181 dev rows, 42 and 21 search starts, and seven primary tasks. Each task has three dev starts. Dev rows by task are 19, 16, 29, 29, 23, 27 and 38 for `digits_mlp`, `openml_breast_w`, `openml_climate`, `openml_credit_approval`, `openml_ionosphere`, `openml_sonar` and `tabular_mlp`.

The producer reads only `manifest.json`, `train.inputs.jsonl` and `dev.inputs.jsonl`. It verifies the manifest and both input hashes, the exact 181-ID set, the four prompt fields and the original 12-option order. It does not open either target file before freeze.

Every request uses `r1.c3.train.qwen4_pilot.teacher_messages` without modification. The only model-visible content is the original `state`, `proposal`, `question` and `options`; `state` retains the receipted Track P history serialization and cutoff byte-for-byte. `proposal_id`, `node` and `instance` remain local join keys. No train row is sent to the API.

The original exclusions remain 1,100 `no_audited_material_target`, 180 `pre_dup_train_repeat`, 10 `pre_dup_train_repeat+kev_phase1_repeat`, and 301 `wdbc_sensitivity_only`.

## 3. Frozen model and transport settings

The JSON configuration is the single authority for smoke and dev collection. Its SHA-256 is bound into the run and freeze receipts.

| Setting | Frozen value |
|---|---|
| Endpoint | Author-supplied HTTPS StepFun base URL ending in `/v1`; no query, userinfo or redirect |
| Requested model | Author-supplied exact model ID |
| Reasoning effort | `low` |
| Maximum output tokens | 1024, including reasoning and final answer |
| Temperature / top-p | `0.0` / `1.0` |
| Streaming | `false` |
| Tools / conversation state | none |
| Seed | not sent; the selected service protocol does not expose a pinned seed |
| Per-attempt timeout | 120 seconds |
| Transport attempts per edit | at most 2 |
| Retry-After | honoured up to 30 seconds |
| Prices and currency | author-supplied; all smoke and retry usage counts against one cap |

The request is `POST <endpoint>/chat/completions` with `model`, `messages`, `temperature`, `top_p`, `max_tokens`, `reasoning_effort` and `stream`. No `response_format` is imposed: the required output is a bare JSON **array**, and the original teacher system prompt already asks for exactly that array.

A label-free synthetic request must pass before dev collection. The smoke receipt records the service-returned model ID, usage, cost, finish reason and validity. Every dev response must return the same model ID as the passing smoke; a missing or changed model ID stops collection before freeze. Reasoning content is permitted for Step5 but is never stored or printed; only its presence is recorded.

## 4. Output, failure and budget accounting

A valid response is one bare JSON array of 12 finite numbers in `[0,1]`, with sum within `0.001` of 1. An accepted array is normalized once. The canonical interchange then requires sum within `1e-6`. Bin 0 remains “active configuration unchanged”.

| Condition | Terminal row | Retry? |
|---|---|---|
| Valid array | `probabilities` | no |
| `finish_reason=length` | `truncated` | no |
| Malformed array, wrong length, non-finite/out-of-range value, markdown, content filter or missing stop | `invalid_output` | no |
| Timeout, connection failure, invalid HTTP envelope, HTTP 408/429/5xx | retry within the two-attempt cap | yes, at most twice |
| Other HTTP 4xx, including auth/model errors | stop collection; no freeze | no |
| Transport failure after two attempts | `request_failed` | no |

A format or truncation failure is never re-prompted. A valid forecast may have earlier transport failures, but exactly one accepted response and no attempt after the terminal response. The append-only attempt ledger stores outcome, HTTP status, actual model, finish reason, usage and cost, but no raw content. If a crash occurs after the attempt ledger is fsynced and before the prediction append, resume reconstructs the terminal prediction from that ledger.

Before each request leaves the process, an `attempt.pending.json` marker is fsynced with the proposal ID, attempt number, conservative reservation and prompt/completion token bounds. A crash after the send therefore cannot hide a billed attempt: resume charges that reservation, records it as one conservative `request_failed` attempt, and then applies the same two-attempt cap. If the final attempt row is already durable, resume removes only the marker. `freeze` refuses an un-recovered pending marker. A smoke written to a different `--out` also refuses when an orphaned `*.pending.json` marker from another output exists, so an unreconciled billed smoke cannot be bypassed; a same-`--out` re-run reconciles its marker and charges the reservation. Exceptions raised while decoding a response body or its usage (for example `IncompleteRead`, `UnicodeDecodeError` or malformed usage) are treated as transport failures and count against the same cap; they never escape as an unrecorded send.

Before each request, the producer reserves a conservative cost using UTF-8 message bytes plus 128 tokens of envelope headroom and the full 1024-token output cap. It treats all input as cache-miss. Reported usage is used when present; the official StepFun `cached_tokens` field is accepted, with `prompt_cache_hit_tokens` also accepted for compatibility. Missing usage and failed transport attempts are charged at the conservative reservation and marked as an estimate. A request is not sent if the reservation would exceed the cap. If a provider bill surprises the reservation, the attempt remains recorded, collection stops, and freeze refuses the over-cap run. This is a local cap enforcement, not a guarantee against provider billing reconciliation differences.

## 5. Freeze before labels

`infer` writes `predictions.jsonl` and `attempts.jsonl` under a fresh data-host run directory. `freeze` requires exactly one terminal row for each of the 181 IDs, writes the separate `failures.jsonl`, validates the retry policy and actual model IDs, and writes an immutable `FREEZE.json` containing:

- roster, dev-input, dev-ID, Qwen4-124-ID and serialized-prompt hashes;
- prediction, failure, attempt and `RUN.json` hashes;
- valid/failure counts by reason and task;
- API request, retry, token and cost totals, including smoke;
- requested and served model IDs and the full private config;
- producer code hashes and `targets_read: false`.

An independent acceptor supplies the `FREEZE.json` SHA-256 to `score`. The scorer rejects a different freeze hash, changed run/prediction/failure/attempt bytes, or a missing freeze before it opens any target or label file. After dev scores are visible, no prompt, model, decoding, roster or prediction is changed and no row is re-run to improve a result.

## 6. Scoring and decision analysis

All scoring runs on the data host after freeze. The scorer verifies the target hashes in the frozen manifest, then reads the released Sweep 2 train/dev targets and fresh-seed audit labels. No test or evaluation partition is opened.

### RPS

The baseline is the existing unweighted per-task mean of all 757 training soft labels. RPS is the existing unscaled Track P RPS. Contrasts are **left minus right**, so a negative RPS difference favours Step5.

1. **Primary 181-row roster:** Step5 minus task train-mean and Step5 minus frozen Kev-4B. Each contrast uses its explicit valid-pair intersection; coverage, failure reasons, per-task valid counts, paired denominators and lost starts/tasks are reported. Missing forecasts are not imputed.
2. **Fixed Qwen4 124-row subset:** the original 124 Qwen4-valid IDs are locked by the hash above. Step5 is compared with Qwen4, Kev-4B and task mean on the Step5-valid part of that fixed subset. Step5-new missing rows are reported separately; the 124-row universe is never redefined by Step5 validity.
3. **Frozen reference:** Kev-4B minus task mean on all 181 rows is rerun as a regression reference.

Point estimates and 95% intervals are reported per task, pooled and equal-task. Uncertainty uses 2,000 within-task whole-search-start bootstrap draws, seed `20261206`, joint across arms and pairwise differences. Start sizes may be unequal. Single-start intervals are degenerate and labelled. The baseline is not resampled; intervals do not include audit-label noise.

The 124-row subset is selected by Qwen4 output validity and is not the full dev population. All 21 dev starts also appeared in Kev Phase 1 selection data; no retained dev proposal repeated a Kev fit/selection configuration pair after the exact-key filter. Both limitations are disclosed in every readout.

### Pre-declared coverage reading

The `±0.001` parse tolerance and the 1024-token cap are kept knowingly: Exp 1 produced roughly 30 % invalid outputs under the same contract, so low coverage is an expected property of the frozen model and settings, not by itself a failed run. Coverage is read from the frozen valid counts, failure reasons, per-task valid counts and paired denominators. Missing forecasts are never imputed or re-prompted, and every contrast is limited to its declared valid-pair intersection. A low-coverage readout is reported as such and is not a STOP unless it breaches a stated stop boundary.

### One-step decisions

For each valid pair, the existing prior-moment conversion and tau floor produce `(pi, mu, tau)`. The same frozen rules are used for both arms:

- run iff `proposal_value(pi, mu, tau, sigma_cmp) >= 0.1 * sigma_node`;
- keep iff the logged current-trial `delta_hat > -mu * sigma_cmp^2 / tau^2`, conditional on running;
- measured retained gain is `delta_label / sigma_node` from the fresh-seed audit mean;
- `net_runs = run_left - run_right`;
- `retained_gain = gain * (run_left*keep_left - run_right*keep_right)`;
- `net_utility = retained_gain - 0.1 * net_runs`.

The current trial enters only through `delta_hat` after predictions are frozen. The scorer reports the run/skip 2×2 table, both-run keep/discard 2×2 table, directional flip counts, marginal runs/skips/keeps/discards, net runs, retained gain and net utility per edit, with the same paired start bootstrap. Agreements remain in every denominator. Monetary API cost is reported separately from this node-noise-unit decision utility.

The private score keeps row-level decisions, direction totals and the largest positive/negative cases on the data host. The public summary is allowlisted and contains no proposal IDs, start IDs, prompts, predictions, label vectors, exact per-case utility, decision per-task cells, direction value fields or candidate gains.

### Public small-cell rule

The public summary suppresses every RPS sum, mean, estimate or interval whose cell has fewer than **5** rows. Suppressed cells keep only their row and search-start counts and carry `suppressed: true`. This applies to per-task RPS and the pooled/equal-task RPS estimates. The threshold is fixed here before collection and is not changed after any score is visible.

**Complementary suppression (RPS).** Direct suppression alone can be defeated by subtraction: a suppressed cell of 1–4 rows is recoverable from a published pooled total minus the published cells. Within each RPS partition the per-task cells are checked against the pooled and equal-task values; when the suppressed cells together hold more than zero and fewer than 5 rows, the partition's pooled and equal-task aggregate is suppressed too. Because the RPS difference is additive across comparisons, one suppression flag applies **per scope** (`full_181`, `qwen4_124`; the reference is inside `full_181`): if any comparison hides a 1–4-row RPS cell, every comparison in that scope suppresses its RPS per-task, pooled and equal-task values. Suppressed cells of zero rows (unused directions) expose nothing and need no complement.

**Decisions: minimal publication.** Decisions publish only the aggregate `counts`, `run_table` and `keep_table_given_both_run`, plus one pooled `net_utility` estimate with its 95% interval, and only for two `full_181` comparisons: `step5_vs_train_mean` and `step5_vs_kev-4b`. The frozen reference `reference_kev-4b_vs_train_mean` and every `qwen4_124` decision value remain private; their counts may be published. The two pooled values are published only when both comparisons' xor-actual-keep supports — the rows where exactly one arm actually keeps, which are the only rows with a nonzero retained gain — and the gain-level support of the derived contrast `c1 - c2` are each at least **5** rows. That derived support counts shared rows where the two comparisons' right-arm actual keeps `(right_run ∧ right_keep)` differ; net utility also contains the known `-0.1 * net_runs` term, so counting rows where net utility differs would inflate the support without carrying a label gain. The `c1 + c2` direction is implied by the other two checks (its support is their union) and is not checked separately. Otherwise both comparisons publish only the counts and mark the pooled value suppressed. Decision per-task cells, the decision equal-task value, every direction value field (`candidate_gain`, `net_runs`, `retained_gain`, `net_utility`) and the per-case entries remain in the private score. This deliberately gives up the decision breakdown and every cross-row-set decision contrast. The two published totals share their paired row set, so the three checked directions (`c1`, `c2`, `c1 - c2`) are the only ones in which a nonzero per-row gain pattern can cancel.

**Nested comparisons and the publication guard.** The summary contains comparisons over nested valid-ID sets (the full 181-row roster and the 124-row Qwen4-valid common set). Two valid sets that differ by fewer than 5 rows add a cross-comparison differencing channel. The summary publishes no proposal IDs or row-level values. Before writing the public summary, the guard checks that each scope either publishes or suppresses RPS for every comparison, that every published RPS cell has at least 5 rows, and that decisions either publish exactly the two allowlisted `full_181` comparisons or nothing at all. It refuses a published reference, any `qwen4_124` decision value, a partial allowlist, a support below 5 rows or an extra decision field. The remaining disclosed channel is the RPS per-task nested residual (p7b), which is not a decision value.

## 7. Reproduction commands

Run from the reviewed data-host checkout with the released roster and the accepted StepFun config. `FREEZE_SHA` is copied from the independent acceptance receipt, not recomputed after labels are opened.

```sh
export PYTHONPATH=<reviewed-checkout>
export ROSTER=/ceph/dwong/qwen4_20261206/roster-decision-20261207
export CONFIG=/ceph/dwong/qwen4_20261206/step5-config-cn-20261209.json
export RUN=<fresh-data-host-run-directory>

python3 -m r1.c3.train.step5_dev_blind audit \
  --roster "$ROSTER" --out <fresh-audit.json>
python3 -m r1.c3.train.step5_dev_blind estimate \
  --roster "$ROSTER" --config "$CONFIG" --out <fresh-estimate.json>

# Paid: only after the author fills section 1 and approves the cap.
python3 -m r1.c3.train.step5_dev_blind smoke \
  --config "$CONFIG" --out <smoke.json> --allow-paid
python3 -m r1.c3.train.step5_dev_blind infer \
  --roster "$ROSTER" --config "$CONFIG" \
  --prompt-sha256 f8958d67224e4523ec232cb43e941e35484a03cb079579c3bda9398dacb21515 \
  --smoke <all-smoke-receipts.json> --run-dir "$RUN" --allow-paid

# Offline seal; still no target/label read.
python3 -m r1.c3.train.step5_dev_blind freeze --roster "$ROSTER" --run-dir "$RUN"

# Paid-run scoring only after independent acceptance of FREEZE_SHA.
python3 -m r1.c3.train.step5_dev_blind score \
  --roster "$ROSTER" --run-dir "$RUN" --freeze-sha256 "$FREEZE_SHA" \
  --release-root /work/dwong/s2_release_20261122/release_sweep2_traindev_v2 \
  --qwen4 /ceph/dwong/qwen4_20261206/preds/pred-qwen4-dev.jsonl \
  --kev4b /ceph/dwong/qwen4_20261206/scoring-inputs/pred-kev-4b-dev.jsonl \
  --out <private-score.json> --public-out <aggregate-score.json>
```

## 8. Offline cost estimate

The author-selected China-site configuration uses the public StepFun `step-5` list prices of CNY 7.00 per million cache-miss input tokens, CNY 0.70 per million cache-hit input tokens and CNY 20.00 per million output tokens; output includes reasoning. See the official [Step 5 model page](https://platform.stepfun.com/docs/zh/guides/models/step-5), [Chat Completions reference](https://platform.stepfun.com/docs/zh/api-reference/chat/chat-completion-create) and [pricing table](https://platform.stepfun.com/docs/zh/guides/pricing/details).

With 181 dev rows and up to two transport attempts for both the synthetic smoke and every row, the conservative reservation is 364 requests, at most 902,576 prompt tokens and 372,736 completion tokens: **CNY 13.772752**, or **CNY 16.53** with 20% headroom. This is deliberately above the historical Qwen4 prompt-token proxy and treats every input token as a cache miss. It is below the author's CNY 30.00 cap. The final estimate receipt is `/ceph/dwong/qwen4_20261206/step5-cost-estimate-cn-20261209.json`, SHA-256 `7e20dcd22ad6f37fdc90223f3e7ccc1cd50e0de59a9a32ecf5b503b4b7bb61be`. Actual cost cannot be known before the smoke usage receipt. No paid request was sent for this estimate.

## 9. Completion and stop boundaries

After the paid smoke, the operator records whether the service's `completion_tokens` includes reasoning tokens and whether the account dashboard usage equals the smoke receipt; that check is part of the smoke record and precedes dev collection. The receipt already reads the top-level `cached_tokens`/`prompt_cache_hit_tokens` fields; a nested `prompt_tokens_details.cached_tokens` is ignored, which over-charges rather than under-charges. Repeated smokes use `--prior-smoke` receipts so their spend is charged against the same cap before a new request.

This round ends after the blinded development readout. Training-set soft-label distillation, a Paper C fork and a formal gate are separate projects. A STOP is reported without relaxing the protocol. Code changes after this preparation but before collection require a new reviewed commit and updated hashes; prediction-protocol changes after dev scoring are forbidden.
