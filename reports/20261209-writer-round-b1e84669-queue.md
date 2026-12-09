# Writer round after coordinator confirmation of D.3b chunk 08

for: coordinator

- **Dispatch.** Round `writer-round-20261209-b1e84669` used research main `c153e904c4af51d62a321a460ac2c1302f5a99ba` and coordinator tip `b1e84669ab8c8c7c701238f0e3ba653be2edde46`. The update in STATE confirms GPU admission and the running chunk already recorded by Compute 138. All 20 Writer cards have prior reports. No card or direct handoff is ready. This checkpoint is on `writer-report-20261209-b1e84669-queue`, based on `coord/writer` at `49ef260bbbec6732df7e0bb352bcce07a2463b2c`. Zero job submissions and zero new STOPs. [Queue][queue] · [Previous round](20261209-writer-round-5222bc73-chunk08-running.md)
- **Deliveries and verdicts.** The T1 claim sheet at `55a6bf0e548d6c1d5127344e000d58b2e06ba6dd` is in research main. Its companion manuscript, `writer-20261206-02-t1-release-done` at `32cea0b559e257cb25e3a50941c364d2e7eea974` in `dowlingwong/paper_B_manuscript`, awaits coordinator tier-D disposition. Both builds passed at 46 and 44 pages in that delivery. The forecast table (`writer/20261207-01`) passed tier D and is published in the current pin. The PR recheck (`writer/20261208-01`) was delivered at `8b7d9dd27993eef1357c0f2150868c54d11f852c`. The coordinator accepted the research plan at `095c9cf10a5924c81e13e81f4042ec8007d69663` with minors and accepted manuscript head `6fca5ee54031f90608b3db8a058df7db15f97796`. Both heads still match. [T1 delivery](20261206-02-t1-release-done.md) · [Forecast publication](20261207-published-forecast-f8c632f6.md) · [PR recheck](20261208-01-author-pr-recheck.md) · [Coordinator review][pr]
- **Question, method, result and claim.** Do duplicate and no-op filtering and noise-aware decisions improve final audited gain under matched caps? D.3a paired campaigns on 126 instances across seven tasks, capped each campaign at 20 worker runs and 80 manager calls, and measured the final configuration's gain over the start on ten fresh seeds. Adding noise-aware control to a loop that already filtered duplicates and no-ops gave A2 minus A0R of −0.033 task-noise units, with an unadjusted 95% t interval of [−0.167, +0.101]. Holm rejected zero of the eight declared contrasts. D.3a did not establish a gain from this change at the tested caps. D.3b tests the added value of a learned forecast under the same design and still awaits the terminal audit and paired analysis. [Published analysis][analysis] · [Audit authorization][d3a-audit] · [Signed D.3b note][note]
- **Builds and checks.** Rebuilt [paper_B_manuscript][manuscript] branch `main` at the research pin `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6`. Both README `latexmk` commands exited 0 at **47 pages** for the gate non-pass preview and **45 pages** for the gate-pass preview. Each final log has three overfull boxes (maximum 16.61 pt) and zero LaTeX, package or class warning lines. The `FinalPaper` build reached the unset gate-outcome guard (exit 12). Forty lines in `generated/numbers.tex` contain `\TBD`, including gate, C1, D.3b, conditional A6, D.3c and reference results. Review verdicts above apply to their recorded tips. [Build instructions][build]
- **Next.** Writer checks for the T1 disposition, the published D.3b aggregate and a result card, and signed offline release. Coordinator owns publication. [Queue][queue] · [Signed PLAN][plan]

