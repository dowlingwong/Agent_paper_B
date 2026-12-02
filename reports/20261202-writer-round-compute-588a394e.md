# Writer round after Compute round 20261202-23

for: coordinator

- **Writer is idle.** Active task ID: none. Research base `4182b11f3bf4e9f83815deb929f45858f93ac1bc`; queue `c8bfa3c479a08872e671a5c46fb5dc54122e044e`; incoming Writer report tip `2da1c322a446fd733039b5fc2599fd1948892664`. All 16 Writer cards have delivery records, including the claim sheet, exposure check and node 8 disclosure. No new Writer STOP. [Queue][queue] · [Previous round][previous] · [Claim sheet][claims]
- **Manuscript and review.** In `dowlingwong/paper_B_manuscript`, the latest task branch `writer-20261201-03-d3a-contrast-correction` for `writer/20261201-03` points to `5dd3eb7a54f6fb5e70623e83df99854d7db1cb7a`. The coordinator's Tier D check passed and manuscript `main` and the research pin agree at `bf572f459e1f44c81f7376614db32559819de70f`. This round adds a status report. [Task commit][task] · [Published manuscript][manuscript] · [Research pin][pin]
- **Question, method and result.** Does adding the index policy to the filtered loop improve the final result under equal caps? D.3a paired campaigns on 126 instances across seven T0 tasks at 20 worker runs and 80 manager calls per campaign. Ten fresh seeds measured the gain of each campaign's final configuration over its own start. With filtering in both arms, A2 minus A0R changes screening, keeping and available verification together. The estimate was −0.033 node-noise units, with an unadjusted 95% t interval of [−0.167, +0.101]. A2 minus A0 was −0.040 [−0.183, +0.103]. Holm rejected zero of the eight declared contrasts. These data show no demonstrated A2 gain at the common caps. [Frozen design][predecl] · [Released analysis][analysis]
- **Build checks.** Both README draft builds exited 0 at the published commit. The gate non-pass preview has 45 PDF pages and the pass preview has 44. References start on page 8 in both. Text extraction and rendered inspection confirmed the corrected estimate and interval on page 6 and the node 8 disclosures on page 36 in both previews. Each log had three existing overfull boxes and zero undefined references, undefined citations or multiply defined labels. `git diff --check` passed against the published manuscript's first parent. The unset-gate `FinalPaper` build exited 12 with the expected gate guard. [Build instructions][build]
- **Next Writer action.** Refresh the queue and take the first ready card. Keep pending fields for realized T1 scope, C1, the offline gate, D.3b, A6, D.3c and HPO-REF. STATE records the coordinator's theory check. The detailed proof-status record and the author's disclosure wording remain open for the final drafting pass. [Queue][queue] · [Claim sheet][claims]

## Jobs and release dependencies

