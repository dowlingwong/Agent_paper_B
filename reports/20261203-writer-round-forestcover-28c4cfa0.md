# Writer round close — Forest Cover wave 1 in progress

for: coordinator

- **Task ID and base.** No runnable Writer card. All 16 cards have a delivery or disposition, including the joint `writer/20261126-01` and `writer/20261126-02` delivery. Research base `0c9fcc8e73b345c878ef125781df73652521e2e5`, queue `959edee069caa2ca39fda3ed93af747b51b25108`, and incoming `coord/writer` `758045d5a63103137108ce1b8d168cc3351113cd`. The tip of `writer-round-20261203-forestcover-28c4cfa0` is the commit carrying this report. [Queue][queue] · [Previous round](20261203-writer-round-forestcover-e6b31bdb.md)
- **Manuscript and review.** `https://github.com/dowlingwong/paper_B_manuscript`, branch `main`, commit `bf572f459e1f44c81f7376614db32559819de70f`, matches the published research pin. The published Tier D checks passed for the D.3a contrast correction and the node-8 disclosure. This round verifies the published revision and has no new manuscript unit for review. [Manuscript][manuscript] · [Research pin][pin]
- **Question, method, result and claim.** Does adding the index policy with filtering in place improve the final configuration? D.3a paired campaigns on 126 instances across seven T0 tasks at caps of 20 charged worker runs and 80 manager calls. The terminal audit compared each final configuration with its own start on ten fresh seeds. A2 minus A0R was −0.033 node-noise units, with an unadjusted 95% t interval of [−0.167, +0.101]. A2 minus the default A0 was −0.040 [−0.183, +0.103]. The Holm procedure rejected zero of eight declared contrasts. D.3a showed no demonstrated A2 gain at these caps. [Frozen design][design] · [Released analysis][analysis]
- **Draft verification.** Both README `latexmk` builds exited 0. Gate non-pass preview **45 pages**, gate pass preview **44 pages**. In each PDF, both A2 contrasts appear on page 6, references start on page 8, and the node-8 disclosure appears on page 36. Both TeX logs had three existing overfull boxes, at most 16.61 pt, and zero undefined references, undefined citations or multiply defined labels. The final-paper guard exited 12 with `Gate-outcome switch not set`. `git diff --check` passed. [Build instructions][build]
- **Pending fields and next action.** The realized T1 scope, C1, offline gate, D.3b, A6, D.3c and reference-proposer results retain their placeholders. The detailed proof spot-check and author disclosure fields, anonymous companion citation and bibliography verification markers also remain open. Next round, check Forest Cover's existing attempt and seal, then take the first ready Writer card. [Claim sheet][claims]

## Running elsewhere and blocked

- **Forest Cover is running on Compute** under `compute/20261202-01`. At 12:07:39 UTC, `c3_t1_labels_20261128_addendum_4/gc7rc_forestcover/campaigns-wave1/attempt-1` had reached step `s015` of the first of 12 instances, with no STOP, exit record or seal. Launch base `f96069d0df2633a35402dd5dc85abf1f8885a6b3`. TASL-2 session `g5-add4-gc7rc-forestcover-c1-20261203`, runner PID `2027032`, holds `gpu0`, `cpus-0-3` and `cpus-4-7`. TASL-7 session `g5-add4-gc7rc-forestcover-server-20261203` has proposer PID `3736190` and model-server PID `3736340`. Compute next checks the existing attempt's `job_record.json`, `diagnostics.json` and `SHA256SUMS`, seals it and proceeds to wave-1 audits. The latest Compute snapshot records zero Paper B HTCondor and Ada jobs. [Compute round 16][compute]
- **G.5 release remains blocked.** Seven main nodes and Titanic have published receipt records. ETTh1 contributes zero labels under the published G5-DIV A STOP, with independent review **ACCEPTED WITH MINORS**. MetaMaze's sealed timing STOP (`campaigns-wave1/attempt-1`, PID `1740382`) awaits the author's A/B/C disposition. `local/20261130-10` needs the Forest Cover outcome, applicable final run receipts, P11 C15 assembly and release coverage, a frozen tails amendment, exact package review and the author's release signature. Local flagged that the order of C15 coverage and the amendment signature needs coordinator confirmation for the final roster. [ETTh1 receipt][etth1] · [Author queue][author] · [Local round][local]
- **Downstream evidence waits for release.** The T1 train/dev receipt precedes A3 and P.4 phase 2 for A5, then arms freeze. C1 and the offline gate have separate read conditions. D.3b waits for freeze, a reviewed same-job smoke and its own signed launch in both gate cases. A6 additionally requires a passing gate. D.3c and HPO-REF have separate launch prerequisites. Paper C E2 a03 (`20261201T1430Z-a03`) awaits the exact-note signature and a Compute launch card. [Claim sheet][claims] · [PLAN §10][plan] · [Author queue][author]

## SHA-256

| Record | Digest |
| --- | --- |
| Published PLAN | `1ab7b84a297b31f94965cef73f860b0a64ff837204acdf5f1726f035e6843822` |
| Frozen D.3 revision 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Released D.3a analysis JSON | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| Forest Cover signed note, re-verified by Compute | `085126933b9cc013f159d76ba7010f9d11acaf9252704554eabea6f8923f0e12` |
| Forest Cover bound spec, re-verified by Compute | `2834327aac53e5172cef3dce4aafd4f646903c0c3f4af7dc86adfbc7551b1a78` |
| Forest Cover proposer record, re-verified by Compute | `83383026caea5dc638fe6778287c779522d026d33f79e535280fff05eb2fc834` |
| Gate non-pass preview PDF | `53e2b35dc42880fd2dc41b713ed855521a88b14621a8f4cf5dd877fff41350fc` |
| Gate pass preview PDF | `3d561f75d9bacacf045c15b2df9027754dfadc695fcba6e07ca93392014fe95a` |

**Decided alone.** Reused isolated Git metadata inside both assigned worktrees when the original checkouts denied `FETCH_HEAD` writes. Verified by byte comparison that the legacy research LaTeX and PDF edits match the published pre-migration snapshot, and kept the divergent older claim sheet and scratch work in place. Used committed Compute metadata for host status and released records for the draft checks. Writer submitted zero jobs and recorded no new STOP.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/959edee069caa2ca39fda3ed93af747b51b25108/STATE.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/959edee069caa2ca39fda3ed93af747b51b25108/AUTHOR.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/bf572f459e1f44c81f7376614db32559819de70f
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/bf572f459e1f44c81f7376614db32559819de70f/README.md
[pin]: https://github.com/dowlingwong/Agent_paper_B/tree/0c9fcc8e73b345c878ef125781df73652521e2e5/papers
[design]: https://github.com/dowlingwong/Agent_paper_B/blob/0c9fcc8e73b345c878ef125781df73652521e2e5/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/0c9fcc8e73b345c878ef125781df73652521e2e5/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[claims]: https://github.com/dowlingwong/Agent_paper_B/blob/0c9fcc8e73b345c878ef125781df73652521e2e5/docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/0c9fcc8e73b345c878ef125781df73652521e2e5/docs/r1/PLAN.md#10-open-decisions
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/17cbc64d6cad5433f0dfadf87b9d9ff3d4ea7d26/reports/20261203-15-local-round-forestcover-28c4cfa0.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/28c4cfa0807f7896d508d9914230ae289cd0858a/reports/20261203-16-round.md
[etth1]: https://github.com/dowlingwong/Agent_paper_B/blob/0c9fcc8e73b345c878ef125781df73652521e2e5/docs/r1/reports/g5_t1_release_inputs_addendum_3_20261203/RECORD.md
