# Independent Tier-E review — D.3c production pre-declaration R3 (15 Dec 2026)

**Target.** `origin/writer-20261215-01-d3c-production-predeclaration` @ `b21f81cd967067bc2a9d211e31aeb1cb844a9dbb`,
`docs/r1/authorizations/D3C_PREDECLARATION_DRAFT_20261215_R3.md`, sha256
`201f2f071a88add4b5085e13a14e4ef04aafb6f4cfec3120de634c0bbdae14ae` (verified).
**Compared with.** R2 `D3C_PREDECLARATION_DRAFT_20261212_R2.md` @ `d18919582`, sha256
`b9c727544f9f74425b1e929120073b18d3af673acc775939096204f443a78f0e` (verified). Note: R2 is **not on
origin/main**; it exists only on `origin/review-20261212-d3c-predecl-r2` and `origin/local-20261212-d3c-b3-rebind`.
**Also read.** Binding table `origin/coord/compute:reports/20261215-10-production-binding-table.md` (sha256
`f798fd46…` verified); smoke package on main `docs/r1/reports/d3c_smoke_20261215/`; PLAN §10 rows
R1-D3C-SMOKE-SIGNED, -LAUNCH-02..08, -DRIVER-SUPERSESSION, -PIN-SUPERSESSION-2, -ROUTE1-SUPERSESSION,
-MONITOR-RETRY, -FOREIGN-SHARE, -SMOKE-RESULT, R1-CARD-SHARE, R1-NO-TIMEOUT; signed smoke note and addendum I;
watchdog branch `65e4f7b38`, its review `15e2cc787:REVIEW.md` and report `20261215-10-watchdog-fix.md`;
smoke driver/sidecar/adapter source at `97417f5e`. Read-only; no repository was modified.

## Verdict

**REVISE.** Every hash pin I checked is correct and the core science (arms, roster, seeds, W, call cap, memory,
K, policies, analysis bytes, sigmas) is unchanged. But R3 (i) changes the infrastructure-loss/retry rule
relative to R2 and to the author's R1-CARD-SHARE (3) wording, which needs the author; (ii) leaves two
scientifically relevant inputs unbound that the new production driver must reconstruct (proposer identity,
controller comparison sigmas); (iii) relies on a projection that omits all paired-audit cost; and
(iv) leaves several known smoke-era stop hazards unaddressed for a ~2-day production run.

## (a) Pins — independently re-hashed

| Check | Result |
|---|---|
| All 29 paper paths (13 module + 9 additional + arms-frozen, deployment, constants, sigma summary/runs/assembly, T1 release summary, three cross-host verdicts, smoke spec, fixture `SHA256SUMS`/expected/baseline receipt, C9 record, two seed registries) at `4e023faf` **and** `97417f5e` | **41/41 path pins match at both commits** (`git show <c>:<p> \| shasum -a 256`) |
| Trees | `4e023faf^{tree}` = `4661f179…`, `97417f5e^{tree}` = `e5182c1c…` ✓; `4e023faf` is an ancestor of `97417f5e` ✓ |
| Harness `51c4a169` (in `../autoresearch_harness`) | tree `932aabe5…` ✓; 4 harness file pins ✓; `100dd560` and `cbf7a003` are ancestors ✓; `100dd560..51c4a169` touches only `campaign_v2_diff.py`, `controller_v2_diff.py`, one test ✓ |
| Smoke package on main (projection, engineering summary, both reviews, SHA256SUMS, node-preflight summary) | 6/6 ✓ |
| Signed smoke note `519ff57e…`, addendum I `97f360d3…`, sidecar launcher `feb9e250…`, D.3 adapter `ca398881…` | ✓ |
| Compute evidence at `b0fa4853`: `projection.json` `282cce4c…`, its `SHA256SUMS` `98edfce7…`, health adapter `02e74522…` (run-record) | ✓ |
| Watchdog `tools/d3c_proposer_release_watchdog.py` @ `65e4f7b38` = `3cbb56fd…`; test = `8bb971ce…`; review `REVIEW.md` @ `15e2cc787` = `63a18f35…` | ✓ |
| sigma_joint (G.1b summary) and sigma_node (constants) for all three nodes; A3 checkpoint/calibration in arms-frozen record; A5 digest and temperature in deployment manifest | ✓ |
| Review-tip ancestry (7 paper, 4 harness candidate→tip pairs) | all ✓ |
| `smoke_receipt_sha256` `1cd1566d…`, `smoke_summary_sha256` `c792f2d1…` | match the binding table and the engineering summary; the remote root itself was not re-hashed (host-side) |
| Arithmetic: 3×12×4 = 144; 36 / 360 / 5,760 seeds; last verify seed 73001+160·35+159 = 78760; 1,110+9,360+2,048 = 12,518; 24,564−402−9,360 = 14,802; spare 2,284; monitor gap 4×5+0.5+1+2 = 23.5 s | ✓ |

Pins vs binding table: every R3 value equals the table. No mismatch found.

Observation: between `4e023faf` and `97417f5e`, non-pinned code changed (`r1/batch/*`, `r1/c3/batch.py`→`r1/batch/policy.py`,
`r1/c3/d3_gate_output.py`). None of the pinned D.3c modules or the D.3 adapter imports them (checked), so the
"same bytes" claim holds for the pinned closure. §9.3 invokes R1-BC-BATCH-POLICY, so the launch note must pin
whichever `r1/batch` files the production driver uses.

## (b) R3 vs R2 — changes beyond bindings and smoke-derived engineering requirements

Unchanged (verified line by line): arms A0/A2/A3/A5, Q1–Q5, Q7, roster table and seed laws, §2 policies,
campaign/charging contract, C4 horizon text and calls 21–80 disclosure, hardware placement text, C6
start-equals-final rule, reported contrasts, C7 bytes and bootstrap settings, §7 per-call history.

Changes that are **not** pure binding/engineering and need explicit handling:

