# §4F timing trace to the Science item 1 standard · compute -75 add. 124 item 1

This extends the add. 123 trace (`reports/20261220-75-123-share1-timing-trace/TIMING_TRACE.md`, rows A1–A10,
B1–B11, C, D, E) to the ruling `B4F_SHARE1_TIMING_SENSITIVITY_SCIENCE_RULING.md` item 1. CPU reading and CPU
fixtures only.
- **Code:** task tip `5d415d16d`. The code files are byte-identical to `21dfb92d8`; only tests were added.
- **Harness:** `9bb4168`.
- **Client stack:** the pinned lock (langchain-openai 1.2.1, openai 2.36.0, httpx 0.28.1).

## 0 · Correction to add. 123 (B3): the proposer request has **no timeout**

Add. 123 B3 said the proposer request limit was "the OpenAI SDK default, believed 600 s". **That is wrong.**
- The harness builds `ChatOpenAI` with `max_retries=0` and no `timeout` (`H: llm/langchain_client.py` L174–189).
- langchain-openai 1.2.1 passes `timeout=self.request_timeout`, which is `None`, **explicitly** to `openai.OpenAI`
  (`chat_models/base.py` L1179).
- In openai 2.36.0, `is_given(None)` is true, so the SDK default `Timeout(600, connect=5)` is not applied
  (`_base_client.py` L881–892). The client timeout is `None`, and httpx treats a per-request timeout of
  `{connect, read, write, pool: None}` as no timeout.

Verified on the real objects (`timeout_probe.py` → `timeout_probe.out`; no network):

| Field | Value |
|---|---|
| `llm.request_timeout` | `None` |
| `root_client.timeout` | `None` (SDK default `Timeout(connect=5.0, read=600, …)` **not** used) |
| `root_client.max_retries` | 0 |
| httpx client timeout | `Timeout(timeout=None)` |
| per-request timeout extension | `{'connect': None, 'read': None, 'write': None, 'pool': None}` |

- **Consequence.** A stalled proposer send never ends by itself, and the `APITimeoutError` path of B3 cannot occur.
  The call ends only when a higher deadline releases the unit:
  - the U_max watchdog's stop hook, which stops the lane services so the connection drops; the arm then ends
    `INFRASTRUCTURE_STOP` / `service_lost`. Fixture `r2_hang_P5_ended_by_umax`;
  - or containment F.
- **Server side.** llama-server's own `--timeout` is not bound in any spec, and it is a socket read/write timeout,
  not a bound on a whole request. Not verified for build `7a946565`.
- The add. 123 timeout fixtures (`proposer_timeout_*`) remain valid only as the classification of a timeout
  *if* one were configured.

## 1 · Deadline ladder, per arm

