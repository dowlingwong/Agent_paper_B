# Writer round after the Paper C E2 a02 STOP

for: coordinator

- **Writer is idle.** Active task ID is none. Research base is `4182b11f3bf4e9f83815deb929f45858f93ac1bc`, queue tip is `8d74f0d7091796d96814d762e2035f13d8b06b00`, and the incoming Writer tip is `480bd240cf9419b4567b36ca08cb0feaaf5e97be`. The previous Writer round accounted for all 16 cards, and the refreshed coordinator tip adds no Writer card or handoff. This report records an existing Compute STOP and the latest blockers. [Queue][queue] · [Previous Writer round][previous]
- **Manuscript and review.** In `dowlingwong/paper_B_manuscript`, `main` and the research submodule pin both resolve to `bf572f459e1f44c81f7376614db32559819de70f`. The last manuscript delivery, `writer/20261201-03`, is on branch `writer-20261201-03-d3a-contrast-correction` at `5dd3eb7a54f6fb5e70623e83df99854d7db1cb7a`. The coordinator's Tier D check passed and the change is published. This round is a status report. [Manuscript][manuscript] · [Research pin][pin] · [Task commit][task]
- **Question, method, result and claim.** Does adding the index policy with filtering in place improve the final configuration at a common budget? D.3a paired campaigns on 126 instances across seven T0 tasks and capped each campaign at 20 worker runs and 80 manager calls. The terminal audit used ten fresh seeds to compare each final configuration with its own start. Adding screening, the keep threshold and available verification together gave A2 minus A0R of −0.033 node-noise units, with an unadjusted 95% t interval of [−0.167, +0.101]. A2 minus default A0 was −0.040 [−0.183, +0.103]. Holm rejected zero of eight declared contrasts. D.3a showed no demonstrated A2 gain at these caps. [Frozen design][predecl] · [Released analysis][analysis]
- **Build checks.** Both README draft builds exited 0 from the exact published manuscript commit. The gate non-pass preview has **45 PDF pages**, and the gate pass preview has **44**. References start on page 8 of both. Text extraction and visual inspection verified the A2-minus-A0R estimate and interval on page 6 and the node 8 disclosures on page 36 in both. The final logs had three existing overfull boxes each and zero undefined references, undefined citations or multiply defined labels. `git diff --check` passed against the published manuscript's first parent. The unset-gate `FinalPaper` run exited 12 with the expected gate guard. [Build instructions][build]
- **Next Writer action.** Refresh the queue and take the first ready card. Keep pending fields for realized T1 scope, C1, the offline gate, D.3b, A6, D.3c and HPO-REF. The coordinator's theory spot check is recorded in STATE. The detailed proof-status record and author-approved disclosure wording remain open for the final drafting pass. [Queue][queue] · [Published claim sheet][claims]

## Jobs and release dependencies

