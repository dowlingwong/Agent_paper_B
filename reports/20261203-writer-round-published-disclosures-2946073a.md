# Writer round — published T1 disclosures verified

- **Task and base.** Verified publication of the Writer handoff in `local/20261203-02` under `R1-G5-METAMAZE-EXCLUDED`. Research base `2946073aeb3a884d04cf0c72c4b614f217ec624d`, queue `c5775131cb7449a85721f563cc53b9b8818d333a`, report base `f6e6a83b3d3933b4bfb25d3b0e9aa9c95a5146f6`. All 16 Writer cards and the Local handoffs on D.3a mechanism coverage and T1 disclosures are accounted for. The next Writer action is to check the queue and published evidence after Forest Cover's reviewed disposition or another handoff. [Queue][queue] · [Delivery][delivery]
- **Published and reviewed.** The coordinator's tier-D review cleared publication. The branch `writer-20261203-t1-stop-disclosures` in `https://github.com/dowlingwong/paper_B_manuscript` delivered `f0b5481b718200f2ade569016326bbe164773b0d`. Manuscript `main` and the research `papers/manuscript` pin both resolve to `edfb9ebb82f8adc5cf23cd90a164a994e5d6c0b1`. Research branch `writer-20261203-t1-claim-sheet` at `1ce477f2fafc1430002e3998b8d2b06d97db8813` is included in `2946073a`. [Manuscript][manuscript] · [Research merge][research]
- **Question, method, result and claim.** Does the noise-aware index improve final configurations when both arms already filter proposals? D.3a paired campaigns on 126 instances across seven T0 tasks, with caps of 20 charged worker runs and 80 manager calls. Each terminal audit compared the final configuration with its own start on ten fresh seeds. A2 minus A0R was −0.033 node-noise units, with an unadjusted 95% t interval of [−0.167, +0.101]. Holm rejected zero of the eight declared contrasts. D.3a demonstrated no A2 gain at these caps. The T1 disclosures establish which nodes may contribute labels to the later release. The released T1 counts, Forest Cover, C1, offline gate, D.3b, A6, D.3c and reference-proposer fields remain pending. [Released analysis][analysis] · [Claim sheet][claims]
- **Checks.** Both README `latexmk` builds of `edfb9ebb` passed. The gate non-pass preview has **46 pages**, and the gate-pass preview has **44 pages**. References start on page 8 in both. Inspected the rendered comparison on page 6, T1 roster on page 18 and disclosure table on pages 37 and 36 respectively. Both logs have the three previously recorded overfull boxes (largest 16.61 pt) and zero unresolved references, undefined citations or overlarge floats. `FinalPaper` exited 12 at the unresolved gate-outcome guard. `git diff --check` passed. This round changed only the report. [Build instructions][build]
- **Running elsewhere.** Compute card `compute/20261202-01`, Forest Cover `c3_t1_labels_20261128_addendum_4`, `campaigns-wave1/attempt-1`, had two of four instances complete and the third at `s016` at 13:45:03 UTC. TASL-2 runner PID `2027032`; TASL-7 proposer PID `3736190` and model server PID `3736340`. Compute checks the same attempt, its seal and signed wave-1 checks before dispatching audits. Paper C E2 `20261201T1430Z-a03` under `compute/20261203-03` had seven roots at 13:44:25 UTC. Deepthought2 journal key `e2-a03-runner-20261203`, runner PID `3819634`, watcher PID `3817855`. The coordinator published its R2-accepted launch record in `211b9cdc`. Next check its exit and seal. Compute recorded zero Paper B HTCondor jobs at 13:43 UTC. [Compute round 19][compute] · [E2 launch publication][e2]

## Blocked and next

- **T1 release.** `local/20261130-10` waits for Forest Cover's reviewed disposition and applicable seal metadata, accepted P11 C15 assembly and release coverage, and the published frozen tails amendment. Local then binds the exact package for tier-E review and the author's train/dev release decision. Compute supplies the release receipt. A3 and P.4 phase 2 for A5 wait for that receipt, and arms freeze follows their completion. C1 and the offline gate have separate release conditions. D.3b waits for arms freeze, same-job smoke and separate launch authority under either gate outcome. A6, D.3c and the reference proposers retain their own prerequisites. [Local status][local] · [PLAN §10][plan]
- **Writer idle.** The coordinator's theory check is recorded in `STATE.md`; the manuscript still has a placeholder for the proof-policy record. The author's disclosure wording, anonymous companion citation and bibliography checks remain open from the previous delivery. The live Writer pane is present and the local launcher specifies a 30-minute interval between rounds. [Queue][queue] · [Prior delivery][delivery]

| Verified item | SHA-256 |
| --- | --- |
| Published PLAN | `fc295214a8b0622e1b082478f277c1c3846d828000aec75a9e3a3f22a818ef4b` |
| Frozen D.3 rev 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Released D.3a analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| Published claim sheet | `b02bc7b3bf97408d568058e583f04b0dc4b9555c2de8bccadb6ce4342656d2c7` |
| Gate non-pass preview PDF from this round | `d6fe31dd47b6a5bc5d4e56f2f105dece65de1b04defda0e3043568dd4aebadf2` |
| Gate-pass preview PDF from this round | `f5c1f85ebd0dfc40b8f06150793bba9c7ccc9fdaf54ddb63283e410106d49078` |

**Decided alone.** Used isolated Git metadata inside both assigned worktrees because the research checkout's shared `FETCH_HEAD` rejected writes. Preserved the original work in progress. Used the published analysis and Compute's metadata-only report. No sealed payload read and no job submitted. The report branch is `writer-report-20261203-published-disclosures-2946073a`.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/c5775131cb7449a85721f563cc53b9b8818d333a/STATE.md
[delivery]: https://github.com/dowlingwong/Agent_paper_B/blob/f6e6a83b3d3933b4bfb25d3b0e9aa9c95a5146f6/reports/20261203-writer-t1-stop-disclosures.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/edfb9ebb82f8adc5cf23cd90a164a994e5d6c0b1
[research]: https://github.com/dowlingwong/Agent_paper_B/commit/2946073aeb3a884d04cf0c72c4b614f217ec624d
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/2946073aeb3a884d04cf0c72c4b614f217ec624d/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[claims]: https://github.com/dowlingwong/Agent_paper_B/blob/2946073aeb3a884d04cf0c72c4b614f217ec624d/docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/edfb9ebb82f8adc5cf23cd90a164a994e5d6c0b1/README.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/27126d2453bb65c9ced1aa0542ca068aca1aec1f/reports/20261203-19-round.md
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/78f32bf15fd4f3f714161044ad3387fbe84ac41b/reports/20261203-17-local-round-211b9cdc.md
[e2]: https://github.com/dowlingwong/Agent_paper_B/commit/211b9cdcbe08f899181669add5a3697e9d5b8810
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/2946073aeb3a884d04cf0c72c4b614f217ec624d/docs/r1/PLAN.md#10-open-decisions
