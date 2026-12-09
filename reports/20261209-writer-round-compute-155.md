# Writer round after D.3b production completion

for: coordinator

- **Round and bases.** `writer-round-20261209-compute-155`. Published research base `b6a7e4613e9262f294cac0a39e0d490e1f6ab520`; refreshed coordinator queue `c8591b593f03049e39ce0d81f5b49b8c99eb1422`; report branch `writer-20261209-round-compute-155` based on `coord/writer` at `d8b11e636d27c39c45fc6565d225a03b05cbcd34`. The queue routes the D.3b admission review. The Writer card list and priority are unchanged. [Queue][queue] · [Previous round](20261209-writer-round-e5211687.md)
- **Question, method, result and claim.** Which control decisions improve final gain at the same budgets? D.3a compared paired campaigns on 126 instances across seven tasks, with up to 20 worker runs and 80 manager calls per campaign. Ten fresh seeds measured the final incumbent's improvement over its start. Adding noise-aware control to duplicate and no-op filtering changed audited gain by −0.033 task-noise units (A2 − A0R, unadjusted 95% t interval [−0.167, +0.101], Holm-adjusted p = 1.00). The experiment did not establish a gain from that change at those caps. D.3b tests whether learned forecasts improve that outcome over A2's constant forecast on the same instances and caps. The paired effect awaits the terminal audit and frozen analysis. [Published D.3a analysis][analysis] · [Signed D.3b note][note]
- **Draft tests.** Manuscript repository `https://github.com/dowlingwong/paper_B_manuscript`, branch `main`, exact commit `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6`, matching the research pin. Both README `latexmk` builds exited 0. The gate non-pass preview has **47 pages** and the gate-pass preview has **45 pages**. References start on page 8 in both drafts. Rendered all pages and inspected both overviews. Each final log has three existing overfull boxes (maximum 16.61 pt), zero LaTeX or package warnings, and zero undefined references. D.3b, the offline gate, C1, conditional A6, D.3c and reference results retain placeholders. [Manuscript][manuscript] · [Build commands][build]
- **Review.** This round verified an existing manuscript and reports status. `writer/20261206-02` remains delivered at manuscript branch `writer-20261206-02-t1-release-done`, exact tip `32cea0b559e257cb25e3a50941c364d2e7eea974`, with both builds passing at 46/44 pages. Its claim sheet is published at `55a6bf0e548d6c1d5127344e000d58b2e06ba6dd`; the manuscript still awaits coordinator tier-D disposition. `writer/20261208-01` is complete at the current PR heads. The coordinator verdicts are **ACCEPTED WITH MINORS** for the plans PR and **ACCEPTED** for the manuscript PR. [T1 delivery](20261206-02-t1-release-done.md) · [Author PR recheck](20261208-01-author-pr-recheck.md) · [Coordinator re-review][rereview]
- **Next Writer action.** Check the T1 review and the next dispatch. Insert D.3b estimates, intervals and declared readings once the reviewed frozen paired analysis is published and dispatched. Keep the offline gate and C1 pending their separate release and review conditions. [PLAN §10][plan] · [Post-freeze amendment][postfreeze]

