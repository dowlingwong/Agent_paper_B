# Step5 blinded development test — third recheck: joint decision suppression (Claude)

**Rechecked:** `compute-20261209-01-step5-r1` @ `5d7e7c107f1fe81c1a8e2927df9b5f38ccf1fa5e`. This was the latest
tip of that branch when fetched, and it equals the `5d7e7c10` named in the request. It is one commit on top
of `65e36c55`: "joint decision-partition suppression and orphaned smoke-marker guard".
**Against:** `docs/r1/reviews/STEP5_DEV_BLIND_CLAUDE_RECHECK2_20261209.md` (`review-20261209-step5-recheck2-claude`
@ `ec016c7e`), items R1 (joint partitions), smoke marker, §6 wording and preparation record.
**Method:**
- Committed bytes only, in a fresh scratch clone.
- I read the full diff `65e36c55..5d7e7c10`.
- I re-ran p5b, p5c, p5b-joint and p5c-joint, and built further attacks over every published field of the
  public summary. The probes are throwaway and not committed.
- I ran the new Step5 test file against the previous module to check that the new tests are meaningful.
- I ran the focused suite and my own full suite at `5d7e7c10`.
- I opened no sealed payload, target, label or credential, and called no external API.

## Verdict in brief

**Fixed within a comparison.** One `hide_decision` flag per comparison now suppresses all of the following
together: the decision pooled and equal-task values, every decision task cell, and every direction value
field. All four earlier probes are closed, and the orphaned-smoke-marker guard works.

**Not fixed across comparisons.** A further attack recovers a hidden one-row cell exactly. It does not use
nested sets or the disclosed per-task residual. It uses **additivity across the three full-roster decision
comparisons on the same row set**. Row by row, the net utility of Step5 against train mean equals Step5
against Kev-4B plus Kev-4B against train mean, because each arm's run/keep decision depends only on its own
forecast. When Step5 is valid on all 181 rows, the two published comparisons therefore rebuild the
suppressed one.

**R1 therefore remains MAJOR.** The fix is narrow: one decision-suppression flag per scope instead of per
comparison. The §6 lead sentence has not been qualified.

## R1 — re-run probes

| Probe | Configuration | Result at `5d7e7c10` |
|---|---|---|
| p5b | Step5 differs from mean on one row | decision pooled suppressed: **closed** |
| p5c | one task with a single paired row | RPS and decision pooled and equal-task suppressed: **closed** |
| p5b-joint | the 7 task cells would rebuild the total | all decision task cells, direction values and `case_sensitivity` suppressed: **closed** |
| p5c-joint | the direction groups would rebuild the total | all decision task cells, direction values and decision pooled suppressed: **closed** |
| **p9, triangle** | Step5 valid on all 181 rows and equal to mean except row 0; Kev-4B differs from mean on 30 rows (row 0 among them) | `step5_vs_train_mean` decisions are fully suppressed (its direction row counts show 180 `agree` and 1 `right_only_runs`). `step5_vs_kev-4b` and `reference_kev-4b_vs_train_mean` are published. Their pooled net utilities × 181, summed, give **−0.267595, equal to the hidden row's private value**. The same sum over the two `digits_mlp` task cells also gives −0.267595. **Not closed.** |

**Why p9 works.** `decision_outcome` gives net utility
`gain·(run_L·keep_L − run_R·keep_R) − 0.1·(run_L − run_R)`. This is a difference between a left-arm term and
a right-arm term. Each arm's `run`/`keep` comes from that arm's own `(pi, mu, tau)`, so on a common row set
`U(step5, mean) = U(step5, kev) + U(kev, mean)` for every row, task cell and pooled value. When Step5 covers
all 181 rows, the three full-roster comparisons share one row set, and any two of them determine the third.

An `agree` row always has net utility 0, and direction row counts stay public. So once the hidden
comparison's total is rebuilt, a single non-agree row is exposed exactly. The same holds per task for every
task that Step5 covers fully, even with partial overall coverage. Full or near-full coverage is plausible for
a reasoning model.

This channel is not covered by the §6 disclosure. That disclosure names nested sets that differ by fewer than
5 rows, and per-task cells whose row count differs by fewer than 5. p9 needs neither.

**Fix, before `infer`:**
- Make decision suppression one flag per **scope**. In `public_summary`, compute `hide_decision` for every
  comparison of `full_181`, including `reference_kev-4b_vs_train_mean`. If any of them is set, suppress the
  decision block (values only; counts stay) of **all** comparisons in that scope.
- Do the same for `qwen4_124`. Its three comparisons share the Step5 left arm, so any two of them give a
  contrast between the other arms on that set. Sharing one flag is the simple safe choice.
