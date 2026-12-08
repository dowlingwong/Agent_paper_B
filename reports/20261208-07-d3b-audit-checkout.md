# local/20261208-07 — D.3b terminal audit checkout ready for independent review

for: coordinator

- **Task and base.** `local/20261208-07`, published main `36a0f22d9a47f0f84bd707288dd1b41ca124aaec`, queue `25ec5572c5ecd5f96760c33d69ecf67c01cbf5f3`.
- **Branch and tip.** `local-20261208-07-d3b-audit-checkout` @ `052aa576a3ae9c1a1eb998234eacf38978d0ad80`. Operator instructions are at `docs/r1/runbooks/D3B_TERMINAL_AUDIT_20261208.md`.
- **Result.** A separate `r1.c3.d3.d3b_audit` entry gates projection, terminal audit, G7 and the one frozen analysis on published launch and audit authority. It checks all 14 original chunk seals and the reviewed admission digest, checks D.3a start hashes before auditing, reuses the G6 deepthought lane and audit seed law, and requires exact reproduction of the frozen D.3a family. It reports the requested usage and mechanism counts alongside the final-gain contrasts and intervals, with both skip categories and separate Kev GPU and service-time columns.
- **Tests.** 86 focused tests passed, including the synthetic 14-chunk and 252-campaign G6 → G7 → analysis path. The frozen analysis, its tests and rev 7 are byte-identical to base. The full suites had zero new failure or error IDs and five more passing tests. The command-line probe against the published unsigned note refused before creating output.
- **Review.** Pending. Route independent tier-E review of this exact tip. After matched suites and acceptance, publish the audit checkout and `R1-D3B-TERMINAL-AUDIT` row naming the exact audit commit and review digest under the author's chosen authority. Campaign launch awaits the signed note. Audit starts after successful production completion, reviewed admission and a fresh deepthought check.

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

The audit review and its digest, the signed D.3b note digest, and the reviewed production admission and audit-output seals bind the later execution. No live job or sealed outcome was accessed to prepare this branch.

**Decided alone.** Reused the published D.3a G6 runner and deepthought lease. The transfer projects the sealed G1 summary/events needed for G7 alongside the snapshot and keep inputs. The results report uses counts aggregated over 126 campaigns per arm and intervals from the frozen paired contrasts.


## Round close

Final queue check found `coord/coordinator` at `d118c3d9c1cb919119b56cf5ceb0f5a26d26c15e`. Local has no
runnable card. The next Local round checks the audit review and executable dispatch for the A4 supplementary
freeze. The offline gate still needs that freeze or recorded omission, remaining release and post-freeze units,
the signed test/evaluation release and proof prerequisites.

- **D.3b.** `local/20261208-06` is closed and the accepted unsigned package is published. The coordinator
  sent the launch decision to the author. After the signed note and exact PLAN row are published, Compute
  rechecks the journal, reservation and occupancy for proposed run `d3b-prod-20261208-a`. The audit separately
  awaits review and its PLAN row.
- **Compute.** Report 115 (`1adafe1e2b549a326e74d3b8e9138bf738970bcc`) records zero active Paper B jobs.
  Ada cards 6–7 were idle and cards 0–5 had other users' processes. Deepthought and TASL-2/7 were idle for
  Paper B. Attempt `d3b-smoke-eng-20261208c` completed 9/9 on Ada card 2, PID `3821536`.
  Gemma `gemma-context-retry2-20261208c` remains stopped with three completed pairs pending a decision after
  D.3b results. Paper A HTCondor `760193.0` remains held. Local made zero submissions.
- **Writer.** The T1 delivery `writer/20261206-02` awaits tier-D review. Writer delivered
  `writer/20261208-01` at report tip `0f284ec3f`. Both author PRs await revisions or coordinator
  routing, and Writer has no other runnable card.
- **Houseprice.** `local/20261126-01` is closed. The accepted fix, matched suites and exact
  `for: compute` command are in [the prior handoff](20261126-01-cpuset-fix.md).
  The three-attempt run `tasl2-cpuset-mlgym_houseprice-20261128` has a published PASS at `065f25c5`.
