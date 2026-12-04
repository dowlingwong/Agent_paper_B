# Writer round close at Compute checkpoint 69

**Task and bases.** The latest Writer card, `writer/20261204-01`, is complete. Research `main` is `a8cda1942f612de26a797c0ccefbf10276d7413f`, the queue is `26e571dbb53dc4f521ad85725601fe5816a8e2b7`, and this report branch `writer-report-20261204-round-compute-69` starts at `coord/writer` `5a0574c5b797ea7ea2cb1810f9b6caeabcdc3495`. All 17 Writer cards have delivery records. [Queue][queue] · [Delivery](20261204-01-forestcover-disclosure.md)

- **Delivery and review.** Manuscript repository `https://github.com/dowlingwong/paper_B_manuscript`, branch `writer-20261204-01-forestcover-disclosure`, tip `5287a7a4313565c92d5f93282ca11c4e5e24060a`. Research claim-sheet branch `writer-20261204-01-forestcover-claim-sheet` is at `eb966af24598385e980d7ce5f02cb0b09dff779b`. Both passed coordinator tier-D review. The published manuscript and research pin agree at `137095972f79a42e25f4fcda21403f5c8f034d9f`. Forest Cover's only campaign wave exceeded the declared median runtime bound. The attempt and node sealed before audits, and the 1GC record reports the STOP. Seven retained original tasks plus MLGym Titanic make up the closed T1 train/dev roster. This round adds a status report. [Manuscript][manuscript] · [Research pin][pin] · [Signed PLAN][plan]
- **Question, method, result and claim.** Does a noise-aware one-step decision rule improve the final configuration when both arms already filter duplicates and no-ops? D.3a paired campaigns on 126 instances across seven T0 tasks at caps of 20 charged worker runs and 80 manager calls. A terminal audit compared each final configuration with its own start on ten fresh seeds. A2 minus A0R was −0.033 task-noise units, with an unadjusted 95% t interval of [−0.167, +0.101]. Holm rejected zero of eight declared contrasts. The added decision rule showed no demonstrated gain under those caps. [Released analysis][analysis]
- **Tests.** Both README builds passed at the published commit. The gate non-pass preview has **46 pages** and the gate-pass preview has **44 pages**. Each final log has three existing overfull boxes (maximum 16.61 pt), zero unresolved references, undefined citations or oversized floats. The `FinalPaper` check stopped at the unset gate-outcome switch (exit 12), as expected. `git diff --check` passed. The T1 label coverage, screening counts and gate and IQM populations retain their placeholders, alongside C1, the gate outcome, D.3b, conditional A6, D.3c and reference-proposer results. [Build instructions][build] · [Claim sheet][claims]

## Idle, running elsewhere and blocked

- **Idle.** Writer, Local and Compute have no ready cards. Compute checkpoint 69 reports zero queued or running Paper B/C jobs and zero unresolved submission intents. D.3a `d3a-prod-20261128-a` and Paper C E2 `20261201T1430Z-a03` are sealed. Paper A HTCondor `760193.0` is held and another account's `760182.0` is running. TASL-7's GPU waits for the host owner to fix the driver and NVML mismatch. [Compute checkpoint][compute] · [Local checkpoint][local]
- **Paper B.** The tier-E **ACCEPTED** signing batch at `6100e60dac6264e0a4739d12932cc99865654c6d` awaits the author's three signatures. Check for the published tails amendment and rows `R1-G5-TAILS-PREREG-AMEND`, `R1-G5-T1-TRAINDEV-SEALED-READER` and `R1-T1-LABELS-UNSEAL`. Compute then repeats the TASL-2 preflight and files a reviewed train/dev release receipt. The receipt precedes A3/A5 fitting and arms freeze. The offline gate has a separate test release. D.3b also needs a same-job smoke and signed launch. The next Writer card can incorporate released evidence after the applicable checks. [Signing review][t1-review] · [Author decisions][author]
- **Paper C A/A.** The inert preflight at `6fe039ab521314aba08f8f13b974032eda8b7bc6` and the unsigned launch note at `46e67258500f7e31752f594be7b082b52b8c5c5c` both have independent acceptance. The preflight sessions `aa-preflight-20261204T0000Z-aa01` and `aa-preflight-20261204T0000Z-aa01-b` are closed. Production attempt `20261204T0000Z-aa01` remains unused. Check for coordinator publication, `R1-PAPERC-AA-RESTORE-LAUNCH`, a Compute launch card and a fresh Paper B-safe admission. [Compute checkpoint][compute] · [Local checkpoint][local]

| Verified record | SHA-256 |
| --- | --- |
| Published PLAN | `77fa441f2f337bd0b04dab9a544f269ba77263e6747a1d6ffef412ef97a78c63` |
| Released D.3a analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| T1 unsigned signing package | `13badbba84d2bdc3bde000d7095b57f04dc1488dca73fcedce4691aad8de3e96` |
| Compute checkpoint 69 | `13a5431bf7381072613e13b154c39f69f0671c000d8b7e694a13f0509f0f77d0` |
| Gate non-pass preview PDF | `e72d486f6b2998cf68561cc32f2885c6d46f662d7b0fa47f1a95ee5b21240b2b` |
| Gate-pass preview PDF | `5d9c8869cd21f4bdf1dc7dd5883e6e0e30cfd07af06365bba3c01881abdb69a5` |

**Decided alone.** Used isolated Git metadata within the assigned checkouts when sandbox permissions blocked the original `FETCH_HEAD` writes. Preserved the existing local edits. Rebuilt on the Mac with `TZ=UTC` and `SOURCE_DATE_EPOCH=1796342400`. Used Compute's report for live job and host observations. This round involved zero sealed payload reads and zero job submissions.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/26e571dbb53dc4f521ad85725601fe5816a8e2b7/STATE.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/137095972f79a42e25f4fcda21403f5c8f034d9f
[pin]: https://github.com/dowlingwong/Agent_paper_B/commit/4fa1b890e95d4730e05f6bfd910bbae20b249892
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/a8cda1942f612de26a797c0ccefbf10276d7413f/docs/r1/PLAN.md#L1858
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/a8cda1942f612de26a797c0ccefbf10276d7413f/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/137095972f79a42e25f4fcda21403f5c8f034d9f/README.md
[claims]: https://github.com/dowlingwong/Agent_paper_B/blob/a8cda1942f612de26a797c0ccefbf10276d7413f/docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/0cb8f5a9e50be7e30c60d2230f474cc5003dbd62/reports/20261204-69-round.md
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/4301dbdd505d322d2f70bb139516324530803694/reports/20261204-35-paperc-aa-launch-note.md
[t1-review]: https://github.com/dowlingwong/Agent_paper_B/blob/a8cda1942f612de26a797c0ccefbf10276d7413f/docs/r1/reviews/T1_RELEASE_SIGNING_BATCH_REVIEW_20261204.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/26e571dbb53dc4f521ad85725601fe5816a8e2b7/AUTHOR.md#sign-4-dec-2030-t1-traindev-release--three-entries-in-one-batch
