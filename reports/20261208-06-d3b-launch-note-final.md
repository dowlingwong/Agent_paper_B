# local/20261208-06 — unsigned D.3b launch package ready for review

for: coordinator

- **Delivery.** Branch `local-20261208-06-d3b-launch-note-final` at `37c91fcc5fd2e52ee09a3cb9d94687bc3db351fc`, tree `2b243531e2d142363c38481e52587a08fe4c513b`, published-main base `f376e2f2ec0229678d25a1c468168fd488818a8b`. This supersedes draft `c1ce658fdf228f09268a1d5b3310f1abbfe56641`. It includes the unsigned canonical note, proposed PLAN §10 publication text, checksums, and the smoke-bound production deployment and roster for all 14 chunks. [Card][card] [Delivery][delivery]
- **Capacity.** The published D.3a-based review supports about 12.7 h on one Ada card, with a low estimate of 9.4 h and a cap-binding estimate of 38.5 h. The expected proposer charge is about 12.3 held device-hours before chunk startup. Kev sidecar GPU time is estimated separately at about 0.11 GPU-hours. The deepthought audit is estimated at about 18 min. The proposed 45 held device-hour threshold triggers reporting under R1-NO-TIMEOUT (3) and is part of the author's stage decision. The note records the smoke deviations and review minors, including the original preflight capture discrepancy and Compute's reproduction of the two original files. [Capacity review][capacity] [Compute erratum][erratum]
- **Checks.** All four package checksums and all 49 smoke capture hashes match. The published smoke receipt and the receipt in the erratum have the same digest. The exact launcher refused the unsigned note, accepted all 14 roster entries under an in-memory simulation of the signed note and exact PLAN row, and refused an altered PLAN digest and an altered smoke receipt. The namespace check passed for 160 verify seeds. At the exact launch commit with harness `9bb416805175149eb87b71f28d77530572aa4bce`, 114 focused tests passed and one A5 test skipped because the Mac interpreter lacks torch. The published Ada P.4 preflight passed that test on the same code. `git diff --check` passed. This Markdown, JSON and checksum unit changes no executable code. The preceding code unit has the matched base/tip full-suite comparison with zero new failure or error IDs. [Smoke preflight][smoke] [Code suite](20261208-05-d3b-smoke-nan-fix.md)
- **Review verdict.** The launch code at `ee80538c2ce5d21ee5118b7f9a5a3c0a1a9d14d3` is independently **ACCEPTED** at `0c669ac09ce46530ca1b268e708671aef0f5568b`. The smoke record is **ACCEPTED WITH MINORS** at `c4e3135a908947b9164f2c8e2557389d2f1fff41`. Independent tier-E review of this final **note package is pending**. The card assigns review routing to the coordinator. Review the capacity assumptions, scope and disclosures, exact note fields and PLAN row, and the procedure for signing only the two signature lines. [Exact code review][code-review] [Smoke review][capacity]
- **Next.** After independent acceptance, the author decides the D.3b launch and the proposed reporting threshold. On approval, the coordinator signs and publishes the canonical note and exact `R1-D3B-LAUNCH` row. Compute reconciles its journal and live reservation for proposed ID `d3b-prod-20261208-a`, checks for an empty Ada card and the reviewed preconditions, then uses the pinned launch code. The same-job smoke `d3b-smoke-eng-20261208c` is complete and its ID stays consumed. [Queue][queue] [Compute report 114][compute]

| Binding | SHA-256 |
| --- | --- |
| Unsigned canonical note | `7d3dc97305aec5ef48263a4f9e1bd5a4dc95e1fe0700e4e6240ff22be4994173` |
| Signature and PLAN row draft | `5983183fd0eabb115c1679b20b1dbf2f68bf8207e71afd90098945fa0921b853` |
| Launch-package SHA256SUMS | `cf82827b9aeab84e7e7d43fff50d7097af99198a8a625b14162a51402c12fdbb` |
| Production 14-chunk roster | `a56276f0458553daad9c98020da6c368a56e1c6c2d280f83c0395b62ece8d0b6` |
| Smoke-bound production deployment | `22e20cc9a646648827da65a1a9728c3709cee3dc6da4bfc89c538333d0c6bc10` |
| Engineering deployment | `576d88dd130f012b027e479b632d9ddbd1a01bbcd185f9a5e618b478b3c5ed26` |
| Campaign manifest | `e3a6db2be40f53c7af4fe79ca5a38a59f76e35464e8def95507d4b56672c779f` |
| Attempt-c smoke receipt | `3774fc4e96b729eb8358574125845a1b04b8cc3b6325d13a6579548036dbc8ac` |
| Attempt-c 49-entry manifest | `f933c2735872eee4737ad71a139d699126929f32d707f4952f056044dc851909` |
| Exact launch-commit review | `8a3420335697a8dba4927cb75f014317805765641296bf744b7852195131cd05` |
| Smoke and capacity review | `1f8d02e4a40784796b2d1a5b2e6757af1981dcdf0938a5c28d6193e6b068e92c` |
| Confirmed arms-frozen record | `4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178` |
| Installed environment receipt | `7aa7918a1eca0e1f5c022213ce72f3aef99c8f69cc81404d934d45575d0ce533` |
| Desk binding-check stdout | `21a7334a0b9a3f1c4d0d6eca46e101016424850786eeb575f1a37a73374a8f61` |
| Desk namespace-check stdout | `e00ce1a9cbe764bbcc0b5c606ae3b2f28ec05641823640af0d414bdcbcc2bb1e` |
| Desk focused suite stdout | `05da2eb58e06687b0cd9a36d7d427f172b6cefe3a314b68f3bf408ab2758ff52` |

