# §4F timing fixtures: results (add. 123 rerun plus add. 124 r2) · compute -75 add. 124 item 1

**Code and runs.**
- `r1/tests/test_b4f_timing_fixtures.py` and `…_r2.py` at `5d415d16d` (tests only).
- One matched start: `digits_mlp`, order 0, arm order K, P, L, X. Inputs, seeds, scripted replies, worker
  outcomes and the arm order are identical in every scenario.
- It runs on the production path: `B4FUnitRunner → arm_executor → released run_chunk → audit_executor`, with
  the runner's heartbeat loop running during the arms as in production.
- Full b4f suite on this tree: **828 passed, 5 host-only skips** (`b4f-suite-final.log`).

**Fields compared per arm** (the decision fields):
- status, stop class and retry permission, `ended_on`, the endpoint;
- counts: runs, manager calls (= attempted = answered in a surviving arm), forecasts;
- the opportunity (budget-index) sequence, the decisions and edits, keeps, `failed_invalid`;
- controller actions and sidecar fallbacks;
- audit status, the 10 audit gains (score) and the final configuration.

Recorded timing (ledger wall clock, waiting events, full-record digests) is compared separately and is never a
decision input. Scenario JSON: `fixture_results_r2.json` (69 KB).

Cell legend: **=** means every decision field equals the base run. "no audit" means a complete search with no
scored endpoint. "MISSING" means an ineligible terminal.

## A · Delays (×1.5, ×3; symmetric and asymmetric)

| Scenario | Unit | K | P | L | X |
|---|---|---|---|---|---|
| base_repeat | complete | = | = | = | = |
| latency ×1.5 / ×3 (all components, all arms) | complete | = | = | = | = |
| r2 ×3 on **one arm only** (each of K, P, L, X in turn) | complete | = | = | = | = |
| r2 ×3 on **one component only** (proposer / worker / sidecar) | complete | = | = | = | = |
| stall: P call 5 +1 s; K forecast 3 +0.5 s | complete | = | = | = | = |

## B · Deadline boundaries

| Scenario | Unit | Stop | K | P | L | X |
|---|---|---|---|---|---|---|
| r2 run limit, L run 4 at 0.5 s (1 s stand-in) | complete | — | = | = | = | = |
| r2 run limit, L run 4 at 1.5 s | interrupted | — | = | = | **STOP limit_hit, MISSING** | = |
| run limit (add. 123), each arm | interrupted | — | that arm only: STOP limit_hit, MISSING; the others = | | | |
| r2 U_max 4 × 899.975 = 3,599.9 at the audit heartbeat | complete | — | = | = | = | = |
| r2 U_max 4 × 900 = **3,600.0** (inclusive trigger) | stopped | held_card_seconds_deadline | search =, no audit | search =, no audit | search =, no audit | search =, no audit |
| U_max ×1.5 (800 s/arm) | stopped | held_card_seconds_deadline | no audit | no audit | no audit | **not run** |
| U_max ×3 | stopped | held_card_seconds_deadline | no audit | no audit | **not run** | **not run** |
| r2 telemetry gap 29.9 s / **30.1 s** (strict > 30) | complete | — (30.1: uncertain seconds counted) | = | = | = | = |
| monitoring_invalid | stopped | invalid_or_untrusted_telemetry | no audit | no audit | not run | not run |
| r2 dead-man: no heartbeat during a P arm of > 5 s | stopped | **independent_deadman_release** | no audit | no audit | not run | not run |

## C · Stalled calls, exhausted retries, OOM

