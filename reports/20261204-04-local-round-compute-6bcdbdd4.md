# Local round close at Compute checkpoint 35

- **Task and base.** Idle after `local/20261203-05`. Published base `cdeb0bcb271a9d7dc1e1ae1a5da087219eccb12e`, coordinator queue `51628a060c9444e54ce050495acb1ef92c1d80d8`, previous Local tip `4f5ba3d71464ed4db3979d5ff3c7ec83ecab96cb`, and Compute checkpoint `6bcdbdd4dcdd4740fdb8c04aad98f56a38e32d9d`. The refreshed queue and worker reports contain no runnable Local card or inbound handoff. [Queue][queue] · [PLAN][plan]
- **Latest delivered task.** `local-20261203-05-p11-c15-rehearsal-spec` @ `495cd7ad57e08af03a559fe5726ccb7d165dfcfe` is published. Independent tier E **ACCEPTED** at `fa155bef77802204772a9bb3f8831d93eba9a6eb`. The recorded full-suite comparison against `247a59b7` returned 5,159 passed, 138 failed, 6 errors, 151 skipped and 71 subtests passed on each commit. All 144 failure/error IDs matched. This round checked ancestry, package bytes and §10 authorization rows. Tests and independent review for this status-only report are not applicable. [Delivery and tests](20261203-25-p11-c15-rehearsal-spec.md)
- **Houseprice closed.** `local/20261126-01` merged at `47df6f55`. The follow-up `local/20261127-27`, `mac-houseprice-cpuset-count-20261127` @ `b5626bf4aa5486395714e30186263ad6cd896af5`, independently **ACCEPTED**, merged at `1f1b5d41`. Full suite gained three passes with the same 123 failure/error IDs. Compute used the exact handoff command. Run `tasl2-cpuset-mlgym_houseprice-20261128` **PASS**, with three distinct sealed attempts on CPUs 0–7, bit-identical to the declared reference and within 9.486 s per run. [Exact handoff](20261127-27-houseprice-two-attempts.md) · [PASS record][cpuset]
- **Jobs.** Compute checkpoint 35 reports zero active Paper B/C compute jobs and zero Paper B HTCondor requests. Idle D.3a audit watcher PID `2462496` on deepthought awaits `/work/dwong/d3a_audit_20261130/GO`. E2 `20261201T1430Z-a03` (journal key `e2-a03-runner-20261203`) completed and sealed. Forest Cover `c3_t1_labels_20261128_addendum_4`, `campaigns-wave1/attempt-1` (runner PID `2027032`), is sealed at its timing STOP. The Compute journal has 163 entries, zero dangling intents, zero submissions without a remote ID and zero duplicate submission keys. TASL-7 timed out, with its last idle observation in checkpoint 32. HTCondor `760193` is held for Paper A and `760182` is another user's running job. [Compute checkpoint][compute]
- **Decided alone.** Fetched with isolated writable Git metadata after the assigned worktree's shared `FETCH_HEAD` was read-only. Byte-compared the 16 existing worktree changes with published `1afa7d62` and preserved them. Used Compute's recorded observations for host state. No job was submitted or protected payload opened.

## Pending work

| Item | Owner and next action |
| --- | --- |
| P11 C15 synthetic rehearsal | Author confirms scope. Coordinator publishes `R1-G5-P11-C15-REHEARSAL` with the exact spec hash and accepted tip and issues the Compute card. Compute runs the published synthetic lane and gets an independent execution review. |
| Forest Cover and C15 real metadata rehearsal | Forest Cover's A/B/C author decision fixes the roster. Compute records reviewed, label-free coverage before first C15 use. |
| `local/20261130-10` T1 train/dev release | After the final roster and accepted C15 coverage, Local binds the frozen tails amendment and obtains review of the exact package, including the sealed reader's evaluation-seed validation boundary. Author signs `R1-T1-LABELS-UNSEAL`. Compute runs the release and delivers the receipt. |
| P.4 phase 2, A3/A5, D.3b | Train/dev receipt gates A3/A5 and P.4 phase 2. D.3b depends on frozen arms, environment attestation and same-job smoke. D.3c and HPO-REF have their own launch prerequisites. |
| `local/20261126-07` rows-(g) repeat list | Inventory delivered. The repeat-list implementation awaits author disposition. |
| `local/20261203-04` Paper C A/A restore | Preparation STOP published at `456ecbc3`. Exact adapter and note preparation await the author's reference-scope decision. [Accepted preparation STOP](20261203-24-paperc-aa-restore-preparation-stop.md) |

Next Local round should fetch the ordered cards and worker reports, check the three author decisions and refresh Compute metadata for watcher `2462496` and TASL-7. [Author queue][author]

## SHA-256 bindings

| File | SHA-256 |
| --- | --- |
| Published PLAN | `fc295214a8b0622e1b082478f277c1c3846d828000aec75a9e3a3f22a818ef4b` |
| C15 `SPEC.md` | `b18c552b9b239ecacc7614440e01fc4f63848d247b40699ef93ba05d593f81fe` |
| C15 `synthetic.py` | `7788438268cc984dbd56c796e61ee49c4d1a980db4053eb6bc68eaf97b6c9881` |
| C15 `roster.py` | `19476b89ee5e8bd286a516163aa167865b343ffb951cea16ff23ccaf779c0e24` |
| C15 `METADATA_SHA256SUMS` | `68bbbfdd5a6d886aabd9bd68064d397567d13fce37474693eeb784486787bf0e` |
| C15 independent tier-E review | `bac8ab833e105c65f141e7d9bb173d2e081387d302ee6388cfa7c5715a38cd3c` |
| Houseprice published verdict | `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61` |
| Houseprice published derived spec | `323434a3d597f4a2900816ffff1d32cadbc7f3b6848b4c2bfad00da22334652d` |

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/51628a060c9444e54ce050495acb1ef92c1d80d8/STATE.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/cdeb0bcb271a9d7dc1e1ae1a5da087219eccb12e/docs/r1/PLAN.md#10-open-decisions
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/51628a060c9444e54ce050495acb1ef92c1d80d8/AUTHOR.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/6bcdbdd4dcdd4740fdb8c04aad98f56a38e32d9d/reports/20261204-35-round.md
[cpuset]: https://github.com/dowlingwong/Agent_paper_B/blob/cdeb0bcb271a9d7dc1e1ae1a5da087219eccb12e/docs/r1/reports/g5_cpuset_20261128/G5_TASL2_CPUSET_CHECK_20261128.md
