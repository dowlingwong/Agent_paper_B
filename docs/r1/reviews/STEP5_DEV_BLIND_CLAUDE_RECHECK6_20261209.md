# Step5 blinded development test — sixth recheck: option (ii) and the interval fix (Claude)

**Rechecked:** `compute-20261209-01-step5-r6` @ `37e8a7923e8cd0445ae34f0bebcd57930c8651f6`. This was the latest
tip of that branch when fetched, and it equals the `37e8a792` named in the request. On top of `92203e0c` it adds:
- code commit `d6513295`: the 3 × 2 interval layout and the option (ii) allowlist;
- `daa1d192`: the p9 and p11 tests restored;
- `37e8a792`: preparation record only.

**Against:** `docs/r1/reviews/STEP5_DEV_BLIND_CLAUDE_RECHECK5_20261209.md` (`review-20261209-step5-recheck5-claude`
@ `b5fc70ba`): p0 (BLOCKING) and p12/p13 (MAJOR).
**Method:**
- Committed bytes only, in a fresh scratch clone.
- I read the full diff `92203e0c..37e8a792`.
- I re-ran every earlier probe file (rechecks 3–5) and a new probe against real `score_rosters` output. The
  probes are throwaway and not committed.
- I ran the focused suite and my own full suite at `37e8a792`.
- I opened no sealed payload, target, label or credential, and called no external API.

## Verdict in brief

**Fixed.**
- **p0.** `_net_utility_ci` reads the real 3 × 2 layout. The new end-to-end test
  `test_end_to_end_public_summary_publishes_real_qualifying_decision_intervals` runs real `score_rosters` output
  through `public_summary` and the guard. It asserts a published pooled value whose interval brackets the
  estimate, a suppressed reference, and suppressed `qwen4_124` decisions. My probe also confirms the published
  estimate and interval are exactly column 2 of the private estimate.
- **p12/p13.** Only `full_181` `step5_vs_train_mean` and `step5_vs_kev-4b` may publish a pooled `net_utility`. The
  reference and every `qwen4_124` decision value are private, and the guard refuses anything else.

**Earlier probes.** p5b, p5c, p5b-joint, p5c-joint, p9, p11, p12 and p13 no longer work. The cells they used are
gone, or the totals they used are now private.

**Producer unchanged.** This round changes only the public-summary section of `step5_dev_blind.py`: the
allowlist constant, `_net_utility_ci`, `_public_comparisons`, the guard and two `public_summary` call sites.
Prompt, model, endpoint, cap, smoke, infer, freeze and score-preflight code are byte-identical to `92203e0c`.
Since the base `04de8763`, the branch adds four files and modifies none, so `qwen4_pilot.py` (the teacher
prompt) and the rest are untouched.

**One gap remains (MAJOR, p14).** The `c1 − c2` support gate counts rows where the **net utility** of the two
contrasts differs. The quantity that can leak is the **gain coefficient**. Net utility also contains a known
`−0.1·net_runs` term, so rows where the two right arms differ only in *running* inflate the count without
carrying any gain. A gate value of 5 can therefore sit on a gain support of 1.

## p14 — the gate counts net-utility rows, not gain-support rows

**Setup.**
- Train-mean forecasts never run.
- Kev-4B runs on row `r` and keeps it.
- Kev-4B runs on four other rows without keeping: `delta_hat` is very negative, so the keep rule fails.
- Step5 runs and keeps on 8 rows.

**What is published.**
- Both pooled values are published, with xor-keep supports 8 and 9.
- `derived_min_rows = 5`: the contrast `U(kev, mean) = U(s,m) − U(s,k)` is nonzero on `r` plus the four
  run-only rows.
- The published counts give mean runs 0 and keeps 0, and Kev-4B runs 5 and keeps 1.

**Attack.**
1. `retained(kev − mean) = (T1 − T2) + 0.1 · (kev_runs − mean_runs)`, where `T1` and `T2` are the two
   published pooled values × 181 and the run counts are public.
2. Because mean keeps 0 and Kev-4B keeps 1, the retained sum has exactly one contributing row, provably from
   the published counts.

**Result.** The recovered value is `retained = 0.3`, which is row `r`'s true `delta_label / sigma_node`, to
1e-9.

