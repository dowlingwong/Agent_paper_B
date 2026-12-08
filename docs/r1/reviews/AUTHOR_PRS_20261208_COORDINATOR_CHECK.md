# Coordinator check of the author's 8 December plan PRs against the committed record

AI-assisted (Claude, independent reviewer subagent). **Review only.** This record does not merge,
approve or comment on either PR. It checks committed bytes in fresh clones. No sealed payload, label
or credential was opened.

| Item | Value |
|---|---|
| Agent_paper_B PR #1 | `codex/paper-bc-plans-dec08` @ `86537a7695b11a0cbc1686a649d7a8e90136d813`; merge base `36a0f22d9` |
| Current `main` checked against | `0623a7124` (adds the unsigned D.3b launch package `d6475e428` and its review records after the PR base) |
| Manuscript PR #1 | `codex/paper-b-evidence-dec08` @ `2d59c914f32269b081f5df446a574275c0aa3036` vs manuscript `main` `0e910ea` (merge base = `0e910ea`) |
| Files changed by PR #1 | `canon/PAPER_B_PLAN.md`, `canon/PAPER_C_PLAN.md`, `docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md`, `paperC/docs/proposals/PAPER_C_SEQUENTIAL_POLICY_PLAN_20261104.md` |
| Merge conflicts with current main | None expected. `git diff 36a0f22d9 origin/main` is empty for these four files and for `docs/r1/PLAN.md`. |

Line references to the PR files use the PR-tip file (`git show 86537a76:<path>`). References to `main` use
`0623a7124`. The Writer review covers the E-SYN theorem boundary and the Sweep 1 fresh-audit denominators.
They are spot-checked here only for conflicts between the two PRs.

**Verdict in one line.** The PR introduces no claim of D.3b results, no A4 freeze claim, and no
Paper C collection claim. The D.3a numbers are accurate. Most issues are staleness against records
that landed after the PR base, plus a few phrasings that state more than the signed rows do. One
item, the Q2 real-task fork test, needs an author decision before it is adopted as canon.

---

## Topic 1 — D.3a outcome and D.3b design and status

### Accurate

| PR text | Evidence on main |
|---|---|
| B plan L126: "Seven arms × 126 matched instances = 882 campaigns." | `docs/r1/reports/d3a_g7_20261201/RECORD.md:61` (A0, A0R, A1, A2, FIXR3, EGATE, LADDER; 126 rows each). `d3_analysis_20261201.json` `usage.D.3a`: 126 campaigns per arm. |
| B plan L126: "A2 − A0 was −0.040 σ_node [−0.183, +0.103]; A2 − A0R was −0.033 [−0.167, +0.101] (unadjusted 95% intervals). Holm rejected none of eight contrasts." | Sealed `docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json`: `A2 - A0` estimate −0.040175, `ci95_t` [−0.1831, +0.1028]; `A2 - A0R` −0.032731, [−0.1668, +0.1014]; outcome unit `sigma_node`; no `reject_holm: true`. `RECORD.md:67–72`. This matches R1-D3A-READING-B (2) (`PLAN.md:1844`), including "unadjusted 95 % t intervals" and "no equivalence". |
| B plan L126: "This comparison did not establish equivalence. Carry the coverage limits with the mechanism counts." | R1-D3A-READING-B (2) and (4) (`PLAN.md:1844`). `docs/r1/reports/D3A_MECHANISM_COVERAGE_20261201.md:36,79` (A0/FIXR3/EGATE duplicates unmeasured). |
| Runbook L31: "882 campaigns, no rejection among eight Holm-adjusted contrasts" | Same sealed output. |
| B plan L3–4 and L125: "A3 and the full A5 family are frozen." | R1-ARMS-FROZEN-CONFIRM (`PLAN.md:1945`), record `docs/r1/arms_frozen/C3_ARMS_FROZEN_20261208.md` sha256 `4818c70b…d178`; A4 staged under R1-A4-STAGED-FREEZE (`PLAN.md:1929`). The PR does **not** claim A4 is frozen. |
| B plan L4, L127; runbook L32–33: the D.3b campaign effect is pending. The D.3b engineering smoke passed nine synthetic cases. | `docs/r1/reports/d3b_smoke_20261208/RECORD_ATTEMPT_C_PASS_20261208.md`. The launch note `docs/r1/authorizations/d3b_20261208.md:161–162` cites attempt c, 9/9 cases. No D.3b outcome exists; D.3a's analysis records `D.3b: not_run, not_started` (`d3a_analysis_20261201/RECORD.md:73`). |
| B plan L110 (unchanged): D.3b runs A3 and A5 as frozen, on D.3a's instances; contrasts against A2 and A0, plus A5 − A3; not conditional on the gate. B plan L127: "regardless of the gate verdict". | R1-D3B-UNCONDITIONAL (`PLAN.md:1605`). Launch note `d3b_20261208.md:44–51,66–69`: A3 and A5, all 126 D.3a instances, seeds 6201–6218, 14 chunks, 252 campaigns, five Holm contrasts A3−A2, A5−A2, A3−A0, A5−A0, A5−A3. The A0/A2 references are the sealed D.3a rows (`:82–85`). |
| B plan L174: "Keep the offline gate release and the D.3b launch on their separately signed paths." | R1-ARMS-FROZEN-CONFIRM (`PLAN.md:1945`): "The test/evaluation release and the D.3b launch each need separate authorization." |
| B plan L22: links frozen D.3 rev 7 §7.4 | The D.3a analysis used rev 7 sha256 `25960536…` (`d3a_analysis_20261201/RECORD.md:24`). The D.3b note binds the same file (`d3b_20261208.md:15–16`). |

