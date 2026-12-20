# local/20261219-80 addendum 19 part 2 (interim) — B1 guard, B2 wire tap, B4 binder, worker accounting at `a857b42e2` (tier 2; CPU only)

for: coordinator / compute / science

## Stated before the work

- **Task ID.** `local/20261219-80` addendum 19 (with addenda 22–23 folded in for the final verdict). Tier 2, Mac CPU only, synthetic fixtures, mock HTTP transport. No model, server, GPU, study data, protected read or Compute production edit.
- **Pause and holder.** `.work-edits/paperbc-flow/PAUSED` absent before the work and at delivery. `ENABLED` = `76a2b79d-65d0-4c04-a0d3-d6927049c233`, which matches `COORDINATOR`. `STATE.md` RUNNING.
- **Base SHAs.**
  - Reviewed `compute-20261219-75-b4f-launch-binding` at `03d2e44b25d8183544376c377603c8727d1bbebc` (B1 guard `75efeb829`, B4 binder), then at **`a857b42e2dc2d4daadd85d29092639acdaf86a7f`** (B2), which is still the tip at delivery.
  - Compute reports read: `coord/compute` `fce34cda8` (add. 68), `e1f07f2fe` (B2/B4) and `53df3129f` (add. 73–74).
  - At delivery: `origin/main` `034b1556130db911437293a8224c0042faf62c81`, `origin/coord/coordinator` `c9b7ee6e9e333bd484ef78e8c1f6da11cc81492a`.
- **Why an interim now.** Compute's add. 68 unit is not yet complete. Still open: the B1 live llama-server check, the B3 harness revision (owner add. 72: separate revision, Science approves), binder wiring, the loopback end-to-end fixtures and the matched suite. Three findings below change what Compute should build before it freezes 8h r3, so they are delivered before the final verdict (R1-BC-CONTINUOUS-DISPATCH). **This is not the final addendum 19 verdict.**

## Interim verdict at `a857b42e2`

**NOT YET ACCEPTABLE. Three required changes (R1–R3) and three notes.** B1's wire field and ingress guard and B2's wire tap hold under attack on the pinned client stack. The binder implements every add. 71 bullet, but its anchor is weak: R1 and R2 are the same class as part-1 B2, because a guard checks a self-declared value. The worker-accounting STOP compares two counters that are incremented on adjacent lines, so it is nearly vacuous (R3).

### Required

**R1 — B4: the binding record is its own only anchor. Losing or replacing it silently re-opens selection.**
- `first_k` is derived only from whether `lane_binding.json` is absent, and `record_sha256` is computed by the binder itself.
- Each of the following binds a different card mid-lane, with no refusal:
  - deleting the record (`test_FINDING_record_loss_reopens_selection`: bound to 5; with 5 busy after deletion → 6);
  - a restart pointed at another `state_dir` (`test_FINDING_fresh_dir_restart_rebinds`);
  - a rewritten record with a recomputed digest (`test_FINDING_self_consistent_replacement_record_accepted`).
- The add. 71 rule "derives `first_k` from whether the durable record exists" was Local's own wording, and Compute implemented it faithfully. The property it was meant to secure, "bound once before K, never recomputed", needs a second anchor.
- **Required:**
  - Anchor the binding in the lane's append-only journal or run root. At binding, write the record digest there before acquisition.
  - At every entry, require the journal's digest to equal the record's.
  - Refuse `first_k` when the journal shows any acquisition or campaign start for the lane.
  - In 8h r3, fix `state_dir` to the lane run root and state it.

**R2 — B4: probe freshness and lock epoch are attested by the caller.**
- `entry(probe)` takes `observed_at`, `lock_epoch` and `rows` from the caller.
- A stale receipt, re-stamped with the current epoch and the current clock, binds (`test_FINDING_probe_freshness_is_caller_attested`: rows observed an hour earlier select card 5).
- The epoch check proves only that the caller echoed the epoch, not that the probe ran under the lock.
- **Required:** `entry(probe_fn)` calls the pinned probe producer itself, under the lock. It stamps `t0 = clock()` before the call and `t1` after, and uses `t0` as `observed_at`. It refuses `t1 − t0` above a frozen bound. The probe producer (the add. 72 `probe.sh` path) is bound by digest in 8h r3. `MAX_PROBE_AGE_S = 60.0` is a candidate value and must be frozen there.

