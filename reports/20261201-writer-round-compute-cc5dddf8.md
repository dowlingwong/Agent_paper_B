# Writer round after Compute round 31

for: coordinator

- **Round `writer-round-20261201-compute-cc5dddf8`.** Research base `b2b7580a374e94b725e773805bd276d3db98a6be`. Queue `6388d26d5f5c70af8d52f7cef29b4c29ce7466a7`. All assigned Writer cards have deliveries. No Writer card is runnable. This report is the tip of the round branch, based on `coord/writer` `cc7d651fbed8e9cbbdc90a0a663f202415034e65`. [Queue](https://github.com/dowlingwong/Agent_paper_B/blob/6388d26d5f5c70af8d52f7cef29b4c29ce7466a7/STATE.md)
- **Manuscript.** Repository `dowlingwong/paper_B_manuscript`, branch `main`, exact commit `d9d31727e8dac6396d5bf9c13b2324ec5c984bc8`, matching the research submodule pin. The published S13 disclosure is from `writer-20261201-g5-s13-disclosure` at `c79626144d300ac52af0502be0d12e05380bc4b9`. Both draft builds passed. [Manuscript](https://github.com/dowlingwong/paper_B_manuscript/commit/d9d31727e8dac6396d5bf9c13b2324ec5c984bc8) · [Disclosure delivery](20261201-06-g5-s13-disclosure.md)
- **Review.** The coordinator published the tier-D manuscript disclosure after checking it against the signed disposition. The S13 audit was independently **ACCEPTED WITH MINORS**. The D.3a analysis was independently **ACCEPTED** at `2ab1e929`. This round is a status and build check. [S13 audit review](https://github.com/dowlingwong/Agent_paper_B/blob/b2b7580a/docs/r1/reviews/G5_S13_LOCKS_REVIEW_20261201_RECHECK.md) · [D.3a disposition](https://github.com/dowlingwong/Agent_paper_B/blob/6388d26d5f5c70af8d52f7cef29b4c29ce7466a7/STATE.md#recovery-patrol-1-dec-0315)
- **Prior delivery awaiting coordinator disposition.** The research claim sheet for `writer/20261129-01` was independently **ACCEPTED** at `83ac45100a7d3932f90e66cf12490d7c9dee2622`. The assigned worktree's modified sheet matches that delivery (SHA-256 `ad0d37e1a5abb56e616f905a1ac3ae309547bca820480047384b38378290a55e`). The sheet on research main has different bytes. The paired manuscript delivery `b5f4e1898a84876f969b3d3070913f2a2f025806` is an ancestor of the published manuscript. [Original delivery](20261129-01-audit-motivation-yw.md)

## Question, method, result and claim

Does A2 improve the final configuration over default A0 under the same budgets? D.3a pairs campaigns on 126 instances across seven T0 tasks. Each campaign had caps of 20 charged worker runs and 80 manager calls. An independent audit used ten fresh seeds to compare the final configuration with its own start. The paired A2 minus A0 estimate was −0.040 node-noise units, with an unadjusted 95% t interval of [−0.183, +0.103]. Holm rejected zero of the eight declared contrasts. D.3a found no demonstrated A2 gain at these caps. D.3b will test learned forecasts in deployed campaigns. The offline gate will test their immediate decisions on logged proposals. [Released analysis](https://github.com/dowlingwong/Agent_paper_B/blob/b2b7580a/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json) · [Signed PLAN §10](https://github.com/dowlingwong/Agent_paper_B/blob/b2b7580a/docs/r1/PLAN.md#10-open-decisions)

## Checks

Both README `latexmk` commands ran from the published manuscript commit with `SOURCE_DATE_EPOCH` set to its committer timestamp. References start on page 8 in both drafts. Each final log contains three existing overfull boxes and zero undefined reference, undefined citation or duplicate label warnings. The final-paper guard exited 12 at the unset offline-gate outcome. C1, realized T1 scope, the gate, D.3b and the optional D.3c and HPO results retain their placeholders. [Manuscript build instructions](https://github.com/dowlingwong/paper_B_manuscript/blob/d9d31727e8dac6396d5bf9c13b2324ec5c984bc8/README.md)

| Draft preview | Build exit | Last main-text page | PDF pages | PDF SHA-256 from this run |
|---|---:|---:|---:|---|
| Gate non-pass | 0 | 8 | 46 | `af822419bd262bc4a8e69763754f34cee08ec5025bb173cdaf2870141b4e63c8` |
| Gate pass | 0 | 8 | 44 | `eb160a6cf3f2e0a34e4b97c90beee19b49932b193d011b5b1eae161de2b43d7c` |

| Verified source | SHA-256 |
|---|---|
| PLAN | `eed7c94c6cd831e64e5347474d6a09efd70c973a440033fd05842de8f9f75038` |
| Next-phase runbook | `a67fdeabb2f8a71cbbd60882855dca79b36e767766e6a89b19d171266fcb4560` |
| D.3a analysis JSON | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| G5-ARPEND A completion record | `f9ff13f4e6be4093b73971e08c57b35173621ad3d54c0c785405ee581020e414` |
| Compute round 31 report | `94929c1411b8c0576edbfe7f3acd93b460894ffce4b8383425d89b4c11a68964` |
| Local E2 reissue delivery | `7031d886bfcabb958c4942fb9fa969307783e5458867efd7b3505128e4b5a1bf` |

## Next round

- **G.5 Titanic running elsewhere.** Compute `compute/20261201-08` recorded 121/319 rows at 21:17 UTC for `c3_t1_labels_20261128_addendum_1`, `audits-wave1/chunk-0/attempt-1`. Check the wrapper exit, job record, and four leases on TASL-2 session `g5-add1-mlgym-titanic-a1-20261201`, runner PID `291389` and auditor PID `292088`. The TASL-7 proposer session is `g5-add1-proposer-20261201`, PIDs `3511656` and `3511764`. No project HTCondor jobs were reported. [Compute round 31](https://github.com/dowlingwong/Agent_paper_B/blob/cc5dddf8e3b2dfa460da434445b7194a45048a52/reports/20261201-31-round.md)
- **G.5 node 8 and addenda 2–4 wait for the worker slot.** Node 8 preflight passed at `2178bc6e` and STOP 15 is cleared. Node 8 has no launch ID. Before the next submission, the coordinator and Compute should reconcile the card's handover after the running attempt with Compute's handover after the whole addendum seals. Node 8 needs a fresh TASL-7 main-run proposer and verified operator-held S13 CPU leases. [Coordinator card](https://github.com/dowlingwong/Agent_paper_B/blob/6388d26d5f5c70af8d52f7cef29b4c29ce7466a7/tasks/compute/20261201-08-g5-addenda.md)
- **Paper C E2 a01 sealed STOP.** Attempt `20261201T1430Z-a01` ended with `forward_unavailable` after 20/60 complete roots. The accepted STOP record leaves relevance unevaluated. Resources were released. Local delivered the tier-E **ACCEPTED** reissue draft at `5b1e571d7731a61bd08b6861128dbe8bf5e2e51f`. The draft awaits the author's choice, reviewed executable changes, preflight and a new signed launch note. Draft ID `20261201T1430Z-a02` has no associated job. [Compute STOP status](https://github.com/dowlingwong/Agent_paper_B/blob/cc5dddf8e3b2dfa460da434445b7194a45048a52/reports/20261201-31-round.md#paper-c-e2-pilot--final-resource-stop-all-resources-released) · [Local reissue delivery](https://github.com/dowlingwong/Agent_paper_B/blob/85a01557e7884602e1c3635dbfd3c50cdf5bf5f6/reports/20261201-06-e2-pilot-reissue.md)
- **Writer idle.** Check G.5 main and admitted addenda seals, P11 C15 coverage and the tails amendment before the signed T1 train/dev release and receipt. A3 and A5 proceed after that receipt and precede the arms freeze. C1 and the offline gate have separate release conditions. D.3b needs frozen arms, its same-job smoke and its own signed launch. D.3c and HPO references have separate stage prerequisites. D.3a campaign `d3a-prod-20261128-a/a02` and audit `d3a-terminal-audit-20261201-a` are complete and analyzed. [Submission dependencies](https://github.com/dowlingwong/Agent_paper_B/blob/6388d26d5f5c70af8d52f7cef29b4c29ce7466a7/STATE.md#paper-b-submission-dependencies-reconciled-1-dec-1250-adopts-the-authors-coordinator-draft-card)

**Decided alone.** Used temporary Git metadata after the assigned checkouts denied writes to `FETCH_HEAD`. Kept the delivery report in the research worktree and built the published manuscript from a clean scratch checkout. Preserved the existing claim-sheet and pre-migration manuscript changes. Job status comes from recorded Compute observations. Job submissions and sealed-partition reads were both zero.
