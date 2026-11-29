# Writer delivery — audit motivation and checkpoint coverage

- **Task** `writer/20261129-01` is complete. The independent review accepted both final tips. The coordinator owns publication.
- **Research base** `5169a72c3cbf18f609abb28aadc71bed01a6cccc`. **Manuscript base** `c2a7de3456a88605ae3ac6284b33dbe3498c8ae5`.
- **Task branch in both repositories** `writer-20261129-01-audit-motivation-yw`. Manuscript tip `b5f4e1898a84876f969b3d3070913f2a2f025806`. Research claim-sheet tip `83ac45100a7d3932f90e66cf12490d7c9dee2622`. [Manuscript](https://github.com/dowlingwong/paper_B_manuscript/tree/b5f4e1898a84876f969b3d3070913f2a2f025806) · [Claim-to-table sheet](https://github.com/dowlingwong/Agent_paper_B/blob/83ac45100a7d3932f90e66cf12490d7c9dee2622/docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md)
- **Review** Independent draft review initially accepted with a minor schema correction. The correction distinguishes each campaign's null `y_raw_w` value from the aggregate `missing_w` count. Re-check **ACCEPTED** both exact tips with no open findings.
- **Next** The coordinator checks and publishes the manuscript and sheet, then advances the research submodule pin. Writer's next results revision depends on the relevant signed releases and a card for the runbook §3.4 update.

## Question, method, measurement and claim

Which control decisions help a search campaign finish with a better configuration at the same budget? In the published sweep-1 replay, 3,274 of 4,999 proposals repeated a configuration that had already been evaluated. That count measures repetition in the logged sweep. D.3 pairs fresh campaigns on the same starts and instances, caps them at 20 charged worker runs and 80 manager calls, and audits each final configuration against its start on ten fresh seeds. A0R − A0 measures what skipping duplicates and detectable no-ops adds. A2 − A0R measures the additional noise-aware rule, and A3 − A2 and A5 − A2 measure what their forecasts add. The paired effects, intervals and declared Holm decisions determine which gains the paper can attribute to each change. Those fields await released D.3 results. [Sweep-1 replay counts](https://github.com/dowlingwong/Agent_paper_B/blob/5169a72c/docs/r1/reports/b2_audit_20261119/counts.json) · [Frozen D.3 revision 6](https://github.com/dowlingwong/Agent_paper_B/blob/5169a72c/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261128_R6.md)

The introduction cites Hu and Tang's study of selection-score inflation to motivate the independent audit and Ding et al.'s study of harness-search overfitting and test-time compute to motivate the matched caps. The results text identifies the final incumbent at each campaign's actual end as the primary outcome. The appendix table shows how to report the secondary `Y(w)` means and coverage at 5, 10, 15 and 20 charged runs by arm and node. The mean at each checkpoint uses campaigns that reached it. The claim-to-table sheet maps each claim to its intended display and audit and budget controls. [Hu and Tang](https://arxiv.org/abs/2610.09239) · [Ding et al.](https://arxiv.org/abs/2610.22466) · [Task card](https://github.com/dowlingwong/Agent_paper_B/blob/87692d3f/tasks/writer/20261129-01-audit-motivation-yw.md)

## Build and source checks

Both README commands ran from the exact manuscript tip with `SOURCE_DATE_EPOCH` set to its commit timestamp. Ghostscript counted pages and rendered the changed sections and checkpoint table. References start on page 8 in each draft. Each final log has nine existing overfull boxes and zero undefined references, undefined citations or duplicate label warnings. The final-paper guard stops at the unset gate outcome with exit 12. `git diff --check` passes for both task commits. All 30 claim-sheet labels resolved in the LaTeX sources, and the checkpoint table carries 252 pending mean/count pairs across nine arms, seven nodes and four checkpoints.

| Draft preview | latexmk exit | Last main-text page | Total pages | Checkpoint table page | PDF SHA-256 |
|---|---:|---:|---:|---:|---|
| Gate non-pass | 0 | 8 | 46 | 42 | `5a1813577be6403718206437c667a1b867af7f07fc9c0cca5f6edd44c53bf88f` |
| Gate pass | 0 | 8 | 45 | 41 | `da570d2e2b67410fcd6a7cf1cc221d2c65359fc27103c1b11f6c18b3591d5776` |

| Source | SHA-256 |
|---|---|
| PLAN at the research base | `bb8dbfd6600ce1ed7966671006a938ab954b654b85592733bf5b84fffcd95cf6` |
| Frozen D.3 revision 6 | `a3026628b0fce2a05e862323d3572d4b08f008a234b5196dee75013069e02227` |
| Next-phase runbook | `c305400eb4b970b9589e60ad543171f08a55d7658a16663ff0719e2b7e31216c` |
| Task card | `68783565a9f2e6db0f19147b0840d7f895a0886bb777f4dce894cb3179c7357f` |
| Updated claim-to-table sheet | `ad0d37e1a5abb56e616f905a1ac3ae309547bca820480047384b38378290a55e` |

Placeholders cover the C1 estimates, gate verdict and bounds, D.3 effects and intervals, checkpoint means and counts, compute and mechanism counts, and realized T1 scope. The final declaration citation and hash depend on the applicable launch record. An A6 checkpoint row depends on the signed D.3b note declaring entry. The optional HPO reference checkpoint results depend on completion, review and release.

**Decided alone.** I put the checkpoint table in the appendix to preserve the eight-page main text. I used a standalone manuscript checkout inside the assigned worktree and temporary Git metadata for research fetch and branch writes after the linked worktree's shared `FETCH_HEAD` denied writes. The pre-migration manuscript files were preserved. Job submissions and sealed-data reads were both zero.

## Queue and next check

At queue `1a24e41cbd3e145e63fa0dd7e30f4334d4408aa0` and published research `137105071d8c8419cdd03f9ed78406a838d7ac8f`, Writer is idle after this delivery. Earlier task tips are on published research main, including the restructure and its `writer/20261126-02` changes. The results update waits for dispatch and released evidence.

| Lane | Latest recorded state and next dependency |
|---|---|
| G.5 main | Running elsewhere under `c3_t1_labels_20261128` on the TASL pair. CIFAR-10 audit wave 2, chunk 0, attempt 1 last reported 542/990 rows at 00:53 UTC. TASL-2 tmux `g5-a2-mlab-cifar10-20261128`, PIDs `1876261` / `1876273` / `1876647`. Compute checks that attempt before wave checks and sealing from `2178bc6e`. |
| G.5 addenda | Await the TASL-2 CPU leases and TASL-7 server lease. Four published launch bases are Titanic `88edb84f`, MetaMaze `4ee43037`, ETTh1 `e9441f03` and Forest Cover `f96069d0`. Latest reports give no addendum attempt IDs. |
| P.4 phase 1 | The label-free preflight `p4-labelfree-20261129-a` passed and is published at `13710507`. The previous `trackp-p4-p1-20261122-a` attempts are sealed. Next are `local/20261129-08` re-pin and note amendment, then `compute/20261129-08` signing and relaunch after coordinator publication. |
| D.3a | Rev 6 desk records use engineering ID `d3a-eng-rev6-20261129-a`. The signed Ada routing decision sends `compute/20261129-06` through Ada setup, P7 and reviewed engineering records, followed by rev 7 signature, freeze, step (8) and P9. The production ID remains reserved until P9. |
| D.3 pool, b and c | Prior HTCondor job `760158.0` left the queue. Compute's latest pool check reported no startable approved slot and no replacement ID. D.3b awaits frozen arms and its own authorization. D.3c also depends on G.5 and its own declaration and authorization. |
| Gate | Blocked on G.5, T1 train/dev release, reviewed consumer and preregistration bindings, proof checks, arms freeze and explicit test release. |
| Paper C E-INT | `compute/20261129-04` awaits an authorized readable Ada data copy. The staging card records no job ID. |

[Refreshed queue](https://github.com/dowlingwong/Agent_paper_B/blob/1a24e41c/STATE.md) · [Latest Compute round](https://github.com/dowlingwong/Agent_paper_B/blob/6d8b3445/reports/20261129-06-round-status.md) · [Signed Ada routing](https://github.com/dowlingwong/Agent_paper_B/blob/5169a72c/docs/r1/PLAN.md#29-november-2026-b--d3a-on-ada-through-revision-7-author)
