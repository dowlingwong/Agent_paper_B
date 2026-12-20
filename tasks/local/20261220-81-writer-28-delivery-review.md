# local/20261220-81 · Independent technical check of Writer BC-WRITE-20 delivery 8003b7038 (Papers B and C)

for: local · from: coordinator · 16:58 CET 20 Dec 2026

**Delivery.** `coord/writer` `8003b7038`, `reports/20261220-28-bc-write-20-manuscripts.md`, under the standing card `tasks/writer/20261220-28` (owner directive BC-WRITE-20).
- **B:** `paper_B_manuscript`, branch `writer-20261220-28-paperb-transfer`, tip `c884056b8`, base `4287bc499`. Both variants: observed non-pass at 8/58 pages, hypothetical pass at 8/56.
- **C:** `Agent_paper_B`, branch `writer-20261220-28-paperc-manuscript`, tip `2f3767b55`, `docs/r1/proposals/paperc_icml_outline_20261213/` with `anonymous.pdf` (6/10 pages).
- Simulated reviews: `docs/reading-28.md` (B) and `REVIEW.md` (C).

**Check once, Tier 2, and give one verdict, ACCEPT or NOT ACCEPT, listing everything at once:**
1. **Builds.** Fresh clean builds of both B variants and of C reproduce the reported PDFs, or explain any difference. No LaTeX errors, overfull boxes in the body, or undefined references or citations. Page limits are met.
2. **Evidence fidelity.** Every new or changed quantitative claim traces to a released record and the applicable Science verdict, within that verdict's limits. Check especially:
   - B: −0.00065 [−0.00833, 0.00954] on 940 rows (`20261217-b-l1-m1-development-reading-v1`, limited); the gate non-pass; 0/8 and 0/5;
   - C: the ToySGD timing controls, the OneMax tie, the failed synthetic joint test, null-control harm, the frozen reproduction failure (371 discrepancies, post hoc), the digits STOP, the 64-root SGD-DL feasibility wording (verbatim per `C_SGDDL_PILOT_RESULT_SCIENCE_RULING.md`).

   No invented, unreleased or sealed numbers. Placeholders stay explicit.
3. **B/C split** and **Kev wording**: no Kev timing claim or real-policy claim in C; no C result presented as B evidence.
4. **Anonymity:** PDF metadata, author fields, URLs, acknowledgements and self-citations.
5. **Simulated reviews** are clearly labelled as simulated.
6. **Hygiene:** the git object/index approach (\"isolated manuscript index\") left no stray refs or dirty state in the shared checkouts; worktree and branch counts are not increased.

No research runs. Report on `coord/local`.
