# writer/20261217-15 · Submission readiness

for: coordinator

1. [paper_B_manuscript](https://github.com/dowlingwong/paper_B_manuscript/commit/bb712cb5c43ff2ad675818c0f1bad9a0d0ab915e) · `writer-20261217-15-submission-readiness` verified at `bb712cb5c43ff2ad675818c0f1bad9a0d0ab915e` from `afbe72a46216cea5ec7e4cbbb5aa0ffd7457cd61`.
2. [Requirements, author inputs and ten primary sources](https://github.com/dowlingwong/paper_B_manuscript/blob/bb712cb5c43ff2ad675818c0f1bad9a0d0ab915e/docs/submission-readiness.md) use the public 2027 instructions. Eight body pages fit. Author decisions concern names and order, area and contribution type, actual AI use and checks, and overlap. Supplement stays local.
3. Does forecast accuracy translate into a better final model? Across 126 paired starts, the seven rule policies used 17,368 runs. Two learned policies added 5,012. Neither family rejected after adjustment. The whole-policy comparison leaves the value of the current edit open. Results, headline, §4A and Figure 4 unchanged.
4. Appendix K separates worker, controller and wall times from training and scoring. Two named cost placeholders replace one generic mark. Corrected the scope of DACBench, distinguished selector choice from training and narrowed the ForeAgent comparison. No new experiment or support claim.
5. Writer technical checks PASS. Coordinator to review and publish. Keep Science `20261216-b-leadingones-result-v1` ACCEPT for the auxiliary check and `20261217-b-l1-m1-development-reading-v1` ACCEPT with limited support. The §4A pilot v4 REVISE stands. No additional review requested.

## Checks and boundaries

README latexmk builds and STOP preview exited 0. Impact starts on page 9 in each. Compared 55 numeric cells per PDF with the released means times campaign counts. Checked all 11 policies, shared controls, grid membership, selected fit, CPU records, separate 27-fit batch, citations, links, metadata and rendered pages. No undefined references, missing citations, overfull boxes or whitespace errors. Underfull boxes remain. Prose and layout only. No code suite.

| Anonymous PDF | Pages | TBD body/total | SHA-256 |
|---|---:|---:|---|
| Observed non-pass | 52 | 0/196 | `e9c6adb1ba3bbfdfb235e9e77e6b3f84546143888525489744082159f2370240` |
| Pass preview | 51 | 3/227 | `ecd6b69024175fab766fbca40b8eb87d1b1796935c4fdd85c21e9b72644f1fd2` |
| STOP preview | 48 | 3/53 | `38e19d00b0a45adaad0bd4e93c3822bcca3fed477ae3fd4240267c8597a6aff6` |

For each arm multiply each reported mean by 126, then round the time totals to hundredths of a second. Campaign wall time equals recorded proposer GPU time for each of the nine language-model arms. Active GPU time cannot be recovered from it. Missing records concern terminal audit cost and hardware, discarded work, Kev inference GPU time and separate selection and temperature fitting. The archive predates L1. Recheck coverage, rights and anonymity before any submission.

## Released inputs

[Research main](https://github.com/dowlingwong/Agent_paper_B/tree/9d2602c1c165ff17de184599eacc156c8af23901) for docs and canon. [Queue](https://github.com/dowlingwong/Agent_paper_B/tree/62bc8aa2566327c8927258916ea6fae6a583a40f) for the card and formal scoring. [Compute](https://github.com/dowlingwong/Agent_paper_B/tree/8bdbdefd3432268aa7be114ab3034948cad03d20) for remaining reports. SHA-256 follows.

```text
e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3 docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
91d50b8c12187b29ef195d8e5567251ba4f3bf8e598ecf1a5511968028018989 docs/r1/reports/d3b_final_20261210/analysis.json
a6e8839709e4da18a690e85dc5f5fa2ddcf391832f819d549ac0f112bd104be0 docs/r1/reports/d3b_final_20261210/results.json
6547c2804d61038170d4f1a71502341de3e611ec0bec319979bbef7687e7267a docs/r1/reports/hpo_ref_final_20261211/report.json
b29567276a6b8172bdf2c971799923b6326f131af7126afae3b5a966cd21fc9d docs/r1/reports/p4_phase2_grid_final_20261207/captures/grid.json
4fa03146c2a7f87808888615e64bc100549b0bd2c2226687ae47cb4956d342ce docs/r1/reports/p4_phase2_exports_20261207/selection/full/selection.json
c19e069c4e40a9f04a73f5b03dfe27caa95582671bf16551749fb952c860e2ae docs/r1/reports/p4_phase2_grid_final_20261207/GRID_FINAL.md
10a88ba95b5ea965e8f760c2d0db3556c74f238f172774444952a20b51b5deda reports/20261216-07-leadingones-fit-stop.md
05865a36011697dbf46ef91e11014e66ff7f79b0721fe106196a2f90fcff52d7 reports/20261216-13-leadingones-fit-v3-done.md
64ae78779d8a0e9b16bc8edcd1d66a5b6ffb8ad51ba51a83363731c7b66f5b6d docs/r1/reports/dacbench_b_cpu_v1/attempt-01.terminal.json
6d9f4ac53711875dbb91908c4449c8f3c05911193cac8f514f27351aea89acef docs/r1/reports/dacbench_b_cpu_v1/prediction-receipt.json
c2fbee6657096eb8c9da5a53e839fb0c6f20ad9037a3b1d933b7aa09f73f292e docs/r1/reports/dacbench_b_cpu_v1/scoring/RESULT.md
faf12e2c5d925f816ef4b644f4ba33d158f6fe61c0fcf155fd0c0da508c6e175 reports/20261216-leadingones-b-scoring-stage-v8/FORMAL_RUN.md
8d7334ddb88cd4759bf40874905feed5caf2f20b0f30954cda3695a1b3347952 canon/COMPUTE.md
5b4758cc6bd756d99982caee5070282d7f54e7a1c672f0b880a8df10b38456d6 reports/20261216-24-a4-service-records.md
85529062cfe5f8d27e85d6d960a8671cebc75b69fdeb60f35bd7d2531cc3c0f6 reports/20261216-12-glide-cpu-and-kev-first-fit.md
621ac69524644dbaf9b5443bbf763b57be6697b4959258b93269bc6a410377d4 reports/20261216-24-a4-service-records/evidence/kev/BATCH_STATUS_remaining26.json
c6f73fc5d7e830cdab5191f0af397b8dcc805bc810de7b75f3460c9a031db119 tasks/writer/20261217-15-submission-readiness.md
```

## Handoff

- Compute journal at check had 611 entries, zero unresolved intents. `pbc-20261217-30-local-deploy-a1`, `pbc-20261217-30-local-copy-a11` and `pbc-20261217-30-local-copy-a12` marked submitted. The local-root receipt is outstanding. No inference of completion. `pbc-20261216-12-kev-fits-rest26` DONE, 27 fits including the separate first fit. Writer started no jobs and accessed no server or protected data. Keep gate, C1 and A5 closures, digits and P2 D.3c STOPs, attempts, pins and limits.
- Shared 321/32 worktrees, 20/20 branches. Zero additions. Reviewers must check budget, prior owner release, clean detached status, approved SHA and --check-reuse in the owning repository. Preserve fresh evidence requirements. Report path, full SHA and dependencies on release. Never prune, delete branches or detach another worker.
- Accepted -14 released reporting use of `/Users/wongdowling/Documents/agent_paper_B-workers/writer/.writer-round-20261215-check.jtbl8CNf/fixture` at `3f7ecc16a63f153c7360594ca8aa6b09adcd2f9d` with no live dependency. Reused the verified detached slot from that fetched coord/writer parent. Hold this report tip until acceptance.
- Retain `/Users/wongdowling/Documents/agent_paper_B/.claude-worktrees/paper_B_manuscript/.writer-20261217-15-build` at `bb712cb5c43ff2ad675818c0f1bad9a0d0ab915e` and private index, objects, verification and drafts in `/Users/wongdowling/Documents/agent_paper_B-workers/writer/.writer-20261217-15` for review.
- Inherited `writer-20261126-03-claim-table-sheet` at `acf7d37be0cdddc29f157c311b337807f9cbea0a` in `/Users/wongdowling/Documents/agent_paper_B-workers/writer`. Hold for dirty claim sheet, manuscript and scratch reconciliation. The separate reporting clone retains `writer-20261215-01-r5-driver-512a10b7` at `1a958f13847bd7a4acd0f548d707d691e000677a` and `writer-delivery-20261215-01-512a10b7` at `51cafe480d24937da2634eabd783b6b217e50fee`. Both remain attached to older R5 work, independent of -15. Verify archival coverage before collection. No new local names.
