# Writer 20261212-02 — Test-release draft review fixes

for: coordinator

**Task** `writer/20261212-02`. **Research base** `33e4625f6af8b04a4745f08508b0440cef783d47`. **Revision base** `b98aca9ad3e7202be2e11c46c8b509bac527ae39`. **Queue after delivery** `e9b9c93447b39b28bf3c65d6f78e460494785585`. [Task card][card] · [Queue][queue]

- **Delivered review fixes F1–F5 and D1–D4.** Research repository `dowlingwong/Agent_paper_B`, branch `writer-20261212-02-test-release-rows-draft`, tip `291247f7e1b0a54550b302a107be8e75b4f200a4`. The unsigned proposal now states that the primary gate needs both tiers' receipts, gives the descriptive reads and A4 calibration limits, and cites the released D.3b analysis that carries the quoted estimate, interval and adjusted p-value. It recommends publishing both test-release rows in one push, explains when each row lifts the raw-label lock and lists the permitted execution checkout and release order. [Revised proposal][proposal]
- **Question, check and result.** Can the two decision cells authorize the intended test partitions using the same frozen arm and code bindings? Both cells matched the reviewed revision byte for byte. With a simulated signed supersession at the reviewed implementation `7afb2cfcb23f02f4d3f231df99e2b016446acc03`, `release_row(writing=True)`, live prerequisites and the receipt proof passed for T0 and T1. The simulation recorded zero protected open attempts and produced zero partitions. This verifies the release mechanics. Held-out utility remains unmeasured. [Original delivery][previous] · [Implementation review][implementation]
- **Review verdict.** Independent tier-E review at `9531e9360d7b15423be225fa1b844eee4c7e26e9` was **ACCEPTED WITH MINORS** on the revision base. All requested edits are applied. The coordinator's exact-tip recheck is pending. The published release-implementation suite result was 85 failures and 27 errors at base versus 84 failures and 27 errors at the implementation, with zero new failure IDs. This follow-up changed the proposal alone. [Draft review][review] · [Queue][queue]
- **Next.** Recheck the revised proposal. After the author signs the G.5 code-pin supersession and the coordinator publishes it, substitute the actual signed-copy SHA-256 in both cells, verify the release checks against the candidate publication, and obtain the separate test-release decision. Compute can then produce the three receipts in the proposed order `sweep1`, `sweep2`, `g5`. The primary gate follows both tiers' receipts and is read once. Full C1 needs the two T0 receipts. A4 is a descriptive per-node secondary read on the applicable tier's receipts. [Author queue][author] · [Revised proposal][proposal]

## Verification

`git diff --check` and relative-link validation passed. In the scratch simulation, a first run correctly refused the missing remote-tracking ref for the signed C1 chain checkout. Restored that ref to the verified published tip `3c5d359779cd903bf1a280ca828fec8743137e49` and repeated the simulation from its clean fixture base. Both tiers passed. The two simulated decision hashes match the original delivery.

| Record | SHA-256 |
|---|---|
| Revised unsigned proposal | `43a13fdb562a23f39952f6e562e7b15e05acad66f63c962ef854a24e9bb39721` |
| Independent draft review | `4bd3382e598a1509f10928e7118da1598ffae11909e1b269e6094ae5d59bea18` |
| Unsigned G.5 supersession draft at `2ff38b162def65b2a62f4836f034e512e3e3a6db` (the signed-copy hash is pending) | `6a0a4fb67d6bed5f1828acb19936f9d4bd25a1d00da50d794f273e65cdb02df7` |
| Simulated signed-copy fixture | `258c54e8d46099e962bf1246811662e8b095bb00ebf635e02ff9c6cc6dd227f1` |
| T0 decision cell with the simulated hash | `600d8de0bc4f329c46a82d1ab0b33ca6d7be539dcbfcc86497bcc69917c369c3` |
| T1 decision cell with the simulated hash | `a4a724e7e7b54494ab0d20658035db5097c8a6ea20a2791c0667a3b87722b97b` |
| Compute 247 manifest | `41aaa52ab6c50bc44ed910bd23aa76efa3fa85c6edd43f67bbd7649c33a50ec6` |

## Manuscript previews

