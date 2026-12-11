# Tier-E review: Paper B theory diagnostics inventory (writer/20261210-02)

Code-Commit: 09634f7383971e49276c6caead6cbcd50a1d65a3
Verdict: ACCEPTED WITH CONDITIONS

Reviewer: independent tier-E (Claude), AI-assisted. Fresh clone of `dowlingwong/Agent_paper_B` and
`dowlingwong/paper_B_manuscript`; no credential files, no label rows, no test or evaluation data were opened.
Only committed code, receipts (metadata), PLAN rows, reports and LaTeX were read.

Under review: `docs/r1/proposals/PAPER_B_THEORY_DIAGNOSTICS_INVENTORY_20261210.md` @ `09634f73`
(sha256 `4165ed1d286d4723335a5b16a211dd1e39bada0182c91e8acd36eb8822773e13`, verified), the single file the branch
adds on top of main `76533ec88`. Card: `tasks/writer/20261210-02-theory-diagnostics-inventory.md` on
`coord/coordinator`. Report: `reports/20261210-02-theory-diagnostics-inventory.md` on `coord/writer`.
Line numbers below refer to the inventory at `09634f73` unless another file is named.

## Summary

The inventory covers exactly the five checks the manuscript appendix plans, gives every requested field per
check, keeps the two prioritized analyses on released P3 train/dev labels with instance-level splits, and frames
everything as descriptive diagnostics. Every spot-checked count, hash, path and field name is true at
`76533ec88`. It is not yet runnable by Local without design choices: the resampling unit is undefined, the
"adds value" reading and multiplicity are not fixed, the dev-only populations leave three P3 instances per node
for a cluster bootstrap, and the ledger inputs needed for full prefixes are not pinned. These are fixable in a
coordinator addendum to the Local card; none requires new data access.

## (1) Coverage of the five checks and data permissions

Manuscript appendix (`sections/appendix.tex` L496–L506 at `0e910ea0`, identical text at manuscript `main`
and `writer-20261210-01-d3b-esyn-manuscript` @ `1beeae65`, L498–L506) lists: display audit, duplicate
re-proposals, masking test for (NI), residuals within an incumbent spell, interaction of edits.
`canon/PAPER_B_PLAN.md` L86–L89 and runbook §2 P1 row (L66) name the same review and the same two priorities.
The inventory table (L9–L15) has exactly these five, in order, each with source/population, coverage/method,
uncertainty and status. PASS.

Permissions and data boundary:

- Checks 3, 4, 5 read the two `label_block.traindev.jsonl` partitions released under
  R1-S2-LABELS-TRAINDEV-RELEASE (PLAN.md L1399), with source rows R1-SWEEP1-RELEASE-COMPAT (L1463) and
  R1-SWEEP2-LABELS-FREEZE (L1451), via the receipted reader `r1.c3.release.traindev_labels` (release.py L870).
  The allowlist (L21) excludes sealed originals, test labels, evaluation values and re-audits. The runbook
  work order (L56–L57) allows "authorized development data for design work". Authorized.
- No check reads test labels or evaluation values. PASS.
- Checks 1 and 2 cite no PLAN row (L11–L12: "authorized no-memory logs", "authorized ... proposal ledgers")
  and do not say whether test-instance campaigns are included (finding F6).

## (2) Precision and leakage of the two prioritized analyses

Leakage controls that are correct as written: fit on P3 train and score on P3 dev within each sweep (L35); P3 is
an instance-level split shared by both sources (prereg PRE-SPLIT), so both memory modes and twin rows of an
instance stay on one side; the proposal view excludes incumbent reconstruction, keep status, execution/success
flags, actual work charged and anything outcome-derived (L37); the augmented view adds only earlier,
causally available `delta_hat / sigma_node` and presence masks (L38); fixed learner and penalty, no
dev-driven tuning (L35); flag and score-restrict exact candidate/incumbent pairs seen in train (L39);
perturbation tests (L41). Priority 2 uses no fitted model, defines spells, boundary pairs and lag-one
adjacency precisely (L47), and fixes seeds, weights and estimability rules (L49).

Open design choices are listed as findings F1–F5.

## (3) Spot-checks of factual claims at main 76533ec88 (all true)

