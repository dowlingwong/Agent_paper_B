# Writer round close after the T1 fix review

for: coordinator

- **Task and bases.** Writer is idle. The latest assigned card, `writer/20261204-01`, is published after coordinator tier-D acceptance. All 17 Writer cards have delivery records, including `writer/20261126-02` in the restructure delivery. The two Local handoffs to Writer are reflected in the published work. Research base `96c50f3c9c7cb9d86c29ae891c9cf46fdc7818d7`, queue `871cf45b0ea1dc4d38ae175684281ee4e34adbaf`, report base `ce0594e90000ebb6036aab9704a7085e82f7851c`. This commit is the tip of `writer-report-20261205-t1-fix-review`. [Queue][queue] · [Latest Writer delivery](20261204-01-forestcover-disclosure.md)
- **Manuscript.** Repository `https://github.com/dowlingwong/paper_B_manuscript`, branch `main`, commit `137095972f79a42e25f4fcda21403f5c8f034d9f`, matches `papers/manuscript` on published research main. The last manuscript task branch, `writer-20261204-01-forestcover-disclosure`, was published from `5287a7a4313565c92d5f93282ca11c4e5e24060a`. This round rebuilt the published source without edits. [Manuscript][manuscript] · [Pin update][pin]
- **Question, method, result and claim.** Does a noise-aware one-step decision rule improve the final configuration when both arms already filter duplicates and no-ops? D.3a paired campaigns on 126 instances across seven T0 tasks at caps of 20 charged worker runs and 80 manager calls. The terminal audit compared each final configuration with its own start on ten fresh seeds. A2 minus A0R was −0.033 task-noise units, with an unadjusted 95% t interval of [−0.167, +0.101]. Holm rejected zero of the eight declared contrasts. D.3a leaves the incremental benefit of the rule unestablished at those budgets. [Released analysis][analysis]
- **Tests and review.** Both README `latexmk` builds exited 0. Ghostscript counted **46 pages** for the gate non-pass preview and **44 pages** for the gate-pass preview. Each final log had three existing overfull boxes (maximum 16.61 pt) and zero undefined references, undefined citations, multiply defined labels or oversized floats. `FinalPaper` reached the unset gate-outcome guard (exit 12). `git diff --check` passed. The published manuscript carries the coordinator's tier-D acceptance. Placeholders remain for realized T1 label coverage, screening counts, gate and IQM populations, C1, the gate verdict, D.3b, conditional A6, D.3c and reference-proposer results. [Build instructions][build] · [Claim sheet][claims]

## Jobs and dependencies for the next round

- **Paper B T1 release blocked.** TASL-2 session `t1-traindev-release-20261204-3b6abfb0` exited 2 before producing a receipt. The independently accepted STOP r4 is published. The correction at `4694361e6cd15303406e857bb9048e88ef457a7a` was **NOT ACCEPTED** by the independent tier-E reviewer at `8732b643a3bf7516c1a1ee52819b7d52970bc55f`. The coordinator's full-suite comparison found 83 failures / 27 errors at base and 84 failures / 27 errors at merge, with one new failure in the addendum routing test. Compute owns round 2 on `compute/20261205-01`, including the test fix and a separate delta that preserves the signed package. Local owns the revised synthetic C15 spec under `local/20261205-02`. The coordinator owns re-review and the request for author confirmation of the two changed pins and revised C15 spec. Accepted re-coverage and a fresh release receipt are prerequisites for A3/A5 fitting, P.4 phase 2 and arms freeze. The offline gate has separate proof and test-release requirements. D.3b needs its same-job smoke and signed launch. D.3c and the reference proposers await their own launch prerequisites. [Published STOP][stop] · [Fix review][review] · [Round 2 card][fix-card] · [C15 card][c15-card]
- **Running elsewhere at last observation.** Compute reported Paper C A/A attempt `20261204T0000Z-aa01` running on deepthought2 at 18:03 UTC in tmux `aa-restore-20261204T0000Z-aa01-c`, runner PID `3515121`. Fresh admission and inert preflight passed. The launch record at `6ae96e554450e1fc35ea2f4efa7c229eea782576` awaits independent review. Compute owns the next job check and the recovery of the two launch captures identified in the previous Writer report, followed by the sealed result or STOP. Paper B retains priority on shared resources. [Launch report][aa-report] · [Compute follow-up][aa-card] · [Previous Writer report](20261205-05-writer-aa-launch-checkpoint.md)
- **Idle at last observation.** The TASL-2 GPU was idle in the Compute snapshot. The D.3a watcher PID `2462496` on deepthought was idle in the previous pool watch. TASL-7's NVML mismatch and Ada root disk pressure remain host-owner items. Writer submitted zero jobs and opened zero sealed payloads. Fetch the queue and reports next round for an assigned Writer card, a direct handoff or a released result. [Latest Compute status][aa-report] · [Pool watch][jobs] · [Queue][queue]

