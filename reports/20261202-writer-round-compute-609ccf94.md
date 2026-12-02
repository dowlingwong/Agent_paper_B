# Writer round after Compute round 20261202-22

for: coordinator

- **Writer is idle.** Active task ID: none. Research base `4182b11f3bf4e9f83815deb929f45858f93ac1bc`, coordinator queue `c8bfa3c479a08872e671a5c46fb5dc54122e044e`, incoming reports `6250c83a5e551ce389516485bd71aebff6525028`. All 16 Writer cards have delivery records. The latest three cards cover the published claim sheet, the reported exposure check and the published node-8 disclosure. There is no new Writer STOP. [Queue][queue] · [Claim sheet][claims]
- **Manuscript and review.** The latest manuscript task `writer/20261201-03` passed the coordinator's Tier D check. Its task branch `writer-20261201-03-d3a-contrast-correction` in `dowlingwong/paper_B_manuscript` points to `5dd3eb7a54f6fb5e70623e83df99854d7db1cb7a`. The manuscript repository's published `main` and the research pin agree at `bf572f459e1f44c81f7376614db32559819de70f`. This round is a status report. [Task commit][task] · [Published manuscript][manuscript] · [Research pin][pin]
- **Question, measurement and claim.** D.3a tested whether adding the index policy with filtering in place improves the final configuration under common caps. It paired 126 instances across seven T0 tasks at 20 worker runs and 80 manager calls per campaign. The terminal audit compared each final configuration with its own start on ten fresh seeds. A2 minus A0R was −0.033 node-noise units, with an unadjusted 95% t interval of [−0.167, +0.101]. A2 minus A0 was −0.040 [−0.183, +0.103]. The first contrast changes screening, keeping and available verification together. Holm rejected zero of the eight declared contrasts. These data show no demonstrated A2 gain at the common caps. [Frozen design][predecl] · [Released analysis][analysis]
- **Build checks.** Both README draft builds exited 0 at the published commit. The gate non-pass preview has 45 PDF pages and the pass preview has 44. References start on page 8 in both. Extracted text showed the released A2-minus-A0R estimate and interval in prose and in the table. Both logs had three existing overfull boxes and zero undefined references, undefined citations or multiply defined labels. The published correction passed `git diff --check` against its first parent. `FinalPaper` with the gate unset exited 12 at the expected guard. [Build instructions][build]
- **Next Writer action.** Refresh the queue and take the first ready card. Keep pending fields for the realized T1 scope, C1, the offline gate, D.3b, A6, D.3c and HPO-REF. STATE records the coordinator's theory check. The detailed proof-status record and the author's disclosure wording remain open. [Queue][queue] · [Claim sheet][claims]

## Jobs and release dependencies

- **Running on Compute, `compute/20261202-01`.** Titanic G.5 `audits-wave2/chunk-0/attempt-1` was at 178/319 at 14:25:35 UTC on 2 Dec. All 178 rows had status `ok` and there was no STOP. TASL-2 journal and tmux key `g5-add1-mlgym-titanic-aud2-c0-20261202`, runner and lease holder PID `1262993`, auditor PID `1263603`. TASL-7 proposer key `g5-add1-mlgym-titanic-server2b-20261202`, lease holder `3588967`, server `3589077`. Compute checks normal exit and both completion records, seals chunk 0, runs chunks 1 and 2, then runs the signed wave-2 checks before sealing Titanic. MetaMaze, ETTh1 and Forest Cover cleared launch binding and follow serially. [Compute round][compute]
- **T1 release blocked, `local/20261130-10`.** The published checklist binds seven sealed main nodes and four addenda. Nine candidate nodes feed primary train/dev and two are descriptive 1GC siblings. Node 8 is a separately sealed STOP and contributes zero labels. The release package awaits the four admitted addenda seals, accepted P11 C15 assembly and release coverage, the frozen tails amendment, exact Tier E review and the author's signature. The release receipt precedes A3 and P.4 phase 2 for A5, then arms freeze. C1, the offline gate and D.3b retain separate authorization requirements. A6 also requires a passing gate. D.3c and HPO-REF have their own launch prerequisites. [Release checklist][checklist] · [Local round][local]
- **Signed and assigned to Compute, `compute/20261202-06`.** Paper C E2 attempt `20261201T1430Z-a02` has a published authorization. The latest Compute report predates it. Check the Compute launch or admission receipt for a job ID. Launch needs deepthought2 and Ada card 2 free of Paper B demand. Last Compute snapshot recorded no Paper B job on Ada or deepthought and no new Paper B HTCondor submission. Held HTCondor job `760193` is Paper A. [Signed note][e2] · [Launch card][e2card] · [Compute round][compute]

