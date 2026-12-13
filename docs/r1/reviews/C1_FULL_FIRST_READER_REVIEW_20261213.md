# C1 full read — independent first-reader review (13 Dec 2026)

**Reviewer.** Claude (AI-assisted, independent first reader), at the coordinator's request under PLAN §10
R1-C1-CHAIN-REBIND and R1-COORDINATOR-PROTECTED-AUTHORITY. **Object.** Branch `c1-20261213-full` @
`2524a07f7ece8fd938633e5b3ff5e5d609a7ad07`, `docs/r1/reports/c1_full_20261213/attempt-02/`. Compute's report:
`coord/compute` @ `d054058b1` (`reports/20261213-09-c1-full-read-attempt-02.md`). **Governing text** (read on
`origin/main` `db57e6ef3`, rows unchanged at `4bc6d8b2b`): PLAN §10 R1-SUBMISSION-MIN, R1-POSTFREEZE-READS-CHOICES,
R1-POSTFREEZE-C1-UNIT5-CONFIRM, R1-C1-CHAIN-REBIND, R1-C1-CHECKOUT-PLAN-SYNC, R1-C1-PHASE-B-ATTEMPT-2; amendment
`authorizations/C3_SWEEP2_PREREG_AMENDMENT_POSTFREEZE_20261123.md` (sha256 `ef35a349…8a51`) A§7, A§10, A§12 items
1–9 and 14; `proposals/C3_GATE_C1_READ_EXECUTION_PLAN_20261212.md` §4; the rebind draft
`proposals/C1_CHAIN_REBIND_DRAFT_20261213.md` §5 (branch `local-20261213-14-c1-rebind-row-final`);
`canon/PAPER_B_PLAN.md`; code `r1/c3/c1_rates.py` at `63824c96` (schema `r1_c3_c1_rates/v1`).

**Scope kept.** I read the C1 result files with `git show` only, modified nothing on the result branch, ran nothing
on a server and opened no other sealed, test or label file. The values below are copied from `c1_rates.json`
(rounded to three decimals for display; the counts are exact).

## Verdict

**Integrity: VALID.** The file hash, the manifests, the code and input pins, the schema, the denominators, the
coverage and the chain eligibility all check. I found no NaN, no infinite or null rate, no zero denominator, no rate
or interval outside [0, 1], no dropped bootstrap resample and no coverage below 100 %. Four presentation and process
items need the coordinator's attention before publication (§5). None of them changes a value.

## 1. Hashes and manifests

