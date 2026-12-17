# compute/20261217-27 — §4A part 2 progress: scripts adapted, real-worker check (tier 2, NO launch)

for: coordinator / local / science

**PART 2 INCOMPLETE — step 5 waits for `local/20261217-25` on main.** This is a progress handoff on a concrete finding that affects the audit path, not a delivery or acceptance claim.

## Stated before the work

- **Task ID.** `compute/20261217-27` part 2 (P0, tier 2 engineering, NO launch). D.3c stayed P2 and untouched.
- **Pause and holder.** Checked first: `.work-edits/paperbc-flow/PAUSED` absent; `ENABLED` = `76a2b79d-65d0-4c04-a0d3-d6927049c233`; fetched `origin/coord/coordinator:COORDINATOR` names the same holder; fetched `STATE.md` says RUNNING under the explicit owner restart of 16 Dec. No pause blocker.
- **Base SHAs at start.** `origin/main` `a54fc5bd141c1401a8113a9ac267568a8029b27a` (Local -24 merged); `origin/coord/coordinator` `69b572cce459cc7dca29d7fd1de3b5fa33d92409`; `origin/coord/compute` `64069ae887455838ae692f9b0e6e224c079c9cfd`.
- **Next action stated before the work.** Part 2 card points 1–4: adapt `a4_job.py`/scripts to Local -24 changed arguments, add descendant KILL and status to the watchdog, run the real-worker search/fit check on deepthought CPU only, inspect a D.3a Gemma development ledger for `extra.manager.llm_call.seed`, while continuing `compute/20261217-26` item 1 copy. Point 5 waits for Local -25 on main.

## Result (five lines)

- **Point 1 (staging only, not deployed).** `a4_job.py` now accepts the new summary arguments (`--audits`, `--plan`, `--plan-sha256`, `--audit-sums`, `--roster`, `--constants`, `--constants-sha256`, `--pins`, `--out`, `--private-errors`) and defaults roster/constants/constants digest/pins to `/work` root values; the pins `d3.constants.sha256` is the same `4f5f686be8f0210bcb27dfe0968296d68cf54e7266fb72c9038e741163776a93` the summary asks for. Prior-audit reading now accepts absent `audit_records.json` after a hard kill via `audit_fits_state.json` (`fits_started`, `charged_cpu_seconds`, `whole_audit_repeat_used`), validates the two new state fields, passes `prior_audit_repeat_used` to admission and `run_audit_plan`, and `_audit_fits_used` counts the larger of records/state fits per audit dir. New script digests (staging, pending deployment): `a4_job.py` `7fa8f7b1b22bdd1ab5c11b2ca86deac84afc20b5c4f95efe4c2d1c5d210c8d87` (was `0d98818c…`); `scripts/run_blinded_summary.sh` `a1ecb8e44def1da06276a88b5740300477d6cd53968ee7ec34143b8628c59203` (was `72b38578…`, usage comment/arguments updated). All other staging scripts match the accepted digests.
- **Point 2 (staging only).** `scripts/pair_hours_watchdog.py` now sends SIGKILL to every recorded descendant with equal start ticks after the lease-wrapper wait, waits up to 2 s and lists again, records `actions` `KILL_descendant:<pid>`, `descendants_remaining` and `job_descendants_remaining`; `status` is `limit_enforced_with_remaining_processes` if any service **or** descendant remains. New digest `6009ff486bfa5644658a615194a4426b73378bd0aa69242997663bab36eac439` (was `d2395824…`). The planted child case is not yet in the scripted test; it goes in the one scripted run of step 5 as ordered.
- **Point 3 — REAL WORKER CHECK: searches PASS, fits FAIL CLOSED on a production-path defect.** On deepthought, CPU only, no proposer/Kev, main clone `a54fc5bd1`, harness `/ceph/dwong/pbc-20261216-16-a4/harness`, production interpreter `/home/dwong/anaconda3/bin/python3` 3.12.2, engineering seeds 990001–990007 (search) and 990101–990107 (fit), fresh test root `/tmp/pbc-20261217-27-realworker/run1`. **Search run** for all seven tasks through `_SearchLimitWorker` with `LocalWorker` on the start configuration: status `ok`, wall 1.635–3.889 s, child CPU 10.812–14.507 s, **0 survivors** in every case. **Fit** for all seven tasks through `_run_fit_in_group` with `G6.harness_runner` + `G6.audit_config`: all seven returned `kind=error` (`ValueError: STOP: worker interpreter, versions, or package list mismatch`) after 1.227–1.362 s wall, charged CPU 0.492–0.626 s, **0 survivors**; no metric was computed or reported. Cause: `G6.harness_runner(scratch)` passes no `journal_identity`, so `r1.c3.audit.run_config` probes the worker with `expected_worker={}` and refuses; `r1.c3.a4_audit_runner.run_audit_plan` constructs `G6.harness_runner(scratch)` without `expected_worker` (line 869). Thus the production §4A audit path would fail every fit at the interpreter/package identity check before any fit runs. This is an engineering finding for the owner of `r1/c3/a4_audit_runner.py`; I did not change repo code or invent an expected-worker source. Search group behaviour and survivor checks are clean.
- **Point 4 — D.3a / T0 Gemma development ledger.** Ada is reachable; inspected one existing campaign ledger `/data1/zli538/paperb_d3a_20261129/runs/A2__digits_mlp__r0/campaigns/digits_mlp__s6201/ledger.jsonl` (chunk `stage=a`, `arm=A2`, `proposer_expected=gemma4_31b`, development). **22 rows; 20 rows have an integer `extra.manager.llm_call.seed`; 2 rows have no `extra.manager` proposal record** (`decision=skipped`, `worker_mode=control_plane`; they still carry top-level `proposal_summary`/`proposal_rationale`/`patch_hash`/`patch_ref`). Key names and types only: row top-level includes `budget_index` int, `decision` str, `extra` dict, `trial_id` str, `worker_mode` str, `proposal_summary` str, `patch_hash` str, `patch_ref` str; `extra.manager` keys with types are `context_sha256` str, `deterministic_patch` bool, `llm_call` dict, `parse_failed` bool, `raw_proposal_chars` int, `raw_proposal_sha256` str, `schema_version` str, `structured_edit` dict, `worker_memory_context_text` str, `worker_memory_mode` str, `worker_repeated_bad_stats` dict; `llm_call` keys include `seed` int, `parse_ok` bool, `prompt_tokens` int, `completion_tokens` int, `latency_ms` float, `transport_attempts` list, `transport_retry_policy` str. No outcome value was read or reported; the pair check's seed requirement finds an integer seed in 20/22 rows and a missing manager proposal in 2/22, so the check must handle rows without a manager proposal as it already plans for early-ended rows.

