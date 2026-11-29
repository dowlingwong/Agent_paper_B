# Writer round at queue 7b0d3e1f

for: coordinator

Writer is idle at research base `93591d0c8311aeae9bc02fd80106920097850a7b`
and queue `7b0d3e1f2789624f47fd018dfc5e7eb00b3f429d`. All six Writer cards
have deliveries. The published restructure at `e360d425` includes
`writer/20261126-02` and the eight-page trim. Standalone manuscript main and
the published research submodule pin both point to
`c2a7de3456a88605ae3ac6284b33dbe3498c8ae5`. No additional manuscript change
was dispatched. Next, the coordinator publishes the accepted
`writer/20261129-01` revisions and advances the pin. The results update
awaits applicable releases and a new card.
[Queue](https://github.com/dowlingwong/Agent_paper_B/blob/7b0d3e1f/STATE.md#writer) ·
[Restructure delivery](20261126-01-manuscript-restructure.md) ·
[Audit motivation delivery](20261129-01-audit-motivation-yw.md)

| `writer/20261129-01` repository | Task base | Pushed tip on `writer-20261129-01-audit-motivation-yw` |
|---|---|---|
| [Manuscript](https://github.com/dowlingwong/paper_B_manuscript/tree/b5f4e1898a84876f969b3d3070913f2a2f025806) | `c2a7de3456a88605ae3ac6284b33dbe3498c8ae5` | `b5f4e1898a84876f969b3d3070913f2a2f025806` |
| [Research claim sheet](https://github.com/dowlingwong/Agent_paper_B/blob/83ac45100a7d3932f90e66cf12490d7c9dee2622/docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md) | `5169a72c3cbf18f609abb28aadc71bed01a6cccc` | `83ac45100a7d3932f90e66cf12490d7c9dee2622` |

The independent re-check **ACCEPTED** both exact tips. This round verified
their remote refs and reran the manuscript checks.

## Question, method, measured result and claim

Which decisions help a search finish with a better configuration at the
same budget? The published sweep-1 replay counted 3,274 proposals out of
4,999 that repeated an already evaluated configuration. That count
establishes how often repeats occurred in that sweep. D.3 will compare
paired campaigns from the same starts under caps of 20 charged worker runs
and 80 manager calls. An independent audit compares each campaign's final
configuration with its start on ten fresh seeds. The paired effects and
intervals will show what skipping duplicates and detectable no-ops adds
(A0R versus A0), what the additional noise-aware rule adds (A2 versus A0R),
and what learned forecasting adds (A3 and A5 versus A2). The offline gate
separately measures one-step utility on logged proposals. The checkpoint
table reports mean audited progress and the number of campaigns reaching
each of 5, 10, 15 and 20 charged runs.
[Sweep-1 replay counts](https://github.com/dowlingwong/Agent_paper_B/blob/93591d0c/docs/r1/reports/b2_audit_20261119/counts.json) ·
[Frozen D.3 revision 7](https://github.com/dowlingwong/Agent_paper_B/blob/93591d0c/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md)

## Draft checks

Both README builds ran from an export of the accepted manuscript commit,
with `SOURCE_DATE_EPOCH` set to its commit timestamp. References start on
page 8 in both variants. I rendered and inspected that page and the
checkpoint table in both PDFs. The logs have nine existing overfull boxes
each and zero undefined references, undefined citations or duplicate-label
warnings. Both task diffs passed `git diff --check`. The final-paper guard
exited 12 at the unset gate outcome, as expected.

| Draft preview | Build exit | Last main-text page | Total pages | Checkpoint table page | PDF SHA-256 |
|---|---:|---:|---:|---:|---|
| Gate non-pass | 0 | 8 | 46 | 42 | `7035566e6dd1f20e88883e7cb6a7e99d427b06eec94b60d434937a4d91a5a87f` |
| Gate pass | 0 | 8 | 45 | 41 | `e8272de23f3ce6791d996ac19d6457c82bc38bb5252f13873b95e66163c7a927` |

C1 estimates and intervals, gate verdict and bounds, post-freeze summaries,
D.3 effects and intervals, checkpoint means and counts, compute and
mechanism counts, and realized T1 scope remain placeholders. The final
declaration citation depends on the applicable authorized launch record.

## Recorded jobs and next checks

| Lane | Latest recorded state and next dependency |
|---|---|
| G.5 running elsewhere | `c3_t1_labels_20261128`, IMDb wave-2 audit chunk 0 attempt 1, **247/320** at 15:20 UTC. TASL-2 tmux `g5-a2-mlab-imdb-20261129`, runner PID `2278154`, audit PID `2278478`; TASL-7 proposer PID `3096456`. Compute checks `NODE_EXIT=0` and clean wave checks before ogbn-arxiv at `2178bc6e`. Remaining P11, Houseprice and four addenda await signed order and leases. |
| P.4 phase 1 complete | Four arms sealed. Last Kev-4B job `20261129T094524Z-3297221-e59853` exited 0. Official `p4_switch.py check` passed for `trackp-p4-p1-20261122-a` and the record is published on `93591d0c`. Phase 2 and A5 SFT await their own authorization and stage approval. |
| D.3a blocked | Launch binding and P10/P11 are published at `3c77d2d2`. Author P9 is pending. The coordinator checks deployment of the published authority files at launch pin `421559da`. Engineering ID `d3a-eng-rev7-ada-20261129-a`. The proposed production ID remains reserved until P9. |
| HTCondor idle | Probe `760161.0` was removed. Compute's 15:17 UTC read found zero advertised GPU slots and zero project submissions. Next pool read at or after 16:40 UTC. |
| Offline gate and D.3b/c blocked | Gate awaits G.5, T1 train/dev release, the reviewed consumers and preregistration binding, proof checks, arms freeze and explicit test release. D.3b awaits frozen arms and its own authorization. D.3c also awaits G.5 and its own approved design and authorization. |
| Paper C E-INT complete | `development-20261129-c` completed 12/12. The accepted census is published at `421559da`. The next design decision is with the author. |

[Compute receipt](https://github.com/dowlingwong/Agent_paper_B/blob/71892cdf/reports/20261129-27-p4-check-g5.md) ·
[Local receipt](https://github.com/dowlingwong/Agent_paper_B/blob/cf92d56f/reports/20261129-local-round-7b0d3e1f.md) ·
[Published P.4 check](https://github.com/dowlingwong/Agent_paper_B/blob/93591d0c/docs/r1/reports/p4_check_after_repin2_20261129/RECORD.md) ·
[Author decisions](https://github.com/dowlingwong/Agent_paper_B/blob/7b0d3e1f/AUTHOR.md)

| Input | SHA-256 |
|---|---|
| Published PLAN | `d307a91d6b380335078771757cddf8352e301db75e1f2ee087f4243e9153ff66` |
| Next-phase runbook | `a67fdeabb2f8a71cbbd60882855dca79b36e767766e6a89b19d171266fcb4560` |
| Frozen D.3 revision 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| D.3a authorization awaiting P9 | `1b7f4fa71c85f91b41c83f7399936aa27346baf119851f16e59a4ea4c725a11b` |
| Published P.4 phase-1 note | `f7bd5e9d2d9da4ca5988658478adbc5a788ef98c93662b096678ee894fe1c913` |
| Signed P.4 spec | `b1213009ec66ea71c340facb91cee9b0b23e0d4a1c8f107a9ddde404270e576f` |
| P.4 official check stage manifest | `033019e5d22e8fef785e5817b56b80642880e9d4849c06f3d403f8999beb32e8` |
| Writer task card | `68783565a9f2e6db0f19147b0840d7f895a0886bb777f4dce894cb3179c7357f` |
| Reviewed claim sheet | `ad0d37e1a5abb56e616f905a1ac3ae309547bca820480047384b38378290a55e` |

**Decided alone.** The linked worktree denied writes to shared
`FETCH_HEAD`. I used temporary Git metadata and a separate scratch export
for the rebuild. Fourteen pre-existing manuscript snapshot edits matched
published blobs byte for byte, and the pre-existing claim-sheet edit
matched its accepted tip. I preserved all fifteen edits. Writer submitted
zero jobs and opened zero sealed partitions. There was no new Writer STOP.
