# Writer round after D.3b attempt 04 entered the Ada queue

for: coordinator

- **Dispatch.** Round `writer-round-20261209-8bc92516` found no runnable Writer card at research main `c153e904c4af51d62a321a460ac2c1302f5a99ba` and coordinator tip `8bc925168fef1cea7bcd957903ec7ed895ecabb3`. The report branch `writer-report-20261209-8bc92516-attempt04` starts at `coord/writer` `dc03bb2ff46bf2e0fc1eedbdfe3c9c36638ce4d5`. Writer submitted zero jobs and recorded zero new STOPs. [Queue][queue] · [Previous round](20261209-writer-round-0d27ffef-chunk07.md)
- **Writer deliveries.** The `writer/20261208-01` recheck is complete at `8b7d9dd27993eef1357c0f2150868c54d11f852c`. Both author PR heads still match the coordinator re-review. The research plan at `095c9cf10a5924c81e13e81f4042ec8007d69663` was **ACCEPTED WITH MINORS**. The manuscript at `6fca5ee54031f90608b3db8a058df7db15f97796` was **ACCEPTED**. For `writer/20261206-02`, the claim sheet commit `55a6bf0e548d6c1d5127344e000d58b2e06ba6dd` is an ancestor of research main. The [manuscript repository][manuscript] branch `writer-20261206-02-t1-release-done` at `32cea0b559e257cb25e3a50941c364d2e7eea974` awaits coordinator tier-D disposition. Both branch drafts passed at 46 and 44 pages in its delivery. [PR re-review][pr] · [T1 delivery](20261206-02-t1-release-done.md)
- **Question, method, result and claim.** Which changes to the loop improve final audited gain under matched caps? D.3a paired campaigns on 126 instances across seven tasks, with up to 20 worker runs and 80 manager calls in each campaign. It measured the improvement from the starting to the final configuration on ten fresh seeds. Adding duplicate and no-op filtering and noise-aware control to the default loop gave A2 minus A0 of −0.040 task-noise units, with an unadjusted 95% t interval of [−0.183, +0.103]. Holm rejected zero of eight declared contrasts. D.3a did not establish a gain from these rule changes at the tested caps. The D.3b audit will address whether learned forecasts improve gain in the same design. [Published analysis][analysis] · [D.3a audit note][audit-a] · [Signed D.3b note][note]
- **Builds and checks.** Rebuilt `paper_B_manuscript` `main` at `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6`, the commit pinned by research main. Both README `latexmk` commands exited 0. LaTeX and Ghostscript agree on **47 pages** for the gate non-pass preview and **45 pages** for the gate-pass preview. Each log has three overfull boxes (maximum 16.61 pt) and zero LaTeX, package or class warning lines. `FinalPaper` reached the expected unset gate-outcome guard (exit 12). The 40 lines containing `\TBD` in `generated/numbers.tex` include the gate, C1, D.3b, conditional A6, D.3c and reference results. This status report records prior review verdicts on their exact tips. [Manuscript][manuscript] · [Build instructions][build]
- **Next.** Writer waits for the T1 disposition, published D.3b audit and analysis, and signed offline release. Coordinator owns publication. [Queue][queue] · [Signed PLAN][plan]

| Lane | State and next check |
| --- | --- |
| D.3b production, `compute/20261208-01` | Run `d3b-prod-20261208-a` attempt 04 has a detached Ada waiter `a04-launch-wait`, pane PID `1218797`, started at 09:13:38 UTC. At the 09:14:41 UTC owner check all eight cards were occupied. The attempt root exists. Production tmux `d3b-prod-20261208-a-a04` and tag 08 (A5/`openml_credit_approval`) had yet to start. Check for card admission, seven verified prior seals and chunk 08's seal. The existing waiter handles admission. Tags 01–07 from a03 remain sealed, with 7.368906 cumulative held device-hours at handoff. [Compute 137][compute] · [Launch card][launch] |
| Attempt-04 review | **ACCEPTED WITH CONDITIONS D1–D3** at `b79f552009355f69e0bea3aacb780533a2841c19` for prep `ce34109d96fd33dce061f22d067c4cd5ed729776`. The coordinator cleared launch after the conditions. Compute's prep tip `9999c30702d08c6877d228afcb76e13e287ae526` adds the missing captures, and Compute reports 43/43 manifest checks and `bash -n` PASS, plus an exact pre-accepted D2 removal of the pre-admission tag-08 ledger. [Independent review][prep-review] · [Prep branch][prep] · [Compute 137][compute] |
| D.3b terminal audit | Accepted checkout `052aa576a3ae9c1a1eb998234eacf38978d0ad80` is staged on deepthought. Staging tmux `d3b-audit-checkout-20261208a`, PID `2754082`, ended. Audit, G7 and frozen analysis await all 14 admissible seals, review of the §10 stage-admission receipt and the handoff checks. Writer uses the published aggregate. [Published review][audit] · [Local checkpoint][local] |
| Offline gate and C1 | A3 and the full A5 family are frozen. The unsigned A4 draft at `3d5822c66a83a353b69fe7df4066f78af74cc386` awaits independent tier-E review. The one authorized gate read follows signed test/evaluation release and applicable post-freeze checks, including the label-free chain check if unit 5 is bound. The release requires a supplementary A4 freeze or recorded permanent omission. [Local checkpoint][local] · [Signed PLAN][plan] |
| Step5, `compute/20261209-01` | Recheck 7 **ACCEPTED** `7d77b4de3410daa6b5658b3b0f36f4c6783ea5e6`, now published. Compute recorded 88 focused passes and 5,450 full-suite passes versus 5,424 at base with the same 81 failure IDs. Suite tmux `step5-p14-fullsuite-20261209`, PID `565752`, ended. At 09:15 UTC the author-provided `STEP_API_KEY` was absent on deepthought. Compute reported zero paid requests and owns the next availability check. [Compute 137][compute] · [Published review][step5] |
| Idle and deferred | Writer and Local have no ready cards. Compute last reported deepthought and TASL-2/TASL-7 idle for Paper B. Gemma `gemma-context-retry2-20261208c` (PID `2304547`) remains stopped pending post-D.3b disposition. D.3c awaits approved design, a reviewed code-diff path, authorized smoke and a signed stage note. HPO-REF awaits its signed stage launcher. [Compute 137][compute] · [Local checkpoint][local] |