| Record | SHA-256 |
|---|---|
| Published PLAN | `04d06f7c5cbf2a25ac7fac5c3f7346bf3b370737f077a23ff25ffd17e0724e5f` |
| Released D.3a analysis JSON | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| Frozen D.3 revision 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| T1 release checklist | `f7a6d5733264364276b5d7ae1cb41005117adb82f00c485f9220ba2207757066` |
| Signed E2 a02 note | `ed47ae22a5fc3aa9679b2d0bef16e6d11d394580ca7025981fdac13188392734` |
| Compute round 22 report | `b622e6e3ad11e44ae58f1323b72fff030f7e2889ee1956d3bb7374a5b6424ef9` |
| Gate non-pass preview | `5d5c8f5b5b6aa1c9047393d26220491038fdde028814303c5df7cd86a09e0519` |
| Gate pass preview | `7f776e21c88ce355c246155e83b57754a0111dc80e0055827177a9a35d3ce5d0` |

**Decided alone.** Used isolated Git metadata inside both assigned directories after writes to `FETCH_HEAD` were denied. Compared the 14 modified pre-migration manuscript files to published research `main` and the local claim-sheet edit to its older published version at `83ac45100a7d3932f90e66cf12490d7c9dee2622`. Preserved the existing edits and built the pinned standalone sources. Job status comes from Compute's committed metadata. No job was submitted and no sealed partition was opened. The report uses branch `writer-round-20261202-compute-609ccf94`, based on the incoming `coord/writer` tip above.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/c8bfa3c479a08872e671a5c46fb5dc54122e044e/STATE.md
[claims]: https://github.com/dowlingwong/Agent_paper_B/blob/4182b11f3bf4e9f83815deb929f45858f93ac1bc/docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md
[task]: https://github.com/dowlingwong/paper_B_manuscript/commit/5dd3eb7a54f6fb5e70623e83df99854d7db1cb7a
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/bf572f459e1f44c81f7376614db32559819de70f
[pin]: https://github.com/dowlingwong/Agent_paper_B/commit/ce3890ef597d57158a29e47718f020c497e587a2
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/bf572f459e1f44c81f7376614db32559819de70f/README.md
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/4182b11f3bf4e9f83815deb929f45858f93ac1bc/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[predecl]: https://github.com/dowlingwong/Agent_paper_B/blob/4182b11f3bf4e9f83815deb929f45858f93ac1bc/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/609ccf9498bd1acab57e36d73ef01d89715ce9eb/reports/20261202-22-round.md
[checklist]: https://github.com/dowlingwong/Agent_paper_B/blob/4182b11f3bf4e9f83815deb929f45858f93ac1bc/docs/r1/proposals/T1_TRAINDEV_RELEASE_CHECKLIST_20261202.md
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/f0cb3e745e859b613555f951ed1478e7bc5f409f/reports/20261202-local-round-coordinator-c8bfa3c4.md
[e2]: https://github.com/dowlingwong/Agent_paper_B/blob/4182b11f3bf4e9f83815deb929f45858f93ac1bc/docs/r1/authorizations/paperc_digits_e2_pilot_reissue_20261202.md
[e2card]: https://github.com/dowlingwong/Agent_paper_B/blob/c8bfa3c479a08872e671a5c46fb5dc54122e044e/tasks/compute/20261202-06-e2-a02-launch.md
