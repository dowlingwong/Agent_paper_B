# Step5 blinded development test — independent tier-E review (Claude)

**Reviewed:** `exp/step5-dev-blind-20261209` @ `6c24484fe23aa8a95eb2a66c0a9290cf9d5076e5`
(commits `37a93a93`..`6c24484f`). The commits add four new files and change no existing file:
`r1/c3/train/step5_dev_blind.py`, `r1/tests/test_step5_dev_blind.py`,
`docs/r1/proposals/STEP5_DEV_BLIND_PROTOCOL_20261209.md` and
`docs/r1/reports/step5_dev_blind_20261209/OFFLINE_PREPARATION.md`.
**Frozen references:** `QWEN4_KEV_EXP1_PROTOCOL_20261206.md`, `qwen4_kev_exp1_20261206/REPORT.md`,
`qwen4_kev_scoring_20261206/REPORT.md`, `kev_decision_value_20261207/REPORT.md`,
`reviews/QWEN4_KEV_EXP1_EXP2_RUN_REVIEW_20261206.md`.
**Scope and method:** I reviewed committed bytes only, in a fresh scratch clone. I read the producer, freeze
and scorer end to end, including every production line the tests do not execute. I ran the focused suite,
then the Step5 suite again with sockets disabled. I also ran eight throwaway reviewer probes against the real
`post_chat`, `infer`, `freeze` and `public_summary` code. The probes are not committed. I opened no sealed
payload, target, label or credential, and called no external API.

## Summary

The blinding design is sound. The producer reads only manifest-bound inputs. `freeze` seals predictions,
failures, attempts and the run record. `score` checks the accepted `FREEZE.json` digest and every bound byte
before it opens a target file. Labels come only from the receipted Sweep 2 train/dev partition, and the receipt
must show `evaluation_rows == 0`. The model sees the same prompt as in Exp 1, produced by the unmodified
`qwen4_pilot.teacher_messages`. The output contract matches Exp 1: ±0.001 at parse, a single
renormalization, then 1e-6 at interchange. The API key is read only from the environment and never reaches disk.

One failure path contradicts the protocol, and a test pins the wrong behaviour. Under the protocol, a
non-retryable HTTP 4xx must stop collection with no freeze. The code instead records it as a terminal
`request_failed` row, moves on to the next row, and `freeze` accepts the run. This is BLOCKING for paid
collection. Three MAJOR issues follow:

- A billed response can go unrecorded in the ledger.
- The public allowlist leaks exact per-case values whenever a cell holds one row.
- The protocol does not acknowledge the known Exp 1 coverage artefact from the ±0.001 tolerance.

## (1) Blinding and freeze — PASS

- `infer`/`smoke`/`freeze`/`audit`/`estimate` call `load_roster` only. It reads `manifest.json`
  (hash-pinned), `train.inputs.jsonl` and `dev.inputs.jsonl`, both bound by manifest hash and by the constants
  `TRAIN_INPUT_SHA`/`DEV_INPUT_SHA`. It checks the 181-ID set digest and the four prompt fields. Target files
  are tested only with `exists()`.
- `freeze` requires one terminal row per planned ID. It checks the retry policy against the attempt ledger,
  the served model on every completed attempt, the smoke receipt bytes and cost, and the cap. It writes
  `FREEZE.json` with `open("xb")`. It also verifies `RUN.json`'s `code` against the current `code_hashes()`.
- `score` follows the order its comment promises: freeze digest equals the CLI digest; then RUN, predictions,
  failures and attempts bytes match the freeze; then Qwen4 and Kev-4B prediction bytes match frozen constants;
  then the Qwen4 124-ID and Kev 181-ID contracts hold. Only after all that does it read
  `train.targets.jsonl`/`dev.targets.jsonl` (manifest-hash bound) and call
  `arms_freeze.load_traindev(root, "sweep2", SWEEP2_RECEIPT)`. That loader refuses a receipt without
  `stage == "traindev"` and `evaluation_rows == 0`. `test_score_preflights_baseline_prediction_hash_before_target_read`
  and the wrong-digest branch of the infer test exercise this ordering.
- `_safe_path` refuses `test`/`eval`/`audit`/`label_block.` components, symlinks and evidence roots. The run
  directory name must therefore avoid those components (see the commands below).