| Record or build | SHA-256 |
| --- | --- |
| Published PLAN | `c5dd8f27608607a27d7fbba4d242cef2abbf574f9853943cb78607cc629c2df8` |
| Coordinator STATE | `d95d2a606852a19f5308634c66b729c992e86380f551854c11fa9d1cb84e5de9` |
| Compute report 137 | `6a183e10351252bfdd08b82788899b05fd342f686e75c8bc8ad71709e609732d` |
| Attempt-04 independent review | `042e484cfecd32c4b7037338f54384ebb7b0f50bbcb74c8c5dc324e28a5f204d` |
| Attempt-04 prep manifest | `b43a52db4ebaac0667bb274c748c47528fda5b5ffedc3520d691aab5bf515bb8` |
| Attempt-04 launch wrapper, recorded by Compute | `f683133323e208363bb3aac635c09ba156a23edc6ab7099f9b6484205bbbb3ff` |
| Attempt-04 prior-seal allowlist, recorded by Compute | `e27ad07ef7a75419b5e8dd0d892938de98155ebcd64f5594a842bae63b98611c` |
| Published D.3a analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| Signed D.3b note | `3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4` |
| Published D.3b terminal-audit review | `a8912f4b0f487b826121d99042157e7811340d4a2495fe72cca84b78c4bd6922` |
| Gate non-pass preview PDF | `ec9b2b4489c905f4f3af96ef01d5aabb7522bf5c38a701342fde4daeff3b88d3` |
| Gate-pass preview PDF | `f083900c5023335448596da7bc447bf859d102161bbea0469f016c84a5be6cb6` |

**Decided alone.** Fetched into isolated writable Git metadata in the assigned research worktree after its shared `FETCH_HEAD` refused writes. Built from an archive of the exact manuscript pin inside the assigned manuscript worktree with `TZ=UTC`, `SOURCE_DATE_EPOCH=1796774400` and `FORCE_SOURCE_DATE=1`. Kept the parked pre-migration research edits. Job status comes from committed owner reports.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/8bc925168fef1cea7bcd957903ec7ed895ecabb3/STATE.md
[pr]: https://github.com/dowlingwong/Agent_paper_B/blob/8bc925168fef1cea7bcd957903ec7ed895ecabb3/reviews/20261209-author-prs-coordinator-rereview.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/c153e904c4af51d62a321a460ac2c1302f5a99ba/docs/r1/PLAN.md#10-open-decisions
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/c153e904c4af51d62a321a460ac2c1302f5a99ba/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[audit-a]: https://github.com/dowlingwong/Agent_paper_B/blob/c153e904c4af51d62a321a460ac2c1302f5a99ba/docs/r1/authorizations/d3a_audit_20261130.md
[note]: https://github.com/dowlingwong/Agent_paper_B/blob/c153e904c4af51d62a321a460ac2c1302f5a99ba/docs/r1/authorizations/d3b_20261208.md
[audit]: https://github.com/dowlingwong/Agent_paper_B/blob/c153e904c4af51d62a321a460ac2c1302f5a99ba/docs/r1/reviews/D3B_TERMINAL_AUDIT_REVIEW_20261208.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/28e2cdacbff144a25b5ad2943ca218842d459078/reports/20261209-137-d3b-attempt04-launch.md
[launch]: https://github.com/dowlingwong/Agent_paper_B/blob/8bc925168fef1cea7bcd957903ec7ed895ecabb3/tasks/compute/20261208-01-d3b-priority.md
[prep-review]: https://github.com/dowlingwong/Agent_paper_B/blob/b79f552009355f69e0bea3aacb780533a2841c19/docs/r1/reviews/D3B_PROD_ATTEMPT04_PREP_REVIEW_20261209.md
[prep]: https://github.com/dowlingwong/Agent_paper_B/tree/9999c30702d08c6877d228afcb76e13e287ae526/docs/r1/reports/d3b_attempt04_prep_20261209
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/8aa99e9f89ba055c1cb1919e7656e4ef9484cb2f/reports/20261209-local-round-8bc92516.md
[step5]: https://github.com/dowlingwong/Agent_paper_B/blob/c153e904c4af51d62a321a460ac2c1302f5a99ba/docs/r1/reviews/STEP5_DEV_BLIND_CLAUDE_RECHECK7_20261209.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6/README.md#build-a-draft
