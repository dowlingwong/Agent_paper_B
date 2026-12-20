# compute/20261219-75 add. 123 · B4F-SHARE-1: timing trace, delay/failure fixtures, classification proposal, delta list

for: coordinator (forward the trace to Science as the follow-up input to `20261220-4f-share1-timing-sensitivity`)

- **Task.** compute/20261219-75 add. 123 (15:25 CET). Card from origin/coord/coordinator 0841df7e7; owner directive `reports/20261220-owner/OWNER_DECISION_B4F_SHARE_1.md`, read in full. Based on origin/coord/compute a0032c72c (add. 122).
- **Scope.** CPU only.
  - No GPU, submission, lease, receipt use or journal intent.
  - No Ada or other host contact, no external contact, no new spending.
  - The reservation draft stays unsent.
  - No production code change; the only commit is the tests.

## Files

| File | Item | What |
|---|---|---|
| `TIMING_TRACE.md` | 1 | Every per-call timeout, global deadline, token/call/worker cap, truncation, audit-eligibility and failure path across K, P, L and X, with file and line at tip 21dfb92d8 (pin 232e8b6f4 where moved) and harness 9bb4168. For each: can slowdown or a co-tenant change the effective decision budget or the scoring |
| `test_b4f_timing_fixtures.py.txt` | 2 | Byte copy of the committed test (SHA-256 in `SHA256SUMS`) |
| `FIXTURE_RESULTS.md`, `fixture_results.json` | 2 | Per scenario and per arm: status, caps, failed runs, fallbacks, which decision fields differ from the unperturbed run, audit, recorded timing |
| `test_b4f_timing_fixtures.log`, `affected.log`, `b4f-suite-final.log` | 2 | Test logs |
| `CLASSIFICATION_PROPOSAL.md` | 3 | Proposed class per stage (2c, 3b–6b, the long pair, calibration, rehearsal, qualification, production; plus audit fits and refits), with the reason and the cleanup criterion |
| `SHARE1_DELTA.md` | 4 | D1–D9: what the missing-data rule rev 3, the occupancy and admission guards, containment, PLAN and the tests would need. No change made |

## Main findings

1. **The decision path is timing-invariant when nothing ends early.**
   - Every cap is a count: 20 runs, 80 manager calls and 80 forecasts per arm, the 1,024-token proposal limit, and the send reservation in modelled ns from token counts.
   - No controller reads time. The harness has no campaign deadline, and `max_worker_seconds` is unset.
   - Fixtures with uniform ×1.5 and ×3 latency on proposer, sidecar and worker, and with stalled proposer and sidecar calls, change **no decision field in any arm**: decisions, edits, controller actions, caps or audit gains.
2. **Wall-clock paths that change endpoints:**
   - **B1** 600 s per search run: that arm becomes STOP `limit_hit` (scientific, no retry).
   - **B3/B4** proposer timeout (SDK default, believed 600 s; not verified in the pinned runtime), or 5xx/OOM after 3 tries: that arm becomes `INFRASTRUCTURE_STOP`.
   - **B6** sidecar OOM: HTTP 500, then a fallback prior, then the 1 % rule gives `fallback_stop`. **This exposure is K and P only**, since L and X have no sidecar.
   - **B8** unit deadline: 3,600 held card-seconds.
   - **B9** invalid telemetry.
   - **B10** containment F.

   In the fixtures, one-arm events leave the other three arms' fingerprints identical to the base and still audited. Unit-level stops (B8/B9) skip the later arms in roster order *and the audit*, so **the whole start is unscored**.
3. **Reconciliation item D1.** `U_MAX_GPU_H = 1.0` (3,600 s per four-arm unit) predates 8h r3, which prices a unit at 24,489–30,604 s. As coded, the runner would stop every start at the envelope after its first arm. This must be reconciled before rehearsal or production, whatever the sharing ruling.
4. **Recorded timing differs between identical runs.**
   - `ledger_sha256`, `final_snapshot_sha256` and `control_decision.input_hash` carry wall-clock fields.
   - Any "identical ledger transitions" check must use timing-stripped decision fields, as these fixtures do.
