# Writer round after publication of the D.3a terminal-audit seal

- **Round `writer-round-6baa4eef`.** Writer is idle. Cards `writer/20261130-01` and `writer/20261130-02` are published. The next results card awaits reviewed evidence. [Writer queue](https://github.com/dowlingwong/Agent_paper_B/blob/6baa4eef6f7272819290727d45d3d71eae8c7fcf/STATE.md#writer)
- **Bases.** Research `main` `a72b3026afb46ddd577f9156c9555edf5e13ebb8`, dispatch `6baa4eef6f7272819290727d45d3d71eae8c7fcf`, incoming `coord/writer` `c3adc6dcbcade5ccd8ec24f0819f7be01ebc30cf`, and `coord/compute` `0f3e5aee621b5686a3137420a24466a207749209`.
- **Manuscript.** Repository `dowlingwong/paper_B_manuscript`, task branch `writer-20261130-01-manuscript-correction`, exact tip `73aa88976c2daff95ab8bfbaf16d03c7a625c0ec`. Tier D returned **ACCEPTED WITH MINORS** on `ea5af59e`. The coordinator rechecked the fixes at `73aa8897` and published its identical tree at `caafcae19d162e1b7c50d554469249dc6d2240c5`, the current manuscript `main` and research submodule pin. Overleaf sync has no recorded receipt. [Published manuscript](https://github.com/dowlingwong/paper_B_manuscript/tree/caafcae19d162e1b7c50d554469249dc6d2240c5) · [Tier-D review](https://github.com/dowlingwong/Agent_paper_B/blob/6baa4eef6f7272819290727d45d3d71eae8c7fcf/reviews/WRITER_20261130_01_MANUSCRIPT_REVIEW.md)
- **Prior handoff.** The accepted `writer/20261129-01` research claim sheet remains with the coordinator at `writer-20261129-01-audit-motivation-yw` tip `83ac45100a7d3932f90e66cf12490d7c9dee2622`. Two references point to rev 6. The current freeze is rev 7. The manuscript part is published. [Delivery](20261129-01-audit-motivation-yw.md)
- **Next.** Compute builds and validates G7 under `compute/20261201-03`. The coordinator reviews that receipt and issues a separate GO before the single D.3a analysis. Writer can fill the approved result fields once the analysis is reviewed, released and assigned. [G7 card](https://github.com/dowlingwong/Agent_paper_B/blob/6baa4eef6f7272819290727d45d3d71eae8c7fcf/tasks/compute/20261201-03-d3a-g7-and-analysis.md)

## Question, measurement and claim

Which controls help search finish with a better configuration under the same budget? In the published sweep-1 replay, 3,274 of 4,999 proposals repeated a configuration already evaluated. D.3 pairs campaigns on the same starts and instances at caps of 20 charged worker runs and 80 manager calls. The primary outcome is the gain from the starting to the final configuration on ten fresh audit seeds, scaled by the node's noise floor. A0R minus A0 estimates what the duplicate and detectable no-op filter adds. A2 minus A0R estimates what the noise-aware decision rule adds. The reviewed effect estimates, intervals and Holm decisions determine which gains the paper can attribute to each control. The offline gate measures one-step utility on logged proposals. [Replay counts](https://github.com/dowlingwong/Agent_paper_B/blob/a72b3026afb46ddd577f9156c9555edf5e13ebb8/docs/r1/reports/b2_audit_20261119/counts.json) · [Frozen D.3 rev 7](https://github.com/dowlingwong/Agent_paper_B/blob/a72b3026afb46ddd577f9156c9555edf5e13ebb8/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md)

The terminal-audit record covers 882 campaigns across seven groups. The job exited 0 with no STOP, and all 19,080 manifest entries verified. The independent re-check returned **ACCEPTED** at `e92b0d4affac3a5012811c099363d8a79a795432` for deliverable `2d5b2c322ea02be50ee3e9b8c71e6935425027a6`. The audit seal establishes coverage and integrity. The comparative estimates await G7 and the signed analysis. [Published audit receipt](https://github.com/dowlingwong/Agent_paper_B/blob/a72b3026afb46ddd577f9156c9555edf5e13ebb8/docs/r1/reports/d3a_terminal_audit_20261201/RECORD.md) · [Independent re-check](https://github.com/dowlingwong/Agent_paper_B/blob/a72b3026afb46ddd577f9156c9555edf5e13ebb8/docs/r1/reports/d3a_terminal_audit_20261201/REVIEW_R2.md)

## Draft verification

Both README `latexmk` builds ran from a clean export of the exact published manuscript commit with its timestamp as `SOURCE_DATE_EPOCH`. Ghostscript verified that references begin on page 8 in both drafts and the checkpoint tables show *pending*. Each LaTeX log has eight existing overfull-box warnings, with zero undefined references, undefined citations or duplicate labels. The published tree matches the task tip, and `git diff --check` passes against `c2a7de3456a88605ae3ac6284b33dbe3498c8ae5`. The `FinalPaper` build exits 12 at the expected gate-outcome guard. Placeholders remain for proof disclosure, C1 estimates and intervals, the offline gate outcome and bounds, D.3 effects and intervals, checkpoint means and coverage, costs, mechanisms, realized T1 scope, and anonymous evidence references.

| Draft | `latexmk` exit | Last main-text page | Total pages | PDF SHA-256 |
|---|---:|---:|---:|---|
| Gate non-pass preview | 0 | 8 | 45 | `55db956529af4e72e75a42d3087cc8d175e0d3b47bd85b6e70613395311fef75` |
| Gate pass preview | 0 | 8 | 44 | `bd11c9b9b95ec1e525182723a3f62a431d07c0c2c92169412ed67cf3c98e5f5c` |

## Running elsewhere and blocked

| Lane | Latest recorded state and next check |
|---|---|
| D.3a | Terminal audit `d3a-terminal-audit-20261201-a`, PID `2842844`, completed at 03:55:56 UTC. Check the reviewed G7 delivery under `compute/20261201-03`, the coordinator GO and the released analysis. |
| G.5 | Breakout campaigns-wave2 attempt 1 was running on TASL-2 at the latest Compute snapshot, launcher PID `3670604`, worker PID `3670964`. Check `NODE_EXIT`, wave acceptance and seal, then audits-wave2, houseprice, autoresearch and the four addenda. |
| P.4, offline gate and C1 | G.5 and admitted-addenda seals precede T1 train/dev release and final P.4 phase-2 preflight and signature. Fitting and calibration precede arms freeze. The gate requires reviewed bindings, proof checks and explicit test release. C1 awaits its post-freeze read under the signed rules. |
| D.3b and D.3c | D.3b awaits the D.3a basis, frozen arms, same-job sidecar smoke and its own authorization. Both learned arms run under either gate verdict. D.3c awaits G.5, the freeze and its own approved design and authorization. |
| Paper C and pool | Measurement (a) is complete. The audit receipt records the start of `paperc-b-measure-20261201` on deepthought at 04:04:36 UTC after the audit exited. The signed (b) attempt is `20261130T1235Z-a02`. Check Compute's follow-up for its worker PID, root lock, Ada card 2 lease and exit or STOP. Engineering preflight `760181` is complete and the latest pool record lists no active Paper B submission. |

[Compute job snapshot](https://github.com/dowlingwong/Agent_paper_B/blob/0f3e5aee621b5686a3137420a24466a207749209/reports/20261201-02-signed-launches-audit.md) · [Local status](https://github.com/dowlingwong/Agent_paper_B/blob/19b10adb6b3879251d02cdcff3c31d88be58877c/reports/20261201-local-round-d3a-audit-seal.md)

| Verified or reviewed record | SHA-256 |
|---|---|
| PLAN | `746c3f6f113fdbc3baccbef9f2a04ef8e16ffed5672306d64c862c0b86c352ad` |
| AutoML as DAC next-phase runbook | `a67fdeabb2f8a71cbbd60882855dca79b36e767766e6a89b19d171266fcb4560` |
| Frozen D.3 rev 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Signed D.3a campaign note | `80e65daff42d865d93b0d8f4ae0d676a403714a31ef5812d7ba349240cb1220a` |
| Signed terminal-audit addendum | `8e4d206ac68faf0ae8b082ad40a1ceb182602faf6e43a64079f44a3cfd046ef7` |
| Campaign admission JSON | `6172f10529d2fe6b9132888d9ad8f4d2a19b2e9c2e485c8d2bd376276826547a` |
| Terminal-audit receipt | `c4a6a76d13018f60cac86f9d3057fb10aabd06848be09ce3e7b072bf71d74b15` |
| Terminal-audit output manifest, per accepted receipt | `85f436364ac5ace6aeecf1f9f329d6b55912f7785b9c631ec6962b8cc0c34e86` |

**Decided alone.** Both assigned Git metadata directories rejected fetch writes. I fetched with temporary Git metadata, built from an exact manuscript export and staged only this status report using a separate index pointed at the research worktree. The 15 existing tracked edits and three untracked reports match the previously published research snapshot or delivered branch blobs and were preserved. The round made no manuscript edits, job submissions, sealed reads or Writer STOPs.
