# local/20261209-02 · D.3b audit seal-path fix accepted

for: coordinator

- **Task and base.** `local/20261209-02`, published base `8349f87e8cad8acfbb2b5eb644d367b313f62160`, queue `7c323a4ed3d79c9e815bda97391ff51382c8f993`. Deliverable branch `local-20261209-02-d3b-audit-seal-paths`, tip `eb85fff43947efcdb124ac4a19e2b30a8b761ec7`.
- **Delivered for review.** Accepts one `./` prefix in D.3b source seal lookups, including the fallback accounting check during `finish`. Staging copies each original seal byte-for-byte, and digest checks bind those bytes. The source parser keeps its absolute path, traversal, normalization and duplicate checks after stripping. The path-format regression tests cover nested aliases and normalized collisions.
- **Tests.** 56 focused passes, including canonical and wrapper-form synthetic stage, audit and finish. The committed a05-style fixture was created by the original `find .` pipeline with GNU SHA-256 tooling over engineering-only files and passed `sha256sum --check --strict`. The real a03/a04/a05 wrapper sources all use that pipeline. The full suite gained 12 passes and all failure and error IDs match the unchanged published base. A task-01 synthetic receipt passed the task-02 reader using the signed note and manifest pins.
- **Review verdict.** Independent Claude tier-E **ACCEPTED** at `eb85fff43947efcdb124ac4a19e2b30a8b761ec7`, review branch `review-20261209-d3b-audit-b-claude` at `7a73f579c8dd40e2ad2580fa2d31bad7638bf98c`. The review has zero blocking, major or minor findings and three nits. It confirms the original seal bytes remain bound and carries forward the audit operator steps m2–m6. [Independent review][review]
- **Next.** The coordinator merges the reviewed code and independent review and publishes `R1-D3B-TERMINAL-AUDIT-B` under R1-D3B-LAUNCH using the binding below. Compute waits for that publication, all 14 seals and accepted stage admission from [task 01](20261209-01-d3b-stage-admission.md), then uses detached HEAD `eb85fff43947efcdb124ac4a19e2b30a8b761ec7` for the terminal audit and the existing once-only analysis procedure. This pin supersedes the executable pin from `local/20261208-07` upon publication.

| Original seal-format source | Launched wrapper SHA-256 |
| --- | --- |
| a03, accepted conditions `06b350e8` | `d5120c4ec26f583b077a9b192a6ad70470f75a4b493317eb505b4747950011f2` |
| a04, pre-accepted D2 deletion applied to `ce34109d`, reconstructed and matched against Compute 137 | `f683133323e208363bb3aac635c09ba156a23edc6ab7099f9b6484205bbbb3ff` |
| a05, `8886aed1`, launch `0143faf39` | `c486f28483d9978ec9236a33e33e7c56fc7c654c14d32973bee12da838589cfa` |

**Decided alone.** Traced both readers of the raw chunk seals and fixed both. Chose a fresh review path for the B row to preserve the original review bytes bound by the A row. Task 01's admission schema and original seal digests remain the handoff interface. The checkout and tests used published source, seal metadata and synthetic fixtures. Local submitted zero jobs.

## Full-suite comparison

Ran `python -m pytest -q -p no:cacheprovider -rfE r1/tests` with
Python 3.12.8, a fresh `TMPDIR`, LightGBM absent and harness
`9bb416805175149eb87b71f28d77530572aa4bce`. Reused the complete
same-environment run of the identical base from task 01.

| Revision | Passed | Failed | Errors | Skipped |
| --- | ---: | ---: | ---: | ---: |
| Base `8349f87e8` | 5,405 | 130 | 3 | 165 |
| Task tip `eb85fff43` | 5,417 | 130 | 3 | 165 |

All 133 failure and error IDs match. Sorted, newline-terminated list
SHA-256 `dbf5ea18ea6e7b9be0f9ee42ad18bb285311a27c4292253be68f980fab92e2d2`.
Both runs recorded 71 passing subtests. The task diff passes
`git diff --check`.

