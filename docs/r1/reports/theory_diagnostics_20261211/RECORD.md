# Theory diagnostics P1/P2 — run record (11 December 2026)

**Task.** `compute/20261211-01` — run the P1/P2 theory diagnostics (train/dev only), after the HPO completion
and A4 Ada steps. Handoff `local/20261210-04` @ `e35fbd69b9e88d9c2180c91e603d0c9a39e3e14c`; accepted review
`review-20261210-04-theory-diagnostics-handoff` @ `090af7aa4409f23825124cf3e7fbbc8f8e216d57`.

**Base.** `origin/main` `394e6102951508511ee57c9c7287f128f5269f0c` (read at run time).

**Authority.** `R1-S2-LABELS-TRAINDEV-RELEASE`; `R1-SWEEP1-RELEASE-COMPAT` and `R1-SWEEP1-CLASSIFY`;
`R1-SWEEP2-LABELS-FREEZE`; coordinator F4 (hash-only full proposal-table byte read) and the A4 firewall.
Only released P3 train/dev labels and train/dev root ledgers were opened. No test label, evaluation value,
sealed path, credential or GPU was read or used.

**Firewall.** These are descriptive diagnostics. They do not inform A4 arm design or selection before the A4
freeze or a signed omission is recorded, and they are not cited in A4 material.

## Code, host and inputs

| Item | Value |
|---|---|
| Code checkout | clean detached `e35fbd69b9e88d9c2180c91e603d0c9a39e3e14c`; `git status --porcelain` empty |
| `r1/c3/theory_diagnostics.py` SHA-256 | `3ca473f3549387abc176520acbda90864febfc679083a7370a0bdccd206cd601` (unchanged from the accepted `b570fc3ca` module) |
| Host | `deepthought` (`deepthought.etp.kit.edu`), user `dwong` |
| Environment | Python 3.13.15, NumPy 2.4.4, scikit-learn 1.8.0, SciPy 1.17.1; Linux 4.18.0-553.156.1.el8_10.x86_64; `OPENBLAS_NUM_THREADS=OMP_NUM_THREADS=MKL_NUM_THREADS=1` |
| CPUs | `taskset -c 24-39` (16 CPUs; keeps at least 10 of 40 free) |
| GPU / lease | none |
| Deepthought load at start / end | 1.28 / 1.87 (1 min average) |
| Preflight | `theory_diagnostics_preflight.json` `712cdaf5…`; Markdown `62484f70…` |
| Run | `theory_diagnostics_run.json` `a8a756c3…`; Markdown `e67b1c3e…` |
| Run status | `complete`, `test_label_or_evaluation_value_read: false` |
| Preflight coverage | sweep 1 **144/144** readable train/dev roots, `raw_ledger`, 0 label reads; sweep 2 **144/144**, `raw_ledger`, 0 label reads |
| Wall time | preflight 03:07:06Z–03:07:09Z; run 03:07:09Z–03:08:07Z (58 s) |

## Attempts

**Attempt a — setup refusal, no diagnostic.** `tmux:theory-diagnostics-20261211a` (`pane %0`, PID 1210528)
started at 03:04:11Z. The prepared code checkout was a **shallow clone** (created earlier at 02:10Z): its
object database did not contain the release-code commits the release guard checks. The preflight passed
(144/144) and the label-free counts were identical to attempt b, but the run stopped in 4 s at the first
receipted label read: `R1-S2-LABELS-TRAINDEV-RELEASE's release-code commit is not a published ancestor with
r1/c3/release.py` (and sweep 2: `STOP: committed PLAN or regular gate code unavailable`). No diagnostic was
computed. The attempt is preserved under `attempt-a-setup-refusal/`; it is **not** a scientific result.
Its preflight output has the same SHA-256 as attempt b's, which is the label-free reproducibility check.

**Repair.** `git fetch --unshallow origin` and `git fetch origin '+refs/heads/*:refs/remotes/origin/*'` made
`origin/main` and the cited release commits available; `git merge-base --is-ancestor a9d8ff5e… origin/main`
then passed. The working tree stayed at `e35fbd69…` and clean.

**Attempt b — the diagnostic run.** `tmux:theory-diagnostics-20261211b` (`pane %1`, PID 1213385) started at
03:07:04Z. Fresh output directories `preflight/` and `run/`; preflight PASS, then the single run, RC 0. This
is the recorded result.

## Coverage and join

| Item | Sweep 1 | Sweep 2 |
|---|---:|---:|
| Released train/dev label rows | 869 (593 train / 276 dev) | 1,272 (850 train / 422 dev) |
| Receipt label rows / joined audit rows | 869 / 869 | 1,272 / 1,272 |
| One-to-one join | yes | yes |
| Represented P3 instances | 72 | 72 |
| Sweep proposal-table train/dev rows | 2,526 | 2,529 |
| Table rows without a released label (not joined) | 1,657 | 1,257 |
| Rows by memory mode (append-only / none) | 719 / 150 | 1,090 / 182 |
| P1 primary node set | 7 primary T0 nodes (63 instances; `openml_wdbc` is a sensitivity row) | same |
| P1 fold cluster counts | 2–5 instances per fold; 9 per node | same |

