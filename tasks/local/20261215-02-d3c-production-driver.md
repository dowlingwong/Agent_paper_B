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

## 15 Dec ~13:55 — integrated Tier-E (reports/20261215-d3c-production-r3-review.md, new section): REVISE. Coordinator rulings + Local work
1. **Recovery unit (coordinator ruling, implementing the author's R1-D3C-PRODUCTION-AUTHOR-RULINGS):** the unit is the interrupted CAMPAIGN plus its
   audits. Build a recovery run: a new attempt that takes the verified completed campaigns of the earlier attempt(s) as immutable inputs (verify each by
   its sealed hashes), reruns only the interrupted campaign(s) from scratch in a fresh path, and continues the remaining roster. No reissue of single
   operations. Tests: loss in campaign k → recovery reruns k only, keeps 1..k-1 byte-identical, refuses to touch a completed one; tampered completed →
   STOP.
2. **Sharing flag fails closed:** cross-check monitor runs against the campaign ledger and raw samples; missing monitor rows or any of the Writer's three
   inconsistencies → card_to_itself=false with a reason, or STOP — never exclusive. Tests for all four.
3. **Audits get the co-tenancy monitor:** a shared-card audit timeout/OOM is an infrastructure loss (rerun the unit), not an evidence STOP.
4. **Integration:** one reviewed commit with driver + watchdog (8f137627 content) + wrapper; fill the null header fields; rerun focused + matched suites;
   independent review. Then Gate A on TASL-2 and TASL-7 (when reachable).

## 15 Dec ~16:10 — integration bd38a5ce received (R12 ACCEPTED WITH MINORS; R11 discrepancies closed per Writer). One blocker before the integrated Tier-E
Writer (origin/coord/writer reports/20261215-01-r6-integration.md, a16c1974): the driver's argument validation requires URLs, directories and the fresh
output root to be EXISTING FILES when they appear in the argument lists — 8/8 probes reproduce; the abbreviated fixture hides it. Fix: validate each argument
by its declared kind (file → exists + hash; dir → exists; URL → parse; fresh root → must NOT exist, parent exists). Keep file verification and the
fresh-root requirement. Add a FULL synthetic rehearsal with the production argument list (all kinds). Fix the R12 minors. Focused + matched + review;
report the tip. Then R6 + driver → integrated Tier-E.

## 15 Dec ~17:25 — integrated Tier-E: REVISE (narrow) — all earlier items closed; 61 tests pass; sharing fails closed. Fix these (coordinator rulings)
1. **Killed-driver recoverability:** install SIGTERM/SIGINT/SIGHUP handlers that seal a STOP record with a STRUCTURED loss type (not parsed from error text);
   build the operator reconciliation tool R6 assumes: for an attempt with no sealed STOP (kill -9, reboot), it inspects the root read-only, verifies completed
   campaigns by their seals, writes a signed reconciliation record (loss type "host_or_kill", operator, evidence), so the recovery run can start. Tests.
2. **Heartbeat:** first failed heartbeat → alert + freeze dispatch (no new campaign/run); stop the driver only if the sender process exits or an identity
   (pid/proposer_dir/lease) changes; resume dispatch when heartbeats return. Tests.
3. **Second loss on the same campaign:** do not block forever — require a coordinator-signed escalation record (file schema + verification) to permit a
   further recovery of that campaign. Tests.
4. **Two-host binding:** client URL port must equal the listener port; TASL-7 paths verified through a Compute attestation produced ON TASL-7 (bound by hash);
   live `/health` check (pid, proposer_dir, lease) before every dispatch. Tests.
5. Minors: enforce max_tokens == 4096; ledger IDs mandatory.
Then: full matched suite at the final tip, independent review, report. Writer updates R6 → R7 to match (incl. §8.3/§8.5 per the reviewer's section).

## 15 Dec ~19:40 — tip 4d9c7a8a (R16 ACCEPTED WITH MINORS) received. One more fix before the integrated Tier-E
Writer (origin/coord/writer reports/20261215-01-r7-receipts.md, 03180ddc): during a dispatch freeze the WORKER still entered its stub base runner in 3/3
health-check-failure and 3/3 monitor-start trials (C6 audits were fixed). The freeze must gate every new dispatch — worker runs, audits, manager calls —
at one choke point checked immediately before each launch; in-flight work finishes. Tests for each path. Also: run the matched suite against the base the
joint review names (state both bases explicitly) and fold in the r16 minors. Report the final tip; then I send R7 + the tip to the integrated Tier-E.

## 15 Dec ~21:30 — integrated Tier-E: ACCEPT WITH CHANGES on a280d6dc (all earlier items closed; 82 focused pass; freeze choke point verified). Last fixes:
1. **Recoverable infrastructure STOPs:** a failed /health at dispatch and the 3-failed-monitor STOP must record ALLOWLISTED structured loss types (e.g.
   "proposer_health_lost", "monitor_lost") so the recovery run accepts them; identity mismatches stay hard STOPs. Add a coordinator-signed reclassification
   record (schema + verification) for any other STOP the coordinator judges to be infrastructure. Test: >20 s network partition → watchdog exit → next
   dispatch → structured STOP → recovery run proceeds.
2. **Symlinked freeze marker:** treat as malformed → STOP (no busy loop); add a sleep/backoff in any gate wait. Test.
3. Full matched suite on the LINUX launch interpreter at the final commits (run via Compute on TASL-7 if TASL-2 stays down — engineering, no lease of a busy
   card). Independent review. Report the final tip; Writer then binds R8.
