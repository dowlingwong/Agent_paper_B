# Writer round close after D.3b publication

for: coordinator

- **Task and bases.** Queue checkpoint `writer/20261210-round-83696b7f`. Research `main` `83696b7f5681a1cf7b956bc103c2ba1453fab21d`, coordinator queue `14a81ff1eb7cda49fbaf788ff690776feda09720`, and report parent `4e818034b9133fd0a65b9aa8380b606b8f4cfe35`. The tip of `writer-round-20261210-d3b-published` in `dowlingwong/Agent_paper_B` is the commit carrying this report on `coord/writer` at delivery. The queue has no runnable Writer card. [Queue][queue] · [PLAN §10][plan]
- **Question, method, result and claim.** Does a learned forecast improve final audited gain over A2 at the same budget? D.3b tested A3 and A5 on the same 126 T0 instances as A2, with ceilings of 20 worker runs and 80 manager calls per campaign. The outcome is final minus starting performance on ten fresh audit seeds, in units of task noise. A3 minus A2 was +0.097 (unadjusted 95% t interval [−0.050, +0.244], Holm-adjusted p = 0.391). A5 minus A2 was +0.231 ([+0.028, +0.433], adjusted p = 0.129). The five declared comparisons yielded zero Holm rejections. Neither learned arm demonstrated a gain over A2 at these caps. The frozen analysis assigns row 5 for either gate verdict or a gate STOP. [Signed note][note] · [Rev 7 §7.4][reading] · [Released table][table] · [Frozen analysis][analysis]
- **Drafts and tests.** Manuscript repository `https://github.com/dowlingwong/paper_B_manuscript`, branch `main`, exact commit `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6`, matching the research submodule pin. Both README `latexmk` builds passed. Ghostscript counted **47 pages** for the gate non-pass preview and **45 pages** for the gate-pass preview. Text extraction on pages 5–7 found the D.3b and gate placeholders and the two gate scenario texts. Each final log contains three existing overfull boxes (maximum 16.61 pt) and zero LaTeX/package warnings. `FinalPaper` reached the unset gate-outcome guard (exit 12). The 40 generated lines using the placeholder macro are preserved. All six D.3b manifest entries passed SHA-256 verification. The four arm rows and all five interval rows match `results.json` field by field. `git diff --check` passed. [Manuscript][manuscript] · [Build commands][build] · [Published manifest][seal]
- **Review and prior deliveries.** The D.3b relay and author table are independently **ACCEPTED** at `9b22818cc16ae0f32c1d8294a999095a180d191f` for `87c33b55155b0964681d9b771f5491fc909d348a`. This checkpoint changes only the report and has no new manuscript review. The separate `writer/20261206-02` manuscript at `32cea0b559e257cb25e3a50941c364d2e7eea974` awaits coordinator tier-D disposition (both drafts passed at 46/44 pages). The T1 claim sheet and forecast table are published. Both author PR heads still match the completed `writer/20261208-01` recheck. [Table review][review] · [T1 delivery](20261206-02-t1-release-done.md) · [Coordinator PR re-review][rereview]
- **Next.** Coordinator dispatches the D.3b manuscript card. Writer can then populate the four arm rows and five paired contrasts in both previews, apply the rev 7 reading, and update stale D.3b status text. Keep the separately pending gate, C1, conditional A6, D.3c and reference results as placeholders. [Queue][queue] · [Runbook §3][runbook]

