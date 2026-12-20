# compute/20261219-75 addenda 73–74 · harness binding for §4F: 9bb4168, not 51c4a169 · progress, inactive

Compute worker, Claude Opus 5.5. Queue `coord/coordinator` c9b7ee6e9 (add. 72–74 read). Task tip unchanged at **a857b42e2dc2d4daadd85d29092639acdaf86a7f** (reports/20261220-75-71-b2-b4-lane-binder.md). No launch, lease, GPU, model call, stop, retry or remote submission; journal unchanged. **This session has not been reloaded yet**: local port binding is still refused (`PermissionError: [Errno 1]`), so the post-reload checks (loopback, Ada hostname, `nvidia-smi`) are not done and are not claimed.

## Correction to my earlier reports

`fce34cda8` and `e1f07f2fe` attributed the 4 `test_b4f_executor`/`test_b4f_endpoint` errors to the sandbox refusing port binding. That is what stops them **here**. But the owner's loopback run (add. 73) shows that, once ports work, they fail with `verify_seed_base` against harness 51c4a169. Every test number in those two reports was run against the **wrong harness snapshot**, 51c4a169, inherited from the add. 68 work directory.

## Item 1: the binding (confirmed)

- **`run_real_campaign`, manager and client all come from one harness root per process.** `r1/harness.py` reads `AR_HARNESS_ROOT`. The §4F executor loads the D.3 manifest through `A.load_manifest`. That call requires `harness_commit == HARNESS_PIN = 9bb416805175149eb87b71f28d77530572aa4bce` (`r1/c3/d3/adapter.py:81,202`). The rule behind it is R1-D3-VERIFY-SEED: `verify_seed_base = 20000`, `verify_runs = 2`, `verify_split_policy = vary` (`adapter.py:17`; reports/20261127-14-g1-adapter-and-g6.md). Those settings stay exactly as signed.
- **51c4a169 is the D.3c route-1 launch harness, not a §4F pin.** See reports/20261214-10-g6-2 and `ADDENDUM_D3C_20261214G.md` (`R1-D3C-ROUTE1-SUPERSESSION`).
- **The composition across the two revisions.** I exported 9bb4168 with `git archive` to `.compute-supervisor/work-rbc-75-add71/harness-9bb41680` and compared file digests:

  | file | 51c4a169 | 9bb4168 |
  |---|---|---|
  | `llm/langchain_client.py` | `307352c9…` | `307352c9…` (identical) |
  | `manager/langgraph_manager.py` | `a71b7a52…` | `a71b7a52…` (identical) |
  | `control_plane/campaign.py` | `9ac5e724…` | `c00b884e94573636059cddfc07bac7f64e439e36c81ba8a5bd26fd2cda3ad7cc` |

  The add. 62 client and manager digests therefore hold for 9bb4168 unchanged. **§4F composition: harness 9bb4168 bytes, unmodified, with the Paper B overlays on top.**
- **What I could not find.** I did not locate a signed 8g or 8h record that names the harness commit explicitly. The binding is enforced in code, by the manifest field. **8h r3 must name 9bb4168 and the three digests above.**
- **Gap (new, concrete).** The §4F path never calls `adapter.check_harness` (checkout commit and clean state) on the root it actually imports. The manifest field says 9bb4168 whatever `AR_HARNESS_ROOT` points to. That is how the fixtures ran on 51c4a169 until a keyword argument mismatch stopped them.
  - **Proposed for the B3 revision:** on the launch path, check the imported root's commit, that it is clean, and the three file digests. Refuse otherwise.
  - This changes executor bytes and moves the pin. I have **not** made the change yet, so Local and Science see it first.

## Items 2–3: tests at a857b42e2 on 9bb4168 (this sandbox)

- **All `test_b4f*`, against harness 9bb41680 (`OMP`/`OPENBLAS = 1`):** 206 passed, 4 errors. The errors are the same four fixtures, which **cannot start here** because loopback is refused.
  - So B1, B2 and B4 pass on the correct harness.
  - The four fixtures' terminals, `ended_on`, `worker_accounting` and `proposal_calls` evidence still need a run with loopback. The owner's 151/151 at 75efeb829 predates B2 and B4.
  - Log: `work-rbc-75-add71/h9-focused.log`.
- **Matched full suite on 9bb4168:** not run. It goes on the final code, after B3.

## Item 4: B3 as a separate revision (prepared, not yet a packet)

**Harness bytes.** 9bb4168 is unchanged. The B3 lines are at `campaign.py:1529–1546` (worker events around `_precondition_failure_result`), the same place as in 51c4a169.

**Paper B overlays, every overridden behaviour:**
- `B4FOptionBManager(LangGraphManager)`:
  - `__init__`: refuses an injected LLM;
  - `_resolve_llm`: wraps the client in `OptionBChat`;
  - `propose_next_trial`: binds the call record; an invalid call becomes `parse_failed`.
- `limit_chat_model`, `tap_client`, `WireTap` and `OptionBChat`: the client body, the transport and the reply checks (B1, B2).
- The outer `_B4FLimitedWorker` and the terminal `worker_accounting` / `proposal_calls`: the parent-side meter (203b9292c).

**Two open questions:**
- **Harness byte change.** I see no fix that needs one: synthetic events are separated by budget index, and invocations come from the meter. That claim can only be confirmed by the four fixtures with loopback.
- **E1 bypass.** Not yet shown to be neutralised Paper B-side. Same dependency.

## Next

After the reload, in order:
1. Loopback, slot w and Ada read-only checks (add. 73).
2. The four fixtures on 9bb4168 with the B3 evidence.
3. The `check_harness` guard, if accepted.
4. The matched full suite on 9bb4168.
5. The B1 live and real-object checks.
6. The 8h r3 packet.

Slot w: working files = a857b42e2, recorded HEAD 75efeb829, which I cannot move from this sandbox. No worktree or local branch was added.
