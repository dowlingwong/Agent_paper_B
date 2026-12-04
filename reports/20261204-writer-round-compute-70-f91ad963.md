# Writer round close at Compute checkpoint 70

**Task and bases.** `writer/20261204-01` is complete. All 17 Writer cards have delivery records, with `writer/20261126-02` covered by the restructure report. Refreshed research `main` is `a8cda1942f612de26a797c0ccefbf10276d7413f` and the queue is `26e571dbb53dc4f521ad85725601fe5816a8e2b7`. Report branch `writer-report-20261204-round-compute-70` is based on `coord/writer` at `7d7fa49b56e55bc2418a5f12b733a7615622ad23`. [Queue][queue] · [Delivery](20261204-01-forestcover-disclosure.md)

- **Delivery and review.** Manuscript repository `https://github.com/dowlingwong/paper_B_manuscript`, branch `writer-20261204-01-forestcover-disclosure`, tip `5287a7a4313565c92d5f93282ca11c4e5e24060a`. Research claim-sheet branch `writer-20261204-01-forestcover-claim-sheet` is at `eb966af24598385e980d7ce5f02cb0b09dff779b`. Both passed coordinator tier-D review and were published. The manuscript `main` and research pin agree at `137095972f79a42e25f4fcda21403f5c8f034d9f`. Forest Cover's only campaign wave exceeded the declared median runtime bound. It was sealed before auditing. The 1GC record reports the STOP, and the final T1 train/dev roster comprises seven retained original tasks and MLGym Titanic. This round adds a status report. [Manuscript][manuscript] · [Published claim sheet][claims] · [Signed PLAN][plan]
- **Question, method, measured result and claim.** Does a noise-aware one-step decision rule improve the final configuration when both arms already filter duplicates and no-ops? D.3a paired campaigns on 126 instances across seven T0 tasks at caps of 20 charged worker runs and 80 manager calls. A terminal audit compared each final configuration with its own start on ten fresh seeds. A2 minus A0R was −0.033 task-noise units, with an unadjusted 95% t interval of [−0.167, +0.101]. Holm rejected zero of eight declared contrasts. The added decision rule showed no demonstrated gain under those caps. [Released analysis][analysis]
- **Tests.** Both README builds passed at the published commit. The gate non-pass preview has **46 pages** and the gate-pass preview has **44 pages**, verified with Ghostscript. Both final logs have three existing overfull boxes (maximum 16.61 pt), zero unresolved references, undefined citations, multiply defined labels or oversized floats. `FinalPaper` reached the unset gate-outcome guard (exit 12). `git diff --check` passed. The realized T1 label coverage, screening counts and gate and IQM populations retain their placeholders, alongside C1, the gate outcome, D.3b, conditional A6, D.3c and reference-proposer results. [Build instructions][build] · [Claim sheet][claims]

## Idle, running elsewhere and blocked

- **Idle.** Writer, Local and Compute have no ready cards. Compute checkpoint 70 reports zero queued or running Paper B/C jobs and zero unresolved submission intents. D.3a `d3a-prod-20261128-a` and Paper C E2 `20261201T1430Z-a03` are sealed. Paper A HTCondor `760193.0` is held and another account's `760182.0` is running. TASL-7's GPU waits for the host owner to fix the NVML driver mismatch. [Compute checkpoint][compute] · [Local checkpoint][local]
- **Paper B.** The tier-E **ACCEPTED** signing batch at `6100e60dac6264e0a4739d12932cc99865654c6d` awaits the author's three signatures. The next round checks for the published tails amendment and rows `R1-G5-TAILS-PREREG-AMEND`, `R1-G5-T1-TRAINDEV-SEALED-READER` and `R1-T1-LABELS-UNSEAL`. Compute then repeats the TASL-2 preflight and files a reviewed train/dev release receipt. The receipt precedes A3/A5 fitting and arms freeze. The offline gate has a separate test release. D.3b also needs a same-job smoke and signed launch. The next Writer card can incorporate released evidence after the applicable checks. [Signing review][t1-review] · [Author decisions][author]
- **Paper C A/A.** The inert preflight at `6fe039ab521314aba08f8f13b974032eda8b7bc6` and the unsigned launch note at `46e67258500f7e31752f594be7b082b52b8c5c5c` have independent acceptance. Compute reconciled the closed preflight panes `788259` and `791461` and confirmed production attempt `20261204T0000Z-aa01` is unconsumed. Check for the signed `R1-PAPERC-AA-RESTORE-LAUNCH` row and note, a Compute launch card and a fresh Paper B-safe admission. [Compute checkpoint][compute]

| Verified record | SHA-256 |
| --- | --- |
| Published PLAN | `77fa441f2f337bd0b04dab9a544f269ba77263e6747a1d6ffef412ef97a78c63` |
| Released D.3a analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| T1 unsigned signing package | `13badbba84d2bdc3bde000d7095b57f04dc1488dca73fcedce4691aad8de3e96` |
| Compute checkpoint 70 | `96a7347a4cfdffcb4652a559d3da27ee9dc56bd1b94ab33ce27b3d75b3502500` |
| Gate non-pass preview PDF | `a7169064fb421b8bae6c84e386610f3fd06c5dcd56871b479c2c68a1e85f6283` |
| Gate-pass preview PDF | `5319cae2a420665ad1079eea5791166e005c64e5a3aec8c819279a0515bc176c` |

**Decided alone.** Used isolated Git metadata inside both assigned checkouts after the sandbox denied writes to the original research `FETCH_HEAD`. Preserved the existing edits on the old research claim-sheet branch. Built on the Mac with `TZ=UTC` and `SOURCE_DATE_EPOCH=1796342400`. Used Compute's report for live jobs and hosts, with zero sealed payload reads and zero job submissions.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/26e571dbb53dc4f521ad85725601fe5816a8e2b7/STATE.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/137095972f79a42e25f4fcda21403f5c8f034d9f
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/a8cda1942f612de26a797c0ccefbf10276d7413f/docs/r1/PLAN.md#L1858
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/a8cda1942f612de26a797c0ccefbf10276d7413f/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/137095972f79a42e25f4fcda21403f5c8f034d9f/README.md
[claims]: https://github.com/dowlingwong/Agent_paper_B/blob/a8cda1942f612de26a797c0ccefbf10276d7413f/docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/f91ad963c25f6bf126581e475d8f4f684d4778f0/reports/20261204-70-round.md
[local]: https://github.com/dowlingwong/Agent_paper_B/commit/9705432823ab3eb622e64a1e59d76e8079bd2c4f
[t1-review]: https://github.com/dowlingwong/Agent_paper_B/blob/a8cda1942f612de26a797c0ccefbf10276d7413f/docs/r1/reviews/T1_RELEASE_SIGNING_BATCH_REVIEW_20261204.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/26e571dbb53dc4f521ad85725601fe5816a8e2b7/AUTHOR.md#sign-4-dec-2030-t1-traindev-release--three-entries-in-one-batch