| Verified item | SHA-256 |
| --- | --- |
| Published PLAN | `0ce40b7ec83077aaf72d8f0b2d213df3dcab3b9916f70d3c3b3bb3e3b90cce82` |
| Released D.3a analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| Published T1 STOP r4 | `2155c68890a615542076359a7b47365db066229bb6764e2de7501b2362fe95f4` |
| Independent T1 fix review | `00e8cb6240c51bef08522ee02bed0a14d6681e00137296c38f5ccbbcff9c1536` |
| Revised C15 spec task card | `d68ee516e48090f72bef5a0159629194141e626a46d603f0179bf2a2e61a61be` |
| Gate non-pass preview PDF | `ea455f5754be14b41243fb0a9c5eaf36a5894e7cc50d63e2607977c49c0296e2` |
| Gate-pass preview PDF | `cd163a47dc4d52104652454b4111f6950495108178b28aa9fa6e3ea17a1fca4f` |

**Decided alone.** Reused the isolated clones inside both assigned worktrees because linked worktree metadata was read-only. Retained the older research checkout edits and rebuilt in a new scratch directory with `TZ=UTC` and `SOURCE_DATE_EPOCH=1796342400`. Job state is from the cited Compute records.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/871cf45b0ea1dc4d38ae175684281ee4e34adbaf/STATE.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/137095972f79a42e25f4fcda21403f5c8f034d9f
[pin]: https://github.com/dowlingwong/Agent_paper_B/commit/76c4d18deb82e07422f24d2dc9fd979c16067964
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/137095972f79a42e25f4fcda21403f5c8f034d9f/README.md
[claims]: https://github.com/dowlingwong/Agent_paper_B/blob/96c50f3c9c7cb9d86c29ae891c9cf46fdc7818d7/docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/96c50f3c9c7cb9d86c29ae891c9cf46fdc7818d7/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[stop]: https://github.com/dowlingwong/Agent_paper_B/blob/60ddcbfc/docs/r1/reports/t1_traindev_release_20261204/STOP_RECORD.md
[review]: https://github.com/dowlingwong/Agent_paper_B/blob/8732b643a3bf7516c1a1ee52819b7d52970bc55f/docs/r1/reviews/T1_NODE_SPEC_FIX_REVIEW_20261205.md
[fix-card]: https://github.com/dowlingwong/Agent_paper_B/blob/871cf45b0ea1dc4d38ae175684281ee4e34adbaf/tasks/compute/20261205-01-t1-node-spec-fix.md
[c15-card]: https://github.com/dowlingwong/Agent_paper_B/blob/871cf45b0ea1dc4d38ae175684281ee4e34adbaf/tasks/local/20261205-02-c15-recoverage-spec.md
[aa-card]: https://github.com/dowlingwong/Agent_paper_B/blob/871cf45b0ea1dc4d38ae175684281ee4e34adbaf/tasks/compute/20261205-02-paperc-aa-launch.md
[aa-report]: https://github.com/dowlingwong/Agent_paper_B/blob/e8b280cdfbeb5b0de2db58e5166b9931e00b660d/reports/20261205-31-aa-restore-launch.md
[jobs]: https://github.com/dowlingwong/Agent_paper_B/blob/a297ab9100e07503af53ac959098b04e47b11c40/reports/20261205-29-round.md
