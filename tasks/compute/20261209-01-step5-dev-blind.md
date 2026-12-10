# compute/20261209-01 — Step5 blinded dev test (author-authorized; lower priority than D.3b, no Ada use)

Author (9 Dec): "是我授权的，用step5扫标签" — the branch `exp/step5-dev-blind-20261209` (offline prep 6c24484f; protocol
`docs/r1/proposals/STEP5_DEV_BLIND_PROTOCOL_20261209.md`) is authorized. Scope: the fixed blind protocol only — Step5 forecasts over the Exp 1
dev rows, scored against released dev labels; no test/evaluation rows; budget-capped; public summary per the allowlist.
**HOLD on paid requests** until the coordinator posts the author's model ID, endpoint/region and budget cap, and the author confirms
`STEP_API_KEY` is set on the run host (never read, print or copy the key). Meanwhile: nothing to run; D.3b on Ada keeps priority and this
task must not take Ada or deepthought capacity needed by the D.3b terminal audit. The coordinator routes an independent review of the
producer/scorer and protocol before the first paid request.

## Review: CHANGES REQUIRED before any paid request (9 Dec 03:40; `review-20261209-step5-dev-blind-claude` @ b85e5b94, verdict @ 6c24484f)
Passing: blinding/freeze order, train/dev-only labels, key handling (never on disk), budget check per attempt, prompt parity with Exp 1.
Fix on the task branch (no paid request until re-reviewed):
- **B1 (blocking):** a non-retryable HTTP 4xx must stop collection with no freeze (protocol §4): write `RUN_STOPPED.json` and exit without a
  terminal row; resume and `freeze` refuse such runs; flip `test_nonretryable_http_failure_is_terminal_and_can_freeze`.
- **M1:** write an fsynced "pending" attempt record before each send; charge a dangling reservation on resume; convert any exception after
  the send (IncompleteRead, UnicodeDecodeError, malformed 200 body/usage) into a transport failure or `invalid_output`; never exceed the
  two-attempt cap.
- **M2:** suppress public-summary sums/means for cells with fewer than k rows (state k in the protocol; add a test) so no single row's
  label-derived value can be reconstructed.
- **M3 (protocol text):** state that the ±0.001 tolerance and 1024-token cap are kept knowingly despite Exp 1's ≈30 % invalid outputs, and
  pre-declare how low coverage will be read. (Any label-free train-input smoke would amend the "no train row sent" rule → author decision.)
- Minors m1 (smoke cost across runs), m3 (scorer code-hash check vs freeze), m4 (automatic Kev-4B reference check), m5 (verify
  completion_tokens includes reasoning against the dashboard after the smoke); rerun the full suite on the final commit (m2).
The paid run still needs the author's model ID, endpoint/region, currency and cap, and `STEP_API_KEY` on the run host.

## Recheck (9 Dec 04:45; `review-20261209-step5-recheck-claude` @ f0674c9e: CHANGES REQUIRED (narrow) @ 6252e706)
B1, M1, M3 and minors m1/m3/m4/m5 verified fixed; full suite at 6252e706 vs base: no branch-only failure (reviewer's own run).
Coordinator decision on **R1 (small-cell leak by subtraction): option (a)** — do not weaken §6. Implement complementary suppression: when a
partition has a hidden cell, also suppress enough other cells (or the pooled value) so that no hidden cell with < 5 rows can be recovered
by subtraction from published cells and pooled totals; add tests for the reviewer's probes p5b (single disagreeing row recovered from the
pooled net utility) and p5c (single-row task recovered from pooled RPS) and fix the unit-test fixture shape. Also: m-new-1 (pending marker
and malformed-reply handling in `smoke`), m-new-2 (freeze refuses a ledger with a refused 3xx), and correct the preparation record's test
counts and full-suite citation (NIT). The scorer code is hash-bound from `infer` onward, so this must land before any paid `infer`.
Then: re-review; config hash check (f62c8fb1…); author confirms `STEP_API_KEY` is set on deepthought; then the reviewed commands.

