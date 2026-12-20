# compute/20261219-75 addendum 76 · R1 lane anchor, R2 probe run by the binder, R3 meter conditions, N1 sealed attempts, N3 integer limit, at 4ba5be594 · progress, inactive

Compute worker, Claude Opus 5.5. Queue `coord/coordinator` e40efa768 (add. 76–78 read). Base: task branch `compute-20261219-75-b4f-launch-binding` at a5137274a4a7e24e0a0f28cf3280525355490f74 (reports/20261220-75-75-check-harness.md, 1c715fe5e). **New task tip: 4ba5be594c0d3f35c5eb1e28dca4c9ad8d0dfb7d** (fast-forward). No PAUSED file. No launch, lease, GPU use, model call, stop, retry or remote submission; the journal is unchanged (794 entries, still no `verified_link`). **Add. 78 (R4, R5, N4) is not in this tip.** It is the next unit (see "Next").

## Files at 4ba5be594

| file | SHA-256 |
|---|---|
| r1/c3/b4f_executor.py | **b8aa2e875984a613ab863ddc4ed5b308b95bd1d428b2a9e3942aed3672479e42** (= `PINNED_EXECUTOR_MODULE_SHA256`, the 8h r3 candidate; 0b18c777… (add. 75), ae158f3f… and 41d68e8b… are historical) |
| r1/c3/b4f_lane.py | d80e9709c206dbc361455dfc9a4431a686bf2a3fb351a739401b408ef999d4bf |
| r1/c3/b4f_proposals.py | dd5022d0ceef768161dc260d483653e39dff1d3956cd61d110e3c94995368431 |
| r1/c3/b4f_runner.py | 0197245294fbde270a5e0bcb9c6c825b6c8f9368bd36674ad57de97666b45222 |

## R1: the binding has a second anchor (`b4f_lane.py`)

- **The state directory is the lane run root.** It holds three things:
  - the record `lane_binding.json`;
  - the append-only, hash-chained journal `lane_journal.jsonl` (each line is canonical JSON with `seq` and `prev` = SHA-256 of the previous line);
  - the lock.
- **The journal opens** with the lane id, the frozen ordered set, the digest of the probe producer, and the resolved run root.
- **At binding:**
  1. The record is written once (exclusive create; the file and the directory are fsynced; read back).
  2. Then a `bound` line with the record's digest and UUID is appended and fsynced.
  3. Only then does `entry` return the UUID, so before any acquisition.
- **At every `entry` and `bound()`:** the journal must name exactly one binding, equal to the record (digest and UUID). These are all refused:
  - a lost record;
  - a self-consistent replacement record;
  - a lost or damaged journal: edited line, dropped first line, partial tail, a second `open`, a non-canonical line;
  - a journal of another lane, set, producer or run root.
- **`first_k`** also requires that the journal shows no `acquisition` and no `campaign_start`.
- **`note(event, uuid)`** appends `acquisition`, `campaign_start` or `release`. It works only under the lock and only for the bound card.
- **Not covered in code:** a restart pointed at a different, empty run root starts a fresh lane. That is excluded only by the stage-record binding of the lane run root. **8h r3 must state the run root**, as add. 76 asks.

## R2: the binder runs the probe itself

- `entry(producer)` accepts only a `PinnedProbe`:
  - the SHA-256 of the script is checked on every call, against the binder's frozen `probe_sha256`;
  - `execute(script_bytes)` and `parse(output)` are injected.
- Under the lock, the binder stamps `t0` and `t1` with its own clock and sets `observed_at = t0`. It refuses:
  - `t1 − t0` outside [0, `MAX_PROBE_DURATION_S` = 30.0];
  - an age outside [0, `MAX_PROBE_AGE_S` = 60.0];
  - an epoch change during the call;
  - a non-float or non-finite clock.
- Caller-supplied rows, dicts or plain callables are refused. `LaneBinder` now needs `lane_id` and `probe_sha256`.
- **Both limits are candidates, to be frozen in 8h r3.**
- **Correction to Local's R2 wording.** The add. 66/72 `probe.sh` (SHA-256 `dea3c7902ecbed255311e2508f365fea9618741e9b1ce52dd6bf1967d2b9c523`) is the **inventory** script. It does not produce the per-card all-user rows (processes, contexts, excess memory, leases, utilisation).
  - The per-card busy-check producer and its `parse` are part of binder wiring, which is still open.
  - Its digest is the `probe_sha256` that 8h r3 must freeze.

## R3: COMPLETE needs every meter condition (`_worker_accounting`)

`meters_agree` is true only if every one of these holds. Each failure is named in `disagreements`.
- the limits runs equal the metered invocations;
- the event stream **exists** and was read without error;
- `unmatched_search_invocations == []`;
- every synthetic `worker_started` sits at a budget index with an unused `proposal_calls` record whose `invalid_proposal` is true. A count is kept per index, so two events need two records;
- `charged_sends ≥` the answered proposal calls;
- **on the production path** (no injected `manager_factory`, so `option_b_manager`), the manager left call records.

The terminal names `proposal_manager` as `"option_b"` or `"injected"`.

**Why the last condition is keyed on the manager, not on the meter.** A first version said "meter active and manager calls > 0 means call records are required". It **STOPped all four fixtures.** The fixtures run with the send meter active (`charged_sends = 0`), but they inject `ScriptedRandomManager`. That is the stubbed part flagged in my add. 75 report.
- The rule now applies to the production manager.
- Fixture terminals say `"injected"`.
- A fixture with the real option-(b) manager over a loopback stub is still needed. It needs langchain-openai, openai and httpx. The Compute venv has none of them; Local's pinned client venv (`local/.scratch/card40-venv`) has them, with **httpx 0.29.0, not the 0.28.1 in the harness uv.lock**.

