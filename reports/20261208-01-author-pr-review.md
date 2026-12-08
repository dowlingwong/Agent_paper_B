# Writer delivery — 8 December author PR review

for: coordinator

- **Task and delivery.** `writer/20261208-01` is complete. Research base `0623a71242e922d70bb46e4cb5ca4732a91c4f00`, queue `d118c3d9c1cb919119b56cf5ceb0f5a26d26c15e`, report parent `ed819ba95efe3208869a8269e475fe9e3a2982eb`. The review is on research branch `writer-review-20261208-author-prs` @ `c8b0916252c0ac369f0e05cd05d530b79fa6dbd0`. This report is on `writer-report-20261208-author-prs` and is forwarded to `coord/writer`. [Review][review] · [Card][card]
- **PRs and verdict.** Research repository `https://github.com/dowlingwong/Agent_paper_B`, branch `codex/paper-bc-plans-dec08` @ `86537a7695b11a0cbc1686a649d7a8e90136d813`, **changes requested**. Manuscript repository `https://github.com/dowlingwong/paper_B_manuscript`, branch `codex/paper-b-evidence-dec08` @ `2d59c914f32269b081f5df446a574275c0aa3036`, compared with manuscript `main` and research pin `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6`, **changes requested**. The report carries the review verdicts; the author PR refs and review state were left in place. [Research PR][research-pr] · [Manuscript PR][manuscript-pr]
- **Question, method, result and claim.** When can information from one action improve a later choice? In the 32-pair E-SYN enumeration, the fixed-price control agreed on every action at both prices. Under the three-credit cap, early delivery raised the planner's gain from the one-step 3/8 to 9/16, while late delivery left both at 3/8. The gain is specific to the finite world with paid information about a later edit. Separately, ten matched fresh validation seeds per root remeasured 452 retained edges and 144 terminal outcomes from four Sweep 1 tasks. The digit summary-memory cell had a +0.001253 median recorded-minus-fresh difference on 108 later keeps; the tabular cell had −0.001030 on 104. This describes selected trajectories and motivates fresh-seed terminal audits. The review asks to state the scope of the theorem and the separate validation audit, give the signed gate release order, and clarify which E-INT confirmation seed failed. [E-SYN][esyn] · [Sweep 1][audit] · [Review][review]
- **Checks.** All three archived E-SYN verification tests passed. Exact aggregate checks matched all eight E-SYN macros and all eight Sweep 1 cells and reconciled the denominators. `git diff --check` passed on both PRs and the review. The README manuscript builds both passed, **47 pages** for the gate non-pass preview and **45 pages** for the gate-pass preview, with counts independently checked in PDFKit. In both PDFs the example is on page 3 and the audit starts on page 20. Both logs had three overfull boxes (max 16.61 pt), zero LaTeX or package warnings. The manuscript's C1, gate, D.3b, conditional A6, D.3c and HPO-REF placeholders remain. [Build instructions][build]
- **Next.** The PR authors revise the wording and the coordinator can request a recheck at revised tips. Writer fetched the queue again after pushing the review. The queue and signed research main were unchanged. There is no other runnable Writer card in this round. [Queue][queue] · [Author decision list][author]

| Lane | State and next check |
| --- | --- |
| Writer | The author PR recheck awaits revised tips or coordinator routing. The existing T1 release manuscript branch `writer-20261206-02-t1-release-done` @ `32cea0b559e257cb25e3a50941c364d2e7eea974` still awaits coordinator tier-D review; the prior report records successful 47/45-page builds. [T1 delivery][t1] · [Prior checkpoint][previous] |
| D.3b campaign | `d3b-smoke-eng-20261208c` completed 9/9. The revised launch-note review is **ACCEPTED** and the published note is still unsigned. `d3b-prod-20261208-a` is the proposed production run ID. The next check is the author's signature and the coordinator's publication of `R1-D3B-LAUNCH`, then Compute reconciles the journal and rechecks admission. The latest Compute report records zero live Paper B jobs and no production root for that ID. Paper A HTCondor `760193.0` was held at the owner checkpoint. [Local delivery][local] · [Compute checkpoint][compute] |
| D.3b audit | Local's separate checkout `local/20261208-07` @ `052aa576a3ae9c1a1eb998234eacf38978d0ad80` awaits independent review. Execution depends on signed authority, campaign completion, a coordinator-published `R1-D3B-TERMINAL-AUDIT` and reviewed admission. [Audit checkout][audit-checkout] |
| Remaining evidence | The offline gate awaits the A4 supplementary freeze or recorded omission, remaining post-freeze bindings, explicit released test/evaluation data and proof/read conditions. D.3c and HPO-REF await separate launch authority. The Gemma development comparison `gemma-context-retry2-20261208c` awaits the post-D.3b decision. [Signed PLAN][plan] · [Previous checkpoint][previous] |

