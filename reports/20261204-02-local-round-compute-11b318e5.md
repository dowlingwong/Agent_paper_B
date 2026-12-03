# Local round close at Compute checkpoint 32

- **Task and base.** Local is idle after `local/20261203-05`. Published base `cdeb0bcb271a9d7dc1e1ae1a5da087219eccb12e`, queue `51628a060c9444e54ce050495acb1ef92c1d80d8`, previous Local report `8c560c0acd7d5bb6e931850d52c97b6475ce5537`, and Compute checkpoint `11b318e5f32503c421a2d7f74cc71acecff05a0b`. The ordered cards and published decisions leave no runnable Local task. [Queue][queue] · [PLAN][plan]
- **Latest delivery.** The coordinator published `local-20261203-05-p11-c15-rehearsal-spec` tip `495cd7ad57e08af03a559fe5726ccb7d165dfcfe`. Independent tier E **ACCEPTED** at `fa155bef77802204772a9bb3f8831d93eba9a6eb`. Full `r1/tests` on task base `247a59b7` and task tip each had 5,159 passed, 138 failed, 6 errors, 151 skipped and 71 subtests passed. The same 144 failure/error IDs appeared on both. This round verified ancestry, package bytes and hashes, and the absence of the C15 and T1 release rows. The round produced no new evidence unit. [Delivery and tests](20261203-25-p11-c15-rehearsal-spec.md)
- **Houseprice closed.** `local/20261126-01` merged at `47df6f55`. Correction `local/20261127-27`, branch `mac-houseprice-cpuset-count-20261127` tip `b5626bf4aa5486395714e30186263ad6cd896af5`, was independently **ACCEPTED** and merged at `1f1b5d41`. Its full suite gained three passes with the same 123 failure/error IDs. Compute used the recorded `for: compute` handoff. Run `tasl2-cpuset-mlgym_houseprice-20261128` passed the signed CPUs 0–7 check with three distinct sealed attempts, all bit-identical to the declared reference and within 9.486 s. The published verdict SHA-256 is `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61`. [Compute handoff](20261127-27-houseprice-two-attempts.md) · [PASS record][cpuset]
- **Jobs.** Compute checkpoint 32 recorded zero active Paper B/C compute jobs and zero Paper B HTCondor requests. Idle D.3a audit watcher `2462496` on deepthought awaits its `GO` file. E2 `20261201T1430Z-a03` (journal key `e2-a03-runner-20261203`) is complete and sealed. Forest Cover run `c3_t1_labels_20261128_addendum_4`, `campaigns-wave1/attempt-1` (runner PID `2027032`), is sealed at its timing STOP. The journal has 163 entries, zero dangling intents, zero submissions without a remote ID and zero duplicate submission keys. HTCondor `760193` is held for Paper A and `760182` is another user's running job. [Compute checkpoint][compute] · [Recorded job IDs](20261203-25-p11-c15-rehearsal-spec.md)
- **Decided alone.** Fetched through writable isolated Git metadata inside the assigned worktree because the shared `FETCH_HEAD` was read-only. Byte-compared the 16 pre-existing research edits to `1afa7d62`, which already contains them, and left them in place. Used Compute's recorded observations for host state. No job was submitted or protected payload opened.

## Rechecked C15 bindings

| File | SHA-256 |
| --- | --- |
| `SPEC.md` | `b18c552b9b239ecacc7614440e01fc4f63848d247b40699ef93ba05d593f81fe` |
| `synthetic.py` | `7788438268cc984dbd56c796e61ee49c4d1a980db4053eb6bc68eaf97b6c9881` |
| `roster.py` | `19476b89ee5e8bd286a516163aa167865b343ffb951cea16ff23ccaf779c0e24` |
| `METADATA_SHA256SUMS` | `68bbbfdd5a6d886aabd9bd68064d397567d13fce37474693eeb784486787bf0e` |
| Independent tier-E review | `bac8ab833e105c65f141e7d9bb173d2e081387d302ee6388cfa7c5715a38cd3c` |

## Pending work

| Item | Owner and next action |
| --- | --- |
| P11 C15 synthetic rehearsal | Author confirms scope. Coordinator publishes `R1-G5-P11-C15-REHEARSAL` with the exact spec hash and accepted tip and issues the Compute card. Compute runs the published fixture lane and gets an independent execution review. |
| Forest Cover and C15 real metadata rehearsal | Forest Cover's A/B/C author decision fixes the final roster. Compute records independently reviewed, label-free coverage before first C15 use. |
| `local/20261130-10` T1 train/dev release | After the final roster and accepted C15 coverage, Local binds the frozen tails amendment and obtains review of the exact package, including the sealed reader's evaluation-seed validation boundary. Author signs `R1-T1-LABELS-UNSEAL`. Compute runs the release and delivers the receipt. |
| P.4 phase 2, A3/A5, D.3b | Train/dev receipt gates A3/A5 and P.4 phase 2. D.3b depends on frozen arms and its same-job smoke. D.3c and HPO-REF have their own launch prerequisites. The HPO-REF runner from `local/20261127-15` is already published at `2a690ae5`. |
| `local/20261126-07` rows-(g) repeat list | Inventory delivered. The repeat-list implementation awaits author disposition. |
| `local/20261203-04` Paper C A/A restore | Preparation STOP published at `456ecbc3`. Exact adapter and note preparation await the author's reference-scope decision. [Accepted preparation STOP](20261203-24-paperc-aa-restore-preparation-stop.md) |

Next Local round checks for published author rows, the updated ordered cards, and fresh Compute metadata before staging anything. [Author queue][author]

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/51628a060c9444e54ce050495acb1ef92c1d80d8/STATE.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/cdeb0bcb271a9d7dc1e1ae1a5da087219eccb12e/docs/r1/PLAN.md#10-open-decisions
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/51628a060c9444e54ce050495acb1ef92c1d80d8/AUTHOR.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/11b318e5f32503c421a2d7f74cc71acecff05a0b/reports/20261204-32-round.md
[cpuset]: https://github.com/dowlingwong/Agent_paper_B/blob/cdeb0bcb271a9d7dc1e1ae1a5da087219eccb12e/docs/r1/reports/g5_cpuset_20261128/G5_TASL2_CPUSET_CHECK_20261128.md