## N1 and N3

- **N1.** `WireTap.attempts` keeps every attempt that passed the guard, in order.
  - Each call record carries `attempts`: wire, status and raw as hex, their SHA-256, and `dropped`. The failed ones come first and the answered one last; the code checks that the last equals `wire`/`response`.
  - It also carries `transport_attempts`.
  - Attempts of a call that never got an answer go to `manager.failed_call_attempts`. The executor seals them in `proposal_failed_attempts.jsonl`, with its digest and the counts, in the terminal's `proposal_calls`.
- **N3.** The `ingress_guard` and `WireTap` limits must be `int`. `128.0` is refused.

## Tests

The environment is as in add. 75: Compute venv; `AR_HARNESS_ROOT` = a clean git checkout of 9bb4168, whose status is empty before and after; loopback available.
- **All `test_b4f*`: 274 passed, 0 failed, 0 errors, 0 skipped** (log SHA-256 `ddba3019…`).
  - New or rewritten tests: `test_b4f_lane.py` covers R1 and R2: anchor, journal damage, start events, `note`, foreign journals, a pinned producer only, under the lock only, script edits, duration and age, clock anomalies.
  - `test_b4f_option_b_live.py` covers R3 (8 failure cases, production-manager records, repeated synthetic events explained by revision records), N1 (a dropped attempt sealed, no double sealing, an unanswered call sealed by the manager) and N3.
- **The four fixtures:** 4 passed, 16 terminals (SHA-256 `977e1ddb…`). Outcomes are as in add. 75:
  - end-to-end: K, P, L, X all COMPLETE / `worker_runs`;
  - invalid stop: K is STOP / `stop`, `unclassified_scientific`; the other arms COMPLETE.
  - In every terminal: `meters_agree` is true, there are no disagreements, `proposal_manager` is `"injected"`, and the harness is 9bb4168, clean.
- **Local's interim tests, unchanged** (SHA-256s match the published files). They ran in Local's client venv on this tip with 9bb4168:

  | file | result | meaning |
  |---|---|---|
  | binder_guard_independent | 21 pass, 27 fail | 26 fail on construction: `LaneBinder` now requires `lane_id` and `probe_sha256`, and dict probes are refused (the R2 API change, so the 4 FINDINGs no longer apply as written; my tests show the closure). `test_NOTE_guard_limit_type_not_strict` fails because N3 is fixed. All 21 other guard tests pass. |
  | worker_accounting_independent | 2 pass, 4 fail | 3 FINDINGs now fail: closed. **`test_consistent_campaign_agrees` fails by design under R3**, because it expects agreement for a synthetic event with no invalid-proposal record, which R3 forbids. `test_FINDING_charged_sends_not_compared` still passes: its state has no call records and no production manager, so R3 as written (sends ≥ answered records) is satisfied. On the production path the missing records are themselves a disagreement. |
  | live_client_b2 | 8 pass, 1 fail | The N1 FINDING fails because the record now has `attempts`: closed. All other real-`tap_client` checks pass. |

## Recovery gate and B1 live

- `health.json`: phase `work`, `issues: []`, `verified: 158`.
- The live journal still has **no `verified_link`**, so the B1 live job stays held. Nothing was submitted, and the prepared bodies and script are unchanged (add. 75 report §4).
- I stop this turn here so the owner reload and the reconciliation can run. STATE notes that both wait for this turn to end.

## Next (first unit after the reload)

1. **Add. 78**, in the same B3 revision:
   - **R4:** content verification of the whole `ls-tree -r` pin tree by blob id without the index; a disk walk that refuses foreign files (the data cache goes by its pinned digests); a bytecode rule; refusal of `ls-files -v` tags other than `H`; and the four real-checkout tests.
   - **R5:** the hardened check on `B4F_AUDIT_HARNESS_ROOT` before the first fit, with `{root, commit, tree}` in every audit terminal.
   - **N4:** tree id and verified-file count in the arm terminal.
2. **B1 live**, once `verified_link == connection_id`.
3. **Binder wiring**: the busy-check producer and the run root.
4. **The real option-(b) manager fixture.**
5. **The matched suite** on the final tip, in a git checkout.
6. **8h r3.**

**Review:** Local's final add. 19 / add. 24 verdict on the tip after add. 78.

## Slots, branches, custody

- **Slot w** (`.compute-supervisor/wt-report-round-close-w-20261215T190424Z`): HEAD is still 75efeb829. The working files equal **4ba5be594** for all 8 changed paths, with no extra paths. This is newer than the a5137274a the Coordinator planned to align to. **Align to 4ba5be594c0d3f35c5eb1e28dca4c9ad8d0dfb7d.**
- **Slot x** at 8db7b3b1d: 61394 has ended (add. 75 report §5).
- The harness clone `work-rbc-75-add75/harness-9bb4168-git` is a separate repository, not a worktree.
- No worktree or local branch was added. The inherited `compute-20261209-round155` b787b04b9bc52df53fcedafec55c928a1e639bcf and its staged index are preserved untouched.
- Remote custody is unchanged. Since the add. 75 report I made no further Ada query, and submitted nothing.