## (2) API path — key handling PASS; failure policy and accounting have findings

- **Key.** `post_chat` reads `STEP_API_KEY` from `os.environ` only and sends it only in the `Authorization`
  header. Both exception paths use `raise ... from None` and carry only the status or exception class name.
  Receipts, ledgers and stdout never contain headers, raw content or reasoning content. A probe ran the real
  `post_chat` against a fake opener with a sentinel key through a full `smoke`. The sentinel was absent from the
  receipt and the request body.
- **Payload.** The body keys are exactly `model, messages, temperature, top_p, max_tokens, reasoning_effort,
  stream`, and `messages` equals `teacher_messages(prompt)`. No label, target, ID or train row is sent; the
  probe confirmed the body equality. Redirects are refused (`NoRedirect`), and the endpoint must be
  HTTPS `/v1` with no userinfo or query.
- **Cap.** `Budget.check` runs before every smoke and dev attempt, including retries. It reserves the UTF-8
  byte count plus 128 prompt tokens and the full `max_tokens`, priced at the cache-miss rate. It fails closed
  (`RUN_STOPPED.json`, `SystemExit`). Freeze recomputes spend from the ledger and refuses any total above the cap.
- **Conservative accounting.** Transport failures and missing usage are charged at the full reservation and
  marked `cost_is_estimate`. This holds as declared, except for the gap in M1.
- **Failure policy.** See B1 and M1.

## (3) Prompt and format parity with Exp 1 — PASS as declared; see M3

- The prompt is byte-identical to the Exp 1 teacher prompt: the same `TEACHER_SYSTEM`, the same projection and
  the same 12-option order. `test_prompt_serialization_is_the_original_teacher_projection` pins this, and the
  serialized-message digest `f8958d67…` is bound into `RUN`, `FREEZE` and `infer --prompt-sha256`.
- Parsing goes through the accepted `pilot.parse_teacher`. The array must be bare, with 12 values, each `int`
  or `float` (not bool), finite and in [0,1], summing to within 1e-3 of 1. It is renormalized once and stored.
  `predictions()` then re-checks the sum at 1e-6. This matches Exp 1 §"interchange" exactly.
- These deviations from the Exp 1 driver are declared in the protocol:
  - reasoning is on (`reasoning_effort=low`) and permitted, but not stored;
  - no seed is sent;
  - the token cap is 1024 rather than 256;
  - `finish_reason` other than `stop`/`length` counts as `invalid_output`, where the Exp 1 driver accepted it;
  - up to two transport attempts are allowed, where Exp 1 allowed one.

## (4) Public-summary allowlist — structurally an allowlist; small-cell leak (M2)

`public_summary` copies explicit keys only. No proposal IDs, start IDs, prompts, vectors, `gain_z`,
`rows_private` or largest-case rows appear in it. However, `totals_by_direction`, the `by_task` RPS and the
decision means are copied without any minimum cell size. See M2.

## (5) Tests and suite comparison

- `PYTHONPATH=<clone> python3.11 -m pytest -q r1/tests/test_step5_dev_blind.py r1/tests/test_qwen4_kev_infer.py
  r1/tests/test_qwen4_pilot.py r1/tests/test_kev_decision_value.py` gives **58 passed**. The same Step5 file
  with `socket.connect`, `create_connection` and `getaddrinfo` disabled gives **32 passed**, so no test touches
  the network.
- The tests are mostly meaningful. They check the Kev accounting formula over all 16 combinations, RPS and
  bootstrap equality against `qwen4_pilot.score`, denominators, zero coverage, resume and freeze bindings, and
  the pre-label preflight. Two weaknesses:
  - The `"Authorization" not in encoded` assertion in the smoke test is vacuous, because `post_chat` is mocked
    and the key is never used.
  - `test_nonretryable_http_failure_is_terminal_and_can_freeze` asserts the behaviour that contradicts the
    protocol (B1).
- The full-suite base comparison is recorded, with zero branch-only failure or error IDs. The branch changes no
  existing file, and nothing outside the new test imports `step5_dev_blind`. The comparison therefore remains
  informative for the rest of the repository, even though it ran before `150bf476`. See m2 for the
  unexplained skip delta.

## (6) Production lines not executed by tests — read end to end