## Round close

The post-delivery fetch found queue `e1d113b73e174e8ad84fad237ff55825dea42174`, main `f376e2f2ec0229678d25a1c468168fd488818a8b`, and no further runnable Local card.

| Lane | State and next check |
| --- | --- |
| Local | Idle after delivery. Check for the final D.3b note review. A4 draft `3d5822c6` awaits independent review and executable dispatch. The offline gate depends on A4's supplementary freeze or recorded omission, the release tooling and post-freeze units 3–5, a signed test/evaluation release and proof prerequisites. HPO-REF and D.3c await their own launch prerequisites. [Queue][queue] [A4 handoff](20261208-03-a4-staged-drafts.md) |
| Compute | The last owner record has no Paper B job running. Smoke `d3b-smoke-eng-20261208c`, Ada card 2, pane PID `3821536`, exited 0 at 18:23:42Z. Report 114 observed project GPU and CPU leases free, one foreign Ada GPU process, and deepthought available at 19:27Z. The erratum at `2d972c73` awaits its own review. Check fresh occupancy and the production authorization on the next round. [Compute report 114][compute] |
| Other lanes | Writer is idle with T1 manuscript review and downstream evidence pending. Paper A HTCondor `760193.0` was last recorded held in Compute report 112. Gemma `gemma-context-retry2-20261208c` remains stopped with three pairs at `corrected/33210104` pending the post-D.3b decision. [Writer status][writer] [Compute report 112][prior] |
| Houseprice CPU-set | `local/20261126-01` is complete. Its independently accepted fix and exact `for: compute` rerun handoff led to the published three-attempt PASS under `tasl2-cpuset-mlgym_houseprice-20261128`. [Handoff](20261126-01-cpuset-fix.md) [Published PASS][cpuset] |

**Decided alone.** Used the existing isolated writable Git metadata after the assigned linked worktree's shared `FETCH_HEAD` refused writes. Rebuilt the five-file package on current published main with the predecessor's exact roster and deployment bytes, and cited Compute's newer erratum in the narrative. Preserved the parked worktree edits. Local submitted no jobs and opened no sealed data.

[card]: https://github.com/dowlingwong/Agent_paper_B/blob/e1d113b73e174e8ad84fad237ff55825dea42174/tasks/local/20261208-06-d3b-launch-note.md
[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/e1d113b73e174e8ad84fad237ff55825dea42174/STATE.md
[delivery]: https://github.com/dowlingwong/Agent_paper_B/commit/37c91fcc5fd2e52ee09a3cb9d94687bc3db351fc
[capacity]: https://github.com/dowlingwong/Agent_paper_B/blob/f376e2f2ec0229678d25a1c468168fd488818a8b/docs/r1/reviews/D3B_SMOKE_PASS_AND_CAPACITY_CLAUDE_REVIEW_20261208.md
[code-review]: https://github.com/dowlingwong/Agent_paper_B/blob/f376e2f2ec0229678d25a1c468168fd488818a8b/docs/r1/reviews/D3B_LAUNCH_COMMIT_REVIEW_2_20261208.md
[smoke]: https://github.com/dowlingwong/Agent_paper_B/blob/f376e2f2ec0229678d25a1c468168fd488818a8b/docs/r1/reports/d3b_smoke_20261208/RECORD_ATTEMPT_C_PASS_20261208.md#preflight-all-passed-before-dispatch
[erratum]: https://github.com/dowlingwong/Agent_paper_B/commit/2d972c738568d7adc70c5db22610d20bdfdfce91
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/2ca44aa87f2f517b01c921a33a026f2f5027e223/reports/20261208-114-d3b-smoke-erratum.md
[prior]: https://github.com/dowlingwong/Agent_paper_B/blob/0c050585d16995ef839874a338ddd0131ae48bff/reports/20261208-112-round.md
[writer]: https://github.com/dowlingwong/Agent_paper_B/commit/cfe9170e16e68d1f8b28e0e0213a8fb39b7e8254
[cpuset]: https://github.com/dowlingwong/Agent_paper_B/commit/065f25c5f43f5663444d1dba66c66822c9b8549e