## Recheck 2 (9 Dec 06:10; `review-20261209-step5-recheck2-claude` @ ec016c7e: CHANGES REQUIRED (narrow) @ 65e36c55)
m-new-1 and m-new-2 fixed. **R1 still open across partitions:** the decision values split the same rows by task (7) and by direction (5);
publishing one full split undoes suppression in the other (reviewer's p5b-joint / p5c-joint recover a hidden 1-row cell exactly). Fix:
1. one flag per comparison: `hide_decision = _needs_complement(decision_tasks) or _needs_complement(directions)`;
2. when set, suppress the decision pooled and equal-task values, every decision task cell, and `net_runs`/`retained_gain`/`net_utility` of
   every direction group (row counts may stay);
3. add p5b-joint and p5c-joint tests (the current p5b test only checks the pooled value).
Also: smoke marker — refuse when an orphaned pending marker exists for a different `--out` (or document same-`--out` re-runs); §6 wording:
"per-task cells" in the nested-comparisons paragraph and qualify the lead sentence (cross-comparison per-task residual accepted as
disclosed); update `OFFLINE_PREPARATION.md` (true counts 45 Step5 / 71 focused; post-fix full suite; remove "no remaining blocking").
Then re-review; the reviewed SHA becomes PYTHONPATH for the paid run.

## Recheck 3 (9 Dec 07:40; `review-20261209-step5-recheck3-claude` @ 8de2a994: CHANGES REQUIRED (narrow) @ 5d7e7c10)
Within-comparison suppression verified. **R1 still open across comparisons:** on shared rows `U(step5,mean) = U(step5,kev) + U(kev,mean)`,
so a fully suppressed comparison is recoverable from the other two (probe p9). Coordinator decision (no §6 weakening):
1. one decision-suppression flag **per scope**: if any comparison in `full_181` (incl. the reference) would hide its decision values, hide
   the decision values of **all** comparisons in that scope; same for `qwen4_124`;
2. add p9 as a test;
3. **end the whack-a-mole with a general guard + test:** before writing the public summary, express every published decision/RPS value as
   a linear combination of per-row quantities and check (rank/least-squares) that no single row's value — and no hidden cell with < 5 rows —
   lies in the span of the published values (excluding only the disclosed per-task cross-comparison residual); refuse to publish otherwise.
   If that is impractical, publish decision values only at pooled level per scope with no task/direction breakdown and say so in §6.
Also qualify the §6 lead sentence and cite a full suite at the final tip. Then recheck 4.

## Recheck 4 (9 Dec 08:40; `review-20261209-step5-recheck4-claude` @ d3dfffbf: CHANGES REQUIRED (narrow) @ 669e3ec8)
p9 and earlier probes closed; **new p11:** agree rows contribute structural zeros, so a published ≥5-row decision cell can depend on 1–4
rows and counts identify them (5 exact single-row gains recovered). Coordinator decision: **option (b), minimal decision publication**:
1. public summary publishes per comparison only the counts and the pooled `net_utility` with its interval;
2. only when ≥ 5 rows have exactly one arm keeping, both in that comparison and in the derived contrast within the scope; otherwise hide
   decisions for the whole scope;
3. move decision task cells, decision equal-task value, direction value fields and `candidate_gain` to the private score only;
4. keep RPS publication as is; add p11 (and keep p9) as tests;
5. drop the linear-span claim from the docstring and §6; qualify the §6 lead sentence to what (b) actually guarantees.
Then a final recheck; the reviewed SHA is the paid-run PYTHONPATH.

## Recheck 5 (9 Dec 09:40; `review-20261209-step5-recheck5-claude` @ b5fc70ba: CHANGES REQUIRED, 1 BLOCKING + 1 MAJOR @ 92203e0c)
- **BLOCKING p0:** `public_summary` crashes on real scorer output — `_net_utility_ci` expects a 2×3 interval but `_estimate` returns 3×2.
  Fix: read `[ci95[2][0], ci95[2][1]]`; correct the hand-built fixtures (test ~L670); **add an end-to-end test that runs real
  `score_rosters` output with qualifying decisions through `public_summary` and the guard** (no hand-built intervals).
- **MAJOR p12/p13 (remainders across different row sets). Coordinator decision: option (ii), publish less:** pooled decision values only
  for full_181 `step5_vs_train_mean` and `step5_vs_kev-4b` (same row set), gated on the supports of c1, c2, c1−c2 and c1+c2 (each ≥ 5
  rows with nonzero contribution); keep the reference and all qwen4_124 decision values private. Add p12 and p13 as tests.
Then the final recheck. The reviewed SHA becomes PYTHONPATH for the paid run.

## Recheck 6 (9 Dec 10:40; `review-20261209-step5-recheck6-claude` @ 221471fd: CHANGES REQUIRED (one-function fix) @ 37e8a792)
p0, p12, p13 and every earlier probe closed; nothing outside the public summary changed. **One MAJOR left, p14:** `_derived_decision_support`
counts shared rows where net utility differs, but the leak runs through the gain coefficient. Fix exactly:
1. count shared rows where the **right arm's actual keep (run AND keep)** differs between the two `rows_private` lists (Kev-4B vs train
   mean on the shared rows); require ≥ 5;
