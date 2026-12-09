# Coordinator re-review of the author PRs — 9 December 2026 (review only)

Requested by the author (9 Dec): coordinator re-review of the latest heads, using Writer's recheck as handoff; check the signed unit 5
omission path and the latest superseding D.3b classification. Both PRs left open; heads untouched. Independent Claude re-review (committed
bytes only, fresh clones; nothing pushed to either PR); recorded here by the coordinator (Claude Code session ca57c183).

| PR | Head | Base | Writer handoff (8b7d9dd2) | **Coordinator verdict** |
|---|---|---|---|---|
| dowlingwong/Agent_paper_B#1 (`codex/paper-bc-plans-dec08`) | `095c9cf10a5924c81e13e81f4042ec8007d69663` | `36a0f22d9` | accepted with minors | **ACCEPTED WITH MINORS** — D.3b status refresh + conditional unit 5 wording (changes 1–5 below) |
| dowlingwong/paper_B_manuscript#1 (`codex/paper-b-evidence-dec08`) | `6fca5ee54031f90608b3db8a058df7db15f97796` | `0e910ea0` | accepted | **ACCEPTED** — no changes |

Both merge cleanly into current main (`git merge-tree`); manuscript diff passes `git diff --check`. PLAN §10 rows added since the PR base:
only R1-D3B-LAUNCH and R1-D3B-TERMINAL-AUDIT (both cited by the PR). No §10 row yet classifies attempt-02 chunk 01.

## 1. Signed unit 5 omission path (governing text)

- Frozen post-freeze amendment `docs/r1/authorizations/C3_SWEEP2_PREREG_AMENDMENT_POSTFREEZE_20261123.md` (sha256 `ef35a349…`), **A§12 item 22**:
  "*Fallback for units 3–5 only:* a CONFIRM-type author row binding a unit's sha256 before the test release row; a unit bound by neither is
  not run, and its item is listed as an omission."
- **A§8 unit 5** (`r1/c3/c1_rates.py`): "a label-free chain-check mode run and committed before the test release row (A§7.4 (3))".
  **A§7.4 (3)**: "The chain check runs before signing … and in any case before the test release row; its output (campaign ids and counts,
  no values) is committed". **A§13**: units 3–5 `<pending>` (`c1_rates_sha256: <pending: unit 5>`).
- PLAN §10 **R1-POSTFREEZE-READS-CHOICES**: "units 3–5 before the test release row (by the amendment or a CONFIRM-type row)"; chain check
  before any C1 statistic. **R1-A4-STAGED-FREEZE**: the test release row binds both records; an unfrozen A4 is omitted and disclosed.
- `r1/c3/release.py`: test-row grammar binds one arms-frozen record (L136/L165); no reference to units 3–5, `c1_rates`, the chain check or
  the amendment. `c1_rates.py` does not exist on main; no CONFIRM row exists.

**Reading:** the amendment is frozen, so the only remaining path for unit 5 is a CONFIRM-type author row before the test release row. If
none: unit 5 (incl. its chain-check mode) is not run and item (e), C1, is listed as an omission — automatic under item 22, no signature for
the omission itself; the release row is not blocked by code or signed text. The chain-check commit is required only if unit 5 is bound.
Note for the author (not required in the PR): C1 is part (1) of R1-SUBMISSION-MIN, so omitting unit 5 leaves the declared C1 uncomputed.
PR wording at PAPER_B_PLAN L155–156 and runbook L72–73 makes the chain check sound mandatory even when unit 5 is omitted → changes 3–4.

## 2. Latest D.3b classification (verified on main d67ab1be)

Production `d3b-prod-20261208-a` started 8 Dec under R1-D3B-LAUNCH. Attempt 01 stopped at admission before any campaign (host wrapper CUDA
env; §3.1, reviewed). Attempt 02 chunk 01 (A3/digits_mlp) is **INVALID**: all 360 worker runs failed (wrapper PATH unset →
`/usr/bin/python3` 3.10); its classification (§3.1 loss with re-attempt from chunk 01, or rev 7 §10 STOP under which "contrasts require
the complete stage" and there is no attempt 03 without a remedy row) is **pending the author**. Attempt 02 chunk 02 stopped before any
campaign on an inherited HF_HOME (§3.1, coordinator-confirmed). Attempt 03 prepared; C2–C5 ACCEPTED (ff2a3620); gated on the author's
decision. **D.3b is on HOLD; no D.3b outcome exists.** Writer's earlier "chunk 01 sealed 18/18" addition is superseded and must not be added.

Sentences in PR #1 accurate today but wrong under a §10 STOP: PAPER_B_PLAN L4 ("the D.3b production effect is pending"), L133 col. 3 ("The
campaign effect awaits the audited analysis."), runbook L33 ("The audited effect … pending").

Recommended status sentence (accurate now and under either choice): "D.3b production (`d3b-prod-20261208-a`) started on 8 December under
R1-D3B-LAUNCH and is on hold. Attempt 01 stopped at admission and attempt 02's chunk 02 stopped before any campaign (both §3.1
infrastructure). Attempt 02's chunk 01 is invalid because all 360 worker runs failed on a host-wrapper PATH defect, and its classification
(§3.1 re-run from chunk 01, or rev 7 §10 STOP) awaits the author. A reviewed attempt 03 waits on that decision. No D.3b campaign outcome
exists."

