# local/20261203-05 — G.5 P11 C15 rehearsal specification

for: coordinator

- **Base and task.** Published Paper B base `247a59b728a681a89a6d8f4361f7a922ec0b818c`. Queue `2b4475a23f4c0d940f3b89a98054386e65a33947`. [Card][card]
- **Delivered.** `local-20261203-05-p11-c15-rehearsal-spec` @ `495cd7ad57e08af03a559fe5726ccb7d165dfcfe`. The spec gives exact commands for the candidate assembly, integrity replay and release on generated fixtures, and a separate projection of the real roster with a before-open canary. It covers both Student-t nodes at ν = 5, Gaussian main nodes, Titanic's primary path, the conditional Gaussian Forest Cover sibling, all three current signed STOP exclusions, and test/evaluation refusal. [Spec][spec]
- **Review and checks.** Independent tier E **ACCEPTED** at `fa155bef77802204772a9bb3f8831d93eba9a6eb`. D8 confirmation, both Python ASTs, both Bash blocks, `git diff --check`, all 19 input hashes, 96 unchanged original T1 assignments, unchanged T0 split, 32/16/48 primary split slots, 29 main attempt verifications and the four addendum run-final records passed. Desk checks generated the nine-node synthetic fixture and resolved its fixture-only release row, and separately confirmed the allowlist canary on generated dummy files. Formal C15 execution awaits author confirmation and the published package. No research submission or real protected payload was opened. [Review][review]
- **Next.** Coordinator takes the proposed `R1-G5-P11-C15-REHEARSAL` to the author, publishes the accepted package and decision, and dispatches Compute under the confirmed scope. Compute can then run the exact fixture lane. Its real metadata lane requires the final Forest Cover disposition, or a separately reviewed projection if Forest Cover is re-based and a clean replacement seals. Compute supplies both coverage digests and an accepted execution review before the C15 first-use boundaries. Local then binds the frozen tails amendment and obtains review of the exact T1 release package before the author release row. The exact-package review must account for the candidate train/dev integrity reader validating evaluation-seed outcomes inside its sealed reader before dropping them. [Author queue][author]
- **Decided alone.** Used isolated Git metadata within the assigned worktree because the shared `FETCH_HEAD` was read-only. Byte-compared the 16 earlier expansion changes with published `1afa7d62` and left them in place. Used generated sealed-format fixtures with private Git decision refs and separately pinned published metadata so that the rehearsal has no reason to mount evidence storage.

## SHA-256 bindings

| File | SHA-256 |
| --- | --- |
| `SPEC.md` | `b18c552b9b239ecacc7614440e01fc4f63848d247b40699ef93ba05d593f81fe` |
| `synthetic.py` | `7788438268cc984dbd56c796e61ee49c4d1a980db4053eb6bc68eaf97b6c9881` |
| `roster.py` | `19476b89ee5e8bd286a516163aa167865b343ffb951cea16ff23ccaf779c0e24` |
| `METADATA_SHA256SUMS` | `68bbbfdd5a6d886aabd9bd68064d397567d13fce37474693eeb784486787bf0e` |
| Independent review | `bac8ab833e105c65f141e7d9bb173d2e081387d302ee6388cfa7c5715a38cd3c` |
| Candidate assembly | `fca6b80d4f8f2b24a57fde0f06ebe45b5534ccc78c9811d11f21f0d989cfa4f3` |
| Candidate release | `5b5f6d4f397765bfc997c3ef39ef2b56c698f5e5130acf7d413968cc0672b993` |
| Candidate integrity entry point | `d5be90a304093413a53ac7c38da173f362f8ed9b8c11de28a5454efadcd6301b` |

## Full-suite comparison

Base `247a59b7` and tip `495cd7ad` each returned **5,159 passed, 138 failed, 6 errors, 151 skipped, 71 subtests passed**. All 144 failure/error IDs matched, with **zero new failures or errors**. Sorted failure/error ID SHA-256 for both `b6331b644d460d3c041992f0bb8a94394e63fe61b686ed493b8bbc5bd62412ed`.

Ran `python -m pytest -q -p no:cacheprovider -rfE r1/tests` serially from one isolated worktree with exact detached commits, fresh `TMPDIR` for each run, Python 3.12.8, pytest 9.2.0, torch 2.15.0, NumPy 2.5.5, LightGBM off the path and clean harness `897d83c8efa364ec2fdd37288241cc42e01d7274`. The preliminary run spanned a task-checkout change and was discarded. The exact base took 732.42 s and the exact tip took 728.32 s.

## Round close

- **Local idle.** The post-delivery queue refresh found no ready independent card. Houseprice `local/20261126-01` and correction `local/20261127-27` were published and their exact `for: compute` handoff ran successfully as `tasl2-cpuset-mlgym_houseprice-20261128`. All three separate sealed attempts passed the signed CPUs 0–7 timing and determinism checks. [Houseprice handoff](20261127-27-houseprice-two-attempts.md) · [PASS][cpuset]
- **Paper B blocked.** Forest Cover `c3_t1_labels_20261128_addendum_4`, `campaigns-wave1/attempt-1`, is sealed after a timing STOP and waits on the author's A/B/C disposition. C15 awaits the author's rehearsal interpretation and then Compute coverage. `local/20261130-10` waits on the C15 receipts and final roster to complete the tails amendment and exact package. Train/dev release gates P.4 phase 2 and A3/A5. D.3b waits on arms freeze and its same-job smoke. D.3c and HPO-REF have separate launch prerequisites. Rows-(g) repeat-list implementation awaits author disposition. [Author queue][author] · [Rows-(g) report](20261127-07-rows-g.md)
- **Paper C blocked.** a03 is sealed and complete. A/A restore awaits the author's reference-scope choice. [A/A preparation STOP](20261203-24-paperc-aa-restore-preparation-stop.md)
- **Recorded jobs.** Compute round 25 recorded no active Paper B/C compute job. Forest Cover runner `2027032` and proposer `3736190` / server `3736340` refer to the closed job. E2 a03 `20261201T1430Z-a03`, journal key `e2-a03-runner-20261203`, runner `3819634` / watcher `3817855`, is sealed and its processes have exited. D.3a audit watcher `2462496` remains idle without a GO trigger. Pool `760193.0` was held for the Paper A route smoke and `760182.0` belonged to another user. Recheck the latest Compute metadata before staging anything. [Compute round 25][compute]

[card]: https://github.com/dowlingwong/Agent_paper_B/blob/2b4475a23f4c0d940f3b89a98054386e65a33947/tasks/local/20261203-05-p11-c15-rehearsal-spec.md
[spec]: https://github.com/dowlingwong/Agent_paper_B/blob/495cd7ad57e08af03a559fe5726ccb7d165dfcfe/docs/r1/proposals/g5_p11_c15_20261203/SPEC.md
[review]: https://github.com/dowlingwong/Agent_paper_B/blob/495cd7ad57e08af03a559fe5726ccb7d165dfcfe/docs/r1/reviews/G5_P11_C15_REHEARSAL_SPEC_REVIEW_20261203.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/2b4475a23f4c0d940f3b89a98054386e65a33947/AUTHOR.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/3702efc2a2fe3e5a9961d0a56cb67e4d501b7680/reports/20261203-25-round.md
[cpuset]: https://github.com/dowlingwong/Agent_paper_B/blob/247a59b728a681a89a6d8f4361f7a922ec0b818c/docs/r1/reports/g5_cpuset_20261128/G5_TASL2_CPUSET_CHECK_20261128.md
