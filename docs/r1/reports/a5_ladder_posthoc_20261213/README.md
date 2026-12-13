# Does Kev beat the fitted task threshold on the same starts?

**Writer/20261213-16, item 1 · post hoc, descriptive, unadjusted.** [PLAN §10,
R1-B-ABLATION-INVENTORY](../../PLAN.md) authorizes this record. The coordinator owns
the corresponding plan update.

Kev (A5) minus LADDER averaged **−0.006 task noise units** on the 126 paired starts.
The 95% paired bootstrap interval runs from −0.187 to +0.177. A gain or loss remains
plausible. These are whole-policy differences. The comparison cannot identify the
effect of reading an edit. It establishes neither superiority nor equivalence and
changes neither registered contrast family.

Each entry compares the independently audited final gain over the start, using
the same ten paired audit seeds for both arms. Subtract within start, divide by
the task's noise SD, then weight tasks equally. Intervals are pointwise.
[Machine-readable estimates](intervals.csv) retain precision before rounding.

| Task | Starts | A5 minus LADDER | Paired start bootstrap | Paired t check |
|---|---:|---:|---:|---:|
| Digits | 18 | −0.136 | [−0.611, +0.304] | [−0.636, +0.365] |
| Breast-w | 18 | −0.014 | [−0.042, +0.011] | [−0.043, +0.015] |
| Climate | 18 | +0.065 | [−0.492, +0.627] | [−0.554, +0.684] |
| Credit approval | 18 | −0.040 | [−0.229, +0.154] | [−0.254, +0.174] |
| Ionosphere | 18 | +0.101 | [+0.001, +0.277] | [−0.075, +0.276] |
| Sonar | 18 | +0.005 | [−0.298, +0.315] | [−0.335, +0.344] |
| Tabular | 18 | −0.026 | [−0.990, +0.970] | [−1.103, +1.051] |
| Equal-task mean | 126 | −0.006 | [−0.187, +0.177] | [−0.195, +0.183] |

Ionosphere had six positive, six negative and six zero differences. Its bootstrap
interval alone excludes zero and the paired t interval crosses zero. A single
sensitive result among eight unadjusted comparisons warrants caution.

## Reproduction from released tables

Research base `9ba9d52deac8ae33849ecb316875fbcff9be4f1e`. Replayed the [existing
review script](https://github.com/dowlingwong/Agent_paper_B/blob/4d29ebb8282f3ca8dbfcc4bc1f11540dbd57ac6d/docs/r1/reviews/information_ablation_review_20261213/posthoc_a5_ladder.py)
unchanged. [Specification §3](https://github.com/dowlingwong/Agent_paper_B/blob/7da6b322bbb866e3582bc17ae4742d1e236f1c91/docs/r1/proposals/PAPER_B_INFORMATION_ABLATION_20261213.md#3-what-did-the-live-policies-achieve)
fixes the ordering and draw shape. From the repository root with NumPy 2.4.6 and
that review commit available, use an empty temporary directory.

~~~sh
out="$(mktemp -d)"
git show 4d29ebb8282f3ca8dbfcc4bc1f11540dbd57ac6d:docs/r1/reviews/information_ablation_review_20261213/posthoc_a5_ladder.py > "$out/replay.py"
shasum -a 256 "$out/replay.py" docs/r1/reports/{d3a_g7_20261201,d3b_final_20261210}/r1_d3_outcome_v2.json
python3 -i "$out/replay.py" docs/r1/reports <<'PY'
for label, d, draws in [*zip(nodes, D, means.T), ("All", D, pooled)]:
    se = d.std(ddof=1)/np.sqrt(18) if d.ndim == 1 else np.sqrt(d.var(axis=1, ddof=1).sum()/18)/7
    half = se * (2.1098155778331806 if d.ndim == 1 else 1.980099876426006)
    print(label, d.size, d.mean(), *np.quantile(draws, [.025,.975], method="linear"), d.mean()-half, d.mean()+half)

PY
~~~

| Input | SHA-256 |
|---|---|
| Review script | `9d9a301b17daa6b4ec5d1bc2c83669b924b5d0f9d43c78035638cc010ac2dc96` |
| [D.3a, A0/A2/LADDER](../d3a_g7_20261201/r1_d3_outcome_v2.json) | `85c282728706fcab9450b517b56dc0faff077001d3a3507080253cef7fe656b0` |
| [D.3b, A5](../d3b_final_20261210/r1_d3_outcome_v2.json) | `81be8b5a03ad9ca7e404531cf24e781e51653c771c34f43d983ca88e09a73ea5` |

Validated unique arm/task/start/repetition keys, complete repetition zero, identical
instance IDs, start hashes, memory modes, ten distinct audit seeds per matched set,
task scales, noise source and revision 7 across the two tables. All four policies
matched on 18 starts per task, 504 campaigns in total. Exactly seven calls to
`rng.integers(18, size=(20000, 18))` follow one initialization with PCG64(2026121313).
Use lexicographic node order and ascending numeric instance seeds. Average sampled
pairs within task, then average the seven means at each draw index. Take linear
2.5% and 97.5% quantiles. The paired t check uses 17 and 119 degrees of freedom.
The script's separate unstratified approximation does not supply the table's t column.
Round once. The Tabular upper endpoint 0.9704915459 becomes 0.970.

All eight rows match the specification. Recomputed the 32 arm spending rows
and 24 paired checkpoint rows in the [companion tables](https://github.com/dowlingwong/Agent_paper_B/blob/7da6b322bbb866e3582bc17ae4742d1e236f1c91/docs/r1/proposals/PAPER_B_INFORMATION_ABLATION_D3_20261213.md)
for the manuscript. Count a checkpoint only if both policies reached it. Report
call-to-run ratios averaged across campaigns and leave A0 duplicates unmeasured.
On Tabular the A5 minus A2 difference was already +0.594 at run ten on all 18 starts.
Early stopping alone cannot account for this gap. Attribution to pacing remains open.
