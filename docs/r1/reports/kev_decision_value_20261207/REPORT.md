# Kev-4B versus task mean — one-step value of changed run/keep decisions

**Task** `compute/20261207-02` (runbook §2, development follow-up item 2; Local hand-off
`local/20261207-01`). **Base** `b487eccc1a057582ff0f87778def767d66b80dbd`.
**Branch** `compute-20261207-02-kev-decision-value`. **Host** deepthought, `dwong`, CPU only.
**Job key** `kev-decision-value-20261207-a1` (tmux `%0`, pid 560683).
**Output** `kev-decision-value.json`, sha256 `73638fdf6ad93652ad3189e1c4af044d16c881ba77ffa6a41b780fa4ef5b261d`.

## Result

**PASS** — the frozen scorer ran to exit 0 and its own frozen assertions hold: 181 dev
edits over 21 search starts, 158 edits both policies run, 23 run flips and 24 keep flips,
0 edits whose dev label mean uses fewer than five label seeds.

At the fixed run/keep rule, replacing the task training mean with frozen Kev-4B changes
47 of 181 decisions. It **skips 22 runs** the baseline would take and **takes 1 run** the
baseline would skip (net **−21 runs**, mean −0.116 per edit, 95 % paired start-bootstrap
[−0.171, −0.059]). It flips 24 keeps: 2 Kev-keeps and 22 baseline-keeps among the 158
both-run edits.

The point estimate of net utility (Kev − baseline) is **−0.0336 per edit**
[−0.1035, +0.0084] pooled and **−0.0305** [−0.0683, +0.0075] equal-task. The difference
is not distinguishable from zero: the intervals include zero and the point estimate is
negative. The negative estimate is dominated by the single Kev-only run, whose measured
candidate gain is −7.69 σ (utility −7.79); the 22 skipped runs by themselves are worth
+1.83 utility (0.1 σ saved each) against −0.37 retained gain. No STOP; this is
development evidence at the logged states, not a D.3 return estimate.

## What ran

Clean checkout at the reviewed delivery SHA `7b6c4684` (its `kev_decision_value.py` sha256
`991df8dd…` equals the file on published main). The checkout fetched `origin/main`
(`b487eccc…`) at start. Interpreter `/home/dwong/anaconda3/bin/python3` 3.12.2, NumPy
1.26.4. Exact command:

```sh
PYTHONPATH=<checkout> python -m r1.c3.train.kev_decision_value \
  /ceph/dwong/qwen4_20261206/roster-decision-20261207 \
  /work/dwong/s2_release_20261122/release_sweep2_traindev_v2 \
  /ceph/dwong/qwen4_20261206/scoring-inputs/pred-kev-4b-dev.jsonl \
  /ceph/dwong/qwen4_20261206/scoring-out/kev-decision-value-20261207-a1/kev-decision-value.json
```

Wall time 2 s. The three authority hashes are bound by the scorer itself: roster
`dd10715a…`, Sweep 2 train/dev receipt `de95b218…`, Kev-4B dev predictions `429bdea0…`.

## Frozen roster

The frozen manifest `dd10715a…` binds two label-bearing target files. They were no longer
present on the data host when this task started (only the inputs and manifest had survived);
the exact `/work/dwong/qwen4_20261206/roster-20261206` path in the hand-off no longer
existed. I rebuilt the target files from the reviewed Exp 1 `prepare` path — released
train/dev partition, audited proposal table and pinned P3 split — in a fresh directory
`roster-decision-20261207`, and checked every rebuilt file against the hashes recorded in
the frozen manifest:

| file | sha256 | check |
|---|---|---|
| `train.targets.jsonl` (757 rows) | `eaa243ce…7ca782d` | matches frozen manifest |
| `dev.targets.jsonl` (181 rows) | `2c68f5a2…680dae` | matches frozen manifest |
| `manifest.json` | `dd10715a…73eb9b` | matches frozen roster |

The inputs and manifest were copied byte-identically. The script is committed at
`scripts/reconstruct_roster_targets.py` (sha256
`90e8fa41d5ddd371d47de578fb4cdf21edc7482d63e8c7dfa4e124940ee916e8`); a mismatch would
have stopped the run, and none occurred.

## Decisions by direction (sums over 181 dev edits)

| direction | rows | net runs | candidate gain (sum) | retained gain (sum) | net utility (sum) |
|---|---:|---:|---:|---:|---:|
| agree (both run, same keep) | 134 | 0 | −53.465835 | 0 | 0 |
| Kev-only run | 1 | +1 | −7.691480 | −7.691480 | −7.791480 |
| baseline-only run | 22 | −22 | +0.923136 | −0.370643 | +1.829357 |
| Kev-only keep (both run) | 2 | 0 | +0.176898 | +0.176898 | +0.176898 |
| baseline-only keep (both run) | 22 | 0 | +0.300020 | −0.300020 | −0.300020 |

