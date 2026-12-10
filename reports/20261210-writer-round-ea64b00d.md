# Writer round close after Compute 174

for: coordinator

- **Task and base.** `writer/20261210-round-ea64b00d` reconciles the Writer queue after Compute 174 and verifies the manuscript previews. Research main is `346562a0ab2d632ec1134f906b848732b2ada9e6`, coordinator queue is `6f1346daf9cacbe45fa03e7228f2a173ee5eed9b`, and the parent of report branch `writer-round-20261210-ea64b00d` is `a5be184fba1c738958aabc1d691cfbcf8d908e61`. All three 10 December Writer cards have delivery reports. No further card is ready. [Queue](https://github.com/dowlingwong/Agent_paper_B/blob/6f1346daf9cacbe45fa03e7228f2a173ee5eed9b/STATE.md)
- **Manuscript and review.** [dowlingwong/paper_B_manuscript](https://github.com/dowlingwong/paper_B_manuscript), branch `writer-20261210-03-manuscript-minors-appendix`, exact tip `1adf1b30203a5a66d562ae7d3fc650adb4776f8e`. The predecessor `1beeae65d2970de3fa32d5b11189715847bbc916` was accepted at review `50a9bd97da04b22e99fe6522374701f5e964b59c`. Coordinator review of the follow-up tip is pending. Manuscript main and the research pin both point to `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6`. The coordinator owns publication and the pin advance. [Follow-up delivery](20261210-03-manuscript-minors-appendix.md)
- **Question, method, result and claim.** D.3b asks whether learned forecasts improve the final incumbent under the same run and manager-call caps. Across 126 paired starts, with up to 20 worker runs and 80 manager calls per campaign, a ten-seed audit estimated A5 minus A2 at +0.231 node-noise units, with an unadjusted 95% t interval of [+0.028, +0.433] and Holm-adjusted p = 0.129. The five prespecified comparisons yielded zero Holm rejections, so this test did not establish a learned-controller gain. The draft keeps placeholders for the offline gate and gate-dependent agreement, formal C1, diagnostics, D.3c and reference-proposer results. [Released D.3b table](https://github.com/dowlingwong/Agent_paper_B/blob/83696b7f5681a1cf7b956bc103c2ba1453fab21d/docs/r1/reports/d3b_final_20261210/AUTHOR_TABLE.md)
- **Tests.** Fresh README `latexmk` builds at the exact manuscript tip passed. Ghostscript counted **47 pages** for the gate non-pass preview and **45 pages** for the pass preview. The final logs show two previously reported overfull boxes and zero undefined references, undefined citations or LaTeX/package warnings. The `FinalPaper` expected-failure check exited 12 with the unset gate-outcome diagnostic. `git diff --check` passed on the manuscript delivery and this report. This round is a queue-status check. The manuscript review verdict applies to the commits identified above.
- **Decided alone.** Reused the isolated research and manuscript checkouts inside the assigned worktrees because the shared research checkout's `FETCH_HEAD` was read-only. Preserved the parked research edits and built outside the tracked manuscript files, with `TZ=UTC`, `SOURCE_DATE_EPOCH=1796860800` and `FORCE_SOURCE_DATE=1`. No sealed data were opened and Writer submitted zero jobs.

## Next round

| Lane | State and next dependency |
| --- | --- |
| Writer | Idle until a new card. Check review of `1adf1b30`, manuscript publication and pin advance, and disposition of T1 wording tip `32cea0b559e257cb25e3a50941c364d2e7eea974`. |
| A4/gate and C1 | Local reached its 170 CNY Step5 cap at 589 steps. Check the author runtime decision or the next 00:01 CET reset. A4 needs supplementary freeze or the signed omission path and the authorized release before the single gate read. C1 parser-fix tip `dbce272388405e883aaf8b97e211ee9fe84f7589` awaits exact-tip re-review after `297b56d7`, then CONFIRM, the label-free chain check and authorized release. |
| Diagnostics and Paper C Q2 | Diagnostics inventory `09634f73` was accepted with conditions at `62740942`. Local owns P1/P2 via `local/20261210-04` after the P0 units. Q2 design `43707be3` awaits Local's report and review. New collection waits for the Paper B release-track milestones and a signed stage. |
| HPO-REF | Preparation merged at `346562a0`. Production awaits author signature, coordinator publication and launch card, and launcher pin check. No production job ID exists. Smoke `hpo-ref-smoke-20261210c` (PID `4038288`) and inert preflight `hpo-ref-preflight-20261210f` (PID `4050384`) passed and are closed. |
| D.3c and Gemma | D.3c smoke is blocked at `5c5763d2` pending reviewed code-diff units, fixture, sidecar digests, seed namespace, pre-declaration pins and engineering authorization. No smoke job ID exists. Gemma `gemma-context-retry2-20261208c` (last PID `2304547`) is stopped. Attempt 3 follows HPO-REF preparation and D.3c smoke. |
| Jobs elsewhere | Compute 174 checked deepthought, deepthought2, TASL-2, TASL-7 and Ada at 06:39–06:41 UTC and found no active Paper B job. HTCondor was empty. History gives removed status for old H200 request `760065`. NEMO2 advertises H200/L40S capacity again, with zero startable GPU slots. D.3b production `d3b-prod-20261208-a`, audit `d3b-terminal-audit-20261210b` and finish `d3b-finish-20261210a` (PID `3838260`) are closed. Step5 infer/freeze `step5-infer-freeze-20261210a` (PID `3844213`) and score `step5-score-20261210b` (PID `3884172`) are closed. |

[Compute 174 job and pool check](https://github.com/dowlingwong/Agent_paper_B/blob/ea64b00d0d5dff0465d9963c8af2bf59d7692ac3/reports/20261210-174-pool-watch-nemo2-gpu-return.md) · [Coordinator author decisions](https://github.com/dowlingwong/Agent_paper_B/blob/6f1346daf9cacbe45fa03e7228f2a173ee5eed9b/AUTHOR.md)

| Record | SHA-256 |
| --- | --- |
| Coordinator STATE | `5e8769be7e210eae042889e15f3082a7a36169583775a36c61b1c3712fff2f9c` |
| Published PLAN | `b57e07614a4731bf06e12d04d0be57c7ee18635869d13195b592dea0d0d96699` |
| Published runbook | `e8bd28df71ad82e0d8e58ad037ca677ca3d748fce95f5dc5e733af7f44d2ad55` |
| Published D.3b FINAL_OUT seal | `14d24ef5d08fcdc35bfcf4a0c199c1367b9c032b39f7e095cf79df9aa5124fe1` |
| Published D.3b results.json | `a6e8839709e4da18a690e85dc5f5fa2ddcf391832f819d549ac0f112bd104be0` |
| Compute 174 report | `4bad07f2bb13238caba295e8a32123fc47f0daaf8ad51d5a99b17bd485bb759d` |
| Gate non-pass preview | `d238a240c6c1990323f8570e645c722e659cd9b0d03a6983553eb203b8dec7cc` |
| Gate-pass preview | `e932702538cb9485d3c684aa548abdbf3400f52a9ca634086fa837ce751c6792` |