- **The real `post_chat` success path.** Probed: body, URL and timeout are correct, and the key is not written.
- **Real `HTTPError` headers.** The `Retry-After` parse handles a non-numeric value as 0. It is capped at 30 s
  and floored at 0.
- **Resume with recovery.** `last_attempt` recovery is correct for valid, format, truncated and exhausted or
  non-retryable `request_failed` rows. A completed attempt with a different model blocks resume permanently.
  That is correct fail-closed behaviour, though no `RUN_STOPPED` record is written.
- **Cap.** The worst-case overrun after a correct reservation is bounded by one request's excess over its
  reservation. That happens only if the provider bills more than 1024 completion tokens, and freeze then
  refuses the run.
- **Gaps found:** B1 and M1 below.

## Findings

### BLOCKING

**B1 — Non-retryable HTTP 4xx neither stops collection nor blocks freeze. This contradicts protocol §4, and a test
pins the contradiction.**
Protocol §4 says: "Other HTTP 4xx, including auth/model errors | stop collection; no freeze". In `infer`, a
`TransportFailure` with `retryable=False` appends `{"invalid": "request_failed"}`, marks the row terminal and
continues to the next row. `freeze` accepts `request_failed` when `ledger[-1].get("retryable") is False`.
`test_nonretryable_http_failure_is_terminal_and_can_freeze` asserts exactly this.

A reviewer probe confirmed the behaviour. Row 1 was valid, and every later request returned 401. `infer`
finished with `ready_for_freeze: true`, `freeze` succeeded with `failures={"request_failed": 1}`, and the 401
row was charged at the full reservation.

On a paid account this path is realistic: insufficient balance, a revoked or rotated key, a rate-plan or
region 4xx, or a request-size 400. Any of these would silently turn the rest of the roster into
`request_failed` coverage loss. The result would still freeze, and the protocol then forbids re-running rows.

*Fix:*
1. When `status is not None and not retryable`, append the attempt record, write
   `RUN_STOPPED.json{"reason": "nonretryable_http", "http_status": …}`, and raise `SystemExit` without a
   terminal prediction row.
2. In resume recovery, refuse rather than reconstruct a terminal row from such an attempt.
3. In `freeze`, refuse if `RUN_STOPPED.json` exists or any attempt has an HTTP 4xx other than 408 or 429.
4. Keep `request_failed` only for exhausted retryable transport failures, as the protocol table states.
5. Flip the test.

`smoke` already fails closed on a 4xx.

### MAJOR

**M1 — A billed request can be sent without any ledger record. Resume then re-sends it, and its cost is not
counted.**
The attempt is written to `attempts.jsonl` only after `post_chat` returns or raises `TransportFailure`. Anything
else that escapes between send and append loses a request that may have been billed:

- `post_chat` catches `URLError/TimeoutError/OSError/JSONDecodeError`. It does not catch
  `http.client.IncompleteRead`/`HTTPException` from `response.read()`, nor `UnicodeDecodeError` from
  `json.loads` on bytes that are not valid UTF-8.
- `usage_from_reply` raises `ValueError` on a float or otherwise malformed token count.
- `interpret_reply`/`usage_from_reply` raise `AttributeError` on a 200 body that is not an object (a list or a
  string), on a `message` that is a string, or on a `usage` that is a list.
- SIGKILL, host loss or Ctrl-C can arrive while a request is in flight.

Probes confirmed that `IncompleteRead` and all four malformed-200 shapes crash `infer` with an empty ledger.
On resume, `attempt_counts` omits the lost request, so it is sent again. Spend is then under-counted, and the
real number of requests can exceed the two-attempt cap. That undercuts the "resumable without double
charging", "conservative accounting" and "attempts ≤ 2" claims. The dollar exposure is small at this budget,
but the receipts would misstate requests and cost.

*Fix:*
1. Before `post_chat`, append and fsync an intent record: `{"proposal_id", "attempt", "request_sent": true,
   "outcome": "pending", "usage": <reservation, cost_is_estimate: true>}`.
2. Replace it logically with the outcome record.
3. On resume, treat a dangling `pending` as a retryable `request_failed` charged at the reservation.
4. Wrap the body of `post_chat` and the reply interpretation so that any exception after the send becomes a
   `TransportFailure` (for an envelope problem) or `invalid_output` (for a malformed 200 body), instead of
   propagating.

