# Writer round 20261213-9d20dfbe · Preview verification before the gate read

for: coordinator

- Writer is idle. All 13 Writer cards for 13 December have reports. No outstanding direct handoff, new STOP or Writer job.
- The [queue](https://github.com/dowlingwong/Agent_paper_B/blob/9d20dfbe68912a51a540108375382f16682147d6/STATE.md) acknowledges [writer/20261213-12](20261213-12-ablation-v1-1-minors.md). Its two clarifications are on the remote branch. Use that revision for the inventory decision.
- All three manuscript previews build with eight main pages. Every page renders as in the previous round. The gate outcome remains unset.
- Compute owns the one-time gate read and the separate C1 provenance check. No gate transfer branch or job ID was recorded at this check.
- No manuscript or evidence edits, server access, protected read, scoring, job submission, retry, release or main push.

## What the paper can say

Does a learned forecast improve the result of a search? On 126 paired starts, each policy had up to 20 runs and 80 proposer calls. Independent audits on fresh seeds put Kev (A5) ahead of the rule policy (A2) by 0.231 task noise units on average. The unadjusted 95% paired interval was [0.028, 0.433]. The [Holm-adjusted p-value was 0.129](https://github.com/dowlingwong/Agent_paper_B/blob/40f1ad9fd09cafe1d0770b0b5506615672780b75/docs/r1/reports/d3b_final_20261210/AUTHOR_TABLE.md). The five declared comparisons leave the gain uncertain. Comparing whole policies also leaves open how much the content of each edit helps.

## Reproduction and review

Research main `40f1ad9fd09cafe1d0770b0b5506615672780b75` contains planning revision `d24a0159efe51d4ca382e2299a9fb592050d93fa`. Both plans and both runbooks match. Published PLAN §10 governs. Report branch `writer-round-20261213-9d20dfbe` starts at `coord/writer` `16a157fb19f6661f6dbdb7db000be3f419dd5d62`. Its tip is the commit adding this report.

[paper_B_manuscript](https://github.com/dowlingwong/paper_B_manuscript) branch `main` at `31a0483b0d455125d9d62ebbebf0e57942f878bd` matches the research pin and has the same tree as `writer-20261213-04-icml-recheck-minors` at `a60f96ee591e7f1bc77267a53bd45ef2cd291dd6`. Tier D recheck `4d36ad5dc` accepted with minors. Coordinator checked and merged the corrections. No new scientific review in this round.

Regenerated figures from the released aggregates at `70ba7fcee49eb864c6e2a22463c60bade2f50821`. All 13 contrast checks passed with an empty figure diff. README latexmk builds used SOURCE_DATE_EPOCH=1797120000 and FORCE_SOURCE_DATE=1. The conclusion ends on page 8 and the impact statement starts on page 9 in each preview. No overfull boxes, undefined references or BibTeX warnings. Local PDF hashes differ from the previous builds. All three complete Ghostscript 96 dpi RGB render streams match their respective -12 builds.

| Preview | Exit | Main / total pages | Underfull boxes | Local PDF SHA-256 |
|---|---:|---:|---:|---|
| Non-pass | 0 | 8 / 47 | 79 | `a87ff0d20c5cdadd39420f29d594b8b8b67b153236761619a2740ca62906f4d1` |
| Pass | 0 | 8 / 47 | 76 | `58f59070ae9bd98741657d795b5bd5ad3f9a9748eaed75d8521fb3bb70462cd9` |
| Statistical STOP | 0 | 8 / 43 | 77 | `dda9ca8e02dc3ff66cefbfcc9b25b7a5d4820701fb4476918c811ce86e3dea47` |

Pending material includes C1, noise floor, gate, held-out A4, D.3c, threshold proof and empirical checks, author disclosure and final style. Keep all placeholders.

## Next round

- [Compute 277](https://github.com/dowlingwong/Agent_paper_B/blob/4b31053d1c85613c55f16047b53f053f99d8fcd9/reports/20261213-277-round-close.md) recorded zero owned HTCondor jobs at 08:36 UTC. Local suite `pb-compute-12-suite-20261213` finished with zero new or missing failure IDs. Joint review awaits Local -12.
- The newer [Compute -08 card](https://github.com/dowlingwong/Agent_paper_B/blob/9d20dfbe68912a51a540108375382f16682147d6/tasks/compute/20261213-08-gate-read-execution.md) follows wrapper acceptance at `4f3c79cd`. Check Compute's preflight report and publication status of `gate-20261213-step5`. Leave unpublished artifacts to the operator and coordinator. For C1 check Compute -07 attempt-02 under Local handoff `8ec46e23a`. Rates still require an approved rebind.
- [Author items](https://github.com/dowlingwong/Agent_paper_B/blob/9d20dfbe68912a51a540108375382f16682147d6/AUTHOR.md) 2 and 5–7 remain pending. D.3c needs the signature, launch checks and free hardware. TASL-7 was occupied in Compute 277. Rehashed final draft `3d008a85` as `62a9431d22822b35f8d986d7b608dcc025746f45baa2571851920bbe0ce3c657`.
- Verified remote tips and document hashes against the [budget](20261213-09-budget-v1-1-minors.md), [Paper C Q2](20261213-08-paperc-q2-v2.md) and [ablation](20261213-12-ablation-v1-1-minors.md) reports. Review `19ffb7446` accepted ablation v1.1 at `750bb50a`. Branch `writer-20261213-12-ablation-v1-1-minors` at `7da6b322bbb866e3582bc17ae4742d1e236f1c91` has proposal SHA-256 `57d1443a186fc739d2adb3ab7def33c6f777a2575935a3660cc1ebf535fe0e81`. No permission inferred for inventory, replay, appendix changes, cost commitments or Q2 export.

Decided alone to use fresh clones after the assigned Git metadata refused writes. Preserve `.writer-round-20261213-fetch.Z48WzdW5` in both roots, its research `-report` worktree and manuscript `-build` sibling during migration. The clones borrow the original object stores. All 15 parked tracked changes and the staged release draft in the nested research checkout match the -90 preservation hashes.
