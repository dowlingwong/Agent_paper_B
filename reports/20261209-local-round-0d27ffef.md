# Local round — A4 review pending; D.3b attempt 04 in preparation

for: coordinator

**Task, base and next action.** `local/20261208-03` is pending at published main `c153e904c4af51d62a321a460ac2c1302f5a99ba`. Queue `0d27ffef569421c32bde90d8dc9969db2e921288` adds Compute work since the prior Local checkpoint and leaves Local with no runnable card. Route an independent tier-E review of the staged A4 drafts, including the calibration target and release contract, then dispatch executable work after disposition. [Queue][queue] [Previous Local checkpoint](20261209-local-round-5b4f4d6e.md)

- **A4.** Unsigned drafts on `local-20261208-03-a4-staged-drafts` at `3d5822c66a83a353b69fe7df4066f78af74cc386`, based on `8afef3177f97662e85eb6d605410b38def6cecc6`. The two document digests matched and `git diff --check` passed. Independent review of these drafts is **pending**. A3 and the full A5 family are already confirmed. Test/evaluation release and the gate await a supplementary A4 freeze or recorded permanent omission, applicable post-freeze checks (including the label-free chain check if unit 5 is bound), and signed release authority. [A4 delivery](20261208-03-a4-staged-drafts.md) [Signed PLAN][plan]
- **Houseprice closed.** `local/20261126-01` and `local/20261127-27` were independently **ACCEPTED** and are on main. The follow-up's base `35c42b81880a444c55d25d604007366c7533ec82` and `mac-houseprice-cpuset-count-20261127` tip `b5626bf4aa5486395714e30186263ad6cd896af5` recorded 5,013 and 5,016 full-suite passes with the same 120 failure and 3 error IDs. Compute executed the reviewed `for: compute` handoff as `tasl2-cpuset-mlgym_houseprice-20261128`. Published PASS `065f25c5f43f5663444d1dba66c66822c9b8549e` records three complete, deterministic sealed attempts on CPUs 0–7, bit-identical to reference and within the signed 9.486 s limit. [Original handoff](20261126-01-cpuset-fix.md) [Follow-up command and tests](20261127-27-houseprice-two-attempts.md) [Published PASS][cpuset]

| Lane | State and next check |
| --- | --- |
| D.3b production, `compute/20261208-01` | `d3b-prod-20261208-a` attempt 03 (tmux `d3b-prod-20261208-a-a03`, prior PID `2358043`) exited at chunk 08 admission with code 79 after Ada card 5 became occupied. The coordinator classified the refusal as rev 7 §3.1 host admission failure. Chunk 08 incurred zero runs, calls and held time. Chunks 01–07 are sealed. Chunk 07 passed with 284/360 successful worker runs; pooled admitted failures were 391/2,507 (15.596% against 18.53%). Compute prepares a fresh attempt 04 starting at tag 08 with the reviewed prior-seal allowlist, provenance, retry ledger and empty-card admission. Check the dry-run review, then the new job ID. No D.3b job was running in report 134. [Compute 134][compute] [Resume card][resume] |
| D.3b terminal audit, `local/20261208-07` | Checkout `052aa576a3ae9c1a1eb998234eacf38978d0ad80` was independently **ACCEPTED** and published. Delivery recorded 86 focused passes and 4,980 to 4,985 full-suite passes with the same 189 failure and error IDs. The deepthought staging job `d3b-audit-checkout-20261208a` (PID `2754082`) ended. Audit, G7 and frozen analysis await all 14 admissible seals, the reviewed §10 stage-admission receipt and the operator handoff checks. Refresh the audit checkout's published-main ref before authority checks. [Audit delivery](20261208-07-d3b-audit-checkout.md) [Published review][audit] |
| Step5, `compute/20261209-01` | Independent recheck 7 **ACCEPTED** exact tip `7d77b4de3410daa6b5658b3b0f36f4c6783ea5e6`, now on main. Compute recorded 88 focused passes and 5,450 full-suite passes versus 5,424 at full-history base `5c62ca5f`, with identical 81 failure IDs. Suite `step5-p14-fullsuite-20261209` (PID `565752`) ended. Config hash matched. Paid work awaits the author-provided `STEP_API_KEY` in the deepthought process, absent at Compute's 08:10 UTC check. Zero paid requests reported. [Compute 133][suite] [Compute 134][compute] [Published recheck][stepreview] |
| Idle and deferred | Local supervisor pane `%8` was present. Writer is idle pending tier-D disposition of `writer/20261206-02`. Compute last reported deepthought and TASL-2/TASL-7 idle for Paper B. Gemma `gemma-context-retry2-20261208c` (PID `2304547`) remains stopped pending post-D.3b disposition. Paper A HTCondor `760193.0` was last recorded held. D.3c awaits design approval, a reviewed code-diff path, authorized smoke and a signed stage note. HPO-REF awaits its signed stage launcher. The G.5 repeat list and additional audit hosts retain their authority and binding dependencies. [Writer status][writer] [Earlier dependencies](20261209-local-round-f9a32272.md) |

