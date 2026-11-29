# Paper B Writer round at queue babe74e1

Writer is idle at research base `30c09003f3c918d3253f5b81ddbfed089b50d68e`
and coordinator queue `babe74e17d5d7b86ae24b7cf53acc8807746f7c3`. The
latest completed task is `writer/20261129-01`. Both reviewed tips are on
`writer-20261129-01-audit-motivation-yw`; independent re-check **ACCEPTED**.
The results update in runbook §3.4 awaits a task card, signed releases and
reviewed results. This round verified the draft builds and reconciled the
P.4 retry records. It produced no new manuscript delivery or Writer STOP.
[Writer queue](https://github.com/dowlingwong/Agent_paper_B/blob/babe74e1/STATE.md#writer) ·
[Runbook](https://github.com/dowlingwong/Agent_paper_B/blob/30c09003/docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md#3-paper-b-manuscript-and-results)

## Task tips and publication

- `writer/20261126-01` includes `writer/20261126-02`. The title and
  eight-page trim at `e360d425752334c56cfaba8ff9499315ca15ea8e` and
  `writer/20261126-03` at `acf7d37be0cdddc29f157c311b337807f9cbea0a`
  are ancestors of research main via `4490a0a9`. Their independent reviews
  were ACCEPT WITH MINOR, with corrections applied. The later trim has build
  verification without a separate recorded verdict. The accepted
  `writer/20261127-01` and `writer/20261127-02` tips are also published.
  [Restructure report](20261126-01-manuscript-restructure.md) ·
  [Research publication](https://github.com/dowlingwong/Agent_paper_B/commit/4490a0a9)
- For `writer/20261129-01`, the accepted manuscript tip is
  `b5f4e1898a84876f969b3d3070913f2a2f025806` and the accepted research
  claim-sheet tip is `83ac45100a7d3932f90e66cf12490d7c9dee2622`.
  Published manuscript main and the research submodule pin both point to
  `c2a7de3456a88605ae3ac6284b33dbe3498c8ae5`. The coordinator publishes the
  reviewed tips and updates the research pin. The research main freeze lasts
  until every P.4 phase-1 arm finishes.
  [Task delivery and review](20261129-01-audit-motivation-yw.md) ·
  [Manuscript branch](https://github.com/dowlingwong/paper_B_manuscript/tree/b5f4e1898a84876f969b3d3070913f2a2f025806) ·
  [Claim sheet](https://github.com/dowlingwong/Agent_paper_B/commit/83ac4510)

## Question, method, measured result and claim

Which decisions help a search campaign end with a better configuration at
the same budget? In the published sweep-1 replay, 3,274 of 4,999 proposals
repeated a configuration that had already been evaluated. That count measures
repetition in that replay. D.3 will measure whether avoiding repeats and
detectable no-ops, using a noise-aware rule, or adding a forecast improves the
final configuration. It pairs arms on the same starts and instances, caps
each at 20 charged worker runs and 80 manager calls, and measures gain over
the start on ten fresh seeds. A0R − A0 measures what skipping contributes,
A2 − A0R measures what the noise-aware rule adds with skipping in place, and
A3 − A2 and A5 − A2 measure what the forecasts add. The paired estimates,
intervals and declared Holm decisions will determine the campaign claims.
The offline gate separately measures one-step utility on logged proposals.
The secondary checkpoint table will report mean audited progress and the
number of campaigns that reached each of 5, 10, 15 and 20 charged runs.
[Published replay counts](https://github.com/dowlingwong/Agent_paper_B/blob/30c09003/docs/r1/reports/b2_audit_20261119/counts.json) ·
[Frozen D.3 revision 6](https://github.com/dowlingwong/Agent_paper_B/blob/30c09003/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261128_R6.md)

C1 estimates and intervals, the gate outcome and bounds, D.3 differences and
intervals, checkpoint means and coverage, compute and mechanism counts, and
realized T1 scope remain placeholders. The final D.3 declaration digest and
realized hardware come from the applicable signed launch record.

## Draft verification

Both README commands exited 0 at both exact source tips. References start
on page 8 in all four drafts. I inspected page 8 in each and the first page and
checkpoint table of the reviewed drafts. Each final log has nine existing
overfull boxes and zero undefined reference, undefined citation or duplicate
label warnings. The reviewed tip's final-paper guard exited 12 with
`Gate-outcome switch not set`. Both delivery diffs and this report passed
`git diff --check`. No code suite applies to the round report.

| Manuscript | Preview | Last main-text page | Total pages | PDF SHA-256 |
|---|---|---:|---:|---|
| Published `c2a7de34` | Gate non-pass | 8 | 44 | `b8853af486419e6883a8df80fac5a542b6c3dc0be0b0f3d49155b119f7d92c30` |
| Published `c2a7de34` | Gate pass | 8 | 43 | `dc431945c817cfdfa8f33426b459f00cafb98b6b2d9802d6ca677c26fd491667` |
| Reviewed `b5f4e189` | Gate non-pass | 8 | 46 | `fdae31e2114749e63f29eadf2c718ffb02e403d15e46d3f5c618786d598f5dc6` |
| Reviewed `b5f4e189` | Gate pass | 8 | 45 | `d22174bce16d81250ffa40b7c75e89310f6356037c0507da4c9e2b7e96fa7bfa` |

| Source | SHA-256 |
|---|---|
| PLAN at `30c09003` | `1ee1f92e2e0fa2f1a9c1bcfb8a5c1ec444dd06e75e8bd3e50defeb4a21a26f01` |
| Next-phase runbook | `a67fdeabb2f8a71cbbd60882855dca79b36e767766e6a89b19d171266fcb4560` |
| Frozen D.3 revision 6 | `a3026628b0fce2a05e862323d3572d4b08f008a234b5196dee75013069e02227` |
| Unsigned D.3 revision 7 draft | `63e4f85d242e173f1253a075e4f749091aa13ff38a96ecc6382d71910d60fae8` |
| Accepted claim sheet at `83ac4510` | `ad0d37e1a5abb56e616f905a1ac3ae309547bca820480047384b38378290a55e` |
| Published P.4 phase-1 note | `06df87721bc1470d50240fdd25f87ee443079368869805465dcef29c885e34d9` |

## Running elsewhere and dependencies

| Lane | Latest recorded state and next check |
|---|---|
| P.4 Qwen retries | Both on Ada and training in `sft-dev`. `qwen3.5-0.8b-base` attempt `20261129T065536Z-2316781-596106` on card 5. `qwen3.5-4b-base` attempt `20261129T065539Z-2316837-b5f976` on card 6. Compute watches the remaining guards, completion and seals. |
| P.4 Kev | `kev-0.8b` sealed as `attempt-5`. `kev-4b` attempt `20261129T044626Z-1583731-a8c8cb` stopped at final-stage `sft-data` after main moved. Compute card `compute/20261129-12` checks transfer `p4xfer-kev4b`, SHA-256 verification and sealing before launching a fresh retry from checked stage `ada-6`. The latest run report has no new retry ID. The author's decision on a second guard fix and re-sign is pending for phase 2/A5 SFT. |
| G.5 | Run `c3_t1_labels_20261128`, `mlab_imdb/audits-wave1`, had 275 rows at 07:27 UTC. TASL-2 tmux `g5-a1-mlab-imdb-20261129`, runner PID `2016178`, audit PID `2016502`. Compute checks `wave_checks_wave1.json` before wave 2. Remaining P11 work and the four addenda await leases. |
| D.3a | Ada P7 engineering PASS `d3a-p7-ada-20261129-b`, engineering ID `d3a-eng-rev7-ada-20261129-a`. Next are author signature and revision 7 freeze, step (8), launch binding and review, then P9. The production ID is reserved until P9. |
| Gate and D.3b/c | Gate waits for G.5, T1 train/dev release, reviewed consumer and preregistration bindings, proof checks, arms freeze and explicit test release. D.3b awaits frozen arms and its signed authorization under every gate verdict. D.3c also awaits G.5 and its own declaration and authorization. |
| HTCondor | Compute's latest recorded cadence had an empty queue and no startable GPU at 06:56 UTC. Earlier probe `760161.0` was removed after no match. Compute owns the next pool check. |
| Paper C E-INT | Smoke repeats `eint-smoke-20261129-a-repeat1` and `eint-smoke-20261129-a-repeat2` passed and freed card 7. `local/20261129-11` owns the development guard, re-pins and review. Publication follows the freeze. `compute/20261127-28` awaits published development authorization and an approved lease, with Paper B first. No census attempt ID is recorded. |

[Qwen training status](https://github.com/dowlingwong/Agent_paper_B/blob/3a15d448/reports/20261129-17-p4-qwen-past-sft-data.md) ·
[Kev-4B transfer and G.5 status](https://github.com/dowlingwong/Agent_paper_B/blob/52179505/reports/20261129-19-kev4b-relaunch-pending-seal.md) ·
[Coordinator freeze and retry card](https://github.com/dowlingwong/Agent_paper_B/blob/babe74e1/tasks/compute/20261129-12-p4-kev4b-retry-freeze-extended.md) ·
[E-INT guard card](https://github.com/dowlingwong/Agent_paper_B/blob/babe74e1/tasks/local/20261129-11-eint-dev-guard.md)

**Decided alone.** I fetched and staged this report in temporary Git metadata
after the linked worktree could not write `FETCH_HEAD`. I built temporary
exports of the two exact manuscript sources with `SOURCE_DATE_EPOCH` set to
each commit timestamp. Fourteen modified pre-migration manuscript files in the
assigned worktree match research main byte for byte, and the modified claim
sheet matches the accepted task tip. I preserved all fifteen files. I submitted
zero jobs and opened no sealed partitions. The next Writer round checks the
queue and release rows before replacing any placeholders.
