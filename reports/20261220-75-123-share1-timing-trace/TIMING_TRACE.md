# §4F timing trace across the four arms (compute/20261219-75 add. 123, item 1)

For Science request `20261220-4f-share1-timing-sensitivity`, under owner directive B4F-SHARE-1. CPU reading only.

## Code read

- **Research code:** branch `compute-20261219-75-b4f-launch-binding`.
  - Line numbers are at the current tip **`21dfb92d855151d34904294229c5020db6444153`**, the code any later stage binds.
  - The 8h r3 pin is `232e8b6f4120ab8c354eb37fffdbbae4701656c1`.
  - Of the files below, only `b4f_executor.py`, `b4f_runner.py` and `b4f_proposals.py` changed between the two. Where a line moved, the pin line is given as "pin L".
  - `a4_campaign_runner.py`, `b4f_guards.py`, `d3_sidecar.py`, `control.py`, `serve.py` and `d3/adapter.py` are byte-identical at both commits.
  - `b4f_containment.py` exists only at the tip (add. 88 onward).
- **Harness:** `9bb416805175149eb87b71f28d77530572aa4bce`. Paths are given as `H:` under `src/autoresearch/`.
- **Arms** (`b4f_executor.py` `_build_arm_object`, L700–789; pin L649–738):

  | Arm | Controller | GPU dependence |
  |---|---|---|
  | **K** | Kev-Decision forecasts through the loopback sidecar | proposer + sidecar |
  | **P** | Kev-Pred forecasts through the loopback sidecar | proposer + sidecar |
  | **X** | History-only model, in-process, no sidecar | proposer only |
  | **L** | fitted LADDER rule, local | proposer only |

  - All four share the scripted harness loop, the proposer (llama-server, option (b)), the worker and the audit.
  - The proposer runs on the GPU for every arm; the K/P sidecar model runs on the GPU only for K and P. X and L have no GPU dependence of their own.
  - The seven primary tasks' training scripts (`nodes/*/train.py`, `benchmark.py`) import no torch or CUDA. Search runs and audit fits are CPU scikit-learn work, so a GPU co-tenant cannot OOM a worker; host CPU or memory contention can still slow or fail one.

**Definitions.**
- *Effective decision budget* = the calls, tokens, runs and forecasts an arm actually gets before something ends it.
- *Scoring* = the audited terminal endpoint per arm: `final_config_sha256`, then 10 audit gains, then the K−P paired gain.

## A · Things that are count-based (slowdown cannot change them)

