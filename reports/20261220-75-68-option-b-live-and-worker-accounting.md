# compute/20261219-75 addendum 68 (+71) · live option (b) and worker accounting · progress, inactive

Successor (Claude Opus 5.5 High). Queue coord/coordinator 3f4c353aa (add. 71 read). Main 034b1556130db911437293a8224c0042faf62c81. Receipt of the 23:32 owner decision and 23:33 correction stands (35e673786, 4f24e66cc). No launch, acquisition, lease, GPU use, model call, stop, retry or remote submission. Journal unchanged: no intent recorded, because nothing was submitted.

## Tip

`compute-20261219-75-b4f-launch-binding` bf8522c1a → **203b9292cb6f1546fe76039588e0e177b9308403** (fast-forward, no force). Changed files:

| file | SHA-256 |
|---|---|
| r1/c3/b4f_proposals.py | 9a2e0e44369e8196d7b5787fe3e02972f9dafdb033ad4f9b2875b6036d8a503a |
| r1/c3/b4f_executor.py | ae158f3f9090632b4c21bbdefe853e9d423c926b7c57ff8caebe55b16f0cb3cb |
| r1/c3/b4f_runner.py | e66ecaa98b0c0591735869f90a5d178cd4c9280149f664168d41ea265f3462a0 |
| r1/tests/test_b4f_option_b_live.py (new) | 3cbffb614759546893633c36e86b6f814fcf91024edaf17d3d4223be938d523e |

The analysis bytes are unchanged: `r1/c3/b4f_analysis.py` is not touched, so `526d2aec…` still holds. `PINNED_EXECUTOR_MODULE_SHA256` moves from 41d68e8b… (8e, now historical) to ae158f3f… as the **8h r3 candidate**. This follows the stage-record update practice at 8e. Local's add. 18 ACCEPT was given for executor 41d68e8b; the executor change is in scope for the add. 19 verdict.

## Done

**Item 1 / B1 (part) / B3 (client and manager).**
- `limit_chat_model` puts `max_tokens: 1024` into `extra_body`, so the wire key is `max_tokens` whatever the field alias. This matches Local's B1 probe. The constructor field `max_tokens` is not used, because with langchain-openai 1.2.1 it would send `max_completion_tokens`.
- It refuses any existing `max_tokens`, `max_completion_tokens` or `n_predict` in the field, in `model_kwargs` or in `extra_body`. `cache_prompt` is kept.
- `OptionBChat` does the following:
  - Any non-`stop` ending returns empty content, so the frozen parser cannot recover a partial `{…}` prefix. A `length` ending is an invalid call.
  - A response without usage, or with more than 1,024 completion tokens, raises before any parse. That is the live evidence that the cap was not honoured.
- `B4FOptionBManager` is a subclass of the pinned harness `LangGraphManager` at 51c4a169. Its client and manager hashes match add. 62: 307352c9…/a71b7a52….
  - It binds `finish_reason`, the prompt and completion tokens, the length flag and the invalid flag into `extra.llm_call`.
  - An invalid call becomes `parse_failed`. That gives PROPOSAL_PRECONDITION_FAILED, so the `failed_invalid` mapping is kept.
  - Injected LLMs are refused.
- `call_summary` gives, per arm, the token use and the length, invalid-call and invalid-proposal rates. The denominator is "proposal calls answered by the proposer". There is no outcome data, so blinding holds.
- `arm_executor` now defaults to `option_b_manager`; before, it used `adapter._manager`. If a `manager_factory` hook is bound, it overrides this default; production must not bind one, and 8h r3 should state that.
- Where 1,024 applies: proposal calls and E1 revisions of all four arms. Conformance stays at 128 (`b4f_ada8h`, unchanged). Refits and the controller stay at 4,096.

**Item 2 / B3 (meter): a real defect, found and fixed.**
- **The defect.** `_B4FLimitedWorker` was wrapped *inside* `R4._SearchLimitWorker`, which forks each run. The 20-run charge happened in the child. `_apply_state` then replaced the worker's `_limits` with a pickled copy. As a result, the shared `B4FCampaignLimits` (the terminal `limits`) reported **runs 0**. The cap itself still held, but on the copy.
- **Reproduced at bf8522c1a:** the shared limits counted runs 0, while the copy counted 3.
- **The fix.** `_B4FLimitedWorker` now wraps the fork wrapper from outside. The charge and an invocation record (search with `budget_index`, or verify) happen in the parent.
- **The terminal** gains `worker_accounting`:
  - invocations by kind;
  - `limits_runs`;
  - `manager_calls`;
  - `charged_sends` from the `_BudgetedManager` meter, transport attempts included;
  - the `worker_started` events, split into real and synthetic (precondition or recheck) by budget index.

  It also gains `proposal_calls`: a sealed `proposal_calls.jsonl` with its SHA-256 and the summary.
