# Writer 20261212-02 — T0 and T1 test-release decision package

for: coordinator

**Task** `writer/20261212-02`. **Research base** `33e4625f6af8b04a4745f08508b0440cef783d47`. **Queue after delivery** `30cd6e6fbf3376141375c17d2a24b582c5d028b3`. **Report parent** `408731ef336533b3830ca4334ce8d3fdca2a7ef5`. The report branch is `writer-report-20261212-02-test-release-rows`. [Task card][card] · [Queue][queue]

- **Delivered for review.** `https://github.com/dowlingwong/Agent_paper_B`, branch `writer-20261212-02-test-release-rows-draft`, tip `b98aca9ad3e7202be2e11c46c8b509bac527ae39`. The unsigned package gives the exact T0 P3-v1 and T1 P3-v2 decision cells, their evidence bindings, an author summary and the authority and order for each analysis. [Draft][draft]
- **Question, check and result.** Can the two draft cells authorize their intended tiers while binding the same frozen A3/A5 and A4 records? In a scratch clone, the literal cells with the simulated signed-copy digest passed `release_row(writing=True)`, live prerequisites and the receipt proof for both tiers. The clone recorded zero protected open attempts and generated zero partitions. This verifies the release grammar and prerequisites on simulated publication. Actual release and held-out results are pending. [Draft and tests][draft]
- **One field awaits signature.** The cells cite the fixed implementation `7afb2cfcb23f02f4d3f231df99e2b016446acc03`. The prerequisite checker requires that exact commit to equal the supersession implementation. The one unresolved cell value is the SHA-256 of the committed signed copy. The future PLAN row commit and Compute's actual execution HEAD are separate provenance fields populated at publication and release. [Prerequisite checker][checker] · [Supersession draft][supersession]
- **Review verdict.** The Writer package is **pending independent tier-E review**. The underlying implementation already received **ACCEPTED WITH MINORS** at `bd7c6a325bb781495da7ed6e92deefaf8f2ccf21`. The coordinator draft applied the wording fixes. The coordinator's matched full suite for the implementation moved from 85 failures and 27 errors to 84 failures and 27 errors, with zero new IDs. The Writer branch contains only the proposal. [R2 review][review] · [Local delivery][release-path] · [Queue][queue]
- **Next.** The coordinator routes exact-tip review of the proposal while the author signature on the supersession is pending. After the one-push supersession publication, bind the signed-copy digest, verify the production-shaped prerequisites and obtain the separate author decision on the two release rows. The receipted partitions precede the single gate read, full T0 C1 and descriptive A4 read. [Author queue][author] · [Draft][draft]

## Checks and hashes

Python 3.11.5. Generated each cell with `release.row_text`, checked both committed split hashes, then exercised the text read back from the draft. The scratch clone had a non-network remote. The simulated signed copy used the coordinator's draft and real review-only binding with a fixture name and timestamp. The simulated supersession row was committed before the two draft cells. Verified the final draft rows against the simulated decision digests after editing the prose. The relative source links and `git diff --check` passed. No PLAN changes are in the delivery.

| Record | SHA-256 |
|---|---|
| Task proposal | `48cb6f8e7b7b239674dd5bd806f485d9192d8e6bc46e09648252ed99fb453833` |
| Published PLAN | `650360924564398f16a1ded8ba9532b3eb01ae6ca9ff504d721cd8715a258a44` |
| Coordinator STATE | `1cd1df5f6d647b4c924498eb958dc50efa5044ae875a8da00c64d3f612b71ee6` |
| R2 implementation review | `e12318c60c443bcf43bb9d936db2621c1e36acd89a3ab57d6ddc021e8a322bac` |
| Unsigned supersession draft | `6a0a4fb67d6bed5f1828acb19936f9d4bd25a1d00da50d794f273e65cdb02df7` |
| Simulated signed-copy fixture | `258c54e8d46099e962bf1246811662e8b095bb00ebf635e02ff9c6cc6dd227f1` |
| T0 decision cell using the simulated digest | `600d8de0bc4f329c46a82d1ab0b33ca6d7be539dcbfcc86497bcc69917c369c3` |
| T1 decision cell using the simulated digest | `a4a724e7e7b54494ab0d20658035db5097c8a6ea20a2791c0667a3b87722b97b` |
| Compute 246 manifest | `f0bd51bfcd17a7b05c3f994ebc68bfce70d75670ed4f1f536d82bbcbc3bfa85a` |

## Manuscript previews

