# Step5 blinded development test — second recheck: R1 complementary suppression (Claude)

**Rechecked:** `compute-20261209-01-step5-r1` @ `65e36c559db3a68a85e445103a611eb444b5f51e`
(one commit on top of `6252e706`: "Add complementary small-cell suppression and smoke crash accounting").
**Against:** `docs/r1/reviews/STEP5_DEV_BLIND_CLAUDE_RECHECK_20261209.md` (`review-20261209-step5-recheck-claude`
@ `f0674c9e`), open items R1 (MAJOR), m-new-1, m-new-2 and N1–N3.
**Method:**
- Committed bytes only, in a fresh scratch clone.
- I read the full diff `6252e706..65e36c55`, which touches `step5_dev_blind.py`, the Step5 tests and protocol §6.
- I re-ran the p5b and p5c probes, built joint attacks that combine several published partitions, and ran
  smoke-crash and 3xx probes. The probes are throwaway and not committed.
- I ran the focused suite and the full `r1/tests` suite at `65e36c55`.
- I opened no sealed payload, target, label or credential, and called no external API.

## Verdict in brief

Complementary suppression is now applied **within** each partition: the task cells against the pooled and
equal-task values, and the direction groups against the pooled decision value. That closes the two probes as
written. It does not close R1, because the decision values form **two partitions of the same rows**: the
seven task cells and the five direction groups. Either partition, when fully published, gives the
comparison's total. That total then defeats the suppression in the other partition. I recovered a hidden
one-row cell exactly in both of my original configurations.

The smoke and 3xx fixes are correct. The preparation-record NITs are not addressed. Compute's own full-suite
run has not been committed; my run at `65e36c55` is below.

## R1 — complementary suppression: STILL OPEN (MAJOR)

**What the code now does.** `_public_comparison` sets `hide_task_aggregates` when the hidden RPS task cells
or the hidden decision task cells hold 1–4 rows. It then suppresses both pooled values and both equal-task
values. It sets `hide_decision_aggregate` for the same reason or when the hidden direction groups hold 1–4
rows, and then suppresses the decision pooled value only. The decision task cells and the direction totals
are never suppressed as a complement.

**Re-run of the original probes.**
- **p5b** (Step5 differs from train-mean on one row only): the decision pooled value is now suppressed.
- **p5c** (one task with a single paired row): the RPS and decision pooled and equal-task values are now
  suppressed.

**Joint attacks: exact recovery still possible.**

| Probe | Hidden cell | What is still published | Recovery | Result |
|---|---|---|---|---|
| p5b-joint | direction `right_only_runs`, 1 row | all 7 decision task cells, each ≥5 rows; the 180-row `agree` group (net utility 0); and the decision equal-task value, which is not suppressed in this case | Σ (task estimate × rows) gives the comparison total; subtracting the published direction groups gives the hidden direction | −0.267595, equal to the private value to 1e-9 |
| p5c-joint | the 1-row `digits_mlp` decision task cell | all direction groups; here the one non-empty group (155 rows) holds every row | direction total minus the six published task cells gives the hidden task | −0.267595, private value to 1.4e-13 |

The RPS side of p5c is protected, because RPS has no second partition. Only the decision side is defeated.

**Why the claim fails.** Protocol §6 now says that complementary suppression means "the hidden remainder
cannot be differenced out". That holds within a single partition only. The directions and the task cells
are two complete partitions of the same paired rows, so each one publishes the total that the other one hid.

**Fix, before `infer`** (the scorer code is still hash-bound from the run onward):
- Decide decision suppression at the level of the whole comparison. Set
  `hide_decision = _needs_complement(decision_tasks) or _needs_complement(directions)`.
- When `hide_decision` is set, suppress the decision pooled value, the decision equal-task value, **every**
  decision task cell, and the `net_runs`/`retained_gain`/`net_utility` fields of **every** direction group.
  Keep the row counts. `candidate_gain` has no other total within the comparison and may stay.
- Coarser alternatives are also acceptable: suppress all decision values for that comparison, or suppress
  enough cells in the second partition that its own hidden remainder is at least 5 rows. Iterate the latter
  until no partition is in the 1–4-row state.
