# Step5 blinded development test — seventh recheck: the p14 gain-level gate (Claude)

**Rechecked:** `compute-20261209-01-step5-p14` @ `7d77b4de3410daa6b5658b3b0f36f4c6783ea5e6`. This was the latest
tip of that branch when fetched.
- Code commit: `7fd2d01b368efc8a6c01c68e8c9c741c6b68b283`, "gate c1-c2 on right-arm actual-keep support".
- `7fd2d01b..7d77b4de` changes only `OFFLINE_PREPARATION.md`, by one line.
- `step5_dev_blind.py` is byte-identical in both commits (SHA-256 `040a2e23…`).

**Against:** `docs/r1/reviews/STEP5_DEV_BLIND_CLAUDE_RECHECK6_20261209.md` (`review-20261209-step5-recheck6-claude`
@ `221471fd`), item p14 (MAJOR).
**Method:**
- Committed bytes only, in a fresh scratch clone.
- I read the full diff `37e8a792..7d77b4de` and checked ancestry and file scope back to the originally reviewed
  `6c24484f`.
- I re-ran every earlier probe file (rechecks 3–6) and a new randomized exact span check. The probes are
  throwaway and not committed.
- I ran the focused suite and my own full suite at `7fd2d01b`.
- I opened no sealed payload, target, label or credential, and called no external API.

## Verdict in brief

p14 is fixed. The gate now checks the three gain-level supports that matter, `c1`, `c2` and `c1 − c2`, each
at least 5 rows. For the two published decision values this is an exact minimum-support guarantee; the
argument follows. Every earlier attack probe now fails. Nothing outside the public summary, its tests and §6
changed in this round.

**ACCEPTED.**

## The change

- `_derived_decision_support` now counts shared rows where the two comparisons' right-arm actual keeps,
  `right_run ∧ right_keep`, differ. Before, it counted rows where `net_utility` differed.
- `_decision_additive_support` (`c1 + c2`) is removed.
- The guard docstring and §6 now state the gain-level support.
- `test_step5_dev_blind.py` adds the p14 regression test.

## Argument: the gate gives an exact minimum support of at least 5 rows

**The published values.** Only `full_181` `step5_vs_train_mean` (comparison 1) and `step5_vs_kev-4b`
(comparison 2) publish a pooled `net_utility`. Both are over the same rows `P`, the Step5-valid rows. Kev-4B is
forced to cover all 181 rows, and the train-mean baseline is complete. Every other decision value is private,
and the guard enforces this.

**Step 1: remove the known run term.** For each published comparison,
`rows × estimate = Σ_P gain_r·(k_L,r − k_R,r) − 0.1·(runs_L − runs_R)`, where `k` is the actual keep
(run ∧ keep). The run counts are public, so a reader knows the run term exactly. What remains carries label
information only through `T'_j = Σ_P gain_r · c_j,r`, where `c1 = k_s − k_m` and `c2 = k_s − k_k`.

**Step 2: Step5's keep is the same in both comparisons.** `prior_moments` → `labels.moments` acts on each
forecast vector separately, and `rules.execute`/`rules.keep` are elementwise. So Step5's
`(run, keep)` on a row does not depend on the other arm. My randomized check below asserts this on every
published trial.

**Step 3: the possible patterns.** With `k ∈ {0, 1}`, the per-row pattern `(c1, c2)` can only be one of
`(0,0)`, `(±1,±1)` with matching signs, `(±1,0)` or `(0,±1)`. The patterns `(1,−1)` and `(−1,1)` would need a
keep value of 2 or −1, so they cannot occur.

**Step 4: every combination has support at least 5.** A reader can form any combination
`λ1·T'1 + λ2·T'2`, which sums `gain_r` over the rows where `λ·c_r ≠ 0`. A nonzero pattern cancels only when `λ`
is orthogonal to it:

| `λ` direction | Patterns that cancel | Support of the combination |
|---|---|---|
| `(1, −1)` | `(1,1)` and `(−1,−1)` | `supp(c1 − c2)` = rows where `k_k ≠ k_m` (the new derived gate) |
| `(0, 1)` | `(1,0)` and `(−1,0)` | `supp(c2)` = the xor-keep rows of Step5 versus Kev-4B (gated) |
| `(1, 0)` | `(0,1)` and `(0,−1)` | `supp(c1)` = the xor-keep rows of Step5 versus mean (gated) |
| any other `λ` | only `(0,0)` | the union of the three supports above, so at least as large |

