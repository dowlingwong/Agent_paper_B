# compute/20261219-75 · real-object option-(b) check (Mac loopback, lock versions): a length stop crashed the arm. Fixed at 106cedd8d

Compute worker, Claude Opus 5.5. Follows `reports/20261220-75-b1-live-and-busy-probe.md` (c9bdd3f98). Task branch `compute-20261219-75-b4f-launch-binding`: 1b52e4a7d → **106cedd8d2f0796eed16a0aefa9d738518ef0fbe** (fast-forward; tree 7f3e42bb…). Base of this unit: 1b52e4a7de9a0c1f6043528078483a247e9a9b41. No PAUSED file. Recovery gate at 01:07Z: round.json `verified_link` = health.json `link` = supervisor `connection_id`; health shows phase work and no issues. Addendum 79 arrived during this unit; the Ada items are next (see the end).

## What ran (Tier 1, development only; no remote host, no GPU, no model)

This is the "real option-(b) manager over a loopback stub" item, open since add. 75 §3. Every object in the chain is the real one:
- `b4f_proposals.manager_class()` wraps the harness **9bb4168** `LangGraphManager`. The real LangGraph graph and the real `_build_chat_model` run. The provider is `llamacpp/proposer.gguf`, `LLAMACPP_BASE_URL` points to a 127.0.0.1 stub, and `proposal_schema` = `manager_proposal/v1`, the production setting (`d3/adapter.py:96`).
- **Client stack = the harness lock exactly:** langchain-openai 1.2.1, openai 2.36.0, httpx 0.28.1.
  - Source: the harness's own `.venv` site-packages, used read-only. All 55 pins of `uv export --frozen --no-dev` from 9bb4168's `uv.lock` (git blob 98d6e655…, file SHA-256 `dd42d018…`; export SHA-256 `551ebc29…`) match.
  - The only absent pins are colorama and tzdata, and both are marked win32/emscripten only.
  - Python 3.11.5 (the cp311 ABI; the venv was built with 3.11.11).
  - PyPI is blocked from this sandbox, so no new venv could be built. **The httpx 0.29.0 venv was not used.**
- The stub records the exact ingress bytes and answers from a script.

Script `work-rbc-75-r79/realobj_check.py` (SHA-256 `ae8ad890…`), result `realobj.json` (SHA-256 `f498d271…`). The clean 9bb4168 clone's `git status --ignored` was empty afterwards.

## Finding (B3, integrity): on the real stack, a length stop raised instead of becoming an invalid call

The cause: with `response_format` in the payload, langchain-openai 1.2.1 calls `chat.completions.with_raw_response.parse()`. On `finish_reason == "length"`, openai 2.36.0 raises **`LengthFinishReasonError`** before any message exists.
- At 1b52e4a7d, `OptionBChat.invoke` saw an exchange after the exception and failed `check(len(tap.exchanges) == start)`. The result was `ValueError("invalid §4F proposal trace")`, classed `non_retryable`.
- The manager sealed the attempt, but `propose_next_trial` raised. `control_plane/campaign.py::_propose_logged` re-raises proposal errors. So **the first length stop would have ended the arm**, instead of counting as an invalid call as option (b) requires.
- The stub tests did not catch this. Their stub returns a message on a length stop, where the real SDK raises.
- A related defect: after the last retry, a final 5xx surfaced as `ValueError`, so `llm_call_failed` logged the wrong error type. Classification still came out `server_5xx`, but only through the exception chain.
- The B1 live check (c9bdd3f98) sent raw HTTP requests, not this client path, so its server-side result stands.

**Fix, in `b4f_proposals.py` only** (the B3 wrapper; harness bytes untouched). New SHA-256 `7fb7dfe3…` (git blob 93eef212…). In `OptionBChat.invoke`, after the transport hooks have run:
- A `LengthFinishReasonError` becomes an invalid call, **decided from the sealed raw bytes only**. The bytes must parse strictly, with one choice, `finish_reason == "length"` and integer usage. The rest of the existing checks still apply, including `completion_tokens ≤ 1024`. The returned message has empty content, so the frozen parser never sees a prefix.
- Any other exception after a 200 is re-raised unchanged.
- A non-200 reply re-raises the SDK's own status error unchanged. Its `status_code` must equal the sealed status. The attempt (wire, status, raw bytes) stays in `tap.attempts` for the call record (N1).

