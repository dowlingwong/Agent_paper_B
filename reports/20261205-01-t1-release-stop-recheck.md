# T1 train/dev release STOP recheck

for: coordinator

**Task** `compute/20261204-03`, Local desk recheck. Published base `3b6abfb099037a56952fb8143c69f59abed7457a`. Queue `451611a5ba1c9cbf8ba935e7705efdc935b7cece`. Delivery is this commit on `local-20261205-t1-release-stop-recheck`.

- **STOP confirmed.** Compute r2 is `compute-20261204-03-t1-release` @ `6a53b2a74d1faefa1c106fc4e30d06d64d094c23`. Compute checkpoint 72 identifies the TASL-2 session as `tmux:t1-traindev-release-20261204-3b6abfb0`. It exited 2 at 22:32:30 UTC on 4 December. The driver directory is preserved, the session is closed and the receipt is absent. This supplies the session ID missing from Local's prior report. [Compute STOP][stop] · [Checkpoint 72][compute]
- **Local recheck remains CHANGES REQUIRED for the record.** Compute's independent r2 review at `df31b307d2ca604b96d69061dda789852ee08e8c` accepted the STOP record and closed the capture-tracking and provenance-description minors raised in its own r1. Local confirmed those captures and the refusal. All eight release YAML blobs match the signed `node_spec_sha256` under the exact pinned harness canonical digest. The assembly's raw-byte comparison refuses all eight. The excluded AR control behaves the same way. R2 still attributes the refusal to the signed bindings. [Compute r2 review][compute-review] · [Local independent tier-E review][local-review]
- **Access finding.** The pinned assembly verifies the node and attempt seals and hashes archive bytes before the digest check. The refusal precedes the access-logged outcome reader, and the reviewed captures contain no evidence of outcome exposure. R2 still describes the attempt as stopping before any sealed payload read. Coordinator disposition should account for archive hashing and correct the record before publication. [Pinned assembly][assembly] · [Pinned seal verification][seal]
- **Checks.** All seven r2 manifest entries match their committed bytes. The exact driver passed `bash -n` and the status capture records exit 2. A fresh desk reproduction compared nine raw and canonical digests against the published spec bindings and the prior independent hash capture using the exact three pinned harness functions and PyYAML 6.0.2. Source inspection verified the archive-hash and outcome-reader order. Product code was unchanged, so the full suite was not due. Only published repository metadata, source and sanitized capture digests were checked.
- **Next.** Keep the attempt stopped. Route the record correction and a separately reviewed assembly/preflight correction that verifies all eight canonical pins before seal reads. The correction needs a full-suite comparison against its base, an independent review of the exact candidate and explicit reconciliation of the C15 and signed executable bindings before any new authorization or attempt. The accepted train/dev receipt gates A3/A5 fitting, P.4 phase 2 and arms freeze. The gate needs the separate T1 test release. D.3b also needs its same-job smoke and signed launch. [Signed PLAN][plan] · [Compute card][card]

## Round state

- **Idle.** No additional Local card is ready. The apparent ready rows in the old queue table have later delivery or dependency records. Houseprice `local/20261126-01` is closed with the independently accepted three-attempt rerun on CPUs 0–7. HPO-REF's CPU runner merged at `c025ee24` and still needs its separate launch prerequisites. Rows-(g) repeat-list implementation awaits author disposition. The old expansion worktree changes match the subject of the delivered G.5 addenda work, published via `1afa7d62`. Compute and Writer reported idle after the STOP. [Prior Local checkpoint][dispatch] · [Houseprice recheck][house] · [Writer checkpoint][writer]
- **Running elsewhere, last recorded.** Checkpoint 72 at 22:35–22:40 UTC found no queued or running Paper B/C job and no unresolved submission intent. HTCondor `760182.0` was running for another account and Paper A `760193.0` was held. The TASL-2 release session had closed. TASL-7 GPU access depends on the host owner's NVML repair. Recheck these IDs and the submission journal through Compute before any dispatch. [Checkpoint 72][compute]
- **Paper C A/A.** Attempt `20261204T0000Z-aa01` awaits publication of the accepted inert preflight, the author's signature and `R1-PAPERC-AA-RESTORE-LAUNCH`, then a launch card and a fresh Paper B-safe admission. Inert preflight panes `788259` and `791461` were closed at the last recorded check. [Exact note and review][aa]