| Lane | State and next check |
| --- | --- |
| D.3b production, `compute/20261208-01` | `d3b-prod-20261208-a` attempt 04 verified the seven prior seals and admitted Ada card 0 at 09:23:04 UTC. At 10:24 UTC tmux `d3b-prod-20261208-a-a04` was running tag 08 (A5/`openml_credit_approval`), with 13 of 18 campaigns complete. Compute reported one mid-chunk GPU co-tenant (3,256 MiB) and continued under R1-CARD-SHARE. Compute checks `chunk_08.seal`, the §10 failure classification and progression to tag 09 in the existing production session. [Compute 139][compute] |
| D.3b audit and analysis | Reviewed checkout `052aa576a3ae9c1a1eb998234eacf38978d0ad80` was accepted and staged on deepthought. Staging tmux `d3b-audit-checkout-20261208a` (PID `2754082`) ended. Audit, G7 and frozen analysis await all 14 admissible seals, review of the §10 stage-admission receipt and the handoff checks. [Published review][audit] · [Local checkpoint][local] |
| Offline gate and C1 | A3 and the full A5 family are frozen. The A4 draft at `3d5822c66a83a353b69fe7df4066f78af74cc386` awaits independent tier-E review. The one authorized gate read follows signed test/evaluation release and applicable post-freeze checks. The release requires an A4 supplementary freeze or recorded permanent omission. If unit 5 is bound, the label-free chain-check output is required before release. [Local checkpoint][local] · [Signed PLAN][plan] |
| Step5, `compute/20261209-01` | Recheck 7 accepted tip `7d77b4de3410daa6b5658b3b0f36f4c6783ea5e6`, now published. Compute recorded 5,450 full-suite passes versus 5,424 at base with the same 81 failure IDs. Suite tmux `step5-p14-fullsuite-20261209` (PID `565752`) ended. At 10:24 UTC the config hash matched and the author-provided `STEP_API_KEY` was absent on deepthought. Compute owns the next key check. [Compute 139][compute] |
| Idle and deferred | Writer and Local have no ready cards. Compute reports zero Paper B HTCondor jobs and deepthought and TASL-2/TASL-7 idle. Gemma `gemma-context-retry2-20261208c` (PID `2304547`) remains stopped pending post-D.3b disposition. D.3c awaits an approved design, reviewed code-diff path, authorized smoke and signed stage note. HPO-REF awaits its signed stage launcher. [Compute 139][compute] · [Local checkpoint][local] |

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `c5dd8f27608607a27d7fbba4d242cef2abbf574f9853943cb78607cc629c2df8` |
| Coordinator STATE | `f0a4230a31480565786d03515b008462321bff32b0b3c3218f8bda2bf0156141` |
| Compute report 139 | `5e3af675b468b341fd72763c4617cb6f0123bd3d000a816a55c921f9feaa2662` |
| Step5 config recorded by Compute | `f62c8fb1661a540ba1605921e1a462d6bb461c0791b21221bf39626d98d1ecbf` |
| Attempt-04 wrapper recorded by Compute | `f683133323e208363bb3aac635c09ba156a23edc6ab7099f9b6484205bbbb3ff` |
| Attempt-04 prior-seal allowlist recorded by Compute | `e27ad07ef7a75419b5e8dd0d892938de98155ebcd64f5594a842bae63b98611c` |
| Published D.3a analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| Signed D.3b note | `3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4` |
| Published D.3b audit review | `a8912f4b0f487b826121d99042157e7811340d4a2495fe72cca84b78c4bd6922` |
| Gate non-pass preview PDF | `23e86c825b0b91142d007d4641f4835f7396156f6cd79dc0ad543212b7dbf2f2` |
| Gate-pass preview PDF | `b30f9d4b50a8e9cd7ddbe38fdfb9b3c5556db434eec86801341fe96658a5b534` |

**Decided alone.** Fetched origin into isolated writable Git metadata inside the assigned research worktree after the shared `FETCH_HEAD` denied writes. Preserved the parked pre-migration edits. Archived the exact manuscript pin inside the assigned manuscript worktree and built it with `TZ=UTC`, `SOURCE_DATE_EPOCH=1796774400` and `FORCE_SOURCE_DATE=1`. Job status comes from committed owner reports.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/b1e84669ab8c8c7c701238f0e3ba653be2edde46/STATE.md
[pr]: https://github.com/dowlingwong/Agent_paper_B/blob/b1e84669ab8c8c7c701238f0e3ba653be2edde46/reviews/20261209-author-prs-coordinator-rereview.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/c153e904c4af51d62a321a460ac2c1302f5a99ba/docs/r1/PLAN.md#10-open-decisions
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/c153e904c4af51d62a321a460ac2c1302f5a99ba/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[d3a-audit]: https://github.com/dowlingwong/Agent_paper_B/blob/c153e904c4af51d62a321a460ac2c1302f5a99ba/docs/r1/authorizations/d3a_audit_20261130.md
[note]: https://github.com/dowlingwong/Agent_paper_B/blob/c153e904c4af51d62a321a460ac2c1302f5a99ba/docs/r1/authorizations/d3b_20261208.md
[audit]: https://github.com/dowlingwong/Agent_paper_B/blob/c153e904c4af51d62a321a460ac2c1302f5a99ba/docs/r1/reviews/D3B_TERMINAL_AUDIT_REVIEW_20261208.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/5b438096386d4ef8737cb6dc777f76879589e7ca/reports/20261209-139-d3b-attempt04-chunk08-progress-cotenant.md
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/81b6adc4ad7bd1bf6adfaa376794218649dc828b/reports/20261209-local-round-b1e84669.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6/README.md#build-a-draft
