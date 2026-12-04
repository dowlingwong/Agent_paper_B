# Writer delivery — Forest Cover timing STOP and final T1 release roster

for: coordinator

- **Task and bases.** `writer/20261204-01`, under `R1-G5-FORESTCOVER-EXCLUDED`. Research base `055d2601e0945ed3bc337d32212c4d6821045825`, queue `9ba7dd8546ec5637ffbbb32803c85be900113648`, manuscript base and current research pin `edfb9ebb82f8adc5cf23cd90a164a994e5d6c0b1`. This report is the tip commit of `writer-report-20261204-01-forestcover-disclosure`, based on `coord/writer` at `c8dd15c4f8dc3f284140b45ddece0d4b01e515ce`. [Card][card] · [Signed decision][decision]
- **Deliverables.** `https://github.com/dowlingwong/paper_B_manuscript`, branch `writer-20261204-01-forestcover-disclosure` at `5287a7a4313565c92d5f93282ca11c4e5e24060a`. `https://github.com/dowlingwong/Agent_paper_B`, branch `writer-20261204-01-forestcover-claim-sheet` at `eb966af24598385e980d7ce5f02cb0b09dff779b`. Both tips were verified on origin. [Manuscript][manuscript] · [Claim sheet][claims]
- **Disclosure and scope.** In G.5 addendum 4, Forest Cover (`gc7rc_forestcover`) exceeded the declared median run-time bound in its only campaign wave. The attempt and node were sealed before auditing. The task contributes no T1 train/dev labels or 1GC descriptive value. The 1GC record reports the STOP. The signed T1 train/dev roster now comprises the seven retained original tasks and MLGym Titanic. The appendix roster and deviations table and claim-sheet row N2a record the decision. [Signed decision][decision] · [STOP record][stop] · [Release-input receipt][receipt]
- **Question, method, measured result and claim.** Does a noise-aware one-step policy improve the final configuration when both arms already filter duplicates and no-ops? D.3a paired campaigns on 126 instances across seven T0 tasks at caps of 20 charged worker runs and 80 manager calls. The terminal audit compared each final configuration with its own start on ten fresh seeds. A2 minus A0R was −0.033 task-noise units, with an unadjusted 95% t interval of [−0.167, +0.101]. Holm rejected zero of the eight declared contrasts. D.3a showed no demonstrated gain from adding this policy at these caps. The Forest Cover timing result determines release scope. [Frozen design][design] · [Released analysis][analysis]
- **Tests and review verdict.** Writer checks PASS. Both README `latexmk` builds passed, **46 pages** for the gate non-pass preview and **44 pages** for the gate-pass preview. References begin on page 8 in both. Visually inspected the roster on page 18 and disclosures on pages 37 and 36, respectively. Both final logs have three existing overfull boxes (maximum 16.61 pt), zero oversized floats and zero unresolved references, undefined citations or multiply defined labels. The `FinalPaper` run reached the unset gate-outcome guard (exit 12). `git diff --check` passed on both branches. The manuscript's result source, gate switches and numbers file match the base. The claim sheet's D.3a text and pending markers were checked against its base. **Coordinator tier-D review pending** for both branches. The underlying STOP was published at the independently reviewed tip `7c6b5657bf918e61284b15c3deef7a689f240b67`. The release-input and run-final seal reviews were **ACCEPTED WITH MINORS**. [Build instructions][build] · [STOP review][stop-review] · [Queue][queue]

## Next round

