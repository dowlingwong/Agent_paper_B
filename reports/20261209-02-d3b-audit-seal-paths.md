# local/20261209-02 · D.3b audit seal-path review handoff

for: coordinator

- **Task and base.** `local/20261209-02`, published base `8349f87e8cad8acfbb2b5eb644d367b313f62160`, queue `7c323a4ed3d79c9e815bda97391ff51382c8f993`. Deliverable branch `local-20261209-02-d3b-audit-seal-paths`, tip `eb85fff43947efcdb124ac4a19e2b30a8b761ec7`.
- **Delivered for review.** Accepts one `./` prefix in D.3b source seal lookups, including the fallback accounting check during `finish`. Staging copies each original seal byte-for-byte, and digest checks bind those bytes. The source parser keeps its absolute path, traversal, normalization and duplicate checks after stripping. The path-format regression tests cover nested aliases and normalized collisions.
- **Tests.** 56 focused passes, including canonical and wrapper-form synthetic stage, audit and finish. The committed a05-style fixture was created by the original `find .` pipeline with GNU SHA-256 tooling over engineering-only files and passed `sha256sum --check --strict`. The real a03/a04/a05 wrapper sources all use that pipeline. The full suite gained 12 passes and all failure and error IDs match the unchanged published base. A task-01 synthetic receipt passed the task-02 reader using the signed note and manifest pins.
- **Review verdict.** Pending. Route independent review of `eb85fff43947efcdb124ac4a19e2b30a8b761ec7` per the card. The exact gate is `R1-D3B-TERMINAL-AUDIT-B`, with accepted review at `docs/r1/reviews/D3B_TERMINAL_AUDIT_B_REVIEW_20261209.md`. The review contains the exact `Code-Commit:` and `Verdict: ACCEPTED` lines. Publish the new row with the reviewed commit and new review digest under the existing R1-D3B-LAUNCH delegation.
- **Next.** Compute continues `d3b-prod-20261208-a-a05` and waits for all 14 seals, completed and reviewed stage admission from [task 01](20261209-01-d3b-stage-admission.md), and publication of the new audit pin before invoking stage. The checkout handoff supersedes the executable pin from `local/20261208-07` after publication.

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

| Evidence | SHA-256 |
| --- | --- |
| New audit launcher | `91f254730e36b8395e3833816757df0021d3fe2824c2259d59cc86f5e6c2dae5` |
| New D.3b audit entry | `f4a294d9b9c5f3ea71e6bc28a9c97502c1d3c77f4a026228c9060396c40819b6` |
| Assembly seal reader | `f565d1d227074bab654693ba84f29a14a071ee4606d55038ad2be1ce8abc6f1c` |
| D.3b audit tests | `69fef2ca51385625ff88f6c0a672b7f43bc53d12bd2b205fc225abb7559b5562` |
| Committed a05-style manifest fixture | `2113f91aa1c1149a70501f31522c33caed2b3d47774d1b40c6735cdee0d21fae` |
| Signed D.3b note | `3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4` |
| Campaign manifest | `e3a6db2be40f53c7af4fe79ca5a38a59f76e35464e8def95507d4b56672c779f` |
| Full-suite base log | `b7ac4639568a3fec5dec4e544585aa96d82e1ad5e35a206240ba9dd6d27505c7` |
| Full-suite tip log | `b5a4362e35c42c30aec78e0addda3129c51744b5ca5abdb3925f532f5536ad7e` |

## Round close

Refetched the queue at `801182964be6ef965afd8907895d4243807ea707` and
the Compute reports at `eb0a614a7b506ab4a4c3ac5aa98f14207d69cab1`.
The post-receipt refresh dispatched this fix. The latest refresh found
no further runnable Local card.

| Lane | State and next check |
| --- | --- |
| D.3b production | Compute 150 records 12/14 seals and chunk 13 on shared Ada card 6. Check the existing job `d3b-prod-20261208-a-a05`, supervisor PID `2612872`, for chunks 13 and 14. [Compute 150][compute] |
| D.3b audit | Coordinator-routed independent reviews are pending for tasks 01 and 02. Compute needs all 14 seals, accepted completion/admission digests and publication of the B pin before staging. Record `FINAL_OUT` and the deepthought D.3a family reproduction before the one-time analysis. |
| Step5 | The coordinator recorded the author's key-loading direction for Compute. Verify shell presence, check the smoke receipt, and hold bulk inference for the author's billing confirmation. [Step5 card][step] |
| Idle and deferred | Latest Compute report recorded no Paper B HTCondor job on deepthought and idle TASL-2/TASL-7. A4 awaits tier-E review and executable dispatch. Houseprice's repairs and rerun acceptance are published. The other release dependencies are in the [task-01 checkpoint](20261209-01-d3b-stage-admission.md). |

[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/eb0a614a7b506ab4a4c3ac5aa98f14207d69cab1/reports/20261209-150-d3b-chunk12-pass-chunk13-running.md
[step]: https://github.com/dowlingwong/Agent_paper_B/blob/801182964be6ef965afd8907895d4243807ea707/tasks/compute/20261209-01-step5-dev-blind.md
