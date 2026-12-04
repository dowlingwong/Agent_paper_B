# Paper B claim-to-table sheet

Writer task `writer/20261202-01`, updated through `writer/20261204-01`.
The evidence snapshot is research `main` `055d2601e0945ed3bc337d32212c4d6821045825`.
Its published `papers/manuscript` pin is `edfb9ebb82f8adc5cf23cd90a164a994e5d6c0b1`.
The table labels and macros refer to the [companion manuscript revision][paper].
[PLAN §10][plan] and the signed notes govern release and interpretation.

## 1. Question, measurement and claim

Which control decisions raise a campaign's audited gain at the same worker-run
and manager-call caps, and by how much? D.3a gave seven arms the same 126
instances and starting configurations across seven T0 tasks. Each campaign had
up to 20 charged worker runs and 80 manager calls. A run spent on replication
counted toward the run cap, and a skipped proposal still used its manager call.
The terminal audit measured the gain of the actual final incumbent over its
start on ten common fresh seeds, then scaled that gain by the task's noise
scale, σ_node. The analysis compared arms within instances and applied
two-sided Holm at family-wise α = 0.05 across the eight declared contrasts.
[Signed revision 7][d3] · [Terminal audit and seal][audit] · [G7 outcome table and validation][g7] · [Released analysis][analysis]

A2 combines duplicate and no-op filtering with a noise-aware one-step rule.
Its estimated gain over default A0 was **−0.040 σ_node**, with an unadjusted 95%
t interval of **[−0.183, +0.103]**. Holm rejected **zero of the eight**
contrasts. There was no demonstrated A2 gain at these caps. The interval leaves
room for gains and losses. Equivalence and the identity of the loop's
bottleneck remain open. The independent audit limits the effect of repeatedly
selecting on noisy search scores. Matched caps put the arms under the same
resource limits, and the reported spend shows how they used those limits.
[Released analysis][analysis] · [R1-D3A-READING-B][reading] · [Audit and budget motivation][canon]

Keep revision 7's routing to declared row 5 for every gate outcome, including
a statistical STOP. Keep the declared manuscript row verbatim with the
approved qualification and the estimate and interval first in the results
prose. A later demonstrated learned gain over A2 is reported with its estimate
and interval. The illustration at the first Holm step has 80% power at
0.323 times the assumed common within-task SD of paired campaign differences,
using the two-sided t reference. This is about 0.32 σ_node only when the assumed
SD is 1 σ_node. [Frozen reading and assumptions][d3] · [R1-D3A-READING-B][reading] · [Manuscript reading table][setup]

The offline gate asks whether a learned per-proposal forecast improves
one-step decisions against A2 on logged proposals. D.3b asks whether deploying
that forecast improves fresh-seed terminal gain. A3 and A5 enter D.3b from the
frozen arms under every gate outcome, subject to D.3b's own launch conditions.
Their results remain pending. [Signed gate preregistration][gate] · [PLAN §10][plan] · [D.3b draft authorization][d3b]

## 2. Manuscript locations

The main text leads with the campaign question and the measured D.3a contrasts,
then presents the offline gate and the supporting C1 control-error analysis.
Theory gives the one-step rule and its fixed-price scope. The appendices hold
the detailed audit design, all arm tests and checkpoint denominators,
deviations, and the proof-status record. [Manuscript main][paper] · [Main results][results] · [Appendix][appendix]

## 3. Claim-to-table sheet

### 3.1 Released D.3a outcomes

Each estimate and unadjusted 95% t interval below is in σ_node units, with
126 paired instances on seven tasks and 119 degrees of freedom. Holm p values
are rounded to three decimals. The audit seal verified 19,080 entries, and
G7 validated 882 campaign outcomes from 49 admitted chunks. The released
report records one analysis invocation. [Terminal audit][audit] · [G7 build and validation][g7] · [Analysis record and review][analysis-record] · [Released analysis][analysis]

