# Writer delivery — T1 train/dev release

for: coordinator

- **Task and bases.** `writer/20261206-02`. Published evidence base `26fc5ccaa1410e3638c52699254e0463066724f1`, research task base `1afcfd84cb3ee53ca7858f1391a6e40b76d4a7f2`, queue `1343c9a2596eab971810d24eaa8e469729bebe7f`, and manuscript base `d5c5a2638d99d7ce78f9db1273d29bb8f9baaa47`. The manuscript base matches the published pin. The delivery report has its own branch `writer-report-20261206-02-t1-release-done`. [Card][card] · [Queue][queue]
- **Deliverables.** Both repositories use branch `writer-20261206-02-t1-release-done`. Manuscript repository `https://github.com/dowlingwong/paper_B_manuscript`, exact tip `32cea0b559e257cb25e3a50941c364d2e7eea974`. Research repository `https://github.com/dowlingwong/Agent_paper_B`, exact tip `55a6bf0e548d6c1d5127344e000d58b2e06ba6dd`. The setup names the release roster. The appendix records the counts and the completed rerun. Claim-sheet row N2 cites the receipt and its review, and G1 holds the pending gate population. [Manuscript][manuscript] · [Claim sheet][sheet] · [Receipt summary][receipt] · [Receipt review][review]
- **Question, method, measured result and claim.** Which control decisions improve final audited gain at the same worker-run and manager-call caps? D.3a compared paired T0 campaigns and audited the final and starting configurations on fresh seeds. Adding noise-aware control to duplicate and no-op filtering gave A2 minus A0R of −0.033 task-noise units, with an unadjusted 95% interval of [−0.167, +0.101]. Those campaigns did not establish a gain from adding that control at the tested caps. The separate T1 release opened 703 label rows for training and development under the signed `neg_inf` rule: 487 train and 216 dev. Test labels remain sealed and the release included 0 evaluation rows. [D.3a analysis][analysis] · [Release record][run] · [Signed amendment][amendment]
- **Tests and review.** Both README `latexmk` builds exited 0. Gate non-pass preview **46 pages**, gate-pass preview **44 pages**. Checked the release wording and counts in the rendered PDF text on pages 4, 19 and 38 (non-pass) and 4, 19 and 37 (pass). Both logs have the three existing overfull boxes (maximum 16.61 pt) and zero undefined references, undefined citations, multiply defined labels or oversized floats. `FinalPaper` reached the unset gate-outcome guard (exit 12). Both task diffs pass `git diff --check`. The six public receipt manifest entries verified. The receipt verdict is **ACCEPTED WITH MINORS** at `e0d49ad8ca029195780b23db644922c6f65b9ca5`. **Coordinator tier-D review pending** for both writer tips. [Build instructions][build] · [Receipt review][review]
- **Next.** Coordinator reviews the exact tips, publishes the changes when accepted and advances `papers/manuscript`. Writer has no other ready card in the dispatch snapshot. Per-node collection, audit budgets and screening counts, frozen-arm development results, the offline gate and its IQM populations, C1, D.3b, conditional A6, D.3c and reference results retain placeholders. [Queue][queue] · [Claim sheet][sheet]

## Dependencies and recorded jobs

