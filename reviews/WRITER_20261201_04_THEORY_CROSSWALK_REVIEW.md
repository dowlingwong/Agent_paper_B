Code-Commit: 2fcb13dac672a40966e933b1e00e91e2639e5f5c

FINAL VERDICT: ACCEPTED WITH MINORS

Independent tier-E theory review (fresh Claude subagent, read-only, 1 Dec 2026) of manuscript `writer-20261201-04-theory-proof-crosswalk` @ 2fcb13da (base
fe320600) and research crosswalk `docs/r1/proposals/PAPER_B_THEORY_PROOF_CROSSWALK_20261201.md` @ f00c6ca7, against T4_PROP10_REVISION_20261028 rev 3 (§1–3,
§9 errata), AI_PROOF_CHECK_20261123, SPOT_CHECK_COORDINATOR_20261123 and R1-PROOF-POLICY. No mathematical error or missing premise in the main statements or
proofs (one-step proposition (i)–(iii) incl. errata; closed form incl. the non-no-op component V* = (1−π)V(t*); boundary σ=0 and g=0; reduction theorem
(NF)/(NI), steps 1–3, N=1 and g=0 boundaries; changed appendix statements app-split, app-voi, app-verify, app-gap, app-record, app-rules(iii) re-derived).
Both builds exit 0, no undefined references.

Minors:
1. Stale status note, appendix.tex:323 — still says the listed statements are AI-checked "as worded here"; app-split (last sentence), app-verify ("strictly
   improves") and app-rules(iii) (new premise) changed, and seven new proof texts were covered by neither the author nor the 23 Nov checks. Mark them as
   changed since the 23 Nov checks, checked by this review, pending the coordinator spot check.
2. Status labels, app_theory_main.tex:13, :119; theory.tex:11 — R1-PROOF-POLICY needs the exact labels "author-checked" or "AI-checked under R1-PROOF-POLICY"
   per statement; "follow sources checked under R1-PROOF-POLICY" is too vague.
3. Scope conclusion, theory.tex:55 — restore an explicit statement: selected-incumbent score reuse breaks (NF) and (NI), the ledger-reading proposer breaks
   (NF), hard caps break the fixed price, so the theorem does not apply to D.3. Replace "Paper C" (internal name) with "a separate study" or a citation.
4. appendix.tex:483 — "bivariate normal given O_n" → "given O_n and a non-no-op"; the no-atom assumption is redundant given τ>0.
5. appendix.tex:512 — the proof asserts Φ(−|Δ|/σ_d) and "at zero noise t*=0", which the statement (:333, σ_d>0) does not contain; add to the statement (σ_d>0,
   Δ≠0) or drop from the proof.
Not checked: Prop. failures(a)(b), 10(c) numbers, Lemma app-kalman, Prop. bias, Cor. bias-kernel (unchanged); crosswalk pins; rendered pages; whether the
disclosure wording suits the author.