**M2 — The public summary leaks exact per-case values from cells with one row. This contradicts protocol §6.**
§6 promises "no … exact per-case utility … not values from which the case can be reconstructed."
`public_summary` copies `decisions.totals_by_direction` verbatim. The copied fields are `rows`, `net_runs`,
`retained_gain`, `net_utility` and `candidate_gain`, the last being a sum of label-derived
`delta_label / sigma_node`. It also copies the `by_task` RPS and decision means, including tasks with
`rows == 1`. When a direction group or task cell has one row, its totals are that row's exact values.

A probe with a single Step5-valid row published the label-derived gain to six decimals. The output was
`right_only_runs: {"rows": 1, "candidate_gain": 0.367595, "net_utility": -0.267595, …}` and
`by_task.digits_mlp: {"rows": 1, "estimate": [0.45, 0.0, 0.45]}`. `case_sensitivity` then labels that row's
task and direction.

Single-row groups are not hypothetical: the accepted Kev-4B decision record has a 1-row "Kev-only run" group
(−7.691480). The test checks key names only.

*Fix:* choose one of the following before collection.
- (a) Suppress the sums for any direction group, task cell or comparison cell with `rows < k`, publishing only
  the counts and a coarse bin. A suitable k is 5, and the threshold should be stated in the protocol.
- (b) Amend §6 to the weaker, Kev-precedent standard and state that small-cell totals are public.

Either way, add a test with a 1-row group.

**M3 — The protocol keeps the ±0.001 tolerance and a single synthetic smoke without acknowledging the Exp 1
coverage artefact. It also has no validity or truncation check on realistic prompts.**
The accepted Exp 1/Exp 2 run review (P1, §3) attributes the roughly 30% Qwen4 `invalid_output` loss to the
±0.001 tolerance combined with two-decimal output. That loss was task-dependent (18–56%) and selected the
124-row subset. It also notes that a single synthetic smoke measures possibility, not validity rate.

The Step5 protocol reuses the same tolerance and prompt for parity. Parity is a defensible choice, and the
code implements it exactly as declared. But the protocol never mentions this known risk. Its smoke prompt is
synthetic: the question text differs from the real teacher prompt, and its answer only needs to be valid
once. Step5 also adds a new risk: reasoning has to fit inside a 1024-token cap that includes it, which raises
the chance of a `truncated` row. Because no row may be re-run and nothing may change after dev scoring, a
predictable selective coverage loss would be locked in at the cost of the paid run.

*Fix (documentation-level, before the paid run):* state explicitly that parity is retained knowingly, and
pre-declare how a high invalid or truncated rate will be read. For example: a full-181 contrast is reported
as "teacher-selected" when Step5 coverage is below X%. Optionally, allow a label-free validity smoke on a
small fixed set of **train inputs**. Inputs carry no labels, but this would amend the "no train row is sent"
rule, so it is the author's call. With that in place, the 0.001/1024 settings would be fixed knowingly
before dev collection.

### MINOR

- **m1 — The smoke cap is per invocation, and smoke accounting relies on the operator.** Each `smoke` run
  starts `Budget(config)` at 0. Repeated smokes are capped individually, not cumulatively, before a request.
  `infer` counts only the receipts passed via `--smoke`, so an omitted failed smoke receipt is never charged.
  Fix: give `smoke` a `--prior-smoke` list, or a run-local smoke ledger that `infer` requires in full.
- **m2 — The suite comparison predates the final code commit, and its skip delta is unexplained.** The
  full-suite comparison ran before `150bf476`. Its totals show branch 184 skips against base 175, a difference
  of 9. The branch changes no existing file and the Step5 tests have no skips, so the delta must be
  environmental. That weakens the like-for-like claim. Record the skip-ID difference, or re-run both sides at
  the final SHA in one environment.
- **m3 — `score` does not bind the scorer code to the freeze.** `score` records `code_hashes()` but does not
  compare them with `freeze["code"]`. Refusing on a mismatch, or reporting it prominently, would make
  post-freeze changes to scorer code visible.