| Scenario | Unit | K | P | L | X |
|---|---|---|---|---|---|
| r2 **hanging** proposer call (P call 5; no client timeout) ended by U_max in the arm | stopped (held_card_seconds_deadline) | search =, no audit | **INFRASTRUCTURE_STOP service_lost** | not run | not run |
| r2 HTTP 503 after the bounded retries, each arm | interrupted | that arm only: INFRASTRUCTURE_STOP service_lost (retry allowed), MISSING; the others = and audited | | | |
| r2 retry refused by the send reservation, each arm | interrupted | that arm only: INFRASTRUCTURE_STOP **transport_loss** (retry allowed), MISSING; the others = | | | |
| proposer timeout (classification only: no timeout is configured, see trace §0) | interrupted | that arm only: INFRASTRUCTURE_STOP service_lost | | | |
| worker OOM at run 4 (charged failed run), each arm | complete | K: decisions, `failed_invalid` changed; score = | P: same as K | **L: decisions, keeps, audit gains and final config changed** | X: decisions, `failed_invalid` changed; score = |
| sidecar OOM (HTTP 500 → fallback prior), K or P | interrupted | that arm only: STOP fallback_stop, MISSING; **L and X are not exposed** | | | |

## D · Occupancy events (inactive monitor; diagnostic and interval rule as coded)

| Event | Diagnostic: own / foreign / unknown | `ownership_reconciled` | `own_resources_released` | Interval rule |
|---|---|---|---|---|
| **benign arrival** (verified foreign process) | 0 / 1 / 0 | true | true | **invalid**: stop useful work, retain the incident, no replacement, never signal or wait on foreign work |
| **uncertain ownership** (our uid outside our roots) | 0 / 0 / 1 | **false** | **false** | **invalid** (unresolved) |
| **owned leak** after release | 1 / 0 / 0 | true | **false** (release not certified) | valid: own processes are not interval contamination |

**Wire check.** No file on the unit path imports `b4f_occupancy`: `b4f_runner`, `b4f_executor`,
`a4_campaign_runner`, `b4f_guards`, `b4f_job_wrapper` and `b4f_lane_launch`. Today no occupancy event can change an
arm's opportunities, keeps, ending or score. No shared-mode rule (Science item 5: separate timing, decision-impact
and owned-release checks) exists to test.

## E · The joint token/time bound (send reservation; no clock input)

| Sequence (80 calls) | Sends | Refused retries | Modelled s | Note |
|---|---|---|---|---|
| all worst case (x 31,744, y 1,024) | 80 | 0 | 5,844.163 | exactly the arm budget |
| worst case, retry at call 11 | 80 | **1** | 5,844.163 | no slack → `RefusedRetry` → INFRASTRUCTURE_STOP |
| short outputs (x 8,000, y 200), retry at call 11 | 81 | 0 | 1,429.535 | short outputs leave slack |
| failed first send (kept at the worst case), then retry at call 11 | 81 | 0 | 1,485.631 | the failed send stays charged |
| length stops (y = 1,024) | 80 | 0 | 3,263.855 | answered and charged |
| an 81st call | 80 | 0 | 1,356.483 | `BudgetStop` (calls exhausted), no send |

The same prefixes, run with wall time between the steps, give identical results. The four-arm ×1.5 stress is
4 × 5,844.163 × 1.5 = **35,064.98 s** (asserted).

## Reading

- **Delay alone changes no decision, if no deadline is crossed.** This holds for uniform, per-arm and
  per-component delays and for stalls below a deadline. It holds in every arm and every field, including the
  opportunity sequence, the keeps and the score.
- **Crossing a deadline changes endings, never the content of a surviving arm.**
  - Arm level: the run limit, exhausted or refused retries, and a sidecar OOM end that arm only (MISSING). The
    others are unchanged and audited.
  - Start level: U_max (inclusive at 3,600 s), invalid telemetry, a missed heartbeat and a hanging call
    remove later arms and every audit endpoint. The loss is symmetric in scoring, but order-dependent in which
    searches ran.
- **One failure changes content without a deadline:** a charged worker OOM. It changes that arm's trajectory, and
  for L also its keeps and score.
- **One exposure is asymmetric:** a sidecar OOM, for K and P only.
