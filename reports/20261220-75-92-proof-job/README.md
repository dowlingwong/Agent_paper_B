# compute/20261219-75 add. 92 item 3: containment proof job on the deployed chain + bound settlement commands

- Task: `compute/20261219-75` (add. 92 item 3; Tier 2, development only)
- Research tip **`0632a5fa8bd7a90793091c5ebbd99d5276d5aee5`** (`compute-20261219-75-b4f-launch-binding`):
  - parent `b8d585d3d` (add. 91/92 CPU parts);
  - tree `7e1dd97c348f0a3578c183e7b6b1706f28def0c8`;
  - fast-forward push only, private index.
- Slot w: detached, HEAD unchanged (75efeb829). Working files equal 0632a5fa8. No new local branch; no worktree allocated.
- Round `24b29045…`; health receipt 0530 (link equals `round.json` `verified_link` / `recovery_link`, phase `work`, `issues []`).
- **No Ada contact this turn. No GPU, card, lease or job.** The CPU dry rehearsal launched last turn (tmux `pbc-20261220-75-r156-rh-b8d585d3d`, PID 1719569, intent and submitted recorded) is due to end at about 06:03Z. It is read in the next turn under a valid receipt, at least 5 minutes after the last contact. It is not duplicated.

## 1. `B4FContainmentProofJob` (`tools/b4f_job_wrapper.py --containment-proof`)

This is the job of one GPU containment proof. It runs the deployed chain, and it is ready for the moment the owner approves the budget.

**Shared with production (the same code):**
- the `ada_lane` placement;
- the lane binder and the C8 marker before the lease;
- lane services started on the bound card inside the lease, with a production-validated spec, for example a minimal cleared GPU context;
- the sealed plan, bound by digest, span and T;
- the external watchdog's spawn environment, which is required when the external path is the one alone;
- the admission record, which must match this plan and its disabled path.

**Specific to proof mode (mechanical):**
- The sealed plan must disable **exactly one** path. `B4FJobWrapper` still refuses every proof-mode plan, so a proof job can never become a production unit, and a production plan is refused here.
- Every useful-work binding is refused: `executor_config`, `executor_config_path`, `roster_row`, `campaign_id`, `budget_state_path`, `weight_gate_inputs`, and a configured card. **There is no runner.**
- With in-job alone, the job arms the `InJobDeadman` on real time, never on a test clock. With external alone, it never arms in-job, so the disabled path stays untouched.
- After acquisition, the job only holds the card until the enabled path terminates the tree at F. Drain, release and billing are the plan's bound `drain_argv` / `release_argv`, run by that path's settlement.
- If the tree is still alive at F + 30 s, the enabled path has failed. The job then records `path_failed`, releases the lane itself (services first, through `LaneSession.release`) and exits non-zero.
- If the bound card is busy at entry, the job records `held`, takes no lease and does no hold.
- The durable record is `<proof_root>/proof_job.json`, with status `armed` → `holding` (UUID, services record) → (`path_failed`).

## 2. Bound settlement commands (`tools/b4f_lane_settle.py`; `b4f_lane_launch.drained` / `settle_release`)

These are the plan's `drain_argv` and `release_argv`. They run after the tree is gone, and the job may be dead.

- **`drain --lane-id L [--wait-s 7]`:**
  - Polls the pinned busy probe (`3085c279…`) until the lane's **bound** card shows no process, no context, no memory above the idle baseline and no utilization.
  - Its own lease still exists at this point, so `leases` is reported but not tested.
  - It refuses before K, and on an unverified or missing row.
  - The 7 s default fits inside the settlement's `DRAIN_S = 10 s` (F + 5 … F + 15).
- **`release --lane-id L --unit-id U [--no-services]`:**
  - Stops the unit's lane services from their durable record (`LS.stop_from_record`).
  - Then, under the binder lock, it journals `release` (`by: containment_settlement`) and drops **exactly** `<uuid>.<lane>`.
  - It refuses, keeping the lease so the card stays busy, in any of these cases:
    - a lease names another unit;
    - there is no lease;
    - a service is not verified stopped;
    - there is no service record without `--no-services`;
    - `--no-services` is given while a record exists.

## Tests (Tier 2)

- New: `r1/tests/test_b4f_proof_job.py`, **9 passed**. It covers:
  - production refuses the proof plan;
  - the proof job refuses a production plan, every useful-work key, a card, a span mismatch and a non-Ada placement;
  - external alone needs the watchdog spawn and the admission;
  - external alone holds the bound card, leaves in-job untouched, and self-releases on `path_failed`;
  - in-job alone arms on the plan digest and F without the external path;
  - held on a busy card;
  - drain idle vs busy;
  - release refusals, then the exact release;
  - `settle_release` refuses with a live service.
- Affected suites: `test_b4f_lane_launch.py`, `test_b4f_containment.py`.
- **Full b4f suite at 0632a5fa8: 536 passed, 0 failed** (70 s; 9bb4168 harness clone clean after the run). The earlier 527 plus the 9 new tests.

## Not yet done (next units)

1. **Read the Ada CPU dry rehearsal result** (≥ 06:03Z, valid receipt, ≥ 5 min spacing): `status`, `run.log`, `out/summary.json`.
2. **The proof launcher for the GPU proofs** (no GPU use until the owner decides):
   - It renders per proof: plan(span, `disabled_path`, `job_argv` = wrapper `--containment-proof`, `drain_argv` / `release_argv` = `b4f_lane_settle.py`), a hold-service spec, the external watchdog, `admit(production=False)`, and the receipt bundle (code digests, config, placement, identities, sealed deadline, billing).
   - One proof at a time, on the same GPU.
   - A Mac end-to-end run of the chain needs test-root overrides of the production lane paths. **Coordinator choice:** (a) a test-only entry that is never on the Ada path (recommended), or (b) none, with the first end-to-end run being the first Ada proof.
3. The paired endpoint fixtures (add. 88 item 5), the consolidation (block digest `7da15791…`), and C4 detached on the final tip.
4. Still open with the Coordinator: the C12 cwd/RUNPATH rule and the sidecar torch runtime; whether to wire the user scope as an extra fence.

## Changed research files at 0632a5fa8 (sha256)

```
191879e2b51ab9355f697dbea3ad7a3ec49b8835b70016c304e8294fdde16e2a  tools/b4f_job_wrapper.py
c4e6ef0e38a394145b8cbbf1c0fe3e341a1f2164e2356d610f4dc5bbe94ee239  tools/b4f_lane_settle.py
a95eb26c61d9f26d1713332ca6ae6d24ca05718d057d172d4e4b0b514ad6059c  r1/c3/b4f_lane_launch.py
32a81935f50ebfdc3b679ccb896f9c97f072872ec40a0e6b2fb2414739ad7653  r1/tests/test_b4f_proof_job.py
```

## Inherited local names

None created. Slot w stays detached at 75efeb829, with working files equal to 0632a5fa8.