| ID | Contrast and question | Estimate [95% t interval] | Holm p | Manuscript |
|---|---|---:|---:|---|
| L1 | A0R − A0. What does filtering add under the default keep rule? | −0.007 [−0.075, +0.060] | 1.000 | `tab:decomp`, `tab:d3a-inference`, `tab:closed` |
| L2 | A2 − A0R. What does the one-step policy add when filtering is in place? | −0.033 [−0.167, +0.101] | 1.000 | `tab:decomp`, `tab:d3a-inference` |
| L3a | A1 − A0. What does the one-step policy add without filtering? | −0.078 [−0.224, +0.068] | 1.000 | `tab:decomp`, `tab:d3a-inference`, `tab:closed` |
| L3b | A2 − A0. What do the two changes add together? | −0.040 [−0.183, +0.103] | 1.000 | `tab:decomp`, `tab:d3a-inference`, `tab:closed` |
| L6a | FIXR3 − A0. What does fixed three-run verification add? | −0.268 [−0.474, −0.061] | 0.085 | `tab:d3a-inference`, `tab:closed` |
| L6b | EGATE − A0. What does the sequential commit gate add? | −0.271 [−0.479, −0.064] | 0.085 | `tab:d3a-inference`, `tab:closed` |
| L6c | LADDER − A0. What does the per-task margin rule add over the default loop? | +0.197 [−0.019, +0.413] | 0.398 | `tab:d3a-inference`, `tab:closed` |
| L6d | LADDER − A2. How does the margin rule compare with the one-step policy and filtering? | +0.237 [−0.016, +0.491] | 0.398 | `tab:d3a-inference`, `tab:closed` |

L2 changes screening, keeping and available verification together. The
decomposition leaves the interaction of filtering and the one-step policy
outside the declared family. FIXR3 and EGATE have negative estimates and
LADDER has positive estimates. The Holm decisions leave both harm and benefit
unestablished for these comparisons. [Frozen contrast family][d3] · [Released analysis][analysis]

| ID | Descriptive measurement and reading | Manuscript and published evidence |
|---|---|---|
| L7a | A2 used 26.67 calls and 19.84 charged runs per campaign on average. A0 used 20.28 calls and 20.00 charged runs. Five A2 campaigns ended at the call cap. | `tab:closed`, `tab:app-mech`. Use the released usage and compute fields. [Analysis][analysis] |
| L7b | A2 logged 628 flagged duplicate proposals and executed zero flagged duplicates across 126 campaigns. A0, FIXR3 and EGATE duplicate counts are **unmeasured** because their paths omit the flags. Counts for A0R, A1, A2 and LADDER cover logged, featurized proposals. A rule skip can be a duplicate or a no-op. | `tab:app-mech`, including skips, keeps, distinct configurations and the last charged run with audited improvement. Carry the improving-keep coverage. [Mechanism coverage][mechanism] · [Analysis][analysis] |
| L7c | At 5, 10, 15 and 20 charged runs, average audited gains over campaigns that reached each checkpoint, by arm and task. Carry counts, leave unreached values as `missing_w`, and leave a zero-coverage mean blank. At run 20, A2 reached 17/18 on Climate and 14/18 on Tabular MLP. FIXR3 reached 0/18 on every task. Runs-to-match uses the task's A0 mean at 20 and carries the incomplete flag. | `tab:budget`, `tab:runs-to-match`. These show progress under the deployed caps. [Revision 7 §7.5][d3] · [Mechanism coverage][mechanism] · [Analysis][analysis] |
| L11 | D.3a used 18 paired instances per task and ten fresh terminal audit seeds, with caps of 20 runs and 80 calls per campaign. | Design and `tab:closed`. [Revision 7][d3] · [G7 validation][g7] |
| L0 | Declared row 5 applies for D.3a. The signed reading B qualification limits the empirical claim to the measured estimates and intervals and the absence of a demonstrated A2 gain at these caps. | `tab:readings`, results headline. [R1-D3A-READING-B][reading] · [Released analysis][analysis] |

### 3.2 Design, supporting records and theory

