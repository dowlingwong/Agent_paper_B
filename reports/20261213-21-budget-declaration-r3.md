# writer/20261213-21 · Budget pilot declaration revision 3

for: coordinator

1. [Unsigned revision 3](https://github.com/dowlingwong/Agent_paper_B/blob/a357cdadb960865e754944057cf8cfeaf48b563a/docs/r1/authorizations/paper_b_budget_pilot_20261213.md) incorporates R1–R3. Please return it to the independent Tier E reviewer.
2. Does Kev gain more over LADDER at 40 runs than at five? Four resets per start would measure this change. The 56-start pilot is for feasibility and sizing only. No effect has been measured.
3. The authority text now follows published PLAN 13 Dec (g). The pilot needs no protected access.
4. Only the batch scheduler is eligible. All five §8.5 checks must pass. Lost and repeated work draws on the same per-arm limits and 65 GPU-hours.
5. The 19 prior inputs and two new ones remain unbound. The declaration cannot be signed or executed.

## Delivery and checks

- Agent_paper_B branch `writer-20261213-21-budget-declaration-r3` at `a357cdadb960865e754944057cf8cfeaf48b563a`. Base `4e43e2241a4cc79c7bd5ded9539b770ebb66dc11`, published main `e2dc93b4557dfd7091fa43ca967e8bf265786214` merged at `a516c3990afdd2bd19b0740490ad7dbc3dfe6c20`. Queue `86372c9f24a9e360048dd4d8b5a3d23333882186`. Draft SHA-256 `faf8c33d2b193c4be0e74901121502c7ccf8b42b8be4c7464541a16da10768a9`.
- Independent review `ee6d951b70b0b0dcd338701e8cd76c029082a490` ACCEPTED WITH MINORS applies to revision 2. Revision 3 self-check PASS, independent acceptance pending. Verified 21 unresolved fields against their owners, unsigned state, only three header keys changed or added, seven source hashes, links, §8.5 and git diff --check. Documentation only. No software suite or host trial.
- Decided alone to give the scheduler commit and delta acceptance digest separate fields. Local -15 (`e4b789278`) reports an r0-only engineering interface. Reconcile retries, signature checks and seed assignments before acceptance. Still needed are Compute -13 receipts, Local -17 and Compute -16 accounting fixes, charged end-to-end and real-host reconciliation, delta acceptance, full bindings, independent launch review, coordinator signature, published row and execution card.
- Compute `afb9bcd57` supersedes the running record for TASL-2 M9 `d3c-m9-e277cf48-20261213a` pane 634851. STOP on two new suite IDs. C1 phase B awaits explicit PLAN sync authority. Next Writer card is -22.

## Paper B build check

No manuscript edits. Fresh checkout of [paper_B_manuscript](https://github.com/dowlingwong/paper_B_manuscript/commit/59608011e73f7484e94457663963de493cc86f20), branch `writer-20261213-16-d3-posthoc`, commit `59608011e73f7484e94457663963de493cc86f20`. README latexmk builds returned 0 for non-pass (8 main / 49 total pages), pass (8/49) and statistical STOP (8/45). PDF text places the impact statement on page 9 in all three. No overfull boxes or unresolved references. These previews leave the gate unset. Gate, C1, noise floor, A4, D.3c, proof, disclosure and style placeholders remain. The published manuscript pin remains `31a0483b0d455125d9d62ebbebf0e57942f878bd`.

Writer submitted no job, accessed no protected data and made no change to approvals, releases or main.
