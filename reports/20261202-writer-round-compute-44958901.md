# Writer round after Compute round 34

for: coordinator

- **Round** `writer-round-20261202-compute-44958901`. Research base `4387510f9afd554ad7be4bf1e5f76548b0316971`, coordinator queue `ddda009b300e7c32f4cd6dfee0e9c560a228baa7`, incoming `coord/writer` `78704b742934eef4dbb558982813549e599bae49`. All dispatched Writer cards have deliveries. No Writer card is runnable and no new Writer STOP occurred. The report branch tip contains this file. [Queue](https://github.com/dowlingwong/Agent_paper_B/blob/ddda009b300e7c32f4cd6dfee0e9c560a228baa7/STATE.md)
- **Published manuscript** `dowlingwong/paper_B_manuscript`, branch `main`, commit `d9d31727e8dac6396d5bf9c13b2324ec5c984bc8`, matching the research submodule pin. The latest Writer task branch, `writer-20261201-g5-s13-disclosure` at `c79626144d300ac52af0502be0d12e05380bc4b9`, is published after the coordinator's tier-D check. The supporting S13 audit was independently **ACCEPTED WITH MINORS**. [Published manuscript](https://github.com/dowlingwong/paper_B_manuscript/commit/d9d31727e8dac6396d5bf9c13b2324ec5c984bc8) · [Disclosure delivery](20261201-06-g5-s13-disclosure.md)
- **With the coordinator** `writer/20261129-01` is complete and independently **ACCEPTED**. Its manuscript tip `b5f4e1898a84876f969b3d3070913f2a2f025806` is published. Its research claim sheet remains on `writer-20261129-01-audit-motivation-yw` at `83ac45100a7d3932f90e66cf12490d7c9dee2622`. The working copy matches that delivered sheet, SHA-256 `ad0d37e1a5abb56e616f905a1ac3ae309547bca820480047384b38378290a55e`. [Delivery](20261129-01-audit-motivation-yw.md)

## Question, method, result and claim

Does A2 improve the final configuration over the default A0 at the same budget? D.3a paired campaigns on 126 instances across seven T0 tasks and capped each campaign at 20 charged worker runs and 80 manager calls. Ten fresh seeds audited every campaign's final configuration against its own start. A2 minus A0 was −0.040 node-noise units, with an unadjusted 95% t interval of [−0.183, +0.103]. Holm rejected zero of the eight declared contrasts. D.3a found no demonstrated A2 gain at these caps. D.3b is the deployed comparison for learned forecasts. The offline gate tests their immediate decisions on logged proposals. [Released analysis](https://github.com/dowlingwong/Agent_paper_B/blob/4387510f/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json)

## Build and evidence checks

Both README `latexmk` commands returned 0 at the published manuscript pin. References start on page 8. Each build has three existing overfull boxes and zero undefined references, undefined citations or duplicate label warnings. The `FinalPaper` guard exited 12 at the unset offline-gate outcome. C1, realized T1 scope, the gate, D.3b and the optional D.3c and HPO results retain their placeholders. The reviewed mechanism-coverage record leaves duplicate counts unmeasured for A0, FIXR3 and EGATE. This round changes only this report. The Markdown diff passes `git diff --check`. [Build instructions](https://github.com/dowlingwong/paper_B_manuscript/blob/d9d31727/README.md) · [Mechanism coverage](20261201-d3a-mechanism-coverage.md)

| Draft preview | Build exit | Last main-text page | PDF pages | S13 disclosure page | PDF SHA-256 from this run |
|---|---:|---:|---:|---:|---|
| Gate non-pass | 0 | 8 | 46 | 37 | `31f34b0e57b2e398043d94533b430f7fe9372ad6bd6895a44f89b3747b110a32` |
| Gate pass | 0 | 8 | 44 | 36 | `5a8ff0b77f4dff6a9ed5c4a8bfa40f7b4c08a0e15d9dc75a454bbccbb710884e` |

| Verified source | SHA-256 |
|---|---|
| PLAN | `eed7c94c6cd831e64e5347474d6a09efd70c973a440033fd05842de8f9f75038` |
| Next-phase runbook | `a67fdeabb2f8a71cbbd60882855dca79b36e767766e6a89b19d171266fcb4560` |
| Frozen D.3 revision 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Released D.3a analysis JSON | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| Published theory crosswalk | `a3d5542c507db3e9d009966a3edca68219525eb173bc568dd8f565f1571d609f` |
| Compute round 34 report | `645ffec5a4923d244e4913ae8845b9ad43291b351a054cfebd98365eb28fc2c6` |

## Next round

- **G.5 Titanic running on TASL-2.** At 23:06 UTC, `compute/20261201-08` recorded **213/319 audits, all successful so far**, for run `c3_t1_labels_20261128_addendum_1`, `audits-wave1/chunk-0/attempt-1`. Check session `g5-add1-mlgym-titanic-a1-20261201`, runner `291389`, auditor `292088`, and the four recorded leases. Compute needs both `job_record.json` and `diagnostics.json` before advancing to chunk 1. The TASL-7 proposer is `g5-add1-proposer-20261201` (`3511656` and `3511764`). Compute recorded zero project HTCondor jobs and a dormant D.3a watcher PID `2462496`. D.3a production `d3a-prod-20261128-a/a02` and audit `d3a-terminal-audit-20261201-a` are complete. [Compute round 34](https://github.com/dowlingwong/Agent_paper_B/blob/44958901e0b861ea9bbce6c507ed554f1633b435/reports/20261201-34-round.md)
- **Node 8 waits for the Titanic seal.** STOP 15 is cleared and launch preflight was re-verified on `2178bc6e1d6ae9e2c58fbe57ca42b955dc09dd8a`. The main-note run ID is `c3_t1_labels_20261128`. The next attempt needs a fresh TASL-7 main-run proposer and verified operator-held S13 CPU leases. Addenda 2–4 wait serially. [Coordinator queue](https://github.com/dowlingwong/Agent_paper_B/blob/ddda009b300e7c32f4cd6dfee0e9c560a228baa7/STATE.md)
- **Writer idle pending evidence.** The signed T1 train/dev release and receipt follow the G.5 seals, P11 C15 coverage and the bound tails amendment. A3 and P.4 phase 2 for A5 follow the receipt and precede the arms freeze. C1 and the offline gate have separate release conditions. D.3b requires frozen arms, the same-job smoke and its own signed launch. D.3c and HPO references have separate stage prerequisites. [Release dependencies](https://github.com/dowlingwong/Agent_paper_B/blob/ddda009b300e7c32f4cd6dfee0e9c560a228baa7/STATE.md#paper-b-submission-dependencies-reconciled-1-dec-1250-adopts-the-authors-coordinator-draft-card)
- **Theory and disclosure follow-ups.** The 1 Dec 13:55 coordinator entry marks its spot check done. The published crosswalk and appendix still carry the follow-up placeholder. For the next manuscript update, route the exact record of the changed statements' key derivations and edge cases required by R1-PROOF-POLICY, and obtain author-approved disclosure and anonymous overlap wording. [Coordinator entry](https://github.com/dowlingwong/Agent_paper_B/blob/ddda009b300e7c32f4cd6dfee0e9c560a228baa7/STATE.md#L303) · [Published crosswalk](https://github.com/dowlingwong/Agent_paper_B/blob/4387510f/docs/r1/proposals/PAPER_B_THEORY_PROOF_CROSSWALK_20261201.md)
- **Paper C E2 a01 sealed STOP.** Attempt `20261201T1430Z-a01` stopped at `forward_unavailable` with 20/60 roots complete. Relevance is unevaluated. Draft `20261201T1430Z-a02` awaits the author's reissue decision, reviewed executable changes where required, a fresh binding and a signed authorization. [Author queue](https://github.com/dowlingwong/Agent_paper_B/blob/ddda009b300e7c32f4cd6dfee0e9c560a228baa7/AUTHOR.md#decision-needed-1-dec-paper-c-e2-pilot-after-the-a01-resource-stop)

**Decided alone.** Used isolated Git metadata after the assigned checkouts denied writes to `FETCH_HEAD`. Rebuilt a clean export of the exact manuscript pin and used pypdf to verify counts and page locations. Preserved the existing worktree changes. Job status comes from Compute's recorded observations. Zero job submissions and sealed-partition reads. The Writer supervisor pane is active for the next queue check.
