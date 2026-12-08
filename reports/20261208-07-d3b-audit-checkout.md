# local/20261208-07 — D.3b terminal audit checkout ready for independent review

for: coordinator

- **Task and base.** `local/20261208-07`, published main `36a0f22d9a47f0f84bd707288dd1b41ca124aaec`, queue `25ec5572c5ecd5f96760c33d69ecf67c01cbf5f3`.
- **Branch and tip.** `local-20261208-07-d3b-audit-checkout` @ `052aa576a3ae9c1a1eb998234eacf38978d0ad80`. Operator instructions are at `docs/r1/runbooks/D3B_TERMINAL_AUDIT_20261208.md`.
- **Result.** A separate `r1.c3.d3.d3b_audit` entry gates projection, terminal audit, G7 and the one frozen analysis on published launch and audit authority. It checks all 14 original chunk seals and the reviewed admission digest, checks D.3a start hashes before auditing, reuses the G6 deepthought lane and audit seed law, and requires exact reproduction of the frozen D.3a family. It reports the requested usage and mechanism counts alongside the final-gain contrasts and intervals, with both skip categories and separate Kev GPU and service-time columns.
- **Tests.** 86 focused tests passed, including the synthetic 14-chunk and 252-campaign G6 → G7 → analysis path. The frozen analysis, its tests and rev 7 are byte-identical to base. The full suites had zero new failure or error IDs and five more passing tests. The command-line probe against the published unsigned note refused before creating output.
- **Review.** Pending. The coordinator routed independent tier-E review of this exact tip. Under the published author signature, the coordinator can publish the audit checkout and the `R1-D3B-TERMINAL-AUDIT` row with the exact audit commit and review digest after acceptance. Execution requires completed production, reviewed admission and a fresh deepthought check.

## Matched full suites

Ran `python -m pytest -q -p no:cacheprovider -rfE --continue-on-collection-errors r1/tests` serially with separate
fresh temporary directories, Anaconda Python 3.11.5, pytest 7.4.0, LightGBM off the path and the clean harness
`9bb416805175149eb87b71f28d77530572aa4bce`. The interpreter lacks optional torch. Both runs continued past
the same collection errors.

| Tree | Passed | Failed | Errors | Skipped |
| --- | ---: | ---: | ---: | ---: |
| `36a0f22d` base | 4,980 | 162 | 27 | 176 |
| `052aa576` tip | 4,985 | 162 | 27 | 176 |

The sorted failure and error IDs match exactly (189 IDs, SHA-256
`fbc2c44ca23b244f86f6443cdd182cb879806ead396a73582f85a1ec8a7da56f`).
The task merges cleanly with published main `0623a71242e922d70bb46e4cb5ca4732a91c4f00` to tree
`e0a87ef3957bb51a4d9351aeb9a04f8af1ad5339`. Its `r1/` bytes match the tested tip.

## Pinned inputs and follow-up hashes

| Binding | SHA-256 |
| --- | --- |
| Frozen rev 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Frozen analysis | `e10118d32203b77e35399c72ddd63f442dd3fb137b2f6f72830ffd69576c42bb` |
| Frozen analysis tests | `704b599d17fa7241e75324f4a179cf09aae5ec280fcdda4f39dc7746c43f5229` |
| D.3a G7 outcome | `85c282728706fcab9450b517b56dc0faff077001d3a3507080253cef7fe656b0` |
| D.3a frozen analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |

The audit review and its digest, the signed D.3b note digest, and the reviewed production admission and audit-output seals bind the later execution. The signed note SHA-256 on main is `3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4`. No live job or sealed outcome was accessed to prepare this branch.

**Decided alone.** Reused the published D.3a G6 runner and deepthought lease. The transfer projects the sealed G1 summary/events needed for G7 alongside the snapshot and keep inputs. The results report uses counts aggregated over 126 campaigns per arm and intervals from the frozen paired contrasts.

## Round close after the D.3b signature

The queue is `ca78783d64001ee0e28fa4979db5c96f92040caf` and published main is
`a37bce5fd14da8fe4d7d3a13ceb853a3fe4acf5e`. Local is idle after reconciling the task cards and worker reports.
A clean merge preview on that main produces tree `66757e1aea96a7276bde65189d38c3caf10d9a7f`.
The preview passes `git diff --check` and its `r1/` bytes match the tested tip. The suite counts and failure
ID hash above were checked against the saved runs. This round changed only this report.

- **D.3b production.** `local/20261208-06` is closed. Independent note recheck
  `64978755d4203bd4c533d8d17eab701fa0161129` accepted the package. The author signature and
  `R1-D3B-LAUNCH` were published at `32ab2707e72246fc93a572c2fa6cd60645d4a249`.
  Compute is preparing `d3b-prod-20261208-a` on Ada under `compute/20261208-01`, with 14 sequential chunks
  covering 252 campaigns at code `ee80538c2ce5d21ee5118b7f9a5a3c0a1a9d14d3`. Compute report 116
  (`ec6bae2a53504e8cba6a050eb3f4892ca6a28440`) predates the signed dispatch.
  The local Compute journal had 278 entries and no production submission ID at this check. Check the
  journal and Compute's next host report for the submission ID and first chunk.
- **D.3b audit.** `local/20261208-07` remains pending on the coordinator's independent review and
  publication of `R1-D3B-TERMINAL-AUDIT`. After production finishes, check the reviewed 14-chunk admission,
  then the deepthought audit, G7 assembly and the one frozen analysis.
- **Other recorded jobs.** The official smoke `d3b-smoke-eng-20261208c` completed 9/9 on Ada card 2,
  PID `3821536`. Report 116 last observed deepthought and TASL-2/7 idle for Paper B. Paper A HTCondor
  `760193.0` was held. `gemma-context-retry2-20261208c` remains stopped with three completed pairs and
  its next-attempt decision follows the D.3b result.
- **A4 and the offline gate.** The [A4 drafts](20261208-03-a4-staged-drafts.md) at `3d5822c6` await
  coordinator review and executable dispatch. The gate awaits the A4 supplementary freeze or recorded
  omission, the release tooling and post-freeze units 3–5, a signed test/evaluation release and proof
  prerequisites. HPO-REF and D.3c await their own launch prerequisites.
- **Writer.** `writer/20261208-01` was published at `a37bce5fd` as a review. Both author PRs stay open
  with changes requested. The T1 delivery `writer/20261206-02` awaits tier-D review.
- **Houseprice.** `local/20261126-01` is closed. The accepted fix, matched suites and exact
  `for: compute` command are in [the prior handoff](20261126-01-cpuset-fix.md).
  The three-attempt run `tasl2-cpuset-mlgym_houseprice-20261128` has a published PASS at `065f25c5`.

**Decided alone.** Fetched into isolated writable Git metadata after the assigned worktree's shared
`FETCH_HEAD` refused writes. Preserved the parked G.5 edits. Local made zero submissions and opened no
sealed outcomes.
