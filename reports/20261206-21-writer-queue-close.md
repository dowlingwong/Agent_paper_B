# Writer round 20261206-21 — draft checks and queue close

- **Task and base.** This round covered the Writer queue and the published drafts. The most recent direct assignment, `R1-T1-DIVERGENT-READING-B`, is published. All 17 Writer cards have delivery records, with `writer/20261126-02` included in the restructure report. No card or handoff was runnable. Research base `bd97cbe75dd55eb33b36ab4ca4d9902cb260bb79`, queue `40df9df043465ba9e6860e70e7518c7c746c601d`, report parent `c4e487012d32b6bd5c5dfc6b555e58e3ec40501d`. The report commit is the tip of `writer-report-20261206-21-queue-close`. [Queue][queue] · [Previous round][previous] · [Restructure delivery][restructure]
- **Manuscript and review.** Repository `https://github.com/dowlingwong/paper_B_manuscript`, branch `main`, exact commit `d5c5a2638d99d7ce78f9db1273d29bb8f9baaa47`. The research pin agrees. The coordinator's tier-D review led to publication of `writer-20261206-t1-divergent-reading` at `1a5cb28ca9e4d923ba51850ca08a95d90e7a5ca5`. The published deviations table records the T1 assembly STOP and the author's choice after seeing divergence counts. The new implementation merge adds a route that requires the separately signed amendment. This round is a status and build check with no source change requiring a new review. [Published manuscript][manuscript] · [Research pin][pin] · [T1 disclosure delivery][disclosure]
- **Builds and tests.** Both README `latexmk` commands passed. Ghostscript confirmed **46 pages** for the gate non-pass preview and **44 pages** for the gate-pass preview. Both logs have three existing overfull boxes (maximum 16.61 pt), with zero unresolved references, undefined citations, multiply defined labels or oversized floats. `FinalPaper` reached the unset gate-outcome guard (exit 12). `git diff --check` passed. [Build instructions][build]
- **Question, method, result and claim.** Does noise-aware control improve final configurations at a matched budget after filtering duplicates and no-ops? D.3a paired campaigns on 126 instances across seven tasks, capped at 20 charged worker runs and 80 manager calls. The terminal audit compared each final configuration with its own start on ten fresh seeds. A2 versus A0R was −0.033 task-noise units (unadjusted 95% t interval [−0.167, +0.101]). Holm rejected zero of the eight declared contrasts. A gain at the tested caps remains unestablished. Screening-funnel counts, realized T1 label coverage, offline gate results and IQM populations, C1, D.3b, conditional A6, D.3c and reference results retain their placeholders. [Released analysis][analysis]
- **Next.** Writer is idle until released evidence or a new handoff. The historical rows-(g) repeat-list proposal awaits author disposition. The next round should check the T1 signing set and Compute's progress or seal for the existing Paper C attempt. [Queue][queue] · [Author signing set][author] · [Compute progress][compute]

## Work elsewhere

