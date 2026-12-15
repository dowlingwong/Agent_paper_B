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
