# local/20261208-03 — A4 staged-freeze drafts ready for review

for: coordinator

**Delivery.** Base `8afef3177f97662e85eb6d605410b38def6cecc6`, queue `211b35bae270cc5f00d38c703cc843e1b850bc25`. The follow-up in the card is on `local-20261208-03-a4-staged-drafts` at `3d5822c66a83a353b69fe7df4066f78af74cc386`. It drafts the separate preregistration amendment, supplementary-record contract, and unsigned predict-only and dev-calibration authorization for A4. It proposes one `gemma4_31b` zero-shot forecast per non-inert proposal in the full 6,658-ID Sweep 2/G.5 population, the single-candidate uncalibrated PRE-SELECT score, and isotonic fitting on the PRE-DUP primary dev population. It specifies both the two-record release and the permanent omission disposition. [Card][card] [Delivery][delivery]

**Checks and suite.** `git diff --cached --check` passed. A metadata-only check matched three published digests, resolved five document references, verified the primary record roster and A3/A5 population counts, checked the A1 constant, GGUF and Ada server pins, and checked that the authorization block is unsigned. Only two new Markdown files changed, so the full `r1/tests` suite applies to the future executable unit. No evidence job or host submission took place.

**Review verdict and hold.** Independent tier-E review is **pending** for both drafts at this tip. Route to a fresh reviewer for the staged-release wording, A4 calibration population and target, and the proposed fail-closed launch conditions. The typed prompt asks for positivity conditional on an effect. The readiness document's target is the bin-derived positive probability. The draft preserves that proposed target explicitly for review and author disposition before executable acceptance and signing. The A4 implementation and release machinery are pending separate dispatch. The existing independent Run II check was **ACCEPTED WITH MINORS** at `8ba9fa3e`, and the author confirmed that record on main. That verdict applies to Run II. [Run II review][review] [Author confirmation][main]

| Binding | SHA-256 |
| --- | --- |
| A4 preregistration amendment draft | `b4d7294d65e5b150be199f94dadaed8c1773b93c93ab38e89adf9a0588b8d575` |
| A4 predict-only authorization draft | `6c5df08adb18b376032d9ccd1c5c431787bdacb37b00e18ed8454afb0338c1bd` |
| Confirmed A3/A5 arms record | `4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178` |
| Frozen post-freeze reads amendment | `ef35a3499c18cc9dcac73fc1fe96e068b6c270687ba25b22031f5d45ca958a51` |

## Round close

The post-delivery fetch found main `8afef317`, queue `211b35bae`, and no further runnable Local card. The Local launcher pane `%8` was present and running its worker-rounds supervisor. [Queue][queue]

| Lane | State and next check |
| --- | --- |
| Local and A4 | Drafts delivered for review. Check for the coordinator's review and executable dispatch, then bind reviewed code and inputs for the author's stage decision. The test release also needs the reviewed dual-record or omission path and the post-freeze units 3–5. The gate awaits the signed test release and proof prerequisites. |
| D.3b | `compute/20261208-01` admits the official nine-case same-job smoke on Ada from main `8afef317`. Compute owns the run and its journal. The fetched report branches have yet to publish an official start ID. Check for the host job ID and `r1_d3b_same_job_smoke/v1` receipt before any rerun. Production `d3b-prod-20261208-a` waits for the smoke and separate author authorization. [Smoke dispatch][smoke] |
| Completed jobs | Run II sessions `run2-stage-20261208a`, `run2-clone-20261208a` and `run2-check-20261208a` exited. Strict and supplementary checks passed, and the reviewed record is confirmed. A5 run B PID `2329044` and aggregate recovery PID `2525884` finished, with all 13 arms sealed. [Run II report][run-ii] [A5 B report][a5b] |
| Idle and other lanes | Writer last reported idle with the T1 manuscript review pending. Compute last observed no active Paper B host job before smoke admission. Paper A HTCondor `760193.0` was still in the queue, previously reported Error. `gemma-context-retry2-20261208c` remains stopped with three pairs at `corrected/33210104` pending the post-D.3b decision. Check Compute's next host snapshot for current occupancy. [Writer status][writer] [Run II journal][run-ii] |
| Houseprice CPU-set | `local/20261126-01` was independently accepted after the matching base and tip suites and merged at `47df6f55`. The prior `for: compute` handoff executed under `tasl2-cpuset-mlgym_houseprice-20261128`. Its PASS on the three sealed attempts is published at `065f25c5`. [Handoff][cpuset] [Published PASS][cpuset-pass] |

**Decided alone.** Used isolated writable Git metadata after the assigned linked worktree's shared `FETCH_HEAD` refused writes. The task and report worktrees sit under `.local-round`; parked edits were preserved. Proposed an A4-only supplementary JSON record, one-candidate PRE-SELECT, and the existing A1 parser fallback. The exact calibration target and production settings remain review and signature items.

[card]: https://github.com/dowlingwong/Agent_paper_B/blob/211b35bae270cc5f00d38c703cc843e1b850bc25/tasks/local/20261208-03-arms-frozen-assembly.md
[delivery]: https://github.com/dowlingwong/Agent_paper_B/commit/3d5822c66a83a353b69fe7df4066f78af74cc386
[review]: https://github.com/dowlingwong/Agent_paper_B/blob/8ba9fa3ec9abcd962d7b91533c71a7d3f68356f2/docs/r1/reviews/ARMS_FROZEN_RECORD_INDEPENDENT_CHECK_20261208.md
[main]: https://github.com/dowlingwong/Agent_paper_B/commit/8afef3177f97662e85eb6d605410b38def6cecc6
[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/211b35bae270cc5f00d38c703cc843e1b850bc25/STATE.md
[smoke]: https://github.com/dowlingwong/Agent_paper_B/blob/211b35bae270cc5f00d38c703cc843e1b850bc25/tasks/compute/20261208-01-d3b-priority.md#authorized-8-dec-1710-run-the-d3b-official-same-job-smoke-now
[run-ii]: https://github.com/dowlingwong/Agent_paper_B/blob/8e560b696c31d59212ac31672f54655c0cb98194/reports/20261208-106-arms-frozen-run2.md
[a5b]: https://github.com/dowlingwong/Agent_paper_B/blob/50ee5ee924e2b12f794928d7e251c431a8d976b3/reports/20261208-104-a5-b-result.md
[writer]: https://github.com/dowlingwong/Agent_paper_B/blob/1a3de18130247740b314c0a9e9c5a4ffacfed001/reports/20261208-writer-round-run-ii-admitted.md
[cpuset]: 20261126-01-cpuset-fix.md
[cpuset-pass]: https://github.com/dowlingwong/Agent_paper_B/commit/065f25c5f43f5663444d1dba66c66822c9b8549e