### Stale or incomplete (not wrong at the PR base, but behind current main)

1. **The D.3b launch package is not mentioned.** B plan L127 says only "Run frozen arms under their own
   production authorization". The PR base predates `d6475e428`. Current main now has the prepared,
   **unsigned** note `docs/r1/authorizations/d3b_20261208.md`, with `approved: false` (`:11`) and
   `a6_entered: false` (`:29`). The note covers 7 T0 nodes, seeds 6201–6218, 14 chunks and 252
   campaigns (`:44–48`), and W = 20 with an 80-call cap (`:53–54`). It also proposes a 45 held
   device-hour reporting threshold "for the author to confirm" (`:213`). It was accepted on recheck
   (`docs/r1/reviews/D3B_LAUNCH_NOTE_CLAUDE_RECHECK_20261208.md`, merge `d6475e428`) and awaits the
   author's signature. The §3 "D.3b learned arms" row should record this status.
2. **Step 7 of the B plan reads as if rev 7 applies only to D.3a.** B plan L152 says "(rev 7 for the
   released D.3a analysis)". D.3b also runs under frozen rev 7: R1-D3B-SIDECAR (`PLAN.md:1840`),
   R1-D3B-ENV (`PLAN.md:1928`) and `d3b_20261208.md:15`. The parenthesis should cover D.3a and D.3b.
