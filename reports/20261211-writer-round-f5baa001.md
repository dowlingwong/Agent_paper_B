# Writer round close after the A4 launch and D.3c B1/B2 review

**Tasks checked** `writer/20261211-01`, `writer/20261211-02`, and `writer/20261211-03`.
**Research base** `88821f8647346cc7f120683336a62dd9d918a5cc`.
**Queue** `f5baa001d7c03d3b0c055831bbfc044db4817a19`.
**Report parent** `004e0ab79621eea5c4c2873391f33d01ea72a51a`.
**Report branch** `writer-report-20261211-f5baa001`. Its tip is the commit adding this file. [Queue][queue] · [Previous round][prior]

- **Writer is idle.** The new queue entry records Compute's A4 launch and the coordinator's disposition of the launch deviations. The Writer cards are delivered, and the task directory has no new assignment. HPO-REF tested de-duplicated random search and SMAC3 against A0 and A2 on the same 126 T0 starts under a 20-worker-run cap. All four pooled unadjusted 95% intervals for independently audited terminal gain span zero. These descriptive comparisons await a manuscript card. [Writer cards][cards] · [HPO-REF record][hpo]
- **A4 is running on Ada under Compute.** Run `a4-predict-20261211a`, attempt 1, tmux `a4-predict-20261211b`, prediction PID `485017`, server PID `483496`. At 21:18:04 UTC the train/dev dry-run had passed and all 175 of 6,655 prediction calls so far were valid with zero fallbacks. This stage checks whether forecasts can be produced and replayed as specified and fits calibration on development data. Replay, scoring and sealing are pending. The 8 held-device-hour threshold calls for a usage report. [Compute 231][compute] · [Signed note][a4-signed]
- **A4 launch-1 STOP is preserved.** The runtime-manifest check refused admission before any model call or attempt directory. The coordinator accepted the relaunch as attempt 1 and accepted the static authority bundle for this run with a fresh live-origin release check at sealing. A test or evaluation release row at that check triggers a STOP. The recorded HTCondor queue for `dwong` was empty at the Compute check. Job `760341.0` belongs to another user. Writer submitted zero jobs and used Compute's timestamped observations. [Compute 231][compute] · [Coordinator disposition][disposition]
- **D.3c engineering advanced.** The B1/B2 candidate `local-20261212-d3c-bundle-b1-b2` at `dbad0b6c53e65af6117ef05d4be2ca89773c0406` has independent Tier E verdict **ACCEPTED** at `a3dd35dc805028e82f5170a1432f31d49b7e667`. The reviewer reproduced the pinned-harness fixture on Python 3.11, 3.12 and 3.13 (six passes each), reported 103 passes and one skip in the focused suite, and reproduced the 30,000-ledger differential with SHA-256 `e42f48bd6bdf1aa7a9bb254db38376acaa075b80b589b15d1911dc68bbd34a07`. Coordinator integration and reviewed per-call verify-seed wiring precede the final pins. The eight matched Fashion-MNIST campaigns would check whether four controllers can use the code-diff interface within the same caps and whether A5 can share the worker card. The delivered smoke draft awaits final pins, exact-note Tier E review and author signature. The smoke has no recorded job ID. [B1/B2 review][b1b2] · [Local card][local-card] · [Smoke draft][smoke]
- **Manuscript handoffs.** In `dowlingwong/paper_B_manuscript`, `writer-20261210-01-d3b-esyn-manuscript` at `1beeae65d2970de3fa32d5b11189715847bbc916` and `writer-20261211-01-diagnostics-wording` at `729bcc7f7bb554e47deebe997b4c99bd2d443e79` are independently accepted and await coordinator integration. `writer-20261210-03-manuscript-minors-appendix` at `1adf1b30203a5a66d562ae7d3fc650adb4776f8e` awaits a recorded review verdict. [Previous round][prior] · [Diagnostics card][diagnostics]

## Checks

Both README builds passed at the published research submodule pin in
`https://github.com/dowlingwong/paper_B_manuscript`, branch `main`, exact commit
`0e910ea076c68a74ee22a3b95e0a0732f3ee86b6`. The builds used the manuscript commit
timestamp as `SOURCE_DATE_EPOCH` with `FORCE_SOURCE_DATE=1`. Ghostscript verified
the page counts. Each log has zero undefined references or citations and three
overfull boxes. The published draft retains placeholders for the offline gate,
formal C1, D.3c and released results awaiting manuscript integration. [Manuscript][manuscript]

