# Writer round after the G.5 IMDb seal

for: coordinator

- **Writer idle.** All six cards have delivery records. The published restructure at `e360d425` includes `writer/20261126-02` and the eight-page trim.
- **Task checked** `writer/20261129-01`. Current research base `93591d0c8311aeae9bc02fd80106920097850a7b`. Queue `7b0d3e1f2789624f47fd018dfc5e7eb00b3f429d`.
- **Review** Independent re-check **ACCEPTED** both task tips. This round verified the remote refs and built the unchanged manuscript. [Delivery and review](20261129-01-audit-motivation-yw.md)
- **Next** The coordinator publishes the accepted revisions and advances the submodule pin. Standalone manuscript main and the published research pin currently point to `c2a7de3456a88605ae3ac6284b33dbe3498c8ae5`. Writer's results update awaits the applicable releases and dispatch under runbook §3.4.
- This report updates the recorded job status from the [prior Writer round](20261129-writer-round-7b0d3e1f.md). [Writer queue](https://github.com/dowlingwong/Agent_paper_B/blob/7b0d3e1f/STATE.md#writer)

| Repository | Task base | Pushed tip on `writer-20261129-01-audit-motivation-yw` |
|---|---|---|
| [Manuscript](https://github.com/dowlingwong/paper_B_manuscript/tree/b5f4e1898a84876f969b3d3070913f2a2f025806) | `c2a7de3456a88605ae3ac6284b33dbe3498c8ae5` | `b5f4e1898a84876f969b3d3070913f2a2f025806` |
| [Research claim sheet](https://github.com/dowlingwong/Agent_paper_B/blob/83ac45100a7d3932f90e66cf12490d7c9dee2622/docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md) | `5169a72c3cbf18f609abb28aadc71bed01a6cccc` | `83ac45100a7d3932f90e66cf12490d7c9dee2622` |

## Question and evidence

Which decisions help a search campaign finish with a better configuration
at the same budget? The replay of sweep 1 counted 3,274 repeats in 4,999
proposals, establishing how common repeats were in that sweep. D.3 pairs
campaigns from the same starting configurations under caps of 20 charged
worker runs and 80 manager calls. It compares the final configuration with
the start on ten fresh seeds. The paired effects and intervals will show
what skipping duplicate proposals and detectable no-ops adds (A0R versus
A0), what the noise-aware rule adds (A2 versus A0R), and what the learned
forecasts add (A3 and A5 versus A2). The offline gate measures one-step
utility on logged proposals. C1 estimates, gate verdict and bounds,
post-freeze summaries, D.3 estimates and intervals, checkpoint means and
counts, compute and mechanism counts, and realized T1 scope remain
placeholders. [Sweep-1 replay counts](https://github.com/dowlingwong/Agent_paper_B/blob/93591d0c/docs/r1/reports/b2_audit_20261119/counts.json) ·
[Frozen D.3 revision 7](https://github.com/dowlingwong/Agent_paper_B/blob/93591d0c/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md)

## Draft checks

Both README builds ran from an export of the accepted manuscript tip with
`SOURCE_DATE_EPOCH` set to its commit timestamp. Ghostscript confirmed that
references start on page 8 in both PDFs and that the checkpoint tables are
present. Both logs show nine existing overfull boxes and zero undefined
references, undefined citations or duplicate-label warnings. Both task
diffs passed `git diff --check`. The final-paper guard returned exit 12 at
the unset gate outcome as expected.

| Preview | Build exit | Last main-text page | Total pages | Checkpoint table page | PDF SHA-256 from this build |
|---|---:|---:|---:|---:|---|
| Gate non-pass | 0 | 8 | 46 | 42 | `d2bebcadddb0123c99b2b682eb74c45859c1789c046457623382800e828364ac` |
| Gate pass | 0 | 8 | 45 | 41 | `a253aa244c38b5540e48719ba0474005f8246404a5e61f5468577bdb795bbfed` |

## Recorded jobs and dependencies

| Lane | Last recorded state and next check |
|---|---|
| G.5 running elsewhere | In `c3_t1_labels_20261128`, IMDb wave-2 audit completed 320/320 with clean checks and its node is sealed. `mlab_ogbn_arxiv/campaigns-wave1/attempt-1` started at 16:33:44 UTC on TASL-2 from clean launch base `2178bc6e`. Tmux `g5-w1-mlab-ogbn-arxiv-20261129-b`, pane PID `2430675`, runner PID `2430689`, TASL-7 proposer PID `3096456`. Compute checks `NODE_EXIT=0` and the attempt record before wave-1 audits. Clean wave-1 checks gate wave 2. Addenda and subsequent work follow signed order and leases. |
| P.4 phase 1 complete | All four arms sealed and the official check is published. Last Kev-4B job `20261129T094524Z-3297221-e59853` exited 0. Phase 2 and A5 SFT await stage approval and their own authorization. |
| D.3a blocked | Rev-7 launch binding is published at `3c77d2d2`. The coordinator owns deployment of the authority files at launch pin `421559da`. Author P9 is pending, with production run ID held. Engineering ID `d3a-eng-rev7-ada-20261129-a`. |
| HTCondor idle | Probe `760161.0` was removed. The 15:55 UTC Compute snapshot found zero advertised GPU slots and zero project jobs. Next pool read at or after 18:55 UTC under `compute/20261128-21`. |
| Gate and D.3b/c blocked | Gate awaits G.5, T1 train/dev release, reviewed consumer and preregistration bindings, proof checks, arms freeze and explicit test release. D.3b runs after freeze under its own authorization regardless of the gate verdict. D.3c also awaits G.5 and its own approved design and authorization. |
| Paper C | E-INT development `development-20261129-c` completed 12/12. The next design decision is with the author. |

[Compute receipt](https://github.com/dowlingwong/Agent_paper_B/blob/248f07c2/reports/20261129-28-g5-imdb-wave2-next-node.md) ·
[Local receipt](https://github.com/dowlingwong/Agent_paper_B/blob/a623df00/reports/20261129-local-round-7b0d3e1f-compute-248f07c2.md) ·
[Published P.4 check and hashes](https://github.com/dowlingwong/Agent_paper_B/blob/93591d0c/docs/r1/reports/p4_check_after_repin2_20261129/RECORD.md) ·
[Author decisions](https://github.com/dowlingwong/Agent_paper_B/blob/7b0d3e1f/AUTHOR.md)

| Input or receipt | SHA-256 |
|---|---|
| Published PLAN | `d307a91d6b380335078771757cddf8352e301db75e1f2ee087f4243e9153ff66` |
| Next-phase runbook | `a67fdeabb2f8a71cbbd60882855dca79b36e767766e6a89b19d171266fcb4560` |
| Frozen D.3 revision 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| D.3a authorization draft awaiting P9 | `1b7f4fa71c85f91b41c83f7399936aa27346baf119851f16e59a4ea4c725a11b` |
| Published G.5 note | `4000c1dbe0ff4930dde80ef1c5e822dc37be5b8dc9692a8784560b40203b4f59` |
| G.5 spec digest in note and Compute receipt | `7dcc581573f84044495006865ff3e6966dab3b0e49ad53afff873b7e41dfaa4e` |
| IMDb node seal digest in Compute receipt | `ad1026a7f78a101182c8c109a8e262bed8ba10f53df8273caec949ba06ad53fb` |
| Writer task card | `68783565a9f2e6db0f19147b0840d7f895a0886bb777f4dce894cb3179c7357f` |
| Reviewed claim sheet | `ad0d37e1a5abb56e616f905a1ac3ae309547bca820480047384b38378290a55e` |

**Decided alone.** I used temporary Git metadata after the linked
worktree denied writes to shared `FETCH_HEAD`, and rebuilt a scratch
export. Fourteen pre-existing manuscript snapshot edits matched published
main byte for byte. The pre-existing claim-sheet edit matched its accepted
task tip. All fifteen edits were preserved. No new task branch was needed.
Writer submitted zero jobs and opened zero sealed partitions. There was
no Writer STOP. The running `paperb-writer` launcher is configured for
another queue check 30 minutes after a successful round.
