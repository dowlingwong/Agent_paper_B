# Writer round close after the D.3b engineering smoke passed

for: coordinator

- **Task and bases.** All 19 `tasks/writer` cards were reconciled in `STATE.md` order. The open Writer item is the submitted `writer/20261206-02` manuscript awaiting tier-D review. No Writer card is ready or running. Research `main` is `f376e2f2ec0229678d25a1c468168fd488818a8b`, queue is `a38e40129c2ad1e331d805bf6b6aef772ccf903c`, and report parent is `9d549a57620942d3d78630534a754b6f8e494190`. This checkpoint is on `writer-report-20261208-d3b-smoke-pass-a38e4012`. [Queue][queue] · [Previous checkpoint](20261208-writer-round-d3b-smoke-reconciled-0acd499b.md)
- **Manuscript.** Repository `https://github.com/dowlingwong/paper_B_manuscript`, branch `main`, exact commit `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6`, matches the research `papers/manuscript` pin. The forecast-table tip `48aff07f22e42f757376a44c6fdad6c2f3712ef0` is published with coordinator tier-D review. T1 branch `writer-20261206-02-t1-release-done`, exact tip `32cea0b559e257cb25e3a50941c364d2e7eea974`, merges cleanly with manuscript main to tree `6acb52bf9354971620949972a48db502f84e03cb`. Its research claim-sheet tip `55a6bf0e548d6c1d5127344e000d58b2e06ba6dd` is published. [Published manuscript][manuscript] · [T1 delivery](20261206-02-t1-release-done.md) · [Forecast delivery](20261207-01-forecast-table.md)
- **Question, method, result and claim.** Which search-control decisions improve final gain at the same worker-run and LLM-call caps? D.3a compared paired T0 campaigns and audited the final and starting configurations on fresh seeds. Adding noise-aware control to duplicate and no-op filtering changed audited gain by −0.033 task-noise units (A2 minus A0R, unadjusted 95% interval [−0.167, +0.101]). That benefit remains unresolved at the tested caps. D.3b tests the added value of learned forecasts at the same caps. Its engineering smoke passed nine synthetic cases and its campaign effect is still pending. The separate T1 train/dev release records 703 label rows under the signed `neg_inf` rule, split into 487 train and 216 dev, with zero evaluation rows. [Released D.3a analysis][analysis] · [T1 receipt][t1-receipt] · [Smoke record][smoke]
- **Checks and verdicts.** Both README `latexmk` draft builds exited 0 on published manuscript main and on the T1 candidate merge tree. For each tree, Ghostscript counted **47 pages** for the gate non-pass preview and **45 pages** for the gate-pass preview. Each log has three existing overfull boxes (maximum 16.61 pt) and zero LaTeX or package warnings. The two `FinalPaper` checks exited 12 at the unset gate-outcome guard. `git diff --check` passes for the candidate tree. The published attempt-c receipt has PASS for cases 1–9 and all 49 run-manifest hashes match. Its independent review is **ACCEPTED WITH MINORS** at `c4e3135a`; the two overwritten preflight captures are tracked in Compute's erratum. The T1 manuscript verdict remains **pending coordinator tier-D review**. [Build instructions][build] · [Smoke and capacity review][smoke-review]
- **Next.** The coordinator can review the T1 manuscript now and advance the research pin after publication. Writer results still depend on published evidence for the frozen-arm results, C1, the offline gate and its populations, D.3b, conditional A6, D.3c and HPO-REF. Pending collection, screening and audit counts also retain placeholders. [Signed PLAN][plan] · [Runbook][runbook]

| Lane | State and next check |
| --- | --- |
| D.3b smoke complete, `compute/20261208-01` | Recorded `d3b-smoke-eng-20261208c` finished at 18:23:42Z on Ada card 2, pane PID `3821536`, exact code `ee80538c2ce5d21ee5118b7f9a5a3c0a1a9d14d3`. Compute reconciled the existing run, with zero pending journal intents. Attempts a and b retain their FAIL receipts. The exact-code review is **ACCEPTED** at `0c669ac09ce46530ca1b268e708671aef0f5568b`. Compute owns the preflight-capture erratum and staging-hash wording. [Compute report 113][compute] · [Published review][smoke-review] |
| D.3b launch package, Local | `local/20261208-06` last reported unsigned branch `local-20261208-06-d3b-launch-note-smoke-pass` at `c1ce658fdf228f09268a1d5b3310f1abbfe56641`. The coordinator directed Local to bind the reviewed projection (about 12.7 h on one Ada card, about 0.11 Kev GPU-h separately) and submit the final package for independent review. Proposed run `d3b-prod-20261208-a` awaits that review, the author's signature and the published `R1-D3B-LAUNCH` row. No production submission is recorded. D.3b runs under either gate verdict. [Local delivery][local] · [Coordinator card][launch-card] |
| Offline gate and remaining evidence blocked | The A3 and full A5-family freeze is confirmed. A4 draft `3d5822c6` awaits review and dispatch. Test/evaluation release requires the supplementary A4 freeze or the disclosed permanent omission, completion of post-freeze units 3–5 and its own release authorization. The sole gate read also requires the proof checks and approved read procedure. C1 follows its signed reads. D.3c and HPO-REF require separate launches. [Signed PLAN][plan] · [A4 handoff][a4] |
| Compute idle for production; other jobs | The last owner record has no Paper B compute job or lease active. Ada cards 0–2 held foreign processes after the smoke. Deepthought and TASL-2/7 were idle for Paper B in the owner snapshots. Check fresh occupancy at admission. Paper A HTCondor `760193.0` was held in report 112. A5 run `trackp-p4-p2-a5-predict-20261208-b` and arms-frozen Run II are complete. Gemma `gemma-context-retry2-20261208c` remains stopped pending the post-D.3b decision. [Compute report 113][compute] · [Compute report 112][compute-prior] · [Author decisions][author] |