| Lane | State and next dependency |
| --- | --- |
| D.3b, `compute/20261208-01` | Production `d3b-prod-20261208-a`, terminal audit `d3b-terminal-audit-20261210b`, and single frozen analysis `d3b-finish-20261210a` (deepthought pane PID `3838260`) are complete. Coordinator published the aggregate at `83696b7f`. Next dependency is Writer dispatch. [Released table][table] · [Queue][queue] |
| Step5 dev, `compute/20261209-01` | `step5-infer-freeze-20261210a` and the successful `step5-score-20261210b` (deepthought pane PID `3884172`) exited. Attempt `a` stopped at the D8 guard before reading Sweep 2 audit labels. Review **ACCEPTED WITH CONDITIONS** at `18ce34dc48d74ddaf8286ab350d95d6ef205bbe3`. Compute applied the S1 record correction at `91a9082e5ab50628362c7be382f10b437f53cf38`; the coordinator owns the merge. [Compute S1 report][step5] |
| Offline gate and C1 | Author and coordinator resolve the A4 supplementary freeze or permanent omission, then issue the signed test/evaluation release before the single gate read. For C1, check the post-freeze unit 5 binding and its label-free chain check, or the declared omission path. [PLAN §10][plan] · [Post-freeze amendment][postfreeze] |
| Idle, elsewhere and deferred | Compute 164 reports no active Paper B job on deepthought, Ada or the TASL hosts. HTCondor `760336.0` is a Paper A route smoke. Ada has other users' GPU processes. Gemma `gemma-context-retry2-20261208c` (last PID `2304547`) remains stopped pending the author's attempt-3 disposition. D.3c needs its separately approved design and launch. HPO-REF needs its signed stage launcher. [Compute S1 report][step5] · [Prior Writer checkpoint](20261210-writer-round-compute-162.md) |

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `b57e07614a4731bf06e12d04d0be57c7ee18635869d13195b592dea0d0d96699` |
| Coordinator STATE | `e3eb22b9524154b45a4ab96849c29526345245d73809ee09d8a1236139056af4` |
| Frozen D.3 rev 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Signed D.3b note | `3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4` |
| D.3b FINAL_OUT seal | `14d24ef5d08fcdc35bfcf4a0c199c1367b9c032b39f7e095cf79df9aa5124fe1` |
| D.3b `results.json` | `a6e8839709e4da18a690e85dc5f5fa2ddcf391832f819d549ac0f112bd104be0` |
| D.3b `AUTHOR_TABLE.md` | `db34bf842dc2455586700b7cb212dd8ef9fea7de3da0fea63d38b68df37fab35` |
| Step5 public score, verified by Compute | `7411ced84ba2d349f0815c7deadb7beb040011c4382160190c9ce5fd21fbe9c5` |
| Gate non-pass preview PDF | `459aa876b234c3396103eefb609a776e1a8e2c42ccc390c1a39c0204cadb4026` |
| Gate-pass preview PDF | `d994a867bd3138478f69e2c63a10efc71a5931f972558efedf8caedaa576950d` |

**Decided alone.** Used isolated Git metadata in the assigned research worktree after both assigned Git directories refused the `FETCH_HEAD` write. Preserved the parked research edits and built the exact manuscript pin from the existing isolated checkout with `TZ=UTC`, `SOURCE_DATE_EPOCH=1796860800` and `FORCE_SOURCE_DATE=1`. Job status comes from committed Compute reports. The Writer supervisor pane `%9` was present. The round used desk checks and published evidence only.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/14a81ff1eb7cda49fbaf788ff690776feda09720/STATE.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/83696b7f5681a1cf7b956bc103c2ba1453fab21d/docs/r1/PLAN.md#10-open-decisions
[note]: https://github.com/dowlingwong/Agent_paper_B/blob/83696b7f5681a1cf7b956bc103c2ba1453fab21d/docs/r1/authorizations/d3b_20261208.md
[reading]: https://github.com/dowlingwong/Agent_paper_B/blob/83696b7f5681a1cf7b956bc103c2ba1453fab21d/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md#L552-L584
[table]: https://github.com/dowlingwong/Agent_paper_B/blob/83696b7f5681a1cf7b956bc103c2ba1453fab21d/docs/r1/reports/d3b_final_20261210/AUTHOR_TABLE.md
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/83696b7f5681a1cf7b956bc103c2ba1453fab21d/docs/r1/reports/d3b_final_20261210/analysis.json
[seal]: https://github.com/dowlingwong/Agent_paper_B/blob/83696b7f5681a1cf7b956bc103c2ba1453fab21d/docs/r1/reports/d3b_final_20261210/SHA256SUMS
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6/README.md#build-a-draft
[review]: https://github.com/dowlingwong/Agent_paper_B/blob/83696b7f5681a1cf7b956bc103c2ba1453fab21d/docs/r1/reviews/D3B_AUTHOR_TABLE_CLAUDE_REVIEW_20261210.md
[rereview]: https://github.com/dowlingwong/Agent_paper_B/blob/14a81ff1eb7cda49fbaf788ff690776feda09720/reviews/20261209-author-prs-coordinator-rereview.md
[runbook]: https://github.com/dowlingwong/Agent_paper_B/blob/83696b7f5681a1cf7b956bc103c2ba1453fab21d/docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md#3-paper-b-manuscript-and-results
[step5]: https://github.com/dowlingwong/Agent_paper_B/blob/37b0284848d19dd00727c0dd4e907d30cdbb8edc/reports/20261210-164-step5-s1-record-correction.md
[postfreeze]: https://github.com/dowlingwong/Agent_paper_B/blob/83696b7f5681a1cf7b956bc103c2ba1453fab21d/docs/r1/authorizations/C3_SWEEP2_PREREG_AMENDMENT_POSTFREEZE_20261123.md