- Keep the RPS rule as it is.
- Add p5b-joint and p5c-joint as tests. The current
  `test_public_summary_complementary_suppression_blocks_direction_subtraction_p5b` checks only that the
  pooled value is suppressed. It would also pass with every task cell published, so it misses p5b-joint.

**Cross-comparison channel: MINOR, acknowledged in the protocol, but the wording understates it.** The new
§6 paragraph "Nested comparisons" acknowledges differencing between comparisons whose "valid sets differ by
fewer than 5 rows". The channel actually works **per task cell**, not per whole set:
- Probe p7b: Step5 is valid on 180 rows, missing one `digits_mlp` row. The reference Kev-4B − train-mean
  `digits_mlp` cell (27 rows) minus the Step5 − train-mean `digits_mlp` cell (26 rows), in the train-mean RPS
  column, gives that one row's exact train-mean RPS: 0.45, which is the true value.
- The same works whenever any task loses 1–4 Step5 rows, even if the whole sets differ by many more rows.
  That is plausible in practice. Qwen4 lost 6–13 rows per task, but a model that formats more reliably could
lose only a few.

Because the protocol forbids forming readouts by differencing, I accept this as an acknowledged residual.
The sentence should say "two valid sets **whose per-task cells** differ by fewer than 5 rows". The §6 lead
sentence "they never expose a value that a single case could determine" should also be qualified by this
paragraph.

## m-new-1 — smoke crash accounting: FIXED (one operator note)

`smoke` now behaves as follows:
- It fsyncs `<out>.pending.json` before each send.
- It wraps reply and usage parsing, so a malformed 200 body becomes a charged, retryable `MalformedUsage`
  transport failure.
- It clears the marker after each recorded attempt.
- At start-up it charges a leftover marker as `PendingAttemptLost` and counts it against the two-attempt cap.

Probes:
- **p6, reply `[]`:** a receipt is written with two `MalformedUsage` attempts and a positive cost, and no
  marker is left.
- **p6b, killed mid-request, then re-run with the same `--out`:** the receipt shows
  `[PendingAttemptLost, valid]` with one new send.

*Operator note (MINOR):* the marker is keyed by the `--out` path. A re-run with a **different** `--out`
leaves the old marker orphaned and uncharged; probe p6b confirmed this. The protocol should state "after a
crashed smoke, re-run with the same `--out`". Alternatively, `smoke` could refuse when any
`*.pending.json` with the same config hash exists in the output directory.

## m-new-2 — refused 3xx: FIXED

`freeze` now refuses any ledger row with `retryable is False`, in addition to the 4xx rule. Probe p8: after a
301 stop, I deleted the stop file and hand-completed the ledger so that only the ledger rule could catch it.
`freeze` refused with "non-retryable transport failure". `test_freeze_refuses_a_stale_nonretryable_3xx_attempt`
covers the same case.

## Preparation-record NITs (N1–N3): NOT ADDRESSED

`OFFLINE_PREPARATION.md` is unchanged since `6252e706`:
- It still gives inconsistent focused counts: "40 offline tests", "authoritative 62-pass" and "64 passed (38)".
  At `65e36c55` the true counts are **45** Step5 tests and **71** focused tests.
- It still cites only the pre-fix full suite.
- It still says "final review reported no remaining blocking issue".

These should be corrected when R1 is fixed.

## Tests and full suite at `65e36c55`

- Focused suite (`test_step5_dev_blind.py`, `test_qwen4_kev_infer.py`, `test_qwen4_pilot.py`,
  `test_kev_decision_value.py`): **71 passed**.
- Compute's full-suite run has **not landed**. No commit after `65e36c55` exists on any branch, and the
  preparation record does not report it.
- My run used the same environment and command as the first recheck: harness `a3fedbbd`, the four torch-only
  modules ignored. Its result is compared with that recheck's base run at `04de8763`:

| commit | failed | passed | skipped | errors |
|---|---:|---:|---:|---:|
| `65e36c55` | 145 | 5,023 | 166 | 25 |
| base `04de8763` (first-recheck run) | 146 | 4,977 | 166 | 25 |

- **No failure or error ID occurs only on the branch.**
- One ID fails only on the base: `test_t1_tasl_g1b.py::test_seal_assemble_summarise`. It is the same unrelated
  test as in the first recheck.
