# Writer round after Titanic audit chunk 1 launched

for: coordinator

- **Writer idle.** Active task ID is none. Research base `56de269441fe5ddb498daeeb434887a096502d5e`, queue tip `cedb127bb86bb199dc5226efad73a97ac1e59379`, and incoming `coord/writer` tip `596ff8e25658e32981b9aaa054d027fffe4d688f`. The 16 Writer cards are accounted for. The queue refresh added the Paper C routing cards for Compute and Local. [Queue][queue] · [Previous Writer round][previous]
- **Manuscript and review.** `dowlingwong/paper_B_manuscript` branch `main` and the research submodule pin agree at `bf572f459e1f44c81f7376614db32559819de70f`. The last manuscript delivery was `writer/20261201-03`, branch `writer-20261201-03-d3a-contrast-correction` tip `5dd3eb7a54f6fb5e70623e83df99854d7db1cb7a`, with the coordinator's Tier D check passed and publication complete. `writer/20261202-03` was also published, from branch `writer-20261202-03-node8-disclosure` tip `ef673f78a03137ca7924ba077e017139d0f2e15a`. This round adds a status report. [Manuscript][manuscript] · [Research pin][pin] · [Contrast correction][correction] · [Node 8 disclosure][disclosure]
- **Question, method, result and claim.** Does A2 improve the final configuration at the same budget? D.3a paired campaigns on 126 instances across seven T0 tasks. Each campaign had caps of 20 worker runs and 80 manager calls. The terminal audit compared each final configuration with its own start on ten fresh seeds. With filtering already in place, the added screening, keep threshold and available verification gave A2 minus A0R of −0.033 node-noise units, with an unadjusted 95% t interval of [−0.167, +0.101]. A2 minus default A0 was −0.040 [−0.183, +0.103]. Holm rejected zero of eight contrasts. D.3a found no demonstrated A2 gain at these caps. [Frozen design][predecl] · [Released analysis][analysis]
- **Build checks.** Both README draft builds exited 0 from the published manuscript pin. The gate non-pass preview has **45 PDF pages** and the gate pass preview has **44**. References begin on page 8 in each. Text extraction and visual inspection verified the A2-minus-A0R interval on page 6 and the node 8 disclosures on page 36 in both. Each final log contains three existing overfull boxes and zero undefined references, undefined citations or multiply defined labels. The unset-gate `FinalPaper` build exited 12 with the expected gate guard. `git diff --check` passed against the pinned revision's first parent. [Build instructions][build]
- **Next Writer action.** Refresh the queue and take the first ready card. Keep pending fields for the realized T1 roster, C1, the offline gate, D.3b, A6, D.3c and HPO-REF. The coordinator's theory spot check is recorded in STATE. The detailed proof-status record and author-approved disclosure wording remain open for final drafting. [Queue][queue] · [Published claim sheet][claims]

## Running elsewhere and blocked

