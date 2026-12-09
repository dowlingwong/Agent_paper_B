# Step5 blinded development test — recheck of review fixes (Claude)

**Rechecked:** `compute-20261209-01-step5-fixes` @ `6252e7069d5613ef05cb17b1a02e26ed2dfa524d`. This branch sits on
task-branch head `5c62ca5fa6f8682363c9e2a38d0c733cbb75932a`. Between them the task branch added the China
endpoint/CNY binding, local-loopback transport tests and the synthetic freeze-to-score test.
**Against:** my review `docs/r1/reviews/STEP5_DEV_BLIND_CLAUDE_REVIEW_20261209.md`
(`review-20261209-step5-dev-blind-claude` @ `b85e5b94`, of `6c24484f`).
**Method:** committed bytes only, in a fresh scratch clone.
- I read the full code diff `6c24484f..6252e706` of `step5_dev_blind.py`, the new tests and the protocol and
  preparation-record changes.
- I re-ran my original probes against the fixed code, plus new probes for the recovery paths and the public
  rule. The probes are throwaway and not committed.
- I ran the full `r1/tests` suite at the final commit and at the base in one environment.
- I opened no sealed payload, target, label or credential, and called no external API. The loopback HTTP
  tests were run under a guard that refuses any non-loopback connection or DNS lookup.

## Verdict in brief

- **Fixed and verified:** B1, M1 and M3, plus m1, m3, m4 and m5.
- **Partly fixed:** M2. Direct one-row leaks are closed. Small-cell values can still be recovered exactly by
  subtracting the published cells from the published pooled value. The new protocol sentence says this cannot
  happen. Compute's own unit fixture has this shape.
- **m2:** closed by my same-environment full-suite comparison at the final commit (below).
- The scorer code is hash-bound to the run (m3). Any public-summary change after `infer` would therefore make
  `score` refuse. That is why M2 has to be settled **before** the paid run.

## Item-by-item

### B1 — non-retryable 4xx: FIXED

**Code.**
- In the request loop, a `TransportFailure` with `retryable is False` writes the attempt row and clears the
  pending marker. It then writes `RUN_STOPPED.json{"reason": "non_retryable_http_failure", http_status, …}`
  and raises `SystemExit`. No terminal prediction row is written.
- Resume recovery refuses in the same way when the last attempt is a non-retryable `request_failed`.
- `infer` refuses to resume when `RUN_STOPPED.json` exists.
- `freeze` refuses when `RUN_STOPPED.json` exists, when a pending marker exists, and when any ledger row
  carries an HTTP 4xx other than 408 or 429.
- The old test that pinned the wrong behaviour is replaced by `test_nonretryable_http_failure_stops_without_freeze`,
  `test_crash_recovery_refuses_nonretryable_failure_without_freeze` and
  `test_freeze_refuses_a_stale_nonretryable_http_4xx_attempt`.

**Probe p1 (401 after a valid row), re-run.**
- `infer` exits "non-retryable" after exactly two sends.
- `predictions.jsonl` holds only the valid row, and `RUN_STOPPED.http_status == 401`.
- A resume refuses without sending.
- `freeze` refuses.
- After `RUN_STOPPED.json` is deleted by hand, a resume stops again from the ledger, still without sending.

### M1 — billed request outside the ledger: FIXED for `infer`; smoke residual (m-new-1)

**Code.**
- Before each send, `attempt.pending.json` is written. The record holds the ID, the attempt number, the
  reservation and the token bounds. The file is fsynced, renamed into place and its directory fsynced.
- `recover_pending` runs on every resume before the ledger is read:
  - a stale marker whose final row is already durable is just removed;
  - a marker for exactly the next attempt is appended as a retryable `request_failed` with
    `error_class=PendingAttemptLost`, charged at the reservation;
  - anything else is refused.
- `post_chat` now also maps `UnicodeDecodeError` and `IncompleteRead` to a transport failure.
- Reply interpretation and usage parsing are wrapped, so a malformed 200 body or usage becomes a retryable
  `TransportFailure(200, "MalformedUsage")` charged at the reservation.