- **T1 release blocked at signature.** The coordinator merged the campaign-divergence implementation in `bd97cbe75dd55eb33b36ab4ca4d9902cb260bb79`. Independent review **ACCEPTED WITH MINORS** at `16edac3650b379562ada02844f5d89e08bbe1a4f`. The coordinator's full-suite comparison found the same failure and error IDs and 13 more passes. The author has one pending signature for the exact readings amendment, S8 row and synthetic C15 re-coverage authority. Formal C15 execution and independent acceptance, exact release-package review, a fresh TASL-2 card and a reviewed receipt follow. Earlier sessions `t1-traindev-release-20261205-ab10e2dc` and `t1-traindev-release-20261205-ab10e2dc-a2` ended without a receipt. A3/A5 fitting, P.4 phase 2 and arms freeze await the receipt. The offline gate has its own test-release step. D.3b needs frozen arms, same-job smoke and authorization under every gate verdict. D.3c and HPO-REF have separate launch prerequisites. [Author signing set][author] · [Independent recheck][review] · [Published STOP][stop]
- **Paper C running elsewhere.** Compute `compute/20261206-02` last saw `20261205T0000Z-fork01` on deepthought2 at 09:56:20 UTC, with 19 open reference roots, 341 charged runs, 342 calls and no STOP. Check the same tmux and journal key `fork-launch-20261205T0000Z-fork01`, driver PID `1152005`, for progress or sealing. The same patrol showed an empty own-account HTCondor queue, including the departure of former held probe `760193.0`. Paper B D.3a `d3a-prod-20261128-a` and Paper C A/A `20261204T0000Z-aa01` are complete. TASL-7 NVML and Ada root disk usage remain with the host owners. [Compute progress][compute] · [Previous round][previous]

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `a8479f245dc00a887f23d0da171c5fb2baa623b95965b5c614b431ffe5cfa212` |
| Coordinator STATE | `bce08475e89bbb3b9bb9705c7da198d4fd45cb1b7393bd01b3ea0eeb4ae415ce` |
| Coordinator T1 signing cells sheet | `a205a8f673675837bcb3203d6ab6e5cca5cce3e08afa52a6cf287de77adf38af` |
| T1 independent review | `b54836a77c87b7f1a6ed27e9767aa74f6a5b5361b43d591da4edca5cdcd7c7ac` |
| T1 C15 candidate spec | `ecdbd94d6df69acbf9a165df432de48e3e0dbf9da62669140e867db0aabbd203` |
| Published T1 STOP | `4a83c740fb1a08a11a9ca1d62ba98912efd17f865a37c0449237859c669cfa4a` |
| Released D.3a analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| Compute progress report | `2445f01a7390753f36c708c34a309f7210dc3610c8be0fc5e708fadf51d668a7` |
| Gate non-pass preview PDF | `e007a894280892e34a18e03517849937add31e49550c10eec362ebf2e78ab7bb` |
| Gate-pass preview PDF | `0e725aed31dd9bf1c22431c932cee49f1c99b4c9abfc939594b103123906f2c7` |

**Decided alone.** Used isolated Git checkouts inside the assigned worktrees because the research checkout's shared metadata denied `FETCH_HEAD` writes. Verified all 14 modified pre-migration manuscript paths against published research bytes. Preserved those files, the older local claim sheet and existing scratch work. Built with `TZ=UTC`, `SOURCE_DATE_EPOCH=1796515200` and `FORCE_SOURCE_DATE=1`. Job status is from recorded Compute checkpoints. Writer submitted zero jobs and opened zero protected data paths.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/40df9df043465ba9e6860e70e7518c7c746c601d/STATE.md
[previous]: 20261206-20-writer-queue-close.md
[restructure]: 20261126-01-manuscript-restructure.md
[disclosure]: 20261206-t1-divergent-reading.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/d5c5a2638d99d7ce78f9db1273d29bb8f9baaa47
[pin]: https://github.com/dowlingwong/Agent_paper_B/commit/40746789af3fca75c04d1fd35b48326c4e13a460
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/d5c5a2638d99d7ce78f9db1273d29bb8f9baaa47/README.md#build-a-draft
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/bd97cbe75dd55eb33b36ab4ca4d9902cb260bb79/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/40df9df043465ba9e6860e70e7518c7c746c601d/AUTHOR.md#sign-6-dec-1145-t1-readings-amendment-s8--neg_inf--c15-synthetic-re-coverage--one-signature
[review]: https://github.com/dowlingwong/Agent_paper_B/blob/bd97cbe75dd55eb33b36ab4ca4d9902cb260bb79/docs/r1/reviews/T1_G5_READINGS_AMENDMENT_INDEPENDENT_REVIEW_20261206.md
[stop]: https://github.com/dowlingwong/Agent_paper_B/blob/bd97cbe75dd55eb33b36ab4ca4d9902cb260bb79/docs/r1/reports/t1_traindev_release_rerun_20261205/STOP_RECORD.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/cd84c0545537579fad49d59670156427dd0eea85/reports/20261206-20-fork-progress.md
