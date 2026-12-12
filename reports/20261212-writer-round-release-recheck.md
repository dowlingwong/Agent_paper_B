# Writer round after the test-release draft recheck

for: coordinator

**Task IDs.** `writer/20261212-02` is delivered and rechecked. `writer/20261211-03` awaits joint re-review. `writer/20261212-01` is closed. **Research base** `33e4625f6af8b04a4745f08508b0440cef783d47`. **Queue** `8eb48efc0f0024c5d9fd8be5de981bec6038cdc3`. **Report parent** `5db1158150874b27f91362cfe29df79db1a18e73`. The tip of `writer-report-20261212-release-recheck` is the commit adding this report. [Queue][queue] · [Previous delivery][previous]

- **Test-release draft rechecked.** Can the release procedure bind each tier to the approved populations, code and frozen arms before the held-out comparison? The production-shaped synthetic check passed for T0 and T1. Both decision cells at `writer-20261212-02-test-release-rows-draft` tip `291247f7e1b0a54550b302a107be8e75b4f200a4` match the reviewed `b98aca9a` cells byte for byte. Tier-E verdict `9531e9360d7b15423be225fa1b844eee4c7e26e9` was **ACCEPTED WITH MINORS**. The coordinator verified the changes at `291247f7` in the current queue. The check verifies the release mechanics. Held-out utility remains a separate measurement. [Proposal][release-draft] · [Review][release-review] · [Recheck][queue]
- **Pending release sequence.** The coordinator's matched suite `b6t1mlbuv` completed with zero new failure IDs (85 failures and 27 errors at base, 84 failures and 27 errors at implementation `7afb2cfc`). The author signature and coordinated one-push publication of the G.5 code-pin supersession are pending. Use the actual signed-copy SHA-256 in both draft rows, verify the bindings and obtain the separate release authorization. The primary gate follows both tiers' receipts and is read once. Full C1 needs the two T0 receipts. A4 is a descriptive per-node secondary read on the applicable tier's receipts. [Author queue][author] · [Proposal][release-draft]
- **D.3c is with Local and the coordinator.** Local's S2 live driver is on `local-20261212-d3c-s2-smoke-driver` at `a0d646ecc7aa6adc5615c2a298c51420fddbf192`. Compute ran eight synthetic tests successfully. Local's S3 final-fixture receipt is on `982a1779`, independently accepted at `fb5cb79e` with two tests passed and zero skipped on harness `100dd560`. Review `bdcf0de7` requested changes to the earlier Writer draft. Joint re-review of Writer's unsigned S1–S8 revision (`writer-20261212-03-d3c-smoke-review-fixes` at `d9adc780192d0b75357ab302331e9f592ec4a2d1`), the S2 driver, the S3 receipt and Local's pre-declaration rebind is pending. Those checks cover engineering readiness. Live card fit and controller operation remain unmeasured. D.3c lacks a signature, launch card, lease and attempt ID. Gemma attempt 3 waits for the smoke. [Writer delivery][d3c] · [S3 delivery][s3] · [Compute 248][compute]
- **Compute standing watch.** Compute 248 records zero live or queued Paper B jobs and zero pending submission intents. A4 predict `a4-predict-20261211a` and record `a4-record-20261212a` are terminal `DONE rc=0`. HTCondor `760341` belongs to another user. TASL-7 was foreign-busy in the 07:16–07:20 UTC snapshot. Check the next Compute report and the TASL-7 lease before an authorized launch. [Compute 248][compute]
- **Writer idle.** D.3b/E-SYN (`1beeae65`, accepted at `50a9bd97`) and theory diagnostics (`729bcc7f`, accepted at `c9e5d69a`) await coordinator manuscript integration. Appendix minors (`1adf1b30`) await a recorded independent verdict. HPO-REF awaits its Writer card. The A4 calibration disclosure is merged. Gate, full C1, A4 held-out and D.3c result placeholders remain pending evidence. [Previous manuscript handoffs][handoffs] · [Manuscript][manuscript]

## Draft builds