| Claim (inventory line) | Evidence |
|---|---|
| Sweep 1 receipt sha256 `f06e37a9…` (L28) | `shasum` of `docs/r1/reports/release_20261122/RECEIPT_sweep1_traindev.json` |
| Sweep 2 v2 receipt sha256 `de95b218…` (L29) | `shasum` of `RECEIPT_sweep2_traindev_v2.json` |
| Released artifact sha256 `6a6327a3…`, `7487b627…` (L28–L29) | receipts' `outputs["label_block.traindev.jsonl"]` |
| 593 train / 276 dev; 850 train / 422 dev (L28–L29) | receipts' `counts.label_rows`; `label_kinds` are all `audit` (no rule-no-op rows in either block) |
| Row ids R1-S2-LABELS-TRAINDEV-RELEASE, stage `traindev`, tier T0 (L28–L29) | receipts' `row_id`, `stage`, `tier`; PLAN.md L1399, L1451, L1463 |
| Sweep 1 has 4,999 proposal-table rows (L31) | `docs/r1/reports/b2_audit_20261119/REPORT.md` L69; PLAN.md L1463; receipt `counts` 1725 eligible + 3274 duplicates |
| Sweep 2 has 5,760 trials (L31) | `docs/r1/reports/sweep2_20261116/SWEEP2_REPORT_20261121.md` L33, L48 |
| Reader `r1.c3.release.traindev_labels`, file `label_block.traindev.jsonl` (L21) | `r1/c3/release.py` L107, L870–L874 |
| `delta_label`, `sigma_node`; label = mean of five paired measurements (L23) | `r1/c3/audit.py` L1040–L1047 (`seeds DEFAULT_SEEDS[:5]`, `k_label: 5`); receipts' `label_seeds` 7001–7005 |
| `proposal_id`, `budget_index`, `sigma_node`, `candidate_hash`, `incumbent_hash` (L22, L23) | `r1/c3/dataset.py` L573–L578 |
| `delta_hat`, decision field (L38, L45) | `r1/c3/features.py` L550–L552 (`delta_hat = delta_vs_best`) |
| Seven primary T0 nodes, `openml_wdbc` as sensitivity (L23) | prereg R1-S2C3B-WDBC (`C3_SWEEP2_ANALYSIS_PREREG_20261121.md` L17) |
| Appendix link `appendix.tex#L496-L506` @ `0e910ea0` (L5) | commit exists, is an ancestor of manuscript main; lines hold the five checks |
| All relative links (L5, L17, L31), anchors `#when-one-step-decisions-suffice`, `#current-work-order-10-december`, `#measurement-a--fresh-audits-of-sweep-1-incumbents` | files exist; headings present |

One claim could not be sourced: "Sweep 1 lacks complete call-by-call reconstruction" (L11) (finding F9).

## (4) Framing

Nothing is framed as a confirmatory result. The inventory states that no diagnostic was calculated (L55),
that a P1 gain "cannot identify the effect of replacing the deployed controller or establish NI" (L41), and that
P2 correlations are "diagnostics of model adequacy" with the audit-mean component unidentifiable (L51). This is
consistent with, and slightly more cautious than, the appendix's "evidence against (NI)" wording. PASS.

## Findings

| ID | Severity | Location | Finding |
|---|---|---|---|
| F1 | Major | L39, L45, L49 | **Three dev clusters per node.** Under PRE-SPLIT each T0 node has 18 instances split 9 test : 3 dev : 6 train, so both analyses evaluate on 3 dev instances per node (21 per sweep over the seven primary nodes). P1's bootstrap resamples roots "within node" and P2's is "stratified by node"; a percentile bootstrap with 3 clusters per stratum understates variance (roughly by the factor (n−1)/n = 2/3) and node-level intervals are close to meaningless. The support threshold "at least two dev roots" (L39, L49) does not address this. P2 fits no model, yet it is restricted to P3 dev (L45) without reason; train + dev would give 9 instances per node. |
| F2 | Major | L39–L41, L49 | **No reading rule and no multiplicity statement.** The card asks what counts as "adds value". The inventory says "positive paired improvement supports" and "a wide interval leaves the comparison unresolved" but never fixes the primary estimand (per-sweep pooled? which sweep?), the criterion (e.g. lower 95% bound > 0), or how the two sources, node and mode strata, row-weighted, unseen-pair, `openml_wdbc`, lag-two and distinct-candidate sensitivities are treated for multiplicity. P2 likewise gives no reading for the within-minus-boundary difference. |
| F3 | Minor | L13, L14, L22, L39, L49 | **"Root" is undefined.** In this repo a root is a campaign root ledger (`roots/<inst>.json`, one per instance and memory mode; `dataset.py` L118, L145), while L22 ("both memory modes of a root stay together") implies the P3 instance. "Rows and roots by sweep, node and mode" (L13) reads as campaigns. The resampling unit must be stated. |
| F4 | Minor | L37 | **Proposal-view encoding not fully specified.** "Current proposal position" is undefined (attempt ordinal in the ledger vs `budget_index`; `budget_index` counts charged runs and so depends on validity/failure outcomes). Token namespaces/templates for the hasher, whether position is a token or a scaled continuous input, and which continuous inputs are standardized are left to the implementer. |
| F5 | Minor | L21–L22, L47 | **Inputs not pinned; table alone cannot give full prefixes.** The receipts bind the proposal tables (`integrity.completion.proposals_sha256`: sweep 1 `b713c42338c4…`, sweep 2 `379b17ca0783…`), which the inventory does not cite. Those tables drop skipped/invalid trials (`features.py` L540–L542; sweep 2 had 460 failed trials), so the full prior ledger the inventory requires (L22) and the "original proposal indices differing by one" adjacency (L47) need raw root ledgers. Whether these are reachable outside `r1_sealed`/sealed chunk paths (`analysis_guard.refuse_sealed`) is not established; the inventory leaves path resolution to Local with a blocker rule. |
| F6 | Minor | L11–L12 | **Checks 1 and 2 cite no authority and leave the test-instance question open.** Sweep-2 proposal tables are open under R1-BX-D8-CONFIRM (PLAN.md L1268, "Sweep-2 label tables may be analysed from this row on") with PRE-STAGE A locking only labels and evaluation values; the sweep-1 frozen index is unguarded (`analysis_guard.py` L18–L19). Both checks are label-free, but they would read search-time outcomes of test-instance campaigns if all campaigns are included. Not blocking for P1/P2. |
| F7 | Minor | L13, L33–L41 | **Existing code not mentioned.** `r1/c3/ni_masking.py` is an earlier, reviewed implementation of check 3 (T4_PROP10 revision) and `r1/c3/duplicate_report.py` already counts within-campaign duplicates for check 2. `ni_masking.py` scores against the evaluation-half soft label (`soft_eval`, seeds 7006–7010; L19–L23, L116–L130 there), which stays sealed until the test release, and its retained C3 features still depend on results. Local must not run it as-is; the inventory should say so and note the deliberate design change. |
| F8 | Low | L11 | "Sweep 1 lacks complete call-by-call reconstruction" has no cited source; none of the linked reports states it. |
| F9 | Low | — | **Firewall with A4.** A4's supplementary freeze or signed omission is still pending (runbook P0, L61). Dev-label diagnostics, especially P1 (does outcome history help a forecaster), should not inform A4 arm specification or selection before that freeze. |
| F10 | Low | L23 | `sigma_node` is recorded both in the label row (`soft_parameters.sigma_node`) and in the proposal table; the inventory should require their equality at the join rather than choose one silently. |

