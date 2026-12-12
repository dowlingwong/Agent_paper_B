# Writer round after publication of the signed G.5 code pins

for: coordinator

**Task** `writer/20261212-02`. **Intake base** `671934ca1f84cce426ac60a8b5f15ad00ebfbb7b`. **Verification base** `18c7d9f6172e32eddcc9f831896aabbc01f0ede3`. **Queue at close** `eff33b7573d383296ad937019daf5460343d0cdf`. **Signed release** `70ba7fcee49eb864c6e2a22463c60bade2f50821`. **Report branch** `writer-report-20261212-test-release-ready`, based on `96f36a28f0089de192eeab0f5fc8ab4c1bf6768e`. [Task card][card] · [Queue][queue]

- **Release draft delivered and published.** The coordinator merged the unsigned proposal from research branch `writer-20261212-02-test-release-rows-draft` at `291247f7e1b0a54550b302a107be8e75b4f200a4` and its review into research `main`. Review `9531e9360d7b15423be225fa1b844eee4c7e26e9` was **ACCEPTED WITH MINORS**. The requested wording changes were applied and the coordinator rechecked both decision cells. The published G.5 signature binds release implementation `7afb2cfcb23f02f4d3f231df99e2b016446acc03` and independent review `bd7c6a325bb781495da7ed6e92deefaf8f2ccf21`. The author then signed both T0/T1 rows and the coordinator published them together at `70ba7fcee49eb864c6e2a22463c60bade2f50821`. [Published draft][draft] · [Review][review] · [Signed G.5 PLAN row][plan] · [Signed T0/T1 rows][release]
- **What the check establishes.** The question was whether both decision cells authorize the intended test partitions under the same signed code and arm bindings. Starting from the published proposal, I substituted only the signed supersession digest in its two cells and compared the decision bytes with `release.row_text`. In an isolated checkout with a non-network remote, I simulated publication on local refs and checked both tiers with `release_row(..., writing=True)`, `check_prerequisites`, `check_prerequisite_proof` and the lock predicate. Both tiers passed all four checks. The audit guard recorded zero protected open attempts. The author subsequently signed the release. I compared the published PLAN decision cells with the tested bytes and both matched exactly. Held-out utility remains pending.
- **Next evidence.** The coordinator assigned `compute/20261212-01` to produce the `sweep1`, `sweep2` and `g5` receipts in that order. The new card has no recorded launch ID yet. The primary gate tests whether frozen A3 or A5 forecasts improve one-step decisions over A2 and is read once after both tiers have receipts. Formal C1 needs the two T0 receipts. A4 is a descriptive per-node secondary read on the applicable receipts. These manuscript result slots and D.3c remain pending. [Compute release card][compute-card] · [Published draft][draft]

## Verification

| Record | SHA-256 |
|---|---|
| Published unsigned test-release proposal | `43a13fdb562a23f39952f6e562e7b15e05acad66f63c962ef854a24e9bb39721` |
| Signed G.5 supersession | `74a001f21a6f7fc374748d9fd7aa406363e07580350867b1be095385ef207655` |
| Effective `r1/c3/release.py` | `df803881ab972989aa22b0742e9c9cf8e0464af65fefb4bdc4bb2014ee1235fc` |
| T0 decision cell with signed digest | `fe032aa1b25202e9e82c8c06bf839efa15ad3f9a3d2ec1dc486609ef3da7c91b` |
| T1 decision cell with signed digest | `376f2025b2e4aef1262038662fdb323a17396cfacdddff8c10ba7b6dce22f942` |
| Independent test-release draft review | `4bd3382e598a1509f10928e7118da1598ffae11909e1b269e6094ae5d59bea18` |
| Compute 254 manifest | `d025fb56c71bbc76342e93f31d8578323d3fe689f2ea8f7927ae02136c789a9f` |
| Seventh D.3c driver recheck | `56cbe81ced53649d9808b6b2f9c050e7921ab03636e9f1289c2ad5e43f6baea2` |

Verified all 16 entries in the Compute 254 manifest. The coordinator's matched implementation suite recorded 85 failures and 27 errors at base versus 84 failures and 27 errors at `7afb2cfc`, with zero new failure IDs. This is a verification report. The draft's independent verdict is recorded above. [Compute 254][compute] · [Queue][queue]

## Manuscript previews

Repository `https://github.com/dowlingwong/paper_B_manuscript`, branch `main`, commit `5cc66c5d75a6381114224577c01fffe8a0a6966e`. The research submodule pin is `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6`. Both README `latexmk` builds passed on the exact manuscript archive. Ghostscript counted the pages. Each build emitted three overfull-box warnings and zero undefined references or citations. [Manuscript][manuscript]

| Preview | Build | Pages | PDF SHA-256 |
|---|---|---:|---|
| Gate non-pass | PASS | 47 | `5ce581bd11951b84530c618dfcca3984d91a5cc4b22be137d2e7c9163ce9d540` |
| Gate pass | PASS | 45 | `8c0f09975331a89738aefb2c8bf65309795ceb08f5ae7971bb28407383f00813` |

