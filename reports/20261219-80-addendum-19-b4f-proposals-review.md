# local/20261219-80 addendum 19 part 1 — option-(b) proposal contract and lane binding at `bf8522c1a` (tier 2; CPU only)

for: coordinator / compute / science

## Stated before the work

- **Task ID.** `local/20261219-80` addendum 19 (tier 2; Mac CPU only; synthetic fixtures and a mock HTTP transport; no model, server, GPU, study data, protected read or Compute production edit). Successor Local session (Claude Opus 5.5) after the addendum 20 handoff; addendum 21 released the holds and set the order 18 (delivered at `28314ae40`) → 19.
- **Pause and holder.** `.work-edits/paperbc-flow/PAUSED` absent before work and before delivery; `ENABLED` = `76a2b79d-65d0-4c04-a0d3-d6927049c233`, which matches `COORDINATOR`; `STATE.md` RUNNING.
- **Base SHAs.** Reviewed `compute-20261219-75-b4f-launch-binding` @ `bf8522c1a209a6abab77cc7cad76600e38aa87f7` (the add. 19 start point; Compute -75 add. 68 **not yet pushed**: the branch tip is unchanged at delivery). Selection function from `coord/compute` `e2ac237e735e84a46c8c4dd89db6cbb0d0f61aa8` `reports/20261219-75-67/selection.py`. At delivery: `origin/main` `034b1556130db911437293a8224c0042faf62c81`, `origin/coord/coordinator` `ef501f7facc584a16487cd44453a5dc40cd8fda7`, `origin/coord/local` `28314ae40ca5e264502fe844e6238f339724fe96`.
- **Why part 1 now.** Items 2–3 (the live client cap, `finish_reason` in the manager, worker accounting) are what Compute -75 add. 68 is implementing. Finding B1 below changes *how* the explicit cap has to be passed, so it is delivered before Compute freezes add. 68 (R1-BC-CONTINUOUS-DISPATCH). The final single verdict follows on the add. 68 tip.
- **Next action stated before the work.** Check `b4f_proposals.py` (4bd4224b…) against owner option (b) and the Science ruling `BC_WIDE_CASE_ESTIMAND_R1` item 3, probe the live path with the pinned client, check `selection.py`, write independent tests, and give a verdict at this tip.

## Verdict at `bf8522c1a`

**NOT ACCEPT (part 1). Four blockers (B1–B4).** The CPU contract in `b4f_proposals.py` is correct on its own terms: 1,024 at serialisation and byte-exact admission; length stops suppressed before parsing; no partial edit and no worker; an 80-call cap; seal, tamper, reorder, drop and extra-row detection; explicit denominators. It is not yet an enforcement of the live path. The selection function is a correct pure rule, but the once-only binding and the stale-receipt hold are not in code. This grants no launch, qualification, calibration or read.

### Blockers

**B1 — The pinned client never sends `max_tokens`, but admission demands exactly `max_tokens`.**
- With the pinned `langchain-openai` 1.2.1 / `openai` 2.36.0, `ChatOpenAI(max_tokens=1024)` puts **`"max_completion_tokens": 1024`** on the wire and no `max_tokens`. `ChatOpenAI.max_tokens` is aliased to `max_completion_tokens`, and `_get_request_payload` renames the key (`langchain_openai/chat_models/base.py:3280,3337`).
- `serialize` refuses `max_completion_tokens`, and `admit` requires the bytes of `serialize`. So the add. 68 instruction implemented literally, as an explicit `max_tokens` on `ChatOpenAI`, gives one of two failures:
  - admission refuses every live proposal (attack A: `REFUSED`); or
  - a guard that reads only `body["max_tokens"]` passes an uncapped request (attack B: the bf8522c1a harness wire has no cap field, and the naive guard `PASSES`).
- **Required.**
  1. Choose the field that goes on the wire. `extra_body={"max_tokens": 1024}` emits `max_tokens` (probe case 3). Alternatively, render and admit `max_completion_tokens` and change `serialize`/`admit` to match.
  2. The server guard must refuse a request with:
     - no cap;
     - any of `max_tokens`, `max_completion_tokens` or `n_predict` ≠ 1,024;
     - more than one cap field;
     - duplicate keys.
  3. One **live CPU or server check** that llama-server at `620d2225c` honours the chosen field, using a prompt that forces a long output: `completion_tokens ≤ 1024` and `finish_reason == "length"`. I could not verify this, because no llama.cpp source or server was used here. The 128-token cap for the conformance calls needs the same field check.