- The skip lists are identical.
- The pass delta is +46: the 45 Step5 tests plus that one base-only failure.

## Remaining items

- **MAJOR — R1 (joint partitions).** Fix as above, before `infer`.
- **MINOR — cross-comparison wording.** Say "per-task cells" in §6 "Nested comparisons", and qualify the
  lead sentence.
- **MINOR — smoke marker keyed by `--out`.** Add the operator instruction, or refuse on an orphaned marker.
- **NIT — preparation record.** Correct the counts, the full-suite citation and the review-status line.

## Run commands (gated)

These apply only after all of the following:
1. R1 is fixed at a new commit and that commit is re-reviewed.
2. The config hash is re-checked.
3. `STEP_API_KEY` is present in the `deepthought` process.

The author's recorded choices are `https://api.stepfun.com/v1` (China), `step-5`, a CNY 30.00 cap and config
SHA `f62c8fb1…`. `<REVIEWED_SHA>` below is that future re-reviewed commit. **It is not `65e36c55`**, because
the scorer code is hash-bound at `infer`. The run directory must be new and must avoid path components named
`test*`, `eval*`, `audit*` or `label_block.*`.

```sh
git -C <checkout> checkout --detach <REVIEWED_SHA>
export PYTHONPATH=<checkout>
ROSTER=/ceph/dwong/qwen4_20261206/roster-decision-20261207
CONFIG=/ceph/dwong/qwen4_20261206/step5-config-cn-20261209.json
RUN=/ceph/dwong/qwen4_20261206/step5-dev-run-20261209
sha256sum "$CONFIG"   # = f62c8fb1661a540ba1605921e1a462d6bb461c0791b21221bf39626d98d1ecbf
python3 -c 'import os; print(bool(os.environ.get("STEP_API_KEY")))'   # True; never echo the key
python3 -m r1.c3.train.step5_dev_blind audit    --roster "$ROSTER" --out <fresh>/step5-audit.json
python3 -m r1.c3.train.step5_dev_blind estimate --roster "$ROSTER" --config "$CONFIG" --out <fresh>/step5-estimate.json
python3 -m r1.c3.train.step5_dev_blind smoke --config "$CONFIG" --out <fresh>/step5-smoke-1.json --allow-paid
#  after a crashed smoke: re-run with the SAME --out (charges the pending marker)
#  after a failed smoke receipt: smoke ... --out <fresh>/step5-smoke-2.json --prior-smoke <fresh>/step5-smoke-1.json --allow-paid
#  then record the §9 dashboard check
python3 -m r1.c3.train.step5_dev_blind infer --roster "$ROSTER" --config "$CONFIG" \
  --prompt-sha256 f8958d67224e4523ec232cb43e941e35484a03cb079579c3bda9398dacb21515 \
  --smoke <fresh>/step5-smoke-1.json [--smoke <every later smoke receipt>] \
  --run-dir "$RUN" --allow-paid        # same command resumes; RUN_STOPPED.json = stop
python3 -m r1.c3.train.step5_dev_blind freeze --roster "$ROSTER" --run-dir "$RUN"
sha256sum "$RUN/FREEZE.json"           # to the independent acceptor
python3 -m r1.c3.train.step5_dev_blind score --roster "$ROSTER" --run-dir "$RUN" \
  --freeze-sha256 <accepted FREEZE sha> \
  --release-root /work/dwong/s2_release_20261122/release_sweep2_traindev_v2 \
  --qwen4 /ceph/dwong/qwen4_20261206/preds/pred-qwen4-dev.jsonl \
  --kev4b /ceph/dwong/qwen4_20261206/scoring-inputs/pred-kev-4b-dev.jsonl \
  --out <fresh>/step5-score-private.json --public-out <fresh>/step5-score-public.json   # quote reference_check.ok
```

FINAL VERDICT: CHANGES REQUIRED (narrow) — m-new-1 and m-new-2 fixed; no BLOCKING; R1 still open as MAJOR: decision task cells and direction groups are two partitions of the same rows, so either fully published partition supplies the total that defeats suppression in the other (p5b-joint and p5c-joint recover a hidden 1-row cell exactly); fix with comparison-level decision suppression before infer @ 65e36c559db3a68a85e445103a611eb444b5f51e