1. **Infrastructure-loss / retry rule (stop rule — needs the author).** R2: "A lost connection is a sealed
   infrastructure loss … retried in a fresh path on the same GPU model" and "Infrastructure loss preserves the
   attempt and retries the whole affected unit in fresh paths on the same hardware class under R1-CARD-SHARE."
   R3: `max_infra_reruns: 0`; any allowlisted loss halts dispatch; only a fresh coordinator authorization can
   repeat **all 144 campaigns** in a new root (§8.4, §6.1). The binding table justifies this "as in the signed
   smoke note", but the smoke note governed 8 campaigns. For production this (i) departs from R2's
   pre-declared rule, (ii) is in tension with R1-CARD-SHARE (3) ("the same run is attempted again … never a
   STOP"), and (iii) makes completion unlikely: the smoke needed 8 attempts for 8 campaigns, saw 4 mid-run
   foreign sightings in ~1.35 h of launch-08 alone, and TASL-2 has been unreachable by SSH since ~05:28Z today;
   production is roughly 30–50 h of serial wall time. Each loss discards everything done so far and the 150
   GPU-h line would be crossed after one or two restarts. The whole-attempt rule is a good anti-selection
   guard, so the choice is a genuine author trade-off (whole attempt / whole start with all four arms and
   audits / single campaign, each outcome-blind and allowlisted). It must not enter by a rebind.
2. **Internal contradiction on in-campaign reissue.** §6 keeps "Reissued calls after infrastructure failures
   are exempt under R1-NO-TIMEOUT (1)" while §8.4/header forbid any rerun and the binding table says the
   monitor retry is "the only in-campaign retry". State which holds.
3. **A5 fallback prior text.** R2 named "the fixed A1 table prior for `mlgym_fmnist`"; R3 uses
   `build_prior("A1", node, constants)` per node. This matches the pinned adapter (`adapter.py` L388ff.) and the
   frozen rule, so I read it as a correction of R2's smoke-centric wording, not a design change. Inform the
   author and keep the pre-signature lookup check.
4. **Shared-card rule.** Mid-run foreign process → continue with `card_to_itself = false` (run **and**
   campaign); shared-campaign budget hit/OOM → infrastructure loss. This comes from R1-D3C-FOREIGN-SHARE
   (author informed), so it is legitimate. Two consequences need text: (i) state that shared campaigns are
   admitted and analysed unchanged, with per-arm counts reported; (ii) because the marking is campaign-level, a
   single transient sighting turns any later G.1b budget hit in that campaign (even with no foreign process at
   that moment) into a production-wide halt under §8.4. R1-NO-TIMEOUT (2) is phrased per run/attempt.
5. **Claim-scope sentence** ("They cannot isolate the value of reading an edit. Terminal gain remains
   unmeasured.") is new interpretive wording. It narrows rather than widens claims. I find no source for it in
   the scoping memo or smoke note. Let the author see it.
6. Q6 fixed to (a) and Q8 fixed to 150 GPU-h follow R2's pre-declared conditionals. Acceptable.

## (c) Smoke outputs not used for tuning

Confirmed. R3 uses the smoke only for engineering: memory reserve (from preflight peaks), environment
(`jax312`), co-residence fit, call/run ratios in the cost projection, fallback count. The §4.5 desk
assessment fits nothing on smoke outputs and recommends keeping four arms. R3 keeps four arms. Smoke seeds
(79001–79002, 79201–79520) do not overlap production blocks. The keep/discard/skip counts (61/91/111) are not
used anywhere in R3.

## (d) Internal consistency

- Budgets, caps (20 runs / 80 calls), 144 campaigns and audit counts are consistent (see (a)).
- **Projection omits paired audits.** Neither `D3C_144_CAMPAIGN_PROJECTION_20261215.md`, `projection.json` nor
  its review mentions audits. The smoke had none. Per campaign, C6 runs 10 start + 10 final audits (10 if
  start = final); `d3c_audit.py` says campaigns never share run ids. With the projection's own run times
  (6.916 / 13.284 / 43.296 s), up to 2,880 audit runs add ≈ 60,950 worker-card seconds ≈ 16.9 h on one card,
  ≈ 33.9 GPU-h if both leases are held. Central becomes ~95–112 GPU-h. The "133.74 all-Breakout
  sensitivity" rises to ~151–168, i.e. **above** 150. The reporting line is still max(150, central) = 150, but
  R3 §8.1 must say the projection excludes audits or cite an audit-inclusive one. R3 also does not say on
  which host/card audits run (TASL-7 is named as possible, which would co-reside with the proposer).
- Admission: §6.1 says Q6(a) admission needs the sum of the three reserves. State whether this applies to
  non-A5 arms (no sidecar resident) and classify an A5 worker OOM with only its own sidecar resident (proposal
  failure, like the budget rule?). Disclose the arm asymmetry: A5 workers have ~14.8 GB of card memory against
  ~24 GB for other arms. A memory-hungry proposal can fail only in A5.
- Sidecar reserve margin is 14 MiB over a peak measured on the fixed call-21 fixture. Gate A should measure at
  the longest admissible prompt (call 80, `history` memory).

## (e) Release watchdog fix

What it fixes: (1) `close_inherited_fds()` before anything else, so an inherited `gpu0.lock` fd can no longer
make its own lease check fail. Verified in code and by the reviewer's old/new comparison. (2) Token-protected
`POST /heartbeat`; first beat arms; silence ≥ timeout triggers the same `release()` with
`trigger="heartbeat_timeout"`. This closes the **wrapper-SIGKILL** gap only if the following also hold:

1. **Heartbeat sender lifetime.** The wrapper is not in the diff. A typical background `while …; do curl;
   sleep 5; done &` loop survives a SIGKILL of the wrapper and keeps the watchdog armed forever. The gap then
   stays open. R3 must require the beat to be conditional on both the driver and wrapper PIDs being alive at
   each beat (or sent from the driver). It must also require a Gate-A test that SIGKILLs the wrapper PID alone
   and observes `heartbeat_timeout` release.
2. **Blocking accept loop (new, M5).** `HTTPServer` is single-threaded and `Handler.timeout` is unset. One
   stalled connection (for example a heartbeat client cut off by a tailnet drop mid-request) blocks
   `handle_request()` indefinitely. The expiry check is then never reached. Set a per-connection socket
   timeout (for example `timeout = 5` on the handler) or use a threaded server.
3. **Timing (M1).** Worst case 30 + 0.25 + 15 + 5 + 10 s + record > 60 s. R3 acknowledges this but asks only
   for "sufficient slack". Bind a number: `--heartbeat-timeout-s ≤ 20` gives ≤ ~50.3 s.
4. **Watchdog death / FAILED release (M4).** The watchdog exits 0 even on FAILED and is not supervised. R3
   should define wrapper behaviour on failed heartbeat POSTs (record, alert, rely on G8-2; do not silently
   continue).
5. **Partition hazard (disclose).** The heartbeat crosses TASL-2→TASL-7. A >30 s tailnet loss releases the
   proposer mid-run. That causes a lost connection, which is an infrastructure loss and, under R3 §8.4, a halt
   of the whole production attempt.

**Binding.** The watchdog hash `3cbb56fd…` and candidate commit are in the R3 header ✓, explicitly as a
candidate. The fix's matched paper suite was still running (no `paper-compare.json` on `coord/compute`). Its
zero-new-ID result, the final recorded hash and a merge into the launch commit (the file is not in
`97417f5e`) must be hard pre-signature gates. Any hardening for items 1–3 changes the hash and needs a reviewed
rebind.

## (f) Stop reasons already seen in the 8 smoke attempts

| Smoke stop | Production status in R3 |
|---|---|
| launch-01 driver interpreter missing `lightgbm` | Worker interpreters bound; **driver interpreter not bound** in R3 (left to launch note). New `jax312` worker adds a second env. |
| launch-02 argv names stale runtime | Covered only generically (§9.2 "bind argv"); require Gate A static walk of every bound path and argv. |
| launch-03 fixture mismatch | Covered (regenerate final/launch receipts). |
| launch-04c cgroup EACCES | **Not mentioned.** Require sibling delegated scopes + live fork/join probe, and one run per node (CIFAR `torch312`, Breakout `jax312`) **inside** the 8 GiB worker scope. Preflights did not show they ran under it. Bind `XLA_PYTHON_CLIENT_PREALLOCATE=false` (set in the harness `ar_worker.py`); the 952 MiB Breakout peak depends on it. |
| launch-05 escaping data symlink | Route-1 rule stated ✓; CIFAR data manifest pinned ✓. The Breakout "no data directory" path has not been rehearsed through the driver. |
| launch-06 monitor SIGKILL | Bounded retry ✓. |
| launch-07 transient foreign process | Rule ✓ (see (b)4 on campaign-level marking). |
| launch-08 release fd / no heartbeat | Watchdog fix (see (e)). |
| **Hard-coded smoke values (new driver needed)** | The bound smoke driver hard-codes `N.SMOKE_NODE` in constants, fallback, node spec and GPU-model checks; R3 says it cannot dispatch production. It also has `PROPOSER_ATTESTATION_MAX_AGE_S = 24 h` (production lasts ~2 days; fatal if re-validated per start) and an LLM transport `timeout=600.0`. The latter **contradicts R3 §6.1 "No read timeout is imposed on sidecar or LLM calls"** and would be a production-wide halt under §8.4. |

## Mandatory changes (ranked)

1. **Author decision on the infra-loss rerun unit** ((b)1–2). Either restore R2's "affected unit" rule with an
   outcome-blind definition of the unit, or keep `max_infra_reruns = 0` / whole-144 restart with the author's
   explicit signature and a disclosed cost/feasibility estimate. Remove the §6 vs §8.4 contradiction on
   reissued calls.
2. **Bind the proposer**: model (`gemma4_31b`, thinking off), GGUF sha256 (launch-08 `2959c1b0…`), server
   build (`b70f4882…`), flags, decoding parameters, `manager_proposal/v2-diff` schema. The smoke note named
   these; R2 and R3 do not. The health adapter is bound but not the model it serves.
3. **Declare the controller comparison sigmas**: the smoke driver sets `sigma_local = sigma_structural =
   sigma_node`, `delta_n = 0`. This is not stated in R3, the arms-frozen record or the smoke spec. The new
   production driver must not choose it.
4. **Make the production driver a named pre-signature gate.** List the smoke-driver behaviours it must carry
   and the hazards it must remove or disclose: SMOKE_NODE, 24 h attestation age, the 600 s LLM transport
   timeout vs §6.1, the driver interpreter, the cgroup scope/probe, Breakout no-data path, the XLA env. Require
   a Gate-A stub rehearsal of 3 nodes × 4 arms including the C6 audit path.
5. **Fix the cost statement**: audit-inclusive projection (or explicit exclusion), audit placement, and the
   corrected sensitivity relative to 150 GPU-h.
6. **Watchdog**: keep the matched-suite PASS, final hash and merge as pre-signature gates; bind
   `--heartbeat-timeout-s` ≤ 20; require heartbeat-sender liveness tied to driver+wrapper PIDs with a SIGKILL
   test; add the per-connection socket timeout (M5); define the wrapper's action on failed heartbeats; disclose
   the partition hazard.

## Minor

7. State that shared (`card_to_itself = false`) campaigns are analysed unchanged, with per-arm counts. Consider
   whether campaign-level marking should make later budget hits production-wide halts.
8. Clarify admission for non-A5 arms. Classify an A5 OOM beside its own sidecar. Disclose the A5 memory
   asymmetry. Measure the sidecar at the maximum prompt length.
9. Publish R2 on main or say where it lives. Have the launch note pin the `r1/batch` files used under
   R1-BC-BATCH-POLICY.
10. Inform the author of the fallback-prior wording correction ((b)3) and the new claim-scope sentence ((b)5).
11. Pre-existing, for the author's awareness: any failed or nonfinite audit seed is a stage STOP across
    1,440–2,880 audits, including Breakout RL.
12. Host precondition: TASL-2 SSH has been unreachable since ~05:28Z today. Recheck host health before Gate A.

## Scientific-content changes that need the author

- (b)1 infra-loss rerun rule (stop rule): **decision required.**
- (b)3 fallback-prior wording, (b)5 claim-scope sentence, (b)4 shared-campaign analysis treatment: **inform /
  confirm.**
- Items 2 and 3 above are not changes. They are unbound scientific inputs and must be declared before
  signature.

---

# Follow-up review — R5, production driver, hardened watchdog (15 Dec 2026, later)

**Targets.** R5 `docs/r1/authorizations/D3C_PREDECLARATION_DRAFT_20261215_R5.md` on
`origin/writer-20261215-01-r5-driver-r9` @ `71c6a53a`. Driver `origin/local-20261215-02-d3c-production-driver`
@ `1e7ea0d3`, tree `e7bfc4f1…`. Watchdog `origin/compute-20261215-10-watchdog-fix` @ `8f137627`, tree
`5c495508…`. Author rulings R1-D3C-PRODUCTION-AUTHOR-RULINGS on `origin/main` `25c9355c` (verified on main).
Compute R3 items `origin/coord/compute:reports/20261215-10-r3-compute-items*` (receipts at `b21743de`).
Read-only. I ran the tests in shared clones under the scratchpad. No repository was modified.

## Verdict: REVISE (not signable)

R5 is careful, and it reflects the rulings in its text. Most of my R3 items are closed. The production
driver, however, has **no way to recover only the affected unit**. After any loss it stops. The only way
to continue is a new attempt, and a new attempt runs and requires all 144 campaigns again. That
contradicts ruling (1) and R5 §8.4. The sharing flag still does not fail closed (4 confirmed inputs), and
audits are not monitored for co-tenancy.

## Independent verification performed

| Check | Result |
|---|---|
| Driver file hashes at `1e7ea0d3`: `d3c_production.py` `25a4eab1…`, `d3c_runner.py` `6ca8b0db…`, test `fd051712…` | ✓ match R5 §3.4 |
| `97417f5e..1e7ea0d3` touches only the driver, an additive runner stage (`PRODUCTION_STAGE` accepted where `STAGE` was), the new test and one G.5 test | ✓ |
| Focused tests `r1/tests/test_d3c_production.py` (macOS, Python 3.12.8, harness `51c4a169` clone) | **28 passed, 0 skipped** |
| Import-closure map digests (`required_paper_pins` / `required_harness_pins` + `_mapping_sha`) | 85 files `2c23091d…`, 14 files `9caca05d…` ✓ match R5 |
| C7 sigma files reproduced from the G.1b summary with the R5 serialization | `sigma-source.json` `817e7ae6…`, `sigma-node.json` `aafd42c3…` ✓ |
| Compute receipts at `b21743de`: `SHA256SUMS` `d5775bfb…`, `proposer_pins.json` `4a558b7b…`, `production_driver_delta.json` `93122e7e…`, `audit_inclusive_projection.json` `f13f1dc8…` | ✓ |
| Watchdog `9f76088f…`, sender `a0192dc4…`, tests `ce4c2fc7…`, suite `paper-compare.json` `261b254c…` (9 focused passed; zero new IDs vs `97417f5e`), review `REVIEW.md` @ `e20b583f` `d6db98f0…` | ✓ |
| Harness `manager_v2_diff.py` `d8ca6a41…`, `proposal_v2_diff.py` `05894ba9…` at `51c4a169` | ✓ |
| Hard-coded commits in the driver (40-/64-hex literals) | **none**. Commits come from the signed spec/binding; the live checkout HEAD is validated. Fixed constants are env versions, the driver interpreter path and the per-node environment map (all pinned by R5). |

## Status of my six R3 items

| # | R3 item | Status |
|---|---|---|
| 1 | Infra-loss rerun rule | **Text resolved, implementation open.** The author ruled affected-unit-only, and R5 §8.4 states it. The driver does not implement it (finding A). |
| 2 | Proposer unbound | **Resolved.** R5 §4.2 binds the model, GGUF `2959c1b0…`, server `b70f4882…`, argv, `temperature 0.2`, `max_tokens 4096`, `cache_prompt false`, schema and seed rule. The driver enforces 0.2 and actually sends `cache_prompt: false` (`extra_payload`). Minor: the driver accepts any positive `max_tokens`. Enforce 4096. |
| 3 | Controller sigma rule | **Resolved.** R5 §6.1 states it, and `build_constants` sets `sigma_local = sigma_structural = sigma_node`, `delta_n = 0.0` per node. The fallback is built per node. |
| 4 | Production driver gate | **Partly resolved.** The driver exists, R9 accepted it, 28/28 tests pass, and the smoke node and the 600 s read timeout are removed (`NoReadTimeoutChat`). Attestation renewal is implemented (8 h due, ≤ 12 h gap, ≤ 24 h). Admission is per arm (3,158 / 12,518 MiB), and the sidecar runs only for A5. The header driver fields are still null, and findings A–C remain. |
| 5 | Projection without audits | **Resolved.** Central 94.61–111.54 GPU-h; stress 150.67–167.60 is disclosed as above 150. R5 plans 111.54. |
| 6 | Watchdog SIGKILL gap | **Resolved in code; integration open.** The server is threaded with a 5 s per-connection timeout, the timeout is capped at 20 s (worst case 50.25 s plus recording), and a PID-tied sender checks the wrapper and driver before each beat and every 0.2 s while sleeping. A background loop can no longer outlive the wrapper. The wrapper, PID-identity checks and the Gate A SIGKILL/driver-loss/stalled-client/failed-release tests are still to come (R5 §8.3 lists them correctly). Disclosed: a ~20 s tailnet partition releases the proposer, which under the current driver means a STOP. |

## Findings

**A. Affected-unit recovery is not implemented. This is blocking, and it contradicts ruling (1).**
`run_production` handles every exception the same way. It seals `STOP.json` with a `recovery_plan`, and
`production_loss_plan(…, recovery_context={})` makes that plan always `STOP` ("not reconciled"). No entry
point executes a recovery. `main()` exposes only a full run. A new attempt must use a fresh root ("attempts
never resume"). It iterates all 36 starts × 4 arms and refuses to seal unless `len(records) == 144` in that
root. `_validate_production_prior_attempts` verifies earlier completed campaigns but never reuses or skips
them. The only path the code provides is therefore a whole-stage rerun. That is the rule the author
rejected, and it would also leave two executions of completed campaigns.

R5 §6/§8.4 describe operation-level reissue (the lost call or worker operation, restored from its
identical pre-call state). The planner identifies only a campaign key, and the harness stops on a lost
verification or a transport error (`max_infra_reruns = 0`). R5 §8.5 already says to return this conflict
for decision. It is now that decision.

Recommendation: define the affected unit as the interrupted campaign (plus its C6 audit), rerun from its
start state in a fresh path with the same seeds and pins, and discard the partial record. This is
implementable, outcome-blind, and consistent with R1-CARD-SHARE (3) "the same run is attempted again".
Operation-level reissue would need a verified restore of the ledger, tree, RNG and service state, which
nothing implements. Then implement a recovery attempt that:
- imports the hash-verified completed campaigns and audits from prior roots,
- runs only the affected and remaining units,
- assembles exactly one completion per campaign for the 144-row analysis input,
- refuses any duplicate.

Add tests and review, and inform the author of the unit definition.

**B. The sharing flag still fails open. This is blocking; it affects the author-ruled sensitivity analysis.** I
reproduced the Writer's three cases, and a fourth, with `resolve_campaign_card_to_itself`:
- a monitor `run_id` replaced by an unrelated ID → `(True, None)`;
- `runs_seen = 0` with no rows despite 20 ledger runs → `(True, None)`;
- a row whose samples record a foreign process while the summary flags say clean → `(True, None)`;
- `co_tenancy_rows=None` → `(True, None)`.

The fix: before exporting `True`, require exact set equality between the monitor `run_id`s, the factory's
`worker_intervals` run IDs and the sealed `campaign.json` ledger's charged worker runs (baseline, proposals,
retries, verify). Require `runs_seen` to equal the ledger count. Recompute `foreign_seen` from raw samples.
Treat missing rows as an error. Apply the same sample-derived rule inside
`apply_production_resource_classification`, so that a timeout or OOM cannot become a proposal failure from
a clean summary flag.

**C. Audits are not monitored for co-tenancy. This is mandatory.** `_default_audit_runner` uses a plain
`WorkingCopyRunner` (inside the worker cgroup via `ResourceLimits`, but without `_CoTenancyMonitor`). A C6
audit timeout or OOM caused by a foreign process becomes `AuditStop`, which is an evidence STOP under R5
§9.4, not an infrastructure loss. That is contrary to R1-CARD-SHARE (3)/(4). Monitor audits, record
start/end co-process counts, classify shared-card audit losses as infrastructure losses, and make the audit
part of the recoverable unit. R5 should say so.

**D. Sensitivity estimator not yet pre-specified. This is mandatory before signature.** R5 §6.2 fixes the
retention rule but defers the uncertainty method and the handling of reduced support. Since the author
ordered this analysis, fix it in R5 now:
- the estimator;
- the interval (e.g. the same whole-start paired bootstrap, PCG64 seed `20261211`, 10,000 draws);
- the minimum number of pairs for reporting an interval;
- the output schema.

Then bind the code by hash before any analysis.

**E. Minor.**
- The renewal record copies `lease_held: true` instead of observing the TASL-7 lease. Observe it, or say
  that the adapter's `lease_path` equality is the check.
- The no-read-deadline socket has no TCP keepalive. A half-open connection after a partition can hang the
  driver while it holds the TASL-2 lease. Add keepalive (no deadline) or document the operator procedure.
- The sidecar restarts at every start (36 warm-ups). This is fine, but account for it.
- Enforce `max_tokens == 4096`.

## Answers to the coordinator's specific checks

- **R5 vs rulings.** Ruling (2) wording is kept verbatim ✓. Ruling (3): full analysis plus an
  excluding-sensitivity analysis is stated ✓, but the estimator is incomplete (D). Ruling (1) is stated ✓
  but not implemented (A).
- **R5 vs driver behaviour.**
  - Recovery ✗ (A).
  - Sigma rule ✓.
  - Timeouts ✓: no LLM/sidecar read deadline; connect 10 s and health 30 s bounded.
  - Attestation renewal ✓.
  - Admission per arm ✓, with the sidecar absent outside A5.
  - Audits: serial on TASL-2 and not on the proposer ✓; co-tenancy ✗ (C).
  - Sharing flag ✗ (B).
- **Completed campaigns cannot be reopened under another ID spelling.** ✓ for the planner. I fuzzed 14
  spellings: legacy `A2:node:seed`, `node__sSEED`, leading zeros → the same canonical key (refused as
  completed); case changes, `d3c_smoke:`, a doubled prefix, a trailing newline or space, `+`, full-width
  digits → rejected (STOP). The full-attempt rerun in A re-executes completed campaigns regardless of
  spelling.
- **No hard-coded commits** ✓.
- **Watchdog closes the SIGKILL gap** ✓ by design. Gate A must still prove it with the bound wrapper.

## What remains before the coordinator signs

1. Author/coordinator decision on the recovery-unit definition (campaign + audit recommended). Implement
   the recovery attempt (A), with tests and an independent review.
2. Sharing-flag reconciliation against the ledger and raw samples (B), and audit co-tenancy monitoring and
   classification (C), with tests for all four probe inputs above.
3. R5 → R6 text: unit definition aligned with the code; audit co-tenancy rule; fully specified sensitivity
   estimator (D); `max_tokens` enforcement; minors E.
4. One integrated, reviewed paper commit containing the driver, runner and watchdog/sender, and a wrapper
   bound by hash and argv. Fill every null header field (`production_driver_commit/tree/sha256`,
   `runner_sha256`). Regenerate the closure maps. Run the matched full paper and harness suites at that
   commit (zero new IDs, no required skip). Get an independent Tier-E acceptance of that exact commit and of
   R6.
5. Gate A on the real hosts, as listed in R5 §8.3–8.5:
   - wrapper SIGKILL, driver loss, stalled client, failed release, all ≤ 60 s;
   - a >600 s reply under a simulated clock;
   - attestation at the 12 h and 24 h boundaries;
   - sidecar peak at call 80;
   - Breakout with no data directory, and runs inside the 8 GiB scope;
   - fork/join probe;
   - 3 tasks × 4 arms stub rehearsal through C6;
   - fabricated-loss recovery through the new path.
6. **Hosts.** TASL-2 has been unreachable by SSH since ~05:28Z (Compute rounds through `69ba20d3`), and
   TASL-7 has shown foreign GPU occupancy. Both must be reachable and clean at admission before Gate A, and
   the proposer must be restarted, freshly attested after signature, and staged with the hardened watchdog.
7. Report `max(150, reviewed central) = 150` GPU-h (plan 111.54) to the author before signature. Then the
   separate launch note and binding addendum.

---

# Integrated re-review — driver `c65d43e0`, R6 `90bee5d4` (15 Dec 2026, evening)

**Targets.** Integrated code `origin/local-20261215-02-d3c-production-driver` @ `c65d43e0fd39702f7771df72edfdbd503fcc1e0e`
(tree `9e3cea90…`; all eight §3.4 hashes re-verified: driver `e5df28b2…`, runner `6ca8b0db…` (unchanged), wrapper
`560270c3…`, sender `b9c950f1…`, watchdog `9f76088f…` (= component), three test files). R6 on
`origin/writer-20261215-01-r6-argv` @ `90bee5d4`. Writer note `origin/coord/writer:reports/20261215-01-r6-argv.md`;
Local report `origin/coord/local` `e46c85c9`. Read-only; tests run in shared scratch clones. Focused lanes at `c65d43e0` (macOS, Python 3.12.8, harness `51c4a169`): `test_d3c_production.py` + `test_d3c_production_wrapper.py` + `test_d3c_proposer_release_watchdog.py` **61 passed, 0 skipped**. No signal handler is installed by the driver or its imports (`d3c_smoke` only sends SIGINT to the sidecar).

## Verdict: REVISE (narrow). Not signable yet, but close.

My five R5 items are closed in code and text. Three new defects remain, all in the infrastructure-loss path,
and each could permanently block an otherwise valid production run:
- a killed or reset driver cannot be recovered;
- one failed heartbeat kills the driver;
- a second loss on the same unit can never be cleared.

The Writer's two host-binding observations come from synthetic fixtures, but they point to a real missing
check.

## My five R5 items

| Item | Status at `c65d43e0` |
|---|---|
| A. Affected-unit recovery | **Closed.** `run_production` attempt > 1 imports hash-verified completed campaigns (ordered prefix, seals, provenance, audit co-tenancy, flags) and reruns from the interrupted campaign. Unit = `interrupted_campaign_and_audits`, matching R6 §8.4. Attempt 1 cannot import, "nothing to recover" is refused, and a non-allowlisted prior loss is refused. Remaining gaps are in findings F1/F3. |
| B. Fail-closed sharing flag | **Closed.** I re-ran my four probes with ledger IDs. A replaced monitor ID, zero rows against a 20-run ledger, a raw sample with a foreign process under clean flags, and `rows=None` → all `(False, reason)`. An audit sighting also forces `False`. Both production call sites pass ledger and worker-interval IDs. Residual: the resolver still returns `True` when called without ledger IDs. Make `ledger_run_ids` mandatory. |
| C. Audit co-tenancy | **Closed.** The default audit runner is monitored. `validate_audit_co_tenancy` reconciles against the C6 record. A shared-card audit timeout or OOM is a resource loss, and imports require `audit_monitoring=true`. |
| D. Sensitivity estimator | **Closed in text.** R6 §6.2 fully pre-specifies it: retention rule, n bands 0 / 1–5 / 6–11 / 12, PCG64(20261211) whole-start bootstrap with 10,000 draws, linear quantiles, a 15-row schema, and exact agreement with C7 at n = 12. Code still to be written, reviewed and bound before analysis, as R6 says. |
| E. Minors | Partial. `max_tokens == 4096` is **still not enforced** (positive only, L1292–1300). Renewal still copies `lease_held=true`. Both are listed in R6 §8.5(3). |

## New findings

**F1. A killed, reset or SIGTERMed driver leaves an attempt that cannot be recovered. Blocking.**
- Recovery requires a sealed `STOP.json` with an allowlisted `loss_type` (`_validate_prior_attempts_data`,
  `recoverable = … loss_type in ALLOWLISTED_INFRA_LOSSES`).
- `loss_type` comes only from matching exception text (`classify_driver_loss`).
- The driver installs no signal handlers.

So the R1-CARD-SHARE (3) losses "a kill, a reset" can never produce a recoverable root: SIGKILL, host
reboot, the kernel OOM killer on the driver, a wrapper SIGTERM, or a TASL-2 power or SSH loss. The same
applies to any infrastructure failure whose text does not match. The stage would then be blocked unless the
code changes. Two fixes are needed:
- **Signal handling.** Install SIGTERM/SIGHUP/SIGINT handlers that raise a typed exception. Seal a STOP
  with an allowlisted type, for example `operator_freeze` or `confirmed_kill_or_reset`, classified only
  under the conditions in §8.4.
- **Operator reconciliation tool.** Add a reviewed, hash-bound tool for an unsealed dead root. It verifies
  the terminal job state and ownership, verifies every completed campaign's own seal, writes an operator
  STOP record naming the cause and the interrupted unit (coordinator-signed digest in the next binding),
  and seals the root.

Test both with fabricated kills during search and during C6. This is what R6 §8.4 calls the "reviewed
operator procedure". It does not yet exist.

**F2. The wrapper kills the driver on the first failed heartbeat. Blocking; it also contradicts R6 §8.3(3).**
`_read_sender` sets `first_heartbeat_failure` on the first `HEARTBEAT_FAILED` line. The main loop then
`_terminate`s the driver (5 s grace). R6 says "freeze new dispatch, log and alert, check ownership". Killing
the in-flight campaign is a different action.

Over ~45 h at one beat per 5 s (~32,000 beats with 5 s HTTP timeouts across the tailnet), at least one
transient failure is likely. Each one would now abort a campaign and, through F1, leave an unrecoverable
root.

Recommended rule:
- First failure: alert, and write a freeze marker that the driver checks before each admission, so no new
  campaign starts.
- Sender exit after 3 failures, or an identity change: terminate the driver through the F1 handler, which
  seals an allowlisted STOP.
- Otherwise rely on the watchdog. After 20 s of silence it releases the proposer. The in-flight call then
  fails, and the driver seals a `manager_transport_loss`.

Rebind R6 §8.3 to the implemented rule.

**F3. A second loss on the same unit blocks production permanently. Mandatory.**
`run_production` raises "a second loss on the same unit stops automation" whenever the latest failed unit
appeared in any earlier attempt. There is no override. R1-CARD-SHARE (3) says "the number of attempts is not
limited". R6 §8.4 intends "escalate for reconciliation before any further action", not a permanent refusal.
Long Breakout campaigns on a shared TASL-2 can plausibly lose the same unit twice.

Add an escalation input: a coordinator-signed record, hash-bound in the launch binding, that names the unit
and its prior losses and authorizes one further attempt. Test it.

**F4. Host binding: real validation gap shown by fixture artefacts. Mandatory; see the §8.3 resolution
below.**
- `validate_watchdog_config` checks hashes and that `pinned_argv` equals the watchdog argv. It never
  relates the client `base_url` to the listener's `--bind/--port`, nor the watchdog `--lease` /
  `--proposer-dir` to the TASL-7 proposer attestation (`lease_path`) or identity.
- `walk_production_paths` checks `--lease` and `--proposer-dir` as local files and directories on the
  driver host (TASL-2).
- Neither the wrapper nor `ReleaseGuard` calls `GET /health`.

The fixture values (loopback 18090 against TASL-7:8097; the worker's first lease path) are synthetic. Even
so, the code would accept the same mismatch in production. The lease case is not detectable by strings in
any case: in the smoke both hosts used the identical path `/home/dowling/r1_locks/gpu0.lock`. A misrouted
URL (the launch-08 `.51`/`.50` confusion, or a stale watchdog on the same port) would accept heartbeats while
the real proposer is never released.

**F5. Minor.**
- The resolver accepts calls without a ledger (F-B residual).
- `max_tokens` is not enforced (E).
- The sender's identity fallback differs by platform (`proc:` / `psutil:` / `ps:`). That is fine on Linux,
  but Gate A should confirm that the `proc:` scheme is used on both hosts, so the wrapper and sender tokens
  agree.
- Local's matched full suite for `c65d43e0` is not reported yet. The component watchdog suite covers
  `8f137627` only, and the sender changed since then (`a0192dc4` → `b9c950f1`).

## Recommended resolution of R6 §8.3 (two hosts)

1. **Static.** Require `urlparse(watchdog.base_url).port == int(watchdog_argv[--port])`. The host may differ,
   because the smoke legitimately used client `.50` against bind `.51`, but both must be bound. Treat the
   watchdog-side `--proposer-dir`, `--lease` and `--token-file` as **remote (TASL-7)** kinds. Do not check
   them on TASL-2. Require `--lease` == the TASL-7 proposer attestation's `lease_path` and `--proposer-dir`
   == the identity's proposer directory.
2. **TASL-7 attestation.** Compute writes a hash-bound TASL-7 record (watchdog PID and `/proc` start-time
   identity, exact argv read from `/proc/<pid>/cmdline`, file sha256s, proposer-dir listing, lease holder)
   at staging. This works like the proposer attestation, and the launch binding pins it.
3. **Live, before the first heartbeat and at every root check.** The driver/wrapper calls
   `GET {base_url}/health` and requires all of the following, else STOP before dispatch:
   - `status=ok`, `released=false`;
   - `pid` == the attested watchdog PID;
   - `proposer_dir` and `lease_path` == the bound argv;
   - after the first beat, `armed=true` with `count` increasing.
4. **Gate A negatives.** Wrong port, substituted lease, missing remote directory, a second watchdog on
   another port, and a stale watchdog from a prior attempt.

## Recommended resolution of R6 §8.5

Accept the §8.5 table as the Gate-A acceptance list, with these changes before signature:
- add F1–F3 as code items with tests (kill and reset recovery through the operator tool; freeze semantics;
  escalation record);
- enforce `max_tokens == 4096` and make `ledger_run_ids` mandatory in the resolver;
- for lease ownership on renewal, either observe the TASL-7 flock holder through the TASL-7 record in (2)
  at each root, or state explicitly that the adapter's `lease_path` plus Compute's per-round G8-2 check is
  the accepted evidence;
- keep the open checks 1–4 as Gate A rehearsals: interrupt campaign k during search and during C6, require
  byte-identical 1…k−1 and one fresh k, and 144 unique completions.

## Definitive list before the coordinator signs

1. **Code.** F1 (signal handling + operator reconciliation tool), F2 (freeze-not-kill), F3 (escalation
   record), F4 (static port/remote-kind checks + live `/health` identity check + TASL-7 watchdog
   attestation), `max_tokens == 4096`, mandatory ledger IDs. Rehash everything and re-run independent code
   review.
2. **Suites.** Local's matched full paper suite at the final integrated tip against `97417f5e`/`25c9355c`
   (zero new FAILED/ERROR IDs, no required skip); harness unchanged at `51c4a169` (G6-1 stands); focused
   lanes with zero skips on Linux, including both marker checks.
3. **R7 text.** Bind the final commit, tree and hashes; fill `integration_report_*`; record the F2 freeze
   rule, the F3 escalation rule and the F4 two-host procedure; keep §6.2 and §8.4 unchanged.
4. **Independent Tier E acceptance** of R7 and of the exact integrated commit.
5. **Hosts.**
   - TASL-2: reachable again, health and cgroup checks, zero foreign processes at admission.
   - TASL-7: the foreign 6 GiB process gone or reconciled. The proposer needs ~19.6 GB of GGUF weights
     plus KV on a 24 GB card, so a 6 GiB co-tenant likely prevents the proposer from starting at all.
   - Fresh proposer start after signature, attestation, and the hardened watchdog staged with `9>&-`.
6. **Gate A on TASL-2/TASL-7** (separate engineering authority), covering everything in R6 §8.3–8.5 and the
   F1–F4 negatives:
   - wrapper SIGKILL, driver loss, stalled client and failed release, all ≤ 60 s;
   - one transient heartbeat failure that does not kill the driver;
   - a >600 s reply under a simulated clock;
   - attestation at the 12 h and 24 h boundaries;
   - sidecar peak at call 80;
   - Breakout with no data directory, the 8 GiB scope and the fork/join probe;
   - the 3 × 4 stub rehearsal through C6;
   - interrupt-k recovery during search and during C6, plus a kill/reset recovery through the operator tool.
7. Report `max(150, reviewed central) = 150` GPU-h (plan 111.54) to the author. Then sign, followed by the
   separate production launch note and binding addendum.

---

# Integrated re-review — driver `a280d6dc`, R7 `3358d641` (15 Dec 2026, night)

**Targets.** `origin/local-20261215-02-d3c-production-driver` @ `a280d6dc2414bff076d57c044485df57c86dd6b9`
(tree `060e693c…`). R7 `docs/r1/authorizations/D3C_PREDECLARATION_DRAFT_20261215_R7.md` @ `3358d641`.
Read-only; tests and probes run in shared scratch clones.

**Verified.**
- **Hashes.** All nine R7 §3.4 hashes match the bytes at `a280d6dc`: driver `d593d855…`, tree module
  `85581ef1…`, runner `6ca8b0db…`, wrapper `9177031e…`, sender `2a525c21…`, watchdog `9f76088f…`, three
  test files.
- **Header and closure maps.** R7 header code fields match. Import-closure digests recomputed: paper 85
  files `5246c8e4…`, harness 14 files `9caca05d…` ✓.
- **Tree module.** `r1/c3/d3c_tree.py` (pinned baseline `863bb247…`) changed only to refuse a symlinked or
  non-regular `SHA256SUMS`. R7 binds the new hash separately for production and keeps the baseline pin for
  smoke history ✓. The C7 analysis bytes are unchanged (`da298be1…`).
- **Focused lanes.** `test_d3c_production.py` + wrapper + watchdog tests: **82 passed, 0 skipped** (macOS, Python 3.12.8, harness `51c4a169`), matching R17's 82.

## Verdict: ACCEPT WITH CHANGES (code); R7 not yet signable

My five items are closed, and the freeze choke point works. One defect class remains in the
loss-classification path: an *unstructured* STOP with `loss_type = null` can never be recovered. It is small to
fix, but it can strand the stage, so it is mandatory before signature. Everything else is Gate A and host work.

## My five items

| Item | Status at `a280d6dc` |
|---|---|
| F1 kill/reset recovery | **Closed.** SIGTERM, SIGINT and SIGHUP handlers raise `StructuredDriverLoss(confirmed_kill_or_reset)` and seal a STOP. `reconcile_attempt_root` (CLI `--reconcile-root`) writes a signed `RECONCILIATION.json` (`host_or_kill`) for an unsealed dead root after verifying the signed note, binding and fresh-root declaration and every journaled completion's own seal. Both loss types are allowlisted. |
| F2 freeze, not kill | **Closed.** The first `HEARTBEAT_FAILED` writes a sibling marker `<root>.heartbeat-freeze.json`, and `HEARTBEAT_OK` clears it. The driver is terminated (through the F1 handler, giving a structured STOP) only on sender exit, an identity change, or a marker write/clear failure. |
| F3 second loss | **Closed.** A coordinator-signed `r1_d3c_recovery_escalation/v1` record, hash-bound in the prior-attempts receipt, authorizes one further attempt. Duplicates are refused. |
| F4 two-host binding | **Closed in code.** `base_url` port must equal watchdog `--port`. A TASL-7 watchdog attestation (pid, `/proc` identity, argv, sha) is bound. `ReleaseGuard.check_health` requires `status=ok`, `released=false`, and `pid`/`proposer_dir`/`lease_path` equal to the attestation, plus an armed, non-decreasing heartbeat count with silence below the timeout. It runs at every dispatch. The live check needs Gate A on Linux. |
| F5 minors | **Closed.** `max_tokens == 4096` is enforced (L1545). `ledger_run_ids` is now mandatory: a sentinel default fails closed. |

## Freeze choke point — tried each dispatch kind during a freeze

`_DispatchGate.wait_ready()` is the only gate, and it is called immediately before:
- the manager LLM call (`timed_chat`);
- every base worker run, which covers baseline, proposal, retry and verification runs: the harness
  `campaign_v2_diff` launches all of them through `runner.run`, the only two launch sites (L666/L681);
- every C6 audit seed (the audit runner's `run`);
- campaign entry.

Probe results with a marker owned by a live PID:

| Probe | Result |
|---|---|
| Worker/verify run, manager call, audit seed (each gated call, live-owner marker) | **blocked** for the whole freeze, and proceeded only after the marker was removed (3/3) |
| Marker owned by a dead PID | `StructuredDriverLoss` (allowlisted kill/reset) ✓ |
| Malformed marker | STOP ✓ |
| **Dangling symlink at the marker path** | `wait_ready` never returns: a **busy loop** that calls `check_health` (a GET to TASL-7) with no sleep. `_read_freeze_marker_owner` raises `FileNotFoundError`, which breaks the inner wait, and the outer loop sees `is_symlink()`. This is minor (only operator error or tampering creates it), but it hammers the watchdog. Treat a symlinked marker as malformed, which is a STOP. |

An in-flight call is not interrupted; the gate sits before each launch. This matches R7 ("an in-flight call
finishes without replay and the next call waits").

## Remaining defect (mandatory)

**G1. Unstructured STOPs are unrecoverable, and several are plainly infrastructure failures.**
- Recovery requires the prior STOP's `loss_type` to be allowlisted (L4618). Reconciliation refuses any root
  that already has `STOP.json`. The escalation record covers only second losses.
- `classify_driver_loss` still matches exception text. I confirmed `None` for:
  - **a failed `/health` GET at the dispatch gate** ("the release watchdog /health failed: …"), which
    `ReleaseGuard._open_json` raises as a plain `ProductionStop`;
  - **the R1-D3C-MONITOR-RETRY three-failure STOP** ("co-tenancy monitoring failed: …").

The gate makes thousands of `/health` calls in production (every worker run, call and audit seed: ~10^4).
After a >20 s partition the watchdog releases the proposer and exits. The next gate call then fails with
connection refused, and that would seal an unrecoverable STOP. The monitor STOP is the same class the smoke
treated as an infrastructure loss (launch-06) and retried.

Fix:
1. Raise `StructuredDriverLoss(confirmed_lost_connection)` for watchdog transport errors and for
   `released=true` observed at the gate.
2. Raise a structured monitor-failure loss for three failed samples. That needs a new allowlisted type,
   which R7 must name.
3. Keep identity mismatches (pid, `proposer_dir`, lease) as non-recoverable STOPs.
4. Add a coordinator-signed **reclassification** record, symmetric to the escalation record, for a sealed
   STOP whose cause is later confirmed to be infrastructure. Otherwise any future unanticipated
   infrastructure exception strands the stage.

Test each path, then rebind and review.

## R7 vs code

R7 §§3.4, 6.2, 8.2–8.5 match the implementation as checked:
- unit = interrupted campaign + audits;
- freeze-then-stop wording;
- escalation;
- TASL-7 attestation and live `/health`;
- `max_tokens` 4096;
- mandatory ledger;
- audit monitoring.

Two gaps:
- R7 is silent on G1. It should state which losses are structured and allowlisted, and the
  reclassification route.
- The matched suite is on Local's environment (169 F / 28 E / 178 skips at both `97417f5e` and
  `a280d6dc`; ID-list sha `d140e87f…`). R7 rightly requires a comparison at the exact signed commits and
  the six Linux checks. The earlier Linux run used the trackp-gpu venv on TASL-7 (97 F / 11 E / 123 skips
  at `97417f5e`), so the launch receipt must name its interpreter and host.

## Definitive list before the coordinator signs

1. **Code.** G1 (structured health/watchdog transport and released losses; structured monitor-failure loss;
   signed reclassification record) and the symlinked-marker STOP. Rehash, re-run the focused lanes, and get
   an independent code review of the delta.
2. **Suites.** The matched full paper suite at the final tip against the exact signed base, on the Linux
   launch interpreter (zero new FAILED/ERROR IDs, no required skip). Harness unchanged at `51c4a169`.
3. **R8 text.** Bind the final commit, tree and hashes and the integration report. Add the G1 loss
   taxonomy and reclassification rule. Everything else in R7 stays.
4. **Independent joint Tier-E acceptance** of R8 and of that exact commit.
5. **Author report.** Report `max(150, reviewed central) = 150` GPU-h (plan 111.54) to the author before
   signing.
6. **After signing, before production (not signature blockers, but no launch without them).**
   - **Hosts.** TASL-2 back and healthy. TASL-7's foreign 6 GiB process gone; a ~19.6 GB proposer plus KV
     likely cannot start beside it on 24 GB. Fresh post-signature proposer attestation and TASL-7 watchdog
     attestation, staged with `9>&-`.
   - **Gate A on TASL-2/TASL-7** under separate engineering authority. Cover R7 §8.3–8.5 in full, including:
     - the six Linux checks;
     - wrapper SIGKILL, driver loss, stalled client and failed release, all ≤ 60 s;
     - a transient heartbeat failure → freeze → resume with no lost work;
     - a >20 s partition → structured recoverable STOP (G1);
     - a >600 s reply under a simulated clock;
     - attestation at the 12 h and 24 h boundaries;
     - sidecar peak at call 80;
     - Breakout with no data directory, the 8 GiB scope and the fork/join probe;
     - the 3 × 4 stub rehearsal through C6;
     - interrupt-k recovery during search and during C6;
     - kill/reset recovery through `--reconcile-root`;
     - a second-loss escalation.
   - **Launch.** Separately reviewed launch note and binding addendum (rebuilt `paper_file_pins` including
     the new tree module).