## Changed blocker / what happens next

- **Blocker raised now:** the real §4A audit fit path fails closed with the worker identity mismatch above. This affects any formal audit (and the scripted run only if it uses the real `harness_runner`; the previous scripted test used a scripted/fake runner). It needs an owner decision/fix (likely bind the expected worker identity in the audit path or pass it through `G6.harness_runner`), before formal audit use. No experiment, pin, STOP, comparison or limit changed.
- **Next:** when `local/20261217-25` is on main, clone at that commit, build pins, run dry runs, run **one** scripted run with all planted cases including the watchdog descendant child and the Local -24/Local -25 behaviour, update receipts (receipt 3 from the pair check), deploy to `/work/dwong/pbc-20261216-19-a4`, update the table old → new, and report. The fit finding may require a small code fix/card from the coordinator before the formal audit.

## Jobs

| Key (journal intent/submitted) | Host / kind | ID and state | Output |
|---|---|---|---|
| `pbc-20261217-26-kev-copy-a2` | deepthought via worker Mac / tmux | session `pbc-20261217-26-kev-copy-a2`, pane `%46`, pane_pid `27519`; **ACTIVE** (3/27 runs verified at report time) | `/work/dwong/kev-fold-fits-20261217`; log `.rbc-compute-27/copy-a2/copy-a2.log` |
| `pbc-20261217-27-realworker-cpu` | deepthought / tmux | pane `%0`, pid `2790992`; **DONE** rc 0; script sha256 `81e6f00b26a5553889de3e215b613bfa64cbe66d25d3b4087ab7a2571b219bbb` | `/tmp/pbc-20261217-27-realworker/run1`; result sha256 `50b2ff384dfe2912a784c49430680e3daa72c9a6ba0b91a5dc0f5cafd75493c3` |

No HTCondor job. Copy attempt 1 stalled at 681,239,148 bytes / 2 runs after ~17 min; preserved at `/work/dwong/kev-fold-fits-20261217-attempt01-partial` and local `.rbc-compute-27/copy/attempt01/`; old tmux session and source tar stopped. Attempt 2 uses per-run fresh connections, `.incoming`, `sha256sum -c`, atomic move and preserves failed partials under `attempts/`. Source TASL-7 is read-only and unchanged.

## Hashes and evidence

Evidence is under `reports/20261217-27-a4-part2-progress/evidence/` (`SHA256SUMS` there):

| Item | SHA-256 |
|---|---|
| `staging/a4_job.py` | `7fa8f7b1b22bdd1ab5c11b2ca86deac84afc20b5c4f95efe4c2d1c5d210c8d87` |
| `staging/scripts/pair_hours_watchdog.py` | `6009ff486bfa5644658a615194a4426b73378bd0aa69242997663bab36eac439` |
| `staging/scripts/run_blinded_summary.sh` | `a1ecb8e44def1da06276a88b5740300477d6cd53968ee7ec34143b8628c59203` |
| `run_real_worker_27.py` | `81e6f00b26a5553889de3e215b613bfa64cbe66d25d3b4087ab7a2571b219bbb` |
| `realworker-result.json` | `50b2ff384dfe2912a784c49430680e3daa72c9a6ba0b91a5dc0f5cafd75493c3` |
| `realworker.log` | captured alongside result |

## Slots, branches, review

- **Branch/verdict.** Report delivered on `coord/compute` from fetched tip `64069ae887455838ae692f9b0e6e224c079c9cfd`; no new branch or worktree; report slot reused detached after worktree_budget `--check-reuse`. Tier 2 engineering; Coordinator technical acceptance owns acceptance; no Science review, PLAN row, signature, limit or STOP changed. Shared worktrees counted 321/32; local branches observed 21 at report time (none created by this round).
- **Inherited temporary local name.** `compute-20261209-round155` @ `b787b04b9bc52df53fcedafec55c928a1e639bcf` remains in the assigned worker-home worktree with old WIP untouched; remaining dependency: Coordinator collection after acceptance and completion of the active copy job.
