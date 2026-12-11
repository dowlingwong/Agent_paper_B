# HPO-REF result: audit completion and the single `--hpo-ref` analysis (independent tier-E review, Claude)

**Reviewed.** `compute-20261211-round200` @ `065b7435471fb972389218f4c96f04b0aaa6bdfb`. This is the `coord/compute`
report line, with three commits:
- 200: completion, with `reports/20261211-200-capture.txt`;
- 201: A4, out of scope here;
- 202: the analysis, with `reports/20261211-202-hpo-ref-analysis.json` (= `report.json`, sha256
  `6547c2804d61038170d4f1a71502341de3e611ec0bec319979bbef7687e7267a`) and `reports/20261211-202-reproduction.json`
  (`619294f3…`).

`reports/SHA256SUMS-200` lists both, and both hash as listed. The compared files on main are
`docs/r1/reports/d3b_final_20261210/analysis.json` and `docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json`.
The worker result review is `review-20261211-hpo-completion2-result` @ `1862b3d3` (ACCEPTED WITH MINORS).

**Method.** Committed bytes only. The analysis has already run once, so reading `report.json` here is the
post-analysis review, not a pre-analysis outcome read. The HPO outcome table itself (`cdd4f29f…`) is **not
committed**, so I checked it through the receipts and through `report.json`'s inputs.

## (1) The completion followed the note's rules

The captured `stage.json` and `completion.json` show:
- `mode: audit-completion`, `completion_attempt: 2`, `checkout_mode: full`;
- `code_commit 39914c8f…`, code hashes `hpo_stage 5711c268…` and `audit efab80b2…`, note `13e3e8ab…`;
- `existing_audits 216`, `completed_audits 36`, with `completed_campaign_ids` = exactly the 18 RS and 18 SMAC3
  `tabular_mlp` IDs;
- the preserved attempt-1 pair at `2e1305fd…` / `f5c158bb…`;
- sealed manifest `672ad65f…` (29,937 entries) re-verified, STOP `4062d1c3…`, sigma equal to the seven D28 values;
- `worker_runs 5,040`, `worker_successes 5,040`, `pooled_failure_rate 0.0`, `manager_calls 0`, `audits 252`;
- `outcome_table_sha256 cdd4f29f…`, 252 rows (126 RS / 126 SMAC3), 0 non-finite;
- `SHA256SUMS.completion` 32,280/32,280.

The pre-check capture shows `git status --porcelain` with 0 lines and a non-sparse checkout (D2), and was run with
`--note` and the preserved directory (D1).

**Table order (worker minor m1).** The table's row order is the frozen builder's canonical
`(arm, node, seed, repetition)` order. It is not "plan order", but all 252 rows are present and nothing is selected
by completion order. Only the wording needs correcting (W1).

## (2) The single analysis run and the reproduction

- **The run.** Job record: one detached session, `tmux:hpo-ref-analyse-20261211a`, 01:44:36–01:44:40Z, rc 0, from
  the full clean `39914c8f5` checkout (0 status lines). It ran the frozen `d3_analysis.py` (`e10118d3…`) with:
  - the sealed D.3a table `85c28272…`;
  - the D.3b table `81be8b5a…`;
  - the signed D.3b note `3410b8dd…`;
  - rev 7 `25960536…`;
  - the HPO table `cdd4f29f…`.

  These all equal `report.json`'s `inputs`. The output was exclusive-create.
- **The reproduction, which I verified myself from the committed bytes:**
  - `report.json` is JSON-equal to the published `d3b_final_20261210/analysis.json` in `design`, `readings`,
    `families["D.3a"]`, `families["D.3b"]`, `usage["D.3a"]`, `usage["D.3b"]`, `secondary["D.3a"]` and
    `secondary["D.3b"]`.
  - `families["D.3a"]` also equals `d3a_analysis_20261201`.
  - The only other differences are additive or expected: `inputs` (the relative pre-declaration path and the
    `hpo_ref_sha256`); `reference_rows` (from `not_run` to the four rows); new `usage["HPO-REF"]` and
    `secondary["HPO-REF"]`; and `secondary.runs_to_match`, which gains `RS` and `SMAC3` keys while its nine
    existing arm entries stay equal.

  The reproduction equality therefore holds. Report 202's sentence "the only additions are `reference_rows` and
  `secondary["HPO-REF"]`" omits the additive `usage["HPO-REF"]` and `runs_to_match` entries (W2).

## (3) The four rows are computed as declared

- The status is `descriptive (R1-D3-HPO-REF; outside the Holm families; no verdict)`. No row carries
  `p_two_sided`, `p_holm`, `reject_holm` or `holm_direction`.
- Each row: `n_instances 126`, `n_nodes 7`, `df 119`, σ_node units, paired on the same instances as D.3a's A0/A2.
- **Recomputed by me from each row's `per_node` (n, mean, sd), for all four rows:**
  - the estimate equals the 126-instance mean of the paired differences (equivalently the mean of the seven node
    means, at n = 18 each);
  - `se` equals √(pooled within-node variance with 119 df / 126) to 1e-12;
  - the t-interval half-width is exactly 1.98009988 × se, the same multiplier as the D.3a family, for
    t(0.975, 119);
  - the bootstrap interval is reported alongside.

  This is the same estimator the frozen script applies to the D.3a family.
- **Report 202's table matches `report.json`** (6 d.p.):

