# Independent tier-E review: `codex/dev-decisions-dac-20261207`

- **Candidate:** `codex/dev-decisions-dac-20261207` @ `0d5ccfd64e893edd9a50c97a1bf0178c5d0117fc`
  (one commit, "Measure one-step decision changes and record the DAC development boundaries").
- **Base:** `main` @ `bb65b23dffac512a2103af6a27e686eb18ac4816` (merge-base confirmed).
- **Scope (7 files, +316/−11):** `canon/PAPER_B_PLAN.md`, `canon/PAPER_C_PLAN.md`,
  `docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md`, `r1/c3/train/kev_decision_value.py`,
  `r1/tests/test_kev_decision_value.py`,
  `docs/r1/proposals/cifar10_context_dev_20261207/{context_only.patch,replay.py}`.
- **Reviewer:** fresh agent, scratch clone only; no host access; no sealed payload, credential or
  test/evaluation file opened. Python `/Users/wongdowling/anaconda3/bin/python3.11`. The harness was read
  from `~/.paperb-coordinator/harness9b` objects via `git archive` into a scratch directory (read-only).

## What I did

1. **Tests.** `pytest -q r1/tests/test_kev_decision_value.py r1/tests/test_qwen4_pilot.py` gives 14 passed.
2. **Mutation check of the new tests** (scratch worktree, one mutation at a time):

   | Mutation in `kev_decision_value.py` | Tests |
   |---|---|
   | cost sign flipped (`retained + 0.1·net_runs`) | 4 fail (caught) |
   | `retained = gain·(keep_k − keep_b)` (keep without run) | 4 fail (caught) |
   | normalise by `sigma_cmp` instead of `sigma_node` | 1 fail (caught) |
   | Kev and baseline swapped in `np.stack` | 1 fail (caught) |
   | agreements dropped from the bootstrap input | **all pass (not caught)** |
   | keep rule fed `delta_label` instead of logged `delta_hat` | **all pass (not caught)** |
   | pooled and equal-task outputs swapped | **all pass (not caught)** |

3. **Decision counts against the merged record.** `exp1-kev-full-roster.json`,
   `decision_diagnostics["kev-4b vs train_mean"]` = 181 paired rows, 23 run disagreements, 158 both run,
   24 keep disagreements given both run. These match the runbook and the hard check at
   `kev_decision_value.py:90-92`. The roster and Kev-4B digests in the script (`dd10715a…`, `429bdea0…`)
   match `qwen4_kev_scoring_20261206/COMMANDS.md`.
4. **Harness patch.** Rebuilt harness `cbf7a003` + `validation_only.patch` (applied with `patch -p1`).
   The five patched-file SHA-256 values match `SPEC.json` `patched_files`. `context_only.patch` applies
   cleanly on top with `git apply`. The harness diff tests
   `tests/trackg/test_trackg_campaign_v2_diff.py` and `test_trackg_diff_recount.py` pass with the patch
   applied (82 passed).
5. **Replay reproduced.** `replay.py` over the 16 committed ledgers of
   `qwen4_cifar10_exp3_r2_20261206/attempts`, with baseline `nodes/mlab_cifar10/train.py`
   (SHA-256 `270ea023…` = SPEC `baseline_train_sha256`), prints
   `gemma4_31b {'refused': 204, 'corrected': 187}` and `qwen4_35b_a3b {'refused': 23}`, matching the
   runbook.
6. **Independent audit of the 187 corrections.** For each corrected diff, exactly one diff line changes.
   It is a context line (leading space), and the change appends one `"`. The `+`/`−` line sequences are
   identical before and after, and the resulting `train.py` parses. Only two lines are ever corrected:
   the `"""uint8 images (N, 3, 32, 32) -> normalised floats with random flip."""` docstring (129) and the
   `"""uint8 images (N, 3, 32, 32) -> normalised floats."""` docstring (58). Of the 17 uncorrected Gemma
   refusals, 14 are context mismatches with no candidate line, 1 has a candidate line but a further
   mismatch, and 2 are `malformed_hunk`. All Qwen4 refusals have no candidate line. This agrees with the
   summary's 188 docstring refusals, 187 of which become applicable.