| ID | Statement supported at this snapshot | Manuscript and published evidence |
|---|---|---|
| G4 | The preregistered simulation's mean two-arm power was 0.36 at a true gap closed of 0.3, with headroom of at least one node-noise SD and 9 T0 and 6 T1 test instances per task. The smaller T1 case was 0.26 with 3 T1 instances per task and the same T0 count. The calibration simulated the first Holm threshold. | Experimental design, `app:gate`. This is simulated design power. [Preregistration PRE-POWER][gate] |
| C1c | The published optional T0 positive control resamples ten of the accepted thirty paired seeds for known single edits and reports detection under explicitly defined criteria. The negative-control no-op keep rates remain pending with C1. | `tab:app-controls`. [Positive control and criterion-specific results][control] · [PLAN §10][plan] |
| N1 | The engineering G.4b pilot ran 126 of 180 proposals on the three pilot tasks. The design describes node qualification and the pinned noise scale used for standardization. The realized G.5 label and gate populations remain pending. | `app:nodes`, `app:design`. [G.4b pilot][pilot] · [Signed D.3 design and noise-source binding][d3] · [T1 release checklist][release] |
| N2a | The T1 train/dev release roster comprises the seven retained original tasks and MLGym Titanic. The fixed-token autoresearch task stopped at the signed wave-1 liveness and audit checks (STOPs 3 and 9). One audit value from that task was exposed prematurely in a status report that was later redacted. MetaMaze's first campaign wave exceeded the declared median run-time bound on the RTX 4090, before any audit. ETTh1's second-wave check found divergence on the label seeds in 39 of 132 audited proposals, above the 20% limit. Forest Cover exceeded the declared median run-time bound in its only campaign wave. The attempt and node were sealed before any audits. The four stopped tasks contribute no labels. The 1GC record reports the Forest Cover STOP without a descriptive value. | `app:nodes`, `tab:dev-27nov`. [Titanic receipt][titanic] · [Fixed-token autoresearch disposition][node8-row] · [MetaMaze disposition][metamaze-row] · [ETTh1 receipt][etth1] · [Forest Cover disposition][forestcover-row] · [Forest Cover STOP record][forestcover] |
| S13 | All 28 completed TASL-2 G.5 attempts in the audit, including Houseprice campaigns-wave2, held the GPU-slot lease and lacked the two required CPU-set leases. Records show no overlap among project G.5 attempts or with earlier expansion G.1b jobs. Other users' CPU activity is unknown. The author admitted these attempts with disclosure and required each TASL-2 G.5 job from 1 December at 15:31:58 UTC onward to hold the three leases throughout. | Deviations, `tab:dev-27nov`. The signed disposition follows the audit's interim hold. [Signed G.5 note][g5] · [S13 audit][s13] · [Signed S13 disposition][s13-row] |
| T1 | At a fixed run price, keep when the posterior mean increment is positive and execute when the expected positive part exceeds the run charge. The source of parts (i)–(iii) is **author-checked**, with errata. The separating Gaussian formula is **AI-checked under R1-PROOF-POLICY**. | `prop:onestep`, its proof. [Proof crosswalk and source versions][theory] · [Proof policy][plan] |
| T2 | Across a fixed proposal horizon at a fixed price, the one-step policy is campaign-optimal under a policy-independent joint law of proposals and trial outcomes (NF), the absence of additional information from past outcomes (NI), and the stated feasibility and scalar-observation conditions. The source is **author-checked**, with errata. | `thm:reduction`, its proof. [Proof crosswalk][theory] · [Proof policy][plan] |
| T3 | Selected-incumbent score reuse violates the model's NF and NI conditions. A ledger-dependent proposer and hard caps also take the campaign outside the reduction's assumptions. The information example uses an **author-checked** source. The biased-record, shared-noise, feedback and other specified appendix source statements are **AI-checked under R1-PROOF-POLICY** as listed in the crosswalk. | Theory scope, `app:theory`, `app:proofs`. [Proof crosswalk][theory] · [Independent manuscript proof review][theory-review] |

The proof status applies to the named source versions. The independent 1 December
review accepted the reviewed manuscript draft with minors, and the revised
crosswalk records the fixes. The coordinator's exact derivation/edge-case
record and the author's disclosure wording remain to be reflected in the
crosswalk and manuscript. [Crosswalk status and pins][theory] · [Proof policy][plan]

### 3.3 Pending conclusions and their evidence

