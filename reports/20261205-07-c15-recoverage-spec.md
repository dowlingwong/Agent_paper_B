# `local/20261205-02` C15 synthetic re-coverage spec

**Task base** `96c50f3c9c7cb9d86c29ae891c9cf46fdc7818d7` on published `main`. **Delivery** `local-20261205-02-c15-recoverage-spec` @ `0f03693d69075758f30cedef814e85f4953a3cce`. **Reviewed companion commit** `0ab623f36ad80586429875f8c0cbd5869e3a8e82`. [Task][card] · [Deliverable][deliverable] · [Tier-E review][review]

1. Prepared the synthetic C15 re-coverage for `compute/20261205-01`, using canonical node-spec digests derived independently from generated YAML and actual `git show` against a private fixture repository.
2. The two raw-digest controls cover `mlab_cifar10` and Titanic separately. Both must STOP before any seal or run-root open, access log or assembly output. The positive cases retain the eight-node primary build, sibling routing, both tail laws, partition checks and registered release-integrity replay.
3. The authority check accepts the existing signed T1 train/dev row alongside the exact new author row and refuses a T1 test row. The original C15 spec and accepted metadata-lane coverage remain the published provenance for roster checks. [Original coverage][old-review]
4. Independent tier-E review `ACCEPTED` of `0ab623f36ad80586429875f8c0cbd5869e3a8e82`. The review and developer validation were scoped to generated fixtures. The official re-coverage execution remains pending.
5. The coordinator publishes the reviewed T1 fix and binds its published executable base and seven-path manifest. The same author confirmation covers both changed pins and the revised C15 spec and companion commit. Once the author row is published, Compute runs the synthetic lane and obtains an independent coverage review before the exact release-package review and a fresh TASL-2 release attempt. [T1 fix task][fix-card]

## Checks

| Check | Result |
| --- | --- |
| Full `r1/tests` suite | Base and branch tip each had **5,076 passed, 211 failed, 164 skipped, 3 errors, 3 warnings and 71 subtests passed**. All 214 failure/error IDs matched, with zero new or resolved IDs. `python -m pytest -q -p no:cacheprovider -rfE r1/tests` ran sequentially under Python 3.12.8 with LightGBM absent and a fresh `TMPDIR` for each run. |
| Exact SPEC procedure | PASS in a private local publication simulation. Both raw-digest cases raised their expected STOP with zero seal opens, access logs and outputs. Both positive cases passed integrity and released 544 synthetic train plus 272 synthetic dev labels, while withholding all 816 test-assigned source labels. Both test paths refused. The same command passed against both Compute correction candidates using private local refs and simulated author rows. Each ten-entry result manifest verified. For round 2, all 14 named synthetic artifact bytes matched their hashes. The independent reviewer also reproduced the four cases against round 1. |
| Authority cases | Published train/dev row plus matching, simulated author confirmation accepted. Missing or duplicate confirmation, missing train/dev, present T1 test, wrong SPEC digest, companion tip, fix base and manifest all refused. |
| Original package and source | Original C15 package byte-identical to `fa155bef77802204772a9bb3f8831d93eba9a6eb`; `git diff --check` passes. The assigned checkout's 16 outstanding paths match published `1afa7d62` byte for byte. |

## SHA-256 bindings

| File or manifest | SHA-256 |
| --- | --- |
| `SPEC.md` | `a2eb62cb23753e44a7c341b2e8d02ab22550de805c9211cec2034813a768cacf` |
| `authority.py` | `d8f9e50f557e43fc66b4810b7802279ffc6664c5eadc25751f9bdbad6e9dc37c` |
| `synthetic.py` | `1e4bbde156a3d9e53ee3820f9f34b8e6fa3125f243f12852c932ff43964a2bf7` |
| Committed review | `71f882b8b40556c75931314f03ddc2ee12e4712436e54b5fe8677d1a8e0945e9` |
| Round 1 simulation `result.sha256` | `b21dfca82817559b765fb2118da63e2e2e6171a2e9930b90525ad8f3e136c0bf` |
| Round 1 simulation candidate-code manifest | `636359788e34f538ef1b996aaca8a9a0227a24950f1d1e8c5e5f8704544be36a` |
| Round 2 simulation `result.sha256` | `7178ecaae8ba7f94b55505f052a05e1750a7f27ca8c2cd08787252f649cf25ca` |
| Round 2 candidate-code manifest, provisional | `ba44d7875adacc69ece1b02eb21d4a9115ad6fa8cfa0dc685209f3561193c344` |
| Sorted base and branch failure/error IDs (each) | `e58ffb921a284730cb47c170b8873047d9964616db480ca162a7c01a82154855` |
| Original C15 SPEC, under the existing author row | `b18c552b9b239ecacc7614440e01fc4f63848d247b40699ef93ba05d593f81fe` |