- **m4 — No automated regression check for the Kev reference.** The reference contrast
  `reference_kev-4b_vs_train_mean` is not checked against the accepted records: RPS +0.002732 pooled, and the
  decision-value totals. Assert this in `score`, or make it a required line in the readout.
- **m5 — Token reporting is unverified, and the cache field is limited.** The cost is correct only if
  StepFun's `completion_tokens` includes reasoning tokens. Verify this against the account dashboard after
  the smoke. The code reads cached tokens only from top-level `prompt_cache_hit_tokens`/`cached_tokens`, so a
  nested `prompt_tokens_details.cached_tokens` is ignored. That error is conservative.

### NIT

- `timeout_seconds` is urllib's per-socket-operation timeout, not a total timeout for the request. A slowly
  dripping response can exceed 120 s.
- A retryable failure without `Retry-After` is retried immediately, with no backoff.
- A model-ID mismatch raises `ValueError` without writing `RUN_STOPPED.json`. Resume still refuses, so this
  only affects the stop record.

## Run commands once the author's parameters are known

These apply only **after B1 is fixed and re-reviewed**, with M1–M3 resolved or explicitly accepted by the
author. Replace `<…>` with the author's values. The run directory must not contain path components named
`test*`, `eval*`, `audit*` or `label_block.*`.

`config.json` (key set fixed by `CONFIG_KEYS`; the decoding values are frozen):

```json
{"endpoint": "<https://…/v1>", "requested_model": "<exact model id>", "reasoning_effort": "low",
 "max_tokens": 1024, "temperature": 0.0, "top_p": 1.0, "timeout_seconds": 120,
 "max_transport_attempts": 2, "currency": "<USD|CNY>", "max_cost": <cap>,
 "input_price_per_million": <miss rate>, "cached_input_price_per_million": <hit rate>,
 "output_price_per_million": <output rate incl. reasoning>}
```

```sh
# On the run host, with STEP_API_KEY exported by the author (never echoed).
export PYTHONPATH=<reviewed checkout at the fixed SHA>
PY=python3
ROSTER=/ceph/dwong/qwen4_20261206/roster-decision-20261207
CONFIG=<path>/step5-config.json
RUN=/ceph/dwong/qwen4_20261206/step5-dev-run-20261209   # must not exist yet
$PY -m r1.c3.train.step5_dev_blind audit    --roster "$ROSTER" --out <fresh>/step5-audit.json
$PY -m r1.c3.train.step5_dev_blind estimate --roster "$ROSTER" --config "$CONFIG" --out <fresh>/step5-estimate.json
# The cap must be at least the estimate's worst_case.cost (provisional USD 1.91; 2.30 with headroom).
$PY -m r1.c3.train.step5_dev_blind smoke --config "$CONFIG" --out <fresh>/step5-smoke-1.json --allow-paid
$PY -m r1.c3.train.step5_dev_blind infer --roster "$ROSTER" --config "$CONFIG" \
  --prompt-sha256 f8958d67224e4523ec232cb43e941e35484a03cb079579c3bda9398dacb21515 \
  --smoke <fresh>/step5-smoke-1.json [--smoke <every other smoke receipt, including failed ones>] \
  --run-dir "$RUN" --allow-paid          # re-run the identical command to resume
$PY -m r1.c3.train.step5_dev_blind freeze --roster "$ROSTER" --run-dir "$RUN"
sha256sum "$RUN/FREEZE.json"             # hand to the independent acceptor; score uses the accepted value
$PY -m r1.c3.train.step5_dev_blind score --roster "$ROSTER" --run-dir "$RUN" \
  --freeze-sha256 <accepted FREEZE sha> \
  --release-root /work/dwong/s2_release_20261122/release_sweep2_traindev_v2 \
  --qwen4 /ceph/dwong/qwen4_20261206/preds/pred-qwen4-dev.jsonl \
  --kev4b /ceph/dwong/qwen4_20261206/scoring-inputs/pred-kev-4b-dev.jsonl \
  --out <fresh>/step5-score-private.json --public-out <fresh>/step5-score-public.json
```

FINAL VERDICT: CHANGES REQUIRED — 1 BLOCKING (B1), 3 MAJOR (M1–M3); do not start paid smoke/infer at this commit; blinding/freeze/label-scope and key handling pass @ 6c24484fe23aa8a95eb2a66c0a9290cf9d5076e5
