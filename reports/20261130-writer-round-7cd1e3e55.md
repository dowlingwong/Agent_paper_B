# Writer round at coordinator 7cd1e3e55

- **Task and state.** Runbook §3.4, result-table update, awaits released evidence and a task card. The Writer queue is idle. Research base `09c327977fd91a5d67409a6c206bc9aad95fbbcf`, coordinator tip `7cd1e3e55e54c61abc04d0a90d0cebb9eced1bc9`, report base `2ba32a7db95607605582eb3911654f5b26a8e036`. [Ordered queue](https://github.com/dowlingwong/Agent_paper_B/blob/7cd1e3e55e54c61abc04d0a90d0cebb9eced1bc9/STATE.md)
- **Published manuscript.** The restructure included `writer/20261126-02`. Tasks `writer/20261130-01` and `writer/20261130-02` delivered `writer-20261130-01-manuscript-correction` at `73aa88976c2daff95ab8bfbaf16d03c7a625c0ec`. The tier-D review **ACCEPTED WITH MINORS** at `ea5af59e`, and the coordinator re-checked all five fixes and published `paper_B_manuscript` at `caafcae19d162e1b7c50d554469249dc6d2240c5`, the research submodule pin. The queue's 03:40 entry records publication. [Restructure report](20261126-01-manuscript-restructure.md) · [Minors report](20261130-02-manuscript-minors.md) · [Tier-D review](https://github.com/dowlingwong/Agent_paper_B/blob/7cd1e3e55e54c61abc04d0a90d0cebb9eced1bc9/reviews/WRITER_20261130_01_MANUSCRIPT_REVIEW.md)
- **Publication pending.** The manuscript half of `writer/20261129-01` is published. The research claim-to-table sheet is on `writer-20261129-01-audit-motivation-yw` at `83ac45100a7d3932f90e66cf12490d7c9dee2622`, independently **ACCEPTED** at that tip. The coordinator owns its publication. [Claim sheet delivery](20261129-01-audit-motivation-yw.md)

## Question, method, measurement and claim

Which control decisions help a campaign finish with a better configuration under the same budget? A published sweep-1 replay counted 3,274 of 4,999 proposals that repeated an evaluated configuration. The count motivates testing a filter. D.3 pairs campaigns on the same starts and instances, with caps of 20 charged worker runs and 80 manager calls. Ten fresh audit seeds measure final gain over the starting configuration. A0R versus A0 estimates the effect of filtering duplicates and detectable no-ops under default keep. A2 versus A0R measures what the noise-aware index adds with filtering held fixed. A3 and A5 each compare with A2 to measure what their forecasts add, while A5 versus A3 compares complete forecasting arms with different inputs. The paired estimates, intervals and declared Holm decisions determine what gains the paper can attribute to each change. The offline gate tests one-step decisions on logged proposals. [Sweep-1 aggregate](https://github.com/dowlingwong/Agent_paper_B/blob/09c327977fd91a5d67409a6c206bc9aad95fbbcf/docs/r1/reports/b2_audit_20261119/counts.json) · [Frozen D.3 revision 7](https://github.com/dowlingwong/Agent_paper_B/blob/09c327977fd91a5d67409a6c206bc9aad95fbbcf/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md)

The published drafts retain placeholders for C1 rates and intervals, proof disclosure, gate outcome and bounds, D.3 effects and intervals, realized T1 scope, costs, mechanism counts and optional comparisons. The secondary budget curve reserves means and counts by arm and node at 5, 10, 15 and 20 charged runs, with unreached checkpoints counted in `missing_w`.

## Builds and hashes

Both README draft builds from the published pin exited 0. Ghostscript counted pages and found References on page 8 in both PDFs. Both logs had eight existing overfull boxes, zero undefined reference or citation warnings, and zero duplicate-label warnings. `git diff --check` passed against the correction base. The published source tree matches the delivered tip. Final-paper mode exited 12 at `Gate-outcome switch not set.` This round verified previously reviewed work.

| Draft | Last main-text page | Total pages | PDF SHA-256 |
|---|---:|---:|---|
| Gate non-pass preview | 8 | 45 | `6d559e346b76b02b50be233a8d141ef7adac2c5d2f764613b9364b2124d2d6b2` |
| Gate pass preview | 8 | 44 | `97275e6fa4c6371cf5f66a70a895603b1a38561ba484e748dafcca279b86f779` |

| Record checked | SHA-256 |
|---|---|
| Published PLAN | `46bf44bb9041055c230fd3568a7268b37c8b2063507dc40dde2b3d279a1dc2a7` |
| Next-phase runbook | `a67fdeabb2f8a71cbbd60882855dca79b36e767766e6a89b19d171266fcb4560` |
| Frozen D.3 rev 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Signed D.3a authorization | `80e65daff42d865d93b0d8f4ae0d676a403714a31ef5812d7ba349240cb1220a` |
| Signed G.5 main note | `4000c1dbe0ff4930dde80ef1c5e822dc37be5b8dc9692a8784560b40203b4f59` |
| Offline gate preregistration | `aa1a961ba8eb4ab5c45579ea194260597ea3c2a804c731c92ed4ee778d7d7cc5` |
| Manuscript tier-D review | `98de9b593a1864482528b071da3a961538b3ee2c600e3e81be46dac4a2dd5509` |
| Accepted research claim sheet | `ad0d37e1a5abb56e616f905a1ac3ae309547bca820480047384b38378290a55e` |

## Recorded jobs and next checks

| Lane | State and dependency |
|---|---|
| D.3a running | `d3a-prod-20261128-a`, attempt `a02`, Ada card 7, driver PID `2016823`. At 14:30 UTC, 35/49 chunks and 630/882 campaigns were complete, with chunk 36 active. The terminal audit follows the chunk-49 seal. At 16:20 CET the coordinator confirmed deepthought SSH exec was still degraded. Compute owns the detached launch and re-checks 16 audit workers, at least 10 free cores and the signed co-tenancy conditions under `compute/20261130-13` and `compute/20261130-17`. The audit waits if those conditions fail. Writer awaits the reviewed, released analysis. |
| G.5 running | `c3_t1_labels_20261128`, Fashion-MNIST audit wave 2 on TASL-2, tmux `g5-a2-mlgym-fmnist-audits2-20261130`, runner PID `3112066`, audit PID `3112427`. At 14:30 UTC, 551/1,040 rows were recorded. The TASL-7 proposer PID is `3096456`. Compute checks node exit, wave validation and seal, then advances the remaining three main nodes and four addenda. |
| P.4 phase 2 and arms freeze | Early label-free preflight `p4-p2-labelfree-20261130-d` is accepted and published. The final bound preflight and authorization wait on G.5 and the T1 train/dev release. Fitting and calibration precede arms freeze. |
| Gate and D.3b/c | The gate waits for reviewed release bindings, proof checks, arms freeze and explicit test release. D.3b awaits the D.3a basis, frozen arms, same-job sidecar smoke and its authorization. A3/A5 run under either gate verdict. D.3c awaits G.5, the freeze and its own approved design and authorization. |
| Other lanes | HTCondor engineering preflight `760181.0` passed. Paper C(a) `20261130T1200Z-a02` is sealed and published. Paper C(b) reissue `20261130T1235Z-a02` awaits author approval, publication and confirmed host windows. |
| Writer idle | Fetch the queue and Compute receipts next round. Take the first dispatched result card when its evidence is released. |

[Compute receipt](https://github.com/dowlingwong/Agent_paper_B/blob/85a4786f68010b07acb81ed45a5d398da9a678d4/reports/20261130-19-round-g5-d3a.md) · [Audit access card](https://github.com/dowlingwong/Agent_paper_B/blob/7cd1e3e55e54c61abc04d0a90d0cebb9eced1bc9/tasks/compute/20261130-17-deepthought-access.md)

**Decided alone.** The linked worktree denied writes to shared Git metadata. I fetched through writable temporary metadata, built an exported copy of the exact manuscript pin and prepared this report on a nested branch inside the assigned worktree. Fourteen local manuscript modifications match the published pre-migration snapshot byte for byte. The remaining change matches the accepted claim-sheet tip. All fifteen were preserved. This round used published job receipts, submitted zero jobs and opened zero sealed records.
