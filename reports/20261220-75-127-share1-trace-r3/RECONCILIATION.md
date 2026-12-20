# §4F SHARE-1 trace and fixtures r3 · compute -75 add. 127 · ruling items 1–3 and the two design findings

Science ruling `B4F_SHARE1_TRACE_FIXTURES_SCIENCE_RULING.md` (REVISE, request digest `59bee649…`).
CPU only: no GPU, no Ada contact, no submission, no spending. Route B and every proof deadline are unchanged.
**No production limit or file was changed.** The existing limits stay in force until Science rules on item 1.

- **Code:** tests only. New module `r1/tests/test_b4f_timing_fixtures_r3.py` (14 tests), committed as task tip
  `889b8d0ac` on `5d415d16d`; production files are byte-identical to `21dfb92d8`. Full b4f suite on the final
  tree: 842 passed, 5 host-only skips, 0 failed.
- **Harness:** `9bb4168`. **Client stack:** the pinned lock (langchain-openai 1.2.1, openai 2.36.0, httpx 0.28.1).
- **Scenario outputs:** `fixture_results_r3.json`. Per-arm records: `PER_ARM_RECORDS.md`.

---

## Item 1 · The 3,600 s cutoff and the priced 24,489–30,604 s unit

### 1.1 Every clock that can end or charge a §4F unit, as coded

| Clock | Code | Value | What it measures | When it fires | Effect |
|---|---|---|---|---|---|
| **Unit deadline U_max** | `b4f_guards.py` L37, L49, watchdog L767–830 | **3,600 held card-s** (`U_MAX_GPU_H = 1.0`), inclusive | `max(observed telemetry card-s, monotonic wall since acquire)` plus a conservative gap; one held card | heartbeat before each arm and before the audit; the wrapper's 2 s loop; the runner monitor | between arms: later arms not run, no audit. Inside an arm: card and services released, that arm `INFRASTRUCTURE_STOP`. **Inside the audit: card released, audit continues, start is scored (§3.3, new)** |
| **Balance stop** | watchdog L785–786 | stop when `cap − (spent + card_s/3600) < R + H` = 1.0167 GPU-h; `CAP_GPU_H = 260` | the in-code production balance | every watchdog tick | as U_max (`balance_reserve_would_be_exhausted`) |
| **Admission reserve** | `ADMIT_RESERVE_GPU_H` L49 | U_max + R + H = 2.0167 GPU-h | — | admission | refuses the unit |
| **Charge bound (release unconfirmed)** | L50–62 | `min(U_max + 60, scheduler limit)` = **3,660 s** | — | settlement without confirmed release | ledger charged to the bound |
| **Scheduler hard limit** | L55–62 | 3,599 s + 60 s periodic + 0.804 s | HTCondor `allowed_job_duration` / `periodic_hold` | HTCondor route only | **none on route B (Ada, no scheduler)** |
| **Search run limit** | `a4_campaign_runner.py` L56 | 600 s per run, parent monotonic | one worker run | during the run | that arm `STOP/limit_hit`; the over-limit run is charged |
| **Telemetry gap / invalid** | L70, L744–755 | gap > 30 s uncertain; invalid → stop | — | watchdog | invalid: as U_max |
| **Independent dead-man** | L39–42 | heartbeat age > 5 s; release ≤ 60 s | — | its own poller | unit released, later arms not run, no audit |
| **Containment F** | `b4f_containment.py` L5–6, L49–57 | `F = t0 + 4 + T`; TERM at F, tree gone by F+5, drain by F+15, release by F+18; `F + 21 ≤ t0 + R` | wall clock of the span | F | everything alive is killed: no terminal, **no settlement, seals lost** |
| **Proposer request** | none (add. 124 §0) | unbounded | — | — | ends only through U_max, the dead-man or F |

- **The stage ledger** (8h r3 ruling item 6; B4F-2B-180 engineering ledger) itemizes spans by their R ceilings
  (364 / 364 / 526 / 30,604 / 120 / 4 × 30,604 s). The in-code `BudgetGuard` charges measured held card-seconds
  (bounded at 3,660 s only when release is unconfirmed). These are two different clocks; which one is billed
  for a production unit is not fixed in code.