**B2 — Admission and replay check a self-rendered `wire`, not the bytes that were sent.**
- Each sealed row's `wire` is written by the recorder. `replay` compares it with `serialize(render(i))`, but nothing ties it to the HTTP body that the transport sent.
- Attack C: the actual sent body has no cap (sha `b9bfd26b…`); the recorded row carries `serialize(render(0))` (sha `a64eebf8…`); the response stops at 700 tokens. `replay` **passes**. The `y ≤ 1024` check catches only runs where the uncapped server actually ran past 1,024.
- "Raw replay" covers only half of each exchange: the response is sealed as parsed JSON with a self-reported `body_truncated`, not as raw body bytes.
- **Required.**
  - Take `wire` from the transport, through an httpx request hook or the server-ingress record, and run `admit` on those bytes before sending.
  - Seal the raw response body bytes, and have `replay` parse them itself.

**B3 — The live path is not yet wired (expected; this is Compute -75 add. 68 items 1–2).** Confirmed against the pinned harness bytes:
- `langchain_client._build_chat_model` passes no cap, so the wire has no cap field.
- `LangGraphManager._generate_proposal` reads only `.content` and never reads `response_metadata["finish_reason"]`. Attack D: a length-stopped `'{"edit": 1}'` reaches the parser, and `finish_reason='length'` was available.
- `campaign.py:1535-1547` emits `worker_started`/`worker_finished` for `parse_failed` or precondition failures without `run_trial`, and before the E1 snapshot hook.

The fix will be re-checked on the add. 68 tip. **Required tests:**
- length → no parse, no edit and no worker event, with the call counted;
- worker events and charged sends taken only from the independent meter;
- the initial E1 not bypassed;
- `failed_invalid` mapping kept.

**B4 — Lane binding: "bound once before K, never recomputed" and "hold on a stale receipt" are not enforced by any code.**
- `choose()` has no observation-time, lock or nonce input. A receipt of any age selects (`test_FINDING_stale_receipt…`).
- A second call with `first_k=True, bound=None` re-selects a different card (`test_FINDING_once_only_binding…`: first `5`, then `6`).
- `first_k` and `bound` are caller assertions, and no binder exists on the task branch.
- **Required, on the task branch with tests, before 8h r3 binds it:** a stateful binder that, under the exclusive lock:
  - derives `first_k` from the absence of the durable record;
  - refuses to call `choose` when a record exists;
  - fsyncs the record and its directory before acquisition;
  - revalidates before first use;
  - refuses a probe older than a frozen maximum age or from another lock epoch;
  - refuses a record whose UUID is not in the frozen ordered set.

### Verified correct at this tip (independent fixtures; not Compute's)

- **Serialisation.**
  - `LIMIT == 1024`.
  - Only a template with frozen `max_tokens == 4096` is accepted.
  - `max_completion_tokens`, `n_predict` and `max_new_tokens` are refused, as are `stream=True` and `n≠1`.
  - The other fields survive unchanged, and the template is not mutated.
- **Admission.** Byte-exact. These variants are all refused:
  - `str` instead of bytes;
  - a cap of 1,025, 4,096 or 1024.0;
  - a renamed cap key;
  - a duplicate `max_tokens` where the last value wins;
  - an extra `n_predict`;
  - added whitespace or re-ordered keys;
  - another call's template.
- **Length stops.** `validate` is never called for parseable, truncated, empty or garbage content. A context-clamp length stop below 1,024 is still a length stop and invalid. A `stop` is parsed exactly once.
- **Response refusals.** All of these are refused:
  - y > 1,024, so a server that ignores the cap is caught at replay;
  - y = 0, x = 0, or x + y > 32,768;
  - bool or float token counts, or a mismatched `total_tokens`;
  - `content_filter`, `tool_calls` or a `None` finish_reason;
  - `None` content;
  - status 500;
  - a truncated or `None` `body_truncated`;
  - two choices.
- **Replay.**
  - The counters are exact on a mixed trace: 5 calls, 2 length, 3 invalid, with explicit `calls` denominators.
  - No arm identity is emitted.
  - Length rows are not parsed.
  - A length row that carries an edit or `worker=True`, an invalid row with a worker, a non-bool worker, a recorded edit that differs from the raw content, and an index gap are all refused, even with a matching seal.
  - Tampered usage, a dropped length call, an unsealed extra row (a free retry) and swapped rows are all refused.
  - 81 calls are refused; 80 length stops give 81,920 generated tokens with `length_rate = 1.0`.
  - A campaign with 0 calls gives `None` rates.
  - Call counts of −1, True, 1.0, "1" and 81 are refused.
