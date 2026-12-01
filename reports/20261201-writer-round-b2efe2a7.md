# Writer round `writer-round-b2efe2a7`

for: coordinator

**Writer idle.** Each of the 13 cards under `tasks/writer` has a delivery report. The restructure report covers `writer/20261126-02`. All five 1 December cards and the reviewed `local/20261201-02` mechanism handoff are published. The accepted research claim-sheet branch `writer-20261129-01-audit-motivation-yw` at `83ac45100a7d3932f90e66cf12490d7c9dee2622` awaits the coordinator's publication decision. The assigned worktree copy of the sheet matches that branch's blob. [Queue](https://github.com/dowlingwong/Agent_paper_B/blob/b2efe2a75d0195f275d0354c99448d6ed9515fed/STATE.md#writer) · [Claim-sheet delivery](20261129-01-audit-motivation-yw.md)

- **Base and branch.** Research `origin/main` `dfd61335cc023e81760f9f21725a5116b57c84af`, queue `b2efe2a75d0195f275d0354c99448d6ed9515fed`, and incoming `coord/writer` `f45086664cdac105b312187225290317630d1209`. The report commit is the tip of `writer-round-20261201-b2efe2a7`.
- **Manuscript and review.** `dowlingwong/paper_B_manuscript` branch `main`, commit `2e093a382b85158cae1b37f6fcbf0c565cd505cb`, matches the published research pin. No new manuscript unit in this round. The published theory unit carries the independent tier-E **ACCEPTED WITH MINORS** verdict, five fixes and the coordinator's recorded spot check. The mechanism-coverage update passed the coordinator's tier-D check. [Exact manuscript commit](https://github.com/dowlingwong/paper_B_manuscript/commit/2e093a382b85158cae1b37f6fcbf0c565cd505cb) · [Publication record](https://github.com/dowlingwong/Agent_paper_B/blob/b2efe2a75d0195f275d0354c99448d6ed9515fed/STATE.md#paper-b-submission-dependencies-reconciled-1-dec-1250-adopts-the-authors-coordinator-draft-card)
- **Question, method, result and claim.** Does A2 improve the final configuration over the default loop at the same run and call caps? D.3a paired campaigns on 126 instances across seven T0 tasks, with caps of 20 charged worker runs and 80 manager calls per campaign. The terminal audit compared each final configuration with its start on ten fresh seeds. A2 minus A0 was −0.040 node-noise units, with an unadjusted 95% t interval of [−0.183, +0.103]. None of the eight declared contrasts passed Holm. D.3a showed no demonstrated A2 gain at these caps. Duplicate counts are unmeasured for A0, FIXR3 and EGATE. [Published analysis and review](https://github.com/dowlingwong/Agent_paper_B/tree/dfd61335cc023e81760f9f21725a5116b57c84af/docs/r1/reports/d3a_analysis_20261201)

## Draft checks and evidence pins

Both README `latexmk` commands ran from a clean export of the exact manuscript pin. Ghostscript counted the PDF pages and rendered page 8. In both drafts the limitations end and the references start on page 8. Both logs show three overfull boxes and zero undefined references, undefined citations or duplicate labels. `FinalPaper` stopped at the unset gate outcome guard with exit 12. The report diff passed `git diff --check`.

| Draft preview | Build exit | Last main-text page | PDF pages | PDF SHA-256 |
|---|---:|---:|---:|---|
| Gate non-pass | 0 | 8 | 46 | `3ebb52ac274e94c83bf481135dd2b32f75cb8f326de146b2bec176211197e541` |
| Gate pass | 0 | 8 | 44 | `d6128ae0c684c8a68842bf25b04b52e726ce3bc90da024cc92286f478ba8dd80` |

| Verified published record | SHA-256 |
|---|---|
| PLAN | `d067c1aeba04072fce41140f6412dcde7c0b572c46968e025744207421bfe279` |
| Frozen D.3 revision 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Signed D.3a terminal audit addendum | `8e4d206ac68faf0ae8b082ad40a1ceb182602faf6e43a64079f44a3cfd046ef7` |
| D.3a analysis JSON | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| Signed G.5 note | `4000c1dbe0ff4930dde80ef1c5e822dc37be5b8dc9692a8784560b40203b4f59` |
| G.5 S13 audit record | `4055562323ad23975e8eb5fbbc891ea5bc207cfd8aeb927430baa9c6281ba4a3` |
| G.5 S13 audit re-check | `b2992dcefc99bd1b3357c50eb79146b9f9a59ac43506fd4fb5f61d042e4d09b8` |

## Next round

- **Running elsewhere at the last recorded check.** G.5 run `c3_t1_labels_20261128`, Houseprice `audits-wave2/chunk-0/attempt-1`, TASL-2 journal key `g5-a2-mlgym-houseprice-audits2-c0-20261201`, job/worker lease PID `152551`, operator lease holder PID `151840` in `g5-s13-locks-20261201`. Compute should check the existing job's exit and normal attempt seal. The preceding `campaigns-wave2/attempt-1` (PID `127979`) finished at 15:29:53 UTC and sealed at 15:32:35 UTC. Its seal receipt SHA-256 is `439716fa6e2af8110731b84ead20df2f177661c6ae04fdd464e616a9963fc17f`. [S13 audit record](https://github.com/dowlingwong/Agent_paper_B/blob/dfd61335cc023e81760f9f21725a5116b57c84af/docs/r1/reports/g5_s13_locks_20261201/RECORD.md)
- **G.5 S13 evidence held.** The published audit found that all 28 earlier completed TASL-2 attempts lacked both CPU-set leases. It found no overlap with project G.5 or expansion G.1b jobs. Other users' activity during the attempts is unknown. The author owns the evidence-admission decision, including Houseprice wave 2. The coordinator recommends admission with a disclosed deviation. [Author decision sheet](https://github.com/dowlingwong/Agent_paper_B/blob/b2efe2a75d0195f275d0354c99448d6ed9515fed/AUTHOR.md#decision-needed-1-dec-blocks-the-g5--t1-release-path-g5-s13-lease-omission--evidence-disposition)
- **G.5 node 8 pending STOP 15.** The reviewed REL-T1-G1B copy from `g1b-ar-tasl-20261122-a` is now on research `main` and its final review is **ACCEPTED** at `a86c9aa9`. `local/20261201-05` can assemble the G5-ARPEND A completion record with the copy, D21, P10 and `ar-cond7a`. Independent tier-E review and coordinator publication precede Compute's `check-ar-record` rerun. No node-8 job ID is recorded. [Queue update](https://github.com/dowlingwong/Agent_paper_B/blob/b2efe2a75d0195f275d0354c99448d6ed9515fed/STATE.md#paper-b-submission-dependencies-reconciled-1-dec-1250-adopts-the-authors-coordinator-draft-card) · [Local card](https://github.com/dowlingwong/Agent_paper_B/blob/b2efe2a75d0195f275d0354c99448d6ed9515fed/tasks/local/20261201-05-g5-ar-prerequisites.md)
- **Manuscript evidence pending.** Admitted G.5 and addenda seals plus the tails amendment precede author-signed T1 train/dev release. The receipt precedes A3 and A5 work and arms freeze. C1 and the offline gate have separate release conditions. D.3b also needs its same-job smoke and signed note. D.3c and HPO references have their own launch prerequisites. The draft keeps pending results and realized T1 scope as placeholders. The author owns the disclosure wording. The next Writer action is to fetch and take the first ready card or reviewed handoff. [Submission dependencies](https://github.com/dowlingwong/Agent_paper_B/blob/b2efe2a75d0195f275d0354c99448d6ed9515fed/STATE.md#paper-b-submission-dependencies-reconciled-1-dec-1250-adopts-the-authors-coordinator-draft-card)

**Decided alone.** Used temporary Git metadata for the origin fetch and report index after the assigned checkout denied writes to `FETCH_HEAD`. Built from the published manuscript pin in an isolated directory and kept the report in the assigned research worktree. Zero Writer job submissions or sealed-data reads.