- **Site billing on route B** (a reserved window charged in full or by use) is unconfirmed. It is an open owner
  question on reservation rev 3a: full-window billing would exceed the balance by 33,401.254 GPU-s.

### 1.2 The mismatch

- A production or rehearsal unit is priced at **24,489–30,604 s**. The containment plan of a production span is
  T = 30,579 s, R = 30,604 s, which gives `F + 21 = t0 + 30,604` exactly.
- The coded U_max is **3,600 s**, so it fires in roughly the first 12–15 % of a priced unit. At the priced pace
  every production unit would stop at 3,600 held card-seconds, before its audit. Every start would be missing
  for all four arms, with cause `held_card_seconds_deadline`.
- **So the coded constant cannot govern production or rehearsal.** It dates from the 1 GPU-h HTCondor admission
  unit (addenda 30a/33: 3,599 s `allowed_job_duration`). Its charge bound (3,660 s) and scheduler terms do not
  exist on route B.
- **Proof spans** (2c at T/R 95/120, and the 339/364 and 501/526 paths) are far below 3,600 s, so U_max never
  binds them. Their verdicts are set by containment F and the proof deadlines, which are unchanged.

### 1.3 Proposed reconciliation (for Science; nothing implemented)

1. **One ladder per span, derived from that span's sealed plan (T, R), replacing the module constant:**
   - `U_stage = T − A − S − 60`, where:
     - A is the audit reserve: a measured wall bound for the unit's audit, not the fixed 9.2136 s CPU charge.
       Today only fit counts bound the audit, at most 50 × 9.2136 = 460.7 s charged CPU.
     - S is the reserve for durable settlement and seal persistence (item 1.4).
     - 60 s is the release bound.
   - Checked as now: before each arm and before the audit, then continuously. So an orderly stop (persist STOP,
     release, settle, seal) always completes before F. F stays the independent hard kill.
2. **Admission and balance reserve per stage:** `U_stage/3600 + R + H`, instead of 2.0167 GPU-h.
3. **Billing:** Science and the Coordinator fix one charge rule per unit: either the R ceiling (ledger) or measured
   held card-seconds through confirmed release capped at R. The route-B scheduler/charge-bound terms that do not
   apply are removed from the stage record. The reserved-window site charge follows the owner's answer.
4. **Deadline-cut starts:**
   - Keep the add. 123 D1 rule: a start cut by any unit-level deadline (U_stage, balance, dead-man, invalid
     telemetry, F) is missing for **all four arms**, cause recorded, counted once, never rerun or replaced.
   - **Close the audit-interruption gap (§3.3):** a stop that fires during the audit must give the same result as
     one that fires just before it. The proposal: the analysis accepts only a settlement with status `complete`,
     or the audit checks the unit stop between fits.
   - **Do not decouple the audit** to score completed searches of a cut start unless arm positions are balanced
     (§3.2). Otherwise the cut removes X, then L, then P disproportionately at the feasible N.
5. **Margins** are justified against the slowdown Science tolerates. At ×1.5 the four arms need 35,064.98 s
   modelled, which exceeds the 30,579 s useful. So the per-start deadline binds outcomes under a ×1.5 slowdown
   whatever its value. That is a pricing and design question, not a constant to tune.

### 1.4 Durable terminal and seal persistence (before completed endpoints are relied on)

| Record | Writer | Durability today |
|---|---|---|
| `proposal_calls.jsonl`, `proposal_failed_attempts.jsonl`, `history.jsonl` | `b4f_executor.py` L1376–1423 | `fsync`ed |
| Arm `terminal.json` | executor `_atomic_json` L623 | rename, **no fsync** (D10) |
| **Arm seals** (`terminal_seals`) | runner L1102 | **memory only** until the unit settlement |
| Unit settlement (`terminal.json`, carries seals and audit digest), budget/audit/refit guard state | runner `_atomic_json` L551; guards `_atomic_json` L140 | rename, **no fsync**. `_atomic_json_durable` (guards L975) only adds `mkdir`: the name promises a durability it does not have |

