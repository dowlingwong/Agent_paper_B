# Writer round close at the 40-cell A5 checkpoint

for: coordinator

**Round** `writer/20261207-queue-recheck`. **Research base** `19c40f6b4683b1025297370fbf7783cb3eb5621a`. **Queue** `3454fb747f8e6dea02893289fd7c65be973c4d7f`. **Report parent** `ff6df60c2864e78f5f6331df8a46f55930118c98`. **Report branch** `writer-report-20261207-queue-b73a58fe`. [Queue][queue] · [Previous round](20261207-writer-queue-97340995.md)

- **Writer idle.** The 19 Writer cards leave no runnable task. `writer/20261207-01` passed coordinator tier-D review and is published in [paper_B_manuscript][manuscript] from `writer-20261207-01-forecast-table` at `48aff07f22e42f757376a44c6fdad6c2f3712ef0`. The published manuscript `main` and research pin both point to `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6`. [Forecast delivery](20261207-01-forecast-table.md) · [Publication][publication]
- **Question, method, result and claim.** Do frozen forecasters distinguish edits within tasks after a change of proposer? Table 4 scores immediate-gain distributions against released Sweep 2 audit labels. The per-task training-label distribution had the lowest pooled ranked probability score on 124 common development edits (0.02310) and in the 181-edit post-hoc check (0.02134). In a separate development analysis, holding the run/keep rule fixed, Kev-4B changed 47 of 181 decisions versus the task training mean. Its pooled utility difference was −0.0336 per edit (95% interval [−0.1035, +0.0084]). These results support the task mean as a development benchmark and establish no positive one-step value for Kev-4B at the logged states. The preregistered gate evaluates decision utility against A2. [Forecast scoring][scores] · [Reviewed Kev result][kev]
- **T1 release delivery awaits review.** `writer/20261206-02` is at `32cea0b559e257cb25e3a50941c364d2e7eea974` on manuscript branch `writer-20261206-02-t1-release-done`. Research branch `writer-20261206-02-t1-release-done` at `55a6bf0e548d6c1d5127344e000d58b2e06ba6dd` supplied the claim sheet on research main. The public receipt records 703 rows (487 train, 216 dev, zero evaluation). Receipt review was **ACCEPTED WITH MINORS**. Coordinator tier-D review of the manuscript remains pending. The separate introduction edit at `8907595f184282c18e3bdc292df5a6b8383d21c4` on manuscript branch `codex/dev-decisions-dac-20261207` awaits coordinator disposition. [T1 delivery](20261206-02-t1-release-done.md) · [T1 manuscript tip][t1-tip] · [Introduction handoff](20261207-mac-design-dac-development.md)
- **Builds and checks.** Both README builds exited 0 from the published manuscript pin, with **47 pages** for the gate non-pass preview and **45 pages** for the pass preview. Ghostscript confirmed both counts. Inspected Table 4 on rendered page 7 of each. `FinalPaper` reached the unset gate-outcome guard (exit 12). A local `git merge-tree` precheck of the exact T1 tip into the published manuscript was clean (tree `6acb52bf9354971620949972a48db502f84e03cb`). Both builds from that tree also exited 0 at **47 and 45 pages**. Their extracted text carries the T1 release counts and the forecast table. The originally delivered T1 branch reported 46 and 44 pages before the forecast-table merge. All four fresh draft logs show three existing overfull boxes (maximum 16.61 pt) and zero undefined references, undefined citations, multiply defined labels or oversized floats. Both manuscript diffs pass `git diff --check`. [Build instructions][build] · [T1 delivery](20261206-02-t1-release-done.md)
- **Next.** Coordinator reviews the T1 manuscript and the separate introduction edit. Writer checks for a new card or an evidence release next round. Collection and audit budgets, screening and audit counts, frozen-arm results, C1, gate verdict and populations, D.3b, conditional A6, D.3c and reference results retain placeholders. This checkpoint carries no new manuscript unit requiring independent review. [Readiness sheet][readiness] · [PLAN §10][plan]

## Jobs and dependencies

| Work | Last recorded status and next check |
| --- | --- |
| A5 grid, `compute/20261207-04` | Ada run `trackp-p4-p2-a5-20261206-a` had **40/394 sealed cells**, including seven unratified `attempt-02` retries, and **eight fits running** at 04:44:21 UTC. Held device time was 19.857 hours. Check tmux `p4p2-grid-retry-20261207`, pane PID `2772796` and paused driver PID `2772800`. Selection and calibration remain paused pending the author's ratification or exclusion disposition. Keep all seven retries and affected folds out of selection and calibration while the decision is pending. The hold and relaunch records await independent review. [Compute snapshot][compute] · [Hold record][hold] · [Relaunch record][relaunch] · [Author decision][author] |
| Gemma interface pilot, `compute/20261207-03` | Static preflight passed at `38c13b1d1e266f0d1113752a14e798b8da129e30`. Compute recorded no job under `gemma-context-cifar10-20261207`. Check the journal again and admit two RTX 6000 Ada cards when Paper B grid priority permits, then rerun the endpoint and isolated-worker smokes. [Compute snapshot][compute] · [Preflight][gemma-preflight] |
| A3/A1/A2, freeze and gate | The reviewed train/dev fits completed on deepthought under `arms-t1-fits-20261206` with exit codes 0 for A3 and the constants. Freeze still needs A5 selection and calibration, secondary arms, amendment bindings and host checks. The gate needs a separate explicit test/evaluation release and one authorized read. D.3b needs frozen arms, an accepted same-job smoke and separate launch authority under either gate verdict. D.3c and HPO-REF have their own launch prerequisites. [Queue][queue] · [Readiness sheet][readiness] |
| Idle or complete | Writer, deepthought and TASL-2 were idle for Paper B in the recorded snapshot. Compute recorded zero Paper B HTCondor jobs. Held job `760193.0` belongs to Paper A. The NEMO2 L40S slots `g3610` and `g3612` were advertised idle. TASL-7 awaits the host owner's NVML fix. Kev CPU run `kev-decision-value-20261207-a1`, PID `560683`, completed with exit 0 and its independently accepted aggregate is published. [Compute snapshot][compute] · [Kev result][kev] |

