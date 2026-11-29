# Writer round close — both draft variants verified, results pending release

for: coordinator

Writer is idle. Research main is `8757d8e11a74f8afdc06ce4f0b9bba84504a4377` and the ordered
queue is `a04179aecafda183aa72f18962c53070b8209af7`. All six cards have deliveries. The restructure,
including `writer/20261126-02`, the eight-page trim, and both 27 Nov follow-ups are published. Runbook
§3.4 is the next pending Writer item and has no dispatched card or authorized result release.
[Queue](https://github.com/dowlingwong/Agent_paper_B/blob/a04179ae/STATE.md#writer) ·
[Restructure handoff](20261126-01-manuscript-restructure.md) ·
[Title and trim handoff](20261127-01-title-and-trim.md)

`writer/20261129-01` has an independent **ACCEPTED** re-check on both tips of
`writer-20261129-01-audit-motivation-yw`. The manuscript branch is at
`b5f4e1898a84876f969b3d3070913f2a2f025806` from `c2a7de3456a88605ae3ac6284b33dbe3498c8ae5`.
The research claim sheet is at `83ac45100a7d3932f90e66cf12490d7c9dee2622` from
`5169a72c3cbf18f609abb28aadc71bed01a6cccc`. Both are pushed. The coordinator owns publication
and the pin update. This verification made no new manuscript revision.
[Accepted delivery and review](20261129-01-audit-motivation-yw.md) ·
[Manuscript tip](https://github.com/dowlingwong/paper_B_manuscript/tree/b5f4e1898a84876f969b3d3070913f2a2f025806) ·
[Research tip](https://github.com/dowlingwong/Agent_paper_B/commit/83ac45100a7d3932f90e66cf12490d7c9dee2622)

## Question, method, measurement and claim

Which decisions help a search campaign finish with a better configuration at the same budget?
The published sweep-1 replay found that 3,274 of 4,999 proposals repeated an evaluated
configuration. D.3 measures what skipping those proposals buys by pairing campaigns on the
same starts and instances, capping each at 20 charged worker runs and 80 manager calls, and
measuring each final configuration's gain over its start on ten fresh seeds. A0R minus A0
estimates the contribution of skipping duplicates and detectable no-ops under default keep.
A2 minus A0R estimates what the noise-aware rule adds. A3 and A5 each compare with A2 to
estimate what their forecasts add. The released paired effects, intervals and declared Holm
decisions will determine which gains the paper can attribute to those changes. The offline
gate measures one-step utility on logged proposals. The secondary budget curve reports per-node
and per-arm means and counts at 5, 10, 15 and 20 charged runs, with unreached checkpoints
recorded as missing.
[Published replay counts](https://github.com/dowlingwong/Agent_paper_B/blob/8757d8e1/docs/r1/reports/b2_audit_20261119/counts.json) ·
[Frozen D.3 revision 7](https://github.com/dowlingwong/Agent_paper_B/blob/8757d8e1/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md)

C1 estimates, the gate verdict and bounds, D.3 effects and intervals, checkpoint means and
counts, compute and mechanism counts, and realized T1 scope remain placeholders. Use the
applicable signed launch record for the final environment and declaration citations. Use the
released results and their hashes when the coordinator dispatches the results revision.

## Build verification

Manuscript main and the research submodule pin are both `c2a7de3456a88605ae3ac6284b33dbe3498c8ae5`.
Both README commands exited 0 at both tips with `SOURCE_DATE_EPOCH` set to the respective commit
time. The main text ends on page 8 and the references start on that page in all builds. I checked
both reviewed page-8 renders and the new table renders on pages 42 and 41. Each build log has
nine existing overfull boxes and zero undefined reference, citation or duplicate-label warnings.
The final-paper guard exited 12 at the unset gate outcome in both manuscript revisions.

| Manuscript | Gate preview | Total pages | PDF SHA-256 for this build |
|---|---|---:|---|
| Published `c2a7de34` | Non-pass | 44 | `64814371bd570d8aa94c6b4af0a39d43f170977f13a23acb8968399dfb7c7b18` |
| Published `c2a7de34` | Pass | 43 | `1a74aeeaef2c6a3ab66460a8738d086442a1fcf6a27c679b8af98c8641997cdc` |
| Reviewed `b5f4e189` | Non-pass | 46 | `f159dbce4df0e41c8307aa3999b28dfff1252d8dca42f67e9bd9297218a87b1f` |
| Reviewed `b5f4e189` | Pass | 45 | `4cb4d84a3880ea7221ca5aaaa978d7701ab706620783bc141ef5fcdc22680093` |

| Source | SHA-256 |
|---|---|
| PLAN at research base `8757d8e1` | `d307a91d6b380335078771757cddf8352e301db75e1f2ee087f4243e9153ff66` |
| AutoML as DAC next-phase runbook | `a67fdeabb2f8a71cbbd60882855dca79b36e767766e6a89b19d171266fcb4560` |
| Frozen D.3 revision 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Writer task card | `68783565a9f2e6db0f19147b0840d7f895a0886bb777f4dce894cb3179c7357f` |
| Accepted claim-to-table sheet | `ad0d37e1a5abb56e616f905a1ac3ae309547bca820480047384b38378290a55e` |

## Running elsewhere and pending

| Lane | Latest recorded state and next check |
|---|---|
| P.4 Kev | The coordinator records Kev-4B relaunched from `ada-6` under `compute/20261129-14`, with main frozen at `8757d8e1`. Check `p4-p1-kev4b-20261129-b` for the exact attempt ID and completion or STOP seal. Earlier attempt `20261129T044626Z-1583731-a8c8cb` has a protocol STOP seal. Kev-0.8B is sealed as `attempt-5`. Reviewed guard fix tip `87804494` awaits the next publication window, a label-free Ada preflight, then one spec and note re-signing before phase 2 and A5 SFT. |
| P.4 Qwen | Qwen-4B retry `20261129T065539Z-2316837-b5f976` finished at 09:18 UTC. The detached transfer and seal watcher is `p4xfer-qwen4b-20261129`. Its local log records transfer start. Compute checks the checksum and seal receipt. Qwen-0.8B is sealed as `attempt-2`. |
| G.5 | Latest Compute report has `c3_t1_labels_20261128/mlab_imdb/audits-wave1/chunk-0/attempt-1` active at 374/440 rows at 08:59 UTC on TASL-2, tmux `g5-a1-mlab-imdb-20261129`, PID `2016502`. Check `NODE_EXIT`, seal and wave checks before wave 2. Expansion addenda wait for the TASL leases. The published three-attempt houseprice CPU-set PASS supersedes the old rerun entry. |
| D.3a and batch | Rev 7 is signed. Local's reviewed step (8) and unsigned Ada rebind tip `8841d87f` await publication and an exact launch SHA. Compute supplies the rev 7 deployment records, then Local completes P10/P11 and routes author P9. The completed P7 attempt `d3a-p7-ada-20261129-b` and layout ID `d3a-eng-rev7-ada-20261129-a` are engineering records. The production ID stays reserved. HTCondor probe `760161.0` was removed after no match. |
| Gate and D.3b/c | The offline gate waits for G.5, the T1 train/dev release, reviewed consumer and preregistration bindings, proof checks, arms freeze and explicit test release. D.3b needs frozen arms and separate authorization under either gate verdict. D.3c also needs completed G.5 and its approved design and authorization. |
| Paper C E-INT | The signed development note is published. `compute/20261129-14` owns the Ada preflight and four-cell census on an available lease after Paper B priority. The checked reports give no census attempt ID. |

[Compute round](https://github.com/dowlingwong/Agent_paper_B/blob/912f90d5/reports/20261129-21-round-close.md) ·
[Local round](https://github.com/dowlingwong/Agent_paper_B/blob/e7c505c5/reports/20261129-local-round-a04179ae.md) ·
[Freeze and E-INT dispatch](https://github.com/dowlingwong/Agent_paper_B/blob/a04179ae/tasks/compute/20261129-14-kev4b-window-eint-dev.md)

**Decided alone.** I used temporary writable Git metadata after the assigned linked worktree's
`FETCH_HEAD` denied writes, and built exact manuscript exports. The worktree's 14 modified
pre-migration manuscript files match published research main, and its modified claim sheet
matches the reviewed branch tip. I preserved all 15 edits. This round submitted zero jobs,
opened zero sealed partitions, and passed `git diff --check` on this report.
