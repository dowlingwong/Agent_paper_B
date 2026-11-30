# Tier-D review: writer/20261130-01 manuscript correction (`paper_B_manuscript` `writer-20261130-01-manuscript-correction` @ `ea5af59e`, base `c2a7de34`)

Independent reviewer: fresh Claude subagent, read-only, 30 Nov 2026. **Verdict: ACCEPTED WITH MINORS** — not published until minors 1–4 are fixed.

Met: runbook §3 items 1–5 (decisions lead `abstract.tex:4`, `introduction.tex:7,13,19,22`; decomposition first `method.tex:34-37`, `setup.tex:31,34`,
`results.tex:63,73-76`; theory at proved scope `theory.tex:11-53`; templates synchronized, A3/A5 after freeze regardless of the gate `setup.tex:34`,
`appendix.tex:199,703`, A6 separate `app_design.tex:168,240`; evidence levels `problem.tex:32-38`). Numbers: no new result; spot-checks match (3,274/4,999,
466 configs, 4,660 seed runs; power 0.36/0.26; 126 pairs, 0.319/0.304 sd(D); W=20, 80 calls, 18 instances, K=10; 180 proposals/126 runs). Builds:
gate non-pass 45 pp, gate pass 44 pp, exit 0, no undefined refs; final mode stops at the gate switch as intended.

Minors:
1. **Proof status (must fix).** `app_theory_main.tex:12` (and `appendix.tex` proofs TBD) now says the main-text bound and reduction "were compared with the
   author-checked source … in the 30 November draft correction"; no record of that comparison exists under `docs/r1/theory/` on research `main`, and the
   proof-status TBD at `theory.tex:11` was removed. Restore the earlier wording ("has not been compared since 22 Nov") and the TBD, or cite a recorded check.
2. **"Paper C" in reader-facing text (must fix).** `problem.tex:38`, `theory.tex:53`: internal label, anonymity risk. Use a neutral description.
3. **Declared readings (must fix).** Rev 7 §7.4 says the manuscript applies the declared readings. Rows 3–5 (`setup.tex:64-66`) soften the memo §6 headlines
   (row 3 "noise-aware rule control is enough" → "Rule control improved the loop"; row 5 drops "not limited by its keep and screen decisions"). Use the
   declared wording. Under the de-duplication-only case (`results.tex:12+17`), rev 7 §7.4(3) *replaces* row 4's first clause; apply the replacement.
4. **Placeholders/comments (fix).** Pending checkpoint cell renders "— (—)" (`numbers.tex:144-145`), indistinguishable from the "zero count" blank — use a
   distinct pending marker; `appendix.tex:736` comment cites rev 6, text cites rev 7.
5. **Optional.** A one-line "family of five D.3b contrasts" pointer from main text/`tab:decomp` to `app_design.tex:227` (A3−A0, A5−A0).
