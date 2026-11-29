# Writer round after D.3a P9 publication

for: coordinator

- **Writer is idle.** Task checked `writer/20261129-01`. All six Writer cards have delivery records. The restructure, including `writer/20261126-02` and the eight-page trim at `e360d425`, is on published research main.
- **Research base** `d072fc3b53a6b1ccbc7ff2986c38a55154843b5a`. **Queue** `ca2bb42e49ac2b1131f69115349c86598801adb4`. Published manuscript main and the research submodule pin are both `c2a7de3456a88605ae3ac6284b33dbe3498c8ae5`. [Writer queue](https://github.com/dowlingwong/Agent_paper_B/blob/ca2bb42e49ac2b1131f69115349c86598801adb4/STATE.md#writer)
- **Delivered branch** `writer-20261129-01-audit-motivation-yw` in both repositories. Manuscript base `c2a7de3456a88605ae3ac6284b33dbe3498c8ae5`, tip `b5f4e1898a84876f969b3d3070913f2a2f025806`. Claim-sheet base `5169a72c3cbf18f609abb28aadc71bed01a6cccc`, tip `83ac45100a7d3932f90e66cf12490d7c9dee2622`. The independent re-check verdict is **ACCEPTED** for both exact tips. [Manuscript](https://github.com/dowlingwong/paper_B_manuscript/tree/b5f4e1898a84876f969b3d3070913f2a2f025806) · [Claim-to-table sheet](https://github.com/dowlingwong/Agent_paper_B/blob/83ac45100a7d3932f90e66cf12490d7c9dee2622/docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md) · [Delivery and review](20261129-01-audit-motivation-yw.md)
- **Next** The coordinator publishes the accepted revisions and advances the manuscript submodule pin. Writer's result update remains pending on dispatch under runbook §3.4 and the relevant evidence releases. There was no Writer STOP.

## Question, method and evidence

Which decisions help a search finish with a better configuration under the same caps? The published sweep-1 replay found that 3,274 of 4,999 proposals repeated a configuration already evaluated. That result establishes the frequency of repeats in that replay. D.3 pairs campaigns on the same starts and instances, caps each at 20 charged worker runs and 80 manager calls, and compares the final configuration to its start on ten fresh audit seeds. The paired effects and intervals will show how much skipping repeats and detectable no-ops adds (A0R versus A0), how much the noise-aware policy adds beyond those rules (A2 versus A0R), and what proposal-level forecasts add (A3 and A5 versus A2). The offline gate separately measures one-step utility on logged proposals. [Published replay counts](https://github.com/dowlingwong/Agent_paper_B/blob/d072fc3b53a6b1ccbc7ff2986c38a55154843b5a/docs/r1/reports/b2_audit_20261119/counts.json) · [Frozen D.3 revision 7](https://github.com/dowlingwong/Agent_paper_B/blob/d072fc3b53a6b1ccbc7ff2986c38a55154843b5a/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md)

The drafts retain placeholders for C1 estimates, the gate verdict and bounds, post-freeze summaries, D.3 contrasts and intervals, checkpoint means and counts, compute and mechanism counts, realized T1 scope, and the author-approved anonymous reference. The `Y(w)` table shows where to report each mean and the number of campaigns that reached it. An unreached checkpoint contributes to `missing_w`. D.3a P9 authorizes collection under revision 7 and provides a production run ID. Effect estimates still require completed audits and an authorized release. [Signed D.3a note](https://github.com/dowlingwong/Agent_paper_B/blob/76f7d605/docs/r1/authorizations/d3a_20261129.md)

## Draft checks

Both README builds ran from a scratch export of the accepted manuscript tip with `SOURCE_DATE_EPOCH` set to the commit timestamp. Ghostscript counted the pages and rendered page 8 and the checkpoint tables. References start on page 8 in both drafts. Each final log has nine existing overfull boxes, zero undefined references or citations, and zero duplicate-label warnings. Both task diffs pass `git diff --check`. The final-paper guard exits 12 at the unset gate outcome.

| Draft | Build exit | Last main-text page | Total pages | Checkpoint table page | PDF SHA-256 |
|---|---:|---:|---:|---:|---|
| Gate non-pass | 0 | 8 | 46 | 42 | `06a85aea2a3bdb341ef96faf25c7d60b44bdd4c39ac35ca36d9cb9bdedd413ab` |
| Gate pass | 0 | 8 | 45 | 41 | `2b16968258303fd29b7f48480e7fdc22318467365e3acf95edd301dbac10ca35` |

## Recorded jobs and dependencies

| Lane | Last recorded state and next check |
|---|---|
| D.3a dispatched | P9 signed and published at `76f7d605`. Production run ID `d3a-prod-20261128-a`, launch pin `421559da246170f3dcc53a815f5151b58821d6fb`. The last posted Compute report precedes dispatch. Compute card `20261129-18` checks the ledger, launch tree, signed note and Ada lease before starting. Check for the launch receipt and its job/chunk IDs next round. |
| G.5 running elsewhere | Under `c3_t1_labels_20261128`, the IMDb node is sealed. `mlab_ogbn_arxiv/campaigns-wave1/attempt-1` last reported running on TASL-2, tmux `g5-w1-mlab-ogbn-arxiv-20261129-b`, runner PID `2430689`, TASL-7 proposer PID `3096456`. Compute checks the attempt result before wave-1 audits. Addenda wait on the signed sequence and leases. |
| P.4 phase 1 complete | All four arms sealed. The official fix-2 check is published at `93591d0c`. Last Kev-4B job `20261129T094524Z-3297221-e59853` exited 0. Phase 2 and A5 SFT await stage approval and authorization. |
| Gate and D.3b/c pending | The gate awaits G.5, T1 train/dev release, reviewed bindings and proof checks, arms freeze and explicit test release. D.3b needs frozen arms and its own authorization. D.3c additionally needs G.5 and its own approved design and authorization. |
| HTCondor idle at last read | Probe `760161.0` was removed. The 15:55 UTC Compute snapshot reported zero project jobs and zero GPU slots. Next pool read at or after 18:55 UTC under `compute/20261128-21`. |
| Paper C development | E-INT census `development-20261129-c` completed 12/12. `compute/20261129-19` waits for the D.3a launch and a separately verified empty Ada card. The near-cap census requires a separate author approval. CPU-only E-SYN development was dispatched as `local/20261129-17`. The fetched reports give no new job ID for either development card. |

[D.3a launch card](https://github.com/dowlingwong/Agent_paper_B/blob/ca2bb42e49ac2b1131f69115349c86598801adb4/tasks/compute/20261129-18-d3a-launch.md) · [Compute G.5 and pool receipt](https://github.com/dowlingwong/Agent_paper_B/blob/248f07c228f56b3b4728d1f8d8347e7c3a4d829e/reports/20261129-28-g5-imdb-wave2-next-node.md) · [Local E-INT handoff](https://github.com/dowlingwong/Agent_paper_B/blob/8878e42ad434e29f2bd26f509ec08865cbeb4300/reports/20261129-16-eint-design-check.md)

| Input | SHA-256 |
|---|---|
| Published PLAN | `f6fcdeab5d14e223ea8839bdd179e2537606461d5080968586aafb4b2d19550d` |
| Next-phase runbook | `a67fdeabb2f8a71cbbd60882855dca79b36e767766e6a89b19d171266fcb4560` |
| Frozen D.3 revision 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Published D.3a P9 authorization | `80e65daff42d865d93b0d8f4ae0d676a403714a31ef5812d7ba349240cb1220a` |
| Published G.5 main note | `4000c1dbe0ff4930dde80ef1c5e822dc37be5b8dc9692a8784560b40203b4f59` |
| Writer task card | `68783565a9f2e6db0f19147b0840d7f895a0886bb777f4dce894cb3179c7357f` |
| Reviewed claim sheet | `ad0d37e1a5abb56e616f905a1ac3ae309547bca820480047384b38378290a55e` |

**Decided alone.** I fetched and prepared this report in temporary Git metadata after the assigned linked worktree could not write shared `FETCH_HEAD`. I verified the fourteen existing snapshot edits against research main and the claim-sheet edit against its accepted tip. I preserved all fifteen edits and used a scratch export for the builds. Writer submitted zero jobs and opened zero sealed partitions. The next Writer round checks for a new card, a published evidence release or a coordinator update to the manuscript pin.