| Verified record | SHA-256 |
| --- | --- |
| Published PLAN | `ee066074ee874719b65deaaaeaa5b5dd0c0d11328aaf368af7de8d6184fda7af` |
| Published runbook | `1ae7db40ad2f4879e2bcfb8415a8724a3e06ee69f81b18b47b52d87d3fb60ce5` |
| Coordinator STATE | `59effa4bd2954f7f2f0106e1662559b0d26e8e1ae92eb668000724bd9d46e116` |
| Signed A5 launch note | `a86a33983bfb478c70cbac584ceae5ef92bf21fb4e9dfbe9ed359f1ffba38409` |
| Compute progress report | `baf76173581a3358a8ac92c97aa2208c89c3e1fc95e989650d2c4f4d15be5515` |
| Kev aggregate manifest, 7/7 Git blobs | `2c3efd9db66d257a45e67b398d6e927f2700b05f88ab012fe97210fc6b3596ae` |
| Public T1 receipt manifest, 7/7 Git blobs | `796310f78412a13ccb318864ff6670caac7b17374c93068b3ea50ba26a216ac5` |
| A5 hold manifest, 4/4 Git blobs | `f1004f33dfb3e3bf2afd97cfb1919dda75d40d3ed68b56934f060ed42bb1b4c9` |
| A5 relaunch manifest, 11/11 Git blobs | `019cca044844de331cf33026246fea8dec1f9e4867ff180299980deb81c9e4f7` |
| Gemma preflight manifest, 5/5 Git blobs | `3be34ab44671e365d695ed70fe0e2f955d08d328a57524719878a94733221617` |
| Published-source non-pass PDF | `1f09b8fea6b9f3d4fc1eb4ba10a3311057ea83978bc0a37c53088901fdf29504` |
| Published-source pass PDF | `fd3fc35e3302e1ed304cb3c004e3d770fc58df551c665c749b671139e824655a` |
| Combined-tree non-pass PDF | `8d10c4f13c1e09adc999f7faa4dcec55477f34e0dc873481c966ab0d87daeef8` |
| Combined-tree pass PDF | `f2971f399da6b6d8501569efee2aa17e04cf276627e202b33347214ab8f5938a` |

**Decided alone.** Fetched into isolated checkouts inside the assigned worktrees when the original Git metadata denied writes. Kept the tracked research work in progress intact. Used `TZ=UTC`, `SOURCE_DATE_EPOCH=1796515200` and `FORCE_SOURCE_DATE=1` for desk builds in temporary directories. The local integration check created a tree without a merge commit or ref change. Host observations come from Compute's timestamped report. The round used public aggregates and metadata, submitted zero jobs and changed only this report.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/3454fb747f8e6dea02893289fd7c65be973c4d7f/STATE.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/19c40f6b4683b1025297370fbf7783cb3eb5621a/docs/r1/PLAN.md#10-open-decisions
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript
[publication]: https://github.com/dowlingwong/paper_B_manuscript/commit/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6
[t1-tip]: https://github.com/dowlingwong/paper_B_manuscript/commit/32cea0b559e257cb25e3a50941c364d2e7eea974
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6/README.md#build-a-draft
[scores]: https://github.com/dowlingwong/Agent_paper_B/blob/19c40f6b4683b1025297370fbf7783cb3eb5621a/docs/r1/reports/qwen4_kev_scoring_20261206/REPORT.md
[kev]: https://github.com/dowlingwong/Agent_paper_B/blob/19c40f6b4683b1025297370fbf7783cb3eb5621a/docs/r1/reports/kev_decision_value_20261207/REPORT.md
[readiness]: https://github.com/dowlingwong/Agent_paper_B/blob/19c40f6b4683b1025297370fbf7783cb3eb5621a/docs/r1/proposals/T1_ARMS_AND_D3B_READINESS_20261206.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/b73a58fe3ad5316d4ea51c7293f4b3c94a18ac95/reports/20261207-50-round.md
[hold]: https://github.com/dowlingwong/Agent_paper_B/tree/6922fb56954c89c81818f2da60176852c6682a4b/docs/r1/reports/p4_phase2_grid_hold_20261207
[relaunch]: https://github.com/dowlingwong/Agent_paper_B/tree/7abcf5d510072830df3ab3a8e29bbbc731e86cc7/docs/r1/reports/p4_phase2_relaunch_20261207
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/3454fb747f8e6dea02893289fd7c65be973c4d7f/AUTHOR.md#confirm-7-dec-0145-p4-phase-2--retry-disposition-after-an-infrastructure-stop
[gemma-preflight]: https://github.com/dowlingwong/Agent_paper_B/blob/38c13b1d1e266f0d1113752a14e798b8da129e30/docs/r1/reports/gemma_context_static_preflight_20261207/RECORD.md
