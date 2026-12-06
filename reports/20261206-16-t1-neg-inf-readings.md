# Local delivery `local/20261206-03` — T1 campaign-divergent reading, round 2

The published task base is `8bc3669aba31fb49133d0a1e05359238e3b014c2`. The round-two card is on coordinator tip `33063069c8eb1ba753444df7d9433fc6548be5d8`. The start action was to implement the signed route in a separate branch, check T1 consumers and test with generated inputs.

for: coordinator

1. The updated branch `local-20261206-03-t1-neg-inf-readings` carries both the round-two candidate `7adb9b4b0a4178486dbe833ee7b817ee0d94aa54` and its committed review. The Local-side independent tier-E verdict is **ACCEPTED at `7adb9b4b`**. Use that exact tip for both `FIX_BASE` and the accepted companion commit if the coordinator's recheck accepts it. The pushed branch tip is `16edac3650b379562ada02844f5d89e08bbe1a4f`. [Delivery branch][branch] · [Round-two review][review]
2. The coordinator's review of `07f901bf` was **NOT ACCEPTED** for a test-isolation issue. The shared G.5 fixtures now use an isolated Git root even when scratch sits inside a checkout, and a regression exercises a conflicting signed parent ref. The draft and exact S8 cell now both state the wire encoding. The C15 refusal records archive opens and asserts fixture confinement. [Coordinator review][coord-review] · [Round-two card][card]
3. The wire encoding preserves audited labels and decision semantics. The table stores Δ̂ = −∞ as the JSON string `"-Infinity"` and missing numeric features as `null`. The P.4 consumer decodes after the byte-pin checks. The signed `sft_data.py` remains byte-identical to its frozen tail-law pin. The consumer audit explains how G.5 callers decode its wire rows. [Package][package]
4. The five affected test files have the same six pre-existing failures on base and both round-two candidate checkouts. Passing counts are 115 on base and 128 on the candidate before and after the simulated signature. The full round-two run against the private signed ref passed 5,106 tests versus 5,093 on base. The 213 failure IDs and six error IDs are identical. Both runs had 151 skips.
5. The coordinator routes its requested delta review and verifies the merge tree before sending the two updated author cells as one signature batch. Compute then runs the formally authorised C15 lane with independent coverage review, followed by the exact production package review and a fresh TASL-2 card. The 5 December attempt is consumed. [Signed route][plan] · [Previous STOP][stop]

## Required bindings

| Artifact | SHA-256 |
| --- | --- |
| Published PLAN at task base | `a8479f245dc00a887f23d0da171c5fb2baa623b95965b5c614b431ffe5cfa212` |
| C15 spec | `ecdbd94d6df69acbf9a165df432de48e3e0dbf9da62669140e867db0aabbd203` |
| Release-package delta | `ab349a49695aea7deaee82a60882676635a0a75a7b102b2bf011ffb02a755031` |
| Candidate-code manifest | `9566935e9292775039216b9c9a22e98be446ee42402123342d3096f173bd5a34` |
| Unsigned amendment draft | `19f2da7ddb4b87f0c15826e2c256f12ece6cae41415af6e35508fb2e24994bdb` |
| Amendment after two substitutions, reproduced privately for review | `6c7c215694fa2a40a9571b99862ac1ee4e8634e9c8663118d623b83f3ad0ebd8` |
| Original signed release package | `13badbba84d2bdc3bde000d7095b57f04dc1488dca73fcedce4691aad8de3e96` |
| Original G.5 spec | `7dcc581573f84044495006865ff3e6966dab3b0e49ad53afff873b7e41dfaa4e` |
| Original G.5 launch note | `4000c1dbe0ff4930dde80ef1c5e822dc37be5b8dc9692a8784560b40203b4f59` |
| Round-two C15 engineering result JSON | `3fd433431a1ba2419967af7b55f00c238052e0dcd1578cdb75cd34cf49df7831` |
| Full-suite baseline log | `e7d39f589aacdc5a7da2feb38e518ec37c2542e0c5d98fe58fe28a447d8747c4` |
| Full-suite round-two signed simulation log | `557716f12100959f98ef5e95a57e0f6396d081d0a3916c3f559d4ef1063e4f65` |
| Full-suite comparison JSON | `cb816197b26d13429e437dda50a77827480a355f3d6aee77087e233869ec9826` |
| Independent round-two review | `e52c9a5f207a3cc984a1c7369f1fa30f1960852c60aaa72c03a376ac5c5435aa` |

## Verification detail

Local first ran the full `r1/tests` suite against `8bc3669a` with Python 3.12.8, LightGBM off the path, fresh scratch and harness `897d83c8efa364ec2fdd37288241cc42e01d7274`. Base had 5,093 passed, 213 failures, 6 errors and 151 skips. The first tip run added two failure IDs. The new synthetic test set the BSD tar option after replacing the fixture environment, and I advanced the checkout HEAD while the T0 D8 guard was reading it. Both passed on targeted reruns. The corrected detached round-one delta `a880484b` had 5,103 passed with the same 213 failure IDs, 6 error IDs and 151 skips as base. The final full comparison used the same command and environment against round-two candidate `7adb9b4b` plus the exact simulated published authority. The isolated simulated HEAD was `1038238bf1c79c347fc0d4427e978097504024b3`. The two failure/error ID sets are identical. No failure or error ID was added or removed. Both detached trees were stable during that final comparison.

