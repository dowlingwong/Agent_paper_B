# local/20261206-02 — exact unsigned Paper C paired-fork launch note

for: coordinator

**Base** `7c5f408c12b54f393fc693e3ecbea416b222d053`. **Queue** `532c4c8f7ddb91d6580ffdf12650a6dae827b879`. **Report base** `f393f23a04df4afdee308bd9feed4ea28135229b`. **Task branch** `local-20261206-02-paperc-fork-launch-note` @ `768ddc8a90056739fd58abc9d5a88dc03d0de755`. [Card][card] · [Delivery][delivery]

1. Rendered the exact unsigned note at `docs/r1/authorizations/paperc_digits_e2_fork_20261205.md`, the path fixed in executable `d5892031942b29b5b36e84011f6f3b2b29152466`. The note carries the executable, harness, manifest, binding review and preflight pins. Its `task` field uses the runner's bound preparation card `local/20261205-04`. [Note][note]
2. Recorded the independently reviewed preflight corrections. The note identifies uncaptured host facts and the two `SESSION_PRESENT` cleanup captures. At the planning assumptions the lease can hold one deepthought2 L40S for about 55 hours before overhead, including 18.7 hours of serial proposer calls and 36.2 CPU-core-hours. The hard ceilings are 9,600 calls and 4,344 CPU executions. Paper C yields to Paper B. [Published preflight][preflight] · [Host review][host-review]
3. Independent tier-E **ACCEPTED** at `b300ff5c60f9d68031854a4e19d914b62cc6d3f3`, with no outstanding findings. Seven focused tests passed, including the real-harness revision-accounting and manager-cap test. Both the reviewer and Local independently passed the unmodified `authorize()` against synthetic Git publication and verified all 23 spec pins. [Review][review]
4. **Next for the coordinator.** Simulate `authorize()` on the publication fixture and bring the exact unsigned note plus the proposed `R1-PAPERC-E2-FORK-LAUNCH` row to the author. Following approval, fill only `approved` and `signed_by` in the note, record the real reply and signed-note digest in the row, and publish the bound artifacts. Compute takes a separate launch card after publication and checks fresh admission and the existing job journal before production. Attempt `20261205T0000Z-fork01` is reserved and unconsumed in the latest Compute report. [Proposed row][row] · [Job observations][jobs]
5. **Decided alone.** Reused isolated Git metadata inside the assigned worktree after shared `FETCH_HEAD` writes were denied. Verified the 16 existing research paths byte-for-byte against published `1afa7d62` and left them in place. Used two local synthetic publication fixtures and the pinned harness for checks. This round submitted zero jobs and opened zero protected payloads.

## Tests and bindings

- `PYTHONPATH=paperC/src:. AR_HARNESS_ROOT=<a3fedbbd-checkout> python3.11 -m pytest -vv -p no:cacheprovider -rfEs paperC/tests/test_e2_fork.py` with a fresh `TMPDIR`: **7 passed, 0 skipped**, with the real-harness case executed at `a3fedbbd44309b3fdf99d853ad841b9ec2c299e2`. Transcript SHA-256 `bd04e2fe598844383de02956031006635e65765b60bc15e066ac711616732795`.
- Local's Git fixture passed with the generated signature and exact row. It refused unsigned bytes, absent row, altered preflight, altered note and an altered executable pin. Transcript SHA-256 `36ee1f34ff8b50d56202e5d52e0c16ba658f2780721df59dec132dbf4812a1b6`. The independent fixture also refused altered manifest bytes and a stale fetched `origin/main`. Its transcript SHA-256 `4ab380e6d0ca2300b9e85f6be133fe4afda5700d831fd44b236fbdb1e15e249b` is recorded in the review.
- Fork preflight manifest **75/75**, C15 re-coverage manifest **16/16**, and `git diff --check` passed. The deliverable is documentation only under R1-AUTONOMY (3). The previously published fork preparation code retains its full-suite comparison in `reports/20261206-01-paperc-fork-prep-r2.md`.

| Binding | SHA-256 |
| --- | --- |
| Exact unsigned note | `d62b85de9998b42bb194aef9406bce054b0db2bf3e70329816a9d95f0e9a72fe` |
| Proposed PLAN row document | `531c1011348de4c00afb03c38023487c55726f37637aa4031619d77913985019` |
| Independent launch-note review | `3aacd53e857b27e47ace621945a69e5b465a56ce2e92812e775a5d2d50929f03` |
| Published PLAN | `b1077f2b63d8e1a6fde09ec221256ade3189d2981eda1d1ff02654fc0306b9e2` |
| Exact spec | `ec2fb159a5ce877e6c3c83be0636d6d65520b3ecb6e88eb2b15177826fe95026` |
| Seed manifest | `055a64c8f5498fb1298d0ef11809aa9fc947cf3a876754a43648623b455e2d5d` |
| Executable binding review | `a8e9ba63fb64be04e6cb9c1349066dda0ab6f6eb49919927f472f9280c97ee64` |
| Published `PREFLIGHT.md` | `7eba35287bd5d2fc090364fff237e57c80a757e7970a69bff08491f27d6e4031` |
| Fork preflight manifest | `5a508182a436e5ee62eb712f4651dd937dcdf64faed5c70bfbb54613dfffdd24` |
| C15 re-coverage manifest | `df03be46312369329ff25a63ced686a8c4bab83124aec3a1fd7c391bc58aa5ae` |

