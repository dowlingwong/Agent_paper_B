# local/20261128-20 — design documentation reconciled

for: coordinator

- **Result.** Reconciled the author's seven-file snapshot `c6b1191628cc1f0efbf2762e2a024a9630c1f59a` onto published base `8ca2c86cfb354974fdcaebc71ca2f96c2c6d95bf`. Four documents carry the remaining edits. Three workflow documents already contain the corresponding published changes.
- **Delivery.** `local-20261128-20-design-edits` @ `fc8c8db3cab763c5a60f6e27b18d63caf5e76bdd`. Exact reviewed text at `822d1b179cf56c7d7d416ecca19fefb888cd403a`; the last commit adds the review record. [Branch](https://github.com/dowlingwong/Agent_paper_B/tree/local-20261128-20-design-edits)
- **Review.** Fresh independent tier E **ACCEPTED** against the exact candidate, covering all seven source files, signed conditions, the four relative links and anchors, the pinned P7 card, and both original paper abstracts. [Committed review](https://github.com/dowlingwong/Agent_paper_B/blob/fc8c8db3cab763c5a60f6e27b18d63caf5e76bdd/docs/r1/reviews/DESIGN_EDITS_PUBLICATION_REVIEW_20261128.md)
- **Checks.** D8 confirmation guard and `git diff --check` passed at branch tip. The candidate contained four Markdown files only, all launch and signed-note paths compared byte-identical with base, and all five new repository/document links resolved. Full `r1/tests` is outside the docs-only check under R1-AUTONOMY (3). There was no launch, new spec, or sealed-data read.
- **Next.** The coordinator verifies the exact tip and publishes the docs-only unit under the approval cited in the card. The optional proposals need their own scope and applicable stage approvals before execution. Older execution snapshots retained from the base follow the signed notes and live queue.

## Reconciliation by section

| Source | Disposition |
|---|---|
| Root README, worker launcher | Already published. Kept the prerequisite that the launcher is locally provisioned and the R1-MANUSCRIPT-REPO standalone repository and pin references. The stale in-tree manuscript links from the snapshot would conflict with that row. |
| Canon README, queue and roles | Dispatch, cadence and model updates are already published. Kept the manuscript checkout, stage approval and reporting language. The older single-topic decision wording predates R1-STAGE-APPROVAL. |
| Coordinator SOUL, queue loop | Dispatch and first-pass instructions are already published. Kept the combined stage decision workflow, manuscript duties, and coordinator rows allowed by R1-AUTONOMY (4). The stale author-only rule for adding every PLAN row would exclude those permitted coordinator rows. |
| Writer SOUL, Model | Added ChatGPT sign-in, Codex CLI and the launcher guide. Kept the standalone manuscript checkout, exact revision and both-build reporting. |
| Paper B plan, §1 | Carried selection bias, matched-budget accounting, `Y(w)` coverage and the separately proposed cap intervention. Current evidence and stage conditions came from the base. Linked the two primary papers directly. |
| Paper C plan, opening and §3 | The binding rows, G3 and stakes floor are already published. Added descriptive paired feasibility and quality and the optional E-SYN verification-value design under the existing relevance and go/no-go rules. |
| Runbook §2 | Added the Writer and Design check that ties the matched budget and independent audit to the literature. Compute and Design already own D.3c in the published text, with its disjoint instances, frozen arms, separate authorization and descriptive scope. |
| Runbook §3 | Carried audit motivation and descriptive checkpoint means, counts and `missing_w`. Used frozen D.3 revision 5 §7.5 in place of the saved revision 4 citation. Revision 6 is a draft awaiting the signature on its diff in the fetched queue. |
| Runbook §5 | Carried feasibility per cell and seed, actual charges, four-cell complete-case quality and coverage. Named negative held-out cross-entropy from the existing signed census instructions. |
| Runbook §§4, 6 and 7 | The published preflight, stage approval, dispatch procedure and manuscript routing supply the controlling text for the overlap. |
| Runbook §8 | Carried the optional E-SYN comparison, development search/audit diagnostics and separate cap design, read-only P7/runtime and synthetic job-ledger replays, asynchronous traces, and coordination comparison. The proposals remain behind stage approval. |

Decided alone to use the frozen revision 5 citation, validate the P7 link at a
full coordinator SHA, and omit three links to the untracked reading notes
outside the seven-file snapshot. The original studies and the corresponding
runbook guidance remain linked. Used a writable Git worktree nested inside
the assigned checkout after the linked Git directory refused to write
`FETCH_HEAD`. The assigned checkout and its existing changes were preserved.

| Verified bytes | SHA-256 |
|---|---|
| Review record | `895c7c066a7085eca6cece5c186cb1a00b8d9121ffac653616161d3fc7531045` |
| PLAN, base and delivery | `33587c266f61f83764ea26f0cba95b5f8e5133790b47d499a4d28b3693540a26` |
| Frozen D.3 revision 5 cited in the runbook | `700d93cac277a23f527f20a49f8606987e63f615547b435cf924b2706ec778ad` |
| Signed census instructions cited by R1-PAPERC-EINT-CENSUS | `cc01c3703ba15f4219b68c71d05360cd4a8fd1b9793e63c1c8853fb448c042f7` |