- **What is relied on.** The analysis authenticates an endpoint only through the unit settlement: matching
  unit, attempt, audit digest and seals (`b4f_analysis._sealed_start`, `authenticated_endpoint`). **Nothing is
  relied on before settlement.**
- **What a kill or crash does.**
  - A kill at F, or of the runner, before settlement loses the in-memory seals. The start is then missing for
    all four arms: symmetric, never a wrong score.
  - A host crash after an un-fsynced settlement can lose or roll it back, with the same outcome.
- **No recovery path exists.** Seals are not rebuilt from arm terminals. That is the safe direction, but it
  turns any late kill into a whole-start loss.
- **Needed before completed endpoints are relied on (proposal):**
  - `fsync` file and directory on every terminal, settlement and guard write;
  - write each arm's seal durably when the arm ends, as an append-only fsynced seal record;
  - the settlement then binds that record.

  That is the "durable persistence" option. The "equivalent recovery" option would need a seal-rebuild rule that
  Science must accept; Compute does not propose one.

---

## Item 2 · Accounting

### 2.1 Attempted versus answered denominators

**History.**
- 8h r3 §2 (add. 81) used "proposal calls answered by the proposer".
- Science 8h r3 item 3 ordered the correction to prediction **r5**
  (`reports/20261219-75-66/PREDICTION_AND_ANALYSIS.md`, sha256 `7bf24092…`): "Divide length stops and all invalid
  proposals … separately by all attempted calls."
- Add. 83 (`378a20b7c`) implemented the attempted denominator.
- The later share1 timing ruling item 1 says "preserve answered-call denominators, separate failed sends".
- **The published prediction on `main` is revision 4** (`034b15561`). It contains no denominator sentence. r5 is the
  8h r3-bound candidate. Binding r4 versus r5 is for the Coordinator (ruling item 6).

**What `call_summary` reports per blinded arm** (`b4f_proposals.py` L601–655):
- `attempted_calls`, `answered_calls` (also as `calls`) and `failed_calls`;
- separately: `sends`, `retries`, `failed_call_sends`, `refused_before_send`, `refused_retries`,
  `http_error_sends` and `dropped_sends`;
- prompt and generated tokens over answered calls;
- length stops and invalid proposals, each divided by attempted calls (r5).

**Reconciliation, shown on executable trajectories** (production `B4FOptionBManager` → `OptionBChat` →
`SendReservation`; pinned `invoke_with_retry`, `DEFAULT_POLICY`):
- An unanswered call ends the arm, whether by a refused retry, exhausted retries or a `BudgetStop`.
- So in **every arm that continues**, and hence in every audit-eligible arm, `failed = 0` and **attempted =
  answered**.
- The two denominators differ by exactly one call only in an arm that ended on that call. Such an arm is never
  scored.
- **No rate of a scored arm differs between the two rules.** Both counts are kept, and failures, refusals and
  retries stay separate.

| Executable trajectory (80-call arm) | Ends | Attempted | Answered | Failed | Sends | Retries | Refused retries | Dropped | X | Y | Modelled s |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all worst case (31,744 / 1,024) | continues | 80 | 80 | 0 | 80 | 0 | 0 | 0 | 2,539,520 | 81,920 | 5,844.163 |
| worst case, call 11 loses its reply | **RefusedRetry at call 11** | 11 | 10 | 1 | **11** | 0 | 1 | 1 | 317,440 | 10,240 | 803.572 |
| first call loses its reply | RefusedRetry at call 1 (no slack) | 1 | 0 | 1 | 1 | 0 | 1 | 1 | 0 | 0 | 73.052 |
| short (8,000 / 200), call 11 loses one reply | continues | 80 | 80 | 0 | **81** | 1 | 0 | 1 | 640,000 | 16,000 | 1,429.535 |
| short, call 11 loses all 3 replies | TransportError (exhausted) | 11 | 10 | 1 | 13 | 2 | 0 | 3 | 80,000 | 2,000 | 388.717 |

### 2.2 The reported 80 sends

