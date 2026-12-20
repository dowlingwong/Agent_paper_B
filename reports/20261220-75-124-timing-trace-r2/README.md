# compute/20261219-75 add. 124 item 1 · timing trace and fixtures to the Science item 1/6 standard

CPU only: no GPU, no Ada contact, no submission, no external contact, no spending. Items 2 and 3 are in
`reports/20261220-75-124-reservation-rev3-carryover/` (`e53fee134`).

- **Code:** tests only. The task branch `compute-20261219-75-b4f-launch-binding` moves from `32654d7d2` to
  `73dc7262d`, then to **`5d415d16d`**, with no production file changed.
- **Full b4f suite on the final tree:** 828 passed, 5 host-only skips, 0 failed (`b4f-suite-final.log`). It ran on
  the working tree committed unchanged as `5d415d16d`; the log header shows the parent `73dc7262d` plus the two
  modified test files.
- **A flake in the first run.** The first fixture version ran no heartbeat during the arms. Once, a ×3 P arm
  longer than 5 s tripped the independent dead-man, which is a real wall-clock gate. The fixture now runs the
  heartbeat loop as production does, and the dead-man is its own scenario.

## Findings

1. **Correction to add. 123 B3: the proposer request has no timeout.** The pinned stack (langchain-openai 1.2.1 →
   openai 2.36.0 → httpx 0.28.1) passes `timeout=None` explicitly, so the SDK's 600 s default never applies. This
   was verified on the real objects (`timeout_probe.out`).
   - A stalled send ends only when U_max's stop hook releases the services, or at F.
   - In the fixture, P's hanging call 5 ends `INFRASTRUCTURE_STOP`; L and X never run, and no arm is audited.
   - New delta **D11**: a frozen, arm-symmetric request deadline is needed before any shared stage.
2. **Opportunities in surviving arms are count-based.** Every unanswered call ends its arm, so attempted =
   answered in each continuing arm. Every injected delay leaves every surviving arm's opportunity sequence, keeps,
   decisions, endings and scores unchanged:
   - asymmetric delays: ×3 on one arm only, or on one component only;
   - stalls below the deadlines;
   - boundaries on the safe side.
3. **Deadline boundaries flip endings exactly at the coded thresholds.**
   - Run limit: STOP `limit_hit` for that arm only.
   - U_max at 3,600.0 (inclusive): four complete searches and **no scored endpoint**.
   - Telemetry gap at 30.1 s (strict > 30): uncertain seconds only.
   - A heartbeat older than 5 s: the independent dead-man releases the unit, later arms do not run, and no arm
     is audited.
4. **Exhausted retries and refused retries end only that arm**, on every arm, as `INFRASTRUCTURE_STOP`
   (`service_lost` / `transport_loss`, retry allowed). The other arms are unchanged and audited.
5. **The joint token/time bound holds in modelled time, not wall time.** It is 80 × 73.052 s = 5,844.163 s per
   arm.
   - Short outputs leave slack for retries; failed sends keep the worst-case charge; the 81st call is a
     `BudgetStop`.
   - The reservation has no clock input.
   - Science's ×1.5 stress of 35,064.98 s is reproduced.
6. **Occupancy events** (from the inactive monitor):
   - a **benign arrival** (verified foreign process) and **uncertain ownership** invalidate the interval under
     the exclusive rule;
   - an **owned leak** blocks release certification (`own_resources_released` false) but is not interval
     contamination;
   - nothing on the unit path imports the monitor, so no event can change an arm decision today. There is no
     shared-mode rule (Science item 5) to test.
7. **D10:** `terminal.json` is written by an atomic rename without `fsync`. **D12:** identical replies under GPU
   co-tenancy are untested on the CPU, because kernel selection can depend on free memory.
8. **Separable insensitive operations:** none that uses the GPU. The audit fits are CPU-only. They would qualify
   only if decoupled from the U_max gate, and that frees no GPU sharing. Compute proposes no shared stage.

## Files

| File | What |
|---|---|
| `TIMING_TRACE_R2.md` | §0 correction, §1 deadline ladder per arm, §2 call caps, §3 limits, truncation, persistence and audit admission, §4 joint bound, §5 D10–D12, §6 separable operations |
| `FIXTURE_RESULTS_R2.md` | every scenario (add. 123 rerun plus r2) per arm, plus the occupancy and joint-bound tables |
| `fixture_results_r2.json` | compact per-scenario fingerprints and comparisons (timing digests dropped) |
| `timeout_probe.py`, `timeout_probe.out` | the real-object timeout check |
| `test_b4f_timing_fixtures.py.txt`, `test_b4f_timing_fixtures_r2.py.txt` | the fixture code at `5d415d16d` |
| `t-both.log`, `b4f-suite-final.log` | the two fixture modules (50 passed) and the full suite (828 passed) on the final tree |
| `SHA256SUMS` | digests of the files above |