Agreements are included in every overall mean below, as required; they contribute zero
net runs, retained gain and utility.

## Pooled and equal-task estimates (per edit, Kev − baseline)

| scope | net runs | retained gain | net utility |
|---|---:|---:|---:|
| pooled (181 edits) | −0.116022 [−0.170861, −0.059452] | −0.045222 [−0.118830, +0.000507] | −0.033620 [−0.103523, +0.008439] |
| equal-task (7 tasks) | −0.098252 [−0.135159, −0.051786] | −0.040358 [−0.079853, +0.000062] | −0.030532 [−0.068312, +0.007456] |

## By task (paired start bootstrap, 2 000 draws, seed 20261206)

| task | rows | starts | net runs | retained gain | net utility |
|---|---:|---:|---:|---:|---:|
| digits_mlp | 19 | 3 | −0.105263 [−0.250000, 0.000000] | 0.000000 [0.000000, 0.000000] | +0.010526 [0.000000, +0.025000] |
| openml_breast_w | 16 | 3 | 0.000000 [0.000000, 0.000000] | 0.000000 [0.000000, 0.000000] | 0.000000 [0.000000, 0.000000] |
| openml_climate | 29 | 3 | −0.275862 [−0.428571, 0.000000] | −0.265223 [−0.549391, 0.000000] | −0.237637 [−0.506534, +0.020000] |
| openml_credit_approval | 29 | 3 | 0.000000 [0.000000, 0.000000] | −0.000178 [−0.002276, +0.001178] | −0.000178 [−0.002276, +0.001178] |
| openml_ionosphere | 23 | 3 | −0.043478 [−0.111111, 0.000000] | −0.007306 [−0.040184, 0.000000] | −0.002958 [−0.040184, +0.011111] |
| openml_sonar | 27 | 3 | 0.000000 [0.000000, 0.000000] | −0.004696 [−0.013586, +0.004025] | −0.004696 [−0.013586, +0.004025] |
| tabular_mlp | 38 | 3 | −0.263158 [−0.428571, −0.076923] | −0.005099 [−0.026474, +0.014363] | +0.021217 [+0.016383, +0.026379] |

The one clear positive task is `tabular_mlp` (+0.0212 utility [0.0164, 0.0264]), where
Kev skips runs without losing retained gain. `openml_climate` carries the largest negative
task mean. Every task has three search starts, so per-task intervals are coarse.

## Readout

Under the fixed run/keep rule, frozen Kev-4B does not improve one-step utility over the
task training mean on these development edits. It spends fewer runs, but the retained-gain
loss and one large negative Kev-only run cancel the saved budget. The result is consistent
with the published dev-scoring readout (the task mean has the lowest RPS; Qwen4 and Kev-4B
are close). It measures only the value of the changed decisions at the logged states;
D.3 measures what spending a saved run elsewhere in a new trajectory returns.

## Verification

- Frozen assertions in the executable: 158 both-run, 23 run flips, 24 keep flips; exit 0.
- Output sha256 `73638fdf…` (3 118 bytes); run log and status committed beside it.
- `pytest r1/tests/test_kev_decision_value.py -q` on deepthought: **10 passed** in 0.90 s.
- No test or evaluation partition was opened; no raw label row or per-row value leaves the
  data host. Only aggregates are committed.

## Decided alone

Rebuilt the two missing label-bearing roster files from the authority-bound release,
proposal table and split, and verified them against the frozen manifest rather than
inventing or re-selecting rows. Used the reviewed delivery SHA `7b6c4684` as the hand-off
specified; current `origin/main` at run time was the docs-and-driver-fix descendant
`b487eccc`. Ran detached in tmux and recorded intent/submitted in the Compute journal.

## Independent review

**ACCEPTED @ `58232af115655d9853a0c650184559466ee2f11e`**, record
`docs/r1/reviews/KEV_DECISION_VALUE_RUN_REVIEW_20261207.md` (commit `35b6e01d`). A fresh
reviewer verified the manifest, the aggregate hash, the 158/23/24 counts, the pooled,
equal-task and per-task arithmetic, the three authority bindings on the host, privacy
(aggregates only), and the roster reconstruction. Minor M1: `run.log` was listed in
`MANIFEST.sha256` but `.gitignore` excluded it from the first commit; it is force-added in
the commit carrying this note, and the remote log's sha256 is the recorded `586b5ecb…`.
No blocking finding; no numeric, code or privacy change followed the review.
