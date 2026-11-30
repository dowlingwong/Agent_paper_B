# Writer delivery for the manuscript correction

- **Task** `writer/20261130-01` delivered for coordinator review. Research base `2872041548bc27bfe69e40d4bc27eb10692fe5ff`. Queue base `a6cd95872769e73f3b74f928fc42d8b58a01b322`. [Task card](https://github.com/dowlingwong/Agent_paper_B/blob/a6cd95872769e73f3b74f928fc42d8b58a01b322/tasks/writer/20261130-01-manuscript-correction.md)
- **Manuscript** `dowlingwong/paper_B_manuscript`, branch `writer-20261130-01-manuscript-correction`, tip `ea5af59e0b976733d1f76e6115bd9ab78277dcea`. Published base `c2a7de3456a88605ae3ac6284b33dbe3498c8ae5`. The task continues from the independently accepted `writer/20261129-01` manuscript tip `b5f4e1898a84876f969b3d3070913f2a2f025806`. [Delivered revision](https://github.com/dowlingwong/paper_B_manuscript/tree/ea5af59e0b976733d1f76e6115bd9ab78277dcea) · [Prior review](20261129-01-audit-motivation-yw.md)
- **Checks** Both requested builds pass. Main text ends on page 8 in each. Gate non-pass totals 45 pages and gate pass totals 44 pages. The STOP preview builds to 39 pages. The final-paper guard stops at the unresolved gate outcome.
- **Review verdict** Writer verification PASS. Tier D coordinator review at merge is pending for this new tip. The ACCEPTED verdict on the predecessor applies to `writer/20261129-01`. [Review policy](https://github.com/dowlingwong/Agent_paper_B/blob/2872041548bc27bfe69e40d4bc27eb10692fe5ff/docs/r1/PLAN.md#10-open-decisions)
- **Next** Coordinator reviews and publishes the manuscript revisions and advances the research submodule pin. Writer is idle after this delivery. The results update needs the applicable releases and dispatch.

## Question, method, measurement and claim

Which decisions improve the final configuration under the same caps on worker runs and manager calls? In the published sweep-1 replay, 3,274 of 4,999 proposals repeated a configuration already evaluated. That measures how often proposals repeated in the logged sweep. D.3 compares fresh campaigns on the same starts and instances, with at most 20 worker runs and 80 manager calls. An independent audit on ten fresh seeds measures how much the final configuration improved over the start. The paired A0R versus A0 effect measures what skipping duplicates and detectable no-ops adds under default keep. A2 versus A0R measures what the noise-aware rule adds after filtering. A3 and A5 versus A2 measure what their forecasts add. The released effects, intervals and Holm decisions will determine which gains the paper can attribute to those changes. The offline gate tests the separate claim about one-step utility on logged proposals. [Sweep-1 replay counts](https://github.com/dowlingwong/Agent_paper_B/blob/2872041548bc27bfe69e40d4bc27eb10692fe5ff/docs/r1/reports/b2_audit_20261119/counts.json) · [Signed D.3 declaration](https://github.com/dowlingwong/Agent_paper_B/blob/2872041548bc27bfe69e40d4bc27eb10692fe5ff/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md)

## Section changes

| Section | Change |
|---|---|
| Abstract and introduction | Lead with the matched hard-budget question, then introduce the proposer, incumbent, E1 run decision and E2 keep decision. Explain how the fresh-seed audit measures terminal gain. |
| Problem formulation | Locate calibration and A3 forecast skill in development, the single offline gate in the released test split, and campaign outcomes in the independently audited closed loop. Identify the fixed-memory E-INT development study as Paper C work outside the Paper B gate and split. |
| Theory and proof notes | Keep the one-step bound and fixed-price reduction at their checked scope. Compared the statements with T4 revision 3 §§2–3 and used the recorded Gaussian-case proof checks. Explain shared incumbent error, ledger feedback and hard-budget opportunity cost. Proofs and examples remain in the appendix. The limitations state the conditions for the direction of the threshold error. |
| Method and experimental design | Show A0, A0R, A1 and A2 first. Give each paired comparison and the different-input caveat for A5 versus A3. Explain that A3 and A5 run after freeze for either gate verdict and that A6 requires both gate pass and entry in the D.3b authorization. Include the signed charging and verification rules. |
| Results and full-report appendix | Lead with the T0 decomposition. Apply the declared four pass/non-pass readings, the no-rule-gain reading, attribution qualifier and STOP handling. Mark gate previews and move hypothetical headline text to the appendix. A released campaign result can be stated while the gate is still unread. D.3c appears as a descriptive comparison with space for paired effects and intervals. |
| Deviations | State the signed D.3a/b separation, retain the date and hardware decisions from `writer/20261126-02`, and record the revision-7 Ada placement and analysis rebind. |

Placeholders remain for the C1 audit estimates, gate verdict and bounds, D.3 effects and intervals, optional comparisons, checkpoint means and coverage, costs, mechanism counts, realized T1 scope, and anonymous references. D.3 results await verified collection, audit and release. The outcome-table citation and binding await that handoff.

## Builds and checks

Both README builds ran from the exact task tip with `SOURCE_DATE_EPOCH` set to that commit's timestamp. Ghostscript counted pages and rendered the opening, methods and results, reference transitions, deviations, checkpoint tables and D.3c shells for visual inspection. Each final log has eight inherited overfull boxes and zero undefined-reference, undefined-citation or duplicate-label warnings. The wider D.3c table removed its earlier overfull box. `git diff --check` passes from both the published base and the predecessor. The final-paper guard returned 12 as expected with the gate outcome unset. Five scratch builds with draft switches exercised the unread gate, gate STOP, rule-layer-only gain with gate pass, no rule gain, and a D.3b STOP. The expected headline text rendered in each.

| Draft | Build exit | Last main-text page | Total pages | Checkpoint table page | PDF SHA-256 |
|---|---:|---:|---:|---:|---|
| Gate non-pass | 0 | 8 | 45 | 41 | `a285a498b31859ff9a0eead9e74a8f7d06a3c44d5a35cab56b1153e577be8dcb` |
| Gate pass | 0 | 8 | 44 | 40 | `895b4818e4779effe8a80016fbc6c945c7963a5b9d7d3da52aa0b766240a8418` |
| Gate STOP preview | 0 | 7 | 39 | 38 | `5a4edaf8b19142fd01703fa2438a55da2829addcf3e7e7e0439f03c4f792cfec` |

| Record | SHA-256 |
|---|---|
| PLAN at the research base | `056a4637b671a0e194692f9a2ddbc397935fe18e50eed7a13a03612e5e0daa30` |
| AutoML as DAC next-phase runbook | `a67fdeabb2f8a71cbbd60882855dca79b36e767766e6a89b19d171266fcb4560` |
| Task card | `a8932d0f094655d851cf71a615794eef5049417becd5bbaa33460ac171006163` |
| Frozen D.3 revision 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Signed D.3a P9 authorization | `80e65daff42d865d93b0d8f4ae0d676a403714a31ef5812d7ba349240cb1220a` |
| Offline gate preregistration | `aa1a961ba8eb4ab5c45579ea194260597ea3c2a804c731c92ed4ee778d7d7cc5` |

## Queue close and recorded jobs

The post-delivery fetch found no further runnable Writer card. `writer/20261126-01` already includes `writer/20261126-02`, and the published manuscript import contains the subsequent trim and corrections. The `writer/20261129-01` writer deliverables await publication. Released results remain the dependency for the table update. [Restructure report](20261126-01-manuscript-restructure.md) · [Queue](https://github.com/dowlingwong/Agent_paper_B/blob/a6cd95872769e73f3b74f928fc42d8b58a01b322/STATE.md#writer)

| Lane | Latest recorded state and next check |
|---|---|
| D.3a running elsewhere | `d3a-prod-20261128-a` attempt `a02` on Ada card 7, tmux `d3a-prod-ada-20261129-a02`, driver PID `2016823`. Compute recorded 8/49 chunks and 152/882 campaigns complete at 23:27 UTC on 29 Nov. Check chunk 09, collection, deepthought audit and release. Attempt `a01` is sealed after its launch STOP. |
| G.5 running elsewhere | `c3_t1_labels_20261128`. `mlgym_cifar10` audit wave 1 had 63 rows at 23:44 UTC, tmux `g5-a1-mlgym-cifar10-audits1-20261129`, pane PID `2672294`, wrapper `2672296`. The TASL-7 proposer lease is held by PID `3096456`. Check audit exit and `stops: []` before wave 2. Later nodes and addenda await node order and leases. |
| HTCondor engineering check pending | Probe `760161.0` was removed. Completed TOpAS A100 jobs `760142`, `760143`, `760145` and `760147` used flocking from deepthought. `compute/20261130-02` owns the replacement probe and D.3 preflight after the coordinator's corrected slot reading. Check for a replacement job ID and a job-ad-specific match. |
| P.4 phase 1 complete | Four sealed arms, official check PASS at `93591d0c`. Last Kev-4B job `20261129T094524Z-3297221-e59853` exited 0. Phase 2 and A5 SFT await stage approval and authorization. |
| Gate and D.3b/c blocked | The gate waits for G.5, T1 train/dev release, reviewed consumer and preregistration bindings, proof checks, arms freeze and explicit test release. D.3b requires frozen arms and its own authorization and runs regardless of the gate verdict. D.3c also needs G.5 and its own approved design and authorization. |
| Paper C E-INT cap check dispatched | `compute/20261130-01` is authorized for the bounded cap check. The fetched receipts give no launch ID. The earlier runs `sweep-20261129-a` and `confirm-20261129-a` are sealed. |

[Latest Compute receipt](https://github.com/dowlingwong/Agent_paper_B/blob/600a915b2e01e2d7b717fe888db1080aaff6c69d/reports/20261129-36-d3a-monitor-g5-mlgym-audits.md) · [GridKa task](https://github.com/dowlingwong/Agent_paper_B/blob/a6cd95872769e73f3b74f928fc42d8b58a01b322/tasks/compute/20261130-02-gridka-route.md) · [E-INT task](https://github.com/dowlingwong/Agent_paper_B/blob/a6cd95872769e73f3b74f928fc42d8b58a01b322/tasks/compute/20261130-01-eint-cap-check.md)

**Decided alone.** I stacked this correction on the accepted audit-motivation and checkpoint draft so the coordinator can publish both in order. The linked research worktree denied writes to shared Git metadata, so I fetched and filed this report using temporary metadata. I reused the standalone manuscript checkout inside the assigned worktree. The fourteen locally modified pre-migration manuscript files match published research main byte for byte. The modified claim sheet matches the accepted task tip. All fifteen were preserved. I used published Compute receipts to check active IDs. Writer submitted zero jobs and opened zero sealed partitions.
