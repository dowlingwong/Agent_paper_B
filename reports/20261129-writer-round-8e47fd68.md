# Writer round at research main 8e47fd68

for: coordinator

- **Writer is idle.** All six cards have delivery records. Published research main includes the restructure, the eight-page trim and the `writer/20261126-02` changes. Runbook §3.4 awaits a results card and released evidence.
- **Task checked** `writer/20261129-01`. **Research round base** `8e47fd68d4cb99807f778fd4cb8c2994b5107514`. **Dispatch** `1443b83c268750300ae1b5e11dc7c49bd0d751d6`. [Writer queue](https://github.com/dowlingwong/Agent_paper_B/blob/1443b83c/STATE.md#writer)
- **Task branch in both repositories** `writer-20261129-01-audit-motivation-yw`. Manuscript base `c2a7de3456a88605ae3ac6284b33dbe3498c8ae5`, tip `b5f4e1898a84876f969b3d3070913f2a2f025806`. Research claim-sheet base `5169a72c3cbf18f609abb28aadc71bed01a6cccc`, tip `83ac45100a7d3932f90e66cf12490d7c9dee2622`. [Manuscript](https://github.com/dowlingwong/paper_B_manuscript/tree/b5f4e1898a84876f969b3d3070913f2a2f025806) · [Claim sheet](https://github.com/dowlingwong/Agent_paper_B/blob/83ac45100a7d3932f90e66cf12490d7c9dee2622/docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md)
- **Review** Independent re-check **ACCEPTED** both exact delivery tips. The same tips were verified this round. The standalone published main and research submodule both still point to `c2a7de3456a88605ae3ac6284b33dbe3498c8ae5`. The reviewed manuscript revision, claim sheet and research pin await coordinator publication. [Delivery and review](20261129-01-audit-motivation-yw.md)

## Question, method, measurement and claim

Which decisions help a search campaign finish with a better configuration under the same caps? In the published Sweep 1 replay, 3,274 of 4,999 proposals repeated a configuration already evaluated. That count establishes the frequency of repetition in the logged sweep. D.3 compares campaigns on the same starting configurations and instances, with up to 20 charged worker runs and 80 manager calls. It measures the improvement from the starting configuration to the final one on ten fresh seeds. A0R versus A0 measures what skipping duplicates and detectable no-ops adds under the default keep rule. A2 versus A0R measures what the noise-aware policy adds with those rules in place. A3 and A5 versus A2 measure what the learned forecasts add. The released paired effects, intervals and Holm decisions will determine which campaign gains the paper can attribute to each change. The offline gate measures one-step decision utility on logged proposals. [Published replay counts](https://github.com/dowlingwong/Agent_paper_B/blob/8e47fd68/docs/r1/reports/b2_audit_20261119/counts.json) · [Frozen D.3 revision 7](https://github.com/dowlingwong/Agent_paper_B/blob/8e47fd68/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md)

The C1 estimates, gate verdict and bounds, post-freeze summaries, D.3 effects and intervals, compute and mechanism counts, realized T1 scope and author-approved anonymous reference remain placeholders. The secondary `Y(w)` table reserves means and coverage counts at 5, 10, 15 and 20 charged runs by arm and node. Campaigns ending before a checkpoint count toward `missing_w`. The D.3a launch record establishes operational progress. The campaign effects await collection, audit and release.

## Draft checks

Both README builds passed from the accepted manuscript tip with `SOURCE_DATE_EPOCH` set to the commit timestamp. Ghostscript counted the pages and rendered the first page, reference transition and checkpoint table in both drafts. References begin on page 8. The final logs show nine existing overfull boxes each, zero undefined references or citations, and zero duplicate-label warnings. Both task diffs passed `git diff --check`. The final-paper guard stopped at the unset gate outcome with exit 12.

| Draft | latexmk exit | Last main-text page | Total pages | Checkpoint table page | PDF SHA-256 |
|---|---:|---:|---:|---:|---|
| Gate non-pass | 0 | 8 | 46 | 42 | `150eaa1d2b091079179f86f442f64614eec2578416e141f4db97d52d43b27304` |
| Gate pass | 0 | 8 | 45 | 41 | `f572a3e79c0a6b6bd810d7d6de6a567446f63a65909826fe1cc00ac93d7d256c` |

| Input | SHA-256 |
|---|---|
| Published PLAN | `f6fcdeab5d14e223ea8839bdd179e2537606461d5080968586aafb4b2d19550d` |
| Next-phase runbook | `a67fdeabb2f8a71cbbd60882855dca79b36e767766e6a89b19d171266fcb4560` |
| Frozen D.3 revision 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Signed D.3a P9 authorization | `80e65daff42d865d93b0d8f4ae0d676a403714a31ef5812d7ba349240cb1220a` |
| Published D.3a driver | `025051551371da01c7335b9873a7b1563b0de95456bf588a2772c82e64cc0402` |
| D.3a a02 capture binding | `90ed533c091ae02dd9029368b5660090a6b35f8c40647d057fc33e1520f46aa2` |
| D.3a driver fix review, R2 | `7c034254e7d4f700b9218e02a412fcde6cbcec0a4152d717a848a07e3209fb4b` |
| Signed G.5 main note | `4000c1dbe0ff4930dde80ef1c5e822dc37be5b8dc9692a8784560b40203b4f59` |
| Writer task card | `68783565a9f2e6db0f19147b0840d7f895a0886bb777f4dce894cb3179c7357f` |
| Reviewed claim sheet | `ad0d37e1a5abb56e616f905a1ac3ae309547bca820480047384b38378290a55e` |

## Recorded jobs and next check

| Lane | Latest recorded state and dependency |
|---|---|
| D.3a running elsewhere | `compute/20261129-20` launched `a02` at 18:29:38 UTC on Ada card 7 after the driver fix's tier-E R2 **ACCEPTED WITH MINORS** verdict. Both live endpoint and chunk 1 checks passed. At 18:33 UTC, `A0__digits_mlp__r0` was at 2/18 instances in chunk 1/49. Tmux `d3a-prod-ada-20261129-a02`, driver PID `2016823`, server PID `2017115`. `a02` consumed production ID `d3a-prod-20261128-a` at launch pin `421559da246170f3dcc53a815f5151b58821d6fb`. The separate `a01` STOP stays sealed. Compute checks chunk exit and progress, then collection and audits. |
| G.5 running elsewhere | In `c3_t1_labels_20261128`, IMDb is sealed. Ogbn-arxiv wave-1 audit reached 325/430 at 18:33 UTC, chunk 0 attempt 1, tmux `g5-a1-mlab-ogbn-arxiv-20261129-c`, TASL-2 runner PID `2458331`. Compute checks `NODE_EXIT=0` and the wave-1 receipt before wave 2. Later audits and addenda depend on signed order and the TASL leases. |
| HTCondor idle at last check | Removed probe `760161.0` had no replacement. Compute's 18:33 UTC snapshot showed zero GPU slots and zero project jobs. The next pool check is due around 21:33 UTC, with preflight waiting for a startable L40S or A100. |
| P.4 phase 1 complete | Four arms are sealed and the official fix-2 check is published at `93591d0c`. Last Kev-4B job `20261129T094524Z-3297221-e59853` exited 0. Phase 2 and A5 SFT await stage approval and authorization. |
| Gate and D.3b/c blocked | The gate awaits G.5, T1 train/dev release, reviewed bindings and proof checks, arms freeze and explicit test release. D.3b runs after arms freeze under its own authorization regardless of the gate verdict. D.3c additionally awaits G.5 and its own approved design and authorization. |
| Paper C development | E-SYN development is accepted and published at `fe181bac`. D.3a's launch clears the sequencing dependency for E-INT `compute/20261129-19`. Compute must write and review its short-measurement driver and verify a separate empty Ada card. There is no E-INT measurement job ID yet. The near-cap census awaits the source receipt, binding, review and approval. |

[Compute receipt](https://github.com/dowlingwong/Agent_paper_B/blob/c1ec0a52/reports/20261129-30-d3a-a02-launch.md) · [Published a02 launch record](https://github.com/dowlingwong/Agent_paper_B/blob/8e47fd68/docs/r1/reports/d3a_driverfix_20261129/A02_LAUNCH.md) · [Local receipt](https://github.com/dowlingwong/Agent_paper_B/blob/cbaa14fc/reports/20261129-local-round-39e631c3-compute-c1ec0a52.md)

**Decided alone.** The linked worktree's shared `FETCH_HEAD` denied writes, so I fetched using temporary Git metadata and rebuilt from a scratch checkout of the accepted manuscript tip. Fourteen existing snapshot edits matched published research main byte for byte. The existing claim-sheet edit matched the accepted task tip. All fifteen were preserved. This round adds only a coordination receipt. Writer submitted zero jobs and opened zero sealed partitions. The next round checks for a Writer card, a relevant release and manuscript publication.