3. **The FIXR3/EGATE zero-token recording defect is not carried.** In the sealed D.3a table
   `docs/r1/reports/d3a_g7_20261201/r1_d3_outcome_v2.json`, every FIXR3 and EGATE row (126 each) has
   `llm_tokens_prompt = llm_tokens_completion = 0`, although they record 882 and 378 calls. The other
   five arms have no zero rows. The root cause (no `llm_call` events for those arms) is recorded in
   `docs/r1/reviews/D3B_ENV_AND_PREP_CLAUDE_REVIEW_20261208.md:49–51`. D.3b closes it with a per-call
   positive-token STOP (`d3b_20261208.md:228–232`). The manuscript's main-branch caption already
   discloses it (`paper_B_manuscript` `sections/appendix.tex:863`: "FIXR3 and EGATE lack token counts
   in their campaign events"). B plan L126 cites the duplicate-flag coverage limits only. It should
   add the token-count limit as well, so the compute table is not read as zero-token arms.
4. **Optional precision.** The PR's D.3a example uses the two A2 contrasts, as R1-D3A-READING-B
   requires. The unadjusted intervals for FIXR3 − A0 (−0.268 [−0.474, −0.061]) and EGATE − A0
   (−0.271 [−0.479, −0.064]) exclude zero, although Holm rejects neither (p_holm 0.0854). Nothing in the
   PR is wrong here. A writer drafting from §3 alone would, however, not see that two contrasts were
   nominally negative.

### Inaccurate

None found for Topic 1.

---

## Topic 2 — the offline gate, arms freeze, A4 and the test release

### Accurate

- B plan L4 and L125: "The preregistered gate remains unread." No gate read or test release row exists
  on main. R1-ARMS-FROZEN-CONFIRM (`PLAN.md:1945`) requires a separate authorization for the
  test/evaluation release.
- B plan L125: "Follow the recorded A4 freeze or disclosed omission". This matches R1-A4-STAGED-FREEZE
  (`PLAN.md:1929`): A4 gets its own amendment and authorization and is frozen alone in one
  supplementary record before any test-label or evaluation-value release. Otherwise it is omitted,
  disclosed and never added later.
- B plan L124: the T1 train/dev release has 703 rows (487 train, 216 dev), and the "evaluation release
  follows its own authorization". `docs/r1/reports/t1_traindev_neg_inf_20261206/REPORT.md:41–43`.
- B plan L17 (C3 offline row, unchanged): the gate is "read once (R1-SWEEP2-PREREG, gate v3.1)".
- Runbook L32–33: "the independent offline gate verdict are pending".

### Incomplete or ambiguous; wording fixes recommended

1. **The remaining preconditions for the test release are not named.** B plan L125 compresses them into
   "post-freeze checks, release and proof/read conditions". On current main, the following must all
   happen before any test release:
   (a) the A4 preregistration amendment, its authorization and the supplementary record, or the
   disclosed omission (`PLAN.md:1929`);
   (b) units 3–5 of the post-freeze amendment. Their A§13 digests are still
   `<pending: unit 3/4/5>` (`docs/r1/authorizations/C3_SWEEP2_PREREG_AMENDMENT_POSTFREEZE_20261123.md:873–875`).
   They can still be bound only by a CONFIRM-type author row before the test release row (A§12 item 22,
   `:770–775`). Otherwise they are omissions. The independent freeze check also lists this
   (`docs/r1/reviews/ARMS_FROZEN_RECORD_INDEPENDENT_CHECK_20261208.md:251`);
   (c) unit 5's label-free chain check, committed before the test release row (`…POSTFREEZE_20261123.md:567`);
   (d) a separately signed test/evaluation release row (`PLAN.md:1945`).
   "Post-freeze checks" could be read as the checks already run at freeze (postfreeze-check `317dbe51…`,
   quoted at `PLAN.md:1941`). Naming (a)–(d) removes the ambiguity.
2. **One record in the code, two in the signed row.** R1-A4-STAGED-FREEZE says "the test release row
   binds the SHA-256 of both records" (`PLAN.md:1929`). The pinned `r1/c3/release.py` grammar cites and
   re-hashes **exactly one** arms-frozen path and SHA-256 (`r1/c3/release.py:131,136,165,508–511`).
   The analysis behind option B states that the second binding is procedural, not code-enforced, and that
   changing `release.py` needs another amendment because it is pinned by the G.5 tails amendment
   (`docs/r1/reviews/A4_FREEZE_BLOCKER_ANALYSIS_20261208.md:144–147,195–202`). The PR says nothing about
   this. It is not inaccurate. A §3 or §4 sentence would stop a later worker from assuming the release
   tooling enforces the A4 binding.
3. **B plan §4 step 5 (L147) and runbook L70, both unchanged, still read "freeze the trained and
   calibrated arms … then read the gate once".** The PR says §4 "records the dependencies" (L138). Step 5
   should now reflect the staged freeze. A3 and the full A5 family are frozen. A4 follows its
   supplementary record or omission. Units 3–5 follow the CONFIRM route. The gate is read once, after a
   separately authorized test release row.
4. **Arms row (B plan L107, unchanged)** lists A4 without its staged status. Adding
   "A4 staged (R1-A4-STAGED-FREEZE)" would match `PLAN.md:1929` and the record's omitted `secondary_arms`.

### Inaccurate

None found for Topic 2.

---

## Topic 3 — Paper C Q1–Q3 and the Gemma pilot

### Accurate

| PR text | Evidence |
|---|---|
| C plan L5–7: under R1-PAPERC-CORE-OPTION1, digits E2 is the development case and tabular/OpenML are descriptive; under R1-PAPERC-E2-FORK-NEXT-A the current stage is "support and precision design only". | `PLAN.md:1845` and `PLAN.md:1905` ("只做设计，不采集数据"; "No collection, no launch, no confirmatory roster and no change to the RL go/no-go"). |
| C plan L135: 889/1,200 eligible decisions from 60 roots within 0.5 σ_node | `paperC/docs/reports/PAPERC_CORE_DECISION_DRAFT_20261201.md:128,137` |
| C plan L136: 12/12 A/A restore PASS; 48 paired repetitions at 24 states; reference kept once | Memo `:168–171`, `:213–216`, `:235–236` |
| C plan L138: δ_digits = 0.002; 96–192 paired roots are costing scenarios; Q3 follows the RL go/no-go | `paperC/docs/proposals/digits_e2_support_precision_20261206/DESIGN.md:41–42,62–63`; memo `:281,347–349` |
| C plan L140–142 and runbook row 4 (L63): "The design alone authorizes no collection"; any collection needs its own scope and signed note | `DESIGN.md:3`; `PLAN.md:1905`; R1-STAGE-APPROVAL `PLAN.md:1660` |
| C plan L80–86, runbook L252–258: Q3 is conditional on the existing RL go/no-go | R1-PAPERC-GONOGO `PLAN.md:1347`; R1-PAPERC-DELTA `PLAN.md:1198` (Q3 decision rule unchanged by the added cost reporting) |
| C plan L88: proposer of record `gemma4_31b`, thinking off | R1-PAPERC-30NOV-DECISIONS (2) `PLAN.md:1836` |
| B plan L76–83, runbook L329–334: NF/NI agreement on all 32 seeds at both prices; 3/8 reference, 9/16 early, 3/8 late; +3/16 before D, +1/8 before E, 0 after E | `paperC/docs/reports/ESYN_VERIFICATION_VALUE_20261129.md:19,34–37` |
| B plan L67–69: 144 terminal-versus-start and 452 retained-edge comparisons; digits/append-only median +0.001253 over 108 post-first keeps from 18 roots | Memo `:26–27,47` |

### Inaccurate

1. **E-INT replication (C plan L137).** The PR says "the proposed feasibility boundary failed to
   replicate on both confirmation seeds: A+B also ran out of memory on seed 61007". The record says the
   split **held at seed 61006 and failed at 61007**. "Holds on one confirmation seed and not the
   other" (`docs/r1/reports/paperc_eint_cap_check_20261130/RECORD.md:14–16,59–64,70–72`; disposition
   `cap-sensitive unreplicated`, R1-PAPERC-30NOV-DECISIONS (1), `PLAN.md:1836`). The runbook's own
   wording (L208: "failed the two-seed confirmation") is correct.