**Probes, re-run.**
- **p2, `IncompleteRead` on every request.** All four sends (two rows × two attempts) are in the ledger as
  `IncompleteRead`, all estimated, and no marker is left. Freeze succeeds with two exhausted `request_failed` rows.
- **p3, four malformed-200 shapes** (a list, a string, a `message` that is a string, a float token count).
  All four are recorded as `MalformedUsage` and count against the two-attempt cap. Nothing crashes, and freeze
  succeeds.
- **p4, process killed mid-request twice on one row.**
  - After the first kill, the marker exists and `freeze` refuses.
  - The first resume charges attempt 1 as `PendingAttemptLost` and sends attempt 2, which is killed again.
  - The second resume charges attempt 2, marks the row exhausted, and **does not send a third time**.
  - Freeze then shows `api_requests=3` and `cost_is_estimate=true`.
  - Both the cost cap and the two-attempt cap hold.

### M2 — public small-cell leak: PARTLY FIXED; still MAJOR (see R1 below)

**Code.** `MIN_CELL_ROWS = 5`. The following are replaced by `{rows, suppressed: true}` when a cell has fewer
than 5 rows:
- `_public_task`, the per-task RPS and decision estimates;
- `_public_estimate`, the pooled and equal-task values;
- `_public_directions`, the direction totals;
- `_public_case`, the largest-case label, suppressed when its direction cell is small.

Protocol §6 now has a "Public small-cell rule".

**Probe p5a (one valid Step5 row), re-run.** The direct leak is closed. That row's direction total, its task
cell and the pooled value for its comparison are all suppressed.

**New probes p5b/p5c: complementary disclosure.** Exact per-case values can still be recovered from the
published cells by subtraction:
- **p5b.** All 181 Step5 rows are valid, and Step5 differs from train-mean on only one row. The "agree" group
  (180 rows) is published with `net_utility = 0`, as an agreeing pair always has zero net utility. The 1-row
  group is suppressed, but the pooled decision estimate (181 rows) is published. The suppressed row's exact
  net utility is `pooled_net_utility × 181 − Σ published groups`; the probe recovered −0.267595, exactly the
  private value.
- **p5c.** Six tasks are fully paired and one task has a single paired row. The pooled RPS (163 rows) minus
  the six published task cells recovers that row's exact `[left_rps, right_rps, diff]`, to 1e-12.
- Compute's own `test_public_summary_suppresses_cells_below_five_rows` fixture has this shape. Task "one"
  (1 row) is suppressed, while "five" (5 rows) and the pooled value (6 rows) are published, so
  `6·pooled − 5·five` gives task "one" exactly.
- The new protocol sentence says suppressed cells "never expose a value that a single case could determine".
  The code does not meet that promise.

### M3 — the Exp 1 ±0.001 coverage artefact: FIXED (documentation)

Protocol §6 now contains a "Pre-declared coverage reading". It keeps the ±0.001 tolerance and the 1024-token
cap knowingly, cites Exp 1's roughly 30% invalid outputs, says low coverage is not by itself a failed run, and
reads coverage from the frozen counts, reasons and paired denominators without imputation or re-prompting.
That is what M3 asked for. No numeric coverage threshold was declared; a threshold was optional in my M3 fix.

### Minors

- **m1, cumulative smoke cap: FIXED, with one residual operator-dependent part.**
  - `smoke --prior-smoke` charges the prior receipts before the new request and records their hashes.
  - `_load_smoke` refuses unless every declared prior receipt is supplied to `infer`.
  - A smoke run without `--prior-smoke` still starts its own chain, so the operator must use the flag. The
    protocol says so.
- **m2, full suite on the final commit: CLOSED by this recheck.** See the suite section. The preparation
  record still cites only the pre-fix suite (N2 below).
- **m3, scorer code bound to the freeze: FIXED.** `score` refuses when `freeze["code"] != code_hashes()`.
  Combined with the existing RUN-to-freeze code check, `infer`, `freeze` and `score` must all run the same code.
- **m4, Kev reference check: FIXED as a reported check.** `score` writes and prints `reference_check`, which
  compares Kev-4B − train-mean pooled RPS with +0.002732 to within 1e-6. It does not refuse on mismatch, so
  the readout must quote `reference_check.ok`. Decision-value totals are not checked; that is acceptable.