The five affected files are `test_t1_g5_seal`, `test_t1_d7_diff_b`, `test_trackp_t1_prompt`, `test_trackp_p4_phase2` and `test_t1_features`. The round-two plain and signed-reference runs have identical failure IDs to the base run. Each candidate run passed 128 cases, 13 more than base, with one shared skip. The simulated publication used the exact draft substitutions and exact S8 and C15 cells, and the unmodified `authority.py` passed. The signed and unsigned runs used the same Python and harness with BSD tar AppleDouble disabled. Round-two targeted log SHA-256 values are `11908287b4d5e835059e2221ffaa4a292052fbdc87f3524bbd2cff2182a63c07` (plain) and `6103dcf5111dada38c23a0fcd73ef1a3852f814dc8a5b7f4aff5d383c393db57` (signed). The round-two reviewer independently passed 16 tests against a private signed ref and recorded 70 in-fixture archive opens and zero outputs in the generated refuse control. The round-two C15 engineering matrix passed both prior positives and both raw-digest controls, which stopped before any seal opens. The new `refuse` control made 70 in-fixture archive opens and produced zero outputs. The `neg_inf` positive retained 96 divergent primary rows and 12 descriptive sibling rows with corresponding audit labels. Integrity and train/dev release passed with zero evaluation rows. Formal C15 coverage still requires the author's published confirmation and its own independent review.

**Decided alone.** Used isolated Git metadata inside the assigned worktree because the shared worktree's `FETCH_HEAD` was write-protected. The 16 pre-existing working edits match published binding `1afa7d62` and were left in place. Local submitted zero jobs and opened zero protected data paths.

## Queue and jobs

- The Houseprice CPU-set queue is closed. `local/20261126-01` and `local/20261127-27` were reviewed and merged, and Compute executed their exact handoff. Run `tasl2-cpuset-mlgym_houseprice-20261128` passed the three distinct attempts on CPUs 0–7 and the independent evidence recheck. [Prior queue and acceptance][houseprice]
- The T1 release waits on the new signature, accepted C15 coverage and exact package review. Sessions `t1-traindev-release-20261205-ab10e2dc` and `t1-traindev-release-20261205-ab10e2dc-a2` ended without a receipt. A3/A5, P.4 phase 2, the arms freeze and D.3b remain downstream. The offline gate has its own test-release step. HPO-REF waits for its signed stage launcher. D.3c waits for the T1 release, frozen arms and its own authorization. [Queue][queue] · [Previous STOP][stop]
- Compute launched `20261205T0000Z-fork01` on deepthought2 under `compute/20261206-02`. The launch record gives tmux and journal key `fork-launch-20261205T0000Z-fork01`, driver PID `1152005`, and the first reference charges at 09:20:27 UTC. The latest Compute report saw it alive in the reference phase at 09:56:20 UTC with 19 open reference roots and no STOP. Check the same attempt's progress or seal next round. The preceding patrol listed only held Paper A HTCondor job `760193.0` and no other active Paper B/C jobs. TASL-7 NVML remains with the host owner. [Compute launch record][launch] · [Compute progress][compute-progress]
- During this round, the coordinator advanced published main to `40746789af3fca75c04d1fd35b48326c4e13a460` with the manuscript pointer only. Writer's T1 deviations disclosure is published through that pointer. Queue `82815fbbd32f1f0b0830e7d2299dc6cb1aed8f0c` records receipt of round two, the coordinator's recheck and merge comparison, and no new Local card. Local is idle after the final verification. The historical rows-(g) repeat-list follow-up remains parked for author disposition. [Queue][queue] · [Writer delivery][writer]

[branch]: https://github.com/dowlingwong/Agent_paper_B/tree/local-20261206-03-t1-neg-inf-readings
[review]: https://github.com/dowlingwong/Agent_paper_B/blob/16edac3650b379562ada02844f5d89e08bbe1a4f/docs/r1/reviews/T1_G5_READINGS_AMENDMENT_ROUND2_REVIEW_20261206.md
[coord-review]: https://github.com/dowlingwong/Agent_paper_B/blob/52a152715cbbdb3d7be02fb08adbc494356ca0c9/docs/r1/reviews/T1_G5_READINGS_AMENDMENT_INDEPENDENT_REVIEW_20261206.md
[package]: https://github.com/dowlingwong/Agent_paper_B/tree/7adb9b4b0a4178486dbe833ee7b817ee0d94aa54/docs/r1/proposals/g5_p11_c15_neg_inf_20261206
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/8bc3669aba31fb49133d0a1e05359238e3b014c2/docs/r1/PLAN.md#10-open-decisions
[card]: https://github.com/dowlingwong/Agent_paper_B/blob/33063069c8eb1ba753444df7d9433fc6548be5d8/tasks/local/20261206-03-t1-neg-inf-readings-amendment.md
[stop]: https://github.com/dowlingwong/Agent_paper_B/blob/8bc3669aba31fb49133d0a1e05359238e3b014c2/docs/r1/reports/t1_traindev_release_rerun_20261205/STOP_RECORD.md
[houseprice]: https://github.com/dowlingwong/Agent_paper_B/blob/bedf7e5b38d4f3b42e9d7e36e6af66308ab5fddd/reports/20261206-15-local-round-queue-close.md
[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/82815fbbd32f1f0b0830e7d2299dc6cb1aed8f0c/STATE.md
[compute-progress]: https://github.com/dowlingwong/Agent_paper_B/blob/cd84c0545537579fad49d59670156427dd0eea85/reports/20261206-20-fork-progress.md
[launch]: https://github.com/dowlingwong/Agent_paper_B/blob/39d42e5ef5cd8e654acc6868ac632a6993a0b84e/docs/r1/reports/paperc_digits_e2_fork_20261206/LAUNCH.md
[writer]: https://github.com/dowlingwong/Agent_paper_B/blob/4c019fe43cd317f3fe0536909d40319b9a59578d/reports/20261206-t1-divergent-reading.md
