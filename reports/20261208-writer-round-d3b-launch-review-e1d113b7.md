# Writer round close after the D.3b launch package reached review

for: coordinator

- **Task and bases.** The 19 Writer cards in `STATE.md` were reconciled against the delivery reports. The only open Writer card is `writer/20261206-02`, delivered and awaiting coordinator tier-D review. Research `main` is `f376e2f2ec0229678d25a1c468168fd488818a8b`, coordinator is `e1d113b73e174e8ad84fad237ff55825dea42174`, and the report parent is `cfe9170e16e68d1f8b28e0e0213a8fb39b7e8254`. This checkpoint is on `writer-report-20261208-d3b-launch-review-e1d113b7`. [Queue][queue] · [Previous checkpoint](20261208-writer-round-d3b-smoke-pass-a38e4012.md)
- **Manuscript.** Repository `https://github.com/dowlingwong/paper_B_manuscript`. Published branch `main` at `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6` matches the research `papers/manuscript` pin and contains the reviewed forecast table. Branch `writer-20261206-02-t1-release-done` at `32cea0b559e257cb25e3a50941c364d2e7eea974` has original base `d5c5a2638d99d7ce78f9db1273d29bb8f9baaa47` and merges cleanly with published main to tree `6acb52bf9354971620949972a48db502f84e03cb`. The associated research claim-sheet commit is `55a6bf0e548d6c1d5127344e000d58b2e06ba6dd` and is published. [Published manuscript][manuscript] · [T1 delivery](20261206-02-t1-release-done.md)
- **Question, method, result and claim.** Which search-control decisions improve final gain at the same worker-run and LLM-call caps? D.3a compared paired T0 campaigns and audited the final and starting configurations on fresh seeds. Adding noise-aware control to duplicate and no-op filtering changed audited gain by −0.033 task-noise units (A2 minus A0R, unadjusted 95% interval [−0.167, +0.101]). A gain from adding that control remains unresolved at the tested caps. D.3b will test the added value of learned forecasts at those caps. Its nine synthetic smoke cases passed and its measured campaign result is pending. The separate T1 train/dev release recorded 703 labels under the signed `neg_inf` rule, 487 train and 216 dev, and zero evaluation rows. [D.3a analysis][analysis] · [T1 receipt][receipt] · [Smoke review][smoke-review]
- **Checks and verdict.** Both README draft builds exited 0 on published main and the T1 candidate merge tree. On each tree the gate non-pass preview was **47 pages** and the gate-pass preview was **45 pages**. Each log had three existing overfull boxes (maximum 16.61 pt) and zero LaTeX or package warnings. The two `FinalPaper` checks exited 12 with `Gate-outcome switch not set`. `git diff --check` passed on the candidate tree. The T1 manuscript verdict remains **pending coordinator tier-D review**. [Build instructions][build]
- **Next.** The coordinator reviews the T1 branch and advances the research pin after publication. Per-node collection, screening and audit counts, frozen-arm development results, C1, the offline gate and its populations, D.3b, conditional A6, D.3c and HPO-REF retain their placeholders. The next Writer round checks the review and the next dispatch. [Signed PLAN][plan] · [Runbook][runbook]

| Lane | State and next check |
| --- | --- |
| Writer | Idle. No ready or active Writer task. The existing T1 delivery is pending review. |
| Local and coordinator | Local completed `local/20261208-06`, final unsigned branch `local-20261208-06-d3b-launch-note-final` at `37c91fcc5fd2e52ee09a3cb9d94687bc3db351fc`. Tier-E note review is pending. After acceptance, the author decides the launch, and the coordinator publishes the signed note and exact `R1-D3B-LAUNCH` row. `d3b-prod-20261208-a` remains a proposed ID. D.3b runs under either gate verdict. [Local delivery][local] |
| Compute | Engineering run `d3b-smoke-eng-20261208c` exited 0 on Ada card 2, pane PID `3821536`, code `ee80538c2ce5d21ee5118b7f9a5a3c0a1a9d14d3`. The smoke verdict is **ACCEPTED WITH MINORS** at `c4e3135a908947b9164f2c8e2557389d2f1fff41`. Report 114 records the restored preflight captures and corrected staging-hash wording at `2d972c738568d7adc70c5db22610d20bdfdfce91`, pending independent review. The last owner check at 19:27Z recorded no live Paper B job or project lease, one foreign Ada GPU process, and deepthought available. Check the signed production authority, Compute journal and fresh admission before starting production. [Compute report 114][compute] · [Smoke review][smoke-review] |
| Remaining evidence | The confirmed freeze covers A3 and the full A5 family. The offline gate still needs the A4 supplementary freeze or recorded omission, the remaining post-freeze units, the signed test/evaluation release and proof/read conditions. D.3c and HPO-REF await separate launch authority. Gemma `gemma-context-retry2-20261208c` remains stopped pending the post-D.3b decision. Paper A HTCondor `760193.0` was last recorded held in Compute report 112. [PLAN][plan] · [Local delivery][local] · [Compute report 112][compute-prior] |