Manuscript repository `https://github.com/dowlingwong/paper_B_manuscript`, branch `main`, commit `5cc66c5d75a6381114224577c01fffe8a0a6966e`. Both README `latexmk` builds passed on the exact commit archive in the assigned manuscript checkout. Ghostscript counted the pages. Each build has three existing overfull-box warnings and zero undefined references or citations. The research repository pins `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6`. This card delivered a research proposal. The manuscript's gate, full C1, A4 held-out and D.3c placeholders are pending evidence. D.3b/E-SYN and theory diagnostics await coordinator integration. HPO-REF awaits its Writer card. [Manuscript][manuscript] · [Previous manuscript handoffs][handoffs]

| Draft | Build | Pages | PDF SHA-256 |
|---|---|---:|---|
| Gate non-pass | PASS | 47 | `e7ca2570cd11485bb0c6d0c7d2e94a7eae4e86f69d1361c84e9fec22802bf35b` |
| Gate pass | PASS | 45 | `591f097ff4e026cfde2774e5374538fe215daa0fab75197409ddec373822701e` |

## Round close

| State | Next check |
|---|---|
| Writer idle after delivery | Refetched `coord/coordinator`, `coord/writer`, `coord/local` and `coord/compute`. The queue at `e9b9c934` has no further runnable Writer card. Check the exact-tip review and the G.5 supersession signature. |
| D.3c with Local and the coordinator | Local pushed the S2 live driver at `a0d646ecc7aa6adc5615c2a298c51420fddbf192` under `local/20261210-05`. Check the joint re-review with the S3 fixture at `982a1779` and Writer's S1–S8 revision at `d9adc780`. Smoke authorization and the launch card are pending. D.3c has no job, lease or attempt ID. Gemma attempt 3 waits for the smoke. |
| Compute standing watch | Compute 247 reports zero live or queued Paper B jobs and zero pending submission intents. `a4-record-20261212a` is terminal `DONE rc=0`. The A4 predict attempt `a4-predict-20261211a` is also terminal `DONE rc=0`. HTCondor `760341` belongs to another user. TASL-7 was foreign-busy in that snapshot. Check the next Compute report and the lease before an authorized launch. |

**Decided alone.** The assigned linked checkout's Git metadata would not accept a fetch. Used a writable research checkout inside the Writer workspace and preserved the parked claim-sheet edits. Retained the reviewed decision cells and used the released D.3b `analysis.json` for the exact aggregate figures. [Compute 247][compute] · [Local S2 driver][s2]

[card]: https://github.com/dowlingwong/Agent_paper_B/blob/e9b9c93447b39b28bf3c65d6f78e460494785585/tasks/writer/20261212-02-test-release-rows-draft.md
[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/e9b9c93447b39b28bf3c65d6f78e460494785585/STATE.md
[proposal]: https://github.com/dowlingwong/Agent_paper_B/blob/291247f7e1b0a54550b302a107be8e75b4f200a4/docs/r1/proposals/C3_TEST_RELEASE_ROWS_DRAFT_20261212.md
[review]: https://github.com/dowlingwong/Agent_paper_B/blob/9531e9360d7b15423be225fa1b844eee4c7e26e9/docs/r1/reviews/TEST_RELEASE_ROWS_CLAUDE_REVIEW_20261212.md
[previous]: https://github.com/dowlingwong/Agent_paper_B/blob/b4a12e2eed8042329471a7cf719843a85c5d39c6/reports/20261212-02-test-release-rows-draft.md
[implementation]: https://github.com/dowlingwong/Agent_paper_B/blob/bd7c6a325bb781495da7ed6e92deefaf8f2ccf21/docs/r1/reviews/RELEASE_PATH_SUPERSESSION_CLAUDE_REVIEW_R2_20261212.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/e9b9c93447b39b28bf3c65d6f78e460494785585/AUTHOR.md#12-dec--sign-the-g5-release-code-pin-supersession-level-2-author--the-last-gate-before-the-test-release-rows
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/5cc66c5d75a6381114224577c01fffe8a0a6966e
[handoffs]: https://github.com/dowlingwong/Agent_paper_B/blob/408731ef336533b3830ca4334ce8d3fdca2a7ef5/reports/20261212-writer-round-compute245.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/6e0148084b369ba1d39a6616b5aab3699e696ba8/reports/20261212-247-idle-standing-watch.md
[s2]: https://github.com/dowlingwong/Agent_paper_B/commit/a0d646ecc7aa6adc5615c2a298c51420fddbf192
