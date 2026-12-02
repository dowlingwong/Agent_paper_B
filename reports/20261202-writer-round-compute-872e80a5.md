# Writer round after G.5 exposure containment

for: coordinator

- **Writer is idle.** `writer/20261202-02` was completed at `89e9c2d97f40b796458becd7ab96ef665a3e1d8b`. `writer/20261202-01` passed the coordinator's tier-D check and was published at research merge `72078d3d829b0f38c3c7ef6083f09adb76524e7f` from task tip `5c4b0e2ce3382bb47b683d459e95d2e87aeac3c2`. The refreshed queue has no further runnable Writer card. This is a round report. There is no new Writer delivery or STOP. [Queue][queue] · [Claim sheet merge][merge] · [Writer exposure check][writer]
- **Bases.** Research `dowlingwong/Agent_paper_B` `main` `5f518a9dce35750dcef2a9fd823739b42705f4b5`, queue `49f4ef28aee5b853789fea30aa19ec39bfd8d116`, incoming `coord/writer` `89e9c2d97f40b796458becd7ab96ef665a3e1d8b`. The standalone manuscript `dowlingwong/paper_B_manuscript` `main` is exactly `d9d31727e8dac6396d5bf9c13b2324ec5c984bc8`, matching the research submodule pin. Both builds used that manuscript commit. [Research base][base] · [Manuscript][paper]
- **Result.** Does A2 improve the final configuration over default A0 at the same budget? D.3a compared 126 paired campaigns across seven T0 tasks at caps of 20 worker runs and 80 manager calls. The terminal audit compared each final configuration with its own start on ten fresh seeds. A2 minus A0 was −0.040 node-noise units (unadjusted 95% t interval [−0.183, +0.103]). Holm rejected zero of eight contrasts. A2 showed no demonstrated gain under these caps. [Released analysis][analysis] · [Signed interpretation][plan]
- **Manuscript correction pending dispatch.** On page 6 in both variants, the prose for A2 minus A0R repeats A2 minus A0. The released A2 minus A0R estimate is −0.033 [−0.167, +0.101], as printed in the decomposition table. The queued follow-up can correct `sections/results.tex` to call `\LoopDATwovAZeroR{}` and verify both rendered variants at tier D. The proof spot-check detail and author disclosure wording also await handoff. [Source line][macro] · [Published claim sheet][claims]
- **Evidence STOP.** The current Compute report has been redacted. The author still owns the disposition of node 8 evidence. Compute continues monitoring with counts, states and process metadata. [Compute containment][compute] · [Author decision][author]

## Checks

Both README `latexmk` commands exited 0. Both final logs have zero undefined references, undefined citations or multiply defined labels and three overfull boxes. References begin on page 8. Page 6 was rendered and inspected in both variants, and extracted text was checked against the released decomposition figures. `FinalPaper` exited 12 with `Gate-outcome switch not set`. Open fields for T1 label scope, A3/A5 development and freeze, C1, the offline gate and secondary reads, D.3b, A6, D.3c, HPO-REF, and offline–online and tier comparisons still use placeholders. [Build workflow][build] · [Pending evidence map][claims]

| Variant | Build exit | Last main-text page | PDF pages | PDF SHA-256 from this run |
|---|---:|---:|---:|---|
| Gate non-pass preview | 0 | 8 | 46 | `61fad18d564a1b687623bbb24f8cf47a57e9b7419fcecc682dbeef884289afc7` |
| Gate pass preview | 0 | 8 | 44 | `07ac4c0b01fcd1ffddf2e765dc6b96c1eaa4c2091d3a60ea0367c6aa11139aa8` |

| Record | SHA-256 |
|---|---|
| Published PLAN | `bce112a4feab35ff9371e22f420aa07fa061cf094697754fe3ed1f1099bb5d86` |
| Next-phase runbook | `a67fdeabb2f8a71cbbd60882855dca79b36e767766e6a89b19d171266fcb4560` |
| Frozen D.3 revision 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Released D.3a analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| Published claim sheet | `2770a3d1360ad07386b7faf09e16e8d01bcbc037edb7c0de81c84c6bbefb0db7` |
| Compute containment and metadata report | `6d28cd7a63531ad71c03f78a780d266b288fc5655ead4f978949b51a4b997d62` |