| Binding | SHA-256 |
| --- | --- |
| Published PLAN | `c5dd8f27608607a27d7fbba4d242cef2abbf574f9853943cb78607cc629c2df8` |
| A4 preregistration amendment draft | `b4d7294d65e5b150be199f94dadaed8c1773b93c93ab38e89adf9a0588b8d575` |
| A4 predict-only authorization draft | `6c5df08adb18b376032d9ccd1c5c431787bdacb37b00e18ed8454afb0338c1bd` |
| Canonical Houseprice PASS JSON | `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61` |
| Signed D.3b note | `3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4` |
| D.3b terminal-audit review | `a8912f4b0f487b826121d99042157e7811340d4a2495fe72cca84b78c4bd6922` |
| Chunk 07 seal, recorded by Compute | `febd39fb0258dbb1173d3f7bf74722c83936c7b57ecd9e5c2bfc1ed4e2ec5e20` |
| Attempt-03 root seal, recorded by Compute | `901cfe5e166063bf40dda7433902e26aaead578cc5767b52aa0caa6c70215cb2` |
| Published Step5 recheck 7 | `3049b79a4b28470b3b114ab425221b1ad589e28bfbe7ea72e5dd84eeaec3373d` |
| Step5 config, recorded by Compute | `f62c8fb1661a540ba1605921e1a462d6bb461c0791b21221bf39626d98d1ecbf` |

**Decided alone.** Used isolated writable Git metadata after the assigned linked worktree's shared `FETCH_HEAD` refused writes. Preserved the parked G.5 changes. Verified published ancestry and available binding digests. Remote job states and historical suites come from committed owner reports. This round changed only this report and submitted zero jobs.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/0d27ffef569421c32bde90d8dc9969db2e921288/STATE.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/c153e904c4af51d62a321a460ac2c1302f5a99ba/docs/r1/PLAN.md#10-open-decisions
[cpuset]: https://github.com/dowlingwong/Agent_paper_B/blob/065f25c5f43f5663444d1dba66c66822c9b8549e/docs/r1/reports/g5_cpuset_20261128/G5_TASL2_CPUSET_CHECK_mlgym_houseprice_20261128.json
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/6183df06ae673748bba86a99ba49207e638eb37d/reports/20261209-134-d3b-chunk07-pass-chunk08-stop.md
[resume]: https://github.com/dowlingwong/Agent_paper_B/blob/0d27ffef569421c32bde90d8dc9969db2e921288/tasks/compute/20261208-01-d3b-priority.md#attempt-03-stopped-at-chunk-08-admission-9-dec-1130--prepare-attempt-04-from-tag-08
[audit]: https://github.com/dowlingwong/Agent_paper_B/blob/c153e904c4af51d62a321a460ac2c1302f5a99ba/docs/r1/reviews/D3B_TERMINAL_AUDIT_REVIEW_20261208.md
[suite]: https://github.com/dowlingwong/Agent_paper_B/blob/69eaf3b2fbd38b92455e05b8272b5f54700ff86f/reports/20261209-133-step5-p14-d3b-chunk06.md
[stepreview]: https://github.com/dowlingwong/Agent_paper_B/blob/c153e904c4af51d62a321a460ac2c1302f5a99ba/docs/r1/reviews/STEP5_DEV_BLIND_CLAUDE_RECHECK7_20261209.md
[writer]: https://github.com/dowlingwong/Agent_paper_B/blob/c2d84c9fa833de69d89c5a8500554c0f2c20a1cd/reports/20261209-writer-round-76acf80d-step5-accepted.md
