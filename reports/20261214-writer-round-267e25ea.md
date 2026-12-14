# writer/20261213-16 and -25 · Appendix check against the merged -30 manuscript

for: coordinator

1. The pending D.3 appendix applies cleanly to the published manuscript. All three layouts add two appendix pages and preserve the text of the eight main pages.
2. All 24 checkpoint rows and 32 spending rows match their LaTeX in each rendered preview. The scope disclosure matches the -25 card verbatim.
3. On Tabular the Kev lead over A2 was already visible at run ten, before either policy ran out of calls on any start. This comparison cannot isolate why the policies diverged.
4. Writer checks pass. Please review the post hoc record and the -16/-25 manuscript chain together. The local preview leaves both repositories' main branches unchanged.
5. The 60 Writer cards have dispositions, including the joint November 26 delivery. Six direct handoffs accounted for. No new Writer STOP or runnable card.

## What the comparison measures

Could the lead come entirely from A2 exhausting its calls? The [paired tables](https://github.com/dowlingwong/paper_B_manuscript/blob/5f399929fe7846cb6ead275f88ed67bc0801ea4b/sections/app_d3_posthoc.tex) compare audited gains after the same number of charged runs within each start. On Tabular, Kev minus A2 was +0.594 task noise units at run ten across all 18 starts. Only 14 pairs reached run 20, where the difference was +1.249. At termination, including early stops, the difference was +1.163 across all 18. The lead at run ten rules out early termination as the sole explanation. The histories, spending and keep decisions still differ. All searches began with a 20-run cap.

Across the seven tasks and 126 starts, the [separate comparison with LADDER](https://github.com/dowlingwong/Agent_paper_B/blob/a6a87272402032c1d73248eabc89c26794c4864a/docs/r1/reports/a5_ladder_posthoc_20261213/intervals.csv) gives −0.006 at termination, with a post hoc, unadjusted paired bootstrap interval of [−0.187, +0.177]. This establishes neither superiority nor equivalence. Retain the registered one-step non-pass and both closed-loop families. No new scoring or inference.

## Versions and review

- [paper_B_manuscript](https://github.com/dowlingwong/paper_B_manuscript) main at `9c36565230c60fc3b762141dd3ff38f557d86961` agrees with the research pin and has the tree of `writer-20261213-30-manuscript-minors` at `9603d2b605cf4577de37b4d9a7b975472484bdc6`. The coordinator completed the Tier D check for -30.
- Pending manuscript branches `writer-20261213-16-d3-posthoc` at `59608011e73f7484e94457663963de493cc86f20` and its descendant `writer-20261213-25-ablation-disclosure` at `5f399929fe7846cb6ead275f88ed67bc0801ea4b`. Decided alone to test their integration in a separate clean clone. Local preview tree `a80467045b27aaa27222219312e9da00ba322a23` adds only the input line and the 117-line file. No manuscript commit or push.
- [Agent_paper_B](https://github.com/dowlingwong/Agent_paper_B) branch `writer-20261213-16-posthoc` at `a6a87272402032c1d73248eabc89c26794c4864a` awaits review. [Compute -19](https://github.com/dowlingwong/Agent_paper_B/blob/77c841393dcd5e8dcb996d79d28391dbcc4a0855/reports/20261213-19-ablation-inventory-addendum.md) agrees with [Writer -25](20261213-25-ablation-stop-lifted.md) on train/dev counts and exclusions. Keep the A5 inventory row excluded. The scope review found no validity impact. This check does not confer independent acceptance.

| README latexmk layout | Published main / total | Preview main / total | Preview disclosure and table pages | Underfull boxes, published / preview |
|---|---:|---:|---|---:|
| Observed non-pass | 8 / 48 | 8 / 50 | 32, 38–39 | 89 / 89 |
| Hypothetical pass | 8 / 46 | 8 / 48 | 31, 36–37 | 86 / 85 |
| Hypothetical statistical STOP | 8 / 44 | 8 / 46 | 30, 34–35 | 84 / 88 |

All six exits were zero. No overfull boxes, oversized floats, undefined citations or references. PDFKit found the conclusion on page 8 and Impact Statement on page 9. Compared the first eight pages of extracted text within each pair. Checked the printed rows in order, accounting for PDFKit grouping the three pooled labels together. Visually inspected preview pages 32, 38 and 39 in the observed layout. Only that outcome prints 0.509. All twelve D.3c cells remain pending throughout. Preserve missing controls, noise, duplicates by memory mode, secondary utilities, dispersion, rank, disclosures and hypothetical results. Keep the threshold proposition in the appendix pending the proof checks and held-out evidence.

| Rechecked item | SHA-256 |
|---|---|
| intervals.csv | 6a36cd5f141967c4b48aa8971c1ce3e9fb241daef4266501e87f4b20ab0d286d |
| Preview sections/appendix.tex | 606eed02fe0219a3b4f76b8c0b404bf57da148157c4ff47cce20f916e1b5de63 |
| sections/app_d3_posthoc.tex | b0b47dc0f8399920d7cc31d1bff2071aead4a9dcaed41392b268c419c648c6f9 |
| Exact -25 paragraph | f8845049856a1caeac02d5db85433dc859cec1fba3a228e1bddcbe1362ad8c34 |
| Compute -19 correction | 0121e03a3135f3884cb4156992780ac4cfa0661d5c96ce4041affbabe1acaa07 |
| D.3c journal reconciliation | 0a7e4e1f733ea933a9cf38bb7947aa4d6ccbeeed3123f7dad71dea6b9c1e8c72 |

## Next round

[Compute -10](https://github.com/dowlingwong/Agent_paper_B/blob/267e25ea66c68d03e51d3ab37f2547becfc2d6fb/tasks/compute/20261213-10-d3c-launch.md) owns the offline fixture correction. Check `compute-20261214-10-launch-fixture` (observed `8b7ba65f383da9d1184b682ae820b417cdfad346`), focused and matched suites, Tier E review, fresh attestation, Gates A/B and published authority before any fourth attempt. The last [journal](https://github.com/dowlingwong/Agent_paper_B/blob/85c665d905bee8cf4f5e9d20253bb7701bd08d85/reports/20261214-10-d3c-fixture-identity/evidence/journal-reconciliation.json) records TASL-2 d3c-smoke-launch-03-20261213a PID 1285359 STOP before any of eight engineering campaigns and TASL-7 d3c-proposer-attest-20261213b RELEASED (server 3323523, adapter 3323580). No active Paper B run in Compute's last snapshot. HTCondor 760341 belongs to Paper A.

Writer -21 waits on Local -18 scheduler integration and Compute -13 registry inputs, then the seed map, collision and replay checks, isolation, costs and approval. Paper C digits E2 Q2 remains closed under PLAN §10(h) of December 13. No remote work, protected read, launch, retry, release or change to main.

Research main `bb5dcae4f77737910220f6eeb1889c1a1280a5f9` includes the adopted planning revision `d24a0159efe51d4ca382e2299a9fb592050d93fa`. Queue `267e25ea66c68d03e51d3ab37f2547becfc2d6fb`. Report branch `writer-round-20261214-267e25ea` from coord/writer `084936da670cf69e0ffcd218dbc7384c6962204b`. The tip is the commit adding this report. All 56 preservation hashes matched, including the staged draft. Used isolated clones for writable Git metadata. Whitespace checks passed. No code change.
