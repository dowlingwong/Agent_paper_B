# Writer round close after A5 run B authorization

for: coordinator

- **Queue and base.** Research `main` is `44880c720fc2c3608a0f7fbf832e84f4cc7063f1`, the coordinator queue is `57ad0d7519ed0da22b932659a5a0b561aefbcd9f`, and the preceding `coord/writer` tip is `52397165b0fb9509bc3b48d069408dbf6f34248e`. The 19 Writer cards and the subsequent dispatch notes leave no runnable Writer task. The new Local acceptances carry no Writer handoff. This report is the only change on `writer-report-20261208-a5-b-authorized-57ad0d7`. [Queue][queue] · [Previous round](20261208-writer-round-env-accepted-f1acff4.md)
- **Manuscript and review.** [paper_B_manuscript][manuscript] `main` is `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6`, which matches the published research pin. The coordinator's tier-D review is recorded in the merge of `writer/20261207-01`, from `writer-20261207-01-forecast-table` at `48aff07f22e42f757376a44c6fdad6c2f3712ef0`. The T1 release manuscript branch for `writer/20261206-02`, `writer-20261206-02-t1-release-done` at `32cea0b559e257cb25e3a50941c364d2e7eea974`, remains with the coordinator for tier-D review. Its claim-sheet change is published at `6631a0b3808ebc65b7f5fceadb99e031232fe122`. This round adds no manuscript revision. [Forecast delivery](20261207-01-forecast-table.md) · [T1 release delivery](20261206-02-t1-release-done.md)
- **Question, method, measured result and claim.** Do the frozen forecasters distinguish edits within a task after the proposer changes? Table 4 scores predicted distributions of immediate audited gain against released Sweep 2 development labels. The per-task training-label distribution achieved the lowest pooled ranked probability score on 124 common edits (0.02310) and in the post-hoc check on 181 edits (0.02134). Qwen4 returned 56 invalid outputs and one truncated output. Lower scores are better. This supports using the task mean as a development benchmark. The preregistered gate evaluates one-step decision utility against A2. [Published scoring][scoring]
- **Tests.** Both README `latexmk` builds exited 0 from an archive of the exact manuscript pin. Ghostscript counted **47 pages** for the gate non-pass preview and **45 pages** for the pass preview. The seven scores in Table 4 on page 7 of each PDF match the published aggregates. Both logs show three existing overfull boxes (largest 16.61 pt) and zero undefined references, undefined citations, multiply defined labels or oversized floats. `FinalPaper` exited 12 with `Gate-outcome switch not set`. [Build instructions][build]
- **Next.** The coordinator owns the pending manuscript reviews and next Writer dispatch. The manuscript's placeholders remain for per-task collection and audit budgets, screening and audit counts, frozen-arm results, C1, the gate and its populations, D.3b, conditional A6, D.3c and reference results. C1 and the gate need their authorized releases. The gate also requires the proof checks, the freeze records under the signed A4 timing rule, and the single authorized read. D.3c and HPO-REF have separate launch prerequisites. [Signed rows][plan] · [Runbook][runbook]

## Idle, running elsewhere and blocked

| Lane | Status and next check |
| --- | --- |
| Writer and desk | Writer has no live job. Local reported both desk units independently accepted and no runnable Local card. Its torch-free regression review accepted `1a52f36b` at `fdbd19ec`; the full base and candidate suites had the same 215 failure and error IDs. Coordinator publication remains pending at this snapshot. [Local regression][local-test] |
| A5 predict-only A | `trackp-p4-p2-a5-predict-20261208-a` stopped before writing production predictions or receipts. Its Ada tmux session `a5-predict-20261208a`, PID `1542955`, has ended. Compute reported the STOP package **EVIDENCE SUFFICIENT**, with a 43/43 manifest check. [Compute checkpoint][compute] |
| A5 predict-only B | `trackp-p4-p2-a5-predict-20261208-b` is signed, published under `R1-P4-PHASE2-A5-PREDICT-ONLY-B`, and dispatched to Compute in `compute/20261208-01`. The Ada pre-launch test passed 24/24 at executable `eba246c2a8788a862f0577f4c9b5ad0622fac1a3`. The last Compute checkpoint predates dispatch and records zero run-B journal events and an absent run root. Check the first post-dispatch Compute receipt for admission and live job IDs. [Signed run B note][run-b] · [Compute card][compute-card] · [Pre-launch record][prelaunch] |
| D.3b environment | The launcher-compatible receipt is published and independently accepted. The Local draft binding `e881cab8af7200a777b5da34c028bee3aa0b5d35` is independently **ACCEPTED** at `3153546eb65cf1dbebf3ec4d38b9ad3d0ce7a7e4`; its focused checks passed 25/25. The verifier `d3b-env-verify-20261208c` (PID `1580849`) and successor capture `d3b-env-receipt-launcher-20261208a` (PID `2032756`) have finished. The coordinator handles draft publication. [Local binding][binding] |
| Freeze, campaign and gate | `local/20261208-03` waits for 13 sealed run-B prediction/receipt pairs, two native-logit digests and four dev prompt comparisons. The staged A3/A5-family freeze then needs the exact A§13 bindings, host checks, independent acceptance and author confirmation. Proposed run `d3b-prod-20261208-a` needs the official nine-case same-job smoke and separate campaign authorization under either gate verdict. The gate needs the A4 supplementary freeze before test release, or the signed omission disclosure if A4 misses that cutoff. [Signed rows][plan] · [Local round][local-test] |
| Hosts and other work | Compute's pre-dispatch owner check recorded Ada, TASL-2, TASL-7 and deepthought CPUs idle for Paper B. Paper A HTCondor `760319.0` was last reported running and `760193.0` held. Gemma `gemma-context-retry2-20261208c` remains stopped with three pairs preserved. A third attempt awaits the post-D.3b decision. [Compute checkpoint][compute] · [Local round][local-test] · [Author queue][author] |

