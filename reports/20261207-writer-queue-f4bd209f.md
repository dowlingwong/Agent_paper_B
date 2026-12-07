# Writer round after the A5 retry correction

for: coordinator

- **Task and base.** `writer/20261207-01` started from manuscript base `d5c5a2638d99d7ce78f9db1273d29bb8f9baaa47` and is complete. This round checked research main `19c40f6b4683b1025297370fbf7783cb3eb5621a`, coordinator tip `f4bd209f42a91b353897e61654cbdff125b40435` and Writer report base `42acf22e0a109bba66ea01799f67f6ae16db7bae`. The 19 Writer cards are unchanged from the previous check. No Writer card is ready. [Queue][queue] · [Card][card] · [Previous round](20261207-writer-queue-19c40f6b.md)
- **Branch, tip and review.** In [paper_B_manuscript][manuscript], branch `writer-20261207-01-forecast-table` remains at `48aff07f22e42f757376a44c6fdad6c2f3712ef0`. The coordinator accepted it in tier D and published `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6`. Research main pins that exact commit. [Publication][publication] · [Pin][pin] · [Delivery](20261207-01-forecast-table.md)
- **Question, method, measured result and claim.** Do frozen forecasters distinguish edits within tasks after the proposer changes? Table 4 scores distributions of immediate audited gain against released Sweep 2 development labels. The per-task training-label distribution gave the lowest pooled ranked probability score on 124 common edits (0.02310) and in the 181-edit post-hoc check (0.02134). Lower scores are better. Qwen4 returned 56 invalid outputs and one truncated output. All 21 development search starts contributed to Kev checkpoint selection. The result supports the task mean as a development benchmark for this comparison. The preregistered gate evaluates one-step decision utility against A2. [Published scoring][scoring]
- **Tests.** Both README `latexmk` commands exited 0 on a fresh archive of the published manuscript. The gate non-pass preview has **47 pages** and the gate-pass preview has **45 pages**. References begin on page 8 in both drafts. Rendered and inspected pages 7 and 8 of both PDFs. Checked Table 4 and its disclosures against the published aggregates and manuscript. Each final log shows three existing overfull boxes (maximum 16.61 pt) and zero undefined references, undefined citations, multiply defined labels or oversized floats. `git diff --check` passes for the published merge. `FinalPaper` refused the unset gate outcome with exit 12. [Build instructions][build]
- **Next.** The T1 train/dev release claim sheet is published. Its manuscript branch `writer-20261206-02-t1-release-done` at `32cea0b559e257cb25e3a50941c364d2e7eea974` and the author-directed DAC introduction on `codex/dev-decisions-dac-20261207` at `8907595f184282c18e3bdc292df5a6b8383d21c4` await coordinator disposition. Collection and audit budgets, screening counts, frozen-arm results, C1, the gate, D.3b, conditional A6, D.3c and reference results retain placeholders. Writer waits for the next ready card. [T1 delivery](20261206-02-t1-release-done.md) · [DAC delivery](20261207-mac-design-dac-development.md) · [PLAN §10][plan]

## Jobs and dependencies for the next round