Every nonzero combination therefore sums a label gain over at least 5 rows. No single row, and no set of 1–4
rows, lies in the span of the two published values. That includes the triangle `c1 − c2 = U(kev, mean)` (p9)
and the p14 construction.

**What the argument leaves open.**
- **Counts and run/keep tables.** These are integers derived from forecasts and `delta_hat`. They carry no
  label gain; they fix only the known run term and the supports.
- **Interval endpoints.** These are bootstrap quantiles over whole search starts. I found no exact recovery
  from them; this is argued, not proved, as in rechecks 5 and 6.
- **RPS.** It has no structural zeros. Its only exact channels are the disclosed nested residuals: per task
  (p7b), and sets that differ by fewer than 5 rows.

## Probes

| Probe | Result at `7d77b4de` |
|---|---|
| p14 (gate counted net-utility rows, not gain rows) | **blocked**: both pooled values suppressed; the run/keep tables show the one-row gain support |
| p0 (real output, decisions qualify) | publishes: the estimate and interval equal column 2 of the private score; reference and `qwen4_124` suppressed |
| p12, p13 (remainders across row sets) | blocked: the reference and `qwen4_124` decision values are private |
| p11, p9, p5b-joint, p5c-joint | blocked: no decision cells, and the reference total is private |
| **Randomized exact span check** (new) | 150 random configurations: random Step5, Kev-4B and train-mean forecasts, random `delta_hat`, 0–14 Step5-invalid rows. Decisions were published in 147. In every published case: Step5's keep is identical in both comparisons; every direction orthogonal to an occurring nonzero pattern, plus a generic one, has support at least 5 (the minimum seen was exactly 5, at the boundary); and no single-row unit vector lies in the span (rank test) |

## Nothing else changed

- `37e8a792..7fd2d01b` touches only these code areas of `step5_dev_blind.py`:
  - the helper `_right_actual_keep_by_row`, which replaces `_net_utility_by_row`;
  - `_derived_decision_support`;
  - the removed `_decision_additive_support`;
  - `_public_comparisons`;
  - the guard docstring.
- Beyond that it changes the Step5 test file, one §6 paragraph and the preparation record.
- Across the whole review chain, `6c24484f..7d77b4de` modifies only the four Step5 files.
  - The config schema (`CONFIG_KEYS`), `load_config`, `post_chat`, the teacher prompt projection and the
    decoding settings are unchanged since my original review.
  - The producer changes in between are the B1, M1 and smoke-marker fixes I reviewed in rechecks 1–3.
  - Every intermediate fix commit is an ancestor of `7d77b4de`.
- Focused suite at `7d77b4de`: **88 passed** (62 Step5 + 26).

## Full suite

- Compute reports a run at the code tip against the full-history base `5c62ca5f`: 81 identical failure IDs and
  +26 passes.
- My run at `7fd2d01b` used the same environment and command as the earlier rechecks: harness `a3fedbbd`, the
  four torch-only modules ignored. The base is my full-history run at `04de8763`.

| commit | failed | passed | skipped | errors |
|---|---:|---:|---:|---:|
| `7fd2d01b` | 145 | 5,040 | 166 | 25 |
| base `04de8763` | 146 | 4,977 | 166 | 25 |

- **No failure or error ID occurs only on the branch.**
- One ID fails only on the base: the same unrelated `test_t1_tasl_g1b.py::test_seal_assemble_summarise`.
- The skip lists are identical.
- The pass delta is +63: the 62 Step5 tests plus that one base-only failure.
- The repository suite is not clean on either side; the 145–146 failures and 25 errors are pre-existing.

## Final run commands

Use **`7d77b4de3410daa6b5658b3b0f36f4c6783ea5e6`**, the record tip, as the checkout for `PYTHONPATH`. Its code is
byte-identical to the code commit `7fd2d01b`; it only adds the one-line record update. Because `code_hashes()`
covers code files only, the run's code binding is the same either way. Using the record tip keeps the run
traceable to the reviewed record. Do not modify the checkout between `infer`, `freeze` and `score`.