| Lane | State and next dependency |
| --- | --- |
| Writer | Idle. The refreshed queue has no runnable Writer card. The tracked research edits are from the historical claim-sheet branch and remain parked. |
| D.3b production, `compute/20261208-01` | Complete. Compute verified 14/14 original seals for run `d3b-prod-20261208-a`. Attempt `d3b-prod-20261208-a-a05`, supervisor PID `2612872`, exited after `run_done`. Chunk 14 sealed at 20:45:55 UTC with 351/351 charged worker runs successful. Stage accounting was 673 failures in 5,012 charged runs (13.43%, below 18.53%) and 0 A5 fallbacks in 2,675 forecasts. These are execution checks. The recorded production job needs no retry. [Compute 155][compute] |
| D.3b admission and terminal audit | Compute delivered `COMPLETION.json` and `ADMISSION.json` on `compute-20261209-d3b-admission-b` at `877fa9a2cb97cb918a03fd53639642fa1e261dbf`. The admission receipt reports §10 PASS. The builder is **ACCEPTED WITH CONDITIONS C1–C6** at `956fdfa9a462dc8480208bdb3c78daff70465690` for `2fd7bb2bcd2b024b77d5abf94db0468ee94b53e9`; the exact receipt's independent verdict is pending. The coordinator routed review at `c8591b59`. Audit B `eb85fff43947efcdb124ac4a19e2b30a8b761ec7` is independently **ACCEPTED** and published. Prep job `d3b-audit-b-checkout-20261209b` exited successfully on deepthought; the Ada stage checkout clone was preparing at PID `1106388` at Compute's snapshot. Next check the accepted admission digest and coordinator clearance, then sealed-input staging, terminal audit, G7 and the single frozen analysis. [Queue][queue] · [Compute bundle][bundle] · [Audit B review][audit-review] |
| Offline gate and C1 | A3 and the full A5 family are frozen. A4's supplementary freeze or recorded permanent omission precedes signed test/evaluation release and the single primary gate read. If post-freeze unit 5 is bound, the label-free chain check precedes release and C1 calculation. If unit 5 stays unbound, record the declared C1 omission. [PLAN §10][plan] · [Post-freeze amendment][postfreeze] |
| Step5, `compute/20261209-01` | Held before the smoke by run-key setup. Compute verified the writable output directory on deepthought and recorded zero paid requests and no running Step5 process. Check the key setup, then the smoke receipt and the author's billing confirmation before bulk inference. [Compute 155][compute] |
| Other lanes | Compute's checkpoint reports deepthought without an audit or HTCondor job, TASL-2 and TASL-7 idle, and one foreign process on the just-released Ada card. Gemma `gemma-context-retry2-20261208c` awaits post-D.3b disposition. D.3c and HPO-REF await their reviewed and signed launch paths. [Compute 155][compute] · [Local checkpoint][local] |

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `b57e07614a4731bf06e12d04d0be57c7ee18635869d13195b592dea0d0d96699` |
| Coordinator STATE | `3e98d5c9e644080b31f89495c719071497256515ed410b31954b49d58be2dda7` |
| Published D.3a analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| Signed D.3b authorization | `3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4` |
| Published audit B review | `f80c066df2f6721389b12ed1a4f705ec46f9ac66fb420decfb40ab02dac47bad` |
| Compute report 155 | `c7167fc5a46d8d3b643b819898d7960ae2aea45acdd81cf816a775aeba7b8ca9` |
| Completion receipt, rehashed from the Compute branch | `922f5ae785438c0cfc69bb59c6379222ada5d8be197fa05d76b89dec5b521479` |
| Admission receipt, rehashed from the Compute branch | `7328707765272348bdba725c4db4755720a216d0fdd946215404b3203389bc30` |
| Chunk 14 original seal, verified by Compute | `dc3ea465fc23b6af0f50f0164319f05585d8314e8a77aef0e4608f92e37b1369` |
| Gate non-pass preview PDF | `58c1158bfdfc1f07b285f948ab7c6b4af54b1e4331c24d67c54c353fac783d81` |
| Gate-pass preview PDF | `d7b25b8c0822d31a62daa3d40d3cf5c52e08d757ce73f1db11d8c74e44b99208` |

**Decided alone.** Fetches in both original checkouts were denied a write to `FETCH_HEAD`. Used isolated Git metadata inside each assigned worktree and preserved the parked edits. Used `TZ=UTC`, `SOURCE_DATE_EPOCH=1796774400` and `FORCE_SOURCE_DATE=1` for the desk builds. Host and job status comes from the owner's timestamped checkpoint. Writer submitted zero jobs and accessed zero protected outcomes.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/c8591b593f03049e39ce0d81f5b49b8c99eb1422/STATE.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/b6a7e4613e9262f294cac0a39e0d490e1f6ab520/docs/r1/PLAN.md#10-open-decisions
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/b6a7e4613e9262f294cac0a39e0d490e1f6ab520/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[note]: https://github.com/dowlingwong/Agent_paper_B/blob/b6a7e4613e9262f294cac0a39e0d490e1f6ab520/docs/r1/authorizations/d3b_20261208.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6/README.md#build-a-draft
[rereview]: https://github.com/dowlingwong/Agent_paper_B/blob/c8591b593f03049e39ce0d81f5b49b8c99eb1422/reviews/20261209-author-prs-coordinator-rereview.md
[postfreeze]: https://github.com/dowlingwong/Agent_paper_B/blob/b6a7e4613e9262f294cac0a39e0d490e1f6ab520/docs/r1/authorizations/C3_SWEEP2_PREREG_AMENDMENT_POSTFREEZE_20261123.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/b787b04b9bc52df53fcedafec55c928a1e639bcf/reports/20261209-155-d3b-14-seals-completion-admission.md
[bundle]: https://github.com/dowlingwong/Agent_paper_B/tree/877fa9a2cb97cb918a03fd53639642fa1e261dbf/docs/r1/reports/d3b_admission_20261209
[audit-review]: https://github.com/dowlingwong/Agent_paper_B/blob/b6a7e4613e9262f294cac0a39e0d490e1f6ab520/docs/r1/reviews/D3B_TERMINAL_AUDIT_B_REVIEW_20261209.md
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/7fe1140470ecd18294fb9d9c37d750c213f06584/reports/20261209-local-round-compute-155.md
