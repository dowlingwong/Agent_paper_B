# Local round close at Compute checkpoint 31

- **Task and base.** Local is idle after `local/20261203-05`. Published base `cdeb0bcb271a9d7dc1e1ae1a5da087219eccb12e`; queue `51628a060c9444e54ce050495acb1ef92c1d80d8`; previous Local report tip `92baa2238fe7a7e3ecc13d0c56f8574ca9f04599`; Compute report tip `069f2aa91dc1e39f3d5d0e5c9087560758e30c01`. The current cards, author decisions and prior reports leave no ready Local task. [Queue][queue] · [PLAN][plan]
- **Latest delivery.** `local-20261203-05-p11-c15-rehearsal-spec` tip `495cd7ad57e08af03a559fe5726ccb7d165dfcfe` is published. Independent tier E **ACCEPTED** at `fa155bef77802204772a9bb3f8831d93eba9a6eb`. The published package matches the accepted bytes. Spec SHA-256 `b18c552b9b239ecacc7614440e01fc4f63848d247b40699ef93ba05d593f81fe`. Full `r1/tests` at task base `247a59b7` and task tip each recorded 5,159 passed, 138 failed, 6 errors, 151 skipped and 71 subtests passed. The same 144 failure/error IDs appeared on both. This read-only round had no new deliverable requiring a suite or review. [Delivery, tests and hashes](20261203-25-p11-c15-rehearsal-spec.md)
- **Houseprice closed.** `local/20261126-01` and correction `local/20261127-27` are published. Correction branch `mac-houseprice-cpuset-count-20261127` at `b5626bf4aa5486395714e30186263ad6cd896af5` was independently **ACCEPTED**. Full-suite comparison gained three passes with the same 123 failure/error IDs. Compute used the exact handoff. Run `tasl2-cpuset-mlgym_houseprice-20261128` passed on CPUs 0–7 with three distinct sealed attempts, each bit-identical to the declared reference and within 9.486 s. Verdict SHA-256 `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61`. [Compute handoff](20261127-27-houseprice-two-attempts.md) · [PASS record][cpuset]
- **Jobs.** Compute checkpoint 31 reports no active Paper B/C compute job or Paper B HTCondor request. The idle D.3a audit watcher on deepthought (PID `2462496`) waits for its `GO` file. E2 `20261201T1430Z-a03` (journal key `e2-a03-runner-20261203`) completed and sealed. Forest Cover run `c3_t1_labels_20261128_addendum_4`, `campaigns-wave1/attempt-1` (runner PID `2027032`), sealed at its timing STOP. The journal has 163 entries, zero dangling intents, zero submissions without a remote ID and zero duplicate submission keys. HTCondor `760193` is held for Paper A and `760182` is another user's running job. Three unclaimed GPU-advertising slots had `Start=false`. [Compute checkpoint][compute] · [Previous job records](20261203-30-local-round-d833db77.md)
- **Decided alone.** Fetched through an isolated Git checkout inside the assigned worktree because the shared `FETCH_HEAD` was read-only. Byte-compared the 16 pre-existing research edits to published `1afa7d62` and left them in place. Used Compute's recorded observations for host state. No job was submitted or protected payload opened.

## Pending work

| Item | Owner and next action |
| --- | --- |
| P11 C15 synthetic rehearsal | Author confirms scope. Coordinator publishes `R1-G5-P11-C15-REHEARSAL` with the exact spec hash and accepted tip and issues the Compute card. Compute runs the published fixture lane and gets an independent execution review. |
| P11 C15 real metadata rehearsal | Forest Cover's A/B/C disposition fixes the final roster. Compute records independently reviewed metadata-only coverage before C15 first use. |
| `local/20261130-10` T1 train/dev release | After the final roster and accepted C15 coverage, Local binds the frozen tails amendment and obtains review of the exact package, including the sealed reader's evaluation-seed validation boundary. Author signs `R1-T1-LABELS-UNSEAL`; Compute runs the release and delivers the receipt. |
| P.4 phase 2, A3/A5, D.3b | Train/dev receipt gates A3/A5 and P.4 phase 2. D.3b depends on frozen arms and its same-job smoke. D.3c and HPO-REF have their own launch prerequisites. HPO-REF runner delivery `local/20261127-15` is already published at `2a690ae5`. |
| `local/20261126-07` rows-(g) repeat list | Inventory delivered. The repeat-list implementation awaits author disposition. |
| `local/20261203-04` Paper C A/A restore | Preparation STOP published at `456ecbc3`. Resume exact adapter and note preparation after the author decides the reference scope. [Accepted preparation STOP](20261203-24-paperc-aa-restore-preparation-stop.md) |

Next Local round checks the published author rows, the ordered cards and fresh Compute metadata before staging anything. [Author queue][author]

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/51628a060c9444e54ce050495acb1ef92c1d80d8/STATE.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/cdeb0bcb271a9d7dc1e1ae1a5da087219eccb12e/docs/r1/PLAN.md#10-open-decisions
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/51628a060c9444e54ce050495acb1ef92c1d80d8/AUTHOR.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/069f2aa91dc1e39f3d5d0e5c9087560758e30c01/reports/20261203-31-round.md
[cpuset]: https://github.com/dowlingwong/Agent_paper_B/blob/cdeb0bcb271a9d7dc1e1ae1a5da087219eccb12e/docs/r1/reports/g5_cpuset_20261128/G5_TASL2_CPUSET_CHECK_20261128.md