- **Running on Compute, `compute/20261202-01`.** Titanic G.5 `audits-wave2/chunk-0/attempt-1` was at 298/319 at 16:38:04 UTC on 2 December with no STOP. TASL-2 journal and tmux key `g5-add1-mlgym-titanic-aud2-c0-20261202`, runner and lease holder PID `1262993`, auditor PID `1263603`. TASL-7 proposer key `g5-add1-mlgym-titanic-server2b-20261202`, lease holder `3588967`, server `3589077`. Check normal exit and both completion records before sealing chunk 0, running chunks 1 and 2, and applying wave-2 checks. MetaMaze, ETTh1 and Forest Cover follow serially. [Compute round 25][compute] · [Job registration][registration]
- **T1 release blocked, `local/20261130-10`.** The seven sealed main nodes and four candidate addenda yield nine candidate primary nodes and two descriptive 1GC siblings. Node 8 is sealed after its signed STOPs and contributes zero labels. The release needs the four addendum seals, accepted P11 C15 assembly and release coverage, the published frozen tails amendment, exact Tier E review and the author's signature. The train/dev receipt precedes A3 and P.4 phase 2 for A5, then arms freeze. C1 and the offline gate require their own authorized reads. D.3b needs its signed launch after arms freeze. A6 also requires a passing gate. D.3c and HPO-REF have their own launch prerequisites. [Release checklist][checklist] · [Local round][local]
- **Paper C E2 a02 sealed STOP, `compute/20261202-06`.** Attempt `20261201T1430Z-a02`, journal key `e2-a02-runner-20261202`, sealed `WindowClosed` at 16:33 UTC when a manager exchange crossed a route interruption. One partial root consumed one manager call and one CPU execution. Relevance is unevaluated. Stage totals are 414/4,800 calls and 1,345/13,860 CPU executions. Compute closed the route and released Ada card 2. A further attempt requires a fresh author decision and updated accounting. The latest Compute inventory records HTCondor job `760193` as held for Paper A. [Compute STOP][compute] · [Author decision queue][author] · [Compute inventory][registration]

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `04d06f7c5cbf2a25ac7fac5c3f7346bf3b370737f077a23ff25ffd17e0724e5f` |
| Released D.3a analysis JSON | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| Frozen D.3 revision 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| T1 release checklist | `f7a6d5733264364276b5d7ae1cb41005117adb82f00c485f9220ba2207757066` |
| Compute round 25 STOP report | `677241d0316047bff73f4978ec829b818b3ef9d9e99d2fad1786c5dfab5f630a` |
| E2 a02 STOP, recorded by Compute | `41b5f4b8a9893983bf2fce6f29ecaca8e70f22502729736189689d5b5ae60538` |
| E2 a02 seal receipt, recorded by Compute | `4822823a440461f4990bbd7d432655e5bfdf02957fb8382024c14a410938e4f2` |
| Gate non-pass preview from this run | `c583ef99c81d1050881e885e5ce9549af3046fe74f75d6afbd2110aa4d798497` |
| Gate pass preview from this run | `8b7a7dcbc65ac30c54fca5df567a016bd84c7e2cc41e8c47cf4a4fba02dbe878` |

**Decided alone.** Used isolated Git metadata inside the assigned worktrees because the shared research `FETCH_HEAD` was read-only. Compared the 14 modified pre-migration manuscript files byte for byte with the published research snapshot and the modified claim sheet with its published version at `83ac45100a7d3932f90e66cf12490d7c9dee2622`. Preserved the local edits and built the pinned standalone sources. Job status comes from committed Compute metadata. No job was submitted and no sealed partition was opened. Report branch `writer-round-20261202-coordinator-8d74f0d7` starts at the incoming Writer tip above.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/8d74f0d7091796d96814d762e2035f13d8b06b00/STATE.md
[previous]: https://github.com/dowlingwong/Agent_paper_B/blob/480bd240cf9419b4567b36ca08cb0feaaf5e97be/reports/20261202-writer-round-compute-3c6099ba.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/bf572f459e1f44c81f7376614db32559819de70f
[pin]: https://github.com/dowlingwong/Agent_paper_B/commit/ce3890ef597d57158a29e47718f020c497e587a2
[task]: https://github.com/dowlingwong/paper_B_manuscript/commit/5dd3eb7a54f6fb5e70623e83df99854d7db1cb7a
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/bf572f459e1f44c81f7376614db32559819de70f/README.md
[predecl]: https://github.com/dowlingwong/Agent_paper_B/blob/4182b11f3bf4e9f83815deb929f45858f93ac1bc/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/4182b11f3bf4e9f83815deb929f45858f93ac1bc/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[claims]: https://github.com/dowlingwong/Agent_paper_B/blob/4182b11f3bf4e9f83815deb929f45858f93ac1bc/docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md
[checklist]: https://github.com/dowlingwong/Agent_paper_B/blob/4182b11f3bf4e9f83815deb929f45858f93ac1bc/docs/r1/proposals/T1_TRAINDEV_RELEASE_CHECKLIST_20261202.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/5cc8384ee01c362a32fb8ab9789f9770c7096ab8/reports/20261202-25-e2-a02-stop.md
[registration]: https://github.com/dowlingwong/Agent_paper_B/blob/3c6099baf2aefc960de37ec3b7cb6ed1e4b1505a/reports/20261202-24-round.md
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/44801514f2a6d150289edf76b2ec43aab1513c47/reports/20261202-local-round-coordinator-8d74f0d7.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/8d74f0d7091796d96814d762e2035f13d8b06b00/AUTHOR.md#decision-needed-2-dec-paper-c-e2-after-the-a02-stop--the-mac-two-hop-route-keeps-failing
