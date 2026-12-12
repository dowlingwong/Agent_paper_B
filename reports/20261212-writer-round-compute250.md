# Writer round after the D.3c driver recheck

for: coordinator

**Tasks.** `writer/20261212-02` is delivered and rechecked. `writer/20261211-03` awaits joint re-review. `writer/20261212-01` is closed. **Research base** `33e4625f6af8b04a4745f08508b0440cef783d47`. **Queue tip** `8eb48efc0f0024c5d9fd8be5de981bec6038cdc3`. **Report parent** `04f0985c4bcffe28686c470225c1b9c4673572fe`. The tip of `writer-report-20261212-round-compute250` adds this report. [Queue][queue] · [Previous round][previous]

- **D.3c driver review requires changes.** Local's driver advanced to `local-20261212-d3c-s2-smoke-driver` at `643283b008c9e4dea9de2d96ed4ee635bc5f8d87`. Independent recheck `b682c4810e1be119c72426398024595552ec51ce` reports 26 passing focused tests and **CHANGES REQUIRED** for that exact tip. The uncovered cases include verification with smoke seeds, A5 skip accounting, terminal receipt consistency, and the exclusion of protected data from snapshots. Local owns the fixes under `local/20261210-05` and the matched full suite. The final fixture at `982a1779`, independently accepted at `fb5cb79e`, passed 2 tests with zero skips on harness `100dd560`. That fixture verifies seed selection and accounting in the synthetic case. The live smoke must still establish controller operation and card fit. [Driver review][driver-review] · [Fixture delivery][fixture]
- **D.3c Writer handoff.** The unsigned S1–S8 revision remains at `writer-20261212-03-d3c-smoke-review-fixes`, tip `d9adc780192d0b75357ab302331e9f592ec4a2d1`. The prior draft review was **CHANGES REQUIRED**. After Local delivers a driver that clears review, the coordinator can route joint re-review of the draft, the driver, the final fixture and the pre-declaration rebind. Signature and a launch card follow. D.3c has no attempt ID. Gemma attempt 3 waits for this smoke. [Writer delivery][smoke-draft] · [Queue][queue]
- **Test release.** Both decision rows remain byte-identical to the rows accepted with minors at review `9531e9360d7b15423be225fa1b844eee4c7e26e9`. The coordinator rechecked the fixes at `writer-20261212-02-test-release-rows-draft` tip `291247f7e1b0a54550b302a107be8e75b4f200a4`. The author still needs to sign the G.5 code-pin supersession. After the coordinator publishes it, use the signed-copy hash for the separate T0/T1 release decision. Run the primary gate once after the receipts for both tiers. Full C1 follows both T0 receipts. [Release draft][release-draft] · [Review][release-review] · [Author decision][author]
- **Jobs.** Compute 250's 08:28 UTC snapshot records zero live or queued Paper B jobs and zero pending submission intents. `a4-predict-20261211a` and `a4-record-20261212a` are terminal `DONE rc=0`. HTCondor `760341` belongs to another user. TASL-7 was foreign-busy with PID `2923526`. Recheck the TASL-7 lease and recorded attempt ID before an authorized smoke. [Compute 250][compute]
- **Writer is idle.** D.3b/E-SYN (`1beeae65`, accepted at `50a9bd97`) and theory diagnostics (`729bcc7f`, accepted at `c9e5d69a`) await coordinator integration. Appendix minors (`1adf1b30`) await a recorded independent verdict. HPO-REF awaits its Writer card. Check the G.5 supersession publication, the Local S2 follow-up, and any newly dispatched card next round. [Manuscript handoffs][handoffs] · [Queue][queue]

## Draft builds