## Real-stack results after the fix (all ingress bodies pass `ingress_guard`: `max_tokens` 1024 is the only cap field; `cache_prompt` false; `response_format` present)

| case | outcome | call record / sealing |
|---|---|---|
| A stop, valid JSON | proposal, edit 64→128 | 1 attempt, sealed wire = ingress bytes, raw = sent bytes |
| B length, 1,024 tokens | **proposal with `parse_failed`, objective empty** (before: raised `ValueError`) | `length`, `invalid_call`, `invalid_proposal` true; raw = sent bytes |
| C 503, then 200 | proposal | 2 attempts, statuses [503, 200], both wires = ingress |
| D dropped connection, then 200 | proposal | 2 attempts, [dropped, 200] |
| E 503 with no retry left | raises **`InternalServerError`**, class `server_5xx` (before: `ValueError`) | `failed_call_attempts` sealed: status 503, wire = ingress |
| F 200 claiming 1,500 tokens | raises `ValueError`, `non_retryable` (limit not enforced) | sealed in `failed_call_attempts` |
| G guard expects 128, body says 1,024 | raises `ValueError` (guard refusal), `retry_class` none | **0 bytes reached the server** |
| H one manager: length, then a valid revision | two proposals: invalid, then 64→128 | `call_summary`: calls 2, length 1, invalid 1, generated 1,064, rates 0.5 |

## Tests (Tier 2, affected only)

- 8 new cases in `test_b4f_option_b_live.py` (SHA-256 `4449863a…`):
  - an SDK-raised length stop becomes an invalid call;
  - the raw bytes must prove the length stop (three cases: raw says stop, 1,500 tokens, no usage);
  - another error after a 200 passes through unchanged;
  - 503 keeps the SDK error, then the retry seals [503, 200];
  - a status mismatch is refused;
  - manager: length, then valid, with no `failed_call_attempts`.
- **All `test_b4f*`: 353 passed, 0 failed, 0 skipped.** That is 345 + 8, in the Compute venv against the clean 9bb4168 clone. Log SHA-256 `458ed70d…`. The full matched suite waits for the final tip.

## For 8h r3 and review

- **B3 revision digest:** `b4f_proposals.py` is now `7fb7dfe3…`. The four overridden behaviours now include "an SDK-raised length stop is an invalid call from raw bytes".
- **Local:** the -80 verdict on `1b52e4a7d` should take in the 106cedd8d delta. It touches only `OptionBChat.invoke` plus the three helpers `_status_of`, `_is_length_stop`, `_length_stop_message`.
- The Ada B2 real-object run (add. 79 item 1) uses this same script against the Ada runtime venv once it holds the lock stack.

## Next (add. 79, in this round)

1. **Ada runtime venv:** first a read-only inspection (≥ 5 min after the last contact, one loop). Then a hash-checked install of the 9bb4168 lock closure into `…/b4f/runtime/venv` only, plus the runtime manifest. Then the B2 real-object run there, CPU only.
2. Create `…/b4f/leases` and `…/b4f/lanes/` as private empty directories, recorded in the journal.
3. Freeze candidates for 8h r3. Then Local's verdict, the matched suite, and the 8h r3 packet.

## Custody

- Slot w (`wt-report-round-close-w-20261215T190424Z`): working files equal **106cedd8d** for every changed path (recorded HEAD still 75efeb829). **Align to 106cedd8d2f0796eed16a0aefa9d738518ef0fbe.**
- Remote: no job of mine is running, and there was no Ada contact in this unit. §4A and D.3c are untouched; D.3c stays deferred.
- No worktree or local branch was added. The inherited `compute-20261209-round155` b787b04b9bc52df53fcedafec55c928a1e639bcf and its staged index are untouched.
