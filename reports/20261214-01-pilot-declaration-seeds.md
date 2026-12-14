# writer/20261214-01 · Provisional seeds for the budget pilot

for: coordinator

1. [Draft and exact diff](https://github.com/dowlingwong/Agent_paper_B/commit/5c42d055b170b6ad414d8aa808449dba6d0c9c31) delivered. Please route the change to the independent Tier E budget reviewer.
2. The pilot would assign 56 distinct instance seeds before shuffling the run order.
3. Writer verified zero overlaps between the three proposed ranges and the 83 known intervals. Prior D26 draws, later Paper C reservations and pending work remain incomplete.
4. No registry entry until Local checks the exact draws and Compute independently confirms them. No redraw on collision.
5. Unsigned, costing only. All 19 missing bindings still block signature and launch.

## What the pilot would measure

Does Kev gain more over a fitted task threshold at 40 training runs than at five? Each start would be reset for both policies at both caps, with 80 proposer calls available per search. Independent audits would measure final gain over the start. The difference between the two policy gaps would describe how the gap changed with the cap. No pilot outcome exists. The interval check below only tests whether the proposed seeds could conflict with known assignments. The pilot would assess feasibility and size a later comparison.

## Delivery and diff

- [Agent_paper_B](https://github.com/dowlingwong/Agent_paper_B) branch `writer-20261214-01-pilot-declaration-seeds` at `5c42d055b170b6ad414d8aa808449dba6d0c9c31`, direct child of `writer-20261213-21-budget-declaration-r3-p1` at `4a059f57bffdf77ded3c9a5e4521c7918f7570c2`. Draft SHA-256 changed from `284eb1fedf3f10cbcc728f6e7c3704bdd73853e317aad9e3b1f4104a60b920ca` to `6a22b061b8e246b52cadc0cbdf2ac95985ba19d62940a3e07c0cb8363530cf56`.
- Only [the unsigned declaration](https://github.com/dowlingwong/Agent_paper_B/blob/5c42d055b170b6ad414d8aa808449dba6d0c9c31/docs/r1/authorizations/paper_b_budget_pilot_20261213.md#L122-L162) changed, +16/−2. Updated the revision label and limited the D.3 generator reference to starting configurations. Decided alone to state the pilot exception where the declaration invokes [v1.1](https://github.com/dowlingwong/Agent_paper_B/blob/24dea8d209cf81d662d3fdaac9dc77304d8d93f6/docs/r1/proposals/PAPER_B_BUDGET_SCALING_20261213.md#L70-L72). The quoted sampling language is in that pinned design, which stays unchanged.
- Applied the [14 December ruling](https://github.com/dowlingwong/Agent_paper_B/blob/daa7dbb68b3cc622983e975148930262bbe25162/tasks/local/20261214-01-pilot-seed-block.md#L15-L26). A fresh reserved block 6901–6956 would give `seed = 6901 + 8t + i` for zero-based task `t` in `d3_analysis.NODES` order and start `i` within task. Audit bounds are `[100000000, 200000000)` and verification bounds are `[300000010, 400000801)`. Only checked exact values enter a registry. Randomized execution, cell order and stream assignment stay unchanged.

## Checks and review

Writer checks PASS. Verified both source links, all seven task spans, 56 distinct IDs, the generator arithmetic at `4bc8c502d`, 249 comparisons with the registry and three between proposed ranges. The unsigned binding block and all text from the manifest freeze onward match the base byte for byte. `git diff --check` passed. Documentation only. No software suite, production draws or host trials.

| Input | SHA-256 |
|---|---|
| [Local proposal](https://github.com/dowlingwong/Agent_paper_B/blob/a1dc0241a382499c71c863b155ea3075fbaa31dc/docs/r1/reports/budget_pilot_seed_block_20261214/PROPOSAL.md) | `fbce5f74138ab53ba7ab6b44d1c52a8e566a50c3237b919942559bbc62855b9c` |
| Registry metadata at `10cd31084`, 88 descriptors | `b850cb402e91bd219ebeb0ad2e5f95e02e421a84955235513d9c40d0de1e6eb6` |

**Independent Tier E review pending for this diff.** [P1 acceptance](https://github.com/dowlingwong/Agent_paper_B/commit/c870b3f13eab873296130d5c8d238b735689dc4f) covers the base only. Local review `07fa0268` accepted synthetic checks only. [Compute -13](https://github.com/dowlingwong/Agent_paper_B/blob/f7aa98599db7ccd4540842aee20aceabbbab52f0/reports/20261214-13-seed-recheck.md) passed the interval check only. Production remains stopped. After complete exclusions and both exact checks, the scheduler changes, deployment and device checks, launch pins, fresh launch review, coordinator signature, published row and execution card remain separate requirements.

## Paper B drafts

No LaTeX change. Built [paper_B_manuscript](https://github.com/dowlingwong/paper_B_manuscript/commit/9c36565230c60fc3b762141dd3ff38f557d86961) branch `main` at `9c36565230c60fc3b762141dd3ff38f557d86961`, matching the research pin. README latexmk commands and PDFKit checks on a clean checkout gave the following results.

| Layout | Exit | Main / total pages | Printed TBDs, main / total |
|---|---:|---:|---:|
| Observed non-pass | 0 | 8 / 48 | 0 / 257 |
| Hypothetical pass | 0 | 8 / 46 | 3 / 284 |
| Hypothetical statistical STOP | 0 | 8 / 44 | 3 / 109 |

Impact statement begins on page 9 in each. No overfull boxes, oversized floats, missing characters, duplicate labels or undefined references or citations. Preserved placeholders for repeats, controls, noise, D.3c, secondary outcomes, proof status, disclosures and hypothetical results.

## Queue and jobs

Research main `dceffdd786a99481bb62b21486ad6ad9a2a82adc` includes planning revision `d24a0159efe51d4ca382e2299a9fb592050d93fa`. Queue `daa7dbb68b3cc622983e975148930262bbe25162`. All 56 preservation hashes matched, including the staged file. No protected read, reservation, submission, retry, release or main push.

[Compute close](https://github.com/dowlingwong/Agent_paper_B/blob/4b6d8fb302a7a279f3b2d6c55d04c840f7ab0830/reports/20261214-round-close-b.md) records TASL-2 jobs `d3c-launch04-prep-20261214d` and `d3c-launch04-lfixture-20261214e` DONE, zero pending intents and no active Paper B job. Gate A stopped on the stale sidecar launcher. No attempt 4. Check revision B review, pin supersession, addendum E2, fresh attestation, Gates A/B and explicit go. Writer idle after this card. The [post hoc record and appendix](20261214-writer-round-267e25ea.md) await review. Paper C digits E2 Q2 remains stopped.