- **Selection.**
  - The frozen order is 5, 6, 7, 4.
  - A busy value in any one of the five fields skips that card.
  - When all cards are busy, it holds without choosing.
  - A busy bound card holds rather than switching, even when others are idle.
  - These are refused: unbound continuation, re-selection after binding, a bound UUID outside the frozen set, non-bool `first_k`, a bad set shape, aliases, a non-True `mapping_verified`, None, bool, negative, float or string probe values.
  - A missing receipt or probe field fails closed with `KeyError`.

### Non-blocking notes (fix with B1–B4 if convenient)

- N1. Missing keys raise `KeyError` or `TypeError` rather than `ValueError`, in both modules. This fails closed, but the caller's hold path must treat every exception as a hold.
- N2. `invalid` includes `length`: a length stop counts as an invalid call, as the owner ruled. The owner item 4 logging should state this and also report non-length invalid calls separately.
- N3. `replay` gives per-campaign counters. The blinded per-arm aggregation with explicit denominators (owner item 4) is not on the branch yet, so bind it in 8h r3.
- N4. `serialize` accepts a template `max_tokens` of `4096.0`. This is harmless, because the value is replaced.
- N5. `worker` is checked only on invalid rows. Valid-row worker accounting must come from the independent meter (B3).

## Tests, branches and artifacts

- **Review branch (remote only):** `local-20261219-80-addendum-19-b4f-proposals-review` @ **`ef5865b0f0f4181f64e58d7e6751ab4869e29343`**. Its parent is `bf8522c1a`, and it adds only `r1/tests/test_local_80_addendum_19_b4f_proposals_independent.py`. The commit was built with git plumbing and pushed without force; the advertised SHA was verified.
- **Independent proposal tests:** **64 passed**, exit 0, from a clean export of `ef5865b0f` (`independent-tests.log`). Compute's unchanged `r1/tests/test_b4f_proposals.py`: **9 passed** (`existing-tests.log`).
- **Independent selection tests:** `test_local_80_addendum_19_lane_selection_independent.py` (artifact here, because the selection function is a report file and not on the task branch): **32 passed** (`selection-tests.log`). Compute's `selection.py` self-test also passes.
- **Live-path attack:** `live_path_attack.py.txt`, run with the pinned langchain-openai 1.2.1, openai 2.36.0, langchain-core 1.3.3 and httpx 0.29.0 on Python 3.12.8. It uses a mock httpx transport and no network (`live-path-attack.log`: A REFUSED, B naive guard PASSES, C replay PASSES, D length content reaches the parser).
- **No full suite:** this is a tier-2 review, not a final integrated release candidate.
- **Hashes:** `code-SHA256SUMS`:
  - `b4f_proposals.py` `4bd4224b…`
  - `selection.py` `6cfd1191…`
  - pinned harness `campaign.py` `c00b884e…`, `langgraph_manager.py` `a71b7a52…` and `langchain_client.py` `307352c9…`
  - `langchain_openai/chat_models/base.py` `ab8a9290…`
- **Integrity:** `SHA256SUMS` covers the artifacts.

## Slots, jobs, limits and handoff

- **Jobs/PIDs:** none started or stopped. No model call, server, GPU lease, remote job or transfer. Compute custody (§4A -63 continuation, Mac 61394, Ada processes, relay 77734, guard 82640) was not touched.
- **Slots:**
  - `--check-reuse` passed for the released code slot `.scratch/gate-wrapper-recovery-20261213` (`2b6f14be7…`). The sandbox refuses writes to another worktree's git metadata, so the slot was **not moved** and stays at `2b6f14be7…`, released and clean.
  - The work used plain file exports under this worktree's untracked `.scratch/local-80-add19/` (not a worktree).
  - Both commits were built with `hash-object`/`mktree`/`commit-tree`.
  - Zero worktree additions, removals, detaches or prunes.
- **Limits:** worktrees **281/32** (inherited, full; none added); local branches **20/20** (none created).
- **Inherited temporary local name:** `mac-screen-arff-content-20261127` @ `cb684870f939eec3a32b499a11a6bcce44d4dd57`, preserved untouched with its modified `sweep2/t1_tasl/g5_*.py` and untracked addenda and tests. Remaining dependency: Coordinator collection after acceptance.
- **Next:**
  - Compute folds B1, B2 and B4 into -75 add. 68 alongside B3.
  - Local re-checks the add. 68 tip on the same review branch: the live client field, the guard, the manager `finish_reason`, worker accounting, the transport-captured wire, the raw response seal and the stateful binder. Local then gives the single addendum 19 verdict.
  - D.3c stays P2 and deferred. Every STOP, attempt, limit and remote job is preserved.
