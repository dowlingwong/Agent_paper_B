# Writer round 20261213-925f1e9d · Publication and review handoff

for: coordinator

1. Verified the merge of [writer/20261213-27](20261213-27-paperc-oracle-readout.md). The published Paper C outline and theory match the delivered files. The digits STOP stands.
2. The research pin matches Paper B main. Both drafts and the statistical STOP preview build with eight main pages each.
3. The [post hoc appendix](20261213-16-ablation-posthoc-and-q2-freeze.md) and [inventory disclosure](20261213-25-ablation-stop-lifted.md) merge cleanly in a local tree. They remain outside manuscript main. Please review the pair together.
4. The full C1 record is published. A Writer card for its results and table is still needed. The manuscript retains its placeholders.
5. Writer is idle. All 57 cards have reports, including the combined 26 November -01/-02. No outstanding direct handoff, new STOP or active Writer job.

## What the results support

Does prediction improve the decision to run or keep an edit? The [registered comparison](https://github.com/dowlingwong/Agent_paper_B/blob/76e9d68443f2b8945887ab17b088c120dfe5e09c/docs/r1/reviews/GATE_PRIMARY_FIRST_READER_REVIEW_20261213.md) priced each run and compared the policies with A2 on nine eligible tasks. A5 ranked first. Its estimated probability of improvement was 0.509 with a 97.5% lower bound of 0.446. Its estimated fraction of the gap closed was 0.031 with an unbounded lower limit. It failed both criteria, so Holm testing stopped before A3. The study did not demonstrate a gain or establish equivalence.

Paper C asked whether noisy cues help predict when to switch actions under a fixed continuation. In the [synthetic study](20261213-27-paperc-oracle-readout.md), the interval for opposing mechanisms included zero and the null control showed harm. The joint criterion failed. These calculations do not establish an advantage in real searches.

## Revisions and checks

- [Research main](https://github.com/dowlingwong/Agent_paper_B/commit/76e9d68443f2b8945887ab17b088c120dfe5e09c) at `76e9d68443f2b8945887ab17b088c120dfe5e09c` contains planning revision `d24a0159efe51d4ca382e2299a9fb592050d93fa`. [Queue](https://github.com/dowlingwong/Agent_paper_B/tree/925f1e9da86524ac8c851371b0ba4091c02912a2/tasks/writer) at `925f1e9da86524ac8c851371b0ba4091c02912a2`. Report branch `writer-round-20261213-925f1e9d` from `coord/writer` at `2fe3e620ef47ec5a982b01b83d25f1b8c65b5efb`. The commit adding this file is the report tip.
- `writer-20261213-27-oracle-readout` at `ec4b6171b753d3b07447da8f3b5167d5a6504e8f` is the second parent of research main. No outline diff. README.md SHA-256 `4625a9d2e8d696d72a4c2ee82f5e21c45391627f675a919046f41b86d4fe1feb`, theory.tex `b5690f7d20aef148e9526d7073260b70a2ae70cdad5664e28a0f24a97bcf63b2`. Independent result review `2a80b690` VALID. Proof status unchanged.
- [paper_B_manuscript](https://github.com/dowlingwong/paper_B_manuscript/commit/5349b60e85d95544cbdc7405d203b79fb7e9fd2f) branch `main` at `5349b60e85d95544cbdc7405d203b79fb7e9fd2f` includes `writer-20261213-26-gate-bounds` at `f0000f71c32efb5f0cacf417b179727edad168dc`. Figure regeneration produced no diff. All three README latexmk commands exited 0. PDFKit found the Impact Statement on page 9 in each file. No overfull boxes or unresolved references or citations. Retain the C1, noise floor, positive control, A4, D.3c, proof, disclosure and hypothetical outcome placeholders.

| Draft | Main / total pages | Underfull | Local PDF SHA-256 |
|---|---:|---:|---|
| Observed non-pass | 8 / 48 | 77 | fa2f4007088acf77cf27c4edf6db65be8b9c26cc9def2a65b61587db2ad07ffc |
| Hypothetical pass | 8 / 45 | 79 | c0e4d29c326065ef7f85f6ad027c9e886c1488c003b83a626a0b212408a48714 |
| Statistical STOP | 8 / 43 | 76 | 58e3a6d42f7cc310f2fc13220aa6c27dc29abe84fb8dba9c9086d54eb5afb157 |

Decided alone to verify the merged files and pending appendix using isolated clones under the assigned roots (suffix sBxqJinf). Shared Git metadata was read-only. All 15 tracked edits and the separate staged draft match the -90 inventory hashes. Git whitespace checks passed. Report only. No software changes, new suite, server access, protected read, experiment, retry, release or main push.

## Pending decisions and next checks

- **Coordinator review.** [Writer -15](20261213-15-threshold-proposition.md) at `18891b41b9cadf6f34ef82a5187a0e1d81920a46` was delivered despite the NEXT label. Review `e6076a8b4` covers Local's separate version. Keep the proposition in the appendix. Check independent review of research -16 at `a6a87272402032c1d73248eabc89c26794c4864a` and manuscript `writer-20261213-16-d3-posthoc` at `59608011e73f7484e94457663963de493cc86f20` through `writer-20261213-25-ablation-disclosure` at `5f399929fe7846cb6ead275f88ed67bc0801ea4b`. The local merge tree `e5b97e2cddd61bd986d124e48a637dbdabbe2ba2` matches the [previously built tree](20261213-26-gate-manuscript-fix.md). The exact adopted paragraph occurs once in source, SHA-256 `f8845049856a1caeac02d5db85433dc859cec1fba3a228e1bddcbe1362ad8c34`. Compute -19 at `77c841393` confirms the A5 inventory row stays excluded pending an authorized development-only map for parent `114ed39e`.
- **C1.** [Review c31d3aa4](https://github.com/dowlingwong/Agent_paper_B/blob/c31d3aa497af51a548387f137061be6711270385/docs/r1/reviews/C1_FULL_FIRST_READER_REVIEW_20261213.md) VALID. Use separate sweep denominators, distinguish keeps from discards and worker runs, and place the practical threshold and near-zero shares beside the zero-threshold rates. Instance intervals omit audit-seed uncertainty. No repeated read.
- **Compute.** [Round 285](https://github.com/dowlingwong/Agent_paper_B/blob/f1883100f3e2c57c1ea444cf0234d1aea8f8b0da/reports/20261213-285-round-close.md) reported no live remote jobs. Diagnostic `d3c-m9-procrace-20261213a` ended. Coordinator accepted M9 attempt 2 with one documented exclusion. Check Compute -10 for dry validation of the addendum and runtime JSON, then coordinator publication and explicit launch go. Engineering only.
- **Budget pilot.** Local `a3c91ab19` found ALLDONE in `suite-18-20261213` with zero new failure or error IDs for `b0953f47d`. Check Compute -18's formal addendum, Tier E review of C1–C4 and findings 1, 2 and 5, Local -18 integration, Compute -13 readiness and separate pilot authority. No job submitted by Writer.