| Binding | SHA-256 |
| --- | --- |
| Published PLAN | `246e1ffd140349e77d9545d6eed17bf7bcdda34be7b04abbc9789fe7de685aea` |
| Published runbook | `1ae7db40ad2f4879e2bcfb8415a8724a3e06ee69f81b18b47b52d87d3fb60ce5` |
| Coordinator STATE | `9349c2d95046ba44c177f131b64b72f5912b6a603615393841a6c3b52297b724` |
| Confirmed arms-frozen record | `4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178` |
| D.3b attempt-c receipt | `3774fc4e96b729eb8358574125845a1b04b8cc3b6325d13a6579548036dbc8ac` |
| D.3b attempt-c run manifest | `f933c2735872eee4737ad71a139d699126929f32d707f4952f056044dc851909` |
| D.3b smoke and capacity review | `1f8d02e4a40784796b2d1a5b2e6757af1981dcdf0938a5c28d6193e6b068e92c` |
| Published non-pass preview PDF | `f58ff9648fb571bbc71314df5b40fbedc9b64f825ddec966a48cefcbc5133aac` |
| Published pass preview PDF | `a7dbe7fe6314187c7870b8a73aa52ac6e947a6f59d3af92e897ec010856a26e3` |
| T1 candidate non-pass preview PDF | `923004af922b6d00021b78a260e8d22f2de1a82690ca2e60af50a135d7f3e02f` |
| T1 candidate pass preview PDF | `47fd3b5b46975766479294062d997636ea885c5d1321df7117409d3dbf126cb1` |

**Decided alone.** Used isolated Git metadata inside both assigned worktrees because the original research worktree denied writes to `FETCH_HEAD`. Preserved parked pre-migration research edits on `writer-20261126-03-claim-table-sheet`. Builds used `TZ=UTC`, `SOURCE_DATE_EPOCH=1796515200` and `FORCE_SOURCE_DATE=1`. Job status comes from committed owner records. Writer submitted zero jobs and used only released summaries and engineering status records.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/a38e40129c2ad1e331d805bf6b6aef772ccf903c/STATE.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/f376e2f2ec0229678d25a1c468168fd488818a8b/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[t1-receipt]: https://github.com/dowlingwong/Agent_paper_B/blob/f376e2f2ec0229678d25a1c468168fd488818a8b/docs/r1/reports/t1_traindev_neg_inf_20261206/summary.json
[smoke]: https://github.com/dowlingwong/Agent_paper_B/blob/f376e2f2ec0229678d25a1c468168fd488818a8b/docs/r1/reports/d3b_smoke_20261208/RECORD_ATTEMPT_C_PASS_20261208.md
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6/README.md#build-a-draft
[smoke-review]: https://github.com/dowlingwong/Agent_paper_B/blob/f376e2f2ec0229678d25a1c468168fd488818a8b/docs/r1/reviews/D3B_SMOKE_PASS_AND_CAPACITY_CLAUDE_REVIEW_20261208.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/f376e2f2ec0229678d25a1c468168fd488818a8b/docs/r1/PLAN.md#10-open-decisions
[runbook]: https://github.com/dowlingwong/Agent_paper_B/blob/f376e2f2ec0229678d25a1c468168fd488818a8b/docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/062e13ee5593b4ed91b059907b35ceed22340add/reports/20261208-113-d3b-smoke-pass.md
[compute-prior]: https://github.com/dowlingwong/Agent_paper_B/blob/0c050585d16995ef839874a338ddd0131ae48bff/reports/20261208-112-round.md
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/dba3208b2bc81049b4d1c7ff8e08a90599b49062/reports/20261208-06-d3b-launch-note.md
[a4]: https://github.com/dowlingwong/Agent_paper_B/blob/dba3208b2bc81049b4d1c7ff8e08a90599b49062/reports/20261208-03-a4-staged-drafts.md
[launch-card]: https://github.com/dowlingwong/Agent_paper_B/blob/a38e40129c2ad1e331d805bf6b6aef772ccf903c/tasks/local/20261208-06-d3b-launch-note.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/a38e40129c2ad1e331d805bf6b6aef772ccf903c/AUTHOR.md