## Conditions for handing the two analyses to Local

These can be met by a coordinator addendum in the Local card (no re-review of the inventory needed if the
addendum is reviewed with the card):

1. **Resampling unit (F3).** State that the unit is the P3 instance id `<node>__s<seed>`, carrying both memory
   modes, all its rows, pairs and spells. No pooled interval across sweeps; if one is ever added, twin instances
   of the two sources are resampled jointly.
2. **Small-cluster choice (F1).** Fix one before Local starts: (a) P1 primary by instance-grouped cross-fitting
   over the 9 P3 train + dev instances per node (fixed hash fold assignment, same recipe, no tuning), with
   train→dev as the stated sensitivity, and P2 primary on train + dev; or (b) keep train→dev and dev-only, report
   intervals as approximate with the cluster count beside each, drop node-level intervals, and pool only. Either
   way state the expected cluster counts (3 or 9 per node, 21 or 63 per sweep).
3. **Reading rule and multiplicity (F2).** Declare per analysis one primary estimand (recommend: the equal-node
   pooled summary over the seven primary nodes, reported for each sweep, both shown, no combined verdict) and
   the reading "improvement beyond estimation error" = lower 95% percentile bound > 0 for P1, and for P2 the
   within-spell correlation and the within-minus-boundary difference with their intervals. Everything else
   (per-sweep second source, nodes, modes, row-weighted, unseen pairs, `openml_wdbc`, lag-two, distinct-candidate,
   covariance) is descriptive, unadjusted, and labelled as such.
4. **Inputs (F5, F10).** Name the proposal tables by the receipts' `proposals_sha256` and the raw root-ledger
   sources (paths, index sha256 `812468e2…` for sweep 1, `b4697c49…` for sweep 2) with their authority. Local's
   first step is a label-free preflight reporting, per source, whether full chronological ledgers are readable
   outside sealed paths; if not, the table-only fallback (prefix = table rows plus explicit gap markers where
   `budget_index` jumps) is used and its losses reported, rather than chosen ad hoc. Require `sigma_node`
   equality between label row and table row.
5. **Encoding (F4).** Define position as the ordinal of the manager proposal attempt in the original ledger
   (not `budget_index`), and enumerate the hashed token templates (e.g. `slot{k}:symbol=…`,
   `slot{k}:value=…`, `cur:symbol=…`, `node=…`, `mode=…`) and the continuous inputs that are standardized.
6. **Existing code (F7).** State that `r1/c3/ni_masking.py` is not to be run (it reads evaluation-half values)
   and that P1 replaces it for this unit; `duplicate_report.py` may be reused for check 2 later.
7. **Firewall (F9).** Diagnostic outputs go to the coordinator and Writer only and are not used in A4 arm
   specification or selection before the A4 supplementary freeze or signed omission is recorded.

Checks 1, 2 and 5 stay pending as separate units; before they are carded, add the authority citation and the
test-instance scope (F6).

FINAL VERDICT: ACCEPTED WITH CONDITIONS @ 09634f7383971e49276c6caead6cbcd50a1d65a3
