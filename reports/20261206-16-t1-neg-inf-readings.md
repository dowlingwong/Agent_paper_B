# Local delivery `local/20261206-03` — T1 campaign-divergent reading

The published base is `8bc3669aba31fb49133d0a1e05359238e3b014c2`, the queue is `85cf6e30287a280e95026e0eb27155c99afa2890`, and the report parent is `bedf7e5b38d4f3b42e9d7e36e6af66308ab5fddd`. The start action was to implement the signed route in a separate branch, check the T1 table consumers and test on generated fixtures.

for: coordinator

1. Implemented the separate S8 readings amendment, exact published authority check and shared assembly and integrity binding. The amended table encodes negative infinity as a JSON string and numeric missing features as null. T1 consumers recover the numerical values. A divergent proposal retains its audit-label row. [Delivery branch][branch]
2. Branch `local-20261206-03-t1-neg-inf-readings` tip `7154778e691385f20ab659b126a43d999ccfea01` includes both committed reviews. Executable and package review is tier-E **ACCEPTED** at `7276496e7946a1b79e761a229dd89d68d7e49021`. The test-only delta is independently **ACCEPTED** at `a880484b4caece5df6b02a46b87b1bdd51a2f2dc`. Use that delta tip for `FIX_BASE` and the accepted companion pin to include the final test bytes. [Review][review] · [Delta review][delta]
3. The proposal includes a new synthetic C15 spec and candidate manifest, an exact unsigned S8 amendment and a release-package delta. The existing G.5 spec, launch and addendum notes, original T1 package, release code and tail-law-pinned SFT module verify byte-identically against base. [Package][package]
4. The reviewer passed 13 focused tests, all nine code-manifest checks and seven private published-authority cases. Local exercised only engineering checks and generated fixtures. The first full comparison found two additional failures. Both pass after the test fix and isolated checkout rerun. The full detached-tip rerun is in progress.
5. The coordinator can verify the exact merge tree and route one author signature for the S8 amendment and the new pins. Compute then runs the formally authorised C15 lane and obtains an independent coverage review. The exact production package review precedes the fresh TASL-2 card. The 5 December attempt is consumed. [Signed route][plan] · [Previous STOP][stop]

## Required bindings

| Artifact | SHA-256 |
| --- | --- |
| Published PLAN at base | `a8479f245dc00a887f23d0da171c5fb2baa623b95965b5c614b431ffe5cfa212` |
| C15 spec | `c53fa503ccc31b0251d2ec8d925bc43bd10a1d4728e75a3683868ef7ff814c33` |
| Release-package delta | `6b469217d9c6d217ee31b298a020e2365bbb39325dbf72e1304f6c06a2a98ef8` |
| Candidate-code manifest | `fd3fe82c5e85e88a96e067f9b8b2be8d6277b527831539c083d8c6714a503243` |
| Unsigned amendment draft | `68836e4a1c2b536cf7f326851e77a9b568e315628dabeff60c20a6132d2204a2` |
| Amendment after two substitutions, reproduced privately for review | `74bd96b53372457859eeb59ccb8299165cfea353a9a9851902ad406e43c40e36` |
| Original signed release package | `13badbba84d2bdc3bde000d7095b57f04dc1488dca73fcedce4691aad8de3e96` |
| Original G.5 spec | `7dcc581573f84044495006865ff3e6966dab3b0e49ad53afff873b7e41dfaa4e` |
| Original G.5 note | `4000c1dbe0ff4930dde80ef1c5e822dc37be5b8dc9692a8784560b40203b4f59` |
| Local C15 engineering result JSON | `a78554ff9b3714fb8cdce535d1905a18286f21f5bdf2ab76528e8929d8a08762` |
| Independent test-delta review | `42f9ef9fd4f33747887b161247146129ff56c95e6d3ce3100194f7b6d1b92bed` |
| Independent review | `230440bb09d27f841af3f4b16746dea7e4da93071621c03b715950bb89d30270` |

## Verification detail

The local C15 engineering run used the exact accepted executable `7276496e` in an isolated checkout with a private published ref and generated inputs. Both preceding raw-digest controls stopped before any seal opens, and both prior positives passed. In the new pair, unsigned `refuse` stopped with zero outputs, while the privately authorised `neg_inf` positive retained 96 divergent primary proposals and 12 in the descriptive sibling with their generated audit labels. Integrity and train/dev release passed with zero evaluation rows. This precheck used generated fixtures and private authority. The formal C15 execution and its coverage review follow author publication.