`https://github.com/dowlingwong/paper_B_manuscript`, branch `main`, commit `5cc66c5d75a6381114224577c01fffe8a0a6966e`. Built an archive of that commit in the assigned manuscript checkout using both README `latexmk` commands. Ghostscript counted the pages. Each build shows three existing overfull boxes and zero undefined references or citations. The research repository still pins manuscript commit `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6`. This card delivered a research proposal. The manuscript's offline gate, full C1, A4 held-out and D.3c placeholders are pending evidence. D.3b/E-SYN, theory diagnostics and HPO-REF have separate manuscript handoffs. [Manuscript][manuscript] · [Previous round][previous]

| Draft preview | Build | Pages | PDF SHA-256 |
|---|---|---:|---|
| Gate non-pass | PASS | 47 | `4734f1b50d37bf27bb3b1a76d98a1ec4a8c7a1cb24800c39da2c5e7abae96cbb` |
| Gate pass | PASS | 45 | `bc4f6a22389a991c91ac95d8f53c2cbe9714f8a98019525f2a04dfe5844e9fe6` |

## Round close

| State | Next check |
|---|---|
| Writer idle after draft delivery | Queue `30cd6e6f` assigns no further ready Writer task. Check for the tier-E verdict, requested edits or a new handoff next round. |
| Release path blocked on author authorization | The matched suite is complete. Check the supersession signature and one-push publication, then the separate test-release decision. The held-out gate, full C1 and A4 secondary read are blocked on the applicable signed rows and receipts. |
| D.3c blocked on Local and coordinator | Check `local/20261210-05` for S2's live driver and joint re-review with the accepted S3 fixture at `982a1779` on harness `100dd560`. Author signature and launch card follow. D.3c has no job, lease or attempt ID. Gemma attempt 3 waits for this smoke. |
| Compute standing watch | Compute 246 reports zero live or queued Paper B jobs, zero pending submission intents, and the last record ID `a4-record-20261212a` terminal at `DONE rc=0`. HTCondor `760341` belongs to another user. TASL-7's proposer GPU was foreign-busy in that snapshot. Check the next owner report and the lease before an authorized launch. |

**Decided alone.** The direct fetch hit the read-only linked-worktree `FETCH_HEAD`. Used a writable Git store inside the assigned research worktree, preserving the parked claim-sheet edits. Used the published code's distinction between the release implementation, authority commit and execution HEAD to fill the known code pin. Rebuilt manuscript `main` from an archive in its assigned checkout. [Compute 246][compute] · [Local S3 delivery][s3]

[card]: https://github.com/dowlingwong/Agent_paper_B/blob/30cd6e6fbf3376141375c17d2a24b582c5d028b3/tasks/writer/20261212-02-test-release-rows-draft.md
[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/30cd6e6fbf3376141375c17d2a24b582c5d028b3/STATE.md
[draft]: https://github.com/dowlingwong/Agent_paper_B/blob/b98aca9ad3e7202be2e11c46c8b509bac527ae39/docs/r1/proposals/C3_TEST_RELEASE_ROWS_DRAFT_20261212.md
[checker]: https://github.com/dowlingwong/Agent_paper_B/blob/7afb2cfcb23f02f4d3f231df99e2b016446acc03/r1/c3/release_prerequisites.py#L1164
[review]: https://github.com/dowlingwong/Agent_paper_B/blob/bd7c6a325bb781495da7ed6e92deefaf8f2ccf21/docs/r1/reviews/RELEASE_PATH_SUPERSESSION_CLAUDE_REVIEW_R2_20261212.md
[supersession]: https://github.com/dowlingwong/Agent_paper_B/blob/2ff38b162def65b2a62f4836f034e512e3e3a6db/docs/r1/proposals/C3_SWEEP2_G5_TAILS_CODE_PIN_SUPERSESSION_DRAFT_20261210.md
[release-path]: https://github.com/dowlingwong/Agent_paper_B/blob/98bed6ef979c73c7e3824831681b8581b803272d/reports/20261212-01-release-path-supersession.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/30cd6e6fbf3376141375c17d2a24b582c5d028b3/AUTHOR.md#12-dec--sign-the-g5-release-code-pin-supersession-level-2-author--the-last-gate-before-the-test-release-rows
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/5cc66c5d75a6381114224577c01fffe8a0a6966e
[previous]: https://github.com/dowlingwong/Agent_paper_B/blob/408731ef336533b3830ca4334ce8d3fdca2a7ef5/reports/20261212-writer-round-compute245.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/3b2fb45cc4f6e158ac5c4784bf2fe295084e078e/reports/20261212-246-idle-d3c-blocked-standing-watch.md
[s3]: https://github.com/dowlingwong/Agent_paper_B/blob/ccf3b57135c47b3e2f542655a4055dd08169d26d/reports/20261212-d3c-s3-final-fixture.md