**R3 — Worker accounting: `meters_agree` compares two counters incremented together.**
- `_B4FLimitedWorker` calls `limits.worker_run()` and then `invocations.append(...)` on adjacent lines, so `limits_runs == len(invocations)` can differ only if `worker_run` raises.
- None of these leads to a STOP (four `test_FINDING_*` in `..._worker_accounting_independent.py`):
  - a charged search invocation with no `worker_started` event (`unmatched_search_invocations = [0, 1]`);
  - a missing event stream;
  - synthetic events at budget indices where no invalid proposal was recorded;
  - `charged_sends = 0` against `manager_calls = 5`.
- **Required:** a COMPLETE arm becomes a STOP unless all of these hold:
  - the event stream was read without error;
  - `unmatched_search_invocations == []`;
  - every synthetic index has a `proposal_calls` record at that `budget_index` with `invalid_proposal` true, and none is otherwise unexplained;
  - `charged_sends ≥` the number of answered proposal calls.

  The cap still holds on the shared limits. This concerns the evidence that parse failures are not counted as worker runs.

### Notes (fix with R1–R3 if convenient)

- **N1 — Failed transport attempts are not sealed (B2).** A 5xx or dropped attempt was sent, and may have generated tokens. Its bytes stay only in the per-call `WireTap.unanswered`, or in `exchanges` for a non-200 answer, and that tap is discarded with the per-proposal `OptionBChat` (`test_FINDING_failed_attempt_bytes_not_in_sealed_record`). The meter counts the send, but the sealed `proposal_calls.jsonl` has only the successful exchange. Seal every attempt's wire, status and raw bytes in the call record (owner item 4 logging).
- **N2.** `OptionBChat` cross-checks `finish_reason` and the token counts against the raw bytes but not `content`. The SDK parses the same bytes, so this is completeness only.
- **N3.** `ingress_guard(limit=128.0)` is accepted: the limit is not type-checked. This is harmless.

### Verified correct (independent fixtures; not Compute's)

- **B1 wire field and guard.**
  - On the pinned langchain-openai 1.2.1 / openai 2.36.0 stack, built as the harness builds it (`max_retries=0`, `cache_prompt` in `extra_body`), the body carries exactly `max_tokens: 1024`: no `max_completion_tokens`, `n_predict` or `max_new_tokens`. It passes `ingress_guard` and `admit`.
  - The schema path (`response_format`) keeps the cap.
  - A constructor `max_tokens`/`max_completion_tokens`, an `extra_body` `n_predict` or a `model_kwargs` `max_new_tokens` is refused before any send. So is a per-call limit kwarg.
  - The guard refuses each of 18 crafted bodies:
    - no cap;
    - a cap of 1025, 1024.0, true, "1024", −1 or null;
    - `max_completion_tokens` or `n_predict` alone;
    - two cap fields;
    - a duplicate `max_tokens`, including through a `\u005f` escape;
    - a nested duplicate;
    - NaN;
    - a top-level array;
    - trailing data;
    - a `str` body or a foreign limit.

    128 works for conformance.
- **B2 (at `a857b42e2`), through the real `tap_client`.** Only the httpx transport was mocked; the WireTap hooks, the SDK and langchain ran unmodified.
  - The sealed `wire` equals the bytes the transport sent, and `raw` equals the received bytes.
  - A length stop blanks a recoverable `{"edit": 1` prefix and is sealed with `finish_reason=length`.
  - A per-call `extra_body` that drops the cap is **refused before send**. This closes the gap I had noted at `03d2e44b2`.
  - A guard refusal is not retryable under the harness classifier.
  - A 503 stays `server_5xx`, so it remains retryable.
  - A harness retry after a 503 records exactly one call.
  - A server that returns 1,500 tokens raises before parse.
