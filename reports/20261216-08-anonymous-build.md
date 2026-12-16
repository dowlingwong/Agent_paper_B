# writer/20261216-08 · ICML 2027 anonymous build and evidence audit

for: coordinator

1. Delivered [paper_B_manuscript](https://github.com/dowlingwong/paper_B_manuscript/commit/60925d80aaf8c64d4b1d63b2e60d72d73c695a1d) on `writer-20261216-08-anonymous-build` at verified remote tip `60925d80aaf8c64d4b1d63b2e60d72d73c695a1d`. Parent `17f6f11a90ecbf61455ca7a961c44e1de184b709` is the accepted -07 manuscript main. Research still pins -05 at `3476f25982098059944bfe630ca8bb890e498b4a`.
2. Writer technical check PASS on the draft. All three builds use the official anonymous kit and fit eight body pages. No result or verdict changed. Coordinator to review, merge and update the research pin.
3. Does forecast accuracy translate into improved decisions and final gain? The registered one-step comparison missed both criteria. Across 126 paired starts, Kev minus the task index was +0.231 noise units, adjusted p = 0.129. Neither family rejected. The effect of edit information remains open.
4. The paper remains a draft. §4A, L1 and M1 stay unmeasured. Apply -06 to the conditional M1 score when released. The authors own the list, area, contribution type and disclosure. Missing evidence, anonymous supplements and proof marks remain open.
5. [Card](https://github.com/dowlingwong/Agent_paper_B/blob/2aa9c2e5e8fff3ad5ef9018cfbf2b65c0fb5f1dd/tasks/writer/20261216-08-anonymous-build.md) against research `c573f4e620b51e8a623c1319566a4afe30174f9e`, report parent `d47e1d6aa643e7d604acd2932e76ffb970e5a160`. No submission, external checker, new Science request or compute operation.

## Kit and builds

The [2027 instructions](https://icml.cc/Conferences/2027/AuthorInstructions) link [icml2027.zip](https://media.icml.cc/Conferences/ICML2027/styles/icml2027.zip), SHA-256 `d0160e57f2814c65bbe5cf6ac2acfb001e4a3abc0b3061f16e00c5ce76823905`. The no-option style selects review mode. Compared with [2026](https://icml.cc/Conferences/2026/CallForPapers), [2027](https://icml.cc/Conferences/2027/CallForPapers) keeps eight pages plus impact, references and appendices. The [AI Disclosure Statement](https://icml.cc/Conferences/2027/UseOfGenerativeAIByAuthors) is now required outside the limit, here before references. No separate PDF checklist found. Check registration fields at opening. The official accepted-mode footer retains old venue text. Recheck before camera-ready use.

README latexmk builds exited 0. Counts below are body / total pages, body / total printed TBD marks, underfull boxes and SHA-256 of each local PDF.

- Observed non-pass · 8 / 50 · 0 / 224 · 96 · `1382b5746b3396b95b28469e46ca6739fbf1204b47d007f2b17721bbaa744ba1`
- Hypothetical pass · 8 / 48 · 3 / 252 · 94 · `97881fe0823f11396893d99aba9bb368a1e220bd3a0d3ebb6a6b264716eccce2`
- Hypothetical STOP · 8 / 45 · 3 / 78 · 90 · `1445c7ec0db8721331973fc2f53f9c0f054753f556945ff059d6f6d99025d841`

PyMuPDF found the impact and AI statements on p9, Type 1 fonts, no author metadata, embedded files or external link annotations. The observed PDF is 546,775 bytes. Inspected rendered title, declarations, effects, transfer, LeadingOnes and C1. No overfull boxes, missing characters, undefined citations or references, duplicate or unused source labels. All 85 label names have a use in source. Preview branches omit inapplicable tables. No code change or suite. Authored diff passes whitespace checks. The sole full-diff hit is upstream trailing space in `icml2027.bst:2`. Kept all five kit files byte-identical to the archive.

## Anonymity and references

Locations below use parent lines for corrected hits. The PDF scan covered every page including references and appendices. Recorder inputs and BibTeX logs exclude the evidence map, reports and supplement.

- `main.tex:67–69` and `icml2027.sty:460,486,498` give the standard anonymous name, institution and dummy email on p1. No acknowledgements, personal email, user path, actual host or author repository in the PDF.
- Removed printed GitHub addresses from `refs/l6_bibliography_draft.bib:1149` and `refs/positioning_20261122.bib:93` (llama.cpp and Skill2Env). Preserved third-party attribution, including NVIDIA at line 91 and public model identifiers at `refs/l6_bibliography_draft.bib:1154,1159`. The GitHub comments at lines 271, 277, 418 and unused record at 422 never enter the PDF.
- Masked the project name in comments at `main.tex:26`, `figures/c1.tex:1`, `generated/c1-pooled.tex:1`, `generated/c1-tasks.tex:1`, `generated/numbers.tex:57,64,84,307`, `refs/anonymous.bib:10,18`, `sections/forecast-table.tex:3`, `sections/app_design.tex:162` and `sections/app_results_main.tex:74,93,220`. Masked workstation references in `generated/numbers.tex:121` and `sections/app_design.tex:370`.
- Removed commit identifiers and masked cluster/workstation identifiers in `docs/reproducibility-map.md:3,17,37,45,67`. Hardware names in `sections/appendix.tex:656,658` and `sections/app_deviations.tex:263,272` identify GPU models. Node 8 is a benchmark index.
- `refs/anonymous.bib:3,11,20` cites the anonymous companion, diagnostics and amendment. `sections/app_design.tex:420` refers to the published configuration table. Scanned the released TABLES.md and available supplement map. No assembled anonymous archive or complete set of anonymous companion documents exists in this manuscript tree. Check those files before distribution. Keep the repository, logs and internal maps private.
- Captions in `sections/introduction.tex:15`, `theory.tex:32`, `results.tex:47,73` and `app_results_main.tex:29` now trace the diagrams to protocol sections, the analytic result, Tables 20–23, the open design and Table 8. Regenerated the plotted inputs in isolation and compared bytes. Checked the C1 plot's 12 points and 24 interval endpoints separately. Replaced broad references with Proposition B.3(b) and the learned contrast table. Linked eight unused labels and removed six redundant ones.

The 48 cited entries below include three anonymous project references. Other names are third-party credits. Line numbers identify the start of each used entry in the delivered sources.

- `refs/anonymous.bib` · 3 anonymouscompanion, 11 anonymoustheorydiagnostics, 20 anonymousc1
- `refs/l6_bibliography_draft.bib` · 190 yi2026harnessmdp, 197 ferreira2026centaur, 204 shawn2026pace, 210 jiang2026cota, 217 yu2026primescientist, 224 ji2026rehearse, 230 wang2026sage, 237 zheng2026foreagent, 245 he2026beneath, 251 chen2026visible, 257 biedenkapp2020dac, 264 adriaensen2022dac, 272 eimer2021dacbench, 290 frazier2008knowledge, 300 chick2012sequential, 305 xie2013sequential, 310 smith2006optimizer, 315 lopezibanez2016irace, 320 kaufmann2016bestarm, 325 blum2015ladder, 350 birattari2002frace, 385 lindauer2022smac, 405 zhang2026calibrationcontrol, 475 liu2024llambo, 525 arxiv260211574, 573 arxiv240416795, 853 arxiv171008005, 981 wilder2019melding, 986 audibert2010bestarm, 1051 andrews2024winners, 1124 hollmann2025tabpfn, 1130 hui2024qwencoder, 1135 ke2017lightgbm, 1140 vanschoren2013openml, 1146 llamacpp, 1151 kev2026, 1156 qwen35
- `refs/positioning_20261122.bib` · 14 jalaian2026noise, 24 grover2026lucky, 35 sgm2025, 45 lonkar2026evidence, 79 shao2026deeppersonalization, 88 xu2026skill2env, 95 hu2026winnerscurse, 103 ding2026harnessdelta

## Observed PDF against released values

Each row compares displayed precision, including signs, units and rounding. Intervals are unadjusted 95% unless specified. Figure 3 also prints adjusted p values for contrasts drawn as points. The appendix-only LeadingOnes check is included separately at the end of the same table. Sources use research `bb4ab18d339ca3e55c9e17a4b44694d5683dc5f6` except Theory and Plot at the delivered manuscript commit and the two LeadingOnes files at `728bd8075dbffc5ae32b25f004b9b4bc49f3c1a7`. Bracketed source keys refer to the first full path and digest in the table.

| PDF location and quantity | Displayed result | Released file and SHA-256 | Equal |
|---|---|---|---|
| pp5–6 C1, Sweep 1 / 2 | Nonpositive keeps 18.3 / 36.2%, below margin 36.5 / 67.3%, positive discards 10.6 / 36.4%, at margin or above 3.6 / 10.3%, near zero 54.2 / 65.3%, wasted 65.7 / 51.1% | [C1] `docs/r1/reports/c1_full_20261213/attempt-02/c1_rates.json` `736b67fc338f32ae9838df37263085df7e08a1b3f550fbcfd09c9f0f10619dcd` | Yes |
| p5 retained edits, post-first | 7/8 positive medians. Digits +0.001253 (108), tabular −0.001030 (104) | [Keeps] `paperC/docs/reports/PAPERC_CORE_DECISION_DRAFT_20261201.md` `377e069bba6f6e5f683ba9e1739a330c79444f4720011d85905d4454b16ef95e` | Yes |
| pp3–4 C2 | Analytic μ = τ = σ = 1, no inert mass, cutoffs −1 and +1. Exact control agreement 32/32 at 1/16 and 1/8. Three credits and signal accuracy 3/4 give early 9/16 vs 3/8, late 3/8 each | [Controls] `paperC/docs/reports/ESYN_VERIFICATION_VALUE_20261129.md` `8f74064a594e94f00e979ede73465c033357529648a593028dd25e3740918d4c`<br>[Theory] `sections/theory.tex` `ce5f5d8939cdebbe4927099eb38660b0fa3d6860f7af9e0fc85edb842d196797`<br>[Plot] `figures/render.py` `2ea258b8cbae656965d163bbe76591bc9f8856d8f501ca7a066fd21444393436` | Yes |
| p5 forecast RPS, common / expanded | 124 / 181 edits. Prior 0.02310 / 0.02134, Qwen 0.02795 / unavailable (56 invalid, 1 truncated), Kev-4B 0.02847 / 0.02407, Kev-0.8B 0.04101 / 0.03669. Kev-4B gap +0.00537 [0.00136, 0.00883], 21 starts | [Forecast] `docs/r1/reports/qwen4_kev_scoring_20261206/REPORT.md` `696ed98b6ef299bdcc12c2cde92af789d960ab233831b2443059755dffd67d89` | Yes |
| p5 selection and calibration | 1,904 examples, skill +0.147 on 371 edits, temperature 1.039. A4 constants 0 and 0.475 | [Train] `docs/r1/reports/p4_phase2_learning_readout_20261207/README.md` `c79d759fe502333adfbe3bb02066b592d6f06d033bdea1a9ce9d6db37926d653`<br>[Select] `docs/r1/reports/p4_phase2_exports_20261207/selection/full/selection.json` `4fa03146c2a7f87808888615e64bc100549b0bd2c2226687ae47cb4956d342ce`<br>[Temp] `docs/r1/reports/p4_phase2_exports_20261207/calibration/full/pooled/kev-4b-lr0.0001-s0/attempt-02/calibrated/temperature.json` `51dc1879d0458af75c8c0e8e9aa58d4c1e31a33342fc9e68c2f2b5bbeb57f551`<br>[A4review] `docs/r1/reviews/A4_SUPPLEMENTARY_RECORD_CLAUDE_REVIEW_20261212.md` `fc6be1e68f6ca35489a0a0a7b379f7df1bc06d5e4ee46ce7a795fc0437e39d71` | Yes |
| pp1, 5, 8 earlier replay | 23 switches over 181 edits, 22 skipped and 1 added, saving 21. Of 158 shared runs, 2 vs 22 exclusive keeps, 134 unchanged. +1.83 avoided, −7.69 added before cost. Utility −0.0336 [−0.1035, +0.0084] | [Replay] `docs/r1/reports/kev_decision_value_20261207/REPORT.md` `0bbb1ba06a561ee6e8558ca2e6c26e2dc18b6bf7fe1225ad39f0749f92f660c0` | Yes |
| pp1, 5 gate simulation | 0.36 vs 0.26 first-step mean power at 0.3 closure and headroom ≥1, 9 T0 and 6 vs 3 T1 test starts | [Power] `docs/r1/reports/M11_D8_PASS_20261116.md` `5dc085cfac73772aaed432846d4fe6a867d7de4103fc21e9adcbb35c53a30b57` | Yes |
| p6 primary gate | A5 IQM +0.031, improvement probability 0.509. One-sided 97.5% lowers −∞ and 0.446. Both missed, A3 untested. 180/2,000 screened draws imply no finite 97.5% IQM upper for either arm under A§5. Cannot rule out 10% closure | [Gate] `results/r1/evidence/d8_gate_step6/primary/gate_report.json` `529fbc67661cdc10af683f2e28be85554838888bd50dd232c32b9fae5a700956`<br>[Verdict] `docs/r1/reviews/GATE_PRIMARY_FIRST_READER_REVIEW_20261213.md` `0bb3d98ebaac83162ce554c631a6ed6c30c0e92be0c50f8ed8f65de88e5c4852`<br>[Amend] `docs/r1/authorizations/C3_SWEEP2_PREREG_AMENDMENT_POSTFREEZE_20261123.md` `ef35a3499c18cc9dcac73fc1fe96e068b6c270687ba25b22031f5d45ca958a51` | Yes |
| pp1, 4, 6 LADDER | Tabular −0.8 vs hypothetical −0.3. 5/7 negative, 44–73 development edits, 121 cutoffs from −3 to 3 by 0.05 | [Fit] `docs/r1/reports/d3_g2_20261127/d3_constants.json` `4f5f686be8f0210bcb27dfe0968296d68cf54e7266fb72c9038e741163776a93` | Yes |
| pp6–7 A0R - A0 | -0.007 [-0.075, +0.060], Holm p = 1.000 | [Rules] `docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json` `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` | Yes |
| pp6–7 A2 - A0R | -0.033 [-0.167, +0.101], Holm p = 1.000 | [Rules] | Yes |
| p7 A1 - A0 | Point and interval plotted. Source -0.078 [-0.224, +0.068], Holm p = 1.000 | [Rules] | Yes |
| pp6–7 A2 - A0 | -0.040 [-0.183, +0.103], Holm p = 1.000 | [Rules] | Yes |
| pp6–7 FIXR3 - A0 | -0.268 [-0.474, -0.061], Holm p = 0.085 | [Rules] | Yes |
| pp6–7 EGATE - A0 | -0.271 [-0.479, -0.064], Holm p = 0.085 | [Rules] | Yes |
| p7 LADDER - A0 | Point and interval plotted. Source +0.197 [-0.019, +0.413], Holm p = 0.398 | [Rules] | Yes |
| pp6–7 LADDER - A2 | +0.237 [-0.016, +0.491], Holm p = 0.398 | [Rules] | Yes |
| pp6–7 A3 - A2 | +0.097 [-0.050, +0.244], Holm p = 0.391 | [Learned] `docs/r1/reports/d3b_final_20261210/analysis.json` `91d50b8c12187b29ef195d8e5567251ba4f3bf8e598ecf1a5511968028018989` | Yes |
| pp1, 6–7 A5 - A2 | +0.231 [+0.028, +0.433], Holm p = 0.129 | [Learned] | Yes |
| p7 A3 - A0 | Point and interval plotted. Source +0.057 [-0.110, +0.223], Holm p = 0.503 | [Learned] | Yes |
| pp6–7 A5 - A0 | +0.191 [-0.007, +0.388], Holm p = 0.234 | [Learned] | Yes |
| p7 A5 - A3 | Point and interval plotted. Source +0.134 [-0.018, +0.286], Holm p = 0.248 | [Learned] | Yes |
| pp1, 4–7 families | 7 tasks × 18 paired starts = 126, 882 + 252 campaigns, caps 20 runs / 80 calls. 0/8 and 0/5 rejections at 0.05, df 17 / 119. Learned first-step MDE ≈0.31 at 80% power, SD 1 | [Rules]<br>[Learned] | Yes |
| pp1, 6–7 runs / calls / mean gain | A0 20.00 / 20.28 / 0.505, A2 19.84 / 26.67 / 0.464, A3 19.87 / 26.32 / 0.561, A5 19.90 / 26.15 / 0.695, LADDER 20.00 / 20.23 / 0.702 | [Rules]<br>[Learned] | Yes |
| p7 verification calls / gain | FIXR3 7.00 / 0.237, EGATE 3.00 / 0.233. All 126 FIXR3 ended at 18 runs | [Rules] | Yes |
| pp6–7 task sensitivity, A5 vs A2 / LADDER | Tabular +1.163 / −0.026, climate +0.566 / +0.065. Omit both −0.023 / −0.017. Omit one +0.076 to +0.282 / −0.024 to +0.015. A2 vs A0 tabular −0.652 | [Rules]<br>[Learned] | Yes |
| pp6–7 coverage and cost | 487 LADDER duplicates. Distinct configurations A5 17.26 vs LADDER 14.24. A5 filter skips 435, service 324.79 s. A5 vs A2 value skips 307 / 196, keeps 775 / 532, call cap 3 / 5 (4 A2 tabular) | [Rules]<br>[Learned]<br>[Costs] `docs/r1/reports/d3b_final_20261210/results.json` `a6e8839709e4da18a690e85dc5f5fa2ddcf391832f819d549ac0f112bd104be0` | Yes |
| p6 tabular run 20 | A5 1.890 on 17/18, A2 0.870 on 14/18. Different checkpoint populations | [Rules]<br>[Learned] | Yes |
| p6 reference search vs A0 | Random −0.209 [−0.656, +0.237], SMAC3 +0.053 [−0.330, +0.436], zero LM calls | [HPO] `docs/r1/reports/hpo_ref_final_20261211/report.json` `6547c2804d61038170d4f1a71502341de3e611ec0bec319979bbef7687e7267a` | Yes |
| p7 pooled fitting | 0.367 device-hours selected, 5.494 including all nine | [Grid] `docs/r1/reports/p4_phase2_grid_final_20261207/captures/grid.json` `b29567276a6b8172bdf2c971799923b6326f131af7126afae3b5a966cd21fc9d`<br>[Select] | Yes |
| p8 pointer only, p21 LeadingOnes | 94 unequal states, four configurations, 32 refits. Error reduction 0.003133 [0.003122, 0.003144], net +0.016538 [0.016300, 0.016771], 79% of 0.020944. Intervals over refits only | [RESULT] `docs/r1/reports/dacbench_b_cpu_v1/scoring/RESULT.md` `f62cfcdfbc906c1152052c5a582a3ac6f2ba124585f26261c67d023efb1ee2c8` | Yes |
| p21 all 96 states, descriptive | Prices 0.02 / 0.10 / 0.20 → 0.002188 / 0.002238 / 0.002596. Lower / higher / midpoint / mean → 0.000334 / 0.000764 / 0.007901 / 0.016004 | [TABLES] `docs/r1/reports/dacbench_b_cpu_v1/scoring/TABLES.md` `812f6ab19b4353b74faf9da761a0d7b503c2f19c581868cb5b97b974f39ce429` | Yes |

C2 analytic illustration uses manuscript `sections/theory.tex` and `figures/render.py` at the delivered commit. The companion study supplies the exact controls. LeadingOnes remains auxiliary under Science `20261216-b-leadingones-result-v1`, supported. Verdict SHA-256 `427e1886bd388f55ef08585172d84d32141d48fc855f84940b1a94ddf557585e`. No new endpoint or interpretation.

## Jobs and retained paths

Compute -23 last reported `pbc-20261216-12-kev-fits-rest26` active at 21/27. The queue records the -24 scripted check finished. LeadingOnes `pbc-20261216-17-lo-formal` DONE and read spent, `pbc-20261216-07-leadingones-fit` STOP and separate `pbc-20261216-13-leadingones-fit` DONE. No server access. Gate and C1 remain closed. Digits and P2 D.3c STOPs unchanged.

Shared budget 321/32 worktrees, 20/20 branches. Zero additions. Reviewers must check budget, owner release, clean detached state, exact approved SHA and `--check-reuse`. Preserve fresh evidence and report full path, SHA and dependencies on release. No pruning, branch deletion or detaching another worker.

- Writer -07 accepted. Reused the retained detached report slot `/Users/wongdowling/Documents/agent_paper_B-workers/writer/.writer-round-20261215-check.jtbl8CNf/fixture` at the verified report parent above. Keep at the resulting coord/writer tip through acceptance.
- Manuscript archive `/Users/wongdowling/Documents/agent_paper_B/.claude-worktrees/paper_B_manuscript/.writer-20261216-08-build` at the delivered commit, isolated index, objects and PDFs under `/Users/wongdowling/Documents/agent_paper_B-workers/writer/.writer-20261216-08`. Retain for review. No new temporary branch.
- Inherited `writer-20261126-03-claim-table-sheet` at `acf7d37be0cdddc29f157c311b337807f9cbea0a`, `/Users/wongdowling/Documents/agent_paper_B-workers/writer`. Prior dirty claim sheet, manuscript and scratch reconciliation pending. No collection release.