| Level | Mechanism (code) | Value / clock | K | P | L | X | Ending when it fires |
|---|---|---|---|---|---|---|---|
| **Request: proposer** | none on the client (§0) | unbounded | ✓ | ✓ | ✓ | ✓ | only via the unit or global level |
| **Request: sidecar forecast** | `d3_sidecar.py` `_exchange` L136–172; connect guard L60 | no read limit (R1-NO-TIMEOUT); connect 10 s | ✓ | ✓ | — | — | none; waited for (`stall_*`) |
| **Retry** | `H: transport_retry.py` L35–36, L97–117; `SendReservation.reserve` (`b4f_proposals.py` L83–97) | 3 attempts for connection loss and 5xx, back-off 2 s and 4 s (wall); every retry needs reservation slack (modelled, §4) | ✓ | ✓ | ✓ | ✓ | exhausted → `INFRASTRUCTURE_STOP`/`service_lost` (`r2_http5xx_exhausted_*`); refused → `INFRASTRUCTURE_STOP`/`transport_loss` (`r2_refused_retry_*`) |
| **Worker** | `a4_campaign_runner.py` `_SearchLimitWorker` L407–758, `SEARCH_RUN_LIMIT_S` L56; child `H: local_worker.py` L97, L298 | 600 s per run (parent monotonic; the child's 600 s is shadowed) | ✓ | ✓ | ✓ | ✓ | `STOP`/`limit_hit`, no retry; a late success is also a hit (`r2_run_limit_boundary_*`) |
| **Manager** | `BudgetGuard` L196–264 (no `deadline`, no `max_hours`); `ComputeBudget` (`max_worker_seconds` None) | **none in wall time**; only counts and the modelled reservation | ✓ | ✓ | ✓ | ✓ | — |
| **Unit (U_max)** | `b4f_guards.py` watchdog L767–830, trigger L784 (`card_seconds + 1e-9 >= 3,600`, inclusive); driven by the wrapper heartbeat loop (`b4f_job_wrapper.py` L455–466, every 2 s), the runner monitor (`b4f_runner.py` L994, 5 s) and `heartbeat_once` before each arm and before the audit (L1077–1110) | 3,600 held card-seconds per admission unit | ✓ | ✓ | ✓ | ✓ | **Between arms:** later arms not run, no audit for any arm (`umax_slowdown_*`, `r2_umax_boundary_at`). **Inside an arm:** the stop hook `_default_stop_hook` L750 releases the unit and the services, and the running arm ends `INFRASTRUCTURE_STOP` (`r2_hang_P5_ended_by_umax`) |
| **Liveness (independent dead-man)** | `b4f_guards.py` `DETECTION_LATENCY_S = 5.0` L39, release bound L42; the dead-man is fed by every heartbeat | heartbeat age > 5 s → the card is released independently of the runner | start-level | | | | the unit stops `independent_deadman_release`: later arms not run, no audit (`r2_deadman_missed_heartbeat_P`). In production the wrapper's 2 s heartbeat thread keeps it fed, so it fires only if that thread stalls, e.g. under host CPU starvation |
| **Telemetry** | `b4f_guards.py` L70, L744–755 | gap **> 30 s** (strict) → uncertain, counted conservatively; invalid → immediate stop | start-level | | | | gap: none (`r2_gap_boundary_29.9/30.1`); invalid: as U_max |
| **Global** | containment `F = t0 + 4 + T` (`b4f_containment.py`); the watchdog's balance reserve (L785–786); attempt limits | sealed per span | ✓ | ✓ | ✓ | ✓ | everything alive at F is killed; partial arms have no terminal |

- **Order matters.** The arms run serially in the roster order. Each level above the arm ends the running arm
  and removes every later arm of the start.
- **Fairness.** The 24-permutation arm-order cycle (`b4f_roster.py` L213–232) balances that exposure across
  starts. It does not make a single start's endings symmetric.
- **D1 is still open.** The coded U_max of 3,600 s is far below the priced four-arm unit of 24,489–30,604 s
  (add. 123 D1).

## 2 · Attempted versus answered call caps

| Cap | Charged | Counts | Code |
|---|---|---|---|
| Manager calls 80 | **before** the call (attempted) | every `propose_next_trial`, E1 revisions included | `b4f_executor.py` `_B4FLimitedManager` L491–506 → `B4FCampaignLimits` (`b4f_guards.py` L1568–1594) |
| Harness `max_llm_calls` 80 | once per logical call; transport retries are free | answered or failed | `control.py` `c3_budgets` L351–363; `H: campaign.py` L1439 |
| Send reservation | each **send** (retries included) at the worst case, re-charged at the actual cost when answered | `completed` = answered + abandoned ≤ 80; the 81st call → `BudgetStop("proposal_send_reservation")` | `b4f_proposals.py` L60–119 |
| Forecasts 80 (K, P) | before the forecast (attempted) | each sidecar forecast | `_B4FLimitedPrior` L476–488 |
| Worker runs 20 | in the parent, before the fork | search and verification runs | `_B4FLimitedWorker` L520 |

- **The reported denominator** is attempted calls = answered + failed (`call_summary` L590–655, prediction r5 §2).
  It is reported with:
  - failed-call sends, refusals before any send and refused retries, each separately;
  - HTTP error sends and dropped sends;
  - length stops and invalid proposals over the attempted calls.
- **A length stop** is an answered, charged, invalid call: no partial edit, no worker, no free retry
  (`OptionBChat.invoke` L461–495).
- **No surviving arm can differ in opportunities for a timing reason.** An unanswered call never lets the arm go
  on: a transport loss, exhausted retries or a refused retry ends the arm as `INFRASTRUCTURE_STOP`. So in every
  arm that continues, attempted = answered. Its opportunity sequence (the budget indices) is the same count-based
  sequence at any speed (fixtures: `opportunities` unchanged in every surviving arm).

## 3 · Worker limits, truncation, terminal persistence, audit admission

- **Worker limits.** 20 runs and the 600 s run limit, as in §1. A worker failure inside the limit (e.g. a host
  OOM) is a **charged** `failed_invalid` run that changes that arm's trajectory (`worker_oom_*`).
- **Truncation**, at four levels:
  1. **Proposal:** a length stop at 1,024 gives an invalid call (above). The 1,024 bound is checked on the wire
     (`ingress_guard` L139, the response check L480), and `x + y ≤ 32,768` in `SendReservation.answered` L101.
  2. **Arm:** an arm ends on a cap, `worker_runs` (20) or `llm_call_cap` (80). **Both endings are
     audit-eligible.**
  3. **Start:** U_max, invalid telemetry or F removes every later arm and the audit (§1).
  4. **Prompt memory:** none; the summarizer keeps the full history (add. 123 A9).
- **Terminal persistence.**
  - `proposal_calls.jsonl`, `proposal_failed_attempts.jsonl` and `history.jsonl` are written and `fsync`ed
    (`b4f_executor.py` L1376–1423).
  - **`terminal.json` is written by `_atomic_json` (L623–629): a rename, without `fsync` of the file or the
    directory.** A process kill (F, OOM-kill) leaves it intact, because the page cache survives. A host crash
    right after the rename could lose it. The arm would then read as `MISSING_ENDPOINT` ("invalid search
    terminal"), not as a wrong score. That is a durability gap, not a timing path (delta **D10**).
  - The consumer boundary holds a seal digest per arm terminal, and the audit refuses a terminal whose digest
    differs (L1784–1797).
- **Audit admission** (`b4f_analysis.eligible_terminal` L231–251; `audit_executor` L1784–1830). The terminal must
  satisfy all of these:
  - `ended_on` ∈ {`worker_runs`, `llm_call_cap`} and `cap_stop` is true;
  - status `COMPLETE`, or `STOP` with `stop_class == ended_on`;
  - the endpoint is not `MISSING` and there is no `early_final_error`;
  - the seal and the final-snapshot digest match.

  **Every timing-driven ending is ineligible:** `limit_hit`, `INFRASTRUCTURE_STOP`, `fallback_stop`,
  `budget_stop`. Its endpoint goes `MISSING`. The audit runs only if the unit was not stopped (`b4f_runner.py`
  L1104). So a unit stop removes all four audits, which is symmetric at the start level. An arm-level stop
  removes only that arm's endpoint.

## 4 · The joint token/time bound (short outputs and failed sends included)

- **Model** (8h r3 quote; `b4f_proposals.py` L15–35), in seconds: `t = 0.301912·n + 0.0013584·X + 0.028934645·Y`,
  for n sends, X prompt tokens and Y generated tokens.
- **The per-send bound.** Decode costs more than prompt, so with `x + y ≤ 32,768` and `y ≤ 1,024`, the worst send
  is x = 31,744, y = 1,024: **W = 73.052038080 s**. The arm budget is **80·W = 5,844.163 s**. That equals the priced
  arm (X ≤ 2,539,520, Y ≤ 81,920).
- **The reservation's invariant:** `spent + W·(calls not yet started) ≤ 80·W`.
  - Every send is charged W before it leaves.
  - **An answered send** is re-charged at its actual cost. A **short output** therefore leaves slack.
  - **A failed send keeps W**, and an abandoned call still counts as completed.
  - A first send always fits. **A retry fits only on slack** from earlier answered calls that cost less than W.
    Otherwise it is refused (`RefusedRetry` → `INFRASTRUCTURE_STOP`).
- **Fixture `r2_joint_token_time_bound`** shows:
  - all worst-case calls: the budget is exactly used and a retry is refused;
  - short outputs (x 8,000, y 200, 16.956 s each): the retry is admitted;
  - a failed first send kept at W: the later retry is still admitted, with 81 sends in total;
  - length stops: these are answered calls at y = 1,024;
  - the 81st call: `BudgetStop`, never a send.

  The same prefix with wall time between the steps gives identical outcomes. `b4f_proposals.py` has no clock
  input (AST check).
- **What it does not bound.** The bound is **modelled time from token counts**, not wall time. Tokens are hard-
  bounded (y ≤ 1,024 on the wire; x + y ≤ 32,768). Wall time per send is unbounded (§0) and per run limited to
  600 s. The only wall bounds on an arm are U_max and F.
- **Science's stress number.** Four serial arms at ×1.5 of the modelled envelope need 4 × 5,844.163 × 1.5 =
  **35,064.98 s**, against 30,579 s useful (asserted in the fixture).

## 5 · Delta list additions (add. 123 D1–D9 continue)

- **D10.** `terminal.json` is not fsynced (§3). Proposed: fsync the file and the directory, as the call and
  history files already are. This is not a timing change.
- **D11.** The proposer has no request timeout (§0). Any shared stage needs an explicit, frozen, arm-symmetric
  request deadline and its disposition (`INFRASTRUCTURE_STOP` / `service_lost`, retry within the attempt limits).
  Otherwise one stalled send holds the card until U_max or F and removes the rest of the start.
- **D12.** Under GPU co-tenancy, identical replies are not guaranteed even with zero delay:
  - kernel and algorithm selection can depend on free memory and workspace;
  - so the proposer's tokens and the K/P forecasts could change without any timing event.

  The fixtures hold replies fixed by construction and cannot test this. It needs a GPU matched-reply check before
  any decision-sharing stage.

## 6 · Separable operations that might qualify as insensitive (proposed with evidence, not assumed)

Science's test is fixed opportunities, invariant scoring and no consequential elapsed-time gate.

| Operation | Fixed opportunities | Invariant scoring | Consequential elapsed-time gate today | GPU use | Verdict |
|---|---|---|---|---|---|
| Proposer sends (all arms) | yes, counts (§2) | **unverified under co-tenancy** (D12) | U_max/F between and inside arms; no request deadline (D11) | yes | **sensitive** |
| K/P sidecar forecasts | yes, 80 | **an OOM changes the input** → `fallback_stop` (K/P only); numerics D12 | none of its own; U_max/F | yes | **sensitive** (asymmetric exposure) |
| Search worker runs | yes, 20 | yes (metric only) | **600 s run limit** | no (CPU) | sensitive (host contention) |
| Audit fits (10 per eligible arm) | yes | yes; CPU charged at the fixed 9.2136 s, not measured time | **yes: the U_max heartbeat before the audit** (`r2_umax_boundary_at`: four complete searches, no scored endpoint) | no (CPU) | sensitive **as placed**. It would qualify if moved out of the U_max-gated unit into its own count-gated step (a design amendment), but it never uses the GPU, so that frees no GPU sharing |
| Post-hoc analysis of sealed terminals (K−P paired gains) | yes | yes | none | no | insensitive, but not a GPU stage |

**Result.** No operation that uses the GPU qualifies today. The only candidates are already off the GPU. Compute
proposes no shared stage. One amendment Science may consider, separate from sharing, is to decouple the audit from
the unit deadline, so that elapsed time can no longer remove scored endpoints of completed searches.
