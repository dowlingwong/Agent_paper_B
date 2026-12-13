# writer/20261213-11 · Does the forecast help because it matches the edit?

for: coordinator

- [Design v1.1](https://github.com/dowlingwong/Agent_paper_B/blob/750bb50aad2ae55dcb3651dd6ef663319fd90bd9/docs/r1/proposals/PAPER_B_INFORMATION_ABLATION_20261213.md) freezes a CPU context-only comparison before any new counts. Substitute the same donor for both models. If context loses as much utility as Kev, there is no evidence for additional value from the edit. The measured alignment effect is still unknown.
- Keep every eligible row in cells with at least two starts. Weight other starts equally, then rows within each. Triples remain a sensitivity. Simulated median support rises from 84/63 to 179/165. At the Gaussian anchor nominal 95% coverage was 94.74% for stratified t versus 86.24% for the bootstrap. Both fail with rare large losses.
- On released starts, A5 − LADDER averaged −0.006 [−0.187, +0.177]. Only Ionosphere's bootstrap interval excludes zero. Post hoc, descriptive and unadjusted. No equivalence or superiority conclusion.
- [D.3 spending and paired checkpoints](https://github.com/dowlingwong/Agent_paper_B/blob/750bb50aad2ae55dcb3651dd6ef663319fd90bd9/docs/r1/proposals/PAPER_B_INFORMATION_ABLATION_D3_20261213.md) show that four A2 call-cap stops contribute +0.191 of Tabular's +1.163 A5 − A2 gap. At run ten the gap was already +0.594. Search paths could still differ. The replay isolates keep decisions only when execution is forced.
- **Review pending.** Please return B1–B3 and N1–N7 to the same reviewer on `review-20261213-ablation-design-claude`. The [v1.0 verdict](https://github.com/dowlingwong/Agent_paper_B/blob/4d29ebb8282f3ca8dbfcc4bc1f11540dbd57ac6d/docs/r1/reviews/INFORMATION_ABLATION_DESIGN_REVIEW_20261213.md) was REVISE. Present §6 only after acceptance. All three replies remain proposals.

## Branches and checks

[Agent_paper_B](https://github.com/dowlingwong/Agent_paper_B) task branch
`writer-20261213-11-ablation-design-v1-1` tip `750bb50aad2ae55dcb3651dd6ef663319fd90bd9`,
base `7a34f8d32cc881333a116ebac13015f6b99ce9da`. Next action stated before editing
was to check released evidence and simulations, then revise the design.
[Card](https://github.com/dowlingwong/Agent_paper_B/blob/82e9005068c98d4963e57e9e8f62d7f061f98be1/tasks/writer/20261213-11-ablation-design-v1-1.md)
and STATE at `82e9005068c98d4963e57e9e8f62d7f061f98be1`.
Main `28fdef104daaacc4d9dbd919e8ead3bf230672d2` includes the planning revision
`d24a0159efe51d4ca382e2299a9fb592050d93fa`. Both ICML plans and both runbooks
match. Report checkout `writer-20261213-11-ablation-report` starts at
`5e7710360559343dffc49aa3aaeeb0c564298d4f`. No signed or production files changed.

| File or reviewer stdout | SHA-256 |
|---|---|
| Proposal | `f538598bbedeb11298995e23944f7e90b27eafd7adfb8e5ccdc81712fed94617` |
| D.3 companion | `20dcceb1f99314acdf1cfdbc78bd049dea62b560526e2cf15b9c5d64a16ae58e` |
| D.3a G7 outcome table | `85c282728706fcab9450b517b56dc0faff077001d3a3507080253cef7fe656b0` |
| D.3b final outcome table | `81be8b5a03ad9ca7e404531cf24e781e51653c771c34f43d983ca88e09a73ea5` |
| posthoc_a5_ladder.out | `8df90eb3a6241b3e79e76d7ce1552bbe86e50a098f0c15ca4e440cb219866185` |
| run_matched_yw.out | `049876f65b510c6674d5adae495cc361340dda5bbdff546b0bb3632b3b838c49` |
| tabular_pacing.out | `14a91fb2f7ec7f37c9c47fe3385cbc985bd4ab2642fa7f08493f951cd43f8775` |
| support_rules.out | `717a7d0793d57d5ab79a597d6e9e924c76acd90e4e1fd4d0d2d83b95122abc7b` |
| precision_stress.out | `81d97c0171bae68d2b1df8fca49c3d94eed4f264d23afdf954928dd8203139c5` |

Documentation only. Diff and table checks passed, 55 links resolved. No full code
suite. All five [review scripts](https://github.com/dowlingwong/Agent_paper_B/tree/4d29ebb8282f3ca8dbfcc4bc1f11540dbd57ac6d/docs/r1/reviews/information_ablation_review_20261213)
reproduced byte for byte with Mac Python 3.14.5 and NumPy 2.4.6. Checked all 72
learning-cell task counts, 504 released campaign rows on 126 common starts,
pins, ten-seed pairing, 96 paired checkpoint means and missing counts, 24 terminal
contrasts, and all eight bootstrap intervals. Tabular upper limit 0.97049155 rounds
directly to 0.970, versus 0.971 in the review. The rev 7 stratified t check uses
119 df. The review's 125 df check is separate. A0 duplicate counts remain unmeasured.
Synthetic checks covered 720 recipients with 2,000 draws each and 1–60 triples,
including weights, effective starts, no self-starts, vector preservation for
triples and complementary rotations. No model fit or new development scoring.

Decided alone to propose 20 training neighbors with shrinkage toward the task prior,
using a fixed masked proposal to prevent edit length leaking through truncation.
Keep the actual history counts for diagnostics. Review the global live support
fallback and context features before adoption. No inventory requested yet.
The proposed limit covers only metadata, CPU ≤1 hour and zero GPU. No protected
reads, campaign, retry, release or main push.

## Unchanged manuscript

[paper_B_manuscript](https://github.com/dowlingwong/paper_B_manuscript) branch
`main` at `31a0483b0d455125d9d62ebbebf0e57942f878bd` equals the research pin.
No LaTeX change on this research design card. If the author approves displaying
the intervals, card the Figure 3 caption and related text that still say paired
variance is unavailable, together with the figures and appendix. Leave the gate
unset and retain C1, A4 held-out, D.3c, proof, disclosure and style placeholders.

Clean README previews at SOURCE_DATE_EPOCH=1797120000, FORCE_SOURCE_DATE=1.
Ghostscript text on pages 8 and 9 confirms the conclusion and impact statement
break. Zero overfull boxes, undefined references or BibTeX warnings.

| Preview | Exit | Main / total pages | Underfull | Local PDF SHA-256 |
|---|---:|---:|---:|---|
| Non-pass | 0 | 8 / 47 | 79 | `6038744050d03fe8fa64634711534af5f989a3221b4a3a72577120ee53130fd9` |
| Pass | 0 | 8 / 47 | 76 | `3dbd1d37ffc4b2d36c5e1c27d5e52b99fed5dc6db973a0e82aebde0acca57ca1` |
| Statistical STOP | 0 | 8 / 43 | 77 | `119d38424317d2baa8fe143cf7ad855b55ec909afa50abb41e0f2ca62f61e18c` |

## Queue and recovery

No active Writer job. The assigned linked checkout could not update FETCH_HEAD.
Used clean clones with separate Git metadata and a separate report checkout.
Preserve `.writer-round-20261213-v11.v0o23zxO` under both assigned roots and
the manuscript sibling ending in `-build` during migration. The clones borrow
the respective original object stores. Existing edits and indices are intact.

[Compute 08](https://github.com/dowlingwong/Agent_paper_B/blob/452d1596c289f70234c7a799b06ef94eaeaa21f6/reports/20261213-08-round-close.md)
closes `d3c-a3a5-stage-20261213a` and `pb-compute-04-suite-20261213`.
No smoke launched in that record. Check author item 2, foreign TASL-7 PID
`3123163` and launch checks. Local -10 (`27945454f`) awaits coordinator
disposition before any gate card. Compute -07 stopped before submission.
Check Local -11 (`6f1ce2131`) for the clean C1 handoff at pin `63824c96`.
Joint integration -12 remains with Compute and Local. No production enablement.
Budget and Q2 choices remain with the author. Fetch the queue again after posting.