Remaining gates, all operational:
1. The config file hash must equal `f62c8fb1661a540ba1605921e1a462d6bb461c0791b21221bf39626d98d1ecbf`, recording
   the author's `https://api.stepfun.com/v1` (China), `step-5` and CNY 30.00 cap.
2. `STEP_API_KEY` must be injected by the author into the `deepthought` process environment.
3. The run directory must be new and must avoid path components named `test*`, `eval*`, `audit*` or
   `label_block.*`.

```sh
git -C <checkout> fetch origin compute-20261209-01-step5-p14
git -C <checkout> checkout --detach 7d77b4de3410daa6b5658b3b0f36f4c6783ea5e6
git -C <checkout> status --porcelain        # must be empty
export PYTHONPATH=<checkout>
ROSTER=/ceph/dwong/qwen4_20261206/roster-decision-20261207
CONFIG=/ceph/dwong/qwen4_20261206/step5-config-cn-20261209.json
RUN=/ceph/dwong/qwen4_20261206/step5-dev-run-20261209   # must not exist yet
sha256sum "$CONFIG"   # = f62c8fb1661a540ba1605921e1a462d6bb461c0791b21221bf39626d98d1ecbf
python3 -c 'import os; print(bool(os.environ.get("STEP_API_KEY")))'   # True; never echo the key
python3 -m r1.c3.train.step5_dev_blind audit    --roster "$ROSTER" --out <fresh>/step5-audit.json
python3 -m r1.c3.train.step5_dev_blind estimate --roster "$ROSTER" --config "$CONFIG" --out <fresh>/step5-estimate.json
python3 -m r1.c3.train.step5_dev_blind smoke --config "$CONFIG" --out <fresh>/step5-smoke-1.json --allow-paid
#  crashed smoke: re-run with the SAME --out (charges the pending marker)
#  failed smoke receipt: smoke ... --out <fresh>/step5-smoke-2.json --prior-smoke <fresh>/step5-smoke-1.json --allow-paid
#  then record the §9 dashboard check (completion_tokens includes reasoning; dashboard = receipt)
python3 -m r1.c3.train.step5_dev_blind infer --roster "$ROSTER" --config "$CONFIG" \
  --prompt-sha256 f8958d67224e4523ec232cb43e941e35484a03cb079579c3bda9398dacb21515 \
  --smoke <fresh>/step5-smoke-1.json [--smoke <every later smoke receipt>] \
  --run-dir "$RUN" --allow-paid        # identical command resumes; RUN_STOPPED.json = stop, do not resume
python3 -m r1.c3.train.step5_dev_blind freeze --roster "$ROSTER" --run-dir "$RUN"
sha256sum "$RUN/FREEZE.json"           # to the independent acceptor; score uses the accepted value
python3 -m r1.c3.train.step5_dev_blind score --roster "$ROSTER" --run-dir "$RUN" \
  --freeze-sha256 <accepted FREEZE sha> \
  --release-root /work/dwong/s2_release_20261122/release_sweep2_traindev_v2 \
  --qwen4 /ceph/dwong/qwen4_20261206/preds/pred-qwen4-dev.jsonl \
  --kev4b /ceph/dwong/qwen4_20261206/scoring-inputs/pred-kev-4b-dev.jsonl \
  --out <fresh>/step5-score-private.json --public-out <fresh>/step5-score-public.json
#  the readout quotes reference_check.ok and the disclosed RPS nested residual
```

FINAL VERDICT: ACCEPTED — p14 fixed; the gate now enforces gain-level supports c1, c2 and c1−c2 ≥ 5, which (Step5's per-row keep being identical in both published comparisons and patterns (±1,∓1) impossible) is an exact ≥5-row minimum support for every linear combination of the two published decision values; all earlier probes blocked; randomized exact span check clean; producer, prompt, config and decoding paths unchanged; full suite clean vs base; run at 7d77b4de (code ≡ 7fd2d01b) once the config hash and STEP_API_KEY gates pass @ 7d77b4de3410daa6b5658b3b0f36f4c6783ea5e6
