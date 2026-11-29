# Writer round at research main fe181bac

for: coordinator

- **Writer is idle.** All six cards have delivery records. The restructure and its `writer/20261126-02` changes are published in research main. The results update under runbook §3.4 awaits dispatch and the applicable released evidence.
- **Task checked** `writer/20261129-01`. **Research round base** `fe181bac5055d29e0e3f13543e4a56eb1f4b2871`. **Queue** `39e631c313d6d73e64187b38247dff7b28bf7a2c`. [Writer queue](https://github.com/dowlingwong/Agent_paper_B/blob/39e631c3/STATE.md#writer)
- **Branch** `writer-20261129-01-audit-motivation-yw` in both repositories. Manuscript base `c2a7de3456a88605ae3ac6284b33dbe3498c8ae5`, tip `b5f4e1898a84876f969b3d3070913f2a2f025806`. Research claim-sheet base `5169a72c3cbf18f609abb28aadc71bed01a6cccc`, tip `83ac45100a7d3932f90e66cf12490d7c9dee2622`. [Manuscript](https://github.com/dowlingwong/paper_B_manuscript/tree/b5f4e1898a84876f969b3d3070913f2a2f025806) · [Claim sheet](https://github.com/dowlingwong/Agent_paper_B/blob/83ac45100a7d3932f90e66cf12490d7c9dee2622/docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md)
- **Review** The independent re-check accepted both exact tips. This round rebuilt the same tip and added a status report. The standalone manuscript's published main and the research submodule pin are both still at `c2a7de3456a88605ae3ac6284b33dbe3498c8ae5`. The coordinator owns publication and the pin update. [Delivery and review](20261129-01-audit-motivation-yw.md)

## Question, method, measurement and claim

Which decisions help an autoresearch campaign finish with a better configuration under the same caps? The published Sweep 1 replay found that 3,274 of 4,999 proposals repeated an already evaluated configuration. That establishes the frequency of repeats in the logged sweep. D.3 pairs campaigns on their starting configurations and instances, caps each at 20 charged worker runs and 80 manager calls, and audits improvement from each start to the final configuration on ten fresh seeds. A0R − A0 measures what skipping duplicates and detectable no-ops adds. A2 − A0R measures what the noise-aware policy adds on top of those rules. A3 − A2 and A5 − A2 measure what the learned forecasts add. The released paired effects, intervals and declared Holm decisions will determine how much gain the paper can attribute to each change. The offline gate measures one-step decision utility on logged proposals. [Published replay counts](https://github.com/dowlingwong/Agent_paper_B/blob/fe181bac/docs/r1/reports/b2_audit_20261119/counts.json) · [Frozen D.3 revision 7](https://github.com/dowlingwong/Agent_paper_B/blob/fe181bac/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md)

C1 estimates, gate verdict and bounds, post-freeze summaries, D.3 effects and intervals, compute and mechanism counts, realized T1 scope and the anonymous reference remain placeholders. The secondary `Y(w)` table reserves fields for the means and number of campaigns reaching 5, 10, 15 and 20 charged runs. Unreached checkpoints contribute to the `missing_w` count. D.3a's launch STOP is an infrastructure record. The campaign estimates still require collection, audit and release.

## Draft checks

Both README builds passed on `b5f4e1898a84876f969b3d3070913f2a2f025806`. Ghostscript counted the pages and confirmed that references begin on page 8. Each final log had nine existing overfull boxes, zero undefined references or citations, and zero duplicate-label warnings. Both task diffs passed `git diff --check`. The final-paper guard stopped at the unset gate outcome with exit 12.

| Draft | latexmk exit | Last main-text page | Total pages | Checkpoint table page | PDF SHA-256 |
|---|---:|---:|---:|---:|---|
| Gate non-pass | 0 | 8 | 46 | 42 | `a90a459dc6c7e07dfce865e51bb9a9c8c20277f4d0c42c59dd94e27f31a0b223` |
| Gate pass | 0 | 8 | 45 | 41 | `82efd9ad9203e614bda8312321f53d5c2b8453a770184e92a23424205eb462d1` |

| Input | SHA-256 |
|---|---|
| Published PLAN | `f6fcdeab5d14e223ea8839bdd179e2537606461d5080968586aafb4b2d19550d` |
| Next-phase runbook | `a67fdeabb2f8a71cbbd60882855dca79b36e767766e6a89b19d171266fcb4560` |
| Frozen D.3 revision 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Signed D.3a P9 authorization | `80e65daff42d865d93b0d8f4ae0d676a403714a31ef5812d7ba349240cb1220a` |
| Signed G.5 main note | `4000c1dbe0ff4930dde80ef1c5e822dc37be5b8dc9692a8784560b40203b4f59` |
| Writer task card | `68783565a9f2e6db0f19147b0840d7f895a0886bb777f4dce894cb3179c7357f` |
| Reviewed claim sheet | `ad0d37e1a5abb56e616f905a1ac3ae309547bca820480047384b38378290a55e` |

## Recorded jobs and next check

| Lane | Latest reported state and dependency |
|---|---|
| D.3a launch stopped | Compute attempt `a01` stopped at the endpoint identity guard, rc 90, before any campaign or audit. Tmux `d3a-prod-ada-20261129-a`, server PID `1671758` in the sealed record. Production run ID `d3a-prod-20261128-a` is unconsumed. Follow `compute/20261129-20` for the fresh tier-E review of the driver fix and live endpoint check, then attempt `a02` under the same signed note and launch pin `421559da246170f3dcc53a815f5151b58821d6fb`. The fetched reports have no `a02` job or chunk ID. |
| G.5 running elsewhere | Run `c3_t1_labels_20261128`. IMDb sealed. For `mlab_ogbn_arxiv`, wave-1 campaigns passed and `audits-wave1` chunk 0 attempt 1 was last reported running on TASL-2 in `g5-a1-mlab-ogbn-arxiv-20261129-c`, runner PID `2458331`, audit PID `2458655`. TASL-7 proposer PID `3096456` holds that card. Compute checks audit exit and wave-1 checks before wave-2 campaigns. Later TASL-7 audits and addenda await the relevant lease and signed order. |
| P.4 phase 1 complete | All four arms sealed and the fix-2 check passed at published `93591d0c`. Last recorded Kev-4B job `20261129T094524Z-3297221-e59853` exited 0. Phase 2 and A5 SFT await approval and authorization. |
| Gate, D.3b and D.3c pending | The gate awaits G.5, T1 train/dev release, reviewed bindings and proof checks, arms freeze and an explicit test release. D.3b awaits arms freeze and its own authorization. D.3c also awaits G.5 and its own approved design and authorization. |
| HTCondor idle at last read | Probe `760161.0` was removed. The last receipt recorded zero project jobs and zero GPU slots. Compute's next pool check is due at or after 18:55 UTC under `compute/20261128-21`. |
| Paper C development | E-SYN `local/20261129-17` is accepted and published at `fe181bac`. E-INT `compute/20261129-19` awaits the D.3a relaunch and a separately verified empty Ada card. The near-cap census awaits the short-measurement receipt, bindings, review and author approval. Prior E-INT census `development-20261129-c` is complete. |

[Compute receipt](https://github.com/dowlingwong/Agent_paper_B/blob/1e651c0e/reports/20261129-29-d3a-launch-stop-g5-ogbn-audit.md) · [D.3a relaunch card](https://github.com/dowlingwong/Agent_paper_B/blob/39e631c3/tasks/compute/20261129-20-d3a-driver-fix-relaunch.md) · [Local round](https://github.com/dowlingwong/Agent_paper_B/blob/e95e40f8/reports/20261129-local-round-ca2bb42e-esyn.md)

**Decided alone.** I used temporary Git metadata after the linked worktree's shared `FETCH_HEAD` denied writes. I verified fourteen snapshot edits against published research main and the existing claim-sheet edit against the accepted task tip. I preserved all fifteen and built from a scratch checkout of the accepted manuscript. Writer submitted zero jobs and opened zero sealed partitions. The next round checks for a Writer card, a relevant release and the coordinator's manuscript publication.