7. **Incumbent reconstruction checked against the records.** The kept-diff replay of all 16 ledgers
   reproduces the recorded `code_state_raw_sha256` of every kept candidate (114/114). I computed this
   myself because `replay.py` does not check it (see m3).
8. **Edge probes of `correct_docstring_context`.** The function leaves the diff unchanged in six cases:
   (1) the corrected line occurs twice in the source; (2) the quote error is on a `+`/`−` line; (3) a
   second, genuine hunk mismatch exists; (4) the diff is multi-file; (5) the diff already applies; (6) the
   diff has two candidate lines. It corrects the single-error case.
9. **Text numbers checked against `main` records** (table below), all relative links and anchors
   resolved, and `git diff bb65b23d..0d5ccfd6 -- docs/r1/PLAN.md` is empty.

## 1. `kev_decision_value.py` against runbook item 2

- **Decision rule and scorer conventions: correct.** The baseline is `metrics.base_rate` over
  `pilot.probability(row["y"])` of the frozen training roster, per node, as in `qwen4_pilot.score`. The
  priors are `prior_moments(vectors, [row, row])`, the run rule is
  `rules.execute(pi, mu, tau, sigma_cmp, 0.1·sigma_node)` and the keep rule is
  `rules.keep(delta_hat, mu, tau, sigma_cmp)`. All three are identical to `qwen4_pilot.score`, and
  `prior_moments` is row-wise, so two arms instead of four make no difference. The bootstrap is
  `pilot._estimate` with `BOOTSTRAP_DRAWS = 2000` and `BOOTSTRAP_SEED = 20261206`, giving by-task, pooled
  and equal-task paired start resamples.
- **Utility: correct.** Per arm, `run·(keep·Δ_label/σ_node − 0.1)`. The difference is
  `gain·(r_k k_k − r_b k_b) − 0.1·(r_k − r_b)`, which is what `outcome` computes. This matches the
  offline one-step convention in `r1/c3/offline_eval.py` (`r = Δ·keep − g·execute`, g = 0.1 σ_node),
  expressed in σ_node units. **σ_node is the right scale:** it is the table's pooled node noise, used by
  the run price and bound to the label's `soft_parameters.sigma_node` by `gate_input_builder._label_ok`.
  The D.3 outcome is also `/ σ_node`.
- **Directions and agreements: correct.** Every edit, agreements included, enters `paired`, so the
  pooled and equal-task means are over all 181 edits. The direction totals report rows, net runs (extra
  = +n for Kev-only, saved = −n for baseline-only), candidate gain sum, retained gain and net utility.
- **Inputs: train/dev only.** Labels come from `arms_freeze.load_traindev(root, "sweep2", SWEEP2_RECEIPT)`.
  This reader requires `stage == traindev` and `evaluation_rows == 0` and refuses evaluation fields,
  evaluation seeds and P3 test instances. The roster, predictions and receipt pass through
  `pilot._safe_path`/`captured_bytes` with the pinned digests, and the label-partition alias check
  copies `qwen4_pilot.prepare`. Labels are read only after the decision vectors are formed. The release
  is aggregate-only: the output holds no per-edit rows and is written with `xb`.

## 2. Context-only patch and `replay.py`

The patch does what the runbook says. A correction requires: exactly one diff line that is a context
line opening with `"""` and ending in exactly two quotes; a single `train.py → train.py` file patch; a
non-symlink regular editable file; a failure of the original under `_apply_patch` with reason
`context_mismatch` specifically; the corrected line occurring exactly once in the current incumbent's
`train.py`; and a revised diff that applies.

The `+`/`−` lines are never touched. The corrected context line is the incumbent's own line, so the
written file equals the incumbent plus the proposer's additions and deletions. The uniqueness condition
also prevents the corrected hunk from matching elsewhere. The revised text still passes through
`run_with_retries`, with its strict parse, scope validation, inert/duplicate checks and worker charging.
The manager's original text stays in `entry["diff"]`, and a boolean `docstring_context_corrected` is
logged.

