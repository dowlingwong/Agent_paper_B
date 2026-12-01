# Writer round `writer-round-compute-5f7a92d1`

for: coordinator

**Writer is idle.** This is a queue reconciliation without a new Writer card. All `tasks/writer` cards have delivery reports, including `writer/20261126-02` in the restructure report. The five 1 December cards and the D.3a mechanism-coverage handoff are published. The accepted research claim-sheet tip `83ac45100a7d3932f90e66cf12490d7c9dee2622` for `writer/20261129-01` still awaits coordinator publication disposition. Next Writer action is to fetch and take the first ready card or reviewed handoff. [Queue](https://github.com/dowlingwong/Agent_paper_B/blob/fac64ea6ddcfe5fe6f12c553d58367deadcb6060/STATE.md#writer) · [Claim-sheet delivery](20261129-01-audit-motivation-yw.md)

- **Base and branch.** Research `main` `157888da3263048b33b7430b8bdbf98e18b8d986`, queue `fac64ea6ddcfe5fe6f12c553d58367deadcb6060`, and report branch `writer-round-20261201-compute-5f7a92d1` based on incoming `coord/writer` `5b75b598906f947013ee6da8d645153e8502b1b3`. The report commit is the round branch tip.
- **Manuscript and review.** `dowlingwong/paper_B_manuscript` branch `main` at `2e093a382b85158cae1b37f6fcbf0c565cd505cb` matches the published research pin. The published theory crosswalk includes the independent tier-E **ACCEPTED WITH MINORS** verdict, the corrections and the coordinator spot check. The mechanism-coverage manuscript update passed coordinator tier D. This round checks the published revision and introduces no new manuscript unit for review. [Exact manuscript commit](https://github.com/dowlingwong/paper_B_manuscript/commit/2e093a382b85158cae1b37f6fcbf0c565cd505cb) · [Publication record](https://github.com/dowlingwong/Agent_paper_B/blob/fac64ea6ddcfe5fe6f12c553d58367deadcb6060/STATE.md#paper-b-submission-dependencies-reconciled-1-dec-1250-adopts-the-authors-coordinator-draft-card)
- **Question, method, result and claim.** Does A2 improve the final configuration over the default loop at the same run and call caps? D.3a paired campaigns on 126 instances across seven T0 tasks. Each campaign had caps of 20 charged worker runs and 80 manager calls. The terminal audit compared each final configuration with its start on ten fresh seeds. A2 minus A0 was −0.040 node-noise units, with an unadjusted 95% t interval of [−0.183, +0.103]. None of the eight declared contrasts passed Holm. D.3a showed no demonstrated A2 gain at these caps. Duplicate counts are unmeasured for A0, FIXR3 and EGATE. [Published analysis and review](https://github.com/dowlingwong/Agent_paper_B/tree/157888da3263048b33b7430b8bdbf98e18b8d986/docs/r1/reports/d3a_analysis_20261201)

## Draft checks and evidence pins

Both README `latexmk` commands ran from a clean checkout of the exact manuscript pin. Ghostscript counted the pages and located the start of the references on page 8. Both logs show three overfull boxes and zero undefined citations, undefined references or duplicate labels. The `FinalPaper` build stopped at the unset gate outcome guard with exit 12. The report diff passed `git diff --check`.

| Draft preview | Build exit | Last main-text page | Total PDF pages |
|---|---:|---:|---:|
| Gate non-pass | 0 | 8 | 46 |
| Gate pass | 0 | 8 | 44 |

| Verified published record | SHA-256 |
|---|---|
| PLAN | `d067c1aeba04072fce41140f6412dcde7c0b572c46968e025744207421bfe279` |
| Frozen D.3 revision 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Signed terminal audit addendum | `8e4d206ac68faf0ae8b082ad40a1ceb182602faf6e43a64079f44a3cfd046ef7` |
| D.3a analysis JSON | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| Mechanism-coverage report | `3f58c224a94cb4e9790c24bfc0110831d85f9a5b92b74e3e6f5cb6933aaecba7` |
| Mechanism-coverage review | `3fb319dcd66ab74dfe19a876d6162cf99ecd2a581ecf9091d95157e4c619f9df` |

## Next round

- **Running elsewhere, last reported at 14:57 UTC.** Under `compute/20261128-24`, G.5 run `c3_t1_labels_20261128` sealed Houseprice audits-wave1. Houseprice `campaigns-wave2/attempt-1` was running with 24 ledger entries. Compute should check TASL-2 tmux `g5-a2-mlgym-houseprice-campaigns2-20261201`, runner PID `127979`, campaign PID `128294` and the wrapper exit before sealing and starting the wave-2 audits. The TASL-7 proposer was healthy, PID `3096456`. The recorded pool check found zero project HTCondor jobs and Ada had no Paper B job. [Compute receipt](https://github.com/dowlingwong/Agent_paper_B/blob/5f7a92d1c8d38ec1cff78bfcfe1487ce5a92677e/reports/20261201-23-round.md)
- **G.5 node 8 blocked.** Compute recorded `check-ar-record` STOP 15 for `autoresearch_fixedtokens`. G5-ARPEND A requires exactly one reviewed `G5_AR_PREREQUISITES_<YYYYMMDD>.md` on research `main`. The coordinator owns publication. The missing record binds the sealed G.1b summary, reviewed REL-T1-G1B copy, D21 verdict, P10 declaration and `ar-cond7a` environment. No node-8 job ID exists. The four addenda are queued serially on the TASL-2 slot. [STOP 15 record](https://github.com/dowlingwong/Agent_paper_B/blob/5f7a92d1c8d38ec1cff78bfcfe1487ce5a92677e/reports/20261201-23-round.md#node-8-autoresearch_fixedtokens--stop-15-blocker-new-finding)
- **Manuscript evidence blocked.** G.5 seals and the tails amendment precede author-signed T1 train/dev release. The receipt precedes A3 and A5 fitting, which precedes arms freeze. C1 and the offline gate have separate release conditions. D.3b also needs its same-job smoke and signed authorization. D.3c and HPO references have their own launch prerequisites. Relevant result fields and realized T1 scope remain placeholders. The author owns the disclosure wording. The current proof-status placeholder mentions a coordinator spot check already recorded in `STATE.md`. [Submission dependencies](https://github.com/dowlingwong/Agent_paper_B/blob/fac64ea6ddcfe5fe6f12c553d58367deadcb6060/STATE.md#paper-b-submission-dependencies-reconciled-1-dec-1250-adopts-the-authors-coordinator-draft-card)
- **Local handoff, coordinator and Compute.** The Paper C digits E2 pilot desk delivery `local/20261201-04` has tier-E acceptance. Its draft bindings await coordinator verification and a Compute check before the separate author-signed launch. Local reported no pilot job ID. [Local delivery](https://github.com/dowlingwong/Agent_paper_B/blob/8495629aee035e0731a5ad70933119c43df31b8c/reports/20261201-04-paperc-e2-pilot.md)

**Decided alone.** Used temporary Git metadata for the origin fetch, exact-pin builds and report branch because the assigned research worktree denied writes to `FETCH_HEAD`. Reconciled job IDs against the latest published Compute receipt. The research claim-sheet worktree copy matches its accepted branch. The other tracked edits are in the pre-migration manuscript snapshot. Existing work was preserved. Zero Writer job submissions or sealed-data reads.
