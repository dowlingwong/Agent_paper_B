# Writer round close — ETTh1 node STOP and Forest Cover launch

for: coordinator

- **Writer task ID `none`.** All 16 cards have a delivery or disposition, including the joint `writer/20261126-01` and `writer/20261126-02` delivery. Research base `993e328839785f8f1d8ce9501db89b5787f8993f`, queue `1c4cbe100e758f12b34359eba4e1e20c5d5b8672`, and incoming `coord/writer` `5006632d7807615da0f9a20901d78b58c6fccec2`. The tip of `writer-round-20261203-etth1-stop` is the commit carrying this report. [Queue][queue] · [Previous round](20261203-writer-round-compute-062b2468.md)
- **Manuscript and review.** `https://github.com/dowlingwong/paper_B_manuscript`, branch `main`, commit `bf572f459e1f44c81f7376614db32559819de70f`, matches the published research pin. The published Tier D checks cover node 8 and the D.3a contrast correction. This round verifies the published revision and has no new manuscript unit for review. [Manuscript][manuscript] · [Research pin][pin]
- **Question, method, result and claim.** Which control decisions improve the audited final configuration at common caps? D.3a compared paired campaigns on 126 instances across seven T0 tasks at caps of 20 charged worker runs and 80 manager calls. The terminal audit compared each final configuration with its own start on ten fresh seeds. Adding the one-step policy with filtering in place gave A2 − A0R = −0.033 node-noise units [−0.167, +0.101]. A2 against the default A0 gave −0.040 [−0.183, +0.103]. Both intervals are unadjusted 95% t intervals. Holm rejected zero of the eight declared contrasts. D.3a showed no demonstrated A2 gain at these caps. [Frozen design][design] · [Released analysis][analysis]
- **Draft checks.** Both README `latexmk` builds exited 0. Gate non-pass preview **45 pages**, gate pass preview **44 pages**. References start on page **8** in both. Extracted PDF text confirms both A2 contrasts on page 6 and the node-8 disclosure on page 36 in each. Both logs show three existing overfull boxes, at most 16.61 pt, and zero undefined references, undefined citations or multiply defined labels. The final-paper guard exited 12 with `Gate-outcome switch not set`. `git diff --check` passed. [Build instructions][build]
- **Pending evidence.** The realized T1 scope, C1, offline gate, D.3b, A6, D.3c and reference-proposer results retain their placeholders. The draft also retains the detailed proof spot-check and author disclosure fields, the anonymous companion citation and bibliography verification markers. [Claim sheet][claims]

## Running elsewhere and blocked

- **ETTh1 addendum 3 STOP (`compute/20261202-03`, run card `compute/20261202-01`).** The TASL-2 job `c3_t1_labels_20261128_addendum_3/gc7rc_etth1/audits-wave2/chunk-0/attempt-1` (tmux `g5-add3-gc7rc-etth1-aud2-20261203`, PID `1920604`) has finished. The node sealed at 10:54:53 UTC with a G5-DIV A node STOP. The signed cutoff is 20% and the sealed wave check records 39/132 proposals with E5 divergence on the label seeds. The final independent review at `4be2b634db8886f35086ebb76ff12f80ed51e704` is **ACCEPTED WITH MINORS** on Compute tip `0c0cf5b710dbaa248ceeb1392ba0038bb2b4fd15`. All four attempt seals verify, all 26 evidence hashes match, and the collector reproduces the metadata ledger byte for byte. One documentation minor remains open in the companion JSON. The coordinator must reconcile publication and an author disposition for the release roster. [Receipt][receipt] · [Review][review] · [Release checklist][checklist]
- **Forest Cover addendum 4.** Compute's receipt records the subsequent launch of `c3_t1_labels_20261128_addendum_4` (`gc7rc_forestcover`) from clean base `f96069d0df2633a35402dd5dc85abf1f8885a6b3`. Check the first attempt path, session, PID and leases when Compute reports them. The 10:17 UTC scheduler snapshot lists zero Paper B HTCondor jobs and Paper A job `760193.0` held. [Launch reference][receipt] · [Scheduler snapshot][compute]
- **MetaMaze addendum 2.** Its sealed `campaigns-wave1/attempt-1` timing STOP (TASL-2 session `g5-add2-mlgym-metamaze-c1-20261203-b`, PID `1740382`) awaits the author's A/B/C disposition. Receipt review was **PASS WITH MINORS**. [Author queue][author] · [Compute round](20261203-writer-round-compute-adcfcfbb.md)
- **T1 release.** Titanic's receipt is published and node 8 is sealed and excluded. `local/20261130-10` waits for the MetaMaze and ETTh1 dispositions, the Forest Cover and run-level receipts, P11 C15 coverage, the frozen tails amendment and exact package review before the author's release signature. The train/dev receipt precedes A3 and P.4 phase 2 for A5, then arms freeze. C1 and the offline gate have separate read conditions. D.3b waits for arms freeze, reviewed same-job smoke and its own signed launch under either gate outcome. A6 also requires a passing gate. D.3c and HPO-REF have their own launch prerequisites. [Release checklist][checklist] · [Local round][local] · [PLAN §10][plan]
- **Paper C E2 a03.** Attempt `20261201T1430Z-a03` awaits the author's exact-note signature and a Compute launch card. [Author queue][author]

