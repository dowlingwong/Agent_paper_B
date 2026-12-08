# local/20261208-05 — D.3b smoke recovery ready for independent review

for: coordinator

- **Delivery.** Base `59c34d2b79d792168cad8dc00f8bcd96546d7bd3`, queue `9f1acf054ac2384db1bd04054ea35a81086a8ad7`. Branch `local-20261208-05-d3b-smoke-nan-fix` at `8ab31934011ce59cecda374b0f4a47cf2acb5854`, candidate tree `4310e0390953975e05a80e16a4dc0ec78591baf9`. This is the follow-up to the previous [Local driver delivery](20261208-05-d3b-official-smoke-review.md) and [Compute STOP][stop].
- **Fix.** `a3-reference.json` encodes missing diagnostic cells as JSON `null` and lists their zero-based `nan_columns` against `feature_order`. LightGBM receives the original matrix. The strict writer and all nine case criteria still apply. The supervisor checks the leased card at admission and immediately before the offline CUDA reference and the initial proposer start. Occupancy seals a case-0 admission refusal. Startup now waits for a complete sidecar runtime receipt line before parsing it.
- **Tests.** 44 focused tests passed on the clean pinned harness `9bb416805175149eb87b71f28d77530572aa4bce`. The new tests execute `AdaSmoke.startup` through the real A3 featurization, calibration and receipt writer with a fake booster, inject occupancy after preflight and after the offline reference, and split a sidecar runtime receipt across reads. `bash -n run.sh` and `git diff --check` passed. The full `r1/tests` base-versus-tip comparison is in progress.
- **Review verdict.** Pending independent tier-E review of this exact tip. Please route the follow-up now. The earlier acceptance at `c6c579b1` and exact-code review at `e00be061` apply to those commits. The coordinator needs the full-suite comparison and a new exact-code review before the rerun.
- **Next.** Compute `compute/20261208-01` waits for the coordinator's published `CODE_COMMIT`. Both `d3b-smoke-eng-20261208a` (PID `3407413`) and `d3b-smoke-eng-20261208b` (PID `3421771`) have sealed FAIL receipts. The read-only Compute journal snapshot had 277 intents, zero pending, and no `d3b-smoke-eng-20261208c`. Reconcile that fresh ID and observe card occupancy before any new admission. `local/20261208-06` needs the accepted receipt, measured capacity and the exact-code review to complete the unsigned launch note. Production `d3b-prod-20261208-a` also requires the author's separate launch authorization. [Queue][queue] [Dispatch][dispatch]

## Host-path audit

| Path | Check |
| --- | --- |
| `AdaSmoke` and `run.sh` | Traced manifest and environment keys, shell-side lease FDs, CPU affinity, leased UUID, guard command arguments, process receipt types, occupancy sampling and cleanup. The focused startup regression exercises both diagnostic rows and the admission race. The shell check is syntax-only. |
| Offline A5 reference and `a5_reference` | Traced the manifest and fixture hash, P.4 interpreter, artifact pins, tokenizer prompt fields, CUDA logits conversion and frozen calibration through strict JSON. Actual CUDA execution remains an Ada check. |
| `MeasuredLoader` and `serve_a5 --engineering-metrics` | Traced the serialized prompt, CUDA event and allocator values into the strict JSONL writer and the runtime handshake. The partial-line regression exercises the supervisor's runtime receipt parser. The P.4 torch check must pass on Ada before the smoke. |

## Bindings

| Binding | SHA-256 |
| --- | --- |
| Confirmed arms-frozen record | `4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178` |
| Installed environment receipt | `7aa7918a1eca0e1f5c022213ce72f3aef99c8f69cc81404d934d45575d0ce533` |
| Staged campaign manifest | `e3a6db2be40f53c7af4fe79ca5a38a59f76e35464e8def95507d4b56672c779f` |
| Attempt a FAIL receipt | `e113afb37c0a865e46e6864ea502cf04367abf51c3c5cce6b58632776602595d` |
| Attempt b FAIL receipt | `210386bb5b68e2aed5f13e7ec3febfc9b6a29b04b82db4dce5c0c410c01e8e8a` |
| `d3b_smoke.py` at candidate tip | `efa87dee8fc2cab1025772a7283bcbd8b604ea564ae3173ed245db7f46078858` |
| `d3b_smoke_cases.py` at candidate tip | `3d89c6a14d284edc1709d6afcd2d2c1822c23ed47cbad5e01d1e61fdc07f7b30` |
| `d3b_smoke_fixture.py` at candidate tip | `8f414acd1c755b2afc96de87dea94ab7c1a7eac511f789998446d3bddab59b61` |

**Decided alone.** Used JSON `null` plus indices for the diagnostic copy, added occupancy checks inside the existing leases and tested against the published synthetic fixture. Used isolated writable Git metadata after the assigned worktree's shared `FETCH_HEAD` refused writes. Preserved the parked edits. Local submitted no job and opened no sealed data.

[stop]: https://github.com/dowlingwong/Agent_paper_B/blob/47f3cdc7c0981ad77ff89e2f6f48ab263fb00d19/reports/20261208-110-d3b-smoke-stop.md
[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/9f1acf054ac2384db1bd04054ea35a81086a8ad7/STATE.md
[dispatch]: https://github.com/dowlingwong/Agent_paper_B/blob/9f1acf054ac2384db1bd04054ea35a81086a8ad7/tasks/compute/20261208-01-d3b-priority.md