The add. 124 table E row "worst case, retry at call 11: 80 sends, 1 refused retry" was a **reservation-only
simulation** (`_drive` in `test_b4f_timing_fixtures_r2.py`).
- It caught `RefusedRetry`, marked call 11 abandoned, and **went on driving calls 12–80**: 10 + 1 + 69 = 80 sends.
- An executable arm does not do that. `RefusedRetry` is a `BaseException` that the harness retry cannot catch,
  and the executor maps it to `INFRASTRUCTURE_STOP/transport_loss` (fixtures `r2_refused_retry_*`). The arm ends
  at call 11 with **11 sends**, 10 answered, 1 failed.

**All rows of add. 124 table E are simulations of the reservation arithmetic, not trajectories.**
- Two of them can never occur as an arm that continues:
  - "worst case, retry at call 11" (80 sends);
  - "failed first send, then retry" (81 sends). A call that fails after its attempts ends the arm.
- Their arithmetic (the reservation invariant and the slack rule) stands.
- The executable trajectories in §2.1 replace the table as evidence of what an arm does.

### 2.3 Token totals: hard limits versus pricing assumptions

| Quantity | Hard? | What enforces it |
|---|---|---|
| y ≤ 1,024 per answered send | **hard** | `max_tokens` on the wire (ingress guard), the response check `0 ≤ y ≤ 1,024`; an over-cap answer raises (ValueError → arm STOP) |
| x + y ≤ 32,768 per answered send | **hard on the answer** | server per-slot context (flag); `SendReservation.answered` re-checks and raises (ValueError → arm STOP) |
| ≤ 80 completed calls per arm | **hard** | manager cap (charged before the call) and reservation `completed < 80` |
| **Y ≤ 81,920 (answered)** | **hard** | the two rows above |
| **X ≤ 2,539,520** | **no: a pricing assumption** | the quote's decomposition of the priced time (80 × 31,744). Executable: 80 × (32,000 + 512) gives **X = 2,560,000**; 80 × (32,767 + 1) gives **X = 2,621,360**. Both are admitted, within budget (4,686.820 s and 3,587.323 s modelled) |
| **Modelled manager time ≤ 80·W = 5,844.163 s** | **hard, in the linear model** | the reservation invariant over every send, retries included |
| Wall time per send | **none** | no client timeout (add. 124 §0) |

- **Prompt admission.** Nothing on the client checks the prompt length before a send. The reservation and the
  ingress guard never read it.
  - Whether a prompt above 32,768 − 1,024 is refused or truncated is decided by the server.
  - For build `7a946565` this is **not verified** (it needs the server; no GPU here).
  - The summarizer keeps the full history (add. 123 A9), so the prompt grows with the call count.
- **Short outputs** leave slack. A retry is admitted only on that slack, so sends can exceed 80 (81 executable).
  The time bound still holds.
- **Failed sends** carry no usage, so they are outside X and Y and charged W each in the model.
  - Their physical prefill on the server is unmeasured.
  - In an arm that continues, a call can lose at most 2 sends; the 3rd failure ends the arm.
  - Every lost send needs slack W. So with 80 answered calls, failed sends ≤ ⌊(80·W − Σ answered cost)/W⌋ ≤ 79.

**Conclusion.** The joint bound is a bound on modelled time, not on the quoted X. If the design needs X ≤ 2,539,520
as such, it needs a prompt-token reservation or admission rule, which does not exist today.

### 2.4 Reservation simulations versus executable trajectories

| Evidence | Kind |
|---|---|
| add. 124 `r2_joint_token_time_bound` (table E), `test_b4f_proposals` reservation tests | simulation of the reservation arithmetic |
| add. 127 `r3_eighty_sends`, `r3_executable_trajectories`, `r3_token_totals` | executable trajectories through the production manager and live client (stub transport) |
| add. 80 `c3_arm.json` (production manager through the job wrapper, loopback stub) | executable four-arm run, no failure injected |
| add. 123/124 four-arm fixtures | executable four-arm path with a **scripted** proposer: there is no transport and no tokens, so sends = calls there |

---

## Item 3 · Records and boundary gaps

### 3.1 Matched per-arm records

`PER_ARM_RECORDS.md` lists all 58 four-arm scenarios (add. 123, add. 124 and add. 127). For each arm it gives the
status, manager calls, charged worker runs, failed runs, forecasts and fallbacks, keeps, the audit, and the decision
fields that changed against the matched base.
- **Tokens are not on the four-arm path:** the scripted proposer has no transport and no usage. The production
  manager's sends and tokens per arm are in §2.1 and §2.3.
