# Writer round after the D.3a G7 build

- **Round `writer-round-40f98ad7c`.** Writer is idle. Cards `writer/20261130-01` and `writer/20261130-02` are published. The next results update needs a released analysis and a Writer card. This round records manuscript verification and the current dependencies. [Writer queue](https://github.com/dowlingwong/Agent_paper_B/blob/40f98ad7cd0a8eb54a1779003b8e188fc1dd7a59/STATE.md#writer)
- **Bases.** Research `main` `a72b3026afb46ddd577f9156c9555edf5e13ebb8`, dispatch `40f98ad7cd0a8eb54a1779003b8e188fc1dd7a59`, incoming `coord/writer` `b7527ef0990c39cf4fd0d2a363054a4a55d97bef`, `coord/compute` `7c56213239b6e8904ea01d26f02d40b1cf01ec6d` and `coord/local` `4420637100f59d7115204382a45d085eb19b98c0`.
- **Manuscript.** Repository `dowlingwong/paper_B_manuscript`, task branch `writer-20261130-01-manuscript-correction`, task tip `73aa88976c2daff95ab8bfbaf16d03c7a625c0ec`. Tier D returned **ACCEPTED WITH MINORS** on `ea5af59e`. The coordinator rechecked the fixes at `73aa8897` and published the identical tree at `caafcae19d162e1b7c50d554469249dc6d2240c5`, the current manuscript `main` and research submodule pin. The Overleaf sync receipt remains unverified. [Manuscript](https://github.com/dowlingwong/paper_B_manuscript/tree/caafcae19d162e1b7c50d554469249dc6d2240c5) · [Tier-D review](https://github.com/dowlingwong/Agent_paper_B/blob/40f98ad7cd0a8eb54a1779003b8e188fc1dd7a59/reviews/WRITER_20261130_01_MANUSCRIPT_REVIEW.md)
- **Earlier handoff.** The manuscript part of `writer/20261129-01` is published. The accepted research claim sheet is with the coordinator at branch `writer-20261129-01-audit-motivation-yw`, tip `83ac45100a7d3932f90e66cf12490d7c9dee2622`. Two references in that sheet still point to rev 6. The current freeze is rev 7. [Delivery](20261129-01-audit-motivation-yw.md)
- **Next.** Compute gets the G7 build reviewed and reports its receipt. The coordinator issues the separate GO for the one-time analysis. Writer fills the D.3a fields when the reviewed result is released and assigned. [G7 card](https://github.com/dowlingwong/Agent_paper_B/blob/40f98ad7cd0a8eb54a1779003b8e188fc1dd7a59/tasks/compute/20261201-03-d3a-g7-and-analysis.md)

## Question, measurement and claim

Which decisions help a search campaign finish with a better configuration under the same budget? The published sweep-1 replay counted 3,274 repeats among 4,999 proposals. D.3a pairs campaigns on the same starts and instances at caps of 20 charged worker runs and 80 manager calls. It measures the gain from the starting to the final configuration on ten fresh audit seeds and scales that gain by the node's noise floor. A0R minus A0 estimates what the duplicate and detectable no-op filter adds. A2 minus A0R estimates what the noise-aware decision rule adds. The reviewed effect estimates, intervals and Holm decisions will determine which gains the paper can attribute to each control. The offline gate measures one-step utility on logged proposals. [Replay counts](https://github.com/dowlingwong/Agent_paper_B/blob/a72b3026afb46ddd577f9156c9555edf5e13ebb8/docs/r1/reports/b2_audit_20261119/counts.json) · [Frozen D.3 rev 7](https://github.com/dowlingwong/Agent_paper_B/blob/a72b3026afb46ddd577f9156c9555edf5e13ebb8/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md)

The published audit receipt covers all 882 campaigns, with exit 0, no STOP and 19,080 verified manifest entries. The independent re-check returned **ACCEPTED** at `e92b0d4affac3a5012811c099363d8a79a795432` for tip `2d5b2c322ea02be50ee3e9b8c71e6935425027a6`. That supports audit completeness and integrity. The contrasts await analysis. [Published audit receipt](https://github.com/dowlingwong/Agent_paper_B/blob/a72b3026afb46ddd577f9156c9555edf5e13ebb8/docs/r1/reports/d3a_terminal_audit_20261201/RECORD.md) · [Independent re-check](https://github.com/dowlingwong/Agent_paper_B/blob/a72b3026afb46ddd577f9156c9555edf5e13ebb8/docs/r1/reports/d3a_terminal_audit_20261201/REVIEW_R2.md)

## Draft verification

The README `latexmk` commands ran from a clean export of the exact published manuscript commit with its timestamp as `SOURCE_DATE_EPOCH`. Ghostscript verified the page counts, the start of the references on page 8 and the *pending* checkpoint cells. Each final log has eight existing overfull-box warnings and zero undefined references, undefined citations or duplicate labels. The published tree matches the task tip, and `git diff --check` passes against `c2a7de3456a88605ae3ac6284b33dbe3498c8ae5`. Final mode exits 12 at the expected unset gate-outcome guard. The proof disclosure, C1 estimates and intervals, offline gate results and bounds, D.3 effects and intervals, checkpoint means and coverage, costs, mechanisms, realized T1 scope and anonymous evidence references remain pending.

| Draft | `latexmk` exit | Last main-text page | Total pages | PDF SHA-256 |
|---|---:|---:|---:|---|
| Gate non-pass preview | 0 | 8 | 45 | `e251bcbf5594dd13ce4b48814b0e39e2d08a09f54a91ac20dc1ef94d2ace852b` |
| Gate pass preview | 0 | 8 | 44 | `31e827dd050d7e75ecbdf6a5e40fdc065698e3152b1053864091a447a9ee39d8` |

## Running elsewhere and blocked

| Lane | Latest recorded state and next check |
|---|---|
| D.3a | Terminal audit `d3a-terminal-audit-20261201-a`, PID `2842844`, completed at 03:55:56 UTC. G7 is built and under independent review on `compute-20261201-03-d3a-g7` at `c558a8fd8c63d79fca438f869e1a40f5ed3d06f1`. Check the accepted receipt, explicit analysis GO and result release before the Writer card. |
| G.5 | Breakout campaigns-wave2 exited 0 and sealed. After a stale-ref preflight refusal with no job, audits-wave2 started on TASL-2 as `g5-a2-mlgym-breakout-minatar-audits2-20261201-b`, wrapper PID `3767165`, engine PID `3767476`, under `c3_t1_labels_20261128`. Check `NODE_EXIT`, wave checks and seals, then houseprice, autoresearch and the four addenda. TASL-7 was idle at the latest Compute snapshot. |
| P.4, offline gate and C1 | G.5 and the admitted-addenda seals precede T1 train/dev release and final P.4 phase-2 preflight and signature. Fitting and calibration precede arms freeze. The gate requires reviewed bindings, proof checks and explicit test release. C1 awaits its post-freeze read under the signed rules. |
| D.3b and D.3c | D.3b awaits the D.3a basis, frozen arms, same-job sidecar smoke and its own authorization. Both learned arms run under either gate verdict. D.3c awaits G.5, the freeze and its own approved design and authorization. |
| Paper C and pool | Measurement (a) is complete. Signed (b) attempt `20261130T1235Z-a02` is running on deepthought under `paperc-b-measure-20261201-reattempt1`, driver PID `2943825`, guarded runner PID `2943885`, Ada card 2 proposer PID `3082550`. Compute preserved the lost-forward failure, re-sealed root 62000 and saw root 62001 running at 04:33 UTC. Check forward health, the restoration and retry timestamps, and the final seal or STOP. Engineering preflight `760181` is complete and the latest pool record lists no active Paper B submission. |

[Compute audit and Paper C receipt](https://github.com/dowlingwong/Agent_paper_B/blob/7c56213239b6e8904ea01d26f02d40b1cf01ec6d/reports/20261201-02b-d3a-audit-sealed-paperc-b.md) · [Compute G.5 receipt](https://github.com/dowlingwong/Agent_paper_B/blob/7c56213239b6e8904ea01d26f02d40b1cf01ec6d/reports/20261201-04-round-g5-audits2.md) · [Local status and recorded G7 digest](https://github.com/dowlingwong/Agent_paper_B/blob/4420637100f59d7115204382a45d085eb19b98c0/reports/20261201-local-round-40f98ad7.md)

| Record | SHA-256 |
|---|---|
| Published PLAN | `746c3f6f113fdbc3baccbef9f2a04ef8e16ffed5672306d64c862c0b86c352ad` |
| AutoML as DAC next-phase runbook | `a67fdeabb2f8a71cbbd60882855dca79b36e767766e6a89b19d171266fcb4560` |
| Frozen D.3 rev 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Signed D.3a campaign note | `80e65daff42d865d93b0d8f4ae0d676a403714a31ef5812d7ba349240cb1220a` |
| Signed terminal-audit addendum | `8e4d206ac68faf0ae8b082ad40a1ceb182602faf6e43a64079f44a3cfd046ef7` |
| Published terminal-audit receipt | `c4a6a76d13018f60cac86f9d3057fb10aabd06848be09ce3e7b072bf71d74b15` |
| G7 dispatch card | `fcbbbe4a2c788fa841909f701a6bbb827fc84083521ea4ebc9837c2ef5de47d5` |
| G7 table, digest reported by Local | `85c282728706fcab9450b517b56dc0faff077001d3a3507080253cef7fe656b0` |
| Manuscript tier-D review | `98de9b593a1864482528b071da3a961538b3ee2c600e3e81be46dac4a2dd5509` |

**Decided alone.** The assigned research worktree's shared Git metadata rejected fetch writes. I used temporary Git metadata for both fetches and staged only this report with a separate index pointing at the assigned research worktree. The 15 tracked edits and four pre-existing untracked reports matched published snapshots or the delivered claim-sheet task tip and were preserved. This status round made zero manuscript edits, job submissions, sealed reads or Writer STOPs. Job state comes from the recorded receipts. The `paperb-writer` pane was live under its Python supervisor.