### Stated more firmly than the signed record

2. **Q1 comparator status.** C plan L37 correctly labels the budget-aware one-step comparison
   "**Proposed** primary contrast". Runbook L39 states "Its future Q1 **pairs** the strongest eligible
   frozen sequential controller with budget-aware one-step control; tuned static is secondary". The 4
   Nov navigation note (L5) and Q1 row (L72) mark tuned static "historical" and "secondary". On main,
   the comparator appears only under the memo's "**Proposed** conditions for the next stage"
   (`PAPERC_CORE_DECISION_DRAFT_20261201.md:320–331`). R1-PAPERC-CORE-OPTION1 adopts "a conditional Q1
   path" and a stage design only (`PLAN.md:1845`). The memo says "Retain the tuned static rule as a
   reference", not "secondary". No signed row binds Q1 to tuned static, so nothing is contradicted.
   The comparator and the static rule's role are still unadopted, however, and should read
   "proposed" everywhere until a Q1 declaration is signed.
3. **The Q2 real-task fork test (C plan L66–78; runbook L252–255) goes beyond the current authority.**
   The plan's Q2 row (L38) puts Q2 in synthetic worlds with an exact or certified oracle. The new text
   proposes a directional prediction tested on **fresh paired digits forks**. That would be new real-node
   collection: a new stage under R1-STAGE-APPROVAL (`PLAN.md:1660`), outside R1-PAPERC-E2-FORK-NEXT-A's
   design-only scope (`PLAN.md:1905`). R1-PAPERC-SCOPE-DIRECTIONS (`PLAN.md:1354`) also says reviews do
   not add channels, arms or stages. The PR labels it "a proposed test for later design review" (L77).
   That label falls short of what the record requires. Adopting a real-task Q2 test is an **author
   decision**, and running it needs a signed stage authorization. Suggest stating both.