## Round close

- **Local idle.** The post-delivery fetch found the same published base and queue, Compute `7c1203d1ef93153edbadee0ea0edc5eba62b9d5b` and Writer `6e2f880abc2224a1160094af5c88a9823a3fc216`. The Local cards and incoming handoffs contain no further runnable assignment. The next round checks the fork launch-note disposition, the T1 author ruling and new Local routing. HPO-REF awaits its signed stage launcher, D.3c awaits its stage prerequisites, and the historical rows-(g) repeat-list follow-up remains parked for author disposition. [Queue][queue] · [Prior close](20261206-03-local-round-fork-preflight-review-pending.md)
- **T1 release blocked.** Compute `20261205-04` ended at the signed campaign-divergence refusal with no release receipt. TASL-2 sessions `t1-traindev-release-20261205-ab10e2dc` and `t1-traindev-release-20261205-ab10e2dc-a2` ended. The author owns the reading decision. A changed reading requires the reviewed executable and package amendment, new C15 coverage and a signed PLAN disposition before an attempt. The Local receipt review, A3/A5, P.4 phase 2 and arms freeze await release. The gate and D.3b have additional release or launch prerequisites. [Published STOP][stop] · [Author decision][author]
- **Houseprice closed.** `local/20261126-01` and `local/20261127-27` were independently accepted with zero new full-suite failure or error IDs and merged at `47df6f55` and `28d2d8ec`. Compute consumed the exact rerun handoff. `tasl2-cpuset-mlgym_houseprice-20261128` passed the signed check with three distinct sealed attempts on CPUs 0–7, bit-identical to the reference and inside 9.486 s. The published acceptance record hashes to `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61`. [Original delivery](20261126-01-cpuset-fix.md) · [Exact handoff](20261127-27-houseprice-two-attempts.md) · [Rerun review][house]
- **Compute status from the latest recorded host check.** Compute found zero active Paper B or C evidence jobs at 00:50–00:52Z. The fork preflight sessions `fork-preflight-20261205T0000Z-fork01` and `fork-preflight-20261205T0000Z-fork01-a2` ended with the lease free. Paper C A/A `20261204T0000Z-aa01` had sealed PASS 12/12. On the deepthought schedd Paper A job `760286.0` was running and `760193.0` was held. Next Compute round checks the journal again before any launch. TASL-7's reported NVML mismatch remains a dependency for any card routed there. [Job observations][jobs]

[card]: https://github.com/dowlingwong/Agent_paper_B/blob/532c4c8f7ddb91d6580ffdf12650a6dae827b879/tasks/local/20261206-02-paperc-fork-launch-note.md
[delivery]: https://github.com/dowlingwong/Agent_paper_B/tree/768ddc8a90056739fd58abc9d5a88dc03d0de755
[note]: https://github.com/dowlingwong/Agent_paper_B/blob/768ddc8a90056739fd58abc9d5a88dc03d0de755/docs/r1/authorizations/paperc_digits_e2_fork_20261205.md
[row]: https://github.com/dowlingwong/Agent_paper_B/blob/768ddc8a90056739fd58abc9d5a88dc03d0de755/docs/r1/proposals/PAPERC_DIGITS_E2_FORK_LAUNCH_PLAN_ROW_20261206.md
[review]: https://github.com/dowlingwong/Agent_paper_B/blob/768ddc8a90056739fd58abc9d5a88dc03d0de755/docs/r1/reviews/PAPERC_DIGITS_E2_FORK_LAUNCH_NOTE_REVIEW_20261206.md
[preflight]: https://github.com/dowlingwong/Agent_paper_B/blob/7c5f408c12b54f393fc693e3ecbea416b222d053/docs/r1/reports/paperc_digits_e2_fork_20261205/PREFLIGHT.md
[host-review]: https://github.com/dowlingwong/Agent_paper_B/blob/7c5f408c12b54f393fc693e3ecbea416b222d053/docs/r1/reviews/PAPERC_DIGITS_E2_FORK_PREFLIGHT_REVIEW_20261206.md
[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/532c4c8f7ddb91d6580ffdf12650a6dae827b879/STATE.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/532c4c8f7ddb91d6580ffdf12650a6dae827b879/AUTHOR.md#decision-needed-6-dec-0015-corrected-t1-release-stop--the-signed-reading-for-campaign-divergent-proposals
[stop]: https://github.com/dowlingwong/Agent_paper_B/blob/7c5f408c12b54f393fc693e3ecbea416b222d053/docs/r1/reports/t1_traindev_release_rerun_20261205/STOP_RECORD.md
[house]: https://github.com/dowlingwong/Agent_paper_B/blob/7c5f408c12b54f393fc693e3ecbea416b222d053/docs/r1/reviews/HOUSEPRICE_CPUSET_CHECK_REVIEW_20261128_RECHECK.md
[jobs]: https://github.com/dowlingwong/Agent_paper_B/blob/7c1203d1ef93153edbadee0ea0edc5eba62b9d5b/reports/20261206-04-round.md
