# compute/20261219-75 add. 87 — R12, S2a/S2b/S2c/S3a (inactive)

- Task: `compute/20261219-75` (add. 87, under add. 89 turn-length rule)
- Branch: `compute-20261219-75-b4f-launch-binding`, tip **`e4ee24e5f22a2c0159a075efe7d5bbbef9c620ed`** (parent `03b67c8d3f6f3d955801214b9f6b9ed399c04c13`, tree `df54654d93dfd6914a313b83e161df0afdcc3cb4`)
- Slot: `wt-report-round-close-w-20261215T190424Z` (detached, unchanged HEAD; working tree = new tip; commit built with a private index). No new local branch, no worktree allocated.
- No launch, no remote job, no Ada contact this turn.

## R12 — a refused retry is a retryable transport loss

- `SendReservation.reserve()`:
  - `completed >= CALLS` → `BudgetStop("proposal_send_reservation")` (unchanged; the only BudgetStop), `last_refusal = "calls_exhausted"`.
  - over budget with `open_sends >= 1` (a retry) → **`RefusedRetry`** (a `BaseException`, so the harness bounded retry cannot resend; `stop_class = "transport_loss"`), `refused_retries += 1`, `last_refusal = "retry"`; the refused send is not charged.
  - over budget with `open_sends == 0` → `ValueError` (invariant breach: a first send always fits).
- Sealed: snapshot gains `refused_retries` and `last_refusal`; the failed-call record gains `refused_retry` (True for R12); `call_summary` reports `refused_retries`.
- `arm_executor`: `except P.RefusedRetry` right after `R4.BudgetStop` → `INFRASTRUCTURE_STOP`, `retry_allowed True`, `stop_class transport_loss`, error `ProposerTransportLoss(refused_retry)`. Unit retries stay within the existing attempt limits (no change there).
- `PINNED_EXECUTOR_MODULE_SHA256` = `6bac9e4e1538db60d80ea453459e77dd75af5fcd550ceea0d6438702295d3099` (replaces `c5eed2f9…`).
- **Design residual for the 8h r3 Science recheck:** in the low-slack window (a retry on calls 1–2 never fits; later only with slack ≥ one worst send), a transport loss costs a unit-level retry, not an in-call retry. The joint bound is unchanged.

### Local's add. 19b live-client test — cannot pass unchanged (decision needed, not a code defect)

Run unchanged (sha256 `2d4af0f3…8b3771`) on the pinned harness stack (harness 9bb4168 clone, harness venv site-packages, mocked httpx transport, no network): **7 pass, 2 fail**:
`test_harness_retry_after_5xx_then_success_records_one_call` and `test_FINDING_failed_attempt_bytes_not_in_sealed_record`.
Both build `OptionBChat(llm, sink)` with a fresh reservation and need a **retry on call 1**, which the add. 83 item 3 arithmetic (accepted by Local) never admits. At 03b67c8d3 they failed with `BudgetStop`; at e4ee24e5f they fail with `RefusedRetry` (transport loss, retryable) — which is the R12 behaviour Local specified. Passing them unchanged would require admitting an unpriced retry on call 1, i.e. changing the accepted reservation. Proposed: Local re-baselines these two tests to expect `RefusedRetry` on call 1 (or to construct the chat with a reservation that has slack). Not changed by Compute.

## S2/S3 render conditions — mechanical (production validation and start)

- **S2a:** the only bound tree under the interpreter's venv must be `<venv>/lib/python3.X/site-packages` itself; a subdirectory (alone or beside the root) is refused.
- **S2b:** a Python service `cwd` must be bound as a whole tree in `trees_sha256` and must list exactly the package directory (no stray top-level module); re-hashed at every start by `verify_pins`.
- **S2c:** `child_environment()` builds the child env from `ENV_INHERIT_ALLOWLIST` (PATH, HOME, USER, LOGNAME, LANG, LC_ALL, LC_CTYPE, TZ, TMPDIR, PYTHONDONTWRITEBYTECODE, OMP_NUM_THREADS) + spec env + the bound `CUDA_VISIBLE_DEVICES`. Forbidden names — PYTHONHOME, PYTHONSTARTUP, PYTHONUSERBASE, PYTHONPYCACHEPREFIX, PYTHONEXECUTABLE, PYTHONPLATLIBDIR, PYTHONINSPECT, PYTHONBREAKPOINT, PYTHONSAFEPATH, PYTHONWARNINGS, PYTHONMALLOC, PYTHONVERBOSE, PYTHONCASEOK, PYTHONDEBUG, LD_AUDIT and every `LD_*` / `DYLD_*` — are refused from the spec and from the inherited environment, before any spawn.
- **S3a:** llama-server argv refuses `--model`, `-hf`/`-hfr`/`--hf-*`, `-mu`/`--model-url`, `--lora*`, `-md`/`--model-draft`, `-mv`, `--mmproj*`, `--control-vector*`, `-dr`/`--docker-repo`, `-cv`, the `--flag=value` forms, and any `--model…` prefix; a second `-m` is refused by the single-`-m` rule.

## Tests (Tier 2, affected; Mac, loopback only)

- `r1/tests/test_b4f*.py` on e4ee24e5f content: **506 passed**, 0 failed (483 before + 23 new/updated R12 and S2a–S3a tests), 38.7 s. Harness clone clean after each run.
- Local 19b unchanged: 7 pass, 2 fail (above).
- C4 (matched full suite on the final tip) still open — final tip only.

## Changed-file SHA-256 at e4ee24e5f

```
6bac9e4e1538db60d80ea453459e77dd75af5fcd550ceea0d6438702295d3099  r1/c3/b4f_executor.py
6a58be3c8ffc614139ec4036d2e4c12aad5a89de484e83c6849e088fab44ac0d  r1/c3/b4f_lane_services.py
b96b9b13f73076a088ca299c033188f91de4972058de86ed903e455276933f82  r1/c3/b4f_proposals.py
64c32e764b9355d39246c60846c33558109a97438f4cb7b2fc32416cce1d011c  r1/c3/b4f_runner.py
c91b36d349a992a79f8bac38a10968cca91b56f363cfdce64b24e09fafd3531e  r1/tests/test_b4f_lane_services.py
58308103c96b535b141767e12f234971f6b8b8c2f96b2162bf722676ba914630  r1/tests/test_b4f_option_b_live.py
fa018feb7807420110db91a43580c134322bb21b1bc6ae3661cccd10523ffc72  r1/tests/test_b4f_proposals.py
```

## Health link

This sandbox cannot read the health file: `.work-edits/pbc-compute-20261220/health.json` was not found under the workers directory, and reads in the primary checkout's tools are not permitted. `round.json` `verified_link` = `recovery_link` = the round's connection id. No launch depended on it this turn. Please publish the scoped receipt (add. 89).

## Next (next turn, ≤ 40 min, long runs detached)

1. add. 88 containment (two independent pre-armed paths, whole-tree termination; proofs on Ada under the 5-minute spacing; the health receipt is needed before any Ada contact).
2. Fresh 4 + 40 qualification block, scanned like `scan44`, digest bound in 8h r3.
3. Endpoint paired fixtures; consolidation (add. 83 item 1); C4 on the final tip (detached).