| ID | Question or disclosure | Result | What must arrive before filling it | Manuscript |
|---|---|---|---|---|
| N2 | Realized G.5 train/dev label coverage and primary gate population | **Pending** | The signed roster is recorded in N2a. Label coverage needs accepted P11 C15 assembly and release coverage, the frozen tails binding, exact-package review, the signed train/dev release and its receipt. Gate input and IQM eligibility need the arms-frozen record, test release and the authorized gate read. [Signed scope][forestcover-row] · [T1 checklist][release] · [Preregistration][gate] | `app:nodes`, `\TOneNodesUsed` and gate eligibility fields |
| D1 | Frozen forecasts and development skill used to select each learned arm | **Pending** | Train/dev receipt, reviewed A3 fit/selection/calibration and P.4 phase 2 for A5, then the published arms-frozen record. [T1 checklist][release] · [PLAN §10][plan] | `tab:app-devskill`, arm and fold bindings |
| C1 | False keeps, missed keeps, record bias and wasted runs in the default loop | **Pending** | Frozen operational definitions and reviewed label-free chain check, then the separately authorized T0 read. At assembly use the declared partial train/dev label-seed form only if its fallback applies. [PLAN §10, R1-POSTFREEZE-READS and R1-STEP-ORDER][plan] | `tab:c1`, `fig:c1`, `tab:app-dup`, `\COneHeadline` and C1 macros |
| C1d | Sweep 2 audit eligibility, duplicate and no-op counts | **Pending** | Authorized published aggregate with the applicable audited population and accounting. [PLAN §10][plan] | `\SweepTwoAuditCounts`, `tab:app-dup` |
| G1 | Offline one-step improvement, A3/A5 versus A2 at run price 0.1 σ_node | **Pending** | Arms freeze, recorded proof checks, explicit test/evaluation release and the sole authorized gate read. Fill IQM gap closed, PoI, Holm-ranked bounds and decision, eligible sets and any STOP from its reviewed output. [Preregistration][gate] · [PLAN §10][plan] | `tab:gate`, `tab:ladder`, gate outcome/STOP and scope macros |
| G2–G3 | Gate ladder, node and fold results, descriptive intervals, and the threshold dispersion estimate | **Pending** | Authorized post-freeze read with the bound secondary and fold arms and each row's permitted scope. For dispersion, use the authorized label-free computation on the named split after test release. [PLAN §10, R1-POSTFREEZE-READS][plan] · [Preregistration][gate] | `tab:ladder`, `tab:sens`, `tab:loso`, `tab:app-gate-nodes`, `tab:app-secondary`, `tab:app-lono`, `tab:app-sweep1`, `tab:app-dispersion` |
| L4–L5 | Deployed learned arms A3/A5 versus A2 and A0, and A5 versus A3 | **Pending** | Frozen A3 and A5; reviewed same-job smoke; separately signed D.3b launch; reviewed paired campaigns, terminal audits and analysis under the declared caps. A5 versus A3 compares the full arms, including their different inputs. [Revision 7][d3] · [D.3b draft authorization][d3b] · [PLAN §10, R1-D3B-UNCONDITIONAL][plan] | `tab:decomp`, `tab:closed`, learned-arm checkpoint and mechanism cells, `\LoopHeadline` |
| L10 | Conditional A6 versus A5 | **Pending** | A passing gate, A6's own approval and frozen arm, inclusion under signed D.3b authority, and released audited contrast. [Revision 7][d3] · [PLAN §10][plan] | `app:closed` and a conditional results row if entered |
| X1 | Offline–online rank agreement for A2, A3 and A5 | **Pending** | Authorized per-node offline utility and the D.3a/D.3b audited per-arm means for the shared eligible tasks. Carry where Kendall τ-b is defined. [Revision 7 §7.5(e)][d3] | `tab:app-agree`, `\LoopRankAgreement` |
| X2 | A5 versus A3 and A2 by edit tier | **Pending** | Released preregistered offline per-task and per-tier tables. [Revision 7 §7.5(f)][d3] · [Preregistration][gate] | `tab:app-tier` |
| L9 | Descriptive closed loop on CIFAR-10, Fashion-MNIST and MinAtar Breakout | **Pending** | Completed G.5, frozen arms, sidecar smoke, D.3c's own signed declaration and launch, and released fresh-seed paired outcomes on disjoint T1 instances. [PLAN §10, R1-D3-ORDER][plan] · [D.3c draft][d3c] | `tab:app-tone`, `\LoopTOneSummary` |
| L8 | Descriptive random search and SMAC3 in place of the manager on T0 | **Pending** | Signed HPO-REF launch, reviewed execution and terminal audits under the matched worker-run cap, and released outcomes. [Revision 7][d3] · [HPO-REF implementation record][hpo] · [PLAN §10][plan] | `tab:closed`, `\LoopYRandom`, `\LoopYSmac` |

