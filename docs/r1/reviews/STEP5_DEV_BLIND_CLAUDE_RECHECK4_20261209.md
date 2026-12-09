# Step5 blinded development test — fourth recheck: per-scope suppression and publication guard (Claude)

**Rechecked:** `compute-20261209-01-step5-scope` @ `669e3ec81f99d2022b78e9b8f2ebe1e3c431438e`. This was the latest
tip of that branch when fetched, and it equals the `669e3ec8` named in the request. It is one commit on top of
`5d7e7c10`: "per-scope suppression, coarse case bins, publication guard".
**Against:** `docs/r1/reviews/STEP5_DEV_BLIND_CLAUDE_RECHECK3_20261209.md` (`review-20261209-step5-recheck3-claude`
@ `8de2a994`), item R1 (p9, cross-comparison additivity), the §6 lead sentence and the full suite at the tip.
**Method:**
- Committed bytes only, in a fresh scratch clone.
- I read the full diff `5d7e7c10..669e3ec8`.
- I re-ran p9 and the earlier probes, and built a new linear attack over the published fields. The probes are
  throwaway and not committed.
- I ran the focused suite and my own full suite at `669e3ec8`.
- I opened no sealed payload, target, label or credential, and called no external API.

## Verdict in brief

- **p9 is closed.** One suppression flag per scope now hides a metric in every comparison of a scope at once.
  Largest-case entries now publish only the coarse bin.
- **The publication guard is a structural rule, not a linear-span check.**
  `_assert_publication_guard` checks two things: within a scope, each comparison's block is either fully
  published or fully suppressed, with no mixing; and case entries carry only the bin. The structural rule
  it relies on is that every published cell has at least 5 rows. Its docstring and the new §6 paragraph claim
  the consequence that "no single row and no 1..4-row cell is in the linear span of the published values".
  The guard does not test that consequence, and it is **false**.
- **Many decision values are structurally zero.** Every `agree` row contributes exactly 0 to `net_runs`,
  `retained_gain` and `net_utility`. More generally, `retained_gain` is nonzero only on rows where exactly
  one arm actually keeps. A published cell of at least 5 rows can therefore have an effective support of
  1–4 rows. The public counts often let a reader prove that.
- **Probe p11** passes the guard with every decision value published, and exposes **five single-row
  label-derived gains exactly**.
- **R1 remains MAJOR.** This channel has existed in the per-task decision cells since the first version. My
  earlier reviews missed it, because they tested hidden cells, not effective supports.
- The §6 lead sentence is still unqualified.
- The suite at the tip is clean against the base (below).

## p9 and earlier probes — re-run

| Probe | Result at `669e3ec8` |
|---|---|
| p5b, p5c, p5b-joint, p5c-joint | closed; the scope-level flag subsumes the comparison-level ones |
| p9 (triangle: `U(s,m) = U(s,k) + U(k,m)` on the shared 181-row set) | **closed**: all three full_181 decision blocks are fully suppressed together (pooled, task cells, direction values) |
| p7b (per-task cross-comparison residual, RPS train-mean column) | unchanged; disclosed in §6 as the accepted residual |

## New: p11 — zero-support cells inside published cells (guard passes)

**Setup.** Step5 is valid on all 181 rows and equals train mean except for one row in each of five tasks.
Every row has a distinct label gain.

**What is published.** The guard accepts the summary.
- `step5_vs_train_mean` direction counts are 176 `agree`, 5 `right_only_runs` and 0 in every other group, so
  every group is either empty or has at least 5 rows.
- All seven decision task cells (19–38 rows each) are published, as is the pooled value.
- The other two full_181 comparisons are published too.

**Attack.**
1. `agree` rows contribute 0, and the only non-empty non-agree direction is `right_only_runs`, whose rows
   each have `net_runs = −1`.
2. So a task cell with `rows × mean(net_runs) = −1` contains **exactly one** non-agree row.
3. That task cell's `rows × mean(net_utility)` is then that row's exact net utility, and
   `−rows × mean(retained_gain)` is its exact `gain_z = delta_label / sigma_node`.

**Result.** The recovered values equal the private ones to 1e-9 for all five tasks: gains 0.367595, 0.2635,
0.277, 0.2905 and 0.304.

**This is a general mechanism, not one configuration.** The effective support of a published decision value
is the set of rows where that value is not structurally zero. Examples:
- For `net_utility` and `net_runs`, the support is the non-agree rows.
- For `retained_gain`, the support is the rows where exactly one arm actually keeps.
- Published fields can also be combined linearly. In a `right_only_runs` group,
  `candidate_gain + retained_gain` is the gain summed over the rows the right arm ran but did not keep.

The public `counts`, `run_table` and `keep_table_given_both_run` (for example `right_actual_keeps`) often fix
these supports exactly. Requiring at least 5 *rows per cell* therefore says nothing about the support.
Pooled-only decision values do not escape this on their own either. The pooled `retained_gain` sums only over
xor-keep rows, `net_runs` is derivable from the counts, and so the pooled value leaks whenever the xor-keep
count is 1–4.

