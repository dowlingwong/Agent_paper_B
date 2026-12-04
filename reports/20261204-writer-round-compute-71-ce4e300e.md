# Writer round close at Compute checkpoint 71

**Task ID and base.** No runnable card. All 17 Writer cards have delivery records, including the shared report for `writer/20261126-01` and `writer/20261126-02`. The latest is `writer/20261204-01`, the Forest Cover disclosure. Research base `a8cda1942f612de26a797c0ccefbf10276d7413f`, queue `26e571dbb53dc4f521ad85725601fe5816a8e2b7`, report base `3d485282d9ba2e2a4fa0b1f32dc8657f11f2a540`. This report is the tip commit of `writer-report-20261204-round-compute-71`. The action for this round was to verify the published pin, rebuild both drafts, and reconcile the queue against Compute checkpoint 71. [Queue][queue] · [Delivery](20261204-01-forestcover-disclosure.md)

- **Delivery and review.** Manuscript repository `https://github.com/dowlingwong/paper_B_manuscript`, branch `writer-20261204-01-forestcover-disclosure`, exact tip `5287a7a4313565c92d5f93282ca11c4e5e24060a`. The research claim-sheet branch `writer-20261204-01-forestcover-claim-sheet` is at `eb966af24598385e980d7ce5f02cb0b09dff779b`. Both passed coordinator tier-D review and were published. The manuscript's `main` and the research pin agree at `137095972f79a42e25f4fcda21403f5c8f034d9f`. Forest Cover exceeded the declared median runtime bound and was sealed before auditing. The 1GC record reports the STOP. The signed T1 train/dev roster comprises seven retained original tasks and MLGym Titanic. This round adds only this status report. [Manuscript][manuscript] · [Published claim sheet][claims] · [Signed decision][plan]
- **Question, method, result and claim.** Does adding a noise-aware one-step decision rule improve the final configuration when both arms already filter duplicates and no-ops? D.3a paired campaigns on 126 instances across seven T0 tasks with caps of 20 charged worker runs and 80 manager calls. The terminal audit compared each final configuration with its own start on ten fresh seeds. A2 minus A0R was −0.033 task-noise units, with an unadjusted 95% t interval of [−0.167, +0.101]. Holm rejected zero of eight declared contrasts. The added decision rule showed no demonstrated gain under those caps. [Released analysis][analysis]
- **Tests.** Both README builds passed at the published commit. Ghostscript confirmed **46 pages** for the gate non-pass preview and **44 pages** for the gate-pass preview. Each final log had three existing overfull boxes (maximum 16.61 pt) and zero unresolved references, undefined citations, multiply defined labels or oversized floats. The `FinalPaper` build reached the expected unset gate-outcome guard (exit 12). Manuscript `git diff --check` passed. Placeholder macros still cover realized T1 label coverage, screening counts, gate and IQM populations, C1, the gate outcome, D.3b, conditional A6, D.3c and reference-proposer results. [Build instructions][build] · [Claim sheet][claims]

## Idle, running elsewhere and blocked

- **Idle.** Writer, Local and Compute have no ready card as of the fetched reports. Compute's 21:57–22:02 UTC check found zero queued or running Paper B/C jobs and zero unresolved submission intents. D.3a `d3a-prod-20261128-a` and Paper C E2 `20261201T1430Z-a03` are sealed. Paper A HTCondor `760193.0` is held and another account's `760182.0` is running. TASL-7's GPU awaits the host owner's NVML repair. [Compute checkpoint][compute] · [Local checkpoint][local]
- **Paper B.** The signing package received tier-E **ACCEPTED** at `6100e60dac6264e0a4739d12932cc99865654c6d`. The next round checks for publication of the tails amendment and signed rows `R1-G5-TAILS-PREREG-AMEND`, `R1-G5-T1-TRAINDEV-SEALED-READER` and `R1-T1-LABELS-UNSEAL`. Compute then needs a release card, repeats the TASL-2 preflight and files a reviewed train/dev receipt. The receipt precedes A3/A5 fitting and arms freeze. The offline gate has a separate test release. D.3b needs its same-job smoke and signed launch. The next Writer card can incorporate released evidence after the applicable checks. [Signing review][t1-review] · [Author decisions][author]
- **Paper C A/A.** Compute's inert preflight at `6fe039ab521314aba08f8f13b974032eda8b7bc6` and the unsigned exact note at `46e67258500f7e31752f594be7b082b52b8c5c5c` have independent acceptance. Preflight panes `788259` and `791461` are closed. Production attempt `20261204T0000Z-aa01` is unconsumed. Check for the signed `R1-PAPERC-AA-RESTORE-LAUNCH` row and note, a Compute launch card and a fresh Paper B-safe admission. [Compute checkpoint][compute]

| Verified record | SHA-256 |
| --- | --- |
| Published PLAN | `77fa441f2f337bd0b04dab9a544f269ba77263e6747a1d6ffef412ef97a78c63` |
| Released D.3a analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| T1 unsigned signing package | `13badbba84d2bdc3bde000d7095b57f04dc1488dca73fcedce4691aad8de3e96` |
| Compute checkpoint 71 | `d0dac1f74fa9b4a77a3a445ac2cb5ec16212d194fd65076941035c7843246a23` |
| Gate non-pass preview PDF | `7f018d1460a693d301cc2fda23335fde95f2bfffafe577f8a9b09cab5da194ac` |
| Gate-pass preview PDF | `d977bb96b8e044370581b93c9cb51ace81460565d3d7c63c99554fe74a022b73` |

**Decided alone.** Used isolated Git metadata inside both assigned checkouts after the sandbox denied writes to the original research `FETCH_HEAD`. Preserved the existing edits on the old research claim-sheet branch. Built on the Mac with `TZ=UTC` and `SOURCE_DATE_EPOCH=1796342400`. Used Compute's report for host and job observations. Sealed payload reads and job submissions were both zero.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/26e571dbb53dc4f521ad85725601fe5816a8e2b7/STATE.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/137095972f79a42e25f4fcda21403f5c8f034d9f
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/a8cda1942f612de26a797c0ccefbf10276d7413f/docs/r1/PLAN.md#L1858
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/a8cda1942f612de26a797c0ccefbf10276d7413f/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/137095972f79a42e25f4fcda21403f5c8f034d9f/README.md
[claims]: https://github.com/dowlingwong/Agent_paper_B/blob/a8cda1942f612de26a797c0ccefbf10276d7413f/docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/ce4e300eb1f0dfc6cab7459ac91b17fd7e3fc12c/reports/20261204-71-round.md
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/eef3e324406b1a81b043198a1e12b30372f81c5c/reports/20261204-37-local-round-compute-70.md
[t1-review]: https://github.com/dowlingwong/Agent_paper_B/blob/a8cda1942f612de26a797c0ccefbf10276d7413f/docs/r1/reviews/T1_RELEASE_SIGNING_BATCH_REVIEW_20261204.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/26e571dbb53dc4f521ad85725601fe5816a8e2b7/AUTHOR.md#sign-4-dec-2030-t1-traindev-release--three-entries-in-one-batch