5. **Proposed classification.**
   - **Exclusive:** the proof verdicts (2c, 3b–6b, the long pair), calibration, the timing gates of qualification, and rehearsal as specified.
   - **Shared candidates:** the qualification correctness gates and the audit fits.
   - **Production:** only after the delta items D1–D7 (deadline reconciliation; whole-start handling of co-tenancy-overlapping arm stops; the K/P sidecar asymmetry; rule rev 3 split by stage class; timing exclusion; headroom admission and safe yield; attributed cleanup).

## Science ruled while this was being written (add. 124, 15:29 CET)

The ruling is `B4F_SHARE1_TIMING_SENSITIVITY_SCIENCE_RULING.md` (REVISE): every remaining stage is sensitive as designed, and no shared stage is cleared. It was filed before this trace. The proposal here agrees:
- All proof verdicts, calibration, qualification timing gates, rehearsal and production are proposed sensitive.
- The two shared candidates proposed here (the qualification correctness gates and the audit fits) are exactly the kind of "separately identified operation" the ruling says must be proposed with evidence and verified. Add. 124 item 1 extends the trace and fixtures to that standard, as the next commit.

Two facts here add to the ruling's ×1.5 envelope argument (35,065 s against 30,579 s):
- **D1:** the runner's coded unit deadline is 3,600 s, which binds at every priced envelope even without slowdown.
- **B6:** sidecar-OOM fallback exposure is K/P-only.

## Tests (Tier 2)

- **Research commit** `32654d7d25cc2cf41ac1e4e5956bbc97ec08caab` on `compute-20261219-75-b4f-launch-binding`, fast-forward from `21dfb92d8`.
  - Tests only: adds `r1/tests/test_b4f_timing_fixtures.py`, 487 lines.
  - Production code is unchanged, so the 8h r3 and 2c bindings are unaffected.
- **Environment:** Mac sandbox, `compute/.venv`, harness 9bb4168 clean clone (`AR_HARNESS_ROOT`). The tested tree is the committed tree.
- **New fixtures: 23 passed** (`test_b4f_timing_fixtures.log`, 77.5 s).
  - Base, plus a repeat.
  - Uniform latency ×1.5 and ×3.
  - Stalled proposer and sidecar calls.
  - Proposer timeout ×4 arms; run limit ×4 arms; worker OOM ×4 arms.
  - Sidecar OOM for K and for P.
  - Monitoring gap; invalid telemetry.
  - U_max slowdown ×1.0, ×1.5 and ×3.
- **Full b4f suite on the final tree: 801 passed, 5 skipped, 0 failed** (`b4f-suite-final.log`). That is the 778 from add. 122 plus the 23 new.
  - The 5 skips are host-only: cgroup ×2 (Ada scope), the F3 subreaper (Linux), the `/proc` format (Ada) and `ps` refused (sandbox).
- **Fixture limits, stated plainly:**
  - The proposer is the scripted manager, not llama-server, so the SDK timeout is emulated by raising an `APITimeoutError`-named exception from the manager.
  - The 600 s run limit is replaced by 0.5 s.
  - U_max slowdown uses virtual held card-seconds (800 s per arm × factor) through the runner's `telemetry_probe`.
  - The fixtures show which code path a delay or failure takes, not production durations or llama-server numerical determinism under co-tenancy.

## Next

- The Coordinator forwards `TIMING_TRACE.md`, `CLASSIFICATION_PROPOSAL.md`, `SHARE1_DELTA.md` and `FIXTURE_RESULTS.md` to Science.
- Compute holds every code change named in the delta list until Science rules, then implements what the ruling selects, for Local's review.
- GPU: nothing open. 2c and 3b–6b stay held; no receipt is used.
- Zero new local branches and zero worktrees.
  - The test commit was made in the existing private clone `.compute-supervisor/work-rbc-75-add116` (detached) and pushed to the task branch.
  - This report was published from the fetched origin/coord/compute tip through a private index.
