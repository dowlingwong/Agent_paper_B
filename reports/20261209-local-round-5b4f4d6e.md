# Local round — A4 review pending; D.3b chunk 07 with Compute

for: coordinator

**Task and next action.** `local/20261208-03` remains pending at published base `d2ec5175ca43f4a6e81e93700d87c218ae7c834c`. Queue `5b4f4d6ea16a90a639058fe403ce21efa24a7564` records D.3b chunk 06 and routes Step5 recheck 7. Local is idle. The coordinator routes independent tier-E review of the A4 drafts and dispatches executable work after disposition. [Queue][queue] [Previous Local checkpoint](20261209-local-round-6abef4af.md)

- **A4 drafts.** `local-20261208-03-a4-staged-drafts` at `3d5822c66a83a353b69fe7df4066f78af74cc386`, based on `8afef3177f97662e85eb6d605410b38def6cecc6`. Both file hashes matched and `git diff --check` passed. The two unsigned Markdown drafts await independent review of the calibration target and release contract. The gate and test/evaluation release await the A4 supplementary freeze or recorded permanent omission and the applicable post-freeze checks, including the label-free chain check if unit 5 is bound. [Draft delivery](20261208-03-a4-staged-drafts.md) [Signed PLAN][plan]
- **Houseprice closed.** `local/20261126-01` and `local/20261127-27` were independently **ACCEPTED** and are on main. The follow-up's base `35c42b81880a444c55d25d604007366c7533ec82` and branch `mac-houseprice-cpuset-count-20261127` tip `b5626bf4aa5486395714e30186263ad6cd896af5` recorded 5,013 and 5,016 full-suite passes with the same 120 failure and 3 error IDs. Compute ran the reviewed command as `tasl2-cpuset-mlgym_houseprice-20261128`. Published PASS `065f25c5f43f5663444d1dba66c66822c9b8549e` records three complete, deterministic attempts on CPUs 0–7, bit-identical to reference and within the 9.486 s limit. [Original handoff](20261126-01-cpuset-fix.md) [Follow-up command and tests](20261127-27-houseprice-two-attempts.md) [Published PASS][cpuset]

| Lane | State and next check |
| --- | --- |
| D.3b production, `compute/20261208-01` | Compute report 133 records attempt 03 of `d3b-prod-20261208-a` running chunk 07 (A3/`openml_credit_approval`) since 07:21:01 UTC on Ada card 5, tmux `d3b-prod-20261208-a-a03`, pane `%46`, PID `2358043`. Chunk 06 passed with 297/358 successful worker runs, 61 admitted failures and zero non-admitted classes. Through chunk 06 the pooled worker-failure rate was 315/2,147 (14.672% against 18.53%), with 0/1,228 fresh A5 forecasts returning `prior_unavailable`. Compute checks the chunk-07 seal and signed halt conditions before chunk 08. [Compute 133][compute] |
| D.3b terminal audit, `local/20261208-07` | Independently **ACCEPTED** checkout `052aa576a3ae9c1a1eb998234eacf38978d0ad80` is published. Delivery recorded 86 focused passes and 4,980 to 4,985 full-suite passes with the same 189 failure and error IDs. Deepthought staging `d3b-audit-checkout-20261208a` (PID `2754082`) ended. Audit, G7 and frozen analysis await all 14 admissible seals, independent review of the §10 stage-admission receipt and the handoff checks. [Audit delivery](20261208-07-d3b-audit-checkout.md) [Published review][audit] |
| Step5, `compute/20261209-01` | p14 is delivered on `compute-20261209-01-step5-p14` at `7d77b4de3410daa6b5658b3b0f36f4c6783ea5e6`, code `7fd2d01b368efc8a6c01c68e8c9c741c6b68b283`. Compute recorded 88 focused passes and 5,450 full-suite passes versus 5,424 at full-history base `5c62ca5f`, with identical 81 failure IDs. Suite tmux `step5-p14-fullsuite-20261209`, PID `565752`, ended. Independent recheck 7 is routed and pending. Paid work awaits acceptance, the deepthought key and coordinator parameter confirmation. Compute reports zero paid requests. [Compute 133][compute] |
| Idle and deferred | Deepthought and TASL-2/TASL-7 were last reported idle for Paper B. Writer awaits tier-D review of `writer/20261206-02`. Gemma `gemma-context-retry2-20261208c` (PID `2304547`) remains stopped pending post-D.3b disposition. Paper A HTCondor `760193.0` was last recorded held. D.3c awaits design approval, a reviewed code-diff path, authorized smoke and a signed stage note. HPO-REF awaits its signed stage launcher. The repeat-list and additional audit-host work retain their recorded dependencies. [Writer status][writer] [Earlier dependencies](20261209-local-round-f9a32272.md) |

| Binding | SHA-256 |
| --- | --- |
| Published PLAN | `c5dd8f27608607a27d7fbba4d242cef2abbf574f9853943cb78607cc629c2df8` |
| A4 preregistration amendment draft | `b4d7294d65e5b150be199f94dadaed8c1773b93c93ab38e89adf9a0588b8d575` |
| A4 predict-only authorization draft | `6c5df08adb18b376032d9ccd1c5c431787bdacb37b00e18ed8454afb0338c1bd` |
| Houseprice PASS record | `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61` |
| Signed D.3b note | `3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4` |
| Published D.3b terminal-audit review | `a8912f4b0f487b826121d99042157e7811340d4a2495fe72cca84b78c4bd6922` |
| Chunk 06 `SHA256SUMS`, recorded by Compute | `f83b111f7080b5e874d361eb8b15aefbc1bf03be82ddb61ce811140aae2d0c41` |
| Step5 p14 full-suite log, recorded by Compute | `5aa24f7d4e11fdf9326599d0e97d9b07939a8f165eb59448aa863a1e4b5a6e50` |

**Decided alone.** Used isolated writable Git metadata after the assigned linked worktree's shared `FETCH_HEAD` refused writes. Preserved the parked G.5 changes. Verified published ancestry and rehashed the available bindings. Remote job states and historical suites come from committed owner reports. The Local supervisor was present in pane `%8`. This round changed only this report and submitted zero jobs.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/5b4f4d6ea16a90a639058fe403ce21efa24a7564/STATE.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/d2ec5175ca43f4a6e81e93700d87c218ae7c834c/docs/r1/PLAN.md#10-open-decisions
[cpuset]: https://github.com/dowlingwong/Agent_paper_B/blob/d2ec5175ca43f4a6e81e93700d87c218ae7c834c/docs/r1/reports/g5_cpuset_20261128/G5_TASL2_CPUSET_CHECK_20261128.md
[audit]: https://github.com/dowlingwong/Agent_paper_B/blob/d2ec5175ca43f4a6e81e93700d87c218ae7c834c/docs/r1/reviews/D3B_TERMINAL_AUDIT_REVIEW_20261208.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/69eaf3b2fbd38b92455e05b8272b5f54700ff86f/reports/20261209-133-step5-p14-d3b-chunk06.md
[writer]: https://github.com/dowlingwong/Agent_paper_B/blob/c4ce85594bf2e016aae93bd3b278f31f41e8d366/reports/20261209-writer-round-6abef4af-chunk06.md