| Check | Result |
|---|---|
| `c1_rates.json` sha256 (from `git show`) | `736b67fc338f32ae9838df37263085df7e08a1b3f550fbcfd09c9f0f10619dcd`. This equals the brief, `SHA256SUMS`, `run_record.json`, the CLI summary line and PLAN R1-C1-PHASE-B-ATTEMPT-2. |
| `SHA256SUMS` (the code's own manifest, one line) | Matches `c1_rates.json`. `sha256sums-check.txt` reads `c1_rates.json: OK`. |
| `SHA256SUMS.report` (operator manifest) | Matches all eight files on the branch: binding `dc8d4bd9…`, dry-run `354f5f99…`, driver `4a8c028a…`, run record `f912f9fe…`, `SHA256SUMS` `e716a282…`, check `cd59f8f3…`, status `17dd0128…`. The ninth entry, `analyze.log` `72b6b824…`, **is not on the branch** (see §5 item 1). Its bytes are on `coord/compute` as `evidence/analyze-attempt2-cont.log`, with the same sha256. |
| Code | `code_sha256` `b74551a4…` = `c1_rates.py` at `63824c96` = at `3e150177b` = the hash bound in R1-POSTFREEZE-C1-UNIT5-CONFIRM and R1-C1-CHAIN-REBIND. `git diff --name-only 63824c96 3e150177b` lists only `docs/r1/PLAN.md` (R1-C1-CHECKOUT-PLAN-SYNC). PLAN at `3e150177b` = PLAN at `db57e6ef3` = `d1642f07…`. |
| Amendment | `amendment_sha256` `ef35a349…` = the bytes on main. |
| Chain receipt | `chain_check_sha256` `0915d386…` = the bound file at `c980cde06:docs/r1/reports/c1_chain_rebind_20261213/attempt-02/chain_check.json`. That receipt reports pass, 576/576, 10,011 proposals and 963 kept. |
| Chain input bindings | Sweep 2 is identical to the receipt. For sweep 1, only `ledger_git_bindings.*.commit` changed (`63824c96` → `3e150177b`). All 288 blob ids, all 288 ledger sha256s and every other key are identical. The code accepts this and the rebind row anticipated it. `chain_check.binding_sha256` = `d17f4d22…` (the chain-check binding `binding-r9.json`, as bound by R1-C1-CHAIN-REBIND). It is not the analyze binding `dc8d4bd9…`. This is expected. |
| Receipts | sweep1 traindev `f06e37a9…`, test `5cdc1989…`; sweep2 traindev `de95b218…`, test `ac08fce0…`. These equal `binding.json` and the hashes cited in PLAN. |
| Noise | `noise_summary_sha256` `3d12ce05…4310` = A§7.3's pinned source. |
| Run record | rc 0, `values_opened_by_compute: false`, interpreter and harness pins as reported, `retry: false`. The attempt-1 refusal happened in `_t0_test_release_state`, before `load_source` and therefore before any partition was opened. It is recorded on main as R1-C1-PHASE-B-ATTEMPT-2. |

## 2. Schema and anomaly validation

I validated every cell of the file against what `run_analysis`/`summarize_source` at `63824c96` write. The script
is in the reviewer's scratchpad and is not committed.

- **Top level.** All 14 keys are present: `schema` `r1_c3_c1_rates/v1`, `descriptive: true`, `mode: full`,
  `partial: false`, `release_state: released`, `assembly_fallback: null` (the only null field in the file, and correct
  for full mode), the bootstrap block (PCG64, seed 20261108, 2,000 resamples, linear quantiles, 0.025/0.975,
  "drop for that rate and count"), the audit block, `input_bindings`, `sources`, `chain_check`.
- **Seeds.** `label_seeds` 7001–7005 and `evaluation_seeds` 7006–7010 (five each), `rate_instances: all`,
  `wasted_run_instances: all`. This matches A§7.2 and rebind draft §5. The brief's "7006–7011" is the Python
  `range(7006, 7011)` notation; no seed 7011 exists or is expected.
- **Sweeps are separate.** `sources.sweep1` and `sources.sweep2` each carry eight per-node cells, a pooled
  `primary_seven` cell (no `openml_wdbc`) and a pooled `all_eight` cell. Every per-node cell carries `noise`
  (σ_node, δ_n). Each pooled numerator and denominator equals the sum of its node cells.
- **Campaigns.** 288 per sweep, 576 in total, as in the chain receipt. All 288 per sweep are chain-eligible.
  `campaigns_chain_excluded` is 0 and `left_out_campaigns` is `[]`. Per sweep there are 36 campaigns per node
  (18 instances × 2 memory modes) and 144 instances (`instances.total = audit_population =
  wasted_run_population = 144`). The primary-seven rows have 252 campaigns and 126 instances.
- **Proposals and denominators against the chain receipt and A§7.1.**
  - Sweep 1: 4,999 proposals, 3,274 duplicates and 0 no-ops, 1,725 audited, 407 kept (= FK denominator), 1,318
    discarded, 0 other decisions, 0 kept duplicates and 0 kept no-ops. There are 526 invalid ledger rows, which
    equals A§7.4's "sweep 1: 526 such rows".
  - Sweep 2: 5,012 proposals, 2,512 duplicates, 2,500 audited, 556 kept, 1,944 discarded.
  - Identities that hold in every cell: FK den + MK den = audited; Z den = audited; RB den = eligible campaigns;
    RB_keep den = FK den; WR den = total runs; wasted = no-op + duplicate + invalid runs; FK_δ numerator ≥ FK
    numerator; MK_δ numerator ≤ MK numerator.
- **Coverage.** Labels 1,725/1,725 and evaluations 1,725/1,725 (sweep 1); 2,500/2,500 and 2,500/2,500 (sweep 2).
  `label_rows_read` and `evaluation_rows_read`, which are counted independently from the partition rows, equal
  these. Ledger coverage is 288 ledger hashes per sweep in `input_bindings`. Input coverage is the table, index,
  classification (sweep 1) and receipt hashes.
- **Bootstrap.** For every rate in every cell, `used` = 2000 and `dropped` = 0. Every point value lies inside its
  interval.
- **Ranges.** FK, MK, FK_δ, MK_δ, Z and WR and their intervals lie in [0, 1]. RB and RB_keep are in σ_node units
  and are unbounded by definition.
- **Missingness flags.** The v1 schema has no separate missingness-code field. Missingness is fail-closed: the
  code refuses on any absent label or evaluation row, uncovered campaign or ledger mismatch. rc 0,
  `left_out_campaigns = []` and 100 % coverage therefore mean that nothing is missing and nothing was imputed.

## 3. Values for the author

Δ^aud is (Δ_label + Δ_evaluation)/2 over the ten fresh paired seeds. The headline threshold is 0
(R1-POSTFREEZE-READS-CHOICES). Intervals are 95 % node-stratified instance-cluster percentile bootstrap intervals
(A§7.4). The primary pooled row uses the seven primary nodes, with the eight-node value beside it (openml_wdbc is
the sensitivity node). The two sweeps have separate denominators: sweep 1 is the 7B manager and sweep 2 is the main
proposer (A§7.1). Counts are numerator/denominator.

### 3.1 Pooled rows

| Quantity | Sweep 1, primary seven | Sweep 1, all eight | Sweep 2, primary seven | Sweep 2, all eight |
|---|---|---|---|---|
| **FK** (kept, Δ^aud ≤ 0) | **0.183** [0.142, 0.225] (71/389) | 0.192 [0.153, 0.233] (78/407) | **0.362** [0.320, 0.403] (188/520) | 0.362 [0.324, 0.402] (201/556) |
| **MK** (discarded, Δ^aud > 0) | **0.106** [0.087, 0.127] (116/1090) | 0.099 [0.081, 0.117] (131/1318) | **0.364** [0.338, 0.391] (617/1695) | 0.364 [0.338, 0.392] (708/1944) |
| FK_δ (kept, Δ^aud < δ_n) | 0.365 [0.324, 0.407] (142/389) | 0.393 [0.355, 0.433] (160/407) | 0.673 [0.641, 0.705] (350/520) | 0.669 [0.639, 0.700] (372/556) |
| MK_δ (discarded, Δ^aud ≥ δ_n) | 0.036 [0.025, 0.048] (39/1090) | 0.031 [0.022, 0.042] (41/1318) | 0.103 [0.080, 0.128] (174/1695) | 0.101 [0.081, 0.124] (197/1944) |
| Z (\|Δ^aud\| < δ_n) | 0.542 [0.523, 0.561] (801/1479) | 0.581 [0.564, 0.599] (1003/1725) | 0.653 [0.631, 0.673] (1446/2215) | 0.652 [0.632, 0.670] (1630/2500) |
| **RB** (σ_node, per campaign) | **+0.425** [+0.008, +0.810] (Σ +107.03 / 252) | +0.381 [+0.017, +0.719] (Σ +109.86 / 288) | **+0.993** [+0.730, +1.271] (Σ +250.33 / 252) | +0.888 [+0.657, +1.134] (Σ +255.66 / 288) |
| RB_keep (σ_node, per keep) | +0.275 [+0.005, +0.516] (/389) | +0.270 [+0.012, +0.502] (/407) | +0.481 [+0.360, +0.615] (/520) | +0.460 [+0.346, +0.585] (/556) |
| **WR** (wasted runs) | **0.657** [0.645, 0.667] (3309/5040) | 0.651 [0.640, 0.660] (3747/5760) | **0.511** [0.500, 0.521] (2573/5040) | 0.516 [0.507, 0.526] (2972/5760) |
| WR by kind (runs) | dup 2867, invalid 442, no-op 0 | dup 3274, invalid 473, no-op 0 | dup 2181, invalid 392, no-op 0 | dup 2512, invalid 460, no-op 0 |
| Invalid rows / rows that cost no run | 491 / 49 | 526 / 53 | 423 / 31 | 496 / 36 |
| Campaigns: eligible, excluded, with keep | 252, 0, 129 | 288, 0, 142 | 252, 0, 207 | 288, 0, 229 |
| Audited / labels / evaluations | 1479 / 1479 / 1479 | 1725 / 1725 / 1725 | 2215 / 2215 / 2215 | 2500 / 2500 / 2500 |

### 3.2 Per node (point value, count, 95 % interval)

Sweep 1:

| Node | FK | MK | Z | RB | WR |
|---|---|---|---|---|---|
| digits_mlp | 0.000 (0/135) [0.00, 0.00] | 0.246 (33/134) [0.21, 0.28] | 0.104 [0.06, 0.15] | +0.64 [−1.24, +2.17] | 0.576 |
| openml_breast_w | 0.077 (2/26) [0.00, 0.17] | 0.084 (17/202) [0.03, 0.14] | 1.000 (228/228) [1.00, 1.00] | +0.12 [+0.02, +0.28] | 0.633 |
| openml_climate | 0.227 (5/22) [0.08, 0.44] | 0.035 (5/141) [0.01, 0.07] | 0.699 [0.61, 0.78] | +0.71 [+0.18, +1.47] | 0.724 |
| openml_credit_approval | 0.625 (20/32) [0.50, 0.72] | 0.175 (24/137) [0.09, 0.26] | 0.994 [0.98, 1.00] | +0.10 [+0.05, +0.16] | 0.715 |
| openml_ionosphere | 0.920 (23/25) [0.80, 1.00] | 0.041 (6/147) [0.01, 0.07] | 0.471 [0.40, 0.55] | +0.33 [+0.16, +0.53] | 0.711 |
| openml_sonar | 0.545 (18/33) [0.41, 0.67] | 0.088 (17/193) [0.04, 0.14] | 0.606 [0.56, 0.65] | +0.47 [+0.27, +0.70] | 0.636 |
| openml_wdbc (sens.) | 0.389 (7/18) [0.21, 0.53] | 0.066 (15/228) [0.03, 0.11] | 0.821 [0.78, 0.86] | +0.08 [+0.03, +0.13] | 0.608 |
| tabular_mlp | 0.026 (3/116) [0.00, 0.05] | 0.103 (14/136) [0.06, 0.15] | 0.179 [0.14, 0.23] | +0.60 [−1.45, +2.74] | 0.600 |

Sweep 2:

| Node | FK | MK | Z | RB | WR |
|---|---|---|---|---|---|
| digits_mlp | 0.077 (5/65) [0.02, 0.15] | 0.443 (139/314) [0.38, 0.51] | 0.691 [0.61, 0.75] | +0.95 [+0.66, +1.24] | 0.424 |
| openml_breast_w | 0.500 (8/16) [0.18, 0.74] | 0.225 (59/262) [0.17, 0.28] | 0.928 [0.91, 0.95] | +0.14 [+0.03, +0.29] | 0.564 |
| openml_climate | 0.580 (29/50) [0.45, 0.75] | 0.405 (92/227) [0.33, 0.48] | 0.682 [0.64, 0.72] | +3.09 [+1.42, +4.96] | 0.565 |
| openml_credit_approval | 0.376 (38/101) [0.30, 0.44] | 0.325 (64/197) [0.23, 0.43] | 0.758 [0.69, 0.80] | +0.65 [+0.38, +0.99] | 0.536 |
| openml_ionosphere | 0.576 (49/85) [0.47, 0.69] | 0.332 (68/205) [0.24, 0.42] | 0.376 [0.32, 0.43] | +0.66 [+0.38, +0.96] | 0.547 |
| openml_sonar | 0.408 (29/71) [0.31, 0.50] | 0.425 (97/228) [0.35, 0.49] | 0.381 [0.33, 0.44] | +0.82 [+0.49, +1.20] | 0.535 |
| openml_wdbc (sens.) | 0.361 (13/36) [0.21, 0.52] | 0.365 (91/249) [0.25, 0.47] | 0.646 [0.60, 0.69] | +0.15 [+0.05, +0.29] | 0.554 |
| tabular_mlp | 0.227 (30/132) [0.15, 0.31] | 0.374 (98/262) [0.31, 0.44] | 0.731 [0.69, 0.77] | +0.64 [+0.35, +0.99] | 0.403 |

δ_n is 0.002 (the floor) on digits_mlp, breast_w, credit_approval, wdbc and tabular_mlp. It is 0.0051 on climate,
0.0040 on ionosphere and 0.0034 on sonar. The file holds FK_δ, MK_δ and RB_keep per node as well. They are not
repeated here.

## 4. Plain-language reading

This reading stays within the declared readings: threshold 0 as the headline, δ_n readings and Z as secondaries, RB
as the mean of B_c over all campaigns, and every output descriptive.

1. **False keeps.** With the main proposer (sweep 2), about 36 % of the default loop's keeps had a non-positive
   increment on ten fresh paired seeds: 0.362 [0.320, 0.403] on the seven primary nodes and 0.362 on all eight.
   With the 7B manager (sweep 1), the share is about 18 %: 0.183 [0.142, 0.225]; 0.192 on all eight.
2. **Missed keeps.** In sweep 2, about 36 % of discarded audited proposals had a positive audited increment: 0.364
   [0.338, 0.391]. In sweep 1, the share is about 11 %: 0.106 [0.087, 0.127]. These are shares of discards, not of
   all proposals. Within-campaign duplicates, which make up half or more of the proposals, are in neither rate.
3. **Record bias.** In both sweeps, the incumbent's recorded gain exceeds its audited gain on average. Sweep 2:
   +0.99 σ_node per campaign [+0.73, +1.27], or +0.48 σ_node per keep [+0.36, +0.62]. Sweep 1: +0.43 σ_node per
   campaign [+0.008, +0.81], or +0.28 per keep [+0.005, +0.52]. The sweep-1 intervals lie only just above zero, and
   two sweep-1 nodes (digits_mlp, tabular_mlp) have per-node RB intervals that include zero. This is the
   selection-on-search-noise effect that `canon/PAPER_B_PLAN.md` asks C1 to quantify. It is measured here, and no
   test is declared (A§7.3: "No standard error or test enters the definitions").
4. **Wasted evaluations.** About two thirds of worker runs in sweep 1 (0.657) and about half in sweep 2 (0.511) went
   to within-campaign duplicates, invalid proposals or no-ops. Duplicates account for most of them (2,867 and 2,181
   runs on the primary nodes). No no-op occurred in either sweep.
5. **Label uncertainty.** This qualification must accompany every threshold-0 number.
   - Most audited increments lie within δ_n of zero: Z = 0.653 in sweep 2 and 0.542 in sweep 1 (primary). On
     sweep-1 breast_w (Z = 228/228) and credit_approval (Z = 0.994), essentially every audited increment lies
     within δ_n.
   - At the practical-size threshold, the pictures differ:
     - FK_δ: 0.673 of sweep-2 keeps and 0.365 of sweep-1 keeps lack an audited gain of at least δ_n.
     - MK_δ: only 0.103 and 0.036 of discards had an audited gain of at least δ_n.
   - Δ^aud is a ten-seed paired mean, and the file carries no per-proposal standard error (by design, A§7.3). The
     intervals resample instances, not audit seeds. So the threshold-0 FK and MK are partly classifications of
     increments the audit cannot distinguish from zero at the node's practical scale, and the intervals describe
     instance-to-instance variation, not label noise. The δ_n rows and Z are the declared way to show this
     (A§7.4). They should sit beside the headline, as A§10 places them.
6. **Between-sweep and sensitivity statements.** The sweeps differ in proposer and have separate denominators. The
   sweep-1 and sweep-2 intervals do not overlap for FK, MK, RB, RB_keep, WR or Z. However, a between-sweep contrast
   is not a declared C1 statistic, so the manuscript can describe the difference but should not present it as a
   test or attribute it to the proposer alone. Including openml_wdbc changes no pooled reading materially: the
   largest shift is in sweep-2 RB (+0.993 → +0.888), where wdbc's RB is +0.15. No reading here is an equivalence
   or "no effect" claim. Where an interval includes zero (the per-node RB values above), the correct statement is
   "not distinguishable from zero at this sample", not "zero".
7. **Degenerate intervals.** Some per-node intervals are [0, 0] or [1, 1]:
   - sweep-1 digits FK 0/135;
   - sweep-1 breast_w FK_δ 26/26, Z 228/228 and MK_δ 0/202;
   - sweep-1 credit_approval MK_δ 0/137;
   - sweep-1 openml_wdbc FK_δ 18/18;
   - sweep-2 breast_w FK_δ 16/16 and MK_δ 0/262.

   These are all eight such cells; no pooled cell is degenerate.

   A percentile bootstrap cannot move off a boundary count. These intervals express no uncertainty and should be
   footnoted as such in `tab:c1` and the appendix table.

### 4.1 Consistency with the published D.3 results

I checked `canon/PAPER_B_PLAN.md`'s D.3 table, `d3a_analysis_20261201/RECORD.md` and
`d3b_final_20261210/AUTHOR_TABLE.md`. I found **no inconsistency** with them.

- D.3 reports positive audited final-vs-start gains for the default rule A0: mean 0.505 σ_node over 126 D.3b-paired
  campaigns. C1 shows that the logged record overstates the audited gain (RB > 0) and that most keeps still have a
  positive audited increment (1 − FK = 0.64 in sweep 2). These fit together.
- The two measures use different populations and estimands:
  - D.3 uses new instances, one configuration of the main proposer, an 80-call cap and Y over the whole campaign.
  - C1 uses the sweep instances, both memory modes, and RB that excludes the first kept trial's own increment
    (A§7.4).

  No numerical cross-check between them is declared or should be implied.

**One point to check before C1 and D.3 numbers appear side by side.** Sweep-2 within-campaign duplicates are 2,512 of
5,012 proposals and 2,512 of 5,760 runs (43.6 %). In the D.3b author table, A0 executed 2,060 distinct
configurations in 2,520 worker runs, so at most about 18 % of runs went to repeats. Under R1-D3A-READING-B, A0's
duplicate count in D.3 is still **unmeasured**. The gap may come entirely from the different populations and
definitions:
- the sweep loop versus the D.3 harness;
- memory modes;
- `arms.is_duplicate` within a campaign versus `distinct_configs_executed`.

The manuscript should not present C1's duplicate share as A0's closed-loop duplicate share, and should explain the
difference if both appear. This is a presentation check, not an integrity finding.

## 5. For the coordinator before publishing to main

1. **`SHA256SUMS.report` references `analyze.log`, which is not in the result directory.** Before publishing, copy
   `coord/compute:reports/20261213-09-c1-full-read-attempt-02/evidence/analyze-attempt2-cont.log` (sha256
   `72b6b824…`, verified equal) into the directory as `analyze.log`. Otherwise
   `sha256sum -c SHA256SUMS.report` fails on the published copy. The alternative is to publish a corrected operator
   manifest that names the source.
2. **The logged line `fatal: not a git repository … Stopping at filesystem boundary` is benign and explained.**
   - Source: the sweep-1 compatibility replay (`sweep1_compat.rebuild_v2_table`) runs the sealed v2 builder
     (`ab79b4ce`) from a `git archive` extract in `TMPDIR`. The extract is not a repository.
   - The builder's `dataset.git_head()` calls `git rev-parse HEAD`, which prints that message to stderr. The
     function catches the failure and records `"unknown"` as provenance. The replay comparison normalises that
     provenance away.
   - The same line appears in the signed chain-check log on main
     (`docs/r1/reports/c1_chain_check_20261210/attempts/attempt-06.log`, line 1).
   - Keep the line in the run record with this explanation. It is not a refusal and touches no value.
3. **Table notes.** These should accompany the published numbers:
   - Degenerate boundary intervals (§4 item 7) are footnoted.
   - Z and the δ_n rows stand beside each threshold-0 cell.
   - The per-node `audit_rows.labels/expected_labels` counts are 100 % by construction, because they are derived
     from the validated audit set. The independent evidence is `label_rows_read`/`evaluation_rows_read` and the
     code's fail-closed refusal.
   - "missing campaigns: none (left_out_campaigns = [])" is stated explicitly, because the v1 schema has no
     separate missingness field.
4. **Wording for the brief or record.** The evaluation seeds are 7006–7010, not 7006–7011.
   `chain_check.binding_sha256` (`d17f4d22…`) differs from the analyze binding (`dc8d4bd9…`) by design. Origin/main
   has moved since the run (`4bc6d8b2b` adds R1-C1-PHASE-B-ATTEMPT-2 only). The run's PLAN pin `d1642f07…` was the
   published main at run time, as R1-C1-CHECKOUT-PLAN-SYNC requires.

No retry, alternate denominator or re-analysis is suggested or needed. The values are as the signed code wrote them.

## Manuscript check 13 Dec

**Object.** `paper_B_manuscript` branch `writer-20261213-28-c1-results` @ `5d28f3d52dbe385ac97c4280d41a03b482d17ea7`
(base `5349b60e`), from the Writer's report on `coord/writer` @ `545c7161b`. **Reference.** Research main `3f3bb7696`,
`docs/r1/reports/c1_full_20261213/attempt-02/c1_rates.json`. Its sha256 is `736b67fc…`, the file reviewed above. I
also checked the notes in `docs/r1/reports/c1_full_20261213/README.md`.

**Verdict: ACCEPT.** Three optional minors follow; none of them blocks publication.

### Numbers

I parsed the generated files and compared them with the JSON. The script is in the reviewer's scratchpad and is not
committed. Nothing is missing or contradicted.

- **`generated/c1-pooled.tex` (Table `tab:c1`).** I checked all 16 rows × 2 node sets: every count, numerator,
  denominator, estimate and interval. All match at three decimals. The record-bias count column correctly gives
  campaigns (252/288) or keeps (389/407, 520/556).
- **`generated/c1-tasks.tex` (Table `tab:c1-tasks`).** I checked 16 node rows × 8 measures, estimate and both
  interval bounds. All match the JSON at two decimals.
  - The † marks sit on exactly the eight degenerate cells and on no other cell: sweep-1 digits FK; breast_w FK_δ,
    MK_δ and Z; credit MK_δ; wdbc FK_δ; sweep-2 breast_w FK_δ and MK_δ.
  - The column order is FK, FK_δ, MK, MK_δ, Z, RB, RB_keep, WR.
- **`figures/c1.tex`.** All 12 plotted triples (sweep × FK, FK_δ, MK, MK_δ, Z, WR, primary seven) match the JSON to
  six decimals.
- **Prose.** I checked every number against the JSON and found none that disagrees.
  - `\COneHeadline` in `numbers.tex`, used in results.tex §"How often did the default rule choose well?": 18.3/36.2,
    36.5/67.3, 10.6/36.4, 3.6/10.3 and 54.2/65.3 %.
  - results.tex: wasted runs 65.7/51.1 %.
  - app_results_main.tex: the coverage paragraph (288 and 252 campaigns, none missing or excluded, 1,725 and 2,500
    audited, no kept duplicates or other decisions); 617/1,695 → 174 and 116/1,090 → 39; the δ_n values; RB
    0.425/0.993 → 0.381/0.888; "every task positive, sweep-1 digits and tabular intervals include zero"; duplicate,
    invalid and uncharged-invalid counts on seven and on eight nodes; 2,512/5,760 = 43.6 %.
  - app_design.tex: seeds 7001–7010 and the equal half weighting.

### README notes

| Note | Where it is honoured |
|---|---|
| Degenerate intervals footnoted | `tab:c1-tasks`: † with its footnote ("convey no uncertainty"). `tab:c1` note: "Eight task intervals collapse to a point … No pooled interval does." |
| Z and δ_n beside the threshold-0 cells | `tab:c1`: each FK row is followed by FK_δ and each MK row by MK_δ, with Z in every block. `tab:c1-tasks` has the same columns. Fig. `fig:c1` plots them together. The main-text headline gives the δ_n and Z shares beside FK and MK. |
| Intervals resample instances, not audit seeds | `tab:c1` note: "Resampling starts leaves audit seeds fixed." `tab:c1-tasks` footnote: "The intervals omit uncertainty from the ten audit seeds." |
| No campaigns missing | app_results_main.tex coverage paragraph. |
| No between-sweep test or equivalence claim | Same paragraph: "no between-sweep test or claim of equivalence". I found no sentence that contrasts the sweeps. |
| Sweep-2 duplicates are not the D.3 A0 repeat rate | "What consumed the wasted runs?" says the 43.6 % covers the sweep tasks and both memory modes, and that the default policy's closed-loop repeat rate "remains unmeasured". |
| Label uncertainty | results.tex: "A finite audit can misclassify these small changes." `tab:c1` note: "Small gains can change sign under a fresh audit." `tab:c1-tasks` footnote on the audit seeds. limitations.tex: "most audited edits lay close to zero". |

### Build

I ran the default layout (gate not passed) with the README `latexmk` command. Main text is **8 pages**; the Impact
Statement starts on p. 9 and the PDF has 48 pages in total. This matches the Writer's report. rc is 0, with no
overfull boxes and no undefined references. My local PDF sha256 is `a162b5a2…`, which differs from the Writer's
`cc0b85a2…`; that is expected, because local builds embed a timestamp.

### Optional minors

1. **Tie rounding.** Three exact ties in `tab:c1-tasks` are rounded half-to-even:
   - sweep-1 credit FK 0.625 → 0.62, and its upper bound 0.725 → 0.72;
   - sweep-2 tabular waste upper bound 0.425 → 0.42.

   Conventional half-up rounding would give 0.63, 0.73 and 0.43. Either is defensible. State the convention or
   regenerate with half-up rounding.
2. **`tab:app-dup` cannot be filled from `c1_rates.json`.** That table (appendix.tex, per memory mode) is still
   placeholders. `c1_rates.json` pools both memory modes and has no per-mode breakdown. Filling it needs a separate,
   authorized ledger-only computation, or the table can be dropped. The Writer's report already lists it as open.
3. **Definition of Z.** app_design.tex defines Z over K∪L. A§7.4 defines it over all audited edits A. The two are
   identical here, because there were zero other decisions, but the signed wording would be exact.