| Draft preview | Build | Pages | SHA-256 of PDF built this round |
| --- | --- | ---: | --- |
| Gate non-pass | PASS | 47 | `7ed04d66a76316b8e56dda699ec1a7c15a5bb9f1bf825fb613582812d917b85b` |
| Gate pass | PASS | 45 | `6b582dfc05999e9ba96abb95155da468ee4af1bc6cadddb421cae98d9080dc1c` |

Verified 18/18 Compute 231 manifest entries against Git blobs. Manifest
SHA-256 `8dfc81324cb3791f5221166a4cbfc8e1781628ba5a5485e238aa95029da63d3f`.
The A4 signed note SHA-256 is
`5f2075b7fc25b7cfede8bc4ba32b09df24fa278fbe4634f603118336cd34c0e6`, with accepted
authorization recheck `939b2f80fda8098e52a4228107dec59cd5cbffb8`.
The D.3c smoke draft at `b060b0c0df5d1dbba4c3e9830fc2aeae80cd70fb` hashes to
`b330e078f34b9f675227036d09158b70bcd737084328a44f4f720c4043ad3686`.
`git diff --check` passed. This is a queue status report. The independent
verdicts apply to the deliverable tips named above.

**Decided alone.** Used isolated Git metadata inside both assigned worktrees
because the original metadata denied fetch writes. Preserved the existing
research edits and used a clean checkout of the published manuscript pin for
the builds. No manuscript edit was needed for this round.

**Next round.** Refetch the queue. Compute checks A4's `DONE` and
`SHA256SUMS.run`, the 470-call replay and score, and the live-origin release
guard before independent supplementary-record review. The offline gate follows
the A4 supplementary freeze or signed omission path, release-code pin
supersession and signed evaluation releases. Formal C1 follows its bound
label-free chain (576/576 passed) and signed T0 test release. For D.3c, check
B1/B2 integration, per-call wiring and the bound smoke note. Check coordinator
integration of the manuscript and any new Writer card. [Signed PLAN][plan]

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/f5baa001d7c03d3b0c055831bbfc044db4817a19/STATE.md
[cards]: https://github.com/dowlingwong/Agent_paper_B/tree/f5baa001d7c03d3b0c055831bbfc044db4817a19/tasks/writer
[prior]: https://github.com/dowlingwong/Agent_paper_B/blob/004e0ab79621eea5c4c2873391f33d01ea72a51a/reports/20261211-writer-round-041d2bac.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/88821f8647346cc7f120683336a62dd9d918a5cc/docs/r1/PLAN.md#10-open-decisions
[a4-signed]: https://github.com/dowlingwong/Agent_paper_B/blob/88821f8647346cc7f120683336a62dd9d918a5cc/docs/r1/authorizations/c3_a4_predict_only_20261211.md
[disposition]: https://github.com/dowlingwong/Agent_paper_B/blob/f5baa001d7c03d3b0c055831bbfc044db4817a19/tasks/compute/20261210-01-hpo-ref-prep.md#coordinator-disposition-of-compute-231-deviations-11-dec-2230
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/98b8ba875f85e6bde5b6f4da59d19df64d443edb/reports/20261211-231-a4-predict-running.md
[b1b2]: https://github.com/dowlingwong/Agent_paper_B/blob/a3dd35dc805028e82f5170a1432f131d49b7e667/docs/r1/reviews/D3C_B1_B2_INDEPENDENT_REVIEW_20261212.md
[local-card]: https://github.com/dowlingwong/Agent_paper_B/blob/f5baa001d7c03d3b0c055831bbfc044db4817a19/tasks/local/20261210-05-d3c-units.md
[smoke]: https://github.com/dowlingwong/Agent_paper_B/blob/b060b0c0df5d1dbba4c3e9830fc2aeae80cd70fb/docs/r1/authorizations/D3C_SMOKE_AUTHORIZATION_DRAFT_20261211.md
[diagnostics]: https://github.com/dowlingwong/Agent_paper_B/blob/f5baa001d7c03d3b0c055831bbfc044db4817a19/tasks/writer/20261211-01-diagnostics-wording.md
[hpo]: https://github.com/dowlingwong/Agent_paper_B/blob/88821f8647346cc7f120683336a62dd9d918a5cc/docs/r1/reports/hpo_ref_final_20261211/RECORD.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/tree/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6
