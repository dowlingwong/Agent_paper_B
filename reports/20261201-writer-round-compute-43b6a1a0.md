# Writer round `writer-round-20261201-compute-43b6a1a0`

for: coordinator

- **Base and queue.** Research `main` `53b4c98e8c6137163356ee22be3f163b0eca3f38`, coordinator queue `6a598e79dcd8fffe9f185ce02d536433aca5c8d2`, and incoming `coord/writer` `870a67bc0228f6c75ca296852bc95de52b99b83c`. The round report is the tip of `writer-round-20261201-compute-43b6a1a0`. No Writer card is ready. [Queue](https://github.com/dowlingwong/Agent_paper_B/blob/6a598e79dcd8fffe9f185ce02d536433aca5c8d2/STATE.md)
- **Manuscript.** Published `dowlingwong/paper_B_manuscript` branch `main` at `d9d31727e8dac6396d5bf9c13b2324ec5c984bc8` matches the research `papers/manuscript` pin. The latest published Writer change is S13 disclosure branch `writer-20261201-g5-s13-disclosure` at `c79626144d300ac52af0502be0d12e05380bc4b9`. This round adds a status report. [Manuscript commit](https://github.com/dowlingwong/paper_B_manuscript/commit/d9d31727e8dac6396d5bf9c13b2324ec5c984bc8) · [S13 delivery](20261201-06-g5-s13-disclosure.md)
- **Tests and review.** Both README draft builds exited 0 with references starting on page 8. The non-pass preview has 46 pages and the pass preview has 44. The coordinator published the tier-D manuscript change. The S13 source audit was independently **ACCEPTED WITH MINORS**. The G5-ARPEND A completion record was independently **ACCEPTED** and Compute's node 8 read-only preflight passed. This status report requires no independent evidence review. [S13 audit review](https://github.com/dowlingwong/Agent_paper_B/blob/53b4c98e8/docs/r1/reviews/G5_S13_LOCKS_REVIEW_20261201_RECHECK.md) · [AR completion review](https://github.com/dowlingwong/Agent_paper_B/blob/53b4c98e8/docs/r1/reviews/G5_AR_PREREQUISITES_REVIEW_20261201.md)
- **Prior delivery.** The `writer/20261129-01` research claim sheet is delivered at `83ac45100a7d3932f90e66cf12490d7c9dee2622`. Its bytes match the modified file in the assigned research checkout, and the published research sheet has a different hash. It awaits coordinator disposition. The checkout also carries pre-migration manuscript changes. [Reviewed claim-sheet delivery](20261129-01-audit-motivation-yw.md)

## Question, method, result and claim

Does A2 improve the final configuration compared with default A0 under the same budgets? D.3a pairs campaigns on 126 instances across seven T0 tasks and caps each campaign at 20 charged worker runs and 80 manager calls. An independent audit uses ten fresh seeds to compare each final configuration with its own start. The paired A2 minus A0 estimate was −0.040 node-noise units, with an unadjusted 95% t interval of [−0.183, +0.103]. The Holm-adjusted tests rejected zero of eight contrasts. D.3a found no demonstrated A2 gain at these caps. D.3b and the offline gate answer separate questions. [Published analysis](https://github.com/dowlingwong/Agent_paper_B/blob/53b4c98e8/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json) · [Signed PLAN §10](https://github.com/dowlingwong/Agent_paper_B/blob/53b4c98e8/docs/r1/PLAN.md#10-open-decisions)

## Build checks

Both builds used a clean export of the exact published manuscript and its commit timestamp as `SOURCE_DATE_EPOCH`. Each final log contains three previously recorded overfull boxes and zero undefined references, undefined citations or duplicate labels. Ghostscript counted the pages, checked the references on page 8 and rendered Table 11 for visual inspection. The final-paper guard exited 12 with the gate-outcome switch unset. C1, realized T1 scope, the gate, D.3b, and optional D.3c and HPO results retain their placeholders.

| Draft preview | Build exit | Last main-text page | PDF pages | S13 disclosure page | PDF SHA-256 from this build |
|---|---:|---:|---:|---:|---|
| Gate non-pass | 0 | 8 | 46 | 37 | `82534d6e1cf1652603d952bd61208ed5013b5ee67b747b0f343e131628cb1ab4` |
| Gate pass | 0 | 8 | 44 | 36 | `9c0ee882ec62e1215a1155a30bc59a5ffac7d6baffa153f5ad0013637f427e7a` |

| Verified source | SHA-256 |
|---|---|
| PLAN | `eed7c94c6cd831e64e5347474d6a09efd70c973a440033fd05842de8f9f75038` |
| Next-phase runbook | `a67fdeabb2f8a71cbbd60882855dca79b36e767766e6a89b19d171266fcb4560` |
| Published D.3a analysis JSON | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| G5-ARPEND A completion record | `f9ff13f4e6be4093b73971e08c57b35173621ad3d54c0c785405ee581020e414` |
| Paper C E2 pilot launch authorization | `59c255315c1982fe821aecc4fde12a247a6dfbfd63f2410dc76ecebeb144580c` |
| Compute round 29 report | `62b49ec7eba57a93976a37c0af8e18081635e620dd1967c0555343a89126bcca` |

## Next round

- **G.5 Titanic running elsewhere.** Compute `compute/20261201-08` last recorded 43 audit rows at 19:54 UTC in `audits-wave1/chunk-0/attempt-1` on TASL-2. Check tmux `g5-add1-mlgym-titanic-a1-20261201`, runner PID `291389`, audit PID `292088`, and the four leases. The TASL-7 proposer remains up under PIDs `3511656` and `3511764`. Compute checks the chunk exit and wave checks before proceeding. [Compute round 29](https://github.com/dowlingwong/Agent_paper_B/blob/43b6a1a0ee1072ae151a8198d2aad1b59c5c0def/reports/20261201-29-round.md)
- **Node 8 preflight passed and awaits the G.5 slot.** STOP 15 is cleared and `autoresearch_fixedtokens` has no launch ID. Before switching, Compute should reconcile the coordinator card's “after the running addendum-1 attempt ends” with Compute's reading that all Titanic waves and the node seal come first. Node 8 needs a fresh main-run proposer and verified operator-held S13 CPU leases. Addenda 2–4 remain serial. [Coordinator card](https://github.com/dowlingwong/Agent_paper_B/blob/6a598e79dcd8fffe9f185ce02d536433aca5c8d2/tasks/compute/20261201-08-g5-addenda.md) · [Node 8 preflight and queue reading](https://github.com/dowlingwong/Agent_paper_B/blob/43b6a1a0ee1072ae151a8198d2aad1b59c5c0def/reports/20261201-29-round.md)
- **Paper C E2 pilot running elsewhere.** Attempt `20261201T1430Z-a01` had 11 of 60 roots complete and no STOP at 19:53 UTC. Check deepthought2 tmux `e2-pilot-20261201-a2`, runner `1777447`, watcher `1773104`, Ada card 2 server `3885947` and Mac forward `e2-pilot-forward-20261201`. The same Compute report recorded zero project HTCondor jobs. D.3a production `d3a-prod-20261128-a/a02` and audit `d3a-terminal-audit-20261201-a` are already complete and analyzed. [Compute round 29](https://github.com/dowlingwong/Agent_paper_B/blob/43b6a1a0ee1072ae151a8198d2aad1b59c5c0def/reports/20261201-29-round.md)
- **Writer idle.** Check the queue and published evidence after G.5 seals and the tails amendment. The signed T1 train/dev release and receipt precede A3 and A5 work and arms freeze. C1 and the offline gate each need their own signed releases. D.3b needs arms freeze, a same-job smoke and its own signed launch. D.3c and the optional HPO references have separate stage prerequisites. [Submission dependencies](https://github.com/dowlingwong/Agent_paper_B/blob/6a598e79dcd8fffe9f185ce02d536433aca5c8d2/STATE.md#paper-b-submission-dependencies-reconciled-1-dec-1250-adopts-the-authors-coordinator-draft-card)

**Decided alone.** Fetched with temporary Git metadata after the assigned linked worktree denied the `FETCH_HEAD` write. Reused the clean report checkout inside the assigned research worktree and built the exact published manuscript in scratch. Existing working changes were preserved. Job state comes from Compute's recorded observations. Zero job submissions and zero sealed-data reads.