2. drop the c1+c2 check (implied) or compute it the same way;
3. add a p14 test (train mean never runs; Kev-4B runs+keeps on 1 row and runs-without-keep on 4; Step5 runs+keeps on 8 → must suppress);
4. §6: "gain-coefficient (actual-keep) supports".
With c1, c2 and c1−c2 all checked at the gain level this gives the exact ≥ 5-row guarantee for both published values. Then recheck 7.

## ACCEPTED (9 Dec 11:40; `review-20261209-step5-recheck7-claude` @ fbfdfe3e: ACCEPTED @ 7d77b4de)
Cleared to run once both operational gates pass, with PYTHONPATH = a clean detached checkout of
`7d77b4de3410daa6b5658b3b0f36f4c6783ea5e6` (do not modify it between infer, freeze and score):
1. `sha256sum` of `/ceph/dwong/qwen4_20261206/step5-config-cn-20261209.json` = `f62c8fb1661a540ba1605921e1a462d6bb461c0791b21221bf39626d98d1ecbf`;
2. `STEP_API_KEY` present in the deepthought process (`python3 -c 'import os; print(bool(os.environ.get("STEP_API_KEY")))'` → True;
   never echo/read/copy the key). **It was absent at your last check — the author sets it; check again each round and report.**
When both pass, run exactly the review's command sequence (audit → estimate → smoke (+ §9 dashboard check) → infer → freeze →
FREEZE.json sha to the coordinator for independent acceptance → score with the accepted freeze sha). Report after smoke, after freeze, and
after score (public summary only; quote `reference_check.ok` and the disclosed RPS residual). Never take Ada or the deepthought capacity the
D.3b terminal audit needs.

## Author update (9 Dec 18:40) — endpoint change + key placed
Author: "STEP_API_KEY建好了, 在/home/dwong下面，model name是step-5， url is https://co.air-outer.com/v1".
1. **Key:** never read, cat, grep, print or copy any file holding the key. Check only presence in the run shell:
   `bash -lc 'python3 -c "import os; print(bool(os.environ.get(\"STEP_API_KEY\")))"'` (and the non-login shell). If it is not visible that
   way, report — the coordinator will ask the author for the exact file and permission to load it into the run shell without displaying it.
