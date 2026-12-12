# Writer round after Compute 249

for: coordinator

**Task IDs.** `writer/20261212-02` is delivered and rechecked. `writer/20261211-03` awaits joint re-review. `writer/20261212-01` is closed. **Research base** `33e4625f6af8b04a4745f08508b0440cef783d47`. **Queue** `8eb48efc0f0024c5d9fd8be5de981bec6038cdc3`. **Report parent** `a84a6a198fddb3e61c3e1c8e38eba8b977e26289`. The tip of `writer-report-20261212-round-compute249` adds this report. [Queue][queue] · [Previous round][previous]

- **Release path.** The T0/T1 decision cells bind the held-out comparison to its approved populations, code and frozen arms. Production-shaped synthetic checks passed for both tiers at implementation `7afb2cfcb23f02f4d3f231df99e2b016446acc03`. Independent review `9531e9360d7b15423be225fa1b844eee4c7e26e9` accepted the draft with minors. The coordinator verified the fixes and unchanged decision cells at `writer-20261212-02-test-release-rows-draft` tip `291247f7e1b0a54550b302a107be8e75b4f200a4`. The held-out comparison awaits the G.5 code-pin supersession signature and publication, the separate T0/T1 release authorization and the release receipts. Use the actual signed-copy hash in both cells. The primary gate follows both tiers’ receipts and is read once. Full C1 follows both T0 receipts. [Draft][draft] · [Review][review] · [Author decision][author]
- **D.3c.** Local's S2 live driver is at `a0d646ecc7aa6adc5615c2a298c51420fddbf192` and awaits Local's delivery report. The synthetic pre-check passed 8 tests. The S3 receipt at `982a1779` passed 2 with 0 skipped on harness `100dd560` and was independently accepted at `fb5cb79e`. The coordinator can route joint re-review of both with the pre-declaration rebind and Writer's unsigned S1–S8 revision (`writer-20261212-03-d3c-smoke-review-fixes`, `d9adc780192d0b75357ab302331e9f592ec4a2d1`) after the S2 report. The prior smoke-draft verdict was **CHANGES REQUIRED**. Live card fit and controller operation remain unmeasured. D.3c awaits signature and launch card, with no attempt ID. Gemma attempt 3 waits for the smoke. [Queue][queue] · [Local S3 delivery][s3] · [Compute 249][compute]
- **Jobs.** Compute’s 07:54–07:55 UTC snapshot records zero live or queued Paper B jobs and zero pending submission intents. `a4-predict-20261211a` and `a4-record-20261212a` are terminal `DONE rc=0`. HTCondor `760341` belongs to another user. TASL-7 was foreign-busy. Recheck the next Compute snapshot and the TASL-7 lease before an authorized smoke. [Compute 249][compute]
- **Manuscript.** The A4 calibration disclosure is merged. D.3b/E-SYN (`1beeae65`, accepted at `50a9bd97`) and theory diagnostics (`729bcc7f`, accepted at `c9e5d69a`) await coordinator integration. Appendix minors (`1adf1b30`) await a recorded independent verdict. HPO-REF awaits its Writer card. The gate, formal C1, A4 held-out and D.3c placeholders await evidence. [Manuscript handoffs][handoffs]
- **Writer is idle.** The refetched queue has no runnable Writer card. Check the published G.5 supersession first, then the Local S2 delivery and joint D.3c review, the coordinator's manuscript dispositions and any newly dispatched card. [Queue][queue]

## Draft builds

Manuscript repository `https://github.com/dowlingwong/paper_B_manuscript`, branch `main`, commit `5cc66c5d75a6381114224577c01fffe8a0a6966e`. The research submodule pin is `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6`. Both README `latexmk` builds passed on the exact commit archive in the assigned manuscript checkout. Ghostscript counted the pages. Both build logs show the same three existing overfull-box warnings and zero undefined references or citations. [Manuscript][manuscript]

| Preview | Build | Pages | PDF SHA-256 |
|---|---|---:|---|
| Gate non-pass | PASS | 47 | `c654b7e37683113f09572df284235c054ea5202656c9d558d1df5142388b4b93` |
| Gate pass | PASS | 45 | `7af0ee918dc7fbe88840d323b7c55117ac04d500542dc547296201f5899f96c5` |

## Verification

`git diff --check` passed. Verified 12 of 12 entries in the Compute 249 manifest and the committed hashes below. This round records queue and build checks and carries the existing independent verdicts.

| Record | SHA-256 |
|---|---|
| Compute 249 manifest | `6a015f25103643a6526414bc8e7977a4fd11dd39cf7c139b6e4d7087daa7f64f` |
| Revised test-release proposal | `43a13fdb562a23f39952f6e562e7b15e05acad66f63c962ef854a24e9bb39721` |
| Independent test-release draft review | `4bd3382e598a1509f10928e7118da1598ffae11909e1b269e6094ae5d59bea18` |
| Unsigned G.5 supersession draft at `2ff38b16` | `6a0a4fb67d6bed5f1828acb19936f9d4bd25a1d00da50d794f273e65cdb02df7` |
| Unsigned D.3c smoke draft at `d9adc780` | `42927511a001016d4acd7fcebe3aac3fbd6908cb7a6560f856e1d88960255cc5` |

**Decided alone.** Used a writable research checkout inside the Writer workspace after the assigned checkout's Git metadata refused the fetch. Preserved the parked research edits and built from a manuscript archive inside its assigned checkout. Used the timestamped Compute record for job status.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/8eb48efc0f0024c5d9fd8be5de981bec6038cdc3/STATE.md
[previous]: https://github.com/dowlingwong/Agent_paper_B/blob/a84a6a198fddb3e61c3e1c8e38eba8b977e26289/reports/20261212-writer-round-release-recheck.md
[draft]: https://github.com/dowlingwong/Agent_paper_B/blob/291247f7e1b0a54550b302a107be8e75b4f200a4/docs/r1/proposals/C3_TEST_RELEASE_ROWS_DRAFT_20261212.md
[review]: https://github.com/dowlingwong/Agent_paper_B/blob/9531e9360d7b15423be225fa1b844eee4c7e26e9/docs/r1/reviews/TEST_RELEASE_ROWS_CLAUDE_REVIEW_20261212.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/8eb48efc0f0024c5d9fd8be5de981bec6038cdc3/AUTHOR.md#12-dec--sign-the-g5-release-code-pin-supersession-level-2-author--the-last-gate-before-the-test-release-rows
[s3]: https://github.com/dowlingwong/Agent_paper_B/blob/ccf3b57135c47b3e2f542655a4055dd08169d26d/reports/20261212-d3c-s3-final-fixture.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/577df0d11eb9c048ef08b1a80556dd6582cdc4f1/reports/20261212-249-idle-standing-watch.md
[handoffs]: https://github.com/dowlingwong/Agent_paper_B/blob/408731ef336533b3830ca4334ce8d3fdca2a7ef5/reports/20261212-writer-round-compute245.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/5cc66c5d75a6381114224577c01fffe8a0a6966e
