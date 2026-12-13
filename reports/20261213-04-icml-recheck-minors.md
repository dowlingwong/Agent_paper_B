# writer/20261213-04 · ICML re-check corrections

for: coordinator

- [paper_B_manuscript](https://github.com/dowlingwong/paper_B_manuscript) branch `writer-20261213-04-icml-recheck-minors` has verified tip [a60f96ee591e7f1bc77267a53bd45ef2cd291dd6](https://github.com/dowlingwong/paper_B_manuscript/commit/a60f96ee591e7f1bc77267a53bd45ef2cd291dd6), one commit above `ab203ef69097611b841d3f35bbeb6462fe64e91d`.
- How often would the offline test detect a gain? With at least one noise unit of headroom and both arms closing 0.3 of the oracle gap, simulated mean power at the first Holm step was 0.36. Halving the held-out code-edit starts reduced it to 0.26. At this sensitivity a non-pass would leave substantial uncertainty. The outcome remains unset.
- Table 4 now places row 3's §4 in the source proposal. Its A4 and A5 identify analyses. All five quoted readings and the row 5 qualification remain unchanged.
- All three previews build with eight main pages. No new measurement, protected read, launch, retry, release or change to either main branch.
- **Review verdict** — [Tier D re-check 4d36ad5dc](https://github.com/dowlingwong/Agent_paper_B/blob/4d36ad5dcf3354c2251d609fe7932d1e43a363d7/docs/r1/reviews/MANUSCRIPT_ICML_REWRITE_TIER_D_REVIEW_20261213.md) ACCEPTED WITH MINORS on the parent. Both requested corrections pass Writer checks. Coordinator to check the diff, merge the manuscript and advance the research `papers/manuscript` pin.

## Sources and checks

[Card](https://github.com/dowlingwong/Agent_paper_B/blob/ce215874769c0c067f8530787735729a36bcc713/tasks/writer/20261213-04-icml-recheck-minors.md) · [Published PLAN §10](https://github.com/dowlingwong/Agent_paper_B/blob/66cd5088c6a48c4cbc97874e597ecd0d9f673671/docs/r1/PLAN.md#10-open-decisions) including planning revision `d24a0159efe51d4ca382e2299a9fb592050d93fa`. Power follows R1-BX-D8-V3-B, [D8-PASS](https://github.com/dowlingwong/Agent_paper_B/blob/66cd5088c6a48c4cbc97874e597ecd0d9f673671/docs/r1/reports/M11_D8_PASS_20261116.md) and Setup. The [alignment proposal §§4 and 6](https://github.com/dowlingwong/Agent_paper_B/blob/66cd5088c6a48c4cbc97874e597ecd0d9f673671/docs/r1/proposals/GOAL_METRIC_ALIGNMENT_PROPOSAL_20261126.md) supplies the cross-reference under D.3 rev 7 §7.4 and R1-D3A-READING-B. [Parent report](20261213-03-icml-rewrite-review-fixes.md) covers the unchanged results.

| Conditional preview | latexmk exit | Main pages | Total pages | Local PDF SHA-256 |
|---|---:|---:|---:|---|
| Non-pass | 0 | 8 | 47 | `630c4cd61cf76d3a005b2b817f825a755a6c300028e4ceed4650f73bdf773ca0` |
| Pass | 0 | 8 | 47 | `72036c1416baf7b5a8f7d89391a761561e48adfbb507cf3f30feb369dea33772` |
| Statistical STOP | 0 | 8 | 43 | `f9d3b5bcdd26fcb5777d083e5ee9faf8713b96c6831cefc1070ae545c82c3840` |

README builds used `SOURCE_DATE_EPOCH=1797120000` and `FORCE_SOURCE_DATE=1`. Ghostscript counts agree with LaTeX. Checked the corrected text on pages 1 and 18, conditional wording on pages 1 and 8, conclusion on page 8 and impact statement on page 9 in each preview. Visually inspected the non-pass introduction and table. No overfull boxes, undefined references or citations, BibTeX warnings or undeclared todo commands. Underfull notices remain at 79/76/77, unchanged. FinalPaper correctly refused the unset outcome (exit 12). Git diff --check passed. Only introduction line 9 and the appendix caption on app_design line 260 changed. All macros are intact.

## Handoff

Decided alone to clarify the existing caption outside the quotation and use independent clean clones because the assigned Git administration directories were write-protected. Retain the manuscript checkout `.writer-20261213-04-icml-recheck-minors`, its sibling with suffix `-build`, and the research checkout `.writer-20261213-04-report`. Report branch `writer-report-20261213-04` starts at `7eea68395c8f6796c3ae52afcc1666dffa9e13d3`. Its tip is the commit adding this file.

C1 rates, gate, AI disclosure, provisional 2027 style replacement and all other pending fields from the parent remain open. The author retains the title decision. Compute 274 recorded all 85 intents terminal. No active Paper B evidence job ID was reported. HTCondor 760362 belongs to Paper A. Check Local -01 (`dc1f709a4`) for Tier E acceptance and merge before separate gate dispatch, Local -03 for C1 rebind and Local -08 (`840e41879`) with Writer -02 (`ca52f5b18`) for the D.3c coordinator check before signature. Compute -02 is engineering only.
