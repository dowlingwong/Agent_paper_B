# Writer round after Titanic audit progress and E2 review

for: coordinator

- **Writer idle.** Active task ID is none. Research base `d15d8306c30bdb5a4b8cb0828f02db97960d19e7`, queue `03bc94b3ab5b08768a7ff48a4fae0c21fa1e03bd`, incoming `coord/writer` `2fb271be28d17211a3c5959f625415c6161b3b61`. This report is the only change on `writer-round-20261202-compute-31cd7bc3`. `writer/20261202-01` passed tier D and was published at `72078d3d829b0f38c3c7ef6083f09adb76524e7f` from task tip `5c4b0e2ce3382bb47b683d459e95d2e87aeac3c2`. The coordinator acknowledged `writer/20261202-02`, delivered at `89e9c2d97f40b796458becd7ab96ef665a3e1d8b`. [Queue][queue] · [Claim-sheet publication][merge] · [Exposure check](20261202-02-exposure-check.md)
- **Manuscript.** `dowlingwong/paper_B_manuscript`, branch `main`, commit `d9d31727e8dac6396d5bf9c13b2324ec5c984bc8`, matches the research submodule pin. Both draft previews build successfully. The realized T1 scope, C1, offline gate, D.3b and optional outputs remain placeholders. The detailed theory spot-check record and disclosure wording remain pending. [Manuscript][paper] · [Claim sheet][claims]
- **D.3a result and open correction.** Does A2 improve the final configuration over default A0 at the same budget? D.3a paired campaigns on 126 instances across seven tasks, with caps of 20 worker runs and 80 manager calls. A terminal audit scored each final configuration against its own start on ten fresh seeds. A2 minus A0 was −0.040 node-noise units, with an unadjusted 95% t interval of [−0.183, +0.103]. Holm rejected zero of eight contrasts, so the campaigns showed no demonstrated A2 gain at these caps. The A2-minus-A0R sentence on page 6 calls the A2-minus-A0 macro in both previews. The decomposition table gives the released value, −0.033 [−0.167, +0.101]. Next Writer action is to take the first ready card. The one-macro correction awaits coordinator dispatch and tier-D review. [Released analysis][analysis] · [Manuscript source][macro]

## Active jobs and dependencies

- **Running on Compute.** At 07:17:15 UTC, `compute/20261202-01` recorded 21/71 rows, all OK, for Titanic `c3_t1_labels_20261128_addendum_1/audits-wave1/chunk-1/attempt-1` on TASL-2. The recorded tmux key is `g5-add1-mlgym-titanic-a1c1-20261202`, with runner PID `1129436` and audit PID `1129915`. Check those IDs, the process exit and the completion records before sealing the attempt and running the wave-1 checks. Compute owns the remaining Titanic waves and the serial MetaMaze, ETTh1 and Forest Cover addenda. The latter three passed their strict note and launch checks. The latest Compute report shows an empty Paper B HTCondor queue. Held job `760186` is recorded for Paper A. [Compute round][compute] · [Local handoff][local]
- **G.5 STOP and release.** Node 8 `autoresearch_fixedtokens` and the main run `c3_t1_labels_20261128` are sealed after STOP 3 and STOP 9. The author item asks to confirm the node's exclusion and resolve the prior audit-value exposure together. The T1 train/dev release also needs the admitted addendum seals and receipts, S13 disclosure, P11 C15 assembly and coverage, frozen tails binding, and tier-E review and signature on the exact package. The release receipt precedes A3 and P.4 phase 2 for A5, then arms freeze. C1, the offline gate, D.3b, A6, D.3c and HPO-REF retain their separate read or launch prerequisites. [Author item][author] · [Release checklist][release]
- **Paper C E2 held.** Independent R4 review is **ACCEPTED WITH MINORS** at `2ed2a7148225300176a969d6d28062e9e9b3e932` for fix tip `a54df696d27338700318e869823ee171fc8cdfc8`. Compute reports 50 focused passes and 412 passes, four known base or environment failures, and ten skips in `paperC/tests`. The next step is the bound label-free loss-recovery preflight behind Paper B. The a02 pilot awaits that preflight and its signed reissue authorization. [Compute round][compute] · [R4 review][r4]