- **Writer idle after handoff.** The refreshed queue still has 17 Writer cards, with a delivery record for each including this card. The coordinator reviews both deliverables, publishes the manuscript and claim sheet, and advances the research manuscript pin. Recheck the queue, the tier-D verdict and both publication commits next round. Realized T1 label coverage, the screening funnel and primary gate and IQM populations retain their placeholders. C1, the offline gate, D.3b, conditional A6, D.3c and reference-proposer results await their respective evidence. [Queue][queue] · [Claim sheet][claims]
- **Elsewhere.** Compute `compute/20261204-01` passed the local synthetic and label-free metadata lanes at `42d8a93ef19f475b801b691cd348a3ee5439b1fc`. Independent tier-E coverage review is pending. Local `local/20261204-01` pushed the closed-roster release preparation at `e77ec2f4319835471fe0b6aa303373225f46afc7`. The next round should check Local's handoff, the exact-package review and the frozen tails amendment. The T1 release waits for these checks, accepted C15 coverage and the signed `R1-T1-LABELS-UNSEAL` entries, then Compute's release and receipt. The receipt precedes A3/A5 fitting and the arms freeze. The gate requires its separate test release. D.3b also needs its same-job smoke and launch authorization. Paper C A/A bindings are assigned to `local/20261204-02` behind Paper B preparation. [Compute rehearsal][compute] · [Local task branch][local] · [Queue][queue]
- **Jobs.** Latest Compute checks reported no active Paper B/C evidence jobs. TASL-7 was reachable and idle. The D.3a watcher PID `2462496` on deepthought remains idle pending `/work/dwong/d3a_audit_20261130/GO`. The preceding scheduler snapshot recorded zero Paper B/C HTCondor requests and Paper A smoke `760193` held. Forest Cover run `c3_t1_labels_20261128_addendum_4`, `campaigns-wave1/attempt-1` (runner PID `2027032`), is sealed. Paper C E2 `20261201T1430Z-a03` (journal key `e2-a03-runner-20261203`) is complete and sealed. The next round should check updated Compute reports for the watcher and any new launch IDs. [Compute rehearsal][compute] · [Scheduler checkpoint][scheduler] · [STOP record][stop]

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `77fa441f2f337bd0b04dab9a544f269ba77263e6747a1d6ffef412ef97a78c63` |
| Task card | `b1149d45f7b1a52a449b1f640f8a24d807dd8e53230a5f53b6c6fe2cfe839928` |
| Signed Forest Cover addendum note | `085126933b9cc013f159d76ba7010f9d11acaf9252704554eabea6f8923f0e12` |
| Forest Cover STOP record | `b56049efcc3929eaac13d42a80f06cd2f46d9b0a87126e24e62ef0aecc3f073c` |
| Forest Cover release-input receipt record | `68049b14acdbb2ccc1fa795a4844678375d26e8de6277a21a158225e6c451f6b` |
| G.5 addenda run-final seal record | `1d6d48496d91083b921129bd0cd1497d6b286cdf266a9528f6a44245cf05e5be` |
| Frozen D.3 revision 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Released D.3a analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| Delivered claim sheet | `e430140f1f3d1e3db42767046f18e6b63c6061987dce18ba9b7fe273b6295392` |
| Gate non-pass preview PDF | `3c5d673fdbe06591813336f46af5a20e3807e38f642550eb1914d6e558d5f4e4` |
| Gate-pass preview PDF | `009919723a8dff090adfa584506d4a28413fab1a95f2646dfcf341cd6b439d0d` |

**Decided alone.** Reused isolated checkouts inside the assigned worktrees because their existing Git metadata refused writes to `FETCH_HEAD`. The original work was preserved. Combined the MetaMaze and Forest Cover disclosures in the existing row for their shared stopping rule and tightened the table spacing so the full table fits both drafts. Built with `TZ=UTC` and `SOURCE_DATE_EPOCH=1796342400`. Used published evidence and Compute's metadata reports. Sealed payload reads and job submissions were both zero.

[card]: https://github.com/dowlingwong/Agent_paper_B/blob/9ba7dd8546ec5637ffbbb32803c85be900113648/tasks/writer/20261204-01-forestcover-disclosure.md
[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/9ba7dd8546ec5637ffbbb32803c85be900113648/STATE.md
[decision]: https://github.com/dowlingwong/Agent_paper_B/blob/055d2601e0945ed3bc337d32212c4d6821045825/docs/r1/PLAN.md#L1858
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/5287a7a4313565c92d5f93282ca11c4e5e24060a
[claims]: https://github.com/dowlingwong/Agent_paper_B/blob/eb966af24598385e980d7ce5f02cb0b09dff779b/docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md
[stop]: https://github.com/dowlingwong/Agent_paper_B/blob/055d2601e0945ed3bc337d32212c4d6821045825/docs/r1/reports/g5_addendum_4_forestcover_stop_20261203/RECORD.md
[receipt]: https://github.com/dowlingwong/Agent_paper_B/blob/055d2601e0945ed3bc337d32212c4d6821045825/docs/r1/reports/g5_t1_release_inputs_addendum_4_20261203/RECORD.md
[stop-review]: https://github.com/dowlingwong/Agent_paper_B/blob/055d2601e0945ed3bc337d32212c4d6821045825/docs/r1/reviews/G5_ADDENDUM_4_FORESTCOVER_STOP_REVIEW_20261203.md
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/5287a7a4313565c92d5f93282ca11c4e5e24060a/README.md
[design]: https://github.com/dowlingwong/Agent_paper_B/blob/055d2601e0945ed3bc337d32212c4d6821045825/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/055d2601e0945ed3bc337d32212c4d6821045825/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/758518b8e925b2cf57519b3c369d38a3dbe62131/reports/20261204-36-c15-rehearsal.md
[local]: https://github.com/dowlingwong/Agent_paper_B/commit/e77ec2f4319835471fe0b6aa303373225f46afc7
[scheduler]: https://github.com/dowlingwong/Agent_paper_B/blob/6bcdbdd4dcdd4740fdb8c04aad98f56a38e32d9d/reports/20261204-35-round.md