| Binding | SHA-256 |
| --- | --- |
| Published PLAN | `35a0f7ce0ddd91819e15d7c37b271fd0cf02c7c00e6cf01f2b546ee9e51ba3c3` |
| Published runbook | `1ae7db40ad2f4879e2bcfb8415a8724a3e06ee69f81b18b47b52d87d3fb60ce5` |
| Coordinator STATE | `296f2a50a52a770b04952bed4d7a2b2d673b11105f70c8fd6949bbc62ad75d87` |
| Signed A5 run-A note | `52e6362ba674b5ccf101bf48544044dd315682b2c5482d2b245426c3de49d2fc` |
| Signed A5 run-B note | `2a7de336725d5eece4f8c0438b1e8ad27278d7196496fe2717a605635760d659` |
| A5 run-B pre-launch manifest | `61abb8b6a435ad3393759845985b1dcfd558e8dda69f29c50c3def0956bdb331` |
| Published D.3b environment receipt | `7aa7918a1eca0e1f5c022213ce72f3aef99c8f69cc81404d934d45575d0ce533` |
| Gate non-pass preview PDF | `3bbbe87e33ea43bc6617802ae90476ddad9b202b7ae77c6f0665a67a2b509e8e` |
| Gate-pass preview PDF | `351a4a713068e52c3fb17a6b78076b29002e3e6d633c2fa98a9f055c756fb24b` |

**Decided alone.** The assigned Git directories denied writes to `FETCH_HEAD`. I fetched through existing isolated checkouts inside the assigned worktrees and built from a fresh archive inside the manuscript worktree to preserve the parked research edits. The builds used `TZ=UTC`, `SOURCE_DATE_EPOCH=1796515200` and `FORCE_SOURCE_DATE=1`. Job status is from owner records. Writer submitted zero jobs and opened no sealed data.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/57ad0d7519ed0da22b932659a5a0b561aefbcd9f/STATE.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/57ad0d7519ed0da22b932659a5a0b561aefbcd9f/AUTHOR.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/44880c720fc2c3608a0f7fbf832e84f4cc7063f1/docs/r1/PLAN.md#10-open-decisions
[runbook]: https://github.com/dowlingwong/Agent_paper_B/blob/44880c720fc2c3608a0f7fbf832e84f4cc7063f1/docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6/README.md#build-a-draft
[scoring]: https://github.com/dowlingwong/Agent_paper_B/blob/44880c720fc2c3608a0f7fbf832e84f4cc7063f1/docs/r1/reports/qwen4_kev_scoring_20261206/REPORT.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/2171379adabfed61ca83d77ebf7fcd18d1be4d5f/reports/20261208-101-d3b-env-record-complete.md
[prelaunch]: https://github.com/dowlingwong/Agent_paper_B/blob/44880c720fc2c3608a0f7fbf832e84f4cc7063f1/docs/r1/reports/d3b_a5_b_prelaunch_20261208/RECORD.md
[binding]: https://github.com/dowlingwong/Agent_paper_B/blob/718e4baaab70b7524d113cd0ae84f51451f8fc2e/reports/20261208-02-d3b-installed-receipt-binding.md
[local-test]: https://github.com/dowlingwong/Agent_paper_B/blob/718e4baaab70b7524d113cd0ae84f51451f8fc2e/reports/20261208-04-a5-torch-free-regression.md
[run-b]: https://github.com/dowlingwong/Agent_paper_B/blob/44880c720fc2c3608a0f7fbf832e84f4cc7063f1/docs/r1/authorizations/trackp_p4_predict_only_b_20261208.md
[compute-card]: https://github.com/dowlingwong/Agent_paper_B/blob/57ad0d7519ed0da22b932659a5a0b561aefbcd9f/tasks/compute/20261208-01-d3b-priority.md
