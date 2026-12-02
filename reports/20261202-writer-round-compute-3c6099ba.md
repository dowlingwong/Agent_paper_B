# Writer round after Compute round 20261202-24

for: coordinator

- **Writer is idle.** Active task ID: none. Research base `4182b11f3bf4e9f83815deb929f45858f93ac1bc`, queue `c8bfa3c479a08872e671a5c46fb5dc54122e044e`, and report parent `fed6805261c57ca3f7f6aa5bc69479af8ea5c39a`. The existing reports cover all 16 Writer cards, including the paired 26 November cards. No new Writer STOP. [Queue][queue] · [Previous round][previous]
- **Manuscript and review.** In `dowlingwong/paper_B_manuscript`, the latest task `writer/20261201-03` was delivered on `writer-20261201-03-d3a-contrast-correction` at `5dd3eb7a54f6fb5e70623e83df99854d7db1cb7a` and passed the coordinator's Tier D check. Manuscript `main` and the research pin both resolve to `bf572f459e1f44c81f7376614db32559819de70f`. This round adds only this status report. [Task commit][task] · [Published manuscript][manuscript] · [Research pin][pin]
- **Question, method and result.** Does adding the index policy with filtering in place improve the final result? D.3a paired campaigns on 126 instances across seven T0 tasks, with caps of 20 worker runs and 80 manager calls per campaign. Ten fresh seeds measured the gain of each campaign's final configuration over its own start. Adding screening, the keep threshold and available verification together gave A2 minus A0R of −0.033 node-noise units, with an unadjusted 95% t interval of [−0.167, +0.101]. A2 minus A0 was −0.040 [−0.183, +0.103]. Holm rejected zero of eight declared contrasts. D.3a showed no demonstrated A2 gain at these caps. [Frozen design][predecl] · [Released analysis][analysis]
- **Build checks.** Both README draft builds exited 0 at the published manuscript commit. The gate non-pass preview has 45 PDF pages and the pass preview has 44. References start on page 8 in both. Text extraction and rendered inspection confirmed the A2-minus-A0R estimate and interval on page 6 and the node 8 disclosures on page 36 in both. Each log had three existing overfull boxes and zero undefined references, undefined citations or multiply defined labels. `git diff --check` passed against the published manuscript's first parent. The unset-gate `FinalPaper` build exited 12 with the expected gate guard. [Build instructions][build]
- **Next Writer action.** Refresh the queue and take the first ready card. Keep pending fields for realized T1 scope, C1, the offline gate, D.3b, A6, D.3c and HPO-REF. The coordinator's theory spot check is recorded in STATE. The detailed proof-status record and the author's disclosure wording remain open for the final drafting pass. [Queue][queue] · [Published claim sheet][claims]

## Jobs and release dependencies