The RPS side has no structural zeros: `left_rps` and `right_rps` are nonzero per row. Apart from the disclosed
per-task nested residual, I found no exact single-row recovery there.

## Is the guard sufficient as a structural rule?

No. It enforces publish-or-hide consistency within a scope, which closes the additive channel. But "≥5 rows
per published cell" does not bound the linear span when per-row contributions are structurally zero on known
or inferable rows. p11 is a counterexample that passes the guard. The guard is a genuine general guard only
if it is replaced by an actual span test, or if the published decision fields are reduced to ones whose
effective support is checked.

## Required fix (before `infer`; the scorer code is hash-bound at the run)

Choose one.

**(a) Genuine linear-span guard (private, data host).**
1. Build the unknowns: for each row and each arm in a scope, the per-arm term
   `A_x,r = gain_r · run_x,r · keep_x,r`. For candidate gain, add `gain_r`.
2. Treat as known: rows where the term is structurally zero, and all run/keep counts.
3. Build the published functionals: every published sum or `mean × rows` in both scopes, covering task cells,
   direction totals, pooled and equal-task values, all three columns plus `candidate_gain`, and the RPS cells
   and aggregates as per-row RPS unknowns.
4. Refuse to publish, or fall back to (b), if any single-row unit vector or any hidden-cell indicator lies in
   the row space of those functionals. The test is a numerical rank comparison with and without the vector.
5. Exempt only the disclosed nested-set residuals, and state them explicitly.
6. Add p11 and p9 as tests.

**(b) Minimal decision publication.**
1. For decisions, publish only the counts and, per comparison, the pooled `net_utility` with its interval.
   Publish them only when the xor-actual-keep support of that comparison is at least 5, **and** the same holds
   for the derived additive contrast in the scope (for example `U(kev, mean)` restricted to the Step5-paired
   rows, in full_181).
2. Otherwise suppress the decision values for the whole scope.
3. Drop the decision task cells, the decision equal-task value, the direction value fields and
   `candidate_gain` from the public file. They remain in the private score.
4. Keep the RPS publication as it is.
5. Add p11 as a test.

(b) is simpler and closer to the coordinator's "pooled-only decision values" fallback. Either way, qualify the
§6 lead sentence and remove the "not in the linear span" claim unless (a) actually proves it.

## Other items

- **§6 lead sentence: NOT qualified.** It still says suppressed cells "never expose a value that a single case
  could determine". The new guard paragraph adds an unsupported linear-span claim.
- **Preparation record: updated.** The counts are now 52/78. It records the stale-shallow-checkout caveat for
  the Ada run at `5d7e7c10` and defers the tip suite to a companion report. That report **had not landed**
  when I checked: the latest compute commits are report 129 and its erratum, which concern D.3b chunk 03.
- **Focused suite at `669e3ec8`:** **78 passed** (52 Step5 + 26).

## Full suite at `669e3ec8` (my run; Compute's has not landed)

Same environment and command as the earlier rechecks: harness `a3fedbbd`, the four torch-only modules ignored.
The base is the first-recheck base run at `04de8763`.

| commit | failed | passed | skipped | errors |
|---|---:|---:|---:|---:|
| `669e3ec8` | 145 | 5,030 | 166 | 25 |
| base `04de8763` | 146 | 4,977 | 166 | 25 |

- **No failure or error ID occurs only on the branch.**
- One ID fails only on the base: the same unrelated `test_t1_tasl_g1b.py::test_seal_assemble_summarise`.
- The skip lists are identical.
- The pass delta is +53: the 52 Step5 tests plus that one base-only failure.

## Remaining items

- **MAJOR — R1 (zero-support linear channel, p11).** The publication guard is structural and does not prevent
  exact single-row recovery. Fix with (a) or (b) before `infer`.
- **MINOR — §6.** Qualify the lead sentence, and drop or substantiate the linear-span claim.
- **NIT — preparation record.** Cite a tip full-suite result.

## Run commands (gated)

These apply only after all of the following:
1. The R1 fix (a) or (b) is committed and re-reviewed. `<REVIEWED_SHA>` is that future commit, **not
   `669e3ec8`**, because the scorer code is hash-bound at `infer`.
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
#  crashed smoke: re-run with the SAME --out; failed receipt: smoke ... --out <fresh>/step5-smoke-2.json --prior-smoke <fresh>/step5-smoke-1.json --allow-paid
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

FINAL VERDICT: CHANGES REQUIRED (narrow) — p9 closed by per-scope suppression, coarse-bin case entries verified, no BLOCKING; R1 still MAJOR: the publication guard is structural only and its linear-span claim is false — agree rows (and non-xor-keep rows) contribute structural zeros, so a ≥5-row published decision cell can have 1–4-row effective support (p11: guard passes, five single-row label gains recovered exactly from task cells + direction counts); fix with a genuine linear-span guard or pooled-only decision values gated on effective support before infer @ 669e3ec81f99d2022b78e9b8f2ebe1e3c431438e