`openml_wdbc` is reported separately as a descriptive sensitivity row and is not in the seven-node primary
pool.

## P1 — does the same proposal history improve the held-out squared error?

Negative `improvement` means the augmented history model has the larger loss. The module's reading rule is
"lower 95 % percentile bound > 0"; `adds_value_beyond_estimation_error` is **false** for both sweeps and all
three variants.

| Sweep / variant | Improvement | 95 % interval | Proposal loss | Augmented loss | Adds value |
|---|---:|---:|---:|---:|---|
| Sweep 1, primary 3-fold OOF | **−20.2975** | [−49.8765, −3.7852] | 8.6418 | 28.9393 | false |
| Sweep 1, train→dev | −3.2753 | [−7.0444, −0.9817] | 6.2081 | 9.4834 | false |
| Sweep 1, unseen-pair | −12.3801 | [−28.1029, −2.1985] | 28.2082 | 40.5883 | false |
| Sweep 2, primary 3-fold OOF | **−21.1940** | [−51.0014, −1.5355] | 1.7591 | 22.9531 | false |
| Sweep 2, train→dev | −4,797.24 | [−7,661.52, −65.2237] | 1.8688 | 4,799.11 | false |
| Sweep 2, unseen-pair | −4,653.39 | [−9,193.73, −109.481] | 2.9215 | 4,656.31 | false |

Per-node primary point estimates (9 roots each):

| Node | Sweep 1 | Sweep 2 |
|---|---:|---:|
| `digits_mlp` | −127.363 | −2.89344 |
| `openml_breast_w` | −0.00018426 | −0.00284236 |
| `openml_climate` | −3.8384 | −21.638 |
| `openml_credit_approval` | −0.000542016 | −0.0103386 |
| `openml_ionosphere` | −0.02295 | −0.270889 |
| `openml_sonar` | −0.0127276 | −0.121353 |
| `tabular_mlp` | −10.8449 | −123.421 |
| `openml_wdbc` (sensitivity) | −0.0310464 | −0.0197988 |

The very large sweep-2 train→dev and unseen-pair losses are dominated by `openml_climate` (−33,242.6 and
−31,945.4 at that node); the primary 3-fold OOF intervals are the declared reading. All intervals are
descriptive, unadjusted and not a confirmatory test.

## P2 — are comparison residuals correlated within incumbent spells?

| Sweep | Pair construction | Boundary pairs / campaigns | Pooled status | Included nodes |
|---|---|---:|---|---|
| Sweep 1 | adjacent full-ledger ordinals | 185 / 97 | `unavailable` (`no_supported_nodes`) | none |
| Sweep 2 | adjacent full-ledger ordinals | 219 / 113 | `available` | `openml_sonar` only |

Sweep 2 pooled (only `openml_sonar` has both memory modes estimable; 10,000 P3-instance-stratified
resamples, seed 20261211):

| Quantity | Point | 95 % interval |
|---|---:|---:|
| Within-spell correlation | −0.006707 | [−0.511897, 0.562941] |
| Boundary correlation | 0.335532 | [−0.379269, 0.747627] |
| Within − boundary | −0.342239 | [−1.013992, 0.726346] |

Undefined replicates: 275/10,000 (2.75 %); intervals are conditional on estimability. Sweep 1's P2 cannot be
pooled because no node has both memory modes estimable under the declared rule; the per-node cells are in the
run Markdown. P2 is unavailable in any table-only fallback by design.

## Tests and checks

- Focused server-side suite at `e35fbd69…` with the run venv:
  `python3 -m pytest -q r1/tests/test_c3_theory_diagnostics.py` → **28 passed in 6.28 s**.
- Preflight: **PASS**, 144/144 readable train/dev roots per sweep, `chronology=raw_ledger`, **0 label reads**.
- Attempt-a and attempt-b preflight JSON/Markdown are byte-identical (hashes above), a label-free
  reproducibility check.
- Run: status `complete`, RC 0, `test_label_or_evaluation_value_read=false`; outputs are aggregate only,
  root identifiers SHA-256 hashed.
- No code, test, input table, receipt, note or signed file was changed. The deliverable is docs/data only, so
  no `r1/tests` base-vs-tip suite comparison applies; the focused suite and the run's own guard are the checks.
- The checkout remained clean after the run and after the focused suite.

## Review

The card assigns the independent review to the coordinator ("the coordinator routes an independent review
before Writer uses them"). No independent review is claimed here; the outputs are firewalled from A4 pending
that review.

## What happens next

1. Coordinator routes the independent review of this record and the two output files.
2. After review, the coordinator decides whether the descriptive values go to the Writer for the appendix
   diagnostic list; A4 material remains firewalled until the A4 freeze or signed omission.
3. Compute's next queue item is the A4 Ada preflight, which remains blocked on Local's reviewed
   `build-inputs` reader fix (Sweep 1 NaN/schema and `t0_nodes` filter); D.3c remains blocked on its
   prerequisites; C1 waits for the T0 test/evaluation release.

## File manifest

`SHA256SUMS` covers every file in this directory except itself. Attempt a is preserved under
`attempt-a-setup-refusal/` with the same layout; see `attempt-a-setup-refusal/SETUP-REFUSAL.md`.