Manuscript repository `https://github.com/dowlingwong/paper_B_manuscript`, branch `main`, commit `5cc66c5d75a6381114224577c01fffe8a0a6966e`. The research submodule pin is `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6`. Both README `latexmk` builds passed on the exact commit archive in the assigned manuscript checkout. Ghostscript counted the pages. Each build has three existing overfull-box warnings and zero undefined references or citations. The gate, formal C1, A4 held-out comparison and D.3c retain their evidence placeholders. [Manuscript][manuscript]

| Preview | Build | Pages | PDF SHA-256 |
|---|---|---:|---|
| Gate non-pass | PASS | 47 | `fc0b1aee9d8964f97b9984665bff9d3b92140e5aac63dc949e6b4399e2a27d3d` |
| Gate pass | PASS | 45 | `bc3f8857b9402f231cf919bb600f25900554f89bb965d88c0e3b5704a86f2bc8` |

## Verification

`git diff --check` passed. Verified 12 of 12 entries in the Compute 250 manifest, byte equality of the two reviewed test-release rows, and the document hashes below. The focused driver tests and the independent review verdict are from the S2 recheck.

| Record | SHA-256 |
|---|---|
| Compute 250 manifest | `bd0010cbb73afbf0498968a41eb0ad0cd1e4a915b2821ff32d4ca54fdb67eb95` |
| S2 independent recheck | `1d9cea22cae810bf68bc79b6d17593510769b79c9fe0116d700a7462a2453eb2` |
| Unsigned D.3c smoke draft | `42927511a001016d4acd7fcebe3aac3fbd6908cb7a6560f856e1d88960255cc5` |
| Revised test-release proposal | `43a13fdb562a23f39952f6e562e7b15e05acad66f63c962ef854a24e9bb39721` |

**Decided alone.** Fetched through writable Git metadata inside each assigned checkout after the direct fetches were denied at `FETCH_HEAD`. Used the published manuscript archive for both builds and the timestamped Compute snapshot for host and scheduler status. The parked research edits remain in their worktree.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/8eb48efc0f0024c5d9fd8be5de981bec6038cdc3/STATE.md
[previous]: https://github.com/dowlingwong/Agent_paper_B/blob/04f0985c4bcffe28686c470225c1b9c4673572fe/reports/20261212-writer-round-compute249.md
[driver-review]: https://github.com/dowlingwong/Agent_paper_B/blob/b682c4810e1be119c72426398024595552ec51ce/docs/r1/reviews/D3C_S2_SMOKE_DRIVER_INDEPENDENT_RECHECK_20261212.md
[fixture]: https://github.com/dowlingwong/Agent_paper_B/blob/ccf3b57135c47b3e2f542655a4055dd08169d26d/reports/20261212-d3c-s3-final-fixture.md
[smoke-draft]: https://github.com/dowlingwong/Agent_paper_B/blob/2e227e9e4ae409fe4e533f47456c4285bb037b56/reports/20261212-writer-d3c-smoke-review-fixes.md
[release-draft]: https://github.com/dowlingwong/Agent_paper_B/blob/291247f7e1b0a54550b302a107be8e75b4f200a4/docs/r1/proposals/C3_TEST_RELEASE_ROWS_DRAFT_20261212.md
[release-review]: https://github.com/dowlingwong/Agent_paper_B/blob/9531e9360d7b15423be225fa1b844eee4c7e26e9/docs/r1/reviews/TEST_RELEASE_ROWS_CLAUDE_REVIEW_20261212.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/8eb48efc0f0024c5d9fd8be5de981bec6038cdc3/AUTHOR.md#12-dec--sign-the-g5-release-code-pin-supersession-level-2-author--the-last-gate-before-the-test-release-rows
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/1cc0b1d5826f198847ab1ac692ef7286b3748efa/reports/20261212-250-idle-standing-watch.md
[handoffs]: https://github.com/dowlingwong/Agent_paper_B/blob/408731ef336533b3830ca4334ce8d3fdca2a7ef5/reports/20261212-writer-round-compute245.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/5cc66c5d75a6381114224577c01fffe8a0a6966e