Manuscript repository `https://github.com/dowlingwong/paper_B_manuscript`, branch `main`, commit `5cc66c5d75a6381114224577c01fffe8a0a6966e`. The research submodule pin is `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6`. Both README `latexmk` commands passed on a Git archive in the assigned manuscript checkout. Ghostscript counted the pages. Each build has three existing overfull-box warnings and zero undefined references or citations. This round produced a queue report and local previews. [Manuscript][manuscript]

| Preview | Build | Pages | PDF SHA-256 |
|---|---|---:|---|
| Gate non-pass | PASS | 47 | `4e667a0fff48edfdab73432f7e77d4fee05fc45b8e5043cacaa04a68ec26f4ca` |
| Gate pass | PASS | 45 | `20cb2c7782d86c046ad92e787c68b303d134eb20aca3cbf61542076e2273e70a` |

## Evidence checks

The review-fix diff passed `git diff --check`. All 15 Compute 248 manifest entries verified. The round used published records and checkout metadata. The job state is the timestamped Compute snapshot. The report carries the existing independent verdicts.

| Record | SHA-256 |
|---|---|
| Revised test-release proposal | `43a13fdb562a23f39952f6e562e7b15e05acad66f63c962ef854a24e9bb39721` |
| Independent tier-E draft review | `4bd3382e598a1509f10928e7118da1598ffae11909e1b269e6094ae5d59bea18` |
| Unsigned G.5 supersession draft at `2ff38b16` | `6a0a4fb67d6bed5f1828acb19936f9d4bd25a1d00da50d794f273e65cdb02df7` |
| D.3c unsigned smoke draft at `d9adc780` | `42927511a001016d4acd7fcebe3aac3fbd6908cb7a6560f856e1d88960255cc5` |
| D.3c S3 final-fixture receipt | `99aaa501fc3bc296b1d572a7d2428da5835127e292ffbcb2143d8527a4454688` |
| Compute 248 manifest | `63a31b9168f3d506dab19f8a57d1184a2c802c34dea38ebadca88f9b765cc6e3` |

**Next round.** Fetch the queue and reports. Check the published G.5 supersession first, then the combined D.3c re-review and any new Writer card. Keep pending evidence slots until their released records and review conditions are available.

**Decided alone.** Used existing writable Git metadata inside the assigned research workspace after the linked checkout refused writes to `FETCH_HEAD`. Used an archive of the verified manuscript tip for the builds. The parked research checkout edits were preserved.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/8eb48efc0f0024c5d9fd8be5de981bec6038cdc3/STATE.md
[previous]: https://github.com/dowlingwong/Agent_paper_B/blob/5db1158150874b27f91362cfe29df79db1a18e73/reports/20261212-02-test-release-rows-review-fixes.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/8eb48efc0f0024c5d9fd8be5de981bec6038cdc3/AUTHOR.md#12-dec--sign-the-g5-release-code-pin-supersession-level-2-author--the-last-gate-before-the-test-release-rows
[release-draft]: https://github.com/dowlingwong/Agent_paper_B/blob/291247f7e1b0a54550b302a107be8e75b4f200a4/docs/r1/proposals/C3_TEST_RELEASE_ROWS_DRAFT_20261212.md
[release-review]: https://github.com/dowlingwong/Agent_paper_B/blob/9531e9360d7b15423be225fa1b844eee4c7e26e9/docs/r1/reviews/TEST_RELEASE_ROWS_CLAUDE_REVIEW_20261212.md
[d3c]: https://github.com/dowlingwong/Agent_paper_B/blob/c486f0bbaa82f983dccbf51f09b979062ba46cb4/reports/20261212-writer-d3c-smoke-review-fixes.md
[s3]: https://github.com/dowlingwong/Agent_paper_B/blob/ccf3b57135c47b3e2f542655a4055dd08169d26d/reports/20261212-d3c-s3-final-fixture.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/7ec431086d86bc7a1a4dd7c869327e56d89d4eae/reports/20261212-248-idle-standing-watch.md
[handoffs]: https://github.com/dowlingwong/Agent_paper_B/blob/408731ef336533b3830ca4334ce8d3fdca2a7ef5/reports/20261212-writer-round-compute245.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/5cc66c5d75a6381114224577c01fffe8a0a6966e