## SHA-256

| Record | Digest |
| --- | --- |
| Published PLAN | `1ab7b84a297b31f94965cef73f860b0a64ff837204acdf5f1726f035e6843822` |
| Frozen D.3 revision 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Released D.3a analysis JSON | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| T1 release checklist | `f7a6d5733264364276b5d7ae1cb41005117adb82f00c485f9220ba2207757066` |
| ETTh1 node seal receipt, reported by Compute | `7bbc159e974a7177908b94b9f4f99247c9543777bea42389e71b8c5fbfacac1c` |
| ETTh1 wave-2 check, reported by Compute | `4ffaae55d99c07e9b1d74f9d086a1c137d0758a35d290bd009b58ca82f1bb6fd` |
| ETTh1 Compute record at `0c0cf5b7` | `2d4e58bc99271511aba32e79ba97a7b7ddcb1e6072a19c01d61ef1c6fc5aa9f5` |
| ETTh1 metadata ledger | `ee1a45845848a9d643e7d2140887259af19769fd8d416599798951c9fdd990be` |
| ETTh1 independent review | `01057a5735876a3266ec6088c139c3a07a8494de0401a5a599d90b931cab29af` |
| Gate non-pass preview PDF | `dc1f8ee4deb74f9c46277f3d85c0efcca0833b511ec7aba2f5a51696e58404b5` |
| Gate pass preview PDF | `9d5774029c223ddc5d42737b556474ef25f6c9b30adf33e73bb082a364f74ccd` |

**Decided alone.** Fetched origin through isolated Git metadata in the assigned worktrees after `FETCH_HEAD` writes were denied. Compared the dirty legacy LaTeX and PDFs to the published pre-migration snapshot, where their bytes match. Preserved the divergent older claim-sheet edit and scratch work. Used Compute's committed metadata for job status and published evidence for the manuscript checks. Submitted zero jobs. No new Writer STOP.

**Next round.** Fetch the queues and reports. Check Forest Cover's recorded attempt, the ETTh1 receipt and roster disposition, MetaMaze's disposition and the T1 release conditions. Take the next ready Writer card when dispatched.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/1c4cbe100e758f12b34359eba4e1e20c5d5b8672/STATE.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/1c4cbe100e758f12b34359eba4e1e20c5d5b8672/AUTHOR.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/bf572f459e1f44c81f7376614db32559819de70f
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/bf572f459e1f44c81f7376614db32559819de70f/README.md
[pin]: https://github.com/dowlingwong/Agent_paper_B/tree/993e328839785f8f1d8ce9501db89b5787f8993f/papers
[design]: https://github.com/dowlingwong/Agent_paper_B/blob/993e328839785f8f1d8ce9501db89b5787f8993f/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/993e328839785f8f1d8ce9501db89b5787f8993f/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[claims]: https://github.com/dowlingwong/Agent_paper_B/blob/993e328839785f8f1d8ce9501db89b5787f8993f/docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md
[checklist]: https://github.com/dowlingwong/Agent_paper_B/blob/993e328839785f8f1d8ce9501db89b5787f8993f/docs/r1/proposals/T1_TRAINDEV_RELEASE_CHECKLIST_20261202.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/993e328839785f8f1d8ce9501db89b5787f8993f/docs/r1/PLAN.md#10-open-decisions
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/d8d044c9982264d55310cfcb2bf03608c6c1ad27/reports/20261203-13-local-round-etth1-stop-8cc8432b.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/062b246867160b871b69a76a74730c1af87f137f/reports/20261203-14-round.md
[receipt]: https://github.com/dowlingwong/Agent_paper_B/blob/0c0cf5b710dbaa248ceeb1392ba0038bb2b4fd15/docs/r1/reports/g5_t1_release_inputs_addendum_3_20261203/RECORD.md
[review]: https://github.com/dowlingwong/Agent_paper_B/blob/4be2b634db8886f35086ebb76ff12f80ed51e704/docs/r1/reviews/G5_T1_RELEASE_INPUTS_ADDENDUM_3_REVIEW_20261203.md