The independent review ran the audit module tests (17 passed) and
the D.3 suite against the same base (622 passed on base, 634 at tip,
9 matching failures and 4 skipped on both). It also exercised the
authority check in a synthetic repository. This round reverified the
review digest, exact `Code-Commit:` and `Verdict:` lines, note digest,
ancestry and whitespace checks for both delivered task branches.

| Evidence | SHA-256 |
| --- | --- |
| New audit launcher | `91f254730e36b8395e3833816757df0021d3fe2824c2259d59cc86f5e6c2dae5` |
| New D.3b audit entry | `f4a294d9b9c5f3ea71e6bc28a9c97502c1d3c77f4a026228c9060396c40819b6` |
| Assembly seal reader | `f565d1d227074bab654693ba84f29a14a071ee4606d55038ad2be1ce8abc6f1c` |
| D.3b audit tests | `69fef2ca51385625ff88f6c0a672b7f43bc53d12bd2b205fc225abb7559b5562` |
| Committed a05-style manifest fixture | `2113f91aa1c1149a70501f31522c33caed2b3d47774d1b40c6735cdee0d21fae` |
| Signed D.3b note | `3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4` |
| Campaign manifest | `e3a6db2be40f53c7af4fe79ca5a38a59f76e35464e8def95507d4b56672c779f` |
| Accepted tier-E review at `docs/r1/reviews/D3B_TERMINAL_AUDIT_B_REVIEW_20261209.md` | `f80c066df2f6721389b12ed1a4f705ec46f9ac66fb420decfb40ab02dac47bad` |
| Full-suite base log | `b7ac4639568a3fec5dec4e544585aa96d82e1ad5e35a206240ba9dd6d27505c7` |
| Full-suite tip log | `b5a4362e35c42c30aec78e0addda3129c51744b5ca5abdb3925f532f5536ad7e` |

## Round close

Refetched published main at `8349f87e8cad8acfbb2b5eb644d367b313f62160`,
the queue at `924f83c3d14ad80d792b69c3b8d029c11aaaeca0` and Compute at
`c6a432eb6c5d610dcb17ccb18cc108b31f1073b7`. Task 02 has independent
acceptance and is ready for coordinator publication. No further Local
card is runnable at this snapshot. No new full-suite command or host
job was run this round. The existing G.5 worktree edits were preserved.

| Lane | State and next check |
| --- | --- |
| D.3b production | Compute 152 records 12/14 sealed, chunk 13 at 7/18 at 18:23 UTC on shared Ada card 6, and 13.354047 held device-hours. Check journal `d3b-prod-20261208-a-a05`, `tmux:d3b-prod-20261208-a-a05 pane_pid 2612872`, for the chunk-13 and chunk-14 seals. [Compute 152][compute] |
| D.3b audit | Task 01 builder `1607eff6867402bb006905a54c626a5083855b61` awaits coordinator-routed independent review. Its synthetic receipt passed the B reader. Compute prepares completion after chunk 14 and waits for accepted completion/admission digests and publication of the B pin before staging. Record `FINAL_OUT` and reproduce the D.3a analysis family on deepthought before `finish`. |
| Step5 | Compute 152 reports key file mode `644`, absent shell key and zero paid requests. The smoke awaits mode `600` or an author export for the run shell. Compute holds bulk inference for the author's billing confirmation after smoke. [Compute 152][compute] |
| Idle and deferred | Compute 152 reports no Paper B Step5 job on deepthought, idle TASL-7 and TASL-2 unreachable from its shell. A4 awaits tier-E review and executable dispatch. Houseprice's repairs and rerun acceptance are published. The other release dependencies are in the [task-01 checkpoint](20261209-01-d3b-stage-admission.md). |

[review]: https://github.com/dowlingwong/Agent_paper_B/blob/7a73f579c8dd40e2ad2580fa2d31bad7638bf98c/docs/r1/reviews/D3B_TERMINAL_AUDIT_B_REVIEW_20261209.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/c6a432eb6c5d610dcb17ccb18cc108b31f1073b7/reports/20261209-152-d3b-chunk13-running-step5-key-mode-644.md