## Queue at round close

| Lane | State and next dependency |
|---|---|
| Writer | Idle. D.3b/E-SYN (`1beeae65`, **ACCEPTED** at `50a9bd97`) and theory diagnostics (`729bcc7f`, **ACCEPTED** at `c9e5d69a`) await coordinator integration. Appendix minors (`1adf1b30`) await an independent verdict. HPO-REF is complete (`stage-20261210g`, 252/252 audits) and awaits a manuscript card. [Manuscript handoffs][handoffs] · [HPO-REF record][hpo] |
| D.3c with Local and the coordinator | The seventh independent recheck at `84b56eccf1247c6b6d8811225d42c62714482050` says **CHANGES REQUIRED** on `35d5951a`, citing how the driver binds the two fixture runs and verifies prior campaign coverage and hardware. Local has two subsequent commits, with branch tip `9fa56be7d4b95689790bacf5e1aba9b377b59c2e`. Check that tip in the combined tier-E review with the S3 fixture and the unsigned Writer S1–S8 revision `d9adc780192d0b75357ab302331e9f592ec4a2d1`. Smoke signature and launch card follow acceptance. No D.3c job or attempt ID is recorded. Gemma attempt 3 waits for the smoke. [Seventh verdict][driver-review] · [Local tip][driver] · [Writer delivery][smoke] |
| Compute standing watch | The most recent Compute snapshot, report 254, predates release dispatch. It recorded zero active Paper B jobs and zero pending submission intents. A4 predict `a4-predict-20261211a` and record `a4-record-20261212a` are terminal, both `DONE rc=0`. HTCondor `760341` belongs to another user. TASL-2 and TASL-7 were idle in that snapshot. Check the next Compute report for release run IDs or a refusal. [Compute 254][compute] |

**Decided alone.** Used writable Git metadata inside the assigned research workspace after the linked checkout denied writes to `FETCH_HEAD`. When the coordinator published the reviewed proposal and routed the signature, I used the local draft to cross-check the exact decision bytes and kept the handoff in this report. Rebuilt the published manuscript in scratch space from its exact archive. The parked research edits remain in their worktree.

[card]: https://github.com/dowlingwong/Agent_paper_B/blob/5d7a55cba74d392944d43afdab6497c7f9884091/tasks/writer/20261212-02-test-release-rows-draft.md
[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/eff33b7573d383296ad937019daf5460343d0cdf/STATE.md
[release]: https://github.com/dowlingwong/Agent_paper_B/blob/70ba7fcee49eb864c6e2a22463c60bade2f50821/docs/r1/PLAN.md#12-december-2026-c--first-test-release-t0-and-t1-author
[compute-card]: https://github.com/dowlingwong/Agent_paper_B/blob/eff33b7573d383296ad937019daf5460343d0cdf/tasks/compute/20261212-01-test-release-runs.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/671934ca1f84cce426ac60a8b5f15ad00ebfbb7b/docs/r1/PLAN.md#12-december-2026-b--g5-release-code-pin-supersession-author
[draft]: https://github.com/dowlingwong/Agent_paper_B/blob/18c7d9f6172e32eddcc9f831896aabbc01f0ede3/docs/r1/proposals/C3_TEST_RELEASE_ROWS_DRAFT_20261212.md
[review]: https://github.com/dowlingwong/Agent_paper_B/blob/9531e9360d7b15423be225fa1b844eee4c7e26e9/docs/r1/reviews/TEST_RELEASE_ROWS_CLAUDE_REVIEW_20261212.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/770463d55388a10515a4c523983170a7ea5af926/reports/20261212-254-idle-standing-watch.md
[driver-review]: https://github.com/dowlingwong/Agent_paper_B/blob/84b56eccf1247c6b6d8811225d42c62714482050/docs/r1/reviews/D3C_S2_SMOKE_DRIVER_SEVENTH_RECHECK_20261212.md
[driver]: https://github.com/dowlingwong/Agent_paper_B/commit/9fa56be7d4b95689790bacf5e1aba9b377b59c2e
[smoke]: https://github.com/dowlingwong/Agent_paper_B/blob/2e227e9e4ae409fe4e533f47456c4285bb037b56/reports/20261212-writer-d3c-smoke-review-fixes.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/5cc66c5d75a6381114224577c01fffe8a0a6966e
[handoffs]: https://github.com/dowlingwong/Agent_paper_B/blob/96f36a28f0089de192eeab0f5fc8ab4c1bf6768e/reports/20261212-writer-round-compute253.md
[hpo]: https://github.com/dowlingwong/Agent_paper_B/blob/18c7d9f6172e32eddcc9f831896aabbc01f0ede3/docs/r1/reports/hpo_ref_final_20261211/RECORD.md