| Contrast | Estimate | 95 % t | 95 % bootstrap |
| --- | ---: | --- | --- |
| RS − A0 | −0.209338 | [−0.655910, +0.237233] | [−0.662367, +0.177813] |
| SMAC3 − A0 | +0.053277 | [−0.329511, +0.436064] | [−0.338682, +0.395096] |
| RS − A2 | −0.169163 | [−0.615022, +0.276695] | [−0.620298, +0.220622] |
| SMAC3 − A2 | +0.093452 | [−0.272563, +0.459466] | [−0.280642, +0.421844] |

- **Heterogeneity across nodes is large.** For example, RS − A0's node means run from −2.40 (`openml_climate`,
  sd 5.93) to +1.26 (`openml_ionosphere`). The wide intervals reflect this. Any write-up should show the per-node
  means beside the pooled row.

## (4) Usage

From `usage["HPO-REF"]`, `secondary["HPO-REF"].compute_and_mechanisms` and the receipts:
- **Worker runs.** RS and SMAC3 each ran 126 campaigns × 20 = 2,520 worker runs, 5,040 in total, with 5,040
  successes and 0 failures. All campaigns ended on `worker_runs`; none ended on `proposal_cap`.
- **RS proposals.** RS made 19.0 draws per campaign, **2,394 draws**: the start run plus 19 drawn configurations,
  with 0 rule skips and 0 duplicates.
- **SMAC3 proposals.** SMAC3 made **2,520 asks**, 20.0 per campaign. Total proposals are 4,914, matching
  `stage.json`.
- **Manager usage.** LLM calls, tokens and proposer GPU-seconds are all 0.
- **CPU.**
  - Campaigns: 3.145 worker-CPU-h (attempt 2).
  - The 216 audits in the attempt-2 run: 7,090 distinct audit seed runs, about 3.94 audit seed-hours at the smoke
    rate, about 5.2 h of wall time.
  - The 36 completion audits: 0.932 audit-CPU-h.
  - Separately charged and never tabled: the attempt-1 campaign phase, 3.218 worker-CPU-h.
  - The completed work is well below the 37.5 h bound.
- **Descriptive mean Y.** RS 0.295 σ, SMAC3 0.558 σ. Campaigns with an improving keep: RS 89/126, SMAC3 122/126.
- **W3 (wording).** `usage["HPO-REF"].gpu_models` prints `["None"]`, the frozen script's string form of the null
  `gpu_model`. Report it as "no GPU".

## (5) What must reach main, and wording fixes

**What to publish.** Publish under a new `docs/r1/reports/hpo_ref_final_20261211/` with its own `SHA256SUMS`:
- the analysis output `report.json` (`6547c280…`) and `reproduction.json` (`619294f3…`);
- the HPO outcome table `outcome_table.json` (`cdd4f29f…`), which is currently only on deepthought;
- `stage.json` and `completion.json` (`3ab26844…`);
- `SHA256SUMS.completion` (`60296005…`) and `completion-cotenancy.log` (`720ac8e2…`);
- the sealed attempt-2 `run/STOP.json` (`4062d1c3…`), `run/SHA256SUMS` (`672ad65f…`) and `campaigns.json`
  (`27703690…`);
- the preserved attempt-1 pair;
- the four signed notes (`hpo_ref_20261210.md`, `…b`, `…c`, `…d`), if not already on main.

The 36 new audit directories and the per-campaign trees can stay on deepthought behind `SHA256SUMS.completion`.

**Wording fixes:**
- **W1.** Say "canonical (arm, node, seed, repetition) order", not "plan order".
- **W2.** List the additive `usage["HPO-REF"]` and `secondary.runs_to_match` RS/SMAC3 entries among the analysis
  additions.
- **W3.** Write "no GPU" for `gpu_models ["None"]`.
- **W4.** Any text should keep "descriptive; unadjusted 95 % intervals; no p-value, Holm or verdict" next to the
  numbers.

## For the author (plain numbers)

| HPO-REF reference row (σ_node units, 126 paired instances) | Estimate | 95 % interval (t) |
| --- | ---: | --- |
| Random search − A0 | −0.21 | −0.66 to +0.24 |
| SMAC3 − A0 | +0.05 | −0.33 to +0.44 |
| Random search − A2 | −0.17 | −0.62 to +0.28 |
| SMAC3 − A2 | +0.09 | −0.27 to +0.46 |

| Usage | Value |
| --- | --- |
| Campaigns | 252 (126 RS, 126 SMAC3), each 20 worker runs |
| Worker runs | 5,040, all succeeded |
| RS draws / SMAC3 asks | 2,394 / 2,520 |
| LLM calls | 0 |
| CPU | ≈3.1 h campaigns + ≈3.9 h audits (216) + 0.9 h audits (36); plus 3.2 h from the lost attempt 1; no GPU |

Descriptive only. All four intervals include zero, so neither method is distinguishable from A0 or A2 at this size.
There is no p-value and no verdict.

FINAL VERDICT: ACCEPTED WITH MINOR WORDING FIXES W1–W4 (completion receipts match the note: exactly 36 tabular_mlp audits, 216 untouched, the 29,937-entry manifest re-verified, 252-row table cdd4f29f; the single analysis at e10118d3 from the clean 39914c8f checkout reproduces the published D.3a/D.3b families, usage, secondary, readings and design exactly, as I verified; the four descriptive rows equal report.json and recompute from per_node with the declared stratified paired estimator, t(0.975, 119) and bootstrap intervals, no inference; publish report.json, reproduction.json, the outcome table and the completion receipts to main) @ 065b7435471fb972389218f4c96f04b0aaa6bdfb
