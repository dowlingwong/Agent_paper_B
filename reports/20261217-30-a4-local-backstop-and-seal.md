# compute/20261217-30 — §4A host-local backstop and sealed summary input (tier 2, NO launch)

for: coordinator / science

## Stated before the work

- **Task ID.** `compute/20261217-30` items A and B (point 4 host-local pair-hour backstop; point 2 sealed audit summary input). Tier 2 engineering, **NO launch**; D.3c stayed P2 and untouched.
- **Pause and holder.** Checked first: `.work-edits/paperbc-flow/PAUSED` absent; `ENABLED` = `76a2b79d-65d0-4c04-a0d3-d6927049c233`; `origin/coord/coordinator:COORDINATOR` names the same holder; fetched `STATE.md` says RUNNING under the explicit owner restart of 16 Dec. No pause blocker.
- **Base SHAs at start.** `origin/main` `64cbf9c989e0921486aa7584237c2a365b1794ba`; `origin/coord/coordinator` `68e6673572359ea7666c91b54af4ed8f7daa8b10` (during the round to `08ea27178065f15a731890000f4d71618e8ec955`; v5 code commit for item C = `5efb54ba6998dc420552e0ed0076bb0aa68ffec0`); `origin/coord/compute` `e8cc643efdef7fde403e64c10c6a68895e939297`. No `r1/c3` file changed.
- **Next action stated before the work.** Implement A (local watchdog copy/state, 600 s reserve, second backstop with allocation token, direct group kills, survivor policy) and B (`audit-seal.json` from the audit job; `summary` requires `--audit-seal-commit COMMIT:PATH`, checks all digests and rebuilds final configs from sealed campaign ledgers), test the planted cases, then report A/B without waiting for C.

## Result (five lines)

- **A implemented and PASS on all planted fake-service cases.** `scripts/start_services.sh` copies the watchdog, its helper/interpreter needs and local allocation state into an owner-only `/dev/shm` (or `/tmp`) directory before starting services; it starts the watchdog and an independent backstop, records both in `service-records`, writes the random `A4_ALLOCATION_TOKEN` for services and the token file for the launcher scripts. Default reserve 600 s; jobs TERM <=30 s then KILL; services TERM <=60 s then KILL process groups directly; default step sum 130 s < 600 s. At deadline the watchdog reads only local state and `/proc`; records are written locally first and copied to the root in a bounded child. The backstop matches only same-owner token processes with equal start ticks, kills on watchdog death/30 s heartbeat staleness (and the reserve fallback), and kills a frozen watchdog by its recorded pid/ticks. Survivors stay open and return `status=survivors`, non-zero.
- **A test evidence.** `a_test.py` PASS (33 checks, `a_result.json`): normal start/stop + 4 records + token env + private local dir; service ignoring TERM; hanging `stop_services.sh`; durable root unavailable during deadline; watchdog SIGKILL; watchdog SIGSTOP; token descendant in its own session ignoring TERM; backstop killed refuses new start (`_require_running_services`); foreign process without token survives. Time from deadline to last process: 0.81–1.76 s against a 3.0 s test reserve.
- **B implemented and PASS through `cmd_summary`.** `cmd_audit` now ends with `audit/<job_id>/audit-seal.json` (digests only: audit records, SHA256SUMS, plan raw+canonical, forecast-digest file, constants; no value). `a4_job.py summary` requires `--audit-seal-commit COMMIT:PATH` contained in `origin/coord/coordinator`, checks all sealed digests/constants/pins, and rebuilds each plan row's final configuration from the sealed campaign `ledger.jsonl` + last `keeps/keep-<run>.json`; all mismatches return fixed `STOP: audit_seal_refused` with no output file.
- **B test evidence.** `b_test.py` and `b_integration.py` PASS (`b_unit_result.txt`, `b_result.json`: 6 checks): untouched audit accepted; changed final metric/delta/Y with new SHA256SUMS refused; substituted plan with own correct digest and one wrong final configuration refused (both old seal and matching new seal/rebuild); constants replaced refused; local-only commit refused. Every refusal rc 2, no output file.
- **deepthought2 verification for -27 now complete.** Attempt 23 at `2026-12-17T03:40:39Z` verified `src` HEAD `1f57819631e07cd12033944f55b080d846f3c295`, all 20 pinned digests, root entries, and `launch_wrapper.py verify` (controller and worker ok). Evidence added under `reports/20261217-27-a4-final-deploy/evidence/deepthought2-verified/`.

