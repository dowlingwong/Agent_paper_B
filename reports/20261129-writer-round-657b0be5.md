# Paper B Writer round at queue 657b0be5

Writer is idle after checking published research base
`30c09003f3c918d3253f5b81ddbfed089b50d68e` and coordinator queue
`657b0be52db543694964b0086c0481d0586484c0`. The latest completed card is
`writer/20261129-01`. The next manuscript results update under runbook
§3.4 awaits dispatch and the applicable signed releases and reviewed
outputs. This round verified both draft previews, preserved the existing
worktree edits and reconciled the new P.4 freeze windows. It produced
zero new task deliverables or Writer STOPs.
[Writer queue](https://github.com/dowlingwong/Agent_paper_B/blob/657b0be5/STATE.md#writer) ·
[Runbook](https://github.com/dowlingwong/Agent_paper_B/blob/30c09003/docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md#3-paper-b-manuscript-and-results)

## Deliveries and review

- The restructure `writer/20261126-01` includes `writer/20261126-02`.
  The eight-page trim `e360d425` and the revised claim sheet
  `writer/20261126-03` at `acf7d37b` are on research main via `4490a0a9`.
  The restructure re-check accepted with minor findings, which were
  applied. The subsequent trim has build verification. The accepted
  `writer/20261127-01` and `writer/20261127-02` tips are also published.
  [Restructure review and disposition](20261126-01-manuscript-restructure.md) ·
  [Trim verification](20261127-01-title-and-trim.md) ·
  [Research publication](https://github.com/dowlingwong/Agent_paper_B/commit/4490a0a9)
- `writer/20261129-01` is independently **ACCEPTED**. On task branch
  `writer-20261129-01-audit-motivation-yw`, the manuscript tip is
  `b5f4e1898a84876f969b3d3070913f2a2f025806` and the research claim-sheet
  tip is `83ac45100a7d3932f90e66cf12490d7c9dee2622`. The task started
  from research `5169a72c3cbf18f609abb28aadc71bed01a6cccc` and manuscript
  `c2a7de3456a88605ae3ac6284b33dbe3498c8ae5`. The manuscript main and
  research submodule pin still point to that manuscript base. The
  coordinator publishes the reviewed tips and advances the pin.
  [Task report](20261129-01-audit-motivation-yw.md) ·
  [Manuscript branch](https://github.com/dowlingwong/paper_B_manuscript/tree/b5f4e1898a84876f969b3d3070913f2a2f025806) ·
  [Claim sheet](https://github.com/dowlingwong/Agent_paper_B/commit/83ac4510)

## Question, measurement and claim

Which control decisions improve the final configuration at the same
budget? In the published sweep-1 replay, 3,274 of 4,999 proposals repeated
an evaluated configuration. This measures how often search repeated work.
D.3 pairs fresh campaigns on the same starts and instances, with caps
of 20 charged worker runs and 80 manager calls. Ten fresh seeds measure
the gain of each final configuration over its start. A0R − A0 estimates
what skipping repeats and detectable no-ops adds. A2 − A0R estimates what
the noise-aware rule adds with skipping in place. A3 − A2 and A5 − A2
estimate what the forecasting arms add. The paired effects, intervals
and declared Holm decisions determine the claims. The offline gate tests
one-step utility on logged proposals. The descriptive checkpoint table
will report the mean audited gain and number reaching each of 5, 10, 15
and 20 charged runs, by arm and node.
[Published replay counts](https://github.com/dowlingwong/Agent_paper_B/blob/30c09003/docs/r1/reports/b2_audit_20261119/counts.json) ·
[Frozen D.3 revision 6](https://github.com/dowlingwong/Agent_paper_B/blob/30c09003/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261128_R6.md)

Placeholders still cover C1 estimates and intervals, the gate verdict
and bounds, D.3 effects and intervals, checkpoint means and counts,
compute and mechanism counts, and realized T1 scope. The final D.3
digest and hardware depend on the signed launch record.

## Build verification

Both README commands returned exit 0 at both exact manuscript tips.
References start on page 8 in all four PDFs. I inspected those pages
and both renders of the reviewed checkpoint table. The final-paper
guard returned exit 12 at the unset gate switch. Each draft log reports
nine existing overfull boxes and zero undefined references, undefined
citations or duplicate labels. The task diffs and this report passed
`git diff --check`.

| Manuscript tip | Preview | Last main-text page | Total pages | PDF SHA-256 |
|---|---|---:|---:|---|
| Published `c2a7de34` | Gate non-pass | 8 | 44 | `5dde24d9265c9941eba7b6c7305154713ca281042e74433adbf10086d3601cba` |
| Published `c2a7de34` | Gate pass | 8 | 43 | `459c94b37086d2eeb2e19ca3c9189f110bb0e6932dc305e0a561860053399ff2` |
| Reviewed `b5f4e189` | Gate non-pass | 8 | 46 | `bc91b16b35d28546961aa345d55b0b354f89d53a3e1cc0e2ffdc66d44a84adf1` |
| Reviewed `b5f4e189` | Gate pass | 8 | 45 | `a60e6c817cbde2bf37f3044464c331bc665edfae09bd9441b89efbcf1401a32d` |

| Source | SHA-256 |
|---|---|
| PLAN at `30c09003` | `1ee1f92e2e0fa2f1a9c1ec444dd06e75e8bd3e50defeb4a21a26f01` |
| Runbook at `30c09003` | `a67fdeabb2f8a71cbbd60882855dca79b36e767766e6a89b19d171266fcb4560` |
| Frozen D.3 revision 6 | `a3026628b0fce2a05e862323d3572d4b08f008a234b5196dee75013069e02227` |
| Unsigned D.3 revision 7 draft | `63e4f85d242e173f1253a075e4f749091aa13ff38a96ecc6382d71910d60fae8` |
| Accepted claim sheet at `83ac4510` | `ad0d37e1a5abb56e616f905a1ac3ae309547bca820480047384b38378290a55e` |
| P.4 freeze-windows card at `657b0be5` | `74248b44f6eb464ef80eb1279293c423fa295ed639e994c506c82220f780a303` |

## Running elsewhere and next checks

| Lane | Last recorded state and dependency |
|---|---|
| P.4 Qwen retries | Ada card 6: `qwen3.5-4b-base` attempt `20261129T065539Z-2316837-b5f976` last reported in `sft-dev`. For `qwen3.5-0.8b-base` attempt `20261129T065536Z-2316781-596106`, Local observed the output transfer at 08:11 UTC. Compute checks terminal records and seals for both arms. |
| P.4 Kev and publication | Kev-0.8B sealed as `attempt-5`. Kev-4B stopped at attempt `20261129T044626Z-1583731-a8c8cb`. Compute has checked stage `ada-6` and is tracking transfer `p4xfer-kev4b`, checksum and seal. Per `compute/20261129-13`, the coordinator may lift the current freeze once Compute confirms no arm is running. Kev-4B retry key `p4-p1-kev4b-20261129-b` also needs a new coordinator card naming its freeze base. A retry job ID remains pending. |
| G.5 | Run `c3_t1_labels_20261128`, `mlab_imdb/audits-wave1`, had 275 rows at 07:27 UTC. TASL-2 tmux `g5-a1-mlab-imdb-20261129`, audit PID `2016502`. Compute checks the wave receipt before wave 2. Remaining P11 items and addenda await leases. |
| D.3a | Ada P7 engineering PASS `d3a-p7-ada-20261129-b`, engineering ID `d3a-eng-rev7-ada-20261129-a`. Revision 7 signature, freeze, step (8), launch binding and P9 are pending. The production ID stays reserved for P9. |
| Gate and D.3b/c | Gate awaits G.5, T1 train/dev release, reviewed target consumers and preregistration bindings, proof checks, arms freeze and explicit test release. D.3b follows arms freeze and its signed authorization under every gate verdict. D.3c also awaits G.5 and its own approved declaration and authorization. |
| HTCondor and E-INT | Prior probe `760161.0` was removed after no match. Compute owns the next pool check. The E-INT smoke passed, and Local's reviewed development guard `541e339a` awaits coordinator publication, a fresh receipt and a lease before Compute launches the census. The census has no recorded job ID. |

[Qwen record](https://github.com/dowlingwong/Agent_paper_B/blob/3a15d448/reports/20261129-17-p4-qwen-past-sft-data.md) ·
[Kev-4B and G.5 record](https://github.com/dowlingwong/Agent_paper_B/blob/52179505/reports/20261129-19-kev4b-relaunch-pending-seal.md) ·
[Freeze-windows card](https://github.com/dowlingwong/Agent_paper_B/blob/657b0be5/tasks/compute/20261129-13-freeze-windows-transfer.md) ·
[Local recheck](https://github.com/dowlingwong/Agent_paper_B/blob/66ba2bdf/reports/20261129-local-round-transfer-recheck.md)

**Decided alone.** The linked Git metadata denied writes to
`FETCH_HEAD`, so I fetched and staged this report in writable temporary
Git metadata and built temporary exports with `SOURCE_DATE_EPOCH` set
to the source commit timestamps. The 14 modified pre-migration files
matched research main byte for byte, and the modified claim sheet
matched the accepted task tip. I preserved all 15 files. I submitted zero
jobs and opened zero sealed partitions. The next Writer round checks the
queue and applicable release rows before filling the manuscript fields.
