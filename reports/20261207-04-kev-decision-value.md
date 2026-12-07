# Local 20261207-01 — frozen Kev decision-value checks and CPU handoff

for: compute

**Task ID** `local/20261207-01`. **Base** `c163f9c2dc707b6f031f57713f1be46113ac0328`.
**Delivery** `local-20261207-01-kev-decision-value` @ `7b6c46840d9eb9750d7f1fd2a9fb5c792d26908f`.
Executable reviewed at `371254d71c748f6fa3365dd07a42263533b0f076`.

- **Desk unit complete.** The scorer now verifies the 158 edits both policies run, in addition to
  23 run flips and 24 keep flips. It counts dev label means based on fewer than five completed label
  seeds and refuses invalid node noise before pricing or normalisation.
- **Tier E ACCEPTED.** The fresh reviewer caught six independent deliberate regressions, including
  dropped agreements, `delta_label` in the keep rule and swapped pooled/equal-task means. Synthetic
  CLI checks verified the 158-row guard and fresh output. Focused score and prior pilot tests 17 passed.
- **Full suite.** Serial `r1/tests` with Python 3.12.8, pytest 9.2.0, torch 2.15.0, no LightGBM,
  harness `897d83c8efa364ec2fdd37288241cc42e01d7274`, separate fresh `TMPDIR` roots and
  `-q -p no:cacheprovider -rfE --continue-on-collection-errors`. Base 5,202 passed,
  tip 5,205 passed. Both had 159 failures, six errors, 151 skips and 71 passing subtests.
  All 165 failure/error IDs match. Sorted ID list SHA-256
  `5e2da229a77a0bf5ef00dfd8d15fcccc1cdded57b64f59d76e607daba8e5fad4`.
- **Host handoff.** Released Sweep 2 train/dev inputs stay on deepthought. Next is the CPU scoring
  pass after coordinator acceptance of the code and suite. The aggregate needs independent review
  before publication. No job ID exists for this task in the fetched Compute records.
- **Readout.** Report the 181 edits and 21 starts, 23 run flips and 24 keep flips among the 158
  both-run edits, the partial-seed count, extra/saved runs and each direction's measured candidate
  gain, retained gain and utility. Include agreements in paired start-bootstrap intervals by task,
  pooled and equal-task. Report aggregates and hashes only.

| Binding | SHA-256 |
| --- | --- |
| Roster manifest | `dd10715af6c5b79fd81c16ed65a5be7654a89e0669a6c05d2b794db08573eb9b` |
| Sweep 2 train/dev receipt | `de95b218486e39369f5143637de904d1f73ae18c13d31a9a1aebaa4072ed2d9c` |
| Frozen Kev-4B dev predictions | `429bdea08c2bfc3806b980e27a106f319001105928ebe94cd4078fc3df0a8ded` |
| Scorer source | `991df8ddc48ca0375fcab4f16d6cbe15de24315228386a56b503280fdc85a310` |
| Independent review | `e385a135b1542291e2acf14d64c3941cf963a8d4694d6a46357f70df17bd1398` |

## Exact deepthought command

Check the Compute journal and output root for `kev-decision-value-20261207-a1` first.
In a new clean checkout at the delivery SHA, fetch `origin/main` for the release authority check.
Use the Exp 1 scoring interpreter and run the following from the checkout root after coordinator
acceptance. Record the attempt under that key and retain any STOP.

```sh
test "$(git rev-parse HEAD)" = 7b6c46840d9eb9750d7f1fd2a9fb5c792d26908f &&
mkdir /ceph/dwong/qwen4_20261206/scoring-out/kev-decision-value-20261207-a1 &&
/home/dwong/anaconda3/bin/python3 -m r1.c3.train.kev_decision_value \
  /work/dwong/qwen4_20261206/roster-20261206 \
  /work/dwong/s2_release_20261122/release_sweep2_traindev_v2 \
  /ceph/dwong/qwen4_20261206/scoring-inputs/pred-kev-4b-dev.jsonl \
  /ceph/dwong/qwen4_20261206/scoring-out/kev-decision-value-20261207-a1/kev-decision-value.json
```

**Decided alone.** Reported partial means as an aggregate count and used the original pinned
analysis inputs. Local execution covered generated fixtures only. The signed release conditions
and development decision rules were preserved.