## Changed files and digests

| File | SHA-256 |
|---|---|
| `a4_job.py` | `41f577c604ed35d4060943e750d42ac2a18f90238e27832c90a8441eb91c0d92` |
| `scripts/start_services.sh` | `c9eb3b362ed01230a644da1a143c0f8543ed8e34242e7a7b0673e26e1e16ecfe` |
| `scripts/stop_services.sh` | `e11039888209eb048f4665849e57f4b42a5b8d8c64ce8b63d619cf6029619dc1` |
| `scripts/pair_hours_watchdog.py` | `80c9d40e11f3468f25b1284a8687d4b95cbaa85ff9e50a079a5a75e1d05b92db` |
| `scripts/allocation_backstop.py` | `2e7545f4ad652734686e6c8146e72091cafadb17e31c87cf59266734e8c8267f` |
| `scripts/allocation_common.py` | `05230c4e930f9c544cfef9b5b8c86cc10bd6db3afda6adc11bde9564579ca25d` |
| `scripts/run_blinded_summary.sh` | `a9be1e6df98c19b3672a6bfcb1040f02c3796a471853dc9067d13c2f0ae28c23` |
| `scripts/start_first_pair.sh`, `start_continuation.sh`, `resume_after_stop.sh`, `run_audit.sh`, `make_publication_list.sh` | token export added; digests in `evidence/SHA256SUMS` |
| Evidence sources/tests/results | `reports/20261217-30-a4-local-backstop-and-seal/evidence/SHA256SUMS` |

**Audit seal schema** (`paperb_a4_audit_seal/v1`): fields `job_id`, `created_utc`, `audit_records_path=out/audit_records.json`, `audit_records_bytes`, `audit_records_sha256`, `audit_sums_path=out/SHA256SUMS`, `audit_sums_bytes`, `audit_sums_sha256`, `audit_plan_path=audit-plan.json`, `audit_plan_bytes`, `audit_plan_sha256`, `audit_plan_canonical_sha256`, `forecast_digests_commit`, `forecast_digests_path`, `forecast_digests_sha256`, `constants_path`, `constants_sha256`, `note`; no audit value.

## Jobs, changed blockers, next

| Key (journal intent/submitted) | Host / kind | ID and state | Output |
|---|---|---|---|
| `pbc-20261217-27-d2-verify-a1` | deepthought2 / tmux (worker Mac) | session `pbc-20261217-27-d2-verify-a1`, pane `%50`; **VERIFIED** attempt 23 at `03:40:39Z` | `.rbc-compute-27/part2/d2-verify-a1/result.json`; copied to -27 evidence |
| `pbc-20261217-26-kev-copy-a3` | worker Mac tmux relay TASL-7 -> deepthought | session active; 21/27 run directories verified at `03:35Z` | `/work/dwong/kev-fold-fits-20261217/runs` |

- **Next.** Item C at Coordinator commit `5efb54ba6998dc420552e0ed0076bb0aa68ffec0`: build pins/dry runs/staging, update the scripted rehearsal for v5 and the new scripts/backstop/audit-seal, run it with the real `harness_runner`, deploy to `pbc-20261216-19-a4` (old files kept), receipts <=12,000 chars compact, and re-check digests/wrapper on deepthought2 (one attempt per 15 min while `/work` was intermittent; it answered at 03:40Z). Full suite belongs to the v5 code candidate, not duplicated here.
- **Tier 2 / review.** Coordinator technical acceptance owns acceptance; no Science review, PLAN row, signature, limit, comparison or STOP changed. D.3c remains P2 and untouched.

## Slots, local name, queue

- **Branch / slot.** Report delivered on `coord/compute` from fetched tip `e8cc643efdef7fde403e64c10c6a68895e939297` (fast-forward, no force). Report slot `/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-report-round-close-z-20261215T204536Z` reused detached at that tip after `worktree_budget.py --check-reuse` passed; no new branch or worktree. Local branches 20/20; shared worktrees 321/32 (additions frozen).
- **Inherited temporary local name.** `compute-20261209-round155` @ `b787b04b9bc52df53fcedafec55c928a1e639bcf` remains in the assigned worker-home worktree with its old WIP untouched; remaining dependency: Coordinator collection after acceptance/publication and completion of the active copy job `pbc-20261217-26-kev-copy-a3`.