- **Base arm records:** K, P and X have 21 calls / 20 runs (one invalid proposal, no worker); L has 20 / 20. K and P
  have 19 forecasts; L and X have none.

### 3.2 Demonstrations (executable, frozen `b4f_analysis`)

| Demonstration | Scenario | Result |
|---|---|---|
| **Order-dependent loss** | The same position-located hazard: the arm running 2nd overruns the run limit at its run 4. Two `digits_mlp` rows. | Order K,P,L,X loses **P**; order P,K,L,X loses **K**. A hazard at position 3 loses **L** in both rows (L is always 3rd at N = 14). Other arms unchanged. |
| **Downstream paired omission** | the same runs through the analysis (13 other starts synthetic and sealed) | P or K lost: the K−P pair of that start is omitted (`missing_endpoint_starts` 1). P−L and P−X (or K−L and K−X) are also blocked; the others stay planned-complete. L lost: only K−L, P−L and L−X are blocked. |
| **Missing-primary suppression** | as above | K or P lost: `MISSING_PRIMARY`, primary `estimable` false, `theta` None, planned complete-pair interpretation blocked. L lost: primary OK. |
| **Incident retention, charges, no replacement** | as above | The missingness record keeps arm, status and cause (`invalid search terminal`). The lost arm's terminal file stays on disk. Its 4 charged runs and 4 calls stay counted. `no_replacement_or_retry` is true; the roster has no replacement row. |
| **Start stopped before its audit** | U_max at ×1.5, order P,K,L,X | X not run, no audit, no audit record. **The analysis refuses the input** ("one record for every roster start"): it fails closed. With an all-MISSING record carrying the unit's cause, all four arms are missing once (`held_card_seconds_deadline`). **No code writes that record today (gap).** |
| **Deadline inside the audit** | U_max fires while the CPU audit runs | Card released (`release_called`), but the audit **completes**. The unit settles `stopped` with its audit digest and seals, and **the analysis scores all four endpoints**. Fired one heartbeat earlier (`r2_umax_boundary_at`), the same trigger scores none. The analysis does not read the settlement status. |
| **Dead-man after a budget stop** | the same, audit > 5 s | The runner monitor stops heartbeating at the budget stop. The dead-man fires and **overwrites the recorded stop reason** (`independent_deadman_release`). The event log keeps the deadline first. |
| **First-invalid-span STOP** | — | **Not demonstrable: it is not built.** Missing-data rule rev 3 item 5 (campaign STOP at the first invalid span) has no code. The inactive `b4f_occupancy` interval rule returns `invalid` / `retain_incident`, but nothing on the unit path imports it (add. 124 wire check). There is no campaign-level driver that could stop. The same holds for whole-span invalidation from occupancy. |

**Roster position exposure** (real `build_roster`):

| N | starts/task | K before P | X last | K mean position | P mean position |
|---|---|---|---|---|---|
| 14 | 2 | 7/14 | 14/14 | 1.50 | 1.50 |
| **21** | 3 | **14/21** | **21/21** | 1.67 | 2.00 |
| **28** | 4 | **21/28** | **21/28** | 1.75 | 2.25 |
| 168 | 24 | 84/168 | 42/168 | 2.50 | 2.50 |
| 364 | 52 | 189/364 | 105/364 | 2.44 | 2.48 |

- The 24-permutation cycle is taken as a per-task prefix. It balances positions only when a task has a multiple of
  24 starts (N = 168, 336, …).
- **Correction to add. 124 §1:** "The 24-permutation arm-order cycle … balances that exposure across starts" is
  **wrong at the feasible N.** At N = 21 and 28 (8h r3 illustrations), P runs later than K on average, and X runs
  last in every start (N = 21).
- Any hazard that rises with elapsed time therefore falls more on P than on K, and most on X. Examples: thermal or
  host contention late in a unit, a time-located co-tenant arrival, or a deadline-cut start if completed searches
  were ever scored.