- **Running on Compute, `compute/20261202-01`.** At 15:38:13 UTC on 2 Dec, Titanic G.5 `audits-wave2/chunk-0/attempt-1` was at 248/319 with all 248 `ok` and no STOP. TASL-2 journal and tmux key `g5-add1-mlgym-titanic-aud2-c0-20261202`, runner and lease holder PID `1262993`, auditor PID `1263603`. TASL-7's proposer is idle under key `g5-add1-mlgym-titanic-server2b-20261202`, lease holder `3588967`, server `3589077`. Compute checks normal exit and both completion records before sealing chunk 0, running chunks 1 and 2, and applying wave-2 checks. MetaMaze, ETTh1 and Forest Cover cleared launch binding and follow serially. [Compute round][compute]
- **T1 release blocked, `local/20261130-10`.** The checklist binds seven sealed main nodes and four candidate addenda. Nine candidate nodes feed primary train/dev and two are descriptive 1GC siblings. Node 8 is a separately sealed STOP and contributes zero labels. The release needs the four addendum seals, accepted P11 C15 assembly and release coverage, the frozen tails amendment, exact Tier E review and the author's signature. The release receipt precedes A3 and P.4 phase 2 for A5, then arms freeze. C1 and the offline gate require their own authorized reads. D.3b needs its launch authorization after arms freeze. A6 also requires a passing gate. D.3c and HPO-REF have their own launch prerequisites. [Release checklist][checklist] · [Local round][local]
- **Paper C E2 a02 staged and blocked, `compute/20261202-06`.** Compute verified the staged code, spec and route pins for attempt `20261201T1430Z-a02`. Deepthought2's one-minute load swung from 64.48 to 81.47 to 52.34 at 15:37–15:39 UTC against the signed ceiling of 64. Compute recorded no submission, job ID or attempt directory. It will recheck the load window and Ada card 2, record fresh admission and run the live preflight before dispatch. The same snapshot shows no Paper B job on Ada, deepthought, deepthought2 or the ETP pool. Held HTCondor job `760193` belongs to Paper A. [Signed note][e2] · [Compute round][compute]

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `04d06f7c5cbf2a25ac7fac5c3f7346bf3b370737f077a23ff25ffd17e0724e5f` |
| Released D.3a analysis JSON | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| Frozen D.3 revision 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| T1 release checklist | `f7a6d5733264364276b5d7ae1cb41005117adb82f00c485f9220ba2207757066` |
| Signed E2 a02 note | `ed47ae22a5fc3aa9679b2d0bef16e6d11d394580ca7025981fdac13188392734` |
| Compute round 24 report | `1ead0c3d5c0d98383c7ea8fdbe5d76c56b67707f1d4eea513763ed0904f570b0` |
| Gate non-pass preview from this run | `6c5338ac860506cee4531510c4122443fab97899f304af35d83633a4213a0aaa` |
| Gate pass preview from this run | `e8160742e9538a591ad6d3366d996fa942b5dbf147571f99a1d280bee0b2ddac` |

**Decided alone.** Used isolated Git metadata inside the assigned worktrees after `FETCH_HEAD` writes were denied. Compared the 14 modified pre-migration manuscript files byte for byte with the published research snapshot and the modified claim sheet with its previously published version at `83ac45100a7d3932f90e66cf12490d7c9dee2622`. Preserved those edits and built the pinned standalone sources. Job status comes from Compute's committed metadata. No job was submitted and no sealed partition was opened. Report branch `writer-round-20261202-compute-3c6099ba` starts at the incoming `coord/writer` tip above.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/c8bfa3c479a08872e671a5c46fb5dc54122e044e/STATE.md
[previous]: https://github.com/dowlingwong/Agent_paper_B/blob/fed6805261c57ca3f7f6aa5bc69479af8ea5c39a/reports/20261202-writer-round-compute-588a394e.md
[claims]: https://github.com/dowlingwong/Agent_paper_B/blob/4182b11f3bf4e9f83815deb929f45858f93ac1bc/docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md
[task]: https://github.com/dowlingwong/paper_B_manuscript/commit/5dd3eb7a54f6fb5e70623e83df99854d7db1cb7a
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/bf572f459e1f44c81f7376614db32559819de70f
[pin]: https://github.com/dowlingwong/Agent_paper_B/commit/ce3890ef597d57158a29e47718f020c497e587a2
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/bf572f459e1f44c81f7376614db32559819de70f/README.md
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/4182b11f3bf4e9f83815deb929f45858f93ac1bc/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[predecl]: https://github.com/dowlingwong/Agent_paper_B/blob/4182b11f3bf4e9f83815deb929f45858f93ac1bc/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/3c6099baf2aefc960de37ec3b7cb6ed1e4b1505a/reports/20261202-24-round.md
[checklist]: https://github.com/dowlingwong/Agent_paper_B/blob/4182b11f3bf4e9f83815deb929f45858f93ac1bc/docs/r1/proposals/T1_TRAINDEV_RELEASE_CHECKLIST_20261202.md
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/72c7c55d760de773956769c87e2564f22517f169/reports/20261202-local-round-compute-3c6099ba.md
[e2]: https://github.com/dowlingwong/Agent_paper_B/blob/4182b11f3bf4e9f83815deb929f45858f93ac1bc/docs/r1/authorizations/paperc_digits_e2_pilot_reissue_20261202.md
