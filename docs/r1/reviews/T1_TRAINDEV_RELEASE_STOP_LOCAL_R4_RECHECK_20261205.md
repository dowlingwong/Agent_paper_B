# Local tier-E recheck of the T1 train/dev release STOP r4

**Verdict: ACCEPTED for the sanitized STOP record.** Task `compute/20261204-03`. Published base `3b6abfb099037a56952fb8143c69f59abed7457a`. Reviewed Compute branch `compute-20261204-03-t1-release` at `f159e739d02822f1802a5ed2c05b5978dc35f44c`. Both findings in Local's original **CHANGES REQUIRED** review are resolved. Compute's independent r4 delta review also accepted the record at `5fae8c1ecb6f3779b4e7adb7c01bd8c8bcc93f9f`. [R4 record][stop] · [Original Local review][prior] · [Compute independent recheck][review]

1. **Digest comparison.** The signed `node_spec_sha256` values use the pinned Track G canonical digest. Independent reproduction using the committed YAML bytes, each family's exact canonical function and PyYAML 6.0.4 matched the signed values for all eight release nodes and the excluded AR control. The raw SHA-256 differed in all nine cases. Both published capture tables agree with the reproduction. The release driver stopped at the first sorted node, `mlab_cifar10`. The remaining eight comparisons are desk checks, including the excluded control. [Assembly source][metric] · [Canonical capture][capture]
2. **Access boundary.** The pinned call order verifies the run seal, then the first node's seal and attempt seals, then checks the node digest. Seal verification hashes the regular files in each verified directory, including archives. The assembly also hashes the selected campaign archive directly and loads attempt metadata. The refusal precedes the access-logged outcome reader. The unchanged access log and absent release output are Compute's host observations. The coordinator owns disposition of the archive hashing under the signed reader scope. [Assembly order][order] · [Seal source][seal] · [Compute checkpoint][checkpoint]
3. **Record and authority checks.** All nine r4 manifest entries matched their committed blobs. The exact driver passed `bash -n` and the tracked status records exit 2. `git diff --check` passed against published base and the r3-to-r4 delta contains only the record and its manifest. The three signed decision-cell digests, frozen tails amendment and C15 manifest with seven executable pins matched the published base. This recheck used repository source, metadata and digest checks. No full-suite run was needed for the record-only delta. [Signed PLAN][plan] · [Record manifest][manifest]

The recorded session `tmux:t1-traindev-release-20261204-3b6abfb0` is closed and the release receipt is absent. Route a separate assembly and preflight correction that verifies all eight production canonical pins before seal reads. Require valid and altered-digest tests plus a before-open check, a full-suite comparison against its base, and an independent review of the exact candidate. Reconcile the changed executable and C15 pins with the signed release boundary, obtain new authorization and use a fresh attempt directory. [Compute card][card]

| Binding | SHA-256 |
|---|---|
| r4 STOP record | `2155c68890a615542076359a7b47365db066229bb6764e2de7501b2362fe95f4` |
| r4 manifest | `aa965de9358d670ad80871244095f303f7f900210cc6473bc455d9ca7e8c7a27` |
| Compute canonical capture | `c1c3f3b5c0e7e87357c85542247315488be4338394e2e8678cdc4a2895a6f63b` |
| Original Local hash capture | `a86ceae1e5d502c5439209a7d3ec87d18f2ec0bd09b4effdacd85392f3c16228` |
| Compute independent r4 review | `7a8a50d44291ada6f43e502f66cdd88fc928f5dd28d4cae53d8c616319cf8bf8` |
| C15 candidate-code manifest | `8f36c16d19cc6ab59f1b31c5e2c3911577dc5adddae6baec706c8a20341849f6` |
| Published PLAN | `54f64cd423b45a5fa8776e149a1538aa79a250173b09c0356cba9d041bb9931f` |

[stop]: https://github.com/dowlingwong/Agent_paper_B/blob/f159e739d02822f1802a5ed2c05b5978dc35f44c/docs/r1/reports/t1_traindev_release_20261204/STOP_RECORD.md
[prior]: https://github.com/dowlingwong/Agent_paper_B/blob/6f8e6fcb7bbb7174b1ab7aaeb161041ae15d49e4/docs/r1/reviews/T1_TRAINDEV_RELEASE_STOP_REVIEW_20261204.md
[review]: https://github.com/dowlingwong/Agent_paper_B/blob/5fae8c1ecb6f3779b4e7adb7c01bd8c8bcc93f9f/docs/r1/reviews/T1_TRAINDEV_RELEASE_STOP_REVIEW_20261204.md
[metric]: https://github.com/dowlingwong/Agent_paper_B/blob/3b6abfb099037a56952fb8143c69f59abed7457a/sweep2/t1_tasl/g5_assemble.py#L162
[capture]: https://github.com/dowlingwong/Agent_paper_B/blob/f159e739d02822f1802a5ed2c05b5978dc35f44c/docs/r1/reports/t1_traindev_release_20261204/node_spec_canonical.tsv
[order]: https://github.com/dowlingwong/Agent_paper_B/blob/3b6abfb099037a56952fb8143c69f59abed7457a/sweep2/t1_tasl/g5_assemble.py#L611
[seal]: https://github.com/dowlingwong/Agent_paper_B/blob/3b6abfb099037a56952fb8143c69f59abed7457a/sweep2/t1_tasl/g5_seal.py#L237
[checkpoint]: https://github.com/dowlingwong/Agent_paper_B/blob/3be68c0d90b104bdd16248753356785fc0ec963d/reports/20261204-73-round.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/3b6abfb099037a56952fb8143c69f59abed7457a/docs/r1/PLAN.md#L1861
[manifest]: https://github.com/dowlingwong/Agent_paper_B/blob/f159e739d02822f1802a5ed2c05b5978dc35f44c/docs/r1/reports/t1_traindev_release_20261204/MANIFEST.sha256
[card]: https://github.com/dowlingwong/Agent_paper_B/blob/451611a5ba1c9cbf8ba935e7705efdc935b7cece/tasks/compute/20261204-03-t1-traindev-release.md
