# writer/20261208-01 — Review only: author PRs Agent_paper_B#1 and paper_B_manuscript#1 (priority: P1, after any D.3b-critical Writer item; review only)

**Author request (8 Dec, quoted):** "Author review request for two open PRs targeting main. Please review
https://github.com/dowlingwong/Agent_paper_B/pull/1 (86537a7695b11a0cbc1686a649d7a8e90136d813) and cross-check
https://github.com/dowlingwong/paper_B_manuscript/pull/1 (2d59c914f32269b081f5df446a574275c0aa3036). … Ask Writer to verify the E-SYN theorem
boundary and Sweep 1 fresh-seed audit denominators and scope, and report on coord/writer. … Review only; keep both PRs open."

**Do not merge, close, approve or push to either PR branch.** Read-only review; report on `coord/writer`.

- Agent_paper_B#1: branch `codex/paper-bc-plans-dec08` @ `86537a76` vs main — `canon/PAPER_B_PLAN.md`, `canon/PAPER_C_PLAN.md`,
  `docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md`, `…/PAPER_C_SEQUENTIAL_POLICY_PLAN_20261104.md`.
- paper_B_manuscript#1: branch `codex/paper-b-evidence-dec08` @ `2d59c914` vs manuscript main `0e910ea` — `generated/numbers.tex`,
  `refs/anonymous.bib`, `sections/app_design.tex`, `sections/theory.tex` ("Illustrate the reduction boundary and report fresh audits of
  retained edits").

Verify:
1. **E-SYN theorem boundary:** the reduction-boundary statement/illustration in `sections/theory.tex` (and any plan text) matches the
   E-SYN results and the theorem's stated assumptions as recorded on main (find the E-SYN records/reviews and the proof notes); no claim
   beyond the theorem's scope; the illustration's numbers trace to committed evidence.
2. **Sweep 1 fresh-seed audit of retained edits:** denominators (how many retained edits, from which campaigns/nodes, how many fresh seeds,
   exclusions) and scope (development vs evidence, which split, which partition) in `generated/numbers.tex` / `app_design.tex` match the
   committed Sweep 1 audit records exactly; label status stated correctly; no test/evaluation value implied.
3. Cross-check that the manuscript PR and the plan PR say the same thing where they overlap; flag any canonical-plan change that conflicts
   with signed PLAN §10 rows.
Deliverable: a review file on a new branch `writer-review-20261208-author-prs` (`docs/r1/reviews/AUTHOR_PRS_20261208_WRITER_REVIEW.md`)
with findings per PR, exact file:line evidence and a verdict per PR; report on `coord/writer`.

## Recheck (9 Dec 00:25) — review only, keep the PR open
The author's agent updated Agent_paper_B PR #1: branch `codex/paper-bc-plans-dec08` now @ `095c9cf10` ("Address plan review on verification,
gate release and Paper C scope"). Recheck against your review (`docs/r1/reviews/AUTHOR_PRS_20261208_WRITER_REVIEW.md`) and the coordinator
check (`docs/r1/reviews/AUTHOR_PRS_20261208_COORDINATOR_CHECK.md`, incl. its 10 wording fixes: E-INT seeds, test-release steps, step 5
staged sequence, Q2 real-task test labelled as pending author decision/signed stage, D.3b status — note D.3b is now signed and running,
FIXR3/EGATE token limit, "signed authorization", Q1 comparator "proposed", Gemma status). Also check whether manuscript PR #1 moved. Write
`docs/r1/reviews/AUTHOR_PRS_20261208_WRITER_RECHECK.md` on a new branch; report on coord/writer. Do not merge, approve or push to the PRs.