The local standard command was `python -m pytest -q -p no:cacheprovider -rfE --continue-on-collection-errors r1/tests` under Python 3.12.8 with LightGBM off the path, fresh scratch and harness `897d83c8efa364ec2fdd37288241cc42e01d7274`. Base had 5,093 passed, 213 failed, 6 errors and 151 skipped. The first tip run had 5,101 passed, 215 failed, 6 errors and 151 skipped. The additions were the amended-readings synthetic test's BSD tar environment ordering and `test_trackp_sft_test_eval.py::test_data_bindings`, whose D8 guard correctly stopped because I advanced the checkout HEAD during the suite. I corrected the synthetic setup and started the final full-suite comparison in a detached checkout. Both failure IDs and the other nine new-case variants pass in the same-environment focused rerun (11 passed). The independent reviewer also passed 13 focused tests on the delta.

**Decided alone.** Used isolated Git metadata inside the assigned worktree because the shared worktree's `FETCH_HEAD` was write-protected. The 16 pre-existing working edits match published binding `1afa7d62` and were left in place. Used a strict JSON representation for numerical missing values and decoded it at the relevant consumer boundaries. Local submitted zero jobs and opened zero protected data paths.

## Queue and jobs

- The Houseprice CPU-set queue is closed. `local/20261126-01` and `local/20261127-27` were reviewed and merged, and Compute executed their exact handoff. Run `tasl2-cpuset-mlgym_houseprice-20261128` passed the three distinct attempts on CPUs 0–7 and the independent evidence recheck. [Prior queue and acceptance][houseprice]
- The T1 release waits on the new signature, accepted C15 coverage and exact package review. Sessions `t1-traindev-release-20261205-ab10e2dc` and `t1-traindev-release-20261205-ab10e2dc-a2` ended without a receipt. A3/A5, P.4 phase 2, the arms freeze and D.3b remain downstream. The offline gate has its own test-release step. HPO-REF waits for its signed stage launcher. D.3c waits for the T1 release, frozen arms and its own authorization. [Queue][queue] · [Previous STOP][stop]
- Compute launched `20261205T0000Z-fork01` on deepthought2 under `compute/20261206-02`. The launch record at `39d42e5ef5cd8e654acc6868ac632a6993a0b84e` gives tmux and journal key `fork-launch-20261205T0000Z-fork01`, driver PID `1152005`, and the first reference charges at 09:20:27 UTC. Check the same attempt's progress or seal next round. The preceding patrol listed only held Paper A HTCondor job `760193.0` and no other active Paper B/C jobs. TASL-7 NVML remains with the host owner. [Compute launch record][launch] · [Preceding patrol][compute]
- During this round, the coordinator advanced published main to `40746789af3fca75c04d1fd35b48326c4e13a460` with the manuscript pointer only. Writer's T1 deviations disclosure is published through that pointer. Queue `3fe4b04a4760586c497a04358a3a90ec65fcd7ff` confirms the coordinator's additional independent review and merge comparison. Local has no other runnable card. The historical rows-(g) repeat-list follow-up remains parked for author disposition. [Queue][queue] · [Writer delivery][writer]

[branch]: https://github.com/dowlingwong/Agent_paper_B/tree/local-20261206-03-t1-neg-inf-readings
[review]: https://github.com/dowlingwong/Agent_paper_B/blob/07f901bf4681ceada55fa623e32069029fceb211/docs/r1/reviews/T1_G5_READINGS_AMENDMENT_REVIEW_20261206.md
[delta]: https://github.com/dowlingwong/Agent_paper_B/blob/7154778e691385f20ab659b126a43d999ccfea01/docs/r1/reviews/T1_G5_READINGS_AMENDMENT_TEST_DELTA_REVIEW_20261206.md
[package]: https://github.com/dowlingwong/Agent_paper_B/tree/7276496e7946a1b79e761a229dd89d68d7e49021/docs/r1/proposals/g5_p11_c15_neg_inf_20261206
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/8bc3669aba31fb49133d0a1e05359238e3b014c2/docs/r1/PLAN.md#10-open-decisions
[stop]: https://github.com/dowlingwong/Agent_paper_B/blob/8bc3669aba31fb49133d0a1e05359238e3b014c2/docs/r1/reports/t1_traindev_release_rerun_20261205/STOP_RECORD.md

[houseprice]: https://github.com/dowlingwong/Agent_paper_B/blob/bedf7e5b38d4f3b42e9d7e36e6af66308ab5fddd/reports/20261206-15-local-round-queue-close.md
[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/3fe4b04a4760586c497a04358a3a90ec65fcd7ff/STATE.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/cb913576a8a6da8a53ec42ece0ae285682d08475/reports/20261206-18-round.md
[launch]: https://github.com/dowlingwong/Agent_paper_B/blob/39d42e5ef5cd8e654acc6868ac632a6993a0b84e/docs/r1/reports/paperc_digits_e2_fork_20261206/LAUNCH.md
[writer]: https://github.com/dowlingwong/Agent_paper_B/blob/4c019fe43cd317f3fe0536909d40319b9a59578d/reports/20261206-t1-divergent-reading.md