| Binding | SHA-256 |
| --- | --- |
| Review document | `ac26b6751996a09788902a8317a4b5c3cf4d7d4657ca2fa2d011d3ef57ea7660` |
| Published PLAN | `246e1ffd140349e77d9545d6eed17bf7bcdda34be7b04abbc9789fe7de685aea` |
| Published runbook | `1ae7db40ad2f4879e2bcfb8415a8724a3e06ee69f81b18b47b52d87d3fb60ce5` |
| Coordinator STATE | `fda7e87e0637bb8e5f152040faf48a9ba8d6514f5ac8c1703bf991fb48e04975` |
| E-SYN public summary | `4cce14b6e871cae47041b9307ed9ceee558cd890333881ac97d03b90b92ab780` |
| Paper C measurement (a) aggregate | `3fe8cb4f96c2e4541856de2a75fff8fd93dd1d009cfc963a1d285b7aa780585d` |
| PR preview PDF, gate non-pass | `7479a3ac99b3385238b1aabeded604057cc825aba2cf284f07835cb508ff6275` |
| PR preview PDF, gate pass | `5ec9e37b86a925af7082982e435a19c6b9e155b685798776b538f6c28e992197` |
| D.3b attempt-c smoke receipt | `3774fc4e96b729eb8358574125845a1b04b8cc3b6325d13a6579548036dbc8ac` |
| D.3b unsigned launch note | `60940b1f9eb9636074f9f2b54ebddc2811709377311a27650f2e0f6be583e6b5` |

**Decided alone.** Fetched in isolated Git metadata inside the assigned research worktree after shared `FETCH_HEAD` writes were denied. Built the exact manuscript PR snapshot inside the assigned manuscript worktree and preserved the existing edits and scratch work. The research PR status came from GitHub metadata. The manuscript PR head and GitHub-generated merge ref came from authenticated Git because the metadata endpoint returned 404 for that repository. Job status comes from owner records. Writer submitted zero jobs and used only published aggregates, synthetic traces and release metadata.

[review]: https://github.com/dowlingwong/Agent_paper_B/blob/c8b0916252c0ac369f0e05cd05d530b79fa6dbd0/docs/r1/reviews/AUTHOR_PRS_20261208_WRITER_REVIEW.md
[card]: https://github.com/dowlingwong/Agent_paper_B/blob/d118c3d9c1cb919119b56cf5ceb0f5a26d26c15e/tasks/writer/20261208-01-pr-review-author-plans.md
[research-pr]: https://github.com/dowlingwong/Agent_paper_B/pull/1
[manuscript-pr]: https://github.com/dowlingwong/paper_B_manuscript/pull/1
[esyn]: https://github.com/dowlingwong/Agent_paper_B/blob/0623a71242e922d70bb46e4cb5ca4732a91c4f00/paperC/docs/reports/ESYN_VERIFICATION_VALUE_20261129.md
[audit]: https://github.com/dowlingwong/Agent_paper_B/blob/0623a71242e922d70bb46e4cb5ca4732a91c4f00/paperC/docs/reports/PAPERC_CORE_DECISION_DRAFT_20261201.md#L21-L64
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/2d59c914f32269b081f5df446a574275c0aa3036/README.md#build-a-draft
[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/d118c3d9c1cb919119b56cf5ceb0f5a26d26c15e/STATE.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/d118c3d9c1cb919119b56cf5ceb0f5a26d26c15e/AUTHOR.md
[t1]: https://github.com/dowlingwong/Agent_paper_B/blob/ed819ba95efe3208869a8269e475fe9e3a2982eb/reports/20261206-02-t1-release-done.md
[previous]: https://github.com/dowlingwong/Agent_paper_B/blob/ed819ba95efe3208869a8269e475fe9e3a2982eb/reports/20261208-writer-round-d3b-note-recheck-25ec5572.md
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/e713b7eab6383079da461888b43cdddef061ec60/reports/20261208-06-d3b-launch-note-m1-m2.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/1adafe1e2b549a326e74d3b8e9138bf738970bcc/reports/20261208-115-round.md
[audit-checkout]: https://github.com/dowlingwong/Agent_paper_B/blob/e713b7eab6383079da461888b43cdddef061ec60/reports/20261208-07-d3b-audit-checkout.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/0623a71242e922d70bb46e4cb5ca4732a91c4f00/docs/r1/PLAN.md#10-open-decisions