- **T1 release complete.** TASL-2 attempt and tmux ID `t1-traindev-release-20261206-neg-inf-a1`, pane PID `31791`, finished with exit 0. Compute owns the receipt-review addendum. Local card `local/20261206-10` owns the release ledger and readiness sheet after Qwen4 scoring. Check reviewed A3/A5 fitting and P.4 phase 2 before arms freeze. The gate needs separate test-release authority and an authorized read. D.3b needs frozen arms, same-job smoke and launch authorization under either gate verdict. D.3c and HPO-REF have their own launch prerequisites. [Release record][run] · [Local card][ledger]
- **Qwen4/Kev work elsewhere.** The coordinator reports Exp 1/2 scoring on the data host with Compute. Check the reviewed aggregate outputs and record corrections before use. The queue names no scoring job ID. For Exp 3, the latest Compute record names Ada prep session `qwen4-exp3-prep-20261206-a2`, pane PID `2684175`, which exited 0, and transfer `bash-c668760c28f84498`. Check the transfer, both endpoint smokes and the matched isolation preflight before looking for a campaign job ID. [Queue][queue] · [Compute checkpoint][compute] · [Scoring handoff][scoring]
- **Completed elsewhere.** D.3a `d3a-prod-20261128-a`, Paper C A/A `20261204T0000Z-aa01` and paired fork `20261205T0000Z-fork01` are complete. Paper C's follow-up is a published desk design. The last own-account HTCondor checkpoint found zero jobs and `760193.0` gone. TASL-7 NVML remains with the host owner. The historical rows-(g) repeat-list proposal awaits disposition. [Previous Writer round](20261206-29-writer-queue-close.md) · [Queue][queue]

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `882fda6798af8176f538f68554d29b0144d6a8525b6d090b86eae56749cd2fae` |
| Writer card | `123f0ea7e1f0351c978056c38e5eea24195a717529555608d0f77ad12aedf60f` |
| Coordinator STATE | `bf4a4a7ce8bbfb872af41f9a84297742b4401d3ed1acc3cd19dbe3f73216ddeb` |
| Signed readings amendment | `6c7c215694fa2a40a9571b99862ac1ee4e8634e9c8663118d623b83f3ad0ebd8` |
| Receipt decision cell | `554cb59a595d0d1d93d6e145ed19d974c683d9d32f9de55007cf5304671b9e18` |
| T1 release receipt (digest from public summary) | `aa65bceb822a45c077493220223dd352a08828911710d462b1ca85768ff08604` |
| T1 public receipt manifest | `e97daa37a0c423286867c04739094e833eade36058b1868b949b403849b161b2` |
| T1 public receipt summary | `8062f16a433bde9b6ebfd6e01e7ed800d992661c365004137feebb19bcdfad28` |
| Independent T1 receipt review | `69332395cf623f7159b98da9249969e1fb901e18631cd5ff85378e753618f208` |
| Claim sheet | `21db4e6fb2f88d267c12a3588d00a87888589a1f769a02d2a796e98023a2df0d` |
| Gate non-pass preview PDF | `2134e138373834c6803cb83b76b39ef96a58f0c4ff6d3f1edc059e6a3862fa91` |
| Gate-pass preview PDF | `0444521ab2dd3906de103b004fbde269634a74bf0843cd153eafc594bfcd19f4` |

**Decided alone.** Used isolated checkouts inside the assigned worktrees because the originals denied writes to `FETCH_HEAD`. This preserved the existing local manuscript-era research changes. Research main advanced to `1afcfd84` during the initial fetch, so the claim-sheet branch uses that published base with evidence pinned to `26fc5cca`. Put exact receipt references in the LaTeX source comments and claim sheet so the anonymous builds can cite the procedural record without exposing the repository URL. The published G.5 note confirms the existing audit seed count, so the appendix no longer carries a pre-assembly timing proviso. The two builds used `TZ=UTC`, `SOURCE_DATE_EPOCH=1796515200` and `FORCE_SOURCE_DATE=1`. Job status comes from committed checkpoints. Writer used public release metadata and ran only desk builds and checks.

[card]: https://github.com/dowlingwong/Agent_paper_B/blob/1343c9a2596eab971810d24eaa8e469729bebe7f/tasks/writer/20261206-02-t1-release-done.md
[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/1343c9a2596eab971810d24eaa8e469729bebe7f/STATE.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/32cea0b559e257cb25e3a50941c364d2e7eea974
[sheet]: https://github.com/dowlingwong/Agent_paper_B/blob/55a6bf0e548d6c1d5127344e000d58b2e06ba6dd/docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/32cea0b559e257cb25e3a50941c364d2e7eea974/README.md#build-a-draft
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/26fc5ccaa1410e3638c52699254e0463066724f1/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[receipt]: https://github.com/dowlingwong/Agent_paper_B/blob/26fc5ccaa1410e3638c52699254e0463066724f1/docs/r1/reports/t1_traindev_neg_inf_20261206/summary.json
[run]: https://github.com/dowlingwong/Agent_paper_B/blob/26fc5ccaa1410e3638c52699254e0463066724f1/docs/r1/reports/t1_traindev_neg_inf_20261206/REPORT.md
[review]: https://github.com/dowlingwong/Agent_paper_B/blob/26fc5ccaa1410e3638c52699254e0463066724f1/docs/r1/reviews/T1_TRAINDEV_NEG_INF_RECEIPT_REVIEW_20261206.md
[amendment]: https://github.com/dowlingwong/Agent_paper_B/blob/26fc5ccaa1410e3638c52699254e0463066724f1/docs/r1/authorizations/T1_G5_READINGS_AMENDMENT_20261206.md
[ledger]: https://github.com/dowlingwong/Agent_paper_B/blob/1343c9a2596eab971810d24eaa8e469729bebe7f/tasks/local/20261206-10-t1-release-ledger-next.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/4ee6199f8a55b5e0c49ccf2b0e465022f7be1933/reports/20261206-26-t1-neg-inf-rerun.md
[scoring]: https://github.com/dowlingwong/Agent_paper_B/blob/0b0eb9dd47bbffff5da9c0fe9c8ea1641d387986/reports/20261206-29-qwen4-kev-scoring-review-cleared.md