2. **New config (author's endpoint):** copy the reviewed config to `/ceph/dwong/qwen4_20261206/step5-config-air-outer-20261209.json`,
   changing ONLY `endpoint` to `https://co.air-outer.com/v1` (`requested_model` stays `step-5`; reasoning, max_tokens, temperature, top_p,
   timeout, attempts, currency, cap and prices unchanged). Record its sha256. Amend protocol §1 on a branch quoting the author and the new
   config hash (docs only; code unchanged at 7d77b4de). The code refuses redirects and checks the returned model ID — report exactly what
   the endpoint returns.
3. **Run up to and including the smoke only** (with PYTHONPATH = clean checkout of 7d77b4de and the new config): `audit`, `estimate`,
   `smoke --allow-paid`. Report the smoke receipt (status, returned model ID, usage, computed cost) — **then HOLD**. The author compares the
   relay's billed amount with the receipt (§9 dashboard check; the cap assumes StepFun list prices). `infer` only after the coordinator
   posts the author's confirmation.

## Key location given by the author (9 Dec 19:10) — load into the run shell only
The author showed the key file at `/home/dwong/STEP_API_KEY` on deepthought (in reply to the coordinator's request for the file and
permission to load it). Rules: never display, print, log, copy, grep-with-output, or commit its contents; never put it in a receipt,
report, tmux scrollback or command line argument. Report only `stat -c '%a %U' /home/dwong/STEP_API_KEY` (mode/owner) — if mode is wider
than 600, report it (the author will chmod). Load it into the environment of the Step5 run shell only, without echo, e.g.:
```
if grep -q '^STEP_API_KEY=' /home/dwong/STEP_API_KEY; then set -a; . /home/dwong/STEP_API_KEY; set +a
else STEP_API_KEY="$(tr -d '\r\n' < /home/dwong/STEP_API_KEY)"; export STEP_API_KEY; fi
python3 -c 'import os; print(bool(os.environ.get("STEP_API_KEY")))'
```
(run with `set +x`; no history if interactive). Then, with PYTHONPATH = the clean 7d77b4de checkout and the relay config `c52a8902…`, run
**smoke only** (`smoke --config <relay config> --out <fresh>/step5-smoke-1.json --allow-paid`) and report the receipt: status, returned model
ID, usage tokens, computed cost (no key, no prompt/response text). **Then HOLD** for the author's billing check; `infer` only after the
coordinator posts it.

## /ceph/dwong out of quota (Compute 154, 9 Dec 19:44Z) — Step5 output location
Write all Step5 outputs (smoke/infer/freeze/score receipts, logs) to a fresh dir on a writable filesystem (`/work/dwong/...` or
`/ceph/srv/dwong/paperb/...`), never into the over-quota `/ceph/dwong`. Reading the existing config/checkout there is fine. Before the
smoke, confirm the output dir is writable and has ≥ 1 GiB free; record the path in the receipt section. Nothing in /ceph/dwong is deleted.

## Author: key file chmod 600 done (10 Dec)
Author: "chmod 600 /home/dwong/STEP_API_KEY执行好了". Verify mode 600 with `stat` only, then load the key into the Step5 run shell per the
rule above (never display), run **smoke only** into `/work/dwong/step5_20261209/`, report the receipt (status, returned model ID, usage,
computed cost) and HOLD for the author's billing check.

## AUTHOR BILLING CHECK CONFIRMED (10 Dec) — infer cleared
Author: "Step5 扣费核对一致，可以跑推理". Proceed in the reviewed order, same clean checkout 7d77b4de, relay config `c52a8902…`, key loaded
into the run shell only (never displayed), outputs under `/work/dwong/step5_20261209/`:
`infer --allow-paid` (cap CNY 30; the code enforces it; worst case ≈ CNY 13.77) → `freeze` → **report FREEZE.json hash + receipt summary
(requests, tokens, cost, served model, any refusals/retries) and STOP** for the independent FREEZE.json acceptance. `score` (label read)
only after the coordinator posts that acceptance. On any cap hit, model-ID mismatch, redirect or transport refusal: stop and report; no
manual retry outside the code. Do not run Step5 on a D.3b host/GPU path that would compete with the D.3b `finish` (Step5 is API-only).

## FREEZE.json ACCEPTED (coordinator posts, 10 Dec) — run `score` once
Review `review-20261210-step5-freeze-claude` @ d4c38f27: ACCEPTED WITH CONDITIONS @ 3447f499; accepted FREEZE sha256
**`5cdb43dc53fe7fe81ef0cc666f335e41e2f9d7ba79a6b73871a4610e8221f395`**. Run exactly once, from the clean 7d77b4de checkout (status empty,
HEAD 7d77b4de3410daa6b5658b3b0f36f4c6783ea5e6), output paths must not exist yet:
```
export PYTHONPATH=<clean 7d77b4de checkout>
/ceph/dwong/r1_prepare_20261025/venv/bin/python3 -m r1.c3.train.step5_dev_blind score \
  --roster /ceph/dwong/qwen4_20261206/roster-decision-20261207 \
  --run-dir /work/dwong/step5_20261209/run-infer-20261210a \
  --freeze-sha256 5cdb43dc53fe7fe81ef0cc666f335e41e2f9d7ba79a6b73871a4610e8221f395 \
  --release-root /work/dwong/s2_release_20261122/release_sweep2_traindev_v2 \
  --qwen4 /ceph/dwong/qwen4_20261206/preds/pred-qwen4-dev.jsonl \
  --kev4b /ceph/dwong/qwen4_20261206/scoring-inputs/pred-kev-4b-dev.jsonl \
  --out /work/dwong/step5_20261209/step5-score-private-20261210a.json \
  --public-out /work/dwong/step5_20261209/step5-score-public-20261210a.json
```
(If that interpreter is not the one `infer` used, use the same interpreter as `infer` and record it.) Commit ONLY the public JSON + the
printed `scored` line + `reference_check.ok` on a new branch; the private score stays on the data host. C2: state in the readout whether
`completion_tokens` includes reasoning tokens, or "unknown through the relay". Protocol §5: after scores are visible, no prompt/model/
decoding/roster/prediction change and no row re-run. No interpretation in the report.

## Score record ACCEPTED WITH CONDITIONS (10 Dec; `review-20261210-step5-score-claude` @ 18ce34dc) @ c1924699 — public 7411ced8
**S1 (record correction, docs only, new commit on the score branch, no force):** replace the attempt-a sentence with: "attempt a loaded and
hash-verified the roster train/dev target files, then stopped at the D8 check in `release.open_partition` before opening the Sweep 2 label
partition; nothing was computed, displayed or written." Commit attempt a's stderr (no values). Do not touch the public JSON or rerun
anything. Report the new tip; the coordinator then merges the Step5 record (amendment 660bb7be + freeze 3447f499 + reviews + score) to main.

## DONE (10 Dec) — Step5 record on main 21f7051a
Relay amendment 660bb7be (C1) + freeze 3447f499 + freeze review d4c38f27 + score c1924699/S1 91a9082e + score review 18ce34dc merged;
public score 7411ced8. Readout relayed to the author. Protocol §5 in force: no prompt/model/decoding/roster/prediction change and no row
re-run. Card closed.