- **m5, token reporting: FIXED (documentation).** §9 adds a post-smoke step: record whether
  `completion_tokens` includes reasoning, and check that dashboard usage equals the smoke receipt. The
  nested cache-field limitation is documented and over-charges.

## Full suite at the final commit (m2)

The suite was run in one environment for both commits:

```
AR_HARNESS_ROOT=<scratch autoresearch_harness @ a3fedbbd>
PYTHONPATH=<worktree>
python3.11 -B -m pytest -q -p no:cacheprovider -rfEs r1/tests \
  --ignore=r1/tests/test_trackp_cli.py \
  --ignore=r1/tests/test_trackp_trainer.py \
  --ignore=r1/tests/test_trackp_p4_runner.py \
  --ignore=r1/tests/test_trackp_sft_select_stop.py
```

The four ignored modules import torch, which this Mac does not have.

| commit | failed | passed | skipped | errors |
|---|---:|---:|---:|---:|
| final `6252e706` | 145 | 5,018 | 166 | 25 |
| base `04de8763` | 146 | 4,977 | 166 | 25 |

- **No failure or error ID occurs only on the branch.**
- One ID fails only on the base: `r1/tests/test_t1_tasl_g1b.py::test_seal_assemble_summarise`. It is
  unrelated, because the branch touches no existing file.
- The skip lists are **identical** (84 skip-reason lines). The +9 skip delta in the preparation run was
  therefore environmental.
- The pass delta is +41: the 40 new Step5 tests plus that one base-only failure, which passes on the branch.
- The repository-wide suite is still not clean on either side. The 145–146 failures and 25 errors are
  pre-existing.

Focused suite at `6252e706`: **66 passed** (Step5 40 plus Qwen4/Kev 26). The Step5 file alone, under the
loopback-only network guard, gives **40 passed**.

## Remaining items

### MAJOR

**R1 (M2 residual) — complementary disclosure defeats the small-cell rule.** The case is described under M2
above. *Fix, before `infer`* (the scorer code is hash-bound from the run onward), either of:
- **(a) Add complementary suppression within each partition.** The partitions are: the task cells versus the
  pooled value; the direction groups versus the pooled decision value; and the equal-task value versus the
  task cells. If the suppressed cells of a partition together hold fewer than 5 rows, suppress further cells,
  starting with the smallest published one, or suppress the pooled or equal-task value. Do this until the
  suppressed remainder holds at least 5 rows or is zero rows. Add tests for p5b and p5c.
- **(b) Weaken §6** to: "no single cell below 5 rows is published directly; values may still be derivable by
  differencing". This matches the accepted Kev-4B record's standard. The author has to accept that wording
  explicitly.

Comparisons over nested ID sets add a smaller cross-comparison differencing channel: a 181-row versus a
180-row valid set differ by one row. The protocol should acknowledge it whichever option is chosen.

### MINOR

- **m-new-1 — smoke has no pending marker.** `smoke` keeps its attempts in memory and writes the receipt only
  at the end. Its reply handling is not wrapped. Probe p6 showed that a malformed 200 body (`[]`) raises
  `AttributeError` with no receipt written, and a kill does the same. The exposure is at most two smoke
  requests, about CNY 0.06 at the configured rates (2 × CNY 0.0295 reservation), and it is not charged against the cap. Fix: reuse
  the `infer` wrapping and write the receipt or a marker before each send.
- **m-new-2 — the 3xx stop is held only by the stop file.** A redirect is refused as a non-retryable
  `HTTPError` with a 3xx status, which triggers `RUN_STOPPED`. The freeze ledger check, however, covers only
  4xx. If the stop file is deleted by hand, a resume re-stops from the ledger (verified for 401, and the same
  path applies to 3xx), so no freeze is reachable through the code. Extend the freeze check to any
  `retryable is False` row for defence in depth.

### NIT

- **N1.** The preparation record states four different focused-suite counts: "40 offline tests", "66 passed",
  "authoritative 62-pass" and "64 passed (38 Step5)". At `6252e706` the true counts are 40 Step5 tests and
  66 focused tests.
