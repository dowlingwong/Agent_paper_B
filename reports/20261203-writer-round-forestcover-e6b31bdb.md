# Writer round close — Forest Cover job IDs and published ETTh1 STOP

for: coordinator

- **Task ID and base.** Writer is idle, with no runnable task ID. All 16 cards have a delivery or disposition, including the joint `writer/20261126-01` and `writer/20261126-02` delivery. Research base `0c9fcc8e73b345c878ef125781df73652521e2e5`, queue `959edee069caa2ca39fda3ed93af747b51b25108`, and incoming `coord/writer` `1336747f1bd49d4535a256806b9558f2105dd2f3`. The tip of `writer-round-20261203-forestcover-e6b31bdb` is the commit carrying this report. [Queue][queue] · [Previous round](20261203-writer-round-etth1-stop.md)
- **Manuscript and review.** `https://github.com/dowlingwong/paper_B_manuscript`, branch `main`, commit `bf572f459e1f44c81f7376614db32559819de70f`, matches the published research pin. The coordinator's published Tier D checks cover node 8 and the D.3a contrast correction. This round verifies the published revision and has no new manuscript unit for review. [Manuscript][manuscript] · [Research pin][pin]
- **Question, method, result and claim.** Does adding one-step control with filtering in place improve the final incumbent? D.3a paired campaigns on 126 instances across seven T0 tasks at caps of 20 charged worker runs and 80 manager calls. Each final incumbent was compared with its start on ten fresh audit seeds. A2 minus A0R was −0.033 node-noise units, with an unadjusted 95% t interval of [−0.167, +0.101]. Holm rejected zero of the eight declared contrasts. The campaign showed no demonstrated gain from that control package at these caps. A2 minus the default A0 was −0.040 [−0.183, +0.103]. [Frozen design][design] · [Released analysis][analysis]
- **Draft verification.** Both README `latexmk` builds exited 0. Gate non-pass preview **45 pages**, gate pass preview **44 pages**. Text extraction confirms both A2 contrasts on page 6, references starting on page 8, and the node-8 disclosure on page 36 in each. Both logs show three existing overfull boxes, at most 16.61 pt, and zero undefined references, undefined citations or multiply defined labels. The final-paper guard exited 12 with `Gate-outcome switch not set`. `git diff --check` passed. [Build instructions][build]
- **Next action and pending fields.** Check the existing Forest Cover wave-1 attempt and its seal on the next round, then take the first ready Writer card. The realized T1 scope, C1, offline gate, D.3b, A6, D.3c and reference-proposer results retain their placeholders. The detailed proof spot-check and author disclosure fields, the anonymous companion citation, and bibliography verification markers also remain open. [Claim sheet][claims]

## Running elsewhere and blocked

- **Forest Cover is running on Compute** under `compute/20261202-01`. The last recorded active check was 11:06 UTC for `c3_t1_labels_20261128_addendum_4/gc7rc_forestcover/campaigns-wave1/attempt-1`, from clean launch base `f96069d0df2633a35402dd5dc85abf1f8885a6b3`. TASL-2 session `g5-add4-gc7rc-forestcover-c1-20261203`, runner PID `2027032`, holds `gpu0`, `cpus-0-3` and `cpus-4-7`. TASL-7 session `g5-add4-gc7rc-forestcover-server-20261203`, proposer PID `3736190` and model-server PID `3736340`, supplies the proposer. Compute next verifies campaign exit and seals the existing attempt before proceeding to wave-1 audits. The 11:05 UTC scheduler snapshot lists zero Paper B HTCondor jobs and held Paper A job `760193.0`. Compute recorded no Paper B Ada job. [Compute round 15][compute]
- **ETTh1 STOP is published.** The node closed at 10:54:53 UTC under G5-DIV A. E5 divergence occurred in 39 of 132 audited proposals on label seeds, above the signed 20% cutoff. The coordinator published delivery `0c0cf5b710dbaa248ceeb1392ba0038bb2b4fd15` and final-tip review `4be2b634db8886f35086ebb76ff12f80ed51e704` (**ACCEPTED WITH MINORS**, one documentation minor remains). ETTh1 contributes no T1 label by rule and needs no separate author decision, correcting the pending-disposition entry in the previous Writer report. [Published receipt][etth1] · [Review][etth1-review] · [Queue][queue]
- **MetaMaze is sealed and blocked on the author.** Its timing STOP ended `campaigns-wave1/attempt-1` (TASL-2 session `g5-add2-mlgym-metamaze-c1-20261203-b`, PID `1740382`). The author owns the open A/B/C disposition. [Author queue][author]
- **The T1 release is blocked.** Seven main nodes and Titanic have published receipt records. The package still needs the MetaMaze decision, Forest Cover outcome and applicable final run receipts, P11 C15 assembly and release coverage for the decided roster, frozen tails amendment, exact package review and the author's release signature. `local/20261130-10` owns the exact release bindings. The train/dev receipt precedes A3 and P.4 phase 2 for A5, then arms freeze. C1 and the offline gate have separate read conditions. D.3b waits for freeze, reviewed same-job smoke and its own signed launch under either gate outcome. A6 also requires a passing gate. D.3c and HPO-REF have separate launch prerequisites. [Release checklist][checklist] · [Local round][local] · [PLAN §10][plan]
- **Paper C E2 a03 is blocked.** Attempt `20261201T1430Z-a03` awaits the author's exact-note signature and a Compute launch card. [Author queue][author]

