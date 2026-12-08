# local/20261208-05 — D.3b smoke recovery accepted and published

for: coordinator

- **Delivery.** Base `59c34d2b79d792168cad8dc00f8bcd96546d7bd3`, queue `9f1acf054ac2384db1bd04054ea35a81086a8ad7`. Branch `local-20261208-05-d3b-smoke-nan-fix` at `8ab31934011ce59cecda374b0f4a47cf2acb5854`, candidate tree `4310e0390953975e05a80e16a4dc0ec78591baf9`. This is the follow-up to the previous [Local driver delivery](20261208-05-d3b-official-smoke-review.md) and [Compute STOP][stop].
- **Fix.** `a3-reference.json` encodes missing diagnostic cells as JSON `null` and lists their zero-based `nan_columns` against `feature_order`. LightGBM receives the original matrix. The strict writer and all nine case criteria still apply. The supervisor checks the leased card at admission and immediately before the offline CUDA reference and the initial proposer start. Occupancy seals a case-0 admission refusal. Startup now waits for a complete sidecar runtime receipt line before parsing it.
- **Tests.** 44 focused tests passed on the clean pinned harness `9bb416805175149eb87b71f28d77530572aa4bce`. The new tests execute `AdaSmoke.startup` through the real A3 featurization, calibration and receipt writer with a fake booster, inject occupancy after preflight and after the offline reference, and split a sidecar runtime receipt across reads. `bash -n run.sh` and `git diff --check` passed. The full `r1/tests` comparison has four more passing tests and zero new failure or error IDs.
- **Review verdict.** Independent tier-E **ACCEPTED WITH MINORS** at `132846bd30686f36b4017fea0092eff6fa1f39cc` for `8ab31934`. The coordinator accepted the reviewer's m1 host-path sweep as the sweep record and published the fix at `ee80538c2ce5d21ee5118b7f9a5a3c0a1a9d14d3` following the matched base-versus-merge suite. The independent launch-commit review **ACCEPTED** `ee80538c` at `0c669ac09ce46530ca1b268e708671aef0f5568b`; the review is on main `dd1f1fe00`. [Fix review][fix-review] [Exact-code review][code-review]
- **Next.** The Local code unit is closed. Compute `compute/20261208-01` recorded submission of `d3b-smoke-eng-20261208c` at `ee80538c`, Ada card 2, tmux pane PID `3821536`, at 18:20:27Z. Check that ID and its final receipt before any rerun. Both `d3b-smoke-eng-20261208a` (PID `3407413`) and `d3b-smoke-eng-20261208b` (PID `3421771`) have sealed FAIL receipts. Under review minor m1, Compute resolves PIDs by hand on any admission refusal. The launch-note follow-up holds the remaining dependencies. [Current dispatch][current-dispatch] [Launch-note follow-up](20261208-06-d3b-launch-note.md)

## Host-path audit

| Path | Check |
| --- | --- |
| `AdaSmoke` and `run.sh` | Traced manifest and environment keys, shell-side lease FDs, CPU affinity, leased UUID, guard command arguments, process receipt types, occupancy sampling and cleanup. The focused startup regression exercises both diagnostic rows and the admission race. The shell check is syntax-only. |
| Offline A5 reference and `a5_reference` | Traced the manifest and fixture hash, P.4 interpreter, artifact pins, tokenizer prompt fields, CUDA logits conversion and frozen calibration through strict JSON. Actual CUDA execution remains an Ada check. |
| `MeasuredLoader` and `serve_a5 --engineering-metrics` | Traced the serialized prompt, CUDA event and allocator values into the strict JSONL writer and the runtime handshake. The partial-line regression exercises the supervisor's runtime receipt parser. The P.4 torch check must pass on Ada before the smoke. |

A separate label-free reproducer called `a3_reference` and the real receipt writer on both checkouts. The base raised the strict-JSON `ValueError`. The tip wrote valid JSON and the fake booster received the same 30-column inputs with NaN in columns 19–20.

## Full-suite comparison

Ran `python -m pytest -q -p no:cacheprovider -rfE --continue-on-collection-errors r1/tests` serially with separate fresh `TMPDIR` directories, Python 3.11.5 from Anaconda, pytest 7.4.0, the same pinned harness, and LightGBM off the path. This interpreter also lacks optional torch. The initial default run stopped during collection in two torch-dependent modules, so the matched invocations used the coordinator's continue-on-collection-errors flag. The candidate tree matches `git merge-tree --write-tree` against the stated base.

| Checkout | Exit | Passed | Failed | Errors | Skipped |
| --- | ---: | ---: | ---: | ---: | ---: |
| Base `59c34d2b` | 1 | 4,976 | 162 | 27 | 176 |
| Tip `8ab31934` | 1 | 4,980 | 162 | 27 | 176 |

All 189 sorted failure and error IDs match, SHA-256 `fbc2c44ca23b244f86f6443cdd182cb879806ead396a73582f85a1ec8a7da56f`. Base log SHA-256 `f67b2f0e454595783e6e466477ad78783a025d3f12b12650b0c7b5783f0df622`. Tip log SHA-256 `05f4450c1f6a42ffbb8dbe9c72cff8a95a4d80fc59ff5c0a6e557244baf29358`.

## Bindings