It cannot hide a structurally invalid diff: parse failures, other refusal reasons, multiple errors and
multiple candidate lines all return the original. It is gated to `spec.name == "mlab_cifar10"`. It lives
only under `docs/r1/proposals/`, and no `r1/scripts/HARNESS_PIN_*` file, harness repository or evidence
pin changed. It is clearly development-only. Note that the gate means any campaign on a harness with this
patch is treated, so the runbook's "separate development specs and pins for these two arms" is required,
not optional (it is stated).

## 3. Plan and runbook text checked against `main`

| Text | Record on `main` | Status |
|---|---|---|
| Gemma led Qwen4 by 5.29 accuracy points, 8 paired starts (B plan:33-34) | Exp 3 r2 REPORT: mean Q−G −0.0528625, 8/8 pairs | OK |
| −0.000104 (−0.000688, +0.000471), three seeds (B plan:34-35) | `exp2-score.json` pooled `mean_seed_difference` −0.0001035 [−0.0006877, 0.0004714], contrast `distill_rps_minus_direct_rps`, seeds 0–2 | OK |
| 124 common / 181 post-hoc (B plan:30-31; runbook:115-116) | `exp1-score.json` common 124 / roster 181 / 21 starts; full-roster check not preregistered | OK |
| 57 Qwen4 predictions (runbook:118) | 56 `invalid_output` + 1 `truncated`, `missing: 0` | Count OK, wording see n2 |
| 23 run / 24 keep flips, 158 both run (runbook:125-126) | `exp1-kev-full-roster.json` diagnostics | OK |
| 187/204 Gemma, 0/23 Qwen4 (runbook:140-141) | reproduced (above) | OK |
| 0.000168 immediate / 0.001114 terminal, 24 states, 2 replicates (C plan:26-30) | fork RESULT §3 grand means; 24/24 points, 48 pairs | OK |
| keep chosen once, none with budget above half (C plan:30-31) | stratum table: `[true,false]` 2 pairs = 1 state, `[true,true]` absent | OK, wording see n3 |
| 96–192 pairs, margin 0.002 (C plan:33-34) | DESIGN.md costing anchors; ±0.002 TOST; design accepted in `PAPERC_DIGITS_E2_SUPPORT_PRECISION_REVIEW_20261206.md` | OK |
| Gemma 4 31B-it as proposer | R1-EXAM-X7 (gemma4_31b main proposer) | consistent |
| A2 comparator for the gate; frozen D.3 arms/gate retained | B plan §1 table and R1-BX-D8 rows unchanged | consistent |