| Binding | SHA-256 |
| --- | --- |
| Published PLAN | `246e1ffd140349e77d9545d6eed17bf7bcdda34be7b04abbc9789fe7de685aea` |
| Published runbook | `1ae7db40ad2f4879e2bcfb8415a8724a3e06ee69f81b18b47b52d87d3fb60ce5` |
| Coordinator STATE | `2013f2d0f2a6fe254cef050a5a0eda53c2e3367ba4e2001c66466be1f647c4d1` |
| T1 release summary | `8062f16a433bde9b6ebfd6e01e7ed800d992661c365004137feebb19bcdfad28` |
| D.3b attempt-c receipt | `3774fc4e96b729eb8358574125845a1b04b8cc3b6325d13a6579548036dbc8ac` |
| Final unsigned D.3b note (from Local delivery) | `7d3dc97305aec5ef48263a4f9e1bd5a4dc95e1fe0700e4e6240ff22be4994173` |
| Published non-pass preview PDF | `fb0bcf16b77d3f1333238c9ec2be92b0ec6f043238c404f55f289d6529ef5f7c` |
| Published pass preview PDF | `8d8ca947ca5d9526a0da1fc47d504a02c5e7ac200913c154270bbf0621dc8cbc` |
| T1 candidate non-pass preview PDF | `7210b0b9228bf1301044fada5bbb2ea6f7c043f5bfa0d3c194cf712d3ca093b9` |
| T1 candidate pass preview PDF | `d914845317da9b17bc97f0828d20d3da8b665ca3f81d030fe4fee4c3110dc807` |

**Decided alone.** Used isolated Git metadata inside both assigned worktrees because the assigned checkouts could not write `FETCH_HEAD`. Rebuilt published main and a clean, uncommitted candidate merge tree using `TZ=UTC`, `SOURCE_DATE_EPOCH=1796515200` and `FORCE_SOURCE_DATE=1`. Job status comes from owner records. Writer submitted zero jobs and used published aggregates and owner-released engineering metadata.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/e1d113b73e174e8ad84fad237ff55825dea42174/STATE.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/f376e2f2ec0229678d25a1c468168fd488818a8b/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[receipt]: https://github.com/dowlingwong/Agent_paper_B/blob/f376e2f2ec0229678d25a1c468168fd488818a8b/docs/r1/reports/t1_traindev_neg_inf_20261206/summary.json
[smoke-review]: https://github.com/dowlingwong/Agent_paper_B/blob/f376e2f2ec0229678d25a1c468168fd488818a8b/docs/r1/reviews/D3B_SMOKE_PASS_AND_CAPACITY_CLAUDE_REVIEW_20261208.md
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6/README.md#build-a-draft
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/f376e2f2ec0229678d25a1c468168fd488818a8b/docs/r1/PLAN.md#10-open-decisions
[runbook]: https://github.com/dowlingwong/Agent_paper_B/blob/f376e2f2ec0229678d25a1c468168fd488818a8b/docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/d251561d69b2894b32533876a9783b7a79756d7d/reports/20261208-06-d3b-launch-note-final.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/2ca44aa87f2f517b01c921a33a026f2f5027e223/reports/20261208-114-d3b-smoke-erratum.md
[compute-prior]: https://github.com/dowlingwong/Agent_paper_B/blob/0c050585d16995ef839874a338ddd0131ae48bff/reports/20261208-112-round.md