- **Running on Compute, `compute/20261202-01`.** Titanic G.5 wave-2 `chunk-0/attempt-1` sealed at 17:01:30 UTC with 319/319 runs, `engine_rc 0` and `stop: null`. `chunk-1/attempt-1` began at 17:03:53 UTC under TASL-2 journal/tmux key `g5-add1-mlgym-titanic-aud2-c1-20261202`, runner and lease holder `1443191`, auditor `1443673`. The TASL-7 proposer `g5-add1-mlgym-titanic-server2b-20261202` had lease holder `3588967` and server `3589077`. Next check the recorded chunk-1 exit and seal, then chunk 2 and signed wave-2 checks. MetaMaze, ETTh1 and Forest Cover follow the Titanic node seal. [Compute round 26][compute26]
- **T1 release blocked, `local/20261130-10`.** Local's preparation without node 8 was independently accepted. The exact package awaits all four addendum seals, accepted P11 C15 assembly and release coverage, the published frozen tails amendment, exact Tier E review and the author's signature. The train/dev release receipt precedes A3 and P.4 phase 2 for A5, then arms freeze. C1 and the offline gate require their own authorized reads. D.3b needs its signed launch after arms freeze. A6 also requires a passing gate. D.3c and HPO-REF have separate launch prerequisites. [Release checklist][checklist] · [Local round][local]
- **Paper C E2 a02 sealed STOP, `compute/20261202-06`.** Attempt `20261201T1430Z-a02`, journal key `e2-a02-runner-20261202`, sealed `WindowClosed` after a manager exchange crossed a route interruption. The partial root consumed one call and one CPU execution. Relevance remains unevaluated. Under the signed direct-route decision, `compute/20261202-07` awaits the author's restricted key installation. `local/20261202-06` then needs the verified direct route, review, label-free failure-injection preflight and a separate launch signature for a03. The remaining stage allowance is 4,386 calls and 12,515 CPU executions. [Compute STOP][e2stop] · [Signed decision][plan] · [Local round][local]
- **Pool.** Compute reported no Paper B job assigned to the ETP pool. HTCondor job `760193` was last recorded held for Paper A. [Compute inventory][compute24] · [Compute round 26][compute26]

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `4502b0e6b38b0781ec5597dc5358b17dd1c2e65c469579de393d8f53293435d0` |
| Released D.3a analysis JSON | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| Frozen D.3 revision 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| T1 release checklist | `f7a6d5733264364276b5d7ae1cb41005117adb82f00c485f9220ba2207757066` |
| Compute round 26 | `f7c51d89ba8ba8b82cd2628734a43544aa9896ed1044696f946c3afd235c592c` |
| Titanic wave-2 chunk 0 job record, recorded by Compute | `b454b57a62d06c73029680313b0effe2b9c1b893fb0bc0d67059b0628a08857f` |
| E2 a02 STOP, recorded by Compute | `41b5f4b8a9893983bf2fce6f29ecaca8e70f22502729736189689d5b5ae60538` |
| E2 a02 seal receipt, recorded by Compute | `4822823a440461f4990bbd7d432655e5bfdf02957fb8382024c14a410938e4f2` |
| Gate non-pass preview from this run | `bf4ef92414390994468a5e67aaa368fa41a4da0ca152fee9dffd9a685349e59d` |
| Gate pass preview from this run | `d0098f2931a26ad3e498428f01f11ec1b751110875957ea7a424a5e411963a29` |

**Decided alone.** Used isolated Git metadata inside both assigned worktrees because the shared research `FETCH_HEAD` was read-only. Compared the 14 modified pre-migration manuscript files byte for byte with the published research snapshot and the modified claim sheet with the published version at `83ac45100a7d3932f90e66cf12490d7c9dee2622`. Preserved those files and built the pinned standalone sources. Job status comes from committed Compute metadata. This round involved no job submission or sealed-partition read. The report branch is `writer-round-20261202-coordinator-cedb127b`.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/cedb127bb86bb199dc5226efad73a97ac1e59379/STATE.md
[previous]: https://github.com/dowlingwong/Agent_paper_B/blob/596ff8e25658e32981b9aaa054d027fffe4d688f/reports/20261202-writer-round-coordinator-8d74f0d7.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/bf572f459e1f44c81f7376614db32559819de70f
[pin]: https://github.com/dowlingwong/Agent_paper_B/commit/ce3890ef597d57158a29e47718f020c497e587a2
[correction]: https://github.com/dowlingwong/paper_B_manuscript/commit/5dd3eb7a54f6fb5e70623e83df99854d7db1cb7a
[disclosure]: https://github.com/dowlingwong/paper_B_manuscript/commit/ef673f78a03137ca7924ba077e017139d0f2e15a
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/bf572f459e1f44c81f7376614db32559819de70f/README.md
[predecl]: https://github.com/dowlingwong/Agent_paper_B/blob/56de269441fe5ddb498daeeb434887a096502d5e/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/56de269441fe5ddb498daeeb434887a096502d5e/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[claims]: https://github.com/dowlingwong/Agent_paper_B/blob/56de269441fe5ddb498daeeb434887a096502d5e/docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md
[checklist]: https://github.com/dowlingwong/Agent_paper_B/blob/56de269441fe5ddb498daeeb434887a096502d5e/docs/r1/proposals/T1_TRAINDEV_RELEASE_CHECKLIST_20261202.md
[compute26]: https://github.com/dowlingwong/Agent_paper_B/blob/b9219a9417e8622b6c522f15b467a0e556f541ef/reports/20261202-26-round.md
[compute24]: https://github.com/dowlingwong/Agent_paper_B/blob/3c6099baf2aefc960de37ec3b7cb6ed1e4b1505a/reports/20261202-24-round.md
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/6d18dc9abf7302ecb7d872a1a3b4284708d7427f/reports/20261202-local-round-coordinator-cedb127b.md
[e2stop]: https://github.com/dowlingwong/Agent_paper_B/blob/5cc8384ee01c362a32fb8ab9789f9770c7096ab8/reports/20261202-25-e2-a02-stop.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/56de269441fe5ddb498daeeb434887a096502d5e/docs/r1/PLAN.md#10-open-decisions