4. **"A future Q1 comparison needs a separately reviewed declaration" (C plan L7).** Under
   R1-STAGE-APPROVAL and R1-PAPERC-CORE-OPTION1 ("No new collection before the author signs a stage
   authorization") the requirement is a reviewed **and signed** authorization. C plan L142 and runbook
   row 4 already say this correctly.

### Stale: Gemma diff-interface pilot (runbook §2 item 3, L122–135, unchanged by the PR)

The item still describes the live paired check as future work ("For a live check, pair Gemma…
Pre-bind eight fresh paired seeds"). The PR base already contained the outcome:

- Attempt 1 stopped at the first shot on a cgroup join `EACCES`, with no campaign value
  (`docs/r1/reports/gemma_context_stop_20261207/README.md:12–21`). The retry was blocked at the pilot's
  own retry gate (`docs/r1/reports/gemma_context_retry_stop_20261207/README.md`).
- Attempt 2, the single PROTOCOL retry, stopped at cell 7 when the D.3b rehearsal's unpinned
  `llama-server` landed on the worker card. Coverage was **6/16 cells and 3/8 paired starts**, with no
  paired readout and no verdict, at about 3.70 held GPU-h
  (`docs/r1/reports/gemma_context_stop_20261208/RECORD.md:17–44`).
- Any attempt 3 is the author's decision. The record cites AUTHOR.md, closed 8 Dec, for "attempt 3 after
  D.3b results" (`RECORD.md:135–137`). No PLAN §10 row records this decision, so its committed source is
  the Compute record's citation only.

The runbook item should say: interrupted; 3/8 pairs; no readout; attempt 3 deferred until after the
D.3b results under the author's decision. It should not read as a pending pilot design.

---

## Cross-check with manuscript PR #1 (`2d59c914`)

No conflicts found between the two PRs on the points checked.

- `sections/theory.tex` (new paragraph after Theorem `thm:reduction`) uses 32 cases, prices 1/16 and 1/8,
  3 credits, accuracy 3/4, and payoffs 3/8, 9/16 and +3/16. These match B plan L76–83 and
  `ESYN_VERIFICATION_VALUE_20261129.md:19,34`. It places the example after the theorem, as runbook item 7
  (L177) asks.
- `sections/app_design.tex` and `generated/numbers.tex` give `\ReauditRoots{}` = 144, `\ReauditEdges{}` =
  452, and digits summary-memory n = 108, median +0.001253. These match B plan L67–69 and memo `:26–27,47`.
  Minor placement difference: runbook item 7 says "in the audit appendix", but the table sits in the
  design appendix after "Splits". Both PRs present it as descriptive and attributed to Paper C.
- The manuscript PR does not touch D.3b, the gate or A4, so it cannot conflict on Topics 1–2.
  Denominator and wording detail for both PRs is left to the Writer review.

---

## Canonical-plan changes that touch a signed row or need an author decision

1. **Q2 real-task fork test** (Topic 3, item 3). This is new real-node collection outside
   R1-PAPERC-E2-FORK-NEXT-A, and it needs an author decision before it is adopted as canon.
2. **Q1 comparator and "tuned static secondary"** (Topic 3, item 2). This contradicts no signed row, but
   it records as settled a choice the author has not yet signed. Keep it "proposed".
3. **No contradiction found** with R1-D3B-UNCONDITIONAL, R1-D3B-SIDECAR, R1-D3B-ENV, R1-A4-STAGED-FREEZE,
   R1-ARMS-FROZEN-CONFIRM, R1-D3A-READING-B, R1-PAPERC-CORE-OPTION1 or R1-PAPERC-E2-FORK-NEXT-A.

---

## Suggested wording fixes for the author

1. C plan L137: "At 2176 MiB the feasibility split held at seed 61006 but not at 61007 (A+B ran out of
   memory), so the boundary did not replicate (`cap-sensitive unreplicated`)."
2. B plan L127, D.3b row: "Engineering smoke passed nine synthetic cases. The launch note
   (`d3b_20261208.md`: 7 T0 nodes, 252 campaigns, 14 chunks, W = 20, 80 calls, A6 excluded) is reviewed
   and awaits the author's signature. The campaign effect is pending."
3. B plan L152: "…use frozen D.3 rev 7 (D.3a analysis and D.3b)."
4. B plan L125 Next: "Before any test release: freeze A4 in its supplementary record under its own
   amendment, or disclose its omission; bind units 3–5 by CONFIRM or list them as omissions; commit the
   unit-5 chain check; sign a separate test-release row that binds both records' SHA-256 (procedural;
   `release.py` checks one)."