The theory and anonymous-overlap disclosure wording remains with the author.
Open manuscript placeholders stay in the two gate drafts. D.3c, HPO-REF and the
optional controls enter when complete and reviewed at assembly. The required
submission work proceeds on its own dependencies. [PLAN §10, R1-STEP-ORDER][plan] · [Manuscript placeholder macros][numbers]

[paper]: https://github.com/dowlingwong/paper_B_manuscript/tree/5287a7a4313565c92d5f93282ca11c4e5e24060a
[setup]: https://github.com/dowlingwong/paper_B_manuscript/blob/5287a7a4313565c92d5f93282ca11c4e5e24060a/sections/setup.tex
[results]: https://github.com/dowlingwong/paper_B_manuscript/blob/5287a7a4313565c92d5f93282ca11c4e5e24060a/sections/results.tex
[appendix]: https://github.com/dowlingwong/paper_B_manuscript/blob/5287a7a4313565c92d5f93282ca11c4e5e24060a/sections/appendix.tex
[numbers]: https://github.com/dowlingwong/paper_B_manuscript/blob/5287a7a4313565c92d5f93282ca11c4e5e24060a/generated/numbers.tex
[plan]: ../PLAN.md#10-open-decisions
[reading]: https://github.com/dowlingwong/Agent_paper_B/blob/aeb0ee486f3cfff4e8c901e988b0e9b546f8a3a3/docs/r1/PLAN.md#L1844
[s13-row]: https://github.com/dowlingwong/Agent_paper_B/blob/aeb0ee486f3cfff4e8c901e988b0e9b546f8a3a3/docs/r1/PLAN.md#L1849
[node8-row]: https://github.com/dowlingwong/Agent_paper_B/blob/e62be027a32dc8a831db056be54c2dfec6821793/docs/r1/PLAN.md#L1854
[metamaze-row]: https://github.com/dowlingwong/Agent_paper_B/blob/e62be027a32dc8a831db056be54c2dfec6821793/docs/r1/PLAN.md#L1856
[titanic]: ../reports/g5_t1_release_inputs_addendum_1_20261203/RECORD.md
[etth1]: ../reports/g5_t1_release_inputs_addendum_3_20261203/RECORD.md
[forestcover-row]: https://github.com/dowlingwong/Agent_paper_B/blob/055d2601e0945ed3bc337d32212c4d6821045825/docs/r1/PLAN.md#L1858
[forestcover]: ../reports/g5_addendum_4_forestcover_stop_20261203/RECORD.md
[canon]: ../../../canon/PAPER_B_PLAN.md#selection-bias-and-budget-accounting
[d3]: ../authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md#7-outcome-audit-and-contrasts
[audit]: ../reports/d3a_terminal_audit_20261201/RECORD.md
[g7]: ../reports/d3a_g7_20261201/RECORD.md
[analysis-record]: ../reports/d3a_analysis_20261201/RECORD.md
[analysis]: ../reports/d3a_analysis_20261201/d3_analysis_20261201.json
[mechanism]: ../reports/D3A_MECHANISM_COVERAGE_20261201.md
[g5]: ../authorizations/c3_t1_labels_20261128.md
[s13]: ../reports/g5_s13_locks_20261201/RECORD.md
[release]: T1_TRAINDEV_RELEASE_CHECKLIST_20261202.md
[gate]: ../authorizations/C3_SWEEP2_ANALYSIS_PREREG_20261121.md
[control]: ../reports/CONTROLS_POSITIVE_20261123.md
[pilot]: ../reports/tasl_chain_20261122/G4B_TASL_PILOT_RESULT_20261125.md
[theory]: PAPER_B_THEORY_PROOF_CROSSWALK_20261201.md
[theory-review]: ../reviews/PAPER_B_THEORY_CROSSWALK_REVIEW_20261201.md
[d3b]: ../authorizations/D3B_AUTHORIZATION_DRAFT_20261130.md
[d3c]: ../authorizations/D3C_PREDECLARATION_DRAFT_20261130.md
[hpo]: ../reports/d3_hpo_ref_20261127/D3_HPO_REF_20261127.md
