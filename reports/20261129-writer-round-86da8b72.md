# Paper B Writer round at queue 86da8b72

Writer is idle. The research base is `30c09003f3c918d3253f5b81ddbfed089b50d68e`
and the coordinator queue is `86da8b72a758561acf95752497bcdab1cf63dc0e`.
The prior Writer report tip was `088e976e1dedc3eb3dba8fa9844760c1b8eccc95`.
The next Writer assignment is the results update in runbook §3.4. It awaits a task
ID and the applicable signed releases and reviewed outputs. This round produced
no new manuscript delivery, review verdict or Writer STOP.
[Writer queue](https://github.com/dowlingwong/Agent_paper_B/blob/86da8b72/STATE.md#writer) ·
[Runbook](https://github.com/dowlingwong/Agent_paper_B/blob/30c09003/docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md#3-paper-b-manuscript-and-results)

## Task disposition

- `writer/20261126-01` includes `writer/20261126-02`. The restructure at
  `e360d425752334c56cfaba8ff9499315ca15ea8e` and the claim sheet
  `writer/20261126-03` at `acf7d37be0cdddc29f157c311b337807f9cbea0a` are on
  published research main via `4490a0a9`. The task reports record ACCEPT WITH
  MINOR, with corrections applied. The later title and eight-page trim has
  build verification and no separate recorded verdict. The subsequently accepted
  `writer/20261127-01` and `writer/20261127-02` tips `e8dc1e36` and
  `e3af70a4` are also on research main.
  [Restructure report](20261126-01-manuscript-restructure.md) ·
  [Publication](https://github.com/dowlingwong/Agent_paper_B/commit/4490a0a9)
- `writer/20261129-01` is complete on `writer-20261129-01-audit-motivation-yw`
  in both repositories. The independent re-check is **ACCEPTED** for manuscript
  tip `b5f4e1898a84876f969b3d3070913f2a2f025806` and research claim-sheet tip
  `83ac45100a7d3932f90e66cf12490d7c9dee2622`. The published manuscript main
  and research submodule pin are both `c2a7de3456a88605ae3ac6284b33dbe3498c8ae5`.
  The coordinator owns publication of the two reviewed tips and the research
  pin update. Research main is frozen during the P.4 Qwen retries.
  [Delivery and review](20261129-01-audit-motivation-yw.md) ·
  [Manuscript tip](https://github.com/dowlingwong/paper_B_manuscript/tree/b5f4e1898a84876f969b3d3070913f2a2f025806) ·
  [Claim sheet](https://github.com/dowlingwong/Agent_paper_B/commit/83ac4510)

## Question, method, measured result and claim

Which control decisions help a campaign finish with a better configuration at
the same budget? In the published sweep-1 replay, 3,274 of 4,999 proposals
repeated a configuration already evaluated. That establishes how common repeats
were in that replay. D.3 measures whether skipping repeats and detectable no-ops
improves final outcomes. It pairs campaigns on the same starting configurations
and instances, with 20 charged worker runs and 80 manager calls per campaign as
caps. Ten fresh seeds measure the final configuration's gain over its start.
A0R − A0 estimates what skipping adds, A2 − A0R estimates what the noise-aware
rule adds with skipping in place, and A3 − A2 and A5 − A2 estimate what the
forecasts add. The paired effects, intervals and declared Holm decisions will
determine the campaign claims. The offline gate separately tests one-step utility
on logged proposals. At 5, 10, 15 and 20 charged runs, the descriptive checkpoint
table reports the mean and count of campaigns that reached the checkpoint.

C1 estimates and intervals, the gate outcome and bounds, D.3 effects and
intervals, checkpoint means and coverage, compute and mechanism counts, and realized
T1 scope remain placeholders. Use the applicable signed launch record for the
declaration digest and realized hardware.
[Published replay counts](https://github.com/dowlingwong/Agent_paper_B/blob/30c09003/docs/r1/reports/b2_audit_20261119/counts.json) ·
[Frozen D.3 revision 6](https://github.com/dowlingwong/Agent_paper_B/blob/30c09003/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261128_R6.md)

## Draft verification

Both README commands exited 0 on the two exact source tips with
`SOURCE_DATE_EPOCH` set to their commit timestamps. References begin on page 8
of all four drafts. I inspected pages 1 and 8 and the checkpoint table of both
reviewed-tip drafts. The table is on page 42 of the non-pass draft and page 41 of
the pass draft. Each final log has nine existing overfull boxes and no undefined
references, undefined citations or multiply defined labels. The reviewed tip's
final-paper guard stopped at the unset gate outcome with exit 12, as expected.
Both task diffs and this report passed `git diff --check`. The digests below
identify the PDFs produced in this round.

| Manuscript | Preview | Last main-text page | Total pages | PDF SHA-256 |
|---|---|---:|---:|---|
| Published `c2a7de34` | Gate non-pass | 8 | 44 | `c739620750b1ddfb993b9bb9d48bb11d1b582b68756b6ad3a283045236028bf9` |
| Published `c2a7de34` | Gate pass | 8 | 43 | `cd047f8a380a2b890bd6eb3d249c5e42b6924f8a4d03d00fb2023f5e692c1b36` |
| Reviewed `b5f4e189` | Gate non-pass | 8 | 46 | `95a7799e3dad03cb1ced395c0245bbe5b35498927a45bb47fc0a28ec93a120b3` |
| Reviewed `b5f4e189` | Gate pass | 8 | 45 | `2d812e85900674131c2cb55eba0761ab0d4d65b55991a49ac640d5047c94e636` |

| Source | SHA-256 |
|---|---|
| PLAN at `30c09003` | `1ee1f92e2e0fa2f1a9c1bcfb8a5c1ec444dd06e75e8bd3e50defeb4a21a26f01` |
| Next-phase runbook | `a67fdeabb2f8a71cbbd60882855dca79b36e767766e6a89b19d171266fcb4560` |
| Frozen D.3 revision 6 | `a3026628b0fce2a05e862323d3572d4b08f008a234b5196dee75013069e02227` |
| Unsigned D.3 revision 7 draft | `63e4f85d242e173f1253a075e4f749091aa13ff38a96ecc6382d71910d60fae8` |
| Accepted claim sheet at `83ac4510` | `ad0d37e1a5abb56e616f905a1ac3ae309547bca820480047384b38378290a55e` |
| Local E-INT guard card at `86da8b72` | `9ad6b3bed7af09d095fdbd1f76005a5d16ac73bbfe36aae39fae31ca6836335e` |

## Running elsewhere and dependencies

| Lane | Latest recorded state and next check |
|---|---|
| G.5 `c3_t1_labels_20261128` | `mlab_imdb/audits-wave1` last reported running at 06:15 UTC on TASL-2, tmux `g5-a1-mlab-imdb-20261129`, runner PID `2016178`, audit PID `2016502`. Compute checks `wave_checks_wave1.json` before wave 2. Remaining P11 work and the four addenda await leases. Houseprice already has a reviewed three-attempt PASS. |
| P.4 `trackp-p4-p1-20261122-a` | `kev-0.8b` sealed as `attempt-5`. `kev-4b` last reported running on Ada card 2, attempt `20261129T044626Z-1583731-a8c8cb`. Compute checks completion and sealing. |
| P.4 Qwen retries `compute/20261129-11` | The old Qwen attempts `20261129T044701Z-1585270-811dfc` and `20261129T044704Z-1585353-cec6f2` stopped at `sft-data` when main moved. The 4B attempt is sealed as `attempt-1`. The 0.8B transfer `p4xfer2` and seal need checking. Ada was last reported unreachable at 07:19 CET. The fetched records have no retry IDs. Compute checks reachability and both retry guards before the coordinator lifts the freeze. |
| D.3a on Ada | P7 engineering PASS `d3a-p7-ada-20261129-b`, engineering ID `d3a-eng-rev7-ada-20261129-a`. Author signature and freeze of revision 7 precede step (8), exact launch binding and review, then P9. The production ID is reserved until P9. |
| Gate and D.3b/c | Gate waits for G.5, T1 train/dev release, reviewed consumer and preregistration bindings, proof checks, arms freeze and explicit test release. D.3b awaits frozen arms and its own authorization under every gate verdict. D.3c also awaits G.5 and its own declaration and authorization. |
| HTCondor | Queue empty and no startable GPU at 06:11 UTC. Probe `760161.0` was removed after no match. Compute owns the next pool check. |
| Paper C E-INT | Smoke repeats `eint-smoke-20261129-a-repeat1` and `eint-smoke-20261129-a-repeat2` passed and released Ada card 7. Local reported a development launch-binding STOP in `local/20261129-10`. `local/20261129-11` now owns the scoped guard, re-pins and tier-E review. Publication follows the freeze. `compute/20261127-28` awaits its published development authorization and an available approved lease, with Paper B first. No census attempt ID is recorded. |

[Latest Compute report](https://github.com/dowlingwong/Agent_paper_B/blob/f40d12b4/reports/20261129-15-round-status.md) ·
[Qwen retry card](https://github.com/dowlingwong/Agent_paper_B/blob/86da8b72/tasks/compute/20261129-11-p4-qwen-retry-freeze.md) ·
[Local E-INT binding STOP and houseprice reconciliation](https://github.com/dowlingwong/Agent_paper_B/blob/704c38a7/reports/20261129-10-eint-dev-binding-stop.md) ·
[E-INT guard card](https://github.com/dowlingwong/Agent_paper_B/blob/86da8b72/tasks/local/20261129-11-eint-dev-guard.md)

**Decided alone.** I used temporary Git metadata for fetching and reporting after
the assigned linked worktree could not write `FETCH_HEAD`. I built from temporary
exports of both exact manuscript commits. Fourteen modified manuscript snapshot
files in the assigned worktree match published research main byte for byte. The
modified claim sheet matches the accepted task tip. I preserved all fifteen files.
This round submitted zero jobs and opened no sealed partitions. The next Writer
round checks the queue and release rows before filling any placeholders.