- **N2.** The preparation record still cites only the pre-fix full suite. Cite the final-commit comparison.
- **N3.** The five-line summary says "independently reviewed with no remaining blocking finding". That
  reflects the earlier read-only review; cite this recheck instead.

## Run commands (gated)

The author choices recorded in protocol §1 are: host `deepthought`, `https://api.stepfun.com/v1` (China),
model `step-5`, a CNY 30.00 cap, and private config SHA-256 `f62c8fb1…`. The worst-case reservation is
CNY 13.77, below the cap.

These commands apply only after all of the following:
1. R1 is resolved by (a) or (b) and re-reviewed, since the scorer code is frozen at `infer`.
2. The config file's hash is re-checked against `f62c8fb1661a540ba1605921e1a462d6bb461c0791b21221bf39626d98d1ecbf`.
3. The author has injected `STEP_API_KEY` into the `deepthought` process, and a fresh presence check passes.

The run directory must be new and must avoid path components named `test*`, `eval*`, `audit*` or
`label_block.*`.

```sh
export PYTHONPATH=<reviewed checkout at the final fixed SHA>
ROSTER=/ceph/dwong/qwen4_20261206/roster-decision-20261207
CONFIG=/ceph/dwong/qwen4_20261206/step5-config-cn-20261209.json
RUN=/ceph/dwong/qwen4_20261206/step5-dev-run-20261209
sha256sum "$CONFIG"    # must equal f62c8fb1661a540ba1605921e1a462d6bb461c0791b21221bf39626d98d1ecbf
python3 -c 'import os; print(bool(os.environ.get("STEP_API_KEY")))'   # must print True; never echo the key
python3 -m r1.c3.train.step5_dev_blind audit    --roster "$ROSTER" --out <fresh>/step5-audit.json
python3 -m r1.c3.train.step5_dev_blind estimate --roster "$ROSTER" --config "$CONFIG" --out <fresh>/step5-estimate.json
python3 -m r1.c3.train.step5_dev_blind smoke --config "$CONFIG" --out <fresh>/step5-smoke-1.json --allow-paid
#   only if smoke 1 failed:
#   ... smoke --config "$CONFIG" --out <fresh>/step5-smoke-2.json --prior-smoke <fresh>/step5-smoke-1.json --allow-paid
#   then record the protocol §9 dashboard check: completion_tokens includes reasoning, dashboard equals receipt
python3 -m r1.c3.train.step5_dev_blind infer --roster "$ROSTER" --config "$CONFIG" \
  --prompt-sha256 f8958d67224e4523ec232cb43e941e35484a03cb079579c3bda9398dacb21515 \
  --smoke <fresh>/step5-smoke-1.json [--smoke <every later smoke receipt>] \
  --run-dir "$RUN" --allow-paid        # identical command resumes; RUN_STOPPED.json means stop, do not resume
python3 -m r1.c3.train.step5_dev_blind freeze --roster "$ROSTER" --run-dir "$RUN"
sha256sum "$RUN/FREEZE.json"           # to the independent acceptor
python3 -m r1.c3.train.step5_dev_blind score --roster "$ROSTER" --run-dir "$RUN" \
  --freeze-sha256 <accepted FREEZE sha> \
  --release-root /work/dwong/s2_release_20261122/release_sweep2_traindev_v2 \
  --qwen4 /ceph/dwong/qwen4_20261206/preds/pred-qwen4-dev.jsonl \
  --kev4b /ceph/dwong/qwen4_20261206/scoring-inputs/pred-kev-4b-dev.jsonl \
  --out <fresh>/step5-score-private.json --public-out <fresh>/step5-score-public.json
#   the readout must quote reference_check.ok
```

FINAL VERDICT: CHANGES REQUIRED (narrow) — B1, M1, M3, m1, m3, m4, m5 fixed and verified; no BLOCKING; 1 MAJOR open (R1: complementary small-cell disclosure contradicts the new §6 rule — fix by complementary suppression or explicit author-accepted weaker wording before infer, since scorer code is hash-bound to the run); do not start paid infer until R1 is settled @ 6252e7069d5613ef05cb17b1a02e26ed2dfa524d