**Decided alone.** Used real Git commits for generated node YAML, placed the two raw-digest controls in separate worlds, and represented the pending fix and manifest pins as author-row values so publication can bind the exact reviewed spec bytes. The local simulations used Compute's round-1 and round-2 assembly candidates with private refs and simulated author rows. Their hashes attest developer checks only. The production fix base and manifest are pending publication of the accepted Compute correction. Local submitted zero jobs and performed zero protected payload reads.

## Round close

- **Local idle.** This was the first ready card. Queue `1a240497b4adb409dfa8f13b42f9f2a4c6fb4b83` and Compute reports `d07fe44cc8f3413c73bff85a2bc485c873c1d2bf` were fetched after delivery. `No subsequent ready Local card or pending direct handoff appeared. The next T1 desk stages await the release receipt. HPO-REF and D.3c remain behind their own stage launch conditions.`
- **T1 release blocked.** `Compute round 2 `c538edc4d76852a930abfed9549ee3b00edc61a3` (executable `a481d13c239b778ece63e638fc24a8195c9aaca2`) awaits independent delta re-review and the coordinator’s full suite. The signed package matches its original SHA-256 `13badbba84d2bdc3bde000d7095b57f04dc1488dca73fcedce4691aad8de3e96`. [Round 2 report][fix-r2]`. The earlier session `t1-traindev-release-20261204-3b6abfb0` exited 2 with no receipt. The next round checks the Compute fix review, comparison and publication, the joint author confirmation, synthetic coverage and the exact release package. A3/A5, P.4 phase 2 and arms freeze await the receipt. D.3b also needs same-job smoke and its signed launch; the offline gate still awaits its own release and proof prerequisites. [Release STOP][stop]
- **Paper C A/A running at last observation.** `On deepthought2, attempt `20261204T0000Z-aa01`, tmux `aa-restore-20261204T0000Z-aa01-c`, runner PID `3515121`. Compute saw continuation output and no STOP, DEFER or FIDELITY_STOP. Branch `compute-20261205-02-paperc-aa-launch` at `5417ef2bcd857b83250b0222ef1e02a9dfadbe8c` now verifies 25/25 launch captures. Independent launch-record review and the sealed result remain pending. Compute owns the next job check. [Compute round][aa-round]`
- **Houseprice closed.** `local/20261126-01` and correction `local/20261127-27` were published and their exact handoff consumed. Rerun `tasl2-cpuset-mlgym_houseprice-20261128` passed the independently reviewed three-attempt, CPUs 0–7, bit-identity and 9.486 s criteria. [Rerun review][house]
- **Other recorded jobs and host dependencies.** At the latest cited batch check job `760193.0` was held for Paper A and `760182.0` was a foreign running job. TASL-7 NVML mismatch and Ada root disk pressure remain with host owners. Check the next Compute report for changes. [Batch snapshot][jobs]

[card]: https://github.com/dowlingwong/Agent_paper_B/blob/303b30a0f/tasks/local/20261205-02-c15-recoverage-spec.md
[deliverable]: https://github.com/dowlingwong/Agent_paper_B/tree/0f03693d69075758f30cedef814e85f4953a3cce/docs/r1/proposals/g5_p11_c15_recoverage_20261205
[review]: https://github.com/dowlingwong/Agent_paper_B/blob/0f03693d69075758f30cedef814e85f4953a3cce/docs/r1/reviews/G5_P11_C15_RECOVERAGE_SPEC_REVIEW_20261205.md
[old-review]: https://github.com/dowlingwong/Agent_paper_B/blob/09574f9e3205d7a8982626407ca78c50e6b51817/docs/r1/reviews/G5_P11_C15_REHEARSAL_COVERAGE_REVIEW_20261204.md
[fix-card]: https://github.com/dowlingwong/Agent_paper_B/blob/303b30a0f/tasks/compute/20261205-01-t1-node-spec-fix.md
[stop]: https://github.com/dowlingwong/Agent_paper_B/blob/60ddcbfc/docs/r1/reports/t1_traindev_release_20261204/STOP_RECORD.md
[house]: https://github.com/dowlingwong/Agent_paper_B/blob/96c50f3c9c7cb9d86c29ae891c9cf46fdc7818d7/docs/r1/reviews/HOUSEPRICE_CPUSET_CHECK_REVIEW_20261128_RECHECK.md
[jobs]: https://github.com/dowlingwong/Agent_paper_B/blob/a297ab9100e07503af53ac959098b04e47b11c40/reports/20261205-29-round.md
[fix-r2]: https://github.com/dowlingwong/Agent_paper_B/blob/469bdf5a1c80ccb3fa694523259d0016f1bca728/reports/20261205-32-t1-node-spec-fix-round2.md
[aa-round]: https://github.com/dowlingwong/Agent_paper_B/blob/d07fe44cc8f3413c73bff85a2bc485c873c1d2bf/reports/20261205-34-round.md