- If the meters disagree, a COMPLETE arm becomes a STOP (`worker_accounting`).

## Tests (Tier 2)

The tests ran in `compute/.venv` (Python 3.12.8) against a `git archive` snapshot of the harness at 51c4a1695ad04b2a0bf87f3bc017d9ffffc59b09. Logs are in `.compute-supervisor/work-rbc-75-add68/`.

- **New tests:** 17/17 pass. They cover:
  - the wire body;
  - refusal of other limits;
  - the over-limit and missing-usage raises;
  - a length stop through the real pinned `_validate_proposal`, on the schema and free paths, including a recoverable `{…}` prefix;
  - the `_BudgetedManager` composition;
  - the parent-side charge across the real fork;
  - the synthetic-event accounting.
- **All `test_b4f*` files:** 133 passed, 4 errors. The base bf8522c1a gave 116 passed and the same 4 errors. Those are the `test_b4f_executor`/`test_b4f_endpoint` end-to-end fixtures: the sandbox refuses local port binding, so the sidecars cannot start. **These end-to-end fixtures, which exercise the new accounting on a full arm, still need a run with port binding allowed.**
- **Full `r1/tests`, final code** (`new-full-ids.txt` 44dec9e2…): 6,706 passed, 372 failed, 38 errors.
- **Base:** I ran it from an exported tree, not a git checkout (582 ids, 4a7d69bb…), so the git-dependent tests differ. Three ids fail only on the new run: `test_t1_tasl_{g1bx_launch,g4b,xc3}::test_launches_from_the_launch_commit_only`. Their error is a non-fast-forward push of the detached task HEAD onto a clone's `main` (git ancestry). They do not touch §4F code. **This is not a matched checkout-vs-checkout suite.** The add. 68 item 4 matched suite still needs a git-checkout base, compared with 4d9d45256 (190 ids).

## Not done in this unit (open; from add. 68 and add. 71)

- **B1 server guard.** A standalone ingress guard: no cap, a cap other than 1,024, more than one cap field, or duplicate keys are each refused. Next, CPU.
- **B1 live check.** llama-server at 620d2225c must honour `max_tokens` (≤1,024 with `length`; likewise 128). **Blocked in this sandbox:** local port binding is refused and SSH credentials are hidden. It needs a host with the CPU build: Mac outside the sandbox, or Ada CPU.
- **B2 sent bytes.** Take the wire from the transport (an httpx request hook), `admit` it before sending, seal the raw response bytes, and let `replay` parse them. The venv has no langchain_openai/httpx, so only stubs can be run here.
- **B3 harness `campaign.py`.** No worker events on parse or precondition failure, and no E1 bypass. This is code in the pinned harness 51c4a169, which **this sandbox cannot write** (`~/Documents/autoresearch_harness` is outside the writable roots). It needs either a harness commit and a new harness pin, or an author or Coordinator decision that the Paper B-side accounting above (synthetic events separated, invocations from the meter) satisfies B3. **This needs a decision.**
- **B4 lane binder.** Stateful binder with tests. Next, CPU.
- **Item 3 Ada inventory (`probe.sh`).** Blocked here: no SSH in this sandbox. No absence is inferred, and nothing is promoted.
- **Item 4.** The 8h r3 packet comes after B1–B4 and Local's add. 19 verdict.

## Custody (unchanged, not re-read; no SSH in this sandbox)

- §4A continuation on deepthought2, Mac relay 77734 and space guard 82640: as in reports/20261219-75-69-custody.md and the Coordinator receipt at 23:45.
- Mac D.3c comparison 61394: let it finish (D.3c DEFERRED).
- HTCondor: no job submitted by me.

## Slots and local names

- **Slot w** `.compute-supervisor/wt-report-round-close-w-20261215T190424Z`. Its working files equal 203b9292c. Its recorded HEAD stays at bf8522c1a, because this sandbox cannot write that worktree's git metadata (HEAD and index). The commit was built with a private index. Owner or Coordinator: `git -C <slot w> checkout --detach 203b9292cb6f1546fe76039588e0e177b9308403` makes it clean. Keep it for the remaining items.
- **Slot x** at 8db7b3b1d: held for 61394.
- No worktree or local branch was added.
- Inherited `compute-20261209-round155` b787b04b9bc52df53fcedafec55c928a1e639bcf, with its index (984 staged entries), is preserved untouched.

## Next

1. B1 ingress guard and B4 binder on slot w (CPU).
2. B2 transport hook (stubs).
3. A B3 decision on the harness.
4. Port-enabled end-to-end fixtures.
5. Matched git-checkout suite.
6. B1 live check and Ada inventory, both needing a host outside this sandbox.
7. The 8h r3 packet.

Review: Local -80 add. 19 final verdict pending on the completed unit.