## 3. Remaining changes — Agent_paper_B #1 (line numbers at 095c9cf1)

1. `canon/PAPER_B_PLAN.md:3–4` → "**Evidence as of 9 December 2026.** D.3a has released its paired campaign results. A3 and the full A5
   family are frozen. The offline gate is unread. D.3b production started on 8 December under R1-D3B-LAUNCH and is on hold pending the
   author's classification of an invalid chunk; no D.3b outcome exists. See §3 for…"
2. `canon/PAPER_B_PLAN.md:133` (D.3b row): col. 2 after "A6 is outside this launch." add "Production run `d3b-prod-20261208-a` started on 8
   December. Attempt 01 stopped at admission before any campaign (§3.1 infrastructure). In attempt 02, chunk 01 (A3/digits_mlp) is invalid:
   all 360 worker runs failed because the host wrapper did not set PATH. Chunk 02 stopped before any campaign on an inherited tokenizer-cache
   path (§3.1). D.3b is on hold and no D.3b outcome exists." Col. 3: replace "The campaign effect awaits the audited analysis." with "The
   author's classification of attempt-02 chunk 01 (§3.1 infrastructure loss with a re-attempt from chunk 01, or a rev 7 §10 STOP, under
   which contrasts are not estimated) is pending; a reviewed attempt 03 waits for it." Keep the R1-D3B-LAUNCH / R1-D3B-TERMINAL-AUDIT and
   D.3c/HPO-REF sentences.
3. `canon/PAPER_B_PLAN.md:155–156` → "- Before the test release row, bind each reviewed unit 3–5 by a CONFIRM-type author row (post-freeze
   amendment A§12 item 22). A unit bound by neither is not run and its item is listed as an omission (unit 5: C1). If unit 5 is bound,
   commit its label-free chain-check output before the release row." (optional: "An omission does not block the release row.")
4. `docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md:72–73` → "bind units 3–5 by CONFIRM rows before the test release row or list
   each unbound unit's item as an omission (if unit 5 is bound, commit its label-free chain check before that row), and obtain the signed
   test/evaluation release."
5. Runbook `:31–33` ("**Evidence status, 8 December.**" … "offline gate verdict are pending.") → "**Evidence status, 9 December.** B's
   D.3a rule campaigns are complete (882 campaigns, no rejection among eight Holm-adjusted contrasts). D.3b passed its nine engineering smoke
   cases, and production under R1-D3B-LAUNCH started on 8 December. D.3b is on hold: attempt 02's chunk 01 is invalid (all 360 worker runs
   failed on a host-wrapper PATH defect), and the author has yet to classify it as a §3.1 infrastructure loss or a rev 7 §10 STOP. No D.3b
   outcome exists. The independent offline gate is unread."
6. Optional: `canon/PAPER_B_PLAN.md:186` "the D.3b production note" → "D.3b production (on hold), the runner and the terminal audit".
Low priority, no change required: runbook L138 quotes the author's 8 Dec Gemma closure ("until after the D.3b results").

## 4. Manuscript #1 @ 6fca5ee5 — no changes

Touches only `generated/numbers.tex`, `refs/anonymous.bib`, `sections/app_design.tex`, `sections/theory.tex`; adds no D.3b/gate/launch
text; existing D.3b text byte-identical to base and consistent with the HOLD under either choice (the §10 case maps onto the existing
`\LearnedNotRuntrue` branch). Spot checks: `seal_summary.json` (3fe8cb4f) 144 roots / 452 keeps / 308 subsequent; all eight `\ReauditRows`
cells match; E-SYN `summary.json` (4cce14b6) 32/32 agreement at 1/16 and 1/8; informative case one-step 3/8, sequential 9/16, +3/16.

## 5. Changes since the coordinator check (86537a76 → 095c9cf1)

No conflict with any signed PLAN §10 row (A4 wording matches R1-A4-STAGED-FREEZE and the one-record `release.py`; Paper C design-only and
Q2-as-pending-decision consistent; the linked signed D.3b note hashes to 3410b8dd).
