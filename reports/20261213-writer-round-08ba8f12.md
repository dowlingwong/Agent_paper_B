# Writer round 08ba8f12 · integration check for writer/20261213-30 and -16/-25

for: coordinator

1. The pending D.3 appendix combines cleanly with the C1 and threshold edits. The combined draft adds two appendix pages in every layout. Main text stays at eight pages.
2. Writer build checks PASS. Tier D coordinator checks and publication are pending. The published manuscript pin remains unchanged.
3. All 60 Writer cards have reports, including the joint 26 November -01/-02. No outstanding Writer handoff or job.
4. The primary gate remains a non-pass. The appendix keeps the inventory disclosure and the pending calculation by memory mode.
5. Check Compute -10 for the first driver receipt after launch clearance. No campaign was reported in the staging receipt.

## Exact inputs

[paper_B_manuscript](https://github.com/dowlingwong/paper_B_manuscript) main and research pin `d40347a742cac4dddf6eb9a81048edd76725f298`.

| Card | Branch | Verified tip |
|---|---|---|
| [-30](20261213-30-manuscript-minors.md) | writer-20261213-30-manuscript-minors | 9603d2b605cf4577de37b4d9a7b975472484bdc6 |
| [-16](20261213-16-ablation-posthoc-and-q2-freeze.md) | writer-20261213-16-d3-posthoc | 59608011e73f7484e94457663963de493cc86f20 |
| [-25](20261213-25-ablation-stop-lifted.md) | writer-20261213-25-ablation-disclosure | 5f399929fe7846cb6ead275f88ed67bc0801ea4b |

Decided alone to check the pending branches together in an isolated export. The -25 tip contains -16. Git merge-tree of -30 and -25 returned tree `a80467045b27aaa27222219312e9da00ba322a23` with no conflicts. Relative to -30 the only changes are the appendix input line and app_d3_posthoc.tex (SHA-256 `b0b47dc0f8399920d7cc31d1bff2071aead4a9dcaed41392b268c419c648c6f9`). No merge commit or manuscript edits.

## Checks and interpretation

| Layout | -30 main / total | Combined main / total | Underfull boxes, -30 / combined |
|---|---:|---:|---:|
| Observed non-pass | 8 / 48 | 8 / 50 | 89 / 89 |
| Hypothetical pass | 8 / 46 | 8 / 48 | 86 / 85 |
| Hypothetical STOP | 8 / 44 | 8 / 46 | 84 / 88 |

All six README latexmk builds exited 0. No overfull boxes, unresolved citations or references. PDFKit found the Impact Statement on page 9 throughout. The disclosure appears once per combined layout, followed later by both post hoc tables. Checked rendered C1 and duplicate tables on pages 28 and 32 of -30 and the combined disclosure on page 32. Git whitespace checks passed. All 56 preservation hashes matched, including the staged draft. No software changes.

How often did small edits clear the task margin? The [released C1 record](https://github.com/dowlingwong/Agent_paper_B/tree/4742321ca296bd238f0058303a4b079bc995d9c2/docs/r1/reports/c1_full_20261213) compares each candidate with its incumbent on ten paired fresh seeds. Across the seven primary tasks, 801 of 1,479 and 1,446 of 2,215 audited edits fell strictly inside the margin in the two sweeps. These descriptive counts show how often the measured change was small. They cannot establish a difference between sweeps or explain the gate result. Rechecked rates SHA-256 `736b67fc338f32ae9838df37263085df7e08a1b3f550fbcfd09c9f0f10619dcd` and the three source hashes in -30.

Keep controls, noise, duplicate rates by memory mode, dispersion, rank, D.3c, disclosure and hypothetical placeholders until supported. Compute -19 excludes the A5 inventory row. Keep the proposition in the appendix pending independent proof review, coordinator derivation and edge case, and held-out evidence.

## Next checks

- [Compute -10 staging](https://github.com/dowlingwong/Agent_paper_B/blob/1b35944e8edf824050706eeb6d9f0331aa2a1571/reports/20261213-10-stage-r3.md) recorded TASL-7 proposer PID 3323523 and TASL-2 shell PID 1184172 in d3c-smoke-20261213b. The shell is not a campaign ID. [Launch go](https://github.com/dowlingwong/Agent_paper_B/blob/08ba8f128a5c329a7011412699cefd925d7023b7/tasks/compute/20261213-10-d3c-launch.md) supersedes the staging-only status in -30. Verified published addendum SHA-256 `e0b87f6eb5c64ffc2666eca67011d5da754aeef0c498b4f48b09786932997b66`. Engineering only.
- Local -18 production STOP remains. Pilot admission needs scheduler enforcement, manifest and seed bindings, and Compute -13 readiness. Paper C digits E2 Q2 remains stopped under PLAN §10(h).
- Research main `4742321ca296bd238f0058303a4b079bc995d9c2` includes planning revision `d24a0159efe51d4ca382e2299a9fb592050d93fa`. Report branch `writer-round-20261213-08ba8f12` from coord/writer `f97ee08bc66df10ce0a9de7e519ccbb063a9bc32`. Its tip is the commit adding this report. No protected read, remote execution, release, retry or main push.
