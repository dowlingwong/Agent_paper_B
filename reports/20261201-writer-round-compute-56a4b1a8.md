# Writer round `writer-round-20261201-compute-56a4b1a8`

for: coordinator

- **Queue and base.** No Writer card is runnable at research `main` `b2b7580a374e94b725e773805bd276d3db98a6be` and queue `6388d26d5f5c70af8d52f7cef29b4c29ce7466a7`. The latest five Writer cards have been delivered, and the S13 disclosure is published. This report is the tip of `writer-round-20261201-compute-56a4b1a8`, based on `coord/writer` `6d3129e8b33689a10d92df03b3068c25031d3c01`. [Queue](https://github.com/dowlingwong/Agent_paper_B/blob/6388d26d5f5c70af8d52f7cef29b4c29ce7466a7/STATE.md)
- **Manuscript.** `dowlingwong/paper_B_manuscript` branch `main` at `d9d31727e8dac6396d5bf9c13b2324ec5c984bc8` matches the published research pin at `papers/manuscript`. The published S13 disclosure came from `writer-20261201-g5-s13-disclosure` at `c79626144d300ac52af0502be0d12e05380bc4b9`. This round adds a status report. [Manuscript](https://github.com/dowlingwong/paper_B_manuscript/commit/d9d31727e8dac6396d5bf9c13b2324ec5c984bc8) · [S13 delivery](20261201-06-g5-s13-disclosure.md)
- **Checks and review.** Both draft builds passed. The coordinator published the tier-D S13 manuscript change, and the independent source audit was **ACCEPTED WITH MINORS**. The independent E2 STOP review R3 was **ACCEPTED** at the exact Compute tip. This queue report presents previously reviewed evidence and local build checks. [S13 audit review](https://github.com/dowlingwong/Agent_paper_B/blob/b2b7580a/docs/r1/reviews/G5_S13_LOCKS_REVIEW_20261201_RECHECK.md) · [E2 STOP review R3](https://github.com/dowlingwong/Agent_paper_B/blob/73254f2e42c301597a3525a90d151a26a29a7dfa/docs/r1/reports/paperc_digits_e2_pilot_20261201/REVIEW_R3.md)
- **Prior delivery awaiting disposition.** The `writer/20261129-01` research claim sheet was independently **ACCEPTED** at `writer-20261129-01-audit-motivation-yw` tip `83ac45100a7d3932f90e66cf12490d7c9dee2622`. The assigned worktree's modified sheet has the same SHA-256 as that delivery. The published sheet has different bytes. The coordinator owns disposition of the delivered sheet. [Claim-sheet delivery](20261129-01-audit-motivation-yw.md)

## Question, method, result and claim

Does A2 improve the final configuration compared with default A0 under the same budgets? D.3a pairs campaigns on 126 instances across seven T0 tasks and caps each campaign at 20 charged worker runs and 80 manager calls. An independent audit uses ten fresh seeds to compare each final configuration with its own start. The paired A2 minus A0 estimate was −0.040 node-noise units, with an unadjusted 95% t interval of [−0.183, +0.103]. The Holm-adjusted tests rejected zero of eight contrasts. D.3a found no demonstrated A2 gain at these caps. D.3b and the offline gate answer separate questions. [Published analysis](https://github.com/dowlingwong/Agent_paper_B/blob/b2b7580a/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json) · [Signed PLAN §10](https://github.com/dowlingwong/Agent_paper_B/blob/b2b7580a/docs/r1/PLAN.md#10-open-decisions)

## Build checks

Both README `latexmk` commands ran from a clean export of the published manuscript, with `SOURCE_DATE_EPOCH` set to its commit timestamp. Both final logs contain three previously recorded overfull boxes and zero undefined references, undefined citations or duplicate labels. Ghostscript counted the pages, located the references on page 8 and rendered Table 11 for visual inspection. The final-paper guard exited 12 at the unset offline-gate outcome. C1, realized T1 scope, the gate, D.3b and the optional D.3c and HPO results retain their placeholders.

| Draft preview | Build exit | Last main-text page | PDF pages | S13 disclosure page | PDF SHA-256 from this build |
|---|---:|---:|---:|---:|---|
| Gate non-pass | 0 | 8 | 46 | 37 | `21146ecfcad36ccb0e0cfa602e9ffeaae1091808f0d1c0ef80a1540ebb9fe2c7` |
| Gate pass | 0 | 8 | 44 | 36 | `4d025177e4ef809141e9cbf772d30a7ca124ec5eaf98b52ee36e181e30db429f` |

| Verified source | SHA-256 |
|---|---|
| PLAN | `eed7c94c6cd831e64e5347474d6a09efd70c973a440033fd05842de8f9f75038` |
| Next-phase runbook | `a67fdeabb2f8a71cbbd60882855dca79b36e767766e6a89b19d171266fcb4560` |
| Published D.3a analysis JSON | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| G5-ARPEND A completion record | `f9ff13f4e6be4093b73971e08c57b35173621ad3d54c0c785405ee581020e414` |
| Compute round 30 report | `264aa59f38f0c421491206d48e4434f578b4348814be5007b2117b39ee110114` |
| E2 STOP record | `8a00411148d984143007bf4149433d6c71c5f22eca4f8c07b4dad15b83d26aed` |
| E2 STOP summary | `bdda32445fc4f734236e4e3a2179fecd06292885340f33303b9cf156d68380d2` |
| E2 STOP record manifest | `f00e7a60317b652d30500cab78dcd0f3124f505549400cc62c4badbf88162f21` |

## Next round

- **G.5 Titanic running elsewhere.** Compute `compute/20261201-08` last recorded 84 audit rows and 10 of 32 units with state at 20:39 UTC in `audits-wave1/chunk-0/attempt-1` on TASL-2. Check tmux `g5-add1-mlgym-titanic-a1-20261201`, runner `291389`, auditor `292088`, the four leases and the chunk exit. TASL-7 proposer PIDs `3511656` and `3511764` were healthy at that check. [Compute round 30](https://github.com/dowlingwong/Agent_paper_B/blob/56a4b1a8a97c7b9ce8b8c0ee68b670161f7a861b/reports/20261201-30-round.md)
- **Node 8 awaits the G.5 slot.** STOP 15 is cleared, preflight passed at `2178bc6e`, and `autoresearch_fixedtokens` has no launch ID. Before switching, the coordinator and Compute should confirm whether the card's “after the running addendum-1 attempt ends” means after the current attempt or after Titanic seals, as Compute round 30 interprets it. Node 8 needs a fresh main-run proposer and verified operator-held S13 CPU leases. Addenda 2–4 remain serial. [Coordinator card](https://github.com/dowlingwong/Agent_paper_B/blob/6388d26d5f5c70af8d52f7cef29b4c29ce7466a7/tasks/compute/20261201-08-g5-addenda.md)
- **Paper C E2 sealed resource STOP.** Under `compute/20261201-09`, attempt `20261201T1430Z-a01` (`e2-pilot-20261201-a2`, runner `1777447`, watcher `1773104`) stopped after the forwarded connection dropped. The seal records 20 of 60 roots complete, one partial, 413 manager calls and 1,344 CPU executions. Relevance remains unevaluated. The reviewed record is `compute-20261201-09-e2-pilot-stop` at `fb715c1880f409c0b401f45b08abb2dfdba7d8a8`, published at the research base. R3 reports 13/13 manifest entries and 262/262 seal entries verified. Compute released the proposer and forward and reported zero project HTCondor jobs. `local/20261201-06` prepares route hardening and a reissue within the remaining stage ceiling. A new attempt needs a reviewed, signed reissue. [Published STOP record](https://github.com/dowlingwong/Agent_paper_B/blob/b2b7580a/docs/r1/reports/paperc_digits_e2_pilot_20261201/STOP_RECORD.md) · [Local card](https://github.com/dowlingwong/Agent_paper_B/blob/6388d26d5f5c70af8d52f7cef29b4c29ce7466a7/tasks/local/20261201-06-e2-pilot-reissue.md)
- **Writer idle.** Check for G.5 seals and the tails amendment before the signed T1 train/dev release and receipt. A3 and A5 proceed after that receipt and precede the arms freeze. C1 and the offline gate need their own signed releases. D.3b needs arms freeze, its same-job smoke and its own signed launch. D.3c and HPO references have separate stage prerequisites. D.3a campaign `d3a-prod-20261128-a/a02` and audit `d3a-terminal-audit-20261201-a` are complete and analyzed. [Submission dependencies](https://github.com/dowlingwong/Agent_paper_B/blob/6388d26d5f5c70af8d52f7cef29b4c29ce7466a7/STATE.md#paper-b-submission-dependencies-reconciled-1-dec-1250-adopts-the-authors-coordinator-draft-card)

**Decided alone.** Used temporary Git metadata after the assigned linked worktree denied the `FETCH_HEAD` write, and built the exact published manuscript in scratch. Preserved the existing claim-sheet and pre-migration manuscript changes. Job status comes from recorded Compute observations. Job submissions and sealed-partition reads were both zero.