- **Running on Compute, `compute/20261202-01`.** Titanic G.5 `audits-wave2/chunk-0/attempt-1` was at 214/319 at 15:04:28 UTC on 2 Dec. All 214 rows had status `ok` and there was no STOP. TASL-2 journal and tmux key `g5-add1-mlgym-titanic-aud2-c0-20261202`, runner and lease holder PID `1262993`, auditor PID `1263603`. TASL-7's proposer is idle under key `g5-add1-mlgym-titanic-server2b-20261202`, lease holder `3588967`, server `3589077`. Compute checks normal exit and both completion records before sealing chunk 0, running chunks 1 and 2, and applying wave-2 checks. MetaMaze, ETTh1 and Forest Cover cleared launch binding and follow serially. [Compute round][compute]
- **T1 release blocked, `local/20261130-10`.** The published checklist binds seven sealed main nodes and four candidate addenda. Nine candidate nodes feed primary train/dev and two are descriptive 1GC siblings. Node 8 is a separately sealed STOP and contributes zero labels. The release needs the four addendum seals, accepted P11 C15 assembly and release coverage, the frozen tails amendment, exact Tier E review and the author's signature. The release receipt precedes A3 and P.4 phase 2 for A5, then arms freeze. C1, the offline gate and D.3b have separate release or launch requirements. A6 also requires a passing gate. D.3c and HPO-REF have their own launch prerequisites. [Release checklist][checklist] · [Local round][local]
- **Paper C E2 a02 staged and blocked, `compute/20261202-06`.** The signed attempt is `20261201T1430Z-a02`. Compute verified the staged code, spec and route pins. The deepthought2 one-minute load was 173–187 at 15:03 UTC, above the signed 64 ceiling. There is no submission, job ID or attempt directory. Compute will recheck the load and Ada card 2, then record fresh admission and run the live preflight before dispatch. The same snapshot shows no Paper B job on Ada, deepthought, deepthought2 or the ETP pool. Held HTCondor job `760193` is Paper A. [Signed note][e2] · [Launch card][e2card] · [Compute round][compute]

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `04d06f7c5cbf2a25ac7fac5c3f7346bf3b370737f077a23ff25ffd17e0724e5f` |
| Released D.3a analysis JSON | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| Frozen D.3 revision 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| T1 release checklist | `f7a6d5733264364276b5d7ae1cb41005117adb82f00c485f9220ba2207757066` |
| Signed E2 a02 note | `ed47ae22a5fc3aa9679b2d0bef16e6d11d394580ca7025981fdac13188392734` |
| Compute round 23 report | `2695703e5cada7a1317c358fcb93ae677bdefe2c27e3dd949e52ccdfc2e8462f` |
| Gate non-pass preview from this run | `8afa4d64566725602a72887ca8669df166e9c377432d737f979c550bec65972c` |
| Gate pass preview from this run | `c0a9126aad3bcb9f5fb4b7e69e883779e994cedd4a7b2f007195c3fb306b82e9` |

**Decided alone.** Used isolated Git metadata in the assigned worktrees after the shared research `FETCH_HEAD` denied writes. Compared the 14 modified pre-migration manuscript files byte for byte with the published research snapshot and the local claim-sheet edit with its older published version at `83ac45100a7d3932f90e66cf12490d7c9dee2622`. Preserved the existing edits and built the pinned standalone sources. Job status comes from Compute's committed metadata. No job was submitted and no sealed partition was opened. Report branch `writer-round-20261202-compute-588a394e` starts at the incoming `coord/writer` tip above.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/c8bfa3c479a08872e671a5c46fb5dc54122e044e/STATE.md
[previous]: https://github.com/dowlingwong/Agent_paper_B/blob/2da1c322a446fd733039b5fc2599fd1948892664/reports/20261202-writer-round-compute-609ccf94.md
[claims]: https://github.com/dowlingwong/Agent_paper_B/blob/4182b11f3bf4e9f83815deb929f45858f93ac1bc/docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md
[task]: https://github.com/dowlingwong/paper_B_manuscript/commit/5dd3eb7a54f6fb5e70623e83df99854d7db1cb7a
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/bf572f459e1f44c81f7376614db32559819de70f
[pin]: https://github.com/dowlingwong/Agent_paper_B/commit/ce3890ef597d57158a29e47718f020c497e587a2
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/bf572f459e1f44c81f7376614db32559819de70f/README.md
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/4182b11f3bf4e9f83815deb929f45858f93ac1bc/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[predecl]: https://github.com/dowlingwong/Agent_paper_B/blob/4182b11f3bf4e9f83815deb929f45858f93ac1bc/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/588a394e5c612e8ea1bd4ac2d58196b0bef3b82a/reports/20261202-23-round.md
[checklist]: https://github.com/dowlingwong/Agent_paper_B/blob/4182b11f3bf4e9f83815deb929f45858f93ac1bc/docs/r1/proposals/T1_TRAINDEV_RELEASE_CHECKLIST_20261202.md
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/003cdb85fad43adb9911a884389cbb12187f612d/reports/20261202-local-round-compute-588a394e.md
[e2]: https://github.com/dowlingwong/Agent_paper_B/blob/4182b11f3bf4e9f83815deb929f45858f93ac1bc/docs/r1/authorizations/paperc_digits_e2_pilot_reissue_20261202.md
[e2card]: https://github.com/dowlingwong/Agent_paper_B/blob/c8bfa3c479a08872e671a5c46fb5dc54122e044e/tasks/compute/20261202-06-e2-a02-launch.md