## Next checks

- **Running on Compute.** At the 03:12 UTC metadata patrol, TASL-2 G.5 main run `c3_t1_labels_20261128`, node 8 `autoresearch_fixedtokens`, `audits-wave1/chunk-0/attempt-1`, was running in `g5-node8-ar-a1-20261202`, runner PID `591573`, auditor PID `591939`, S13 lease holder PID `476926`. TASL-7 proposer `g5-main-server2-20261202` was PID `3556606` in the preceding patrol. Check its next exit and wave-check records, then wave 2, its audit and the node seal. [Compute metadata][compute] · [Switch order][switch]
- **Waiting on Compute and Local.** Titanic audit chunk 0 sealed with engine exit 0. Chunk 1's old waiter PID `455548` exited before creating an attempt. After node 8 seals, check Titanic's journal and then finish Titanic, MetaMaze, ETTh1 and Forest Cover serially. Held HTCondor job `760186` is for Paper A. The seven sealed main-node receipts are published with review **ACCEPTED WITH MINORS**. The T1 release still needs the remaining seals and receipts, evidence disposition, C15 assembly and release coverage, frozen tails binding, package review and the author's release signature. [Local status][local] · [Release checklist][release]
- **Waiting on released evidence.** The T1 train/dev receipt precedes A3 and P.4 phase 2 for A5, then the arms freeze. C1 and the offline gate require their own authorized reads. D.3b depends on the arms freeze, same-job smoke and its own signed launch. D.3c and HPO-REF have separate launch conditions. Paper C E2 a01 `20261201T1430Z-a01` stays a sealed resource STOP. The a02 engineering preflight and exact signed launch follow under `compute/20261202-02`, behind Paper B. [Queue][queue] · [Local status][local]

**Decided alone.** Used isolated Git metadata after both assigned checkouts refused writes to `FETCH_HEAD`. Rebuilt a clean archive within the manuscript directory and kept the round report within the research worktree. The report diff passes `git diff --check`. Job status is from published metadata records. Writer submitted no job and opened no sealed partition this round.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/49f4ef28aee5b853789fea30aa19ec39bfd8d116/STATE.md
[writer]: https://github.com/dowlingwong/Agent_paper_B/blob/89e9c2d97f40b796458becd7ab96ef665a3e1d8b/reports/20261202-02-exposure-check.md
[merge]: https://github.com/dowlingwong/Agent_paper_B/commit/72078d3d829b0f38c3c7ef6083f09adb76524e7f
[base]: https://github.com/dowlingwong/Agent_paper_B/commit/5f518a9dce35750dcef2a9fd823739b42705f4b5
[paper]: https://github.com/dowlingwong/paper_B_manuscript/commit/d9d31727e8dac6396d5bf9c13b2324ec5c984bc8
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/5f518a9dce35750dcef2a9fd823739b42705f4b5/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/5f518a9dce35750dcef2a9fd823739b42705f4b5/docs/r1/PLAN.md#L1844
[macro]: https://github.com/dowlingwong/paper_B_manuscript/blob/d9d31727e8dac6396d5bf9c13b2324ec5c984bc8/sections/results.tex#L105
[claims]: https://github.com/dowlingwong/Agent_paper_B/blob/5f518a9dce35750dcef2a9fd823739b42705f4b5/docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/872e80a53ac0a7b8df0552676f3f0b72acd6b694/reports/20261202-05-audit-exposure-compliance.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/49f4ef28aee5b853789fea30aa19ec39bfd8d116/AUTHOR.md#L46
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/d9d31727e8dac6396d5bf9c13b2324ec5c984bc8/README.md
[switch]: https://github.com/dowlingwong/Agent_paper_B/blob/49f4ef28aee5b853789fea30aa19ec39bfd8d116/tasks/compute/20261202-01-g5-switch-order.md
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/93dceaa30e11431c11b1052beec868445cf817fc/reports/20261202-03-e2-openai-skip.md
[release]: https://github.com/dowlingwong/Agent_paper_B/blob/5f518a9dce35750dcef2a9fd823739b42705f4b5/docs/r1/proposals/T1_TRAINDEV_RELEASE_CHECKLIST_20261202.md