No signed PLAN §10 row is contradicted. The D.3 arms, gate, price and split are untouched. The new
paragraphs sit under "development" headings and bound the one-step readout ("D.3 measures the return
from spending a saved run elsewhere"). `docs/r1/PLAN.md` is untouched.

## Findings

### BLOCKING

None.

### MAJOR

None.

### MINOR

- **m1. The tests miss three plausible errors** (`r1/tests/test_kev_decision_value.py:7-30`). The
  mutation run above shows the suite passes if (a) agreements are dropped from the bootstrap input,
  (b) the keep rule is fed the released label instead of the logged `delta_hat`, or (c) pooled and
  equal-task are swapped. The test name `test_released_gain_scored_only_after_decision` (line 21) claims
  (b), but its fixture keeps under both label signs. Add three things: a two-row fixture with one
  agreement that checks the pooled mean includes it; a fixture where the label's sign would flip the keep
  decision; and two tasks of unequal size so that pooled ≠ equal-task. The seed set is not chosen in this
  module (it comes from the receipted release via `load_traindev`), so no seed-set test is needed here.
- **m2. "Five released label seeds" is not enforced or reported** (`kev_decision_value.py:52`;
  runbook:127). The script uses the release's `delta_label`. That is the mean over the completed label
  seeds of (7001–7005), and `gate_input_builder._label_ok` admits partial labels (`k_label` ≥ n/2). Either
  report the aggregate count of dev rows with `k_label < 5` in the output, or word the runbook as "the
  released label mean over seeds 7001–7005 (complete or admitted partial)".
- **m3. `replay.py` does not check the claim that it "reconstructed the recorded incumbents"**
  (`replay.py:30-34`; runbook:140). It applies each kept diff but never compares the result to the
  ledger. I confirmed 114/114 kept states match `runs[0].code_state_raw_sha256`. Add that assertion, with
  the single-editable-file raw hash `sha256(json.dumps([["train.py", sha256(text)]]))`, so the script
  proves the sentence.
- **m4. No unit test for `correct_docstring_context`** (`context_only.patch:17-53`). The existing
  harness tests pass, and my six edge probes behave correctly. Before the live paired check, add those
  cases as tests in the development harness patch: duplicate source line, `+`/`−` line, second genuine
  mismatch, multi-file, already-valid, two candidates. Also record the SHA-256 of the corrected text next
  to `docstring_context_corrected` (`context_only.patch:65`), so the applied diff can be audited without
  replay.
- **m5. The Exp 3 sentence carries no uncertainty** (`canon/PAPER_B_PLAN.md:33-34`). The Exp 2 sentence
  gives an interval, but "Gemma led Qwen4 by 5.29 accuracy points on average" does not. The accepted
  review calls this weak (8 seed replicates of one script; Qwen4 higher on 2/8; t-test p ≈ 0.10). Add
  "(Qwen4 higher on 2 of 8 starts; descriptive)" or the interval with the review's caveat. Retaining Gemma
  rests on R1-EXAM-X7 in any case.

### NIT

- **n1.** `kev_decision_value.py:50-53`: σ_node is used in the run price and as a divisor before the
  `sigma <= 0` check, so σ = 0 raises `ZeroDivisionError` rather than the intended `ValueError`. Move the
  check before line 50. The script does not assert the 158 both-run count (implied by 23 and the
  `both_run` diagnostic, but quoted in the runbook). The train/dev disjointness check of
  `qwen4_pilot.score` is not repeated (the digest pin covers it).
- **n2.** runbook:118: "57 missing Qwen4 predictions". The scorer's `missing` field is 0. These are
  56 invalid and 1 truncated outputs; "57 invalid or truncated" avoids the clash.
- **n3.** `canon/PAPER_C_PLAN.md:30-31`: "no observed keep above half the remaining budget" reads
  ambiguously. "No keep was observed while more than half the budget remained" says it plainly. Line 35:
  the trailing "[Fork measurements](…)" has no sentence or period.
- **n4.** `canon/PAPER_B_PLAN.md:34-35`: state the sign convention ("distillation minus direct; lower RPS
  is better"). Line 26: the task-mean benchmark is the per-node training base rate, close to the A1/A2
  forecasts; naming it as such keeps readers from taking it for a new arm.
- **n5.** `context_only.patch:7` imports the private `_apply_patch`, and `:36` does not catch
  `UnicodeDecodeError`. Both are acceptable for a dev-only patch on a UTF-8 `train.py`.
- **n6.** For the live check: `validation_only.patch` applies with `patch -p1` (as I used) but not with
  `git apply` at `cbf7a003` in my scratch rebuild. Name the tool in the dev spec so both arms' pins
  rebuild the same way.

## Verdict

The code reuses the frozen run/keep rule, scorer and bootstrap conventions exactly. It reads only the
receipted train/dev inputs and reproduces the recorded 23/24 decision flips by construction. The utility
and σ_node scaling are correct. The context-only patch is narrow, development-only and does not touch any
evidence pin. The replay numbers reproduce, and the corrected diffs change one context quote and nothing
else. The plan and runbook numbers match the merged records. The minors are test coverage, provenance
and wording fixes. None changes a number or a decision.

FINAL VERDICT: ACCEPTED WITH MINORS @ 0d5ccfd64e893edd9a50c97a1bf0178c5d0117fc
