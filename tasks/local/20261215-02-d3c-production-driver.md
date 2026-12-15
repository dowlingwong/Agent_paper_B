# local/20261215-02 — D.3c production driver: implement PD-1…PD-10 (code + tests; no launch)
Spec: Compute's production-driver delta list, origin/coord/compute reports/20261215-10-r3-compute-items.md (b91ae172), evidence
PRODUCTION_DRIVER_DELTA_20261215.md (da2a8bfc…) / production_driver_delta.json (93122e7e…). Base: main 3ab5a3be (driver r1/c3/d3c_smoke.py 5fdb5744 at
4e023faf; runner 01dbac13; harness 51c4a169). Implement as a production stage alongside the smoke path (do not break the smoke tests): roster 36 seeds ×
4 arms over the three pinned nodes (no SMOKE_NODE/FMNIST assumptions); hash-linked multi-day attestation renewal for the SAME live proposer (restart → new
binding); no LLM read timeout (connect bounded); sibling cgroup scopes + fork/join probe; Breakout no-data path + XLA_PYTHON_CLIENT_PREALLOCATE=false
and jax312; per-arm admission (A5 12,518 MiB incl. worker reserve ≥ 1,110 MiB; non-A5 no sidecar) with A5-OOM classification; C6 audits on the worker card
serially; affected-unit recovery (pending author confirmation — implement behind a flag that defaults to the R2/R1-CARD-SHARE behaviour); keep the
controller sigma rule (local = structural = per-node sigma; delta_n = 0); Gate A stub rehearsal 3 nodes × 4 arms incl. audits. Hard-code NO commit.
Tests for each PD item; focused lanes 0 skips; matched suite (0 new ids); independent review; report. Compute runs the TASL-2 parts of the tests on request.

## 15 Dec ~10:45 — author confirmed affected-unit recovery (R1-D3C-PRODUCTION-AUTHOR-RULINGS): make it the only behaviour (no flag needed); the analysis
must carry card_to_itself per campaign so the excluding sensitivity analysis is possible.

## 15 Dec ~11:10 — follow-up on the delivered driver (8a969c7e): Writer (R5 report 897e49b6) found the recovery path can still produce a plan that reopens
completed work. Per R1-D3C-PRODUCTION-AUTHOR-RULINGS: remove `recovery_policy` options — recovery reruns ONLY the affected (lost) unit in a fresh attempt
path; completed campaigns are immutable inputs (test: a recovery plan that touches a completed campaign STOPs). Carry card_to_itself per campaign into the
analysis inputs (test). Same focused/matched/review routine; then R5 + driver go to Tier-E together.

## 15 Dec ~12:10 — Writer's checks at 512a10b7 (origin/coord/writer 1a958f13) found two fail-open edges; fix before Tier-E
1. **Campaign-ID canonicalisation:** a completed campaign was refused under its stored ID but accepted for manual recovery under the exception handler's
   spelling. Use ONE canonical campaign key everywhere (planner, handler, ledger); refuse any recovery that names a completed campaign under any spelling.
   Test both spellings.
2. **Sharing flag must fail closed:** missing, conflicting or malformed card_to_itself / sharing inputs currently produce an "exclusive" row. Make them a
   STOP (or, if a campaign's record is genuinely incomplete, mark it card_to_itself=false with a reason) — never silently exclusive. Tests for each.
Re-run focused + matched; review; report the final tip. Then R5 + driver → Tier-E.