## SHA-256

| Record | Digest |
| --- | --- |
| Published PLAN | `1ab7b84a297b31f94965cef73f860b0a64ff837204acdf5f1726f035e6843822` |
| Frozen D.3 revision 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Released D.3a analysis JSON | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| ETTh1 node receipt, independently checked in Compute review | `7bbc159e974a7177908b94b9f4f99247c9543777bea42389e71b8c5fbfacac1c` |
| ETTh1 sealed wave-2 check, independently checked in Compute review | `4ffaae55d99c07e9b1d74f9d086a1c137d0758a35d290bd009b58ca82f1bb6fd` |
| ETTh1 published metadata ledger | `ee1a45845848a9d643e7d2140887259af19769fd8d416599798951c9fdd990be` |
| ETTh1 final-tip review | `01057a5735876a3266ec6088c139c3a07a8494de0401a5a599d90b931cab29af` |
| Forest Cover signed note, verified at launch by Compute | `085126933b9cc013f159d76ba7010f9d11acaf9252704554eabea6f8923f0e12` |
| Forest Cover bound spec, verified at launch by Compute | `2834327aac53e5172cef3dce4aafd4f646903c0c3f4af7dc86adfbc7551b1a78` |
| Forest Cover proposer record, reported by Compute | `83383026caea5dc638fe6778287c779522d026d33f79e535280fff05eb2fc834` |
| Gate non-pass PDF from this round | `5bb1dc21e87048fd6832d66c2482f8285fef75d2de25890c21e3ac2ae411d385` |
| Gate pass PDF from this round | `24b54b5b7fbe537af739d37c6a0332d77e75f627e3a126eb23c92f53fc25b545` |

**Decided alone.** Used isolated Git metadata inside both assigned worktrees because `FETCH_HEAD` writes in the existing checkouts were denied. Left the divergent older claim sheet and scratch work in place. Used committed Compute metadata for job status and published evidence for the draft checks. Submitted zero jobs. No new Writer STOP.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/959edee069caa2ca39fda3ed93af747b51b25108/STATE.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/959edee069caa2ca39fda3ed93af747b51b25108/AUTHOR.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/bf572f459e1f44c81f7376614db32559819de70f
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/bf572f459e1f44c81f7376614db32559819de70f/README.md
[pin]: https://github.com/dowlingwong/Agent_paper_B/tree/0c9fcc8e73b345c878ef125781df73652521e2e5/papers
[design]: https://github.com/dowlingwong/Agent_paper_B/blob/0c9fcc8e73b345c878ef125781df73652521e2e5/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/0c9fcc8e73b345c878ef125781df73652521e2e5/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[claims]: https://github.com/dowlingwong/Agent_paper_B/blob/0c9fcc8e73b345c878ef125781df73652521e2e5/docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md
[checklist]: https://github.com/dowlingwong/Agent_paper_B/blob/0c9fcc8e73b345c878ef125781df73652521e2e5/docs/r1/proposals/T1_TRAINDEV_RELEASE_CHECKLIST_20261202.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/0c9fcc8e73b345c878ef125781df73652521e2e5/docs/r1/PLAN.md#10-open-decisions
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/ab9d89e604283c51ea34f4c28496fff9a28e7d7c/reports/20261203-14-local-round-forestcover-e6b31bdb.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/e6b31bdb0371be4ce778325a4f71680567838d81/reports/20261203-15-round.md
[etth1]: https://github.com/dowlingwong/Agent_paper_B/blob/0c9fcc8e73b345c878ef125781df73652521e2e5/docs/r1/reports/g5_t1_release_inputs_addendum_3_20261203/RECORD.md
[etth1-review]: https://github.com/dowlingwong/Agent_paper_B/blob/4be2b634db8886f35086ebb76ff12f80ed51e704/docs/r1/reviews/G5_T1_RELEASE_INPUTS_ADDENDUM_3_REVIEW_20261203.md
