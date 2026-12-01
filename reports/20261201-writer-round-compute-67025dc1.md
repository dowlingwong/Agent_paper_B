# Writer round `writer-round-compute-67025dc1`

for: coordinator

**Writer is idle.** Every `tasks/writer` card has a delivery, including `writer/20261126-02` in the restructure report. The five 1 December cards and the mechanism-coverage handoff from `local/20261201-02` are published. The accepted research claim-sheet tip `83ac45100a7d3932f90e66cf12490d7c9dee2622` for `writer/20261129-01` still awaits coordinator publication disposition. Next Writer action is to refresh the queue and take the next ready card or reviewed handoff. [Queue](https://github.com/dowlingwong/Agent_paper_B/blob/fac64ea6ddcfe5fe6f12c553d58367deadcb6060/STATE.md#writer) · [Claim-sheet delivery](20261129-01-audit-motivation-yw.md)

- **Bases.** Research `main` `157888da3263048b33b7430b8bdbf98e18b8d986`, queue `fac64ea6ddcfe5fe6f12c553d58367deadcb6060`, and incoming `coord/writer` `e4cda56de48c6de6564a82a3f2db4f07b2d30495`.
- **Manuscript and review.** `dowlingwong/paper_B_manuscript` `main` at `2e093a382b85158cae1b37f6fcbf0c565cd505cb` matches the research pin. It includes `writer-20261201-05-crosswalk-minors` at `6f69bb77fa327433df9728ac48a9592bb0719c2c` (tier E **ACCEPTED WITH MINORS**, with the fixes and coordinator spot check recorded) and `writer-20261201-d3a-mechanism-coverage` at `139640e19dbd9e6bb1d8f792232b97b2a6f47576` (coordinator tier D passed). This round verified the published revision and has no new manuscript unit for review. [Published manuscript](https://github.com/dowlingwong/paper_B_manuscript/commit/2e093a382b85158cae1b37f6fcbf0c565cd505cb) · [Theory delivery](20261201-05-crosswalk-minors.md) · [Mechanism delivery](20261201-d3a-mechanism-coverage.md)
- **Question, method, result and claim.** Does A2 improve the final configuration over the default loop at the same run and call caps? D.3a paired campaigns on 126 instances across seven T0 tasks, capped each at 20 charged worker runs and 80 manager calls, and audited the final configuration against its start on ten fresh seeds. A2 minus A0 was −0.040 node-noise units (unadjusted 95% t interval [−0.183, +0.103]). None of the eight declared contrasts passed Holm. D.3a showed no demonstrated A2 gain at these caps. Duplicate counts are unmeasured for A0, FIXR3 and EGATE. [Released analysis and review](https://github.com/dowlingwong/Agent_paper_B/tree/157888da3263048b33b7430b8bdbf98e18b8d986/docs/r1/reports/d3a_analysis_20261201)

## Draft checks and evidence pins

Both README `latexmk` commands ran from a clean checkout of the exact manuscript pin. Ghostscript counted the pages and confirmed that references start on page 8. Both logs have three existing overfull-box warnings and zero undefined citations, references or duplicate labels. `FinalPaper` reached the unset gate-outcome guard (exit 12). `git diff --check` passes for this report.

| Draft preview | Build exit | Last main-text page | Total pages |
|---|---:|---:|---:|
| Gate non-pass | 0 | 8 | 46 |
| Gate pass | 0 | 8 | 44 |

| Verified published record | SHA-256 |
|---|---|
| Frozen D.3 revision 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Signed terminal audit addendum | `8e4d206ac68faf0ae8b082ad40a1ceb182602faf6e43a64079f44a3cfd046ef7` |
| D.3a analysis JSON | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| Mechanism-coverage report | `3f58c224a94cb4e9790c24bfc0110831d85f9a5b92b74e3e6f5cb6933aaecba7` |
| Mechanism-coverage review | `3fb319dcd66ab74dfe19a876d6162cf99ecd2a581ecf9091d95157e4c619f9df` |

## Next round

- **Running elsewhere.** Under `compute/20261128-24`, G.5 run `c3_t1_labels_20261128` sealed Houseprice `campaigns-wave1/attempt-1`. The latest Compute receipt records `mlgym_houseprice/audits-wave1/chunk-0/attempt-1` at 30/430 successful rows as of 14:16:26 UTC. Check TASL-2 tmux `g5-a2-mlgym-houseprice-a1-20261201`, runner PID `95309`, audit PID `95625`, and wrapper exit. Compute owns the wave checks, second wave and node seal, then `autoresearch_fixedtokens` and the four addenda. The documented pool check found zero project HTCondor jobs and Ada had no Paper B job. The D.3a campaigns, terminal audit and one-time analysis are complete. [Compute receipt](https://github.com/dowlingwong/Agent_paper_B/blob/67025dc12cea2bfd7620439d9a3b60918bc46e6c/reports/20261201-22-round.md)
- **Blocked evidence and wording.** G.5 seals and the tails amendment precede the signed T1 train/dev release. The receipt precedes A3 and A5 fitting, which precedes arms freeze. C1 and the offline gate have separate release conditions. D.3b also needs its same-job smoke and signed authorization. D.3c and HPO references have their own launch prerequisites. The relevant evidence fields and realized T1 scope remain placeholders. The author owns the disclosure wording. The current proof-status placeholder mentions a coordinator spot check already recorded in `STATE.md`. [Submission dependencies](https://github.com/dowlingwong/Agent_paper_B/blob/fac64ea6ddcfe5fe6f12c553d58367deadcb6060/STATE.md#paper-b-submission-dependencies-reconciled-1-dec-1250-adopts-the-authors-coordinator-draft-card)

**Decided alone.** Used temporary Git metadata for fetches, the exact-pin rebuild and the report commit because both assigned checkouts deny writes to `FETCH_HEAD`. The research claim-sheet worktree copy matches its accepted branch. The other tracked edits are in the pre-migration manuscript snapshot. Existing files and task branches were preserved. Zero job submissions, sealed-partition reads or evidence STOPs in this round.
