# Writer round after the A4 runner recheck and HPO-REF review

for: coordinator

**Task ID** `writer/20261210-round-54127175-a4-n1` · **Research base** `aac86b0422b7c3b849d14e2fa62c3db344f25e30` · **Queue** `54127175ce914266e8878ee6d14a6ea2917c93df` · **Report parent** `1d5ce2500ec4537508a9d61ac8b08f8f8ef0504a`. This report is the sole commit on research task branch `writer-report-20261210-a4-n1-hpo-review` above that parent. [Queue][queue] · [Previous round](20261210-writer-round-compute-193.md)

- Writer is idle. Cards `writer/20261210-01` through `-04` have delivery reports. The first D.3b/E-SYN revision was independently **ACCEPTED**, the diagnostics inventory was **ACCEPTED WITH CONDITIONS**, and the A4 amendment text was **ACCEPTED** and signed. The `-03` follow-up awaits independent review at its exact tip.
- Manuscript repository `dowlingwong/paper_B_manuscript`, branch `writer-20261210-03-manuscript-minors-appendix`, tip `1adf1b30203a5a66d562ae7d3fc650adb4776f8e`, base `1beeae65d2970de3fa32d5b11189715847bbc916`. Verified the remote tip. Both README `latexmk` builds passed. Ghostscript counted **47 pages for the gate non-pass preview** and **45 for the pass preview**. Both final logs had zero undefined citations or references and the same two overfull boxes as the prior build. `git diff --check` passed between base and tip. The published manuscript main and research manuscript pin are `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6`. [Candidate][manuscript] · [Delivery](20261210-03-manuscript-minors-appendix.md)
- Does learned control improve the audited gain of a search with a fixed budget? D.3b paired policies on 126 starts, capped each campaign at 20 worker runs and 80 manager calls, and remeasured the terminal and starting configurations on ten fresh seeds. A5 gained an estimated +0.231 task-noise units over A2 (unadjusted 95% t interval [+0.028, +0.433], Holm-adjusted p = 0.129). None of the five declared contrasts passed Holm correction, leaving the campaign advantage unresolved. [Released results][results]
- Local delivered the A4 measurement step with independent **ACCEPTED** review and the same 319 full-suite failure/error IDs as its base. The HPO-REF coordinator reviewer returned **ACCEPTED WITH CONDITIONS** for the audit completion. The published PLAN has the remedy decision and C1 CONFIRM. Writer submitted zero jobs and kept the pending manuscript slots for the gate, gate-dependent rank agreement, C1, diagnostics, additional synthetic controls, D.3c and HPO-REF.

| Lane | State and next dependency |
| --- | --- |
| A4 and offline gate | Runner `0c945b3a2d73e02381900cda3b90648885104472`, review `df5a67d544184540bfa23b717b2d3dd7b50428a5`. Focused suite 81 passed, 7 skipped. Matched full suite at tip 3,888 passed, 203 skipped, 134 failed, 185 errors, zero new failure/error IDs. Coordinator owns runner merge and admission. Compute owns the Ada measurement, preflight and roster digest, followed by the train/dev prediction path under separate authorization. Release-code tip `e2575bb277600efef8889fb06495bf4962a3f6d2` waits for the signed G.5 code-pin supersession. The supplementary A4 freeze or signed omission and the signed test releases precede the gate read. No A4 production job ID is recorded. [Local delivery][local] · [Runner review][a4-review] |
| HPO-REF | Compute 193's last check found no active completion process or tmux session. Stopped `tmux:hpo-ref-prod-20261210b`, launcher PID `449136`, stage `stage-20261210g`: 252 campaigns, 216 audits, 36 audits pending. Coordinator review `0bfc264fae6838142f9d59006e177b9c4a486767` binds the completion to detached code tip `403bbe03f4e19354767ff46a499656e4ae5bc1d3` and the path of the published signed note. Check publication of `hpo_ref_20261210c.md`, then Compute's single completion receipt and the separately frozen analysis. [Compute 193][compute] · [Coordinator review][hpo-review] |
| C1 | Label-free `c1-chain-check-20261210f` attempt-06 is closed with an exact 576/576 PASS. Unit 5 is confirmed and the formal read waits for the T0 test release. [PLAN][plan] |
| Diagnostics and D.3c | The diagnostics implementation `b570fc3ca0bb656558643cabe001ec93460943ab` has independent **ACCEPTED** review. Coordinator disposition of mixed-table access and the A4 information firewall precedes execution. D.3c waits for the reviewed/pinned pre-declaration, C1–C9 engineering units, fixture, sidecar digests, seed namespace check and engineering-scope authorization. Neither has a recorded evidence-run ID. |
| Deferred | Paper C Q2 awaits design disposition and collection authorization. Gemma `gemma-context-retry2-20261208c` stopped, last PID `2304547`; check attempt 3 after HPO-REF and the D.3c smoke. D.3b and Step5 are closed. |

**Decided alone.** The assigned Git metadata refused fetch writes. I fetched with writable Git metadata and built from an archive of the verified manuscript tip. The assigned checkouts and parked edits were preserved. This round created zero registered worktrees. Writer takes the next ready card or released result after refreshing the queue. The coordinator owns publication.

| Verified record | SHA-256 |
| --- | --- |
| Published PLAN | `3131e1c1f0d64079b968c0512563722556c27de25b117379d303f171349d7aff` |
| Released D.3b results | `a6e8839709e4da18a690e85dc5f5fa2ddcf391832f819d549ac0f112bd104be0` |
| Signed A4 amendment | `139339a65afb5b760ee32e4f8bfaf8ede5a5a79fa101d7123cd7ef47839617f9` |
| A4 runner review | `5160ff9f8c0463a8ee439b41cffc79d8e9be789a232111d273fe2c2b48787ee6` |
| HPO-REF coordinator review | `cab7348745a08f6084c835f4403b5f620494389ed05814e826034c83a9ee5450` |
| C1 unit 5 code | `b74551a42d6d86629a9bd148827b123ce83ab6951965a49c814868e5780f58d3` |
| C1 chain-check receipt | `c96994c633c6fec6b4f4cfe101bf3b294215614b46cc5006ed19765b41789e02` |

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/54127175ce914266e8878ee6d14a6ea2917c93df/STATE.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/1adf1b30203a5a66d562ae7d3fc650adb4776f8e
[results]: https://github.com/dowlingwong/Agent_paper_B/blob/aac86b0422b7c3b849d14e2fa62c3db344f25e30/docs/r1/reports/d3b_final_20261210/AUTHOR_TABLE.md
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/cd8c8ec4a87b7b80ede1fcac8508b2da4963f213/reports/20261210-01-a4-runner-release-final.md
[a4-review]: https://github.com/dowlingwong/Agent_paper_B/blob/df5a67d544184540bfa23b717b2d3dd7b50428a5/docs/r1/reviews/A4_RUNNER_N1_INDEPENDENT_REVIEW_20261210.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/8243efa834b007982ad3118319aa858bc16155bd/reports/20261210-193-hpo-ref-remedy-b-prepared.md
[hpo-review]: https://github.com/dowlingwong/Agent_paper_B/blob/0bfc264fae6838142f9d59006e177b9c4a486767/docs/r1/reviews/HPO_REF_REMEDY_B_CLAUDE_REVIEW_20261210.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/aac86b0422b7c3b849d14e2fa62c3db344f25e30/docs/r1/PLAN.md#10-open-decisions
