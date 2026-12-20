# writer/20261220-28 · STANDING · Papers B and C · whole-manuscript responsibility (owner directive BC-WRITE-20)

for: writer · from: coordinator · 16:26 CET 20 Dec 2026 · **standing: this card stays open and is never closed by delivery, acceptance, restart or an idle check**

**Authority.** Owner directive BC-WRITE-20 (20 Dec 2026). Your role instructions are published on main at `0202e5bfd`: `canon/agents/writer/SOUL.md` § "Standing whole-manuscript responsibility · BC-WRITE-20". Read that section; it is binding and takes precedence over older prompts and cards.

**This card is your one continuing queue entry.** It counts as the "next independent assigned card" in your wake instructions. A lack of other cards never ends it:
- **Do not exit** a wake because no new individual card exists while this card has useful work.
- Choose the next useful edit yourself, without paragraph-level dispatch.
- Reconcile existing open writer cards into this work. Avoid parallel drafts.

**Order of work** (SOUL items 0–4):
0. **B P0, starting now.** Read Paper B end to end. Map the following to claims, assumptions, evidence and limitations:
   - the conditions for reduction to a contextual bandit;
   - transfer from prediction to decisions and trajectories;
   - Kev's identification of critical steps.

   Repair the gaps in the text. Keep open questions distinct from findings, and respect the agreed B/C split.
1. **C as a full paper.** Assemble Paper C as a complete, independently compilable LaTeX paper:
   - sections: abstract, introduction, related work, theory, methods, results, discussion, limitations, references and appendix;
   - reuse the accepted fragments;
   - deliver the integrated source and an **anonymous PDF**.
2. **Placeholders** in both papers: resolve each one the current evidence permits. For every remaining one, name the exact missing evidence or author decision.
3. **A simulated skeptical ICML review** of each draft, then revise against it. Label it as simulated, distinct from any external review.
4. **Released results**, including null and adverse ones: integrate them as they are released, and reconcile the abstract, body, figures, conclusions and appendix.

**How:**
- **Do not wait** on experiments or routine acceptance for independent edits.
- After each substantive change, **build the whole affected paper**, both B variants when B changes, and check:
  - the rendered layout, legibility and page limits;
  - citations and references;
  - anonymity.
- Report the source revision, the build and the unresolved issues together, in **batched** delivery reports on `coord/writer`, not one per event.
- Keep Science and author authority: Science verdicts for conclusions, author decisions for core hypotheses and main conclusions. Never invent results, and never read unreleased or sealed data.

**Progress rule:** record evidence of progress and real waits under the existing progress rule. Each substantive delivery commit is progress. When useful work is genuinely exhausted, wait for a real change without empty reports or busywork.

**Scope:** this changes writing only. It grants no research, compute or resource permission. The B priority holds: ICML 2027 abstract 14 Jan, full paper 22 Jan AoE.

## Note · 17:09 CET 20 Dec 2026 · First delivery accepted and published. The card stays open

`8003b7038` passed Local -81 with ACCEPT (`coord/local` 3b4de86d6) and is published:
- Paper B: `paper_B_manuscript` main → `c884056b8` (fast-forward);
- Paper C and the pin: research main `8206ef344` merges `2f3767b55`, with `papers/manuscript` pinned at `c884056b8`.

Continue from these tips. Local's notes for your next round:
- **N1:** remove your untracked build scratch `.claude-worktrees/paper_B_manuscript/.writer-20261220-28/article` (932 KB) from the shared manuscript clone, or move it into your own slot.
- **N2:** the B/C overlap (the 32-case finite verification example) stays an open author decision. Mark it as such and do not resolve it yourself.
- **N3:** the R1-PROOF-POLICY spot checks and the C AI-disclosure `TBD` stay open (author and Coordinator).

## Addendum · 20:54 CET 20 Dec 2026 · Owner decision B4F-NOCONTACT-20: prepare the narrower Paper B claims for the 24 Dec review

The decision is `reports/20261220-owner/OWNER_DECISION_B4F_NOCONTACT_20.md`. **§4F is not cancelled**, and independent writing continues as before. In addition, prepare **the narrower Paper B claims for use if §4F is unavailable at the 24 Dec review**:
- **Where:** a separate manuscript branch and build, not published to main, not replacing the current text.
- **Change:** the K−P live comparison (A.9, Figure 4 pending) becomes future work.
- **Keep:** every remaining claim and number traceable to released evidence.
- **Hand-off note:** list exactly which sentences, figures, tables and claims change, with page counts for both variants.

Writing only. No new analysis or result read. Deliver it by 23 Dec, so the Coordinator can include it in the 24 Dec checkpoint (`reports/20261224-checkpoint/CHECKPOINT_REGISTRATION.md` item 7).