| # | Item | Where | Value | Slowdown/co-tenant → budget? | → scoring? |
|---|---|---|---|---|---|
| A1 | Worker-run cap, manager-call cap, forecast cap per arm | `b4f_guards.py` `B4FCampaignLimits` L1568–1594; charged by `b4f_executor.py` `_B4FLimitedPrior/Manager/Worker` L476, L491, L520 (pin L425, L440, L469) | runs 20, manager calls 80, forecasts 80 | No: counts only | No |
| A2 | Executor `BudgetGuard` | `b4f_executor.py` L1304–1309 (pin L1252–1257) → `a4_campaign_runner.py` `BudgetGuard` L196–264 | `charged_runs` 20, `manager_requests` 80; **no `pair_hours`, no `deadline_monotonic`** | No. `check()` tests time only when `deadline` or `max_hours` is set (L246–255); §4F sets neither | No |
| A3 | Harness `ComputeBudget` | `control.py` `c3_budgets` L351–363 → `H: control_plane/budget.py` L58–83 | `max_worker_runs=W=20`, `max_llm_calls=80`; **`max_worker_seconds` not set (None)** | No | No |
| A4 | Proposal token limit 1,024 (option (b)) | `b4f_proposals.py` `LIMIT` L12, `OptionBChat` L415+, ingress guard | `max_tokens` 1,024; a length stop = one invalid call, no edit/worker/retry | No: count and token based | No |
| A5 | Per-arm send reservation (tip only, add. 83/87) | `b4f_proposals.py` `SendReservation` L60–118, `WORST_SEND_NS` L33, `ARM_BUDGET_NS` L35 | modelled ns from token counts (`send_cost_ns`), **not wall clock** | No for first sends. A *retry* (after a transport loss) needs slack, and is refused as `RefusedRetry` → `INFRASTRUCTURE_STOP` (`b4f_executor.py` L1336) | Indirect: see B3 |
| A6 | Harness transport retry | `H: llm/transport_retry.py` L35–36, L97–117 | 3 attempts, back-off 2/4 s; **timeouts are never retried** (L108–109); retries resend the same seed | No: retries are free (the call cap is charged once, `H: control_plane/campaign.py` L1439) | No |
| A7 | Controller inputs | `control.py` `_llm_calls_left` L102–104; the arms read only `llm_calls_remaining` | `H: budget.py` L113–116 also exposes `worker_seconds_used/remaining` in the view | No arm controller reads the seconds fields. They enter `control_decision.input_hash` (`H: control_plane/controller.py` L101–119), so hashes differ between runs (see E1) | No |
| A8 | Audit CPU charge | `b4f_executor.py` L1750; `b4f_guards.py` L917–921, L1499–1504 | each fit is **charged at the fixed ceiling 9.2136 s**, not at measured time | No | No |
| A9 | Seeds, prompt memory, truncation | `H: manager/langgraph_manager.py` L55–71 (seed = SHA-256 of campaign, index, repetition, revision); `H: memory/summarizer.py` L137–197 (full history, no window; `rationale_max_tokens=None`); `cache_prompt` forced false (`H: llm/providers.py` L52–59) | — | No | No |
| A10 | Keep rule, metrics, audit gains | `H: decision.py` L36–132 (metric-only); node scripts carry no wall-clock budget | — | — | No: the scored metric is not time-based. `H: evaluation/metrics.py` L87, L108 `total_wall_clock_seconds` and `gain_per_hour` are time-based but are not §4F endpoints |

## B · Wall-clock limits that can end an arm or a start