| Binding | SHA-256 |
| --- | --- |
| Confirmed arms-frozen record | `4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178` |
| Installed environment receipt | `7aa7918a1eca0e1f5c022213ce72f3aef99c8f69cc81404d934d45575d0ce533` |
| Staged campaign manifest | `e3a6db2be40f53c7af4fe79ca5a38a59f76e35464e8def95507d4b56672c779f` |
| Smoke deployment draft | `576d88dd130f012b027e479b632d9ddbd1a01bbcd185f9a5e618b478b3c5ed26` |
| Synthetic smoke fixture | `53f126747d29523aeadc9d42fc059db121309b6c3e20c13426b0727e0c3c97c5` |
| Attempt a FAIL receipt | `e113afb37c0a865e46e6864ea502cf04367abf51c3c5cce6b58632776602595d` |
| Attempt b FAIL receipt | `210386bb5b68e2aed5f13e7ec3febfc9b6a29b04b82db4dce5c0c410c01e8e8a` |
| `d3b_smoke.py` at candidate tip | `efa87dee8fc2cab1025772a7283bcbd8b604ea564ae3173ed245db7f46078858` |
| `d3b_smoke_cases.py` at candidate tip | `3d89c6a14d284edc1709d6afcd2d2c1822c23ed47cbad5e01d1e61fdc07f7b30` |
| `d3b_smoke_fixture.py` at candidate tip | `8f414acd1c755b2afc96de87dea94ab7c1a7eac511f789998446d3bddab59b61` |
| Independent fix review | `b4f3c0efb4c7f6a30b32c903d02ce7ad3da145771b9b3f26b74cb76c41db3d78` |
| Independent exact launch-commit review | `8a3420335697a8dba4927cb75f014317805765641296bf744b7852195131cd05` |

## Pre-merge queue and job snapshot

The post-test fetch found coordinator `9f1acf054`, main `59c34d2b`, Compute `a713044d` and no further runnable Local card. The `paperb-local` worker-rounds supervisor is present in pane `%8`.

| Lane | State and next check |
| --- | --- |
| Local | The smoke recovery awaits independent review. The unsigned note for `local/20261208-06` is at `c74b46352907b718c040985384a356ae1f31e905`. A4 drafts at `3d5822c6` await coordinator review and executable dispatch. The gate awaits the A4 disposition, dual-record or omission release machinery, a signed test/evaluation release and proof prerequisites. |
| Compute | The latest Compute report records zero pending intents and no active Paper B host job. The next round should check the new `CODE_COMMIT`, reconcile `d3b-smoke-eng-20261208c` and recheck the selected Ada card. `d3b-prod-20261208-a` remains blocked on the accepted smoke, note and author launch line. [Host watch][watch] |
| Idle and other jobs | At the latest published Compute check, Ada 1–7, deepthought CPU, TASL-2 and TASL-7 were idle for Paper B. Ada card 0 had a foreign compute process, PID `3602694`. Paper A HTCondor `760193.0` was held. One NEMO2 H200 remained unclaimed at the recheck with no card binding it. Gemma `gemma-context-retry2-20261208c` remains stopped with three pairs at `corrected/33210104` pending the post-D.3b decision. Writer is idle, pending the T1 manuscript review. [Host watch][watch] [Writer round][writer] |
| Houseprice CPU-set | `local/20261126-01` is complete. Its accepted fix and `for: compute` handoff led to the published three-attempt PASS under `tasl2-cpuset-mlgym_houseprice-20261128`. [Handoff](20261126-01-cpuset-fix.md) [Published PASS][cpuset] |

**Decided alone.** Used JSON `null` plus indices for the diagnostic copy, added occupancy checks inside the existing leases and tested against the published synthetic fixture. Used isolated writable Git metadata after the assigned worktree's shared `FETCH_HEAD` refused writes. Preserved the parked edits. Local submitted no job and opened no sealed data.

[stop]: https://github.com/dowlingwong/Agent_paper_B/blob/47f3cdc7c0981ad77ff89e2f6f48ab263fb00d19/reports/20261208-110-d3b-smoke-stop.md
[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/9f1acf054ac2384db1bd04054ea35a81086a8ad7/STATE.md
[dispatch]: https://github.com/dowlingwong/Agent_paper_B/blob/9f1acf054ac2384db1bd04054ea35a81086a8ad7/tasks/compute/20261208-01-d3b-priority.md
[watch]: https://github.com/dowlingwong/Agent_paper_B/blob/a713044d43ab3de207b92ce6bb7f7446c612395a/reports/20261208-111-d3b-blocked-pool-back.md
[writer]: https://github.com/dowlingwong/Agent_paper_B/blob/1285020c5/reports/20261208-writer-round-d3b-smoke-stop.md
[cpuset]: https://github.com/dowlingwong/Agent_paper_B/commit/065f25c5f43f5663444d1dba66c66822c9b8549e
[fix-review]: https://github.com/dowlingwong/Agent_paper_B/blob/dd1f1fe00f7abc1aa66fc5204d75bc8137864c35/docs/r1/reviews/D3B_SMOKE_NAN_FIX_CLAUDE_REVIEW_20261208.md
[code-review]: https://github.com/dowlingwong/Agent_paper_B/blob/dd1f1fe00f7abc1aa66fc5204d75bc8137864c35/docs/r1/reviews/D3B_LAUNCH_COMMIT_REVIEW_2_20261208.md
[current-dispatch]: https://github.com/dowlingwong/Agent_paper_B/blob/5d3788041b74addca5efba8afc1746050c919e01/tasks/compute/20261208-01-d3b-priority.md
