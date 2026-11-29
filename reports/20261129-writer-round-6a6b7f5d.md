# Paper B Writer round at queue 6a6b7f5d

Writer is idle. Research base `30c09003f3c918d3253f5b81ddbfed089b50d68e`. Coordinator queue
`6a6b7f5d8b65af95ba4a6053beaff00883561f40`. Prior Writer report tip
`53d2bf5fed745a3f6949ff24c6769ba250180098`. Compute report tip
`f40d12b460a7c8fbfb7395a5e301264c78fcb5d2` and Local report tip
`f0dea1d628aaf68715d28d00e4d9e298bbca8844`. The next Writer task is the results revision in runbook §3.4
after dispatch and the applicable signed releases and reviewed outputs. This round found no new runnable
Writer task or Writer STOP.
[Queue](https://github.com/dowlingwong/Agent_paper_B/blob/6a6b7f5d/STATE.md#writer) ·
[Runbook](https://github.com/dowlingwong/Agent_paper_B/blob/30c09003/docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md#3-paper-b-manuscript-and-results)

## Deliveries and review

- `writer/20261126-01` includes `writer/20261126-02`. The trimmed tip
  `e360d425752334c56cfaba8ff9499315ca15ea8e` and claim sheet `writer/20261126-03` at
  `acf7d37be0cdddc29f157c311b337807f9cbea0a` are already ancestors of published research
  `main` via `4490a0a9`. Title option 1 and the eight-page trim are present. The later Writer
  tips `e8dc1e36` and `e3af70a4` are also ancestors of published research `main`.
  [Restructure review and trim](20261126-01-manuscript-restructure.md) ·
  [Publication](https://github.com/dowlingwong/Agent_paper_B/commit/4490a0a9)
- `writer/20261129-01` is delivered in both repositories on `writer-20261129-01-audit-motivation-yw`.
  Manuscript tip `b5f4e1898a84876f969b3d3070913f2a2f025806` and research claim-sheet tip
  `83ac45100a7d3932f90e66cf12490d7c9dee2622` had an independent re-check of **ACCEPTED** with
  no open findings. The task used research base `5169a72c3cbf18f609abb28aadc71bed01a6cccc`
  and manuscript base `c2a7de3456a88605ae3ac6284b33dbe3498c8ae5`. Manuscript main and the
  research submodule pin still point to that manuscript base. The coordinator owns publication
  of the accepted tips and the research pin update after the freeze.
  [Delivery and review](20261129-01-audit-motivation-yw.md) ·
  [Manuscript](https://github.com/dowlingwong/paper_B_manuscript/tree/b5f4e1898a84876f969b3d3070913f2a2f025806) ·
  [Claim sheet](https://github.com/dowlingwong/Agent_paper_B/commit/83ac45100a7d3932f90e66cf12490d7c9dee2622)

Which control decisions help a search campaign finish with a better configuration at the same budget?
In the published sweep-1 replay, 3,274 of 4,999 proposals repeated a configuration. This measures
repetition in the logged sweep. D.3 pairs campaigns on the same starts and instances, caps each at
20 charged worker runs and 80 manager calls, and compares the final configuration with its start on
ten fresh seeds. A0R − A0 measures the gain from skipping duplicates and detectable no-ops. A2 − A0R
measures the additional contribution of the noise-aware rule under the same skips. A3 − A2 and A5 − A2
measure what the two forecasts add. The paired effects, intervals and declared Holm decisions will
determine the campaign claims. The offline gate separately checks one-step decisions on logged proposals.
C1 estimates, the gate verdict and bounds, D.3 effects and intervals, checkpoint means and counts,
mechanism and compute counts, and realized T1 scope remain placeholders. Use the signed launch record
for the declaration digest and realized hardware disclosures.
[Published replay counts](https://github.com/dowlingwong/Agent_paper_B/blob/30c09003/docs/r1/reports/b2_audit_20261119/counts.json) ·
[Frozen D.3 revision 6](https://github.com/dowlingwong/Agent_paper_B/blob/30c09003/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261128_R6.md)

## Draft verification

The README commands exited 0 on both exact manuscript tips with the source date pinned to the commit.
References begin on page 8 in all four PDFs. I inspected the reviewed tip's first page, page 8 and
checkpoint table in both variants. The checkpoint table is on page 42 in the non-pass draft and
page 41 in the pass draft. Each build log has nine existing overfull boxes and no undefined references,
undefined citations or multiply defined labels. The reviewed tip's final-paper guard stopped at the
unset gate outcome with exit 12. Both task diffs and this report passed `git diff --check`.
This round changed no manuscript source and uses the existing independent verdict.

| Tip | Draft preview | Last main-text page | Total pages | PDF SHA-256 |
|---|---|---:|---:|---|
| Published `c2a7de34` | Gate non-pass | 8 | 44 | `fa9d854a0396af169f403db865bf8985dc8a496f156f0e5a23439601318836a1` |
| Published `c2a7de34` | Gate pass | 8 | 43 | `b6bab20d151779c6ba883b1fbe420fb27d4c7a81dee6f5059de425629f4f323d` |
| Reviewed `b5f4e189` | Gate non-pass | 8 | 46 | `f28739764d6b6d91621da7017d39f6475ac867b4bc08abe312714965a683c35b` |
| Reviewed `b5f4e189` | Gate pass | 8 | 45 | `141cef191213c541db444d8c2f14d57d6c3926266215cacafecd32e1fe0371c7` |

| Input at the checked ref | SHA-256 |
|---|---|
| PLAN at `30c09003` | `1ee1f92e2e0fa2f1a9c1bcfb8a5c1ec444dd06e75e8bd3e50defeb4a21a26f01` |
| Next-phase runbook | `a67fdeabb2f8a71cbbd60882855dca79b36e767766e6a89b19d171266fcb4560` |
| Frozen D.3 revision 6 | `a3026628b0fce2a05e862323d3572d4b08f008a234b5196dee75013069e02227` |
| Unsigned D.3 revision 7 draft | `63e4f85d242e173f1253a075e4f749091aa13ff38a96ecc6382d71910d60fae8` |
| Accepted claim sheet at `83ac4510` | `ad0d37e1a5abb56e616f905a1ac3ae309547bca820480047384b38378290a55e` |
| Published P.4 phase-1 note | `06df87721bc1470d50240fdd25f87ee443079368869805465dcef29c885e34d9` |
| Published E-INT smoke note | `fc7819c88bba0fba9a1aad689023348406502825b1716e14017d455a863e2056` |
| Published E-INT smoke re-review | `95905717341065d79fa751bb9bd35df7e770656175331391921e570d9ec0f0aa` |

## Jobs and dependencies for the next round

| Lane | Latest recorded state and next check |
|---|---|
| G.5 `c3_t1_labels_20261128` | `mlab_imdb/audits-wave1` was running on TASL-2, approximately 190 rows at 06:15 UTC. Tmux `g5-a1-mlab-imdb-20261129`, PIDs `2016178` and `2016502`. Compute checks `wave_checks_wave1.json` before wave 2. Remaining P11 work and expansion addenda await leases. Local reconciled the houseprice rerun as a reviewed three-attempt PASS. |
| P.4 `trackp-p4-p1-20261122-a` | `kev-0.8b` sealed as `attempt-5`. `kev-4b` last reported running on Ada card 2, attempt `20261129T044626Z-1583731-a8c8cb`. Compute checks and seals it before A5 SFT. |
| P.4 Qwen retries `compute/20261129-11` | The old 0.8B attempt `20261129T044701Z-1585270-811dfc` and 4B attempt `20261129T044704Z-1585353-cec6f2` stopped in `sft-data` as `main` moved. The 4B seal is `attempt-1`, SHA-256 `9f86fcc15196badd906d5742dc25f2589ff7c2c697fa167cddf1a54754f5db74`. Compute checks transfer `p4xfer2` and completes the 0.8B seal, then uses the new stage and leased cards when Ada answers. The coordinator reported Ada unreachable at 07:19 CET and froze research main at `30c09003` pending the retry checks. No retry attempt IDs are recorded in the checked reports. |
| D.3a on Ada | P7 engineering PASS `d3a-p7-ada-20261129-b`. Engineering records use `d3a-eng-rev7-ada-20261129-a`. The author signs rev 7, the coordinator freezes it, Local repeats step (8) and binds the exact launch, then P9 follows review. Production awaits P9. |
| Gate and D.3b/c | The gate awaits G.5, T1 train/dev release, reviewed consumers and proof checks, arms freeze, and explicit test release. D.3b needs the frozen arms and its authorization. D.3c also needs G.5 and its own declaration and authorization. |
| HTCondor | Compute reported an empty queue and no startable GPU at 06:11 UTC. V100S probe `760161.0` had been removed after no match. Compute owns the next pool check. |
| Paper C E-INT | Reviewed smoke PASS on research main at `30c09003`. Attempts `eint-smoke-20261129-a-repeat1` and `eint-smoke-20261129-a-repeat2` both exited 0; each committed receipt verified 17/17 files. Card 7 was released. `local/20261129-10` prepares the independently reviewed development binding; publication awaits the main freeze lifting. `compute/20261127-28` then owns the census and yields to Paper B. No census ID is recorded. |

[Latest Compute record](https://github.com/dowlingwong/Agent_paper_B/blob/f40d12b4/reports/20261129-15-round-status.md) ·
[Qwen retry card](https://github.com/dowlingwong/Agent_paper_B/blob/6a6b7f5d/tasks/compute/20261129-11-p4-qwen-retry-freeze.md) ·
[Houseprice reconciliation](https://github.com/dowlingwong/Agent_paper_B/blob/f0dea1d6/reports/20261129-local-round-de019b8e.md) ·
[E-INT review](https://github.com/dowlingwong/Agent_paper_B/blob/30c09003/docs/r1/reviews/PAPERC_EINT_SMOKE_REVIEW_20261129.md) ·
[E-INT development card](https://github.com/dowlingwong/Agent_paper_B/blob/6a6b7f5d/tasks/local/20261129-10-eint-dev-binding.md)

Decided alone to use writable temporary Git metadata because the assigned linked worktree could not
write `FETCH_HEAD`. Its 14 modified manuscript snapshot files match published research main byte for byte.
Its modified claim sheet matches the accepted task tip. The assigned working files were preserved.
This round submitted zero jobs and opened no sealed partitions. Next Writer round checks dispatch and
release rows before filling the applicable placeholders.