- Add p9 as a test. A per-comparison test cannot detect this channel.
- Alternative (b): the author explicitly accepts a §6 disclosure of the additive cross-comparison channel. I
  do not recommend it, because the coordinator asked that no hidden cell be recoverable except the
  per-task residual.

## Other items

- **Tests meaningful: yes.** Against the module at `65e36c55`, the new `test_step5_dev_blind.py` gives
  5 failed and 43 passed. The failures are p5b-joint, p5c-joint, the orphaned-marker test, the corrected p5b
  test and the corrected original small-cell fixture. All pass at `5d7e7c10`.
- **Orphaned smoke marker: FIXED.** `smoke` refuses when another `*.pending.json` marker exists in the
  output directory. Probe p10: after a smoke killed mid-request with `--out s1.json`, a smoke with
  `--out s2.json` raised "orphaned smoke pending marker" and sent nothing. The protocol states that a re-run
  with the same `--out` reconciles the marker.
- **§6 wording: PARTLY FIXED.** "Nested comparisons" now names the per-task residual: "a per-task cell whose
  row count differs by fewer than 5 between the nested sets". The **lead sentence is unchanged**: suppressed
  cells "never expose a value that a single case could determine". It should be qualified by the disclosed
  residuals. After the scope-level fix, the only residuals should be the nested-set and per-task channels
  already named.
- **Preparation record: UPDATED, apart from the full suite at the tip.**
  - The counts are now correct: 45/71 at `65e36c55` and 48/74 at the tip.
  - The stale "no remaining blocking" claim is replaced by an explicit "awaiting re-review" statement.
  - A same-host Ada full-suite comparison is recorded: `6252e706` against `5c62ca5f`, with identical failure
    IDs.
  - The suite at the delivered tip is deferred to "the companion compute report". Compute report 128
    (`baba8e2f`) says that run is still in progress. **It had not landed** when I checked.

## Tests and full suite at `5d7e7c10`

- Focused suite (`test_step5_dev_blind.py`, `test_qwen4_kev_infer.py`, `test_qwen4_pilot.py`,
  `test_kev_decision_value.py`): **74 passed** (48 Step5 + 26).
- I ran my own full suite because Compute's had not landed. It used the same environment and command as the
  earlier rechecks: harness `a3fedbbd`, the four torch-only modules ignored. The base is my first-recheck
  base run at `04de8763`.

| commit | failed | passed | skipped | errors |
|---|---:|---:|---:|---:|
| `5d7e7c10` | 145 | 5,026 | 166 | 25 |
| base `04de8763` | 146 | 4,977 | 166 | 25 |

- **No failure or error ID occurs only on the branch.**
- One ID fails only on the base: the same unrelated `test_t1_tasl_g1b.py::test_seal_assemble_summarise`.
- The skip lists are identical.
- The pass delta is +49: the 48 Step5 tests plus that one base-only failure.

## Remaining items

- **MAJOR — R1 (cross-comparison additivity, p9).** Use one decision-suppression flag per scope, add a p9
  test, and re-review before `infer`.
- **MINOR — §6 lead sentence.** Qualify it by the disclosed residuals.
- **NIT — preparation record.** Cite the final-tip full suite once it lands, or cite this recheck's run.

## Run commands (gated)

These apply only after all of the following:
1. The scope-level R1 fix is committed and re-reviewed. `<REVIEWED_SHA>` is that future commit, **not
   `5d7e7c10`**, because the scorer code is hash-bound at `infer`.
2. The config hash is re-checked.
3. `STEP_API_KEY` is present in the `deepthought` process.

The author's recorded choices are `https://api.stepfun.com/v1` (China), `step-5`, a CNY 30.00 cap and config
`f62c8fb1…`. The run directory must be new and must avoid path components named `test*`, `eval*`, `audit*`
or `label_block.*`.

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
#  crashed smoke: re-run with the SAME --out (a different --out is refused while a marker exists)
#  failed receipt: smoke ... --out <fresh>/step5-smoke-2.json --prior-smoke <fresh>/step5-smoke-1.json --allow-paid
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

FINAL VERDICT: CHANGES REQUIRED (narrow) — within-comparison joint suppression, orphaned smoke-marker guard, test meaningfulness and record counts verified; no BLOCKING; R1 still open as MAJOR via cross-comparison additivity (p9: U(step5,mean) = U(step5,kev) + U(kev,mean) on the shared 181-row set recovers a hidden 1-row decision cell exactly; not covered by the §6 disclosure) — fix with one decision-suppression flag per scope before infer @ 5d7e7c107f1fe81c1a8e2927df9b5f38ccf1fa5e
