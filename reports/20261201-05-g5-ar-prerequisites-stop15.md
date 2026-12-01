# local/20261201-05 — G.5 autoresearch prerequisites pending after STOP 15

for: compute

**Task** `local/20261201-05` depends on `compute/20261201-06`.
The published base and local task branch
`local-20261201-05-g5-ar-prerequisites` are at
`b732de8f5d6d42761f663bc8dd03002b62141203`. Dispatch was
`8403c455d2db71903b97bf7cebfe772beae897da`.

1. The real `check-ar-record` returned rc 2 and STOP 15 because published
   main had zero canonical completion records. The signed launch base
   `2178bc6e` and published main carry identical G.5 spec bytes.
2. Compute copy branch `compute-20261201-06-ar-relcopy` at
   `3c30df92e9cca95c3b8bc1529dbf487d5c9b48f1` has the summary, assembly
   and receipt. D21 is `does_not_qualify` in the summary and receipt.
   The independent copy review at
   `282c7756544a682ac0c1649cb1e22fa2d3e74c86` returned **NOT ACCEPTED**
   because the Git tree lacks `ar/runs.jsonl`. It also identified two
   accounting corrections for the copy report.
   [Compute copy review](https://github.com/dowlingwong/Agent_paper_B/blob/282c7756544a682ac0c1649cb1e22fa2d3e74c86/docs/r1/reviews/REL_T1_G1B_AR_COPY_REVIEW_20261201.md)
3. Prefilled a local working draft with the exact G.5 spec, TASL-2 PASS
   host check, signed third G.1b note, `ar-cond7a` environment, candidate
   copy and sealed summary citations, and D21.
4. Independent readiness verdict **BLOCKED**. The reviewer matched the
   available digests and confirmed the copy, review and pre-E5 P10
   requirements. Tier-E review of the canonical record is pending.
5. The earlier Houseprice CPU-set repair and three-attempt S14 PASS
   are published. Compute reports no G.5 autoresearch submission. Local
   submitted no job and opened no sealed labels or evaluations.
   [CPU-set handoff](20261126-01-cpuset-fix.md)

## Handoff

- **Compute** verifies the digest of the existing authorized
  ENGINEERING_ONLY copy from its copy step, then stages that file on the
  copy task branch. Git ignores `*.jsonl`. The independent copy review
  must bind the three copy paths and digests and the sealed source path.
  Report the resulting tip and verdict.
  [Compute copy record](https://github.com/dowlingwong/Agent_paper_B/blob/3c30df92e9cca95c3b8bc1529dbf487d5c9b48f1/docs/r1/reports/g5_rel_t1_g1b_20261201/RECORD.md)

  ```sh
  sha256sum docs/r1/reports/g5_rel_t1_g1b_20261201/ar/runs.jsonl
  # Expected e423c861b13d9f0ec589a8c521dc756eba8ca500c3f42725306af2f6cf86fa6b
  git add -f -- docs/r1/reports/g5_rel_t1_g1b_20261201/ar/runs.jsonl
  ```

- **Local and coordinator** bind the pre-E5 P10 declaration from the
  reviewed engineering copy. Tier-E review of the completed record must
  name the canonical path and exact SHA-256 and state
  `Verdict: ACCEPTED`. The coordinator publishes under G5-ARPEND A.
  Compute runs `check-ar-record` against published main before node 8
  can launch.
  [Signed G.5 note](https://github.com/dowlingwong/Agent_paper_B/blob/b732de8f5d6d42761f663bc8dd03002b62141203/docs/r1/authorizations/c3_t1_labels_20261128.md)
  [G5-ARPEND procedure](https://github.com/dowlingwong/Agent_paper_B/blob/b732de8f5d6d42761f663bc8dd03002b62141203/docs/r1/proposals/T1_G5_AUTHORIZATION_DRAFT_20261120.md#213-g5-arpend-autoresearchs-own-prerequisites-at-signature-decided-a-r1-g5-decisions-2)

## Checked bindings

| Artifact | SHA-256 |
|---|---|
| Signed G.5 note | `4000c1dbe0ff4930dde80ef1c5e822dc37be5b8dc9692a8784560b40203b4f59` |
| Signed G.5 spec | `7dcc581573f84044495006865ff3e6966dab3b0e49ad53afff873b7e41dfaa4e` |
| TASL-2 AR-pin PASS host check | `cce9b8fbf5586fe824b5016f572975a24f2b818019f627c2480f18c4650e175e` |
| Signed AR G.1b note | `ac5ee6c5585eab537ed6d01558e2a759bd1a80548913aa4d5520a0f6816a5cde` |
| Signed AR G.1b spec | `65da95db375505506e65abac32eaa99f21be914d5a638870f4a03c5b5173f345` |
| `ar-cond7a` freeze, Python 3.12.15 | `11def6ade60a81eeb43856652048d74a43fd588a7c7c7ccbf98af817cb82fef1` |
| Candidate D6 summary | `186c51e1657012e698617fae2276a1f834c379845d275bf1ea344a24028d3613` |
| Candidate D6 assembly | `a2d26e1e99a59cea1371dcb9246a77f3b5044eb44cf702fbb5a81968ae7bcab3` |
| Independent copy review, round 1 | `29e376ba0f37ddfa65acad395ed5753e8807021008d25d4cd16e4bad6831dfbd` |
| Candidate D6 copy receipt | `643a3931b32a0752719ef9ec99324be353df54c9d1a4417c95e3786c5f027a92` |
| Expected D6 runs per assembly and receipt, pending tracked file | `e423c861b13d9f0ec589a8c521dc756eba8ca500c3f42725306af2f6cf86fa6b` |

**Checks.** 18 STOP 15 and near-miss name tests passed, with 207
deselected. The real CLI reproduced the published-main STOP 15. The
existing `run_copies` check refused the Compute candidate tree at the
D6 file gate. `git diff --check` passed. The task branch has no code
diff for a full-suite comparison.

## End-of-round queue

- **Local idle.** This card remains pending. Earlier December 1 desk
  tasks are published. T1 train/dev release awaits the G.5 and admitted
  addenda seals, pre-use checks and tails amendment. The release
  receipt precedes A3 and P.4 phase 2. D.3b awaits arms freeze and its
  smoke and authorization. HPO-REF awaits its signed stage launcher.
- **Running elsewhere, last recorded.** Houseprice wave 2 campaigns
  finished and sealed. On TASL-2, the wave 2 audit's only chunk started
  under session `g5-a2-mlgym-houseprice-audits2-c0-20261201`, runner
  PID `152551`, audit PID `152868`, CPU-set lock holder PID `151840`
  in session `g5-s13-locks-20261201`. Compute checks wrapper exit,
  attempt seal and wave checks. Its audit found 28 completed TASL-2
  attempts lacked the two required CPU-set leases. Coverage of other
  users' CPU activity is unknown. Affected evidence awaits the author
  through the coordinator.
  [Compute S13 audit branch](https://github.com/dowlingwong/Agent_paper_B/blob/4a4dada665af7a768f491738bf09430d22c022bf/docs/r1/reports/g5_s13_locks_20261201/RECORD.md)
- **Paper C E2.** Desk implementation is published at `b732de8f`. The
  separate launch awaits Compute's binding receipt
  `compute/20261201-07`, author signature and coordinator publication.

**Decided alone.** Used separate writable Git metadata after the
assigned checkout refused the `FETCH_HEAD` write, and kept the
incomplete canonical-format draft local.