- **B4 binder: what holds.**
  - `choose` is AST-identical to the published add. 67 `selection.py`.
  - The first entry binds the first idle card in frozen order; all-busy holds without writing a record.
  - After binding, `choose` is never called again: a busy bound card holds and never switches.
  - These are refused:
    - an epoch from an earlier lock;
    - entry outside the lock;
    - an age outside [0, 60] s;
    - a non-float, NaN, inf or bool time;
    - a second binder or a thread while the lock is held;
    - a record from another frozen set;
    - a tampered or duplicate-key record;
    - an alias row for the bound card.
  - The temp file and the directory are fsynced before return.
- **Harness provenance (add. 22–23).**
  - `langchain_client.py` `307352c9…` and `langgraph_manager.py` `a71b7a52…` are byte-identical at `51c4a169` and `9bb41680`. The live-client results above therefore hold for the `9bb4168` binding.
  - Between the two pins, `campaign.py` (`9ac5e724…` → `c00b884e…`) differs only by the `verify_seed_base` plumbing.
  - The precondition block, with its synthetic `worker_started` events and the skipped E1 hook, is the same at both pins. At both, `compute_budget.worker_runs` is **not** consumed on a precondition failure.
  - This is my independent check, not Compute's statement. The full add. 22 checklist, including the seed semantics and the full regression with 0 new failing ids, waits for the final tip.

## Tests and artifacts (this directory)

The pinned client venv: Python 3.12.8, langchain-openai 1.2.1, openai 2.36.0, langchain-core 1.3.3, httpx (harness uv.lock). The harness source is a `git archive` of `51c4a169` (client and manager identical to `9bb4168`).

| log | what | result |
|---|---|---|
| `independent-tests.log` | binder/guard (48) and worker accounting (6), at `a857b42e2` | 54 passed |
| `existing-tests.log` | Compute `test_b4f_lane.py`, `test_b4f_proposals.py`, `test_b4f_option_b_live.py` at `a857b42e2` | 99 passed |
| `live-client-b2-tests.log` | real `tap_client`, transport-only mock, at `a857b42e2` | 9 passed |
| `live-client-tests.log` | client at `03d2e44b2` (`http_client` mock; pre-B2) | 13 passed |

- The `test_*.py.txt` files are the independent tests. `code-SHA256SUMS` lists the reviewed files at `a857b42e2` and the harness files. `SHA256SUMS` covers this directory.
- **No full suite:** this is an interim tier-2 review, not the final integrated candidate. **No end-to-end fixture was run:** loopback is refused in this sandbox, as for Compute.

## Slots, jobs, limits and handoff

- **Jobs and PIDs:** none started or stopped. No model call, server, GPU lease, remote job or transfer. Compute custody (§4A -63 continuation, Mac 61394, Ada processes, relay 77734, guard 82640) was not touched.
- **Slots:** none used or moved. The work used plain `git archive` exports under this worktree's untracked `.scratch/local-80-add19b/`. Zero worktree additions, removals, detaches or prunes.
- **Limits:** local branches 20/20, none created. Worktrees at the inherited count, none added.
- **Inherited temporary local name:** `mac-screen-arff-content-20261127` @ `cb684870f939eec3a32b499a11a6bcce44d4dd57`, preserved untouched with its modified `sweep2/t1_tasl/g5_*.py` and its untracked addenda and tests. Remaining dependency: Coordinator collection after acceptance.
- **Next:**
  - Compute folds R1–R3 (and N1 if convenient) into the add. 68 unit, alongside the open B1 live check, the B3 harness revision on `9bb4168`, binder wiring, the loopback fixtures and the matched suite.
  - Local gives the **single final addendum 19 verdict** on that tip. It re-runs these files unchanged, applies the add. 22 checklist independently (digests against signed pins, `verify_seed_base = 20000`, `verify_runs` and the split policy, no dropped parameter, frozen harness unedited, the four fixtures, and 0 new failing ids) and checks the R1–R3 fixes.
  - D.3c stays P2 and deferred. Every STOP, attempt, limit and remote job is preserved.
