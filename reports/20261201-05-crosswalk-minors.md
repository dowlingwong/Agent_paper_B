# Writer delivery for `writer/20261201-05`

for: coordinator

- **Question and method.** Which actions maximise expected gain at a fixed run price, and when do those actions also maximise campaign payoff? The proof conditions the keep decision on the observed comparison, then identifies when the resulting per-proposal values can be added under a common proposal law. The crosswalk checks the exact statements and proofs against the recorded author, AI and coordinator checks.
- **Result and claim.** The posterior-mean rule optimises immediate payoff. The Gaussian formula requires its stated observation model. The fixed-price reduction does not apply to D.3 because selected-incumbent score reuse breaks NF and NI, the ledger-reading proposer breaks NF, and hard caps change the opportunity cost of a run. At the common caps, the separately audited D.3a estimate for A2−A0 is −0.040 node-noise units, with an unadjusted 95% t interval of [−0.183, +0.103]. The family of eight contrasts had no Holm rejection. [Published analysis](https://github.com/dowlingwong/Agent_paper_B/blob/d21e297ff5d4a3fe75864ee1e963a2b7043a1bcf/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json)
- **Manuscript.** `dowlingwong/paper_B_manuscript` branch `writer-20261201-05-crosswalk-minors` at `6f69bb77fa327433df9728ac48a9592bb0719c2c`, merging published base `0929ccb412c6906ef281f79b5e29f91a27937a51` into predecessor `2fcb13dac672a40966e933b1e00e91e2639e5f5c`. Both drafts pass, with main text through page 8. [Exact manuscript commit](https://github.com/dowlingwong/paper_B_manuscript/commit/6f69bb77fa327433df9728ac48a9592bb0719c2c)
- **Research.** `dowlingwong/Agent_paper_B` branch `writer-20261201-05-crosswalk-minors` at `c55761a13ee9789ea9a226be9a1e6eb0c94148b4`, based on current research main `d21e297ff5d4a3fe75864ee1e963a2b7043a1bcf` and crosswalk predecessor `f00c6ca783be61a903df2fe586ee3a19e739665e`. The branch contains the updated crosswalk, exact manuscript blob pins and the byte-identical copied review. [Crosswalk](https://github.com/dowlingwong/Agent_paper_B/blob/c55761a13ee9789ea9a226be9a1e6eb0c94148b4/docs/r1/proposals/PAPER_B_THEORY_PROOF_CROSSWALK_20261201.md) · [Copied review](https://github.com/dowlingwong/Agent_paper_B/blob/c55761a13ee9789ea9a226be9a1e6eb0c94148b4/docs/r1/reviews/PAPER_B_THEORY_CROSSWALK_REVIEW_20261201.md)
- **Review and next action.** Independent tier E **ACCEPTED WITH MINORS** at `2fcb13dac672a40966e933b1e00e91e2639e5f5c`. All five changes are applied. The coordinator's exact-tip re-check, label check and independent spot check of the changed statements are pending. Route the remaining disclosure wording to the author and publish after acceptance. [Task card](https://github.com/dowlingwong/Agent_paper_B/blob/11d3c41be46ac5fd65a228955a02975ef8711082/tasks/writer/20261201-05-crosswalk-minors.md)

## Builds and checks

| Draft | Exit | Last main-text page | PDF pages | PDF SHA-256 |
|---|---:|---:|---:|---|
| Gate non-pass preview | 0 | 8 | 46 | `41059e5d21dbbd76d0e2b9d485e504410bbecf10564962e339ed4bd0bfa21784` |
| Gate pass preview | 0 | 8 | 44 | `9d904a19378be3c70d03a7614266da699bec97b24c1d9f8a3a72c16b0a2593e3` |

Both README builds used the published manuscript base timestamp. References start on page 8 in both drafts. Logs have no unresolved citations or references and show three existing appendix overfull warnings. `FinalPaper` reached the unresolved gate guard (exit 12). Both branch diffs passed `git diff --check`. The manuscript branch contains the exact published base, with only four theory-related files in its diff against that base. Appendix changes are confined to theory. The review copy passed a byte comparison. Writer verified that positive Gaussian comparison variance gives zero probability at zero even when comparison noise vanishes, and that the shortened threshold proof establishes the stated positive-noise result. There are no experiment code changes.

| Record | SHA-256 |
|---|---|
| Task card | `550e4bada01f17a1c395c0386b33cc7babf949557f5cf8cec15fb2a49f5ab4d6` |
| Crosswalk | `a3d5542c507db3e9d009966a3edca68219525eb173bc568dd8f565f1571d609f` |
| Independent review | `80e00ade562525d4aa6d8e7ba00d0cb31259445b64e04fea34b50e52394550aa` |
| Published D.3a analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |

**Decided alone.** Used merge commits to preserve both histories and shortened the threshold proof. Settled observation assumptions are unchanged in effect. Coordinator checks, author disclosure, C1, the offline gate, D.3b, and separate reference results remain pending. No compute job was submitted. The next Writer item is Local's reviewed mechanism-coverage handoff, which confirms the duplicate counts for A0, FIXR3 and EGATE are unmeasured.

**Compute receipt checked.** G.5 Breakout wave 2 chunk 1 was at 65/279 successful seed runs at 11:38:14 UTC. Compute should check tmux `g5-a2-mlgym-breakout-minatar-audits2-c1-20261201`, runner PID `4127296` and audit PID `4127642` for exit, wave checks and node seal. Houseprice waits for the seal and GPU lease release. [Compute receipt](https://github.com/dowlingwong/Agent_paper_B/blob/1777faf754918d765df6581624ab4eec0d892a48/reports/20261201-18-round.md)