| # | Item | Where | Value | Trigger under slowdown / co-tenant | Effect on effective budget | Effect on scoring | Arm symmetry |
|---|---|---|---|---|---|---|---|
| B1 | Search-run limit, parent side | `a4_campaign_runner.py` `_SearchLimitWorker` L407–758 (`WorkerLimitHit` L81); wired at `b4f_executor.py` L817 (pin L766) | **600 s** per search or verify run, `time.monotonic` in the parent; kills the process group; a late success also counts as a hit | Any one training run whose wall time exceeds 600 s (host CPU contention; not the GPU, since the workers are CPU) | Arm ends at that run: `STOP` / `limit_hit`, `retry_allowed` False (`b4f_executor.py` L1330); `limit_hit` is a **scientific** STOP class (`a4_campaign_runner.py` L67–71) | That arm's endpoint goes **MISSING**. The other arms run and are audited (fixture `run_limit_*`) | Same rule for all arms. Exposure depends on per-arm run lengths |
| B2 | Search-run limit, child side | `b4f_executor.py` L812 (pin L761) → `H: worker/local_worker.py` L97, L298, L308–311 | 600 s subprocess timeout → `success=False` → charged `FAILED_INVALID` run | Shadowed by B1: the parent timer starts first, so B1 fires first in practice | (charged failed run, if it ever fired first) | (would change that arm's trajectory) | Same |
| B3 | Proposer request timeout | `H: llm/langchain_client.py` L172–199 passes **no `timeout`**, `max_retries=0`. The limit is the OpenAI SDK default, believed 600 s total / 5 s connect. **Not verified in the pinned runtime this turn** (openai 2.36.0 is not in the Mac compute venv); verify read-only before reliance. llama-server's own limits also apply | ~600 s per request | A stalled or very slow decode (GPU co-tenant on the proposer card). Not retried (A6) | The campaign raises: `_propose_logged` (`H: campaign.py` L338–359) re-raises → `classify_proposer_transport_loss` (`a4_campaign_runner.py` L829–863) → arm `INFRASTRUCTURE_STOP`, `service_lost`, `retry_allowed` True (`b4f_executor.py` L1351+). No call charged | That arm's endpoint is MISSING for this attempt. The unit is `interrupted`; a retry is a new attempt under the attempt limits | Same rule. All arms share the proposer |
| B4 | Proposer 5xx / OOM in llama-server | `H: transport_retry.py` L114–116 (`server_5xx` retried ×3); tip `SendReservation` retry rule (A5) | 3 tries, 2 s and 4 s apart | An OOM or crash of the proposer under GPU co-tenancy | Persistent → `INFRASTRUCTURE_STOP` (as B3) or `RefusedRetry` → `INFRASTRUCTURE_STOP`/`transport_loss` | as B3 | Same |
| B5 | Sidecar wait (K, P) | `d3_sidecar.py` `D3SidecarPrior._exchange` L136–172; `poll_s` from `b4f_executor.py` L722 (default 0.02 s) | **No read time limit** (R1-NO-TIMEOUT); connect guard 10 s (L60); a progress record every `poll_s` while waiting | A slow forecast | None: the call is waited for, and the forecast is unchanged (fixture `stall_*`) | None | K/P only, but harmless |
| B6 | Sidecar error answer (K, P) | `d3_sidecar.py` L178–201 (non-200 → fallback prior); `serve.py` L248–249 (any loader exception → 500) | — | **A CUDA OOM in the K/P model** under co-tenancy → HTTP 500 | The forecast comes from the A1 fallback prior: the decision input changes | **The per-campaign fallback rule** (`b4f_executor.py` `_evaluate_fallback_rule` L1117; `b4f_contracts.py` `B4FFallbackRule.THRESHOLD = 0.01` L454) → one fallback in ≤ 80 forecasts is > 1 % → arm `STOP` / `fallback_stop` (L1369), endpoint MISSING (fixture `sidecar_oom_K/P`) | **Asymmetric: only K and P have this exposure** |
| B7 | Sidecar connection loss | `d3_sidecar.py` L168–169 → `SidecarLost` | — | Sidecar process killed (e.g. OOM-killed) | Arm `INFRASTRUCTURE_STOP`, `retry_allowed` True (`b4f_executor.py` L1344) | Endpoint MISSING for the attempt | K/P only |
| B8 | **Unit deadline (U_max watchdog)** | `b4f_guards.py` `U_MAX_GPU_H = 1.0` L37, `UNIT_DEADLINE_CARD_SECONDS` L49, `watchdog` L767–830 (trigger L784); runner `heartbeat_once` before each arm and before the audit, `b4f_runner.py` L1077–1110 (pin L1072–1105) | **3,600 held card-seconds per admission unit** (four arms + audit) | Held card-seconds = wall time on the held card, so a uniformly slower start reaches 3,600 s earlier | Before the next arm or the audit: `budget_stop_held_card_seconds_deadline`. **Later arms in the roster order never run, and the audit never runs** | **The whole start loses every audit endpoint, completed arms included** (fixtures `umax_slowdown_x1.5/x3.0`) | Order-dependent for search, but **symmetric for scoring** (all four endpoints missing). The arm orders are balanced over a 24-permutation cycle (`b4f_roster.py` L213–232) |
| B9 | Telemetry gap / invalid telemetry | `b4f_guards.py` `TELEMETRY_MAX_GAP_S = 30` L70; `counted_card_seconds` L679–765 | gap > 30 s → *uncertain*, counted = observed + gap (L755). A stamp before the start, in the future beyond 2 s, or an undercount → invalid → **immediate stop** (L784, L791) | A monitoring gap (probe stalls) | Gap: none directly, but conservative seconds bring B8 forward. Invalid: as B8 now | Gap: none (fixture `monitoring_gap_31s`). Invalid: whole start unscored (fixture `monitoring_invalid`) | Symmetric at the start level |
| B10 | In-job kill deadline F (containment) | `b4f_containment.py` L1–8, `plan` L120–129 (tip only) | `F = t0 + 4 + T`, `F + 21 ≤ t0 + R`; the sealed plan is immutable | Any span whose useful work runs past T | Everything still running at F is killed (TERM at F, KILL ≤ F+5) | As B8: the remaining arms and the audit are lost; partial arms have no terminal (in production; not exercised by the fixtures) | Order-dependent truncation; scoring symmetric only if a partial start is dropped as a whole (see the delta list) |
| B11 | Pre-work checks with timeouts | `b4f_executor.py` L125 (harness git, 120 s); L1535 (audit environment probe, 60 s) | — | Very slow host | Refusal before work (`B4FHarnessRefusal` / zero-fit `environment_refusal`, retryable) | None (no outcome) | Same |

**Envelope against B8.** The 8h r3 quote prices a four-arm unit at **24,489 s (×1.00) to 30,604 s (×1.25)** (`reports/20261220-75-81-8h-r3/8h-r3.md` §7). The runner's unit deadline is **3,600 s** (`b4f_guards.py` L37, L49; inherited from the 19 Dec stage record). At the priced envelope, B8 binds after the first arm on every start, so with this constant a slowdown is not even needed to truncate. This is a reconciliation item in the delta list (D1), and Science should know it before classifying production.

## C · Monitoring and the dead-man (no decision input)

| # | Item | Where | Note |
|---|---|---|---|
| C1 | Runner monitor loop | `b4f_runner.py` `start_monitor` L994 (5 s); `heartbeat` L971 | Feeds B8 and B9 only |
| C2 | Independent dead-man release | `b4f_guards.py` L103 onward, poll ≤ 1 s, release ≤ 55 s after detection | Releases the card after a missed heartbeat. That ends the unit as in B8 |
| C3 | Occupancy monitor (inactive) | `b4f_occupancy.py` (tip; inactive, not wired) | Rev 3 rule: foreign occupancy → whole-span invalid → campaign STOP (`MISSING_DATA_RULE_DRAFT` rev 3 items 2 and 5). Under B4F-SHARE-1 this must change for shared stages (delta list) |

## D · What a co-tenant can change, by arm

| Path | K | P | L | X |
|---|---|---|---|---|
| Uniform latency on proposer, sidecar and worker (×1.5, ×3) | none | none | none | none |
| Stalled proposer call below the SDK timeout; stalled sidecar forecast | none | none | none | none |
| Proposer timeout / 5xx after retries / OOM (shared proposer) | arm INFRA_STOP | same | same | same |
| Search run > 600 s (host contention) | arm STOP limit_hit | same | same | same |
| Worker failure (host OOM) inside the limit | charged failed run, trajectory changes | same | same | same |
| **Sidecar OOM (GPU)** | **arm STOP fallback_stop** | **same** | not exposed | not exposed |
| Sidecar process lost | arm INFRA_STOP | same | not exposed | not exposed |
| Slowdown past U_max (3,600 s) or F | later arms in this start's order not run; **no audit for any arm** | | | |
| Monitoring gap > 30 s | uncertain seconds counted; otherwise none | | | |
| Invalid telemetry | unit stop; later arms not run; **no audit for any arm** | | | |

## E · Recorded timing (never a decision input)

- **E1.** Ledger rows carry `timestamp_start/end` and `wall_clock_seconds`. The events carry timestamps and `sidecar_waiting` records, and the control view carries `worker_seconds_used`.
  - The consequence: `ledger_sha256`, `final_snapshot_sha256` and `control_decision.input_hash` **differ between two identical runs** (fixture `base_repeat`).
  - Any "identical ledger transitions" comparison must therefore use the timing-stripped decision fields, as the fixture does (`decisions_sha256`, `actions_sha256`). The full-record digests cannot serve.
- **E2.** `Forecast.latency_s` and `sidecar_compute_s` are recorded with each K/P forecast (`d3_sidecar.py` L196–197) and are not read by any decision.