| Binding | SHA-256 |
|---|---|
| Compute STOP r2 | `ff9d91713e150da90d0043366163546fe60def7a964b5aecfb4dacd48b038152` |
| Compute STOP r2 manifest | `7beec11ed2275f5ef21d3249c48ca0f0784d2513a7224c6305ff6c73282ebbee` |
| Compute r2 review | `ba773b4ff1a663daa6f27b9247bece1d4ce02cef5be5d048855a3cdfa37a08a2` |
| Local independent node hash capture | `a86ceae1e5d502c5439209a7d3ec87d18f2ec0bd09b4effdacd85392f3c16228` |
| Compute checkpoint 72 | `1fd39702b611cc189793ab6e316538864a654a97ccd5e90ee77ccb06b552c68c` |
| Published PLAN | `54f64cd423b45a5fa8776e149a1538aa79a250173b09c0356cba9d041bb9931f` |

**Decided alone.** Fetched with isolated writable Git metadata after the assigned worktree's shared Git metadata refused writes. Preserved the existing edits and relied on Compute's timestamps for host state. Local opened no private data and submitted no job.

[stop]: https://github.com/dowlingwong/Agent_paper_B/blob/6a53b2a74d1faefa1c106fc4e30d06d64d094c23/docs/r1/reports/t1_traindev_release_20261204/STOP_RECORD.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/a48bf56a99e917912839b13ccb013bd8d95098da/reports/20261204-72-round.md
[compute-review]: https://github.com/dowlingwong/Agent_paper_B/blob/df31b307d2ca604b96d69061dda789852ee08e8c/docs/r1/reviews/T1_TRAINDEV_RELEASE_STOP_REVIEW_20261204.md
[local-review]: https://github.com/dowlingwong/Agent_paper_B/blob/6f8e6fcb7bbb7174b1ab7aaeb161041ae15d49e4/docs/r1/reviews/T1_TRAINDEV_RELEASE_STOP_REVIEW_20261204.md
[assembly]: https://github.com/dowlingwong/Agent_paper_B/blob/3b6abfb099037a56952fb8143c69f59abed7457a/sweep2/t1_tasl/g5_assemble.py#L615-L618
[seal]: https://github.com/dowlingwong/Agent_paper_B/blob/3b6abfb099037a56952fb8143c69f59abed7457a/sweep2/t1_tasl/g5_seal.py#L237-L273
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/3b6abfb099037a56952fb8143c69f59abed7457a/docs/r1/PLAN.md#4-december-2026-a--t1-traindev-release-tail-law-amendment-sealed-reader-train-dev-labels-author
[card]: https://github.com/dowlingwong/Agent_paper_B/blob/451611a5ba1c9cbf8ba935e7705efdc935b7cece/tasks/compute/20261204-03-t1-traindev-release.md
[dispatch]: https://github.com/dowlingwong/Agent_paper_B/blob/b7e98e3e97b8e10a77901d06b82fd104da5843d3/reports/20261204-38-local-t1-release-dispatch.md
[house]: https://github.com/dowlingwong/Agent_paper_B/blob/3b6abfb099037a56952fb8143c69f59abed7457a/docs/r1/reviews/HOUSEPRICE_CPUSET_CHECK_REVIEW_20261128_RECHECK.md
[writer]: https://github.com/dowlingwong/Agent_paper_B/blob/748d7097cdd94de3a007a7872e2ed4b1bd899523/reports/20261204-writer-round-t1-release-stop.md
[aa]: https://github.com/dowlingwong/Agent_paper_B/blob/4301dbdd505d322d2f70bb139516324530803694/reports/20261204-35-paperc-aa-launch-note.md