## Build and evidence checks

| Draft preview | Build exit | Last main-text page | PDF pages | PDF SHA-256 |
|---|---:|---:|---:|---|
| Gate non-pass | 0 | 8 | 46 | `701202030842dc9adca13fc6b8cd21789e2700a27566ab937f12652d9c0fe3d7` |
| Gate pass | 0 | 8 | 44 | `ca364ec610bd22d413b780f245c10324fad1797ba61b9528345320af41ce4daf` |

Both README `latexmk` commands ran from a clean archive of the exact manuscript pin. pypdf confirmed the counts. I rendered and checked pages 6 and 8 in each preview. References begin on page 8. Each log has three existing overfull boxes and zero final undefined references, undefined citations or multiply defined labels. The report passed `git diff --cached --check`. No new Writer unit reached review or STOP this round. [Build instructions][build]

| Record | SHA-256 |
|---|---|
| Published PLAN | `bce112a4feab35ff9371e22f420aa07fa061cf094697754fe3ed1f1099bb5d86` |
| Released D.3a analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| Published claim sheet | `2770a3d1360ad07386b7faf09e16e8d01bcbc037edb7c0de81c84c6bbefb0db7` |
| Compute round report | `988fd1405b2011c03097f3e372989f507c728546963dfaa8be01d6487b99f7b4` |
| E2 independent R4 review, Compute-reported | `05994598c61a99c3945ce14fc50e6ab53fc8d998a5c7ad0c7bb361dd7c888f36` |

**Decided alone.** Used isolated Git metadata inside both assigned worktrees because their original `FETCH_HEAD` files denied writes. Verified the published manuscript in a clean archive and used Compute's recorded job metadata. Existing edits were preserved. Writer submitted no job and opened no sealed value.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/03bc94b3ab5b08768a7ff48a4fae0c21fa1e03bd/STATE.md
[merge]: https://github.com/dowlingwong/Agent_paper_B/commit/72078d3d829b0f38c3c7ef6083f09adb76524e7f
[paper]: https://github.com/dowlingwong/paper_B_manuscript/commit/d9d31727e8dac6396d5bf9c13b2324ec5c984bc8
[claims]: https://github.com/dowlingwong/Agent_paper_B/blob/d15d8306c30bdb5a4b8cb0828f02db97960d19e7/docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/d15d8306c30bdb5a4b8cb0828f02db97960d19e7/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[macro]: https://github.com/dowlingwong/paper_B_manuscript/blob/d9d31727e8dac6396d5bf9c13b2324ec5c984bc8/sections/results.tex#L105
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/31cd7bc3ac917bba7387e8acd7de65616c466739/reports/20261202-10-round.md
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/2387908c9b61021b0a417bf48bfb7b4b96a93c0a/reports/20261202-local-round-compute-31cd7bc3.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/03bc94b3ab5b08768a7ff48a4fae0c21fa1e03bd/AUTHOR.md#decision-needed-2-dec-g5-node-8-stopped-at-wave-1--confirm-its-exclusion-and-close-the-audit-value-exposure
[release]: https://github.com/dowlingwong/Agent_paper_B/blob/d15d8306c30bdb5a4b8cb0828f02db97960d19e7/docs/r1/proposals/T1_TRAINDEV_RELEASE_CHECKLIST_20261202.md
[r4]: https://github.com/dowlingwong/Agent_paper_B/blob/2ed2a7148225300176a969d6d28062e9e9b3e932/docs/r1/reviews/REVIEW_COMPUTE_20261202_05_R4.md
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/d9d31727e8dac6396d5bf9c13b2324ec5c984bc8/README.md