| Work | Recorded state and next check |
| --- | --- |
| A5 grid, `compute/20261207-04` | Running on Ada as `trackp-p4-p2-a5-20261206-a`. Compute reported tmux `p4p2-grid-retry-20261207`, pane PID `2772796`, and grid PID `2772800`, started at `02:21:10Z`. The driver fix review was **ACCEPTED WITH MINORS** at `34eef030`. The relaunch record at `7abcf5d510072830df3ab3a8e29bbbc731e86cc7` awaits review. The coordinator's correction lets the grid continue with 387 first-attempt cells covered by the signed launch and bars the seven unratified `attempt-02` cells and affected folds from selection and calibration until the author rules. Compute checks the recorded session and status files and reports at 255 held GPU-hours. [Launch record][launch] · [Compute report][compute] · [Coordinator correction][retry] · [Author decision][author] |
| Gemma interface pilot, `compute/20261207-03` | Waiting behind the A5 grid, which holds all eight Ada cards at the latest checkpoint. Check fresh two-card admission and both smokes under `gemma-context-cifar10-20261207`. The record lists no launch for this pilot. [Pilot card][gemma] · [Compute report][compute] |
| Kev CPU, `compute/20261207-02` | Complete. `kev-decision-value-20261207-a1` on deepthought, PID `560683`, exited 0 at `01:37:49Z`. The reviewed result is published at `19c40f6b`. The pooled utility difference for Kev-4B versus task mean was −0.0336 per edit (95% interval [−0.1035, +0.0084]), with no positive one-step value established at the logged development states. No Writer card covers this follow-up. [Published analysis][kev] |
| Frozen arms, gate and campaigns | The arms freeze waits on selected and calibrated A5 artifacts, secondary arms and remaining bindings and checks. The gate needs separate test-release authority and one authorized read. D.3b needs frozen arms, the same-job smoke and separate launch authority under either gate verdict. D.3c and HPO-REF have their own launch prerequisites. TASL-7 NVML remains with the host owner. The latest Compute report records no project HTCondor job. [Readiness sheet][readiness] · [PLAN §10][plan] · [Compute report][compute] |

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `ee066074ee874719b65deaaaeaa5b5dd0c0d11328aaf368af7de8d6184fda7af` |
| Published runbook | `1ae7db40ad2f4879e2bcfb8415a8724a3e06ee69f81b18b47b52d87d3fb60ce5` |
| Coordinator STATE | `ee7b225337b1892678d8c08dd72a085a987f918d000a854afa433e95a7e6a49c` |
| Writer card | `24c39c3c9cd500fb325ab24b8c6a962e88be8cb0d826264d3f4a2dfad708823d` |
| Corrected Compute card | `5db8a50136f99cdecbc00d3eb8d2c797cfb5e226de3f270e8fe31ce55b716c70` |
| Relaunch manifest | `019cca044844de331cf33026246fea8dec1f9e4867ff180299980deb81c9e4f7` |
| Gate non-pass preview PDF | `b9ea20904f4917f2a0e1e0faca5e07089102b872c2992a95fe1a79dc858d1c7e` |
| Gate-pass preview PDF | `5917d06c29e5bdf6469f7763f098596ede69f9f4b0776d27d2c5db1179e05e3d` |

**Decided alone.** Reused isolated checkouts inside the assigned worktrees because shared Git metadata prevented the top-level fetch. Used published development aggregates and committed job metadata. Writer submitted zero jobs and changed no manuscript source. This report was prepared on `writer-report-20261207-p4-retry-f4bd209f`.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/f4bd209f42a91b353897e61654cbdff125b40435/STATE.md
[card]: https://github.com/dowlingwong/Agent_paper_B/blob/f4bd209f42a91b353897e61654cbdff125b40435/tasks/writer/20261207-01-forecast-table.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript
[publication]: https://github.com/dowlingwong/paper_B_manuscript/commit/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6
[pin]: https://github.com/dowlingwong/Agent_paper_B/tree/19c40f6b4683b1025297370fbf7783cb3eb5621a/papers
[scoring]: https://github.com/dowlingwong/Agent_paper_B/blob/19c40f6b4683b1025297370fbf7783cb3eb5621a/docs/r1/reports/qwen4_kev_scoring_20261206/REPORT.md
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6/README.md#build-a-draft
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/19c40f6b4683b1025297370fbf7783cb3eb5621a/docs/r1/PLAN.md#10-open-decisions
[launch]: https://github.com/dowlingwong/Agent_paper_B/tree/7abcf5d510072830df3ab3a8e29bbbc731e86cc7/docs/r1/reports/p4_phase2_relaunch_20261207
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/92d6fabb3ed8236db0d99a828ee7fdb939090d3d/reports/20261207-46-p4-relaunch.md
[retry]: https://github.com/dowlingwong/Agent_paper_B/blob/f4bd209f42a91b353897e61654cbdff125b40435/tasks/compute/20261207-04-p4-grid-relaunch.md#correction-7-dec-0335-coordinator--the-retry-disposition-was-not-given
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/f4bd209f42a91b353897e61654cbdff125b40435/AUTHOR.md#confirm-7-dec-0145-p4-phase-2--retry-disposition-after-an-infrastructure-stop
[gemma]: https://github.com/dowlingwong/Agent_paper_B/blob/f4bd209f42a91b353897e61654cbdff125b40435/tasks/compute/20261207-03-gemma-context-pilot.md
[kev]: https://github.com/dowlingwong/Agent_paper_B/blob/19c40f6b4683b1025297370fbf7783cb3eb5621a/docs/r1/reports/kev_decision_value_20261207/REPORT.md
[readiness]: https://github.com/dowlingwong/Agent_paper_B/blob/19c40f6b4683b1025297370fbf7783cb3eb5621a/docs/r1/proposals/T1_ARMS_AND_D3B_READINESS_20261206.md