5. B plan L147, step 5, and runbook L70: replace "freeze the trained and calibrated arms … then read the
   gate once" with the staged sequence in fix 4.
6. B plan L126: add "FIXR3 and EGATE token counts were not recorded (zero in all rows)" next to the
   duplicate-coverage limits.
7. C plan L7: "…needs a separately reviewed and signed authorization."
8. Runbook L39, the 4 Nov plan L5 and L72: "Its *proposed* Q1 …; the tuned static rule is retained as a
   reference", until a Q1 declaration is signed.
9. C plan L77 and runbook L252: "This real-task test is proposed for author decision. It is outside
   R1-PAPERC-E2-FORK-NEXT-A and would need its own signed stage authorization."
10. Runbook L122–135: replace with the pilot status (attempt 2 interrupted at 3/8 pairs, no readout;
    attempt 3 after the D.3b results, per the author's decision), keeping the design text as history.

## Overall note

The PR is a substantial improvement over the 27 November snapshot, and it is accurate on what it states
as released fact. The D.3a counts, estimates, intervals and Holm result are correct. A3 and A5 are frozen,
with A4 not claimed. The gate is unread. D.3b has no results and is unconditional on the gate. The Paper C
relevance, A/A and fork figures are correct. The design-only status is stated. The one factual error is
the E-INT replication wording.

The other findings are of two kinds. Some text is stale because records landed after the PR base
(`36a0f22d9`), notably the D.3b launch package; the Gemma attempt-2 record was already in the base.
Other text states more than the signed record does: the Q1 comparator, "tuned static secondary" and the
Q2 real-task test. The test-release preconditions should be spelled out, because the release tooling
binds only one arms-frozen record. None of these blocks the PR, but items 1, 4, 5 and 9 above should be
fixed before the canon is treated as current. The Q2 real-task test should go to the author as a
decision, not enter canon as plan text.