**Why only these three checks matter.** With two totals on one row set, each row's gain coefficients are
`(c1, c2) = (k_s − k_m, k_s − k_k)`, where `k` is the arm's actual keep. Because keeps are 0 or 1, the patterns
`(1, −1)` and `(−1, 1)` cannot occur. The only directions that cancel a nonzero pattern are therefore `c1`,
`c2` and `c1 − c2`. The support of `c1 + c2` is the union of the other supports, so it is never smaller than
either of them. Checking `c1`, `c2` and `c1 − c2` **at the gain level** therefore bounds the whole published
decision span at a support of at least 5. With that change the gate would be a genuine, exact minimum-support
guarantee for the two published decision values. Today's `c1` and `c2` checks (xor-actual-keep) are already
correct.

**Fix, before `infer`** (one function plus one test):
- `_derived_decision_support` should count shared rows where the two comparisons' **right-arm actual keeps**
  differ, `(right_run ∧ right_keep)` from the two `rows_private` lists. That is the gain coefficient of
  `c1 − c2`. Counting rows where `net_utility` differs is not enough.
- `_decision_additive_support` may be computed the same way, or dropped, since it is implied by the other two
  checks.
- Add p14 as a test.
- Optionally adjust the §6 sentence ("the supports of the two additive directions") to say "gain-coefficient
  (actual-keep) supports".

## Remaining attack surface checked

- **Counts, run and keep tables.** These are integer functions of the forecasts and `delta_hat`, not labels.
  They are used above only to fix supports and the known `0.1·net_runs` term.
- **Interval endpoints.** These are bootstrap quantiles over whole search starts. With the seed public, the
  resampling indices are reproducible. Each draw is still a ratio of start-level sums over unknown start
  sizes, and only two endpoints are published per value. I found no exact recovery beyond the pooled value.
  This is argued, not proved.
- **RPS.** Unchanged and free of structural zeros. The only exact channels are the disclosed nested residuals:
  per task (p7b), and whole sets that differ by fewer than 5 rows.
- **Reference and `qwen4_124` counts.** These stay public, but the matching decision values are private.
  Counts alone carry no gain.

## Tests and full suite at `37e8a792`

- Focused suite (`test_step5_dev_blind.py`, `test_qwen4_kev_infer.py`, `test_qwen4_pilot.py`,
  `test_kev_decision_value.py`): **87 passed**.
- p0's new end-to-end test genuinely publishes decisions from real scorer output.
- Compute reports a full suite at `daa1d192` against the full-history base `5c62ca5f`: 81 identical failure
  IDs and +25 passes. `daa1d192..37e8a792` changes only `OFFLINE_PREPARATION.md`.
- My own run used the same environment and command as the earlier rechecks: harness `a3fedbbd`, the four
  torch-only modules ignored. The base is my full-history run at `04de8763`.

| commit | failed | passed | skipped | errors |
|---|---:|---:|---:|---:|
| `37e8a792` | 145 | 5,039 | 166 | 25 |
| base `04de8763` | 146 | 4,977 | 166 | 25 |

- **No failure or error ID occurs only on the branch.**
- One ID fails only on the base: the same unrelated `test_t1_tasl_g1b.py::test_seal_assemble_summarise`.
- The skip lists are identical.
- The pass delta is +62: the 61 Step5 tests plus that one base-only failure.

## Remaining items

- **MAJOR — p14.** Compute the `c1 − c2` gate at the gain level (right-arm actual keeps), not on net-utility
  differences. Add a p14 test. Fix before `infer`; the scorer is hash-bound.

Nothing else is open. Once p14 is fixed, the published decision span has an exact minimum gain support of at
least 5. RPS carries only the disclosed nested residuals.

## Run commands (gated)

These apply only after all of the following:
1. The p14 fix is committed and re-reviewed. `<REVIEWED_SHA>` is that future commit, **not `37e8a792`**,
   because the scorer code is hash-bound at `infer`.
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

FINAL VERDICT: CHANGES REQUIRED (one-function fix) — p0 fixed with a genuine real-output end-to-end test, p12/p13 closed by the two-comparison allowlist, all earlier probes defeated, producer paths unchanged, no BLOCKING; 1 MAJOR (p14): the c1−c2 gate counts net-utility-differing rows instead of gain-coefficient (right-arm actual-keep) rows, so a gate value of 5 can sit on a 1-row gain support and the published counts make the single gain exactly recoverable — fix the gate at the gain level before infer @ 37e8a7923e8cd0445ae34f0bebcd57930c8651f6