- Under today's rule (start-level cuts lose all four arms), this changes which searches consume compute, not
  which arms are scored.

### 3.3 Consequential boundary gaps, closed or named

| Gap | State |
|---|---|
| **Actual worker limits** | 20 runs charged in the parent before the fork. 600 s parent-monotonic limit (the child's 600 s is shadowed); a hit is `STOP/limit_hit` with the over-limit run charged (4 runs at the hazard). A failure inside the limit is a charged `failed_invalid` with no retry. **No memory or CPU limit is enforced per worker**: a host OOM-kill of the child is a failed run; of the parent, a unit error. |
| **Global termination (F)** | Kills everything alive. Nothing alive at F has a terminal, and the in-memory seals are lost, so the start is unsettled. The analysis then has no record (as in the "stopped before audit" row), and no code writes the missing record. Not reproducible on CPU beyond the containment suites (`test_b4f_containment*`, in the full suite). |
| **Interrupted audit** | U_max during the audit: scored (gap above). F during the audit: nothing scored (seals lost). An `AuditStop` in one arm: that arm `FAILED`. A zero-fit environment refusal: retryable once. **So the outcome depends on which deadline interrupts the audit, and when.** The proposed fixes are in §1.3 item 4. |

---

## Design findings to escalate (Science rules on whether frozen r5 handles them)

1. **Only K and P are exposed to sidecar failures. Yes, this is an existing 8h r3 design asymmetry.**
   - In 8h r3 only the two Kev arms query a forecasting sidecar; fitted LADDER and History-only have none.
   - The r3 fallback rule applies to K and P only: one fallback in at most 80 forecasts exceeds 1 % and gives
     `STOP/fallback_stop`, endpoint MISSING (fixtures `sidecar_oom_K/P`).
   - So any sidecar failure (OOM, crash, non-200) can remove only primary endpoints. L and X face no comparable
     hazard.
   - r5 handles the **consequence** conservatively: a missing K or P suppresses the primary, with no replacement.
     It does not make the **hazard** symmetric.
   - Sharing would raise its probability; exclusivity does not remove it.
   - Compute's add. 123 D3 options (a)–(c) stand.
2. **A worker OOM changed L's score. This is not an L-specific asymmetry.**
   - It is the existing 8h r3 rule that a worker failure is a charged `failed_invalid` run with no retry or
     replacement (parent-side charging, failures preserved). The rule is identical in all four arms.
   - Its effect on the score depends on whether the arm would have kept that run. Demonstrated:
     - an OOM at K's run 3 (kept in the base) changes K's score;
     - at K's run 4 (discarded) it does not;
     - at L's run 4 (kept) it changes L's score: keeps go from 13 to 19 and the later proposals change;
     - at L's run 9 (discarded) it does not.
   - So the rule is symmetric, the consequence is trajectory-specific, and the exposure is arm-symmetric only
     while host contention does not track arm position (§3.2).

## Delta list additions (add. 123 D1–D9 and add. 124 D10–D12 continue)

- **D10, extended.** Every `_atomic_json` (runner, executor, guards) lacks `fsync`, and `_atomic_json_durable` does
  too. Arm seals live only in memory until settlement. Proposal in §1.4.
- **D13.** First-invalid-span STOP, whole-span occupancy invalidation, and the analysis record of a start with no
  audit (deadline, F, dead-man) are **not built**. A campaign-level driver or aggregator is needed. It must write
  all-MISSING records with cause, stop the campaign at the first invalid span, and never replace.
- **D14.** The analysis accepts a settlement whatever its status, and the audit ignores a unit stop. A deadline
  inside the audit therefore scores the start, while one just before it does not (§3.2).
- **D15.** The roster arm-position balance holds only at multiples of 24 starts per task. Freeze N accordingly, or
  add a position-balanced order rule if time-correlated hazards are a concern (§3.2).
- **D16.** After a budget stop the runner monitor stops heartbeating. Post-stop work longer than 5 s lets the
  dead-man fire and overwrite `stop_reason`. The cause should be recorded from the first event.
- **D17.** The X ≤ 2,539,520 prompt total is not enforced. A prompt-token reservation or admission rule is needed
  only if Science wants X itself bounded (§2.3).
