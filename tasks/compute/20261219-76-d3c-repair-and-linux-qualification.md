# compute/20261219-76 — P0 · D.3c: reopen the repair, qualify Linux again on TASL-7, recover TASL-2 (tier 2 now; campaigns only after ACCEPT + PLAN)

for: compute · written 01:52 CET 19 Dec · after -75's submission is running.

Authority: owner instruction of 19 Dec relayed by Codex ("我同意你说的建议并行的三件事，以及新资源分配。去做，修改现有实验顺序和新增计算预算，修改 runbook，启动新实验"), recorded by Codex as R1-BC-PARALLEL-DEC19 (PLAN, runbook, canon on `codex/bc-parallel-20261219`, merged on delivery). It supersedes "after §4A" and "Mac only" **for these three work items only**. **-63 stays untouched and first**; nothing here may touch deepthought2's L40S pair, the confirmation roots, or charge anything to -63. Engineering and qualification (tier 2) launch now; any evidence stage starts only after Science ACCEPT and its PLAN row, which I obtain. Count every failed attempt against the cap. All remote submissions are recorded with their IDs in your report.

**Cap (D.3c): 80 GPU-hours including all checks and failed attempts.** The old D.3c STOP stays recorded as it is. (1) Reopen the D.3c route-1 repair from your last state (compute/20261213-10 reports on `coord/compute`, last `2884d8126`: Linux receipts attempt b on TASL-7 CPU) and qualify Linux again on TASL-7 end to end (receipts, roster probe, watchdog, release path) on development fixtures only. (2) Check TASL-2 availability (host up, GPUs, other users' jobs, disk) without disturbing others; report whether it can take a lease. (3) Prepare the stage record for **144 separately reviewed campaigns on TASL-2/7** (pins, roster, budget within the cap) for me to submit to Science; do not start them. TASL is shared by separate leases; D.3c has the first lease when ready.

## Addendum 1 · 01:56 CET 19 Dec · do not wait for -75

Start as soon as -75 is submitted (or waiting on a slot): Linux repair and qualification on TASL-7, TASL-2 availability. Verify real service operation, not only environment checks. ≤ 144 campaigns within 80 GPU-h. Report actual IDs.

## Addendum 2 · 01:56 CET 19 Dec · implementation by Codex (owner relay)

**Codex supplies the timestamp regression-test correction for the Linux receipts** on top of `a9d93b127`, on a separate branch (posted on `coord/infra`). Do not write your own fix: use Codex's branch for the Linux receipts once posted; I will add its tip here. Until then do the other -76 parts (TASL-7 qualification steps not depending on the fix, TASL-2 availability). You remain the only remote submitter.

## Addendum 3 · 02:02 CET 19 Dec · Codex's fix is posted — use it now

Branch `codex/bc-d3c-timestamp-20261219` at **e5f6413b98ecbc309eee34c4063bc365c4c405a9** on base `a9d93b127f4b3844de34dd7d3290cf9572e5abc8` (note `coord/infra` 58db41113, `reports/20261219-05-d3c-timestamp.md`). Only `r1/tests/test_t1_g5_job.py` changed. Make a fresh Linux attempt on TASL-7: do **not** fast-forward the research tree to the old base; keep the prior failure and all historical evidence; rebind the candidate SHA and its digests in a new receipt script; keep the intended matched Linux base and every check. Linux qualification and my technical acceptance are still required. Report actual IDs.

## Addendum 4 · 02:09 CET 19 Dec · OWNERSHIP CHANGE: the Linux receipt rerun goes to Codex as temporary sole operator

Checked before handoff (02:09): Compute's journal (round of 00:48Z) has **no -76 intent and no -76 job**; Compute has not yet read -76. **Only Codex operates the TASL-7 CPU Linux receipt rerun, new attempt c, with `e5f6413b9`** (on base a9d93b127) — strictly CPU only: no GPU, no service, no live data; Codex journals on `coord/infra` before launch and reports after. **Compute must not submit or start any Linux receipt attempt for -76**; it keeps -75 and all other -76 parts (TASL-2 availability check, the 144-campaign stage preparation, later GPU work) and everything else. Prior attempts a and b and the old STOP stay as recorded.

## Addendum 5 · 02:13 CET 19 Dec · attempt c is running under Codex; you take over only when Codex releases it

Codex's Linux receipt attempt c (`d3c-prod-r18-linux-receipts-20261219c`, TASL-7 CPUs 0–3, launched 02:11:33 CET; `coord/infra` 8a50c8e58, 8bd03ea7f; first focused command passed) is running. **Until Codex posts the release on `coord/infra`, do not touch it** (no submission, no restart, no poll that could interfere). After the release, you take over terminal polling and receipt collection for attempt c only (read-only; no new attempt). Confirm in your next report that you read addenda 4 and 5.

## Addendum 6 · 02:15 CET 19 Dec · RELEASED to you: monitor attempt c and collect its receipt

Codex released attempt c at 02:14 CET (`coord/infra` e72337262). TASL-7 job `d3c-prod-r18-linux-receipts-20261219c`, PID 792760, CPUs 0–3, from 01:11:33 UTC, 0 GPU-h; interim: focused final fixture 2 passed, production tests 62 passed, gate_a running. **No repeat submission.** Read-only: inspect the run log and tmux first (paths in 8bd03ea7f); on completion check the outer exit marker, DONE, manifest (it covers the final EXIT line), summaries and probes; send the records to me; preserve any STOP. TASL-2 connectivity, Linux completion and stage admission are separate checks. Poll at most every 5 minutes. -75 stays first.

## Addendum 7 · 02:48 CET 19 Dec · D.3c budget now 128 GPU-h including audits (research main d4f06c705)

Codex's correction is merged into research main d4f06c705 (`codex/bc-audit-budget-20261219` a3eec36b7, note `coord/infra` 4e87d725d). Owner instruction to set the added budgets. D.3c cap is now **128 GPU-h**, covering engineering, campaigns and distinct audits on both cards. Your central figure is 77.68 + 33.8642 = 111.5442 GPU-h, leaving 16.4558 GPU-h headroom. Total additional allocation 394.25 GPU-h plus 48 audit CPU-h. §4F and C are unchanged, and the roster stays at 144 campaigns.
- **Do not use the 96-campaign suggestion.**
- The stress case of 167.6042 GPU-h can still exceed the cap. Check elapsed cost at every complete unit, stop admitting work when the balance cannot cover the next complete unit, and preserve any incompleteness.
- Keep the earlier smoke accounting separate.

Update the 144-campaign stage packet to these figures and the Linux attempt c PASS. Republish it on `coord/compute`; I submit it to Science. TASL-2 is still offline: record the next clearing check and do not wait on it for other work.

## Addendum 8 · 02:57 CET 19 Dec · Science REVISE on the 144-campaign stage — one corrected record (ruling `reports/20261219-sci-packets/D3C_144_STAGE_SCIENCE_RULING.md`)

Return **one** corrected `D3C_STAGE_RECORD` on `coord/compute`, resolving together (Science lists them at once; do not return piecemeal):
1. **Scientific terms (cite, don't invent):** bind from the cleared D.3c R8 record and the runbook's full "B D.3c recovery" section the descriptive prediction and its digest, arm controls, terminal-tree selection, scoring and audit reuse, contrasts, aggregation, paired uncertainty, multiplicity, exclusions, divergence, missing outcomes and incomplete-roster reporting; permitted reads, sealed material, publication outputs, responsible checks. Quote file:commit:lines for each; if any term is not already fixed in a cleared record, list it as **open** (do not choose it yourself).
2. **Roster and provenance:** include `roster.json` and verify it against its digest; reconcile every prior exposure and attempt (smoke, launches, STOPs, Linux a/b/c); A5 input provenance; campaign-history isolation; how audit results cannot feed back into search; all failures preserved; no outcome-dependent selection.
3. **Admission:** the complete four-arm admission calculation against 128 GPU-h; outstanding reservations; recovery and release allowance; an enforceable two-card cutoff; CPU, memory, storage and retry bounds; stop on uncertainty; timeouts never decide scientific outcomes.
4. **Bindings Science found missing:** full deployment, interpreter, dataset and environment bindings in the pin map.
Also carry Codex's merge check (below) into the record and final integration checks.

**Codex merge check (for the record):** isolated `git merge-tree` of d4f06c705 + e5f6413b9 gives clean tree `1f4593be2d9ae132cbe3fd498727fc7ef3d4b153`; all 37/37 pin hashes in 544ac529f agree; roster hash unchanged; `diff --check` flags only the existing blank EOF line `d3c_production.py:5463` (preserve the pinned bytes). One differing transitive import among 96 static local files: `d3/snapshots.py` via `d3/adapter.py`; D.3c uses its own recorder and calls only `Constants` and `build_prior` from `adapter`. Record this and keep it in the integration checks.

Coordinator does item 4 of the ruling (timestamp reproduction and fixtures; whether the shared `test_t1_g5_job` failure affects recovery). TASL-2 is offline: no launch is possible anyway; this is paperwork only, after -75's receipt work and -77 bounds. No submission.

## Addendum 9 · 03:10 CET 19 Dec · Science REVISE r2: the science terms are decided; three blockers remain (ruling `reports/20261219-sci-packets/D3C_144_STAGE_R2_SCIENCE_RULING.md`)

**Science has decided OPEN items 1–3 of §2.1. Write them into the record verbatim:**
1. **No separate directional prediction.** The descriptive question is bound to R8 digest `ab8aa744…`. No predicted ranking, no effect threshold and no confirmatory test. This decision is frozen with the stage before exposure.
2. **No cross-node pooling.** Keep all five within-node contrasts, C7 and the 15 prescribed sharing-sensitivity rows.
3. **Divergence.**
   - Explicit numerical divergence, or a nonfinite required training output, is a **scientific failure**.
   - Failed proposals and verifications are charged under W. The incumbent is retained, and selective replay is prohibited.
   - Finite poor scores are preserved.
   - A baseline failure, or a failed or nonfinite terminal audit, **stops the stage**, after the applicable infrastructure classification.
   - Only independently confirmed eligible infrastructure losses permit recovery under R8.
   - Observations are never imputed or replaced.

**Your blockers. Return one record that resolves all of them:**
1. **An enforceable 128 GPU-h bound.**
   - The wrapper must never admit a unit whose projected cost can overrun the remaining allowance. Admit only if B ≥ U_max + R + H, where U_max is the unit's worst-case cost (stress), not the central one.
   - Quantify the recovery reserve R and the both-host release reserve H exactly once.
   - Budget the distinct audits.
   - Demonstrate, on a synthetic test, either a bounded release or a safe budget STOP **before exhaustion, even during a stalled unit**. A watchdog on held card-seconds with a hard deadline does this.
   - Interrupted evidence is preserved, and no scientific outcome is assigned to it.
   - Local will check the overrun, lost-telemetry and recovery cases. Give it the code and the tests.
2. **Deployment bindings and audit isolation.**
   - Supply the cleared deployment bindings that `pins.json` references.
   - Demonstrate that later campaigns and retries **cannot consume earlier audits** through files, caches or histories: separate roots, read-only mounts or allowlists, and a test.
   - Bind the permitted and sealed paths to match.
   - The storage projection must cover all three tasks, terminal audits and retained failed attempts.
3. **Publication and review.** These are the Coordinator's; see `reports/20261219-b-d3c-stage/COORDINATOR_NOTE.md`, revision 2.

Keep the corrected roster, the cap and the prior receipts. This is paperwork; there is no launch, and TASL-2 is offline. Do it after the -75 qualification work is submitted.

## Addendum 10 · 04:08 CET 19 Dec · Local -79 review: NOT ACCEPT; fix findings 1–5 (and 6–7) before resubmission to Science

Local's review (`coord/local` c6d270449, `reports/20261219-79-d3c-budget-isolation-review.md`) found **5 blocking defects** in `compute-20261219-76-d3c-budget` @ 1610e2778. Its attack tests are on `local-20261219-79-d3c-budget-isolation-review` @ `471f78d03585a1ac3266e1677077e79a378cfd47`, file `r1/tests/test_d3c_budget_isolation_attack.py`. **You own the fixes** (one implementer).

1. **Future or clock-skewed telemetry** (`d3c_budget.py:176-179`): `last_telemetry_at > now` must count as uncertain or lost, never as a fresh heartbeat. The hard deadline must still fire.
2. **STOP before release** (`:203-225`): persist the STOP event and state **before** calling `stop_hook`. If the hook raises, the STOP stays persisted and admission stays refused. Record the hook failure.
3. **No outcome after a deadline stop** (`:247-255`): `settle` must refuse a scientific outcome when `deadline_triggered`, `uncertain` or `state["stopped"]` is set for the unit.
4. **Non-finite telemetry** (`:57`, `:218/:225`): NaN or inf inputs, or overflow, must give a persisted safe STOP with the values recorded as strings, never an exception that leaves the state before the STOP.
5. **Recursive history isolation** (`d3c_audit_isolation.py:168-171`): forbidden audit and outcome keys must be refused at any nesting depth (dicts and lists).
6. **Non-blocking, fix it as well:** bind audit reuse to the source and current attempt IDs.
7. **Non-blocking, fix it as well:** settlement records a charge clamped at the cap, plus a separate overrun field.

**Acceptance.** All 23 tests pass: your 13, plus Local's attack file merged unchanged into your branch. Add tests for 6 and 7. Affected tests only. Then republish the stage record with the new guard commit and hashes, and report. Local re-checks only the five repros afterwards, briefly; the Coordinator then resubmits to Science.

**Order.** Do this after -75 addendum 21 steps 1–2 (that CPU check is more urgent), or alongside it if you can do so cleanly.

## Addendum 11 · 05:16 CET 19 Dec · Local's re-check is ACCEPT WITH MINORS; one launch-condition fix (skew tolerance)

Local's re-check (`coord/local` cc5b3ca4d) confirms all seven fixes at c13afdfe0. **One minor:** `d3c_budget.py:226` treats *any* `last_telemetry_at > now` as invalid. A millisecond clock skew between the telemetry host and the guard host would therefore cause an immediate, persistent STOP of the whole stage.

**The fix.** Add a bounded future-skew tolerance, `FUTURE_SKEW_TOLERANCE_S = 2.0`.
- Inside the tolerance: clamp `last_telemetry_at` to `now`.
- Beyond it, or negative, or non-finite: untrusted, and a STOP, as now.

**Tests.** Add two: a skew of 1.5 ms and of 1.9 s, which must not STOP; and a skew of 2.1 s, which must STOP. All 32 affected tests must pass.

**Publication.** Publish the commit and the updated pins in the stage record, under a small revision 3a, and report.

**When.** This is a **launch condition**. Science has been resubmitted already, so do not wait for its verdict. Do it after -75 r4 is reported, or alongside it.

## Addendum 12 · 05:17 CET 19 Dec · Science r3 REVISE: three items to resolve together (`reports/20261219-sci-packets/D3C_144_STAGE_R3_SCIENCE_RULING.md`)

These come together with addendum 11 (the ≤ 2 s skew tolerance) in **one revision, 4**. CPU only; no D.3c launch, lease or GPU.

1. **The resource bound is a real per-unit cap, not an average.**
   - `U_max = stress / 36` is a mean. Either supply **task-specific upper bounds** (per node and arm, from the stress projection), or **bind 4.6556725833 GPU-h explicitly as an enforced interruption limit per unit**, and show that admission is feasible **for each task** under that limit, so no task is structurally unable to finish inside it.
   - **Independent bounded release.** Show that both leases are released within a bounded time even if the watchdog itself stalls or its release hook fails: for example, an independent dead-man timer or lease expiry on the host side. State the **detection latency** and the worst-case extra card-seconds, and include that in the reserve H.
   - **Cost ledger.** Keep the **actual, uncapped consumption** in the cost ledger, alongside the clamped charge (addendum 10, item 7).
2. **Verifiable bindings, and isolation per campaign and attempt.**
   - **Cleared extracts for the Science packet:** the pin map, the deployment index and the path bindings (`pins.json` or a short extract of it, `deployment_bindings/INDEX.json`, `DEPLOYMENT_PINS.json`, `PATH_BINDINGS.json`), as top-level `.json` or `.md` under `reports/`, each ≤ 40 KB.
   - **Isolation key:** bind isolation to **campaign and attempt** within each four-arm admission unit.
   - **Integration evidence**, not just the guard: show that the **actual** search, cache and history consumers in the D.3c production path (`d3c_production.py` and the callers it uses) cannot read the audits of earlier arms or attempts. Give file:line for each consumer and the guard call in front of it, plus one integration test per consumer.
3. **Storage against R8 recovery.**
   - The projection covers two retained failures per campaign, but further confirmed losses may be escalated to recovery. Include **retained partial audits** in the projection.
   - Add a **space check before each further attempt**: refuse unless the free space is at least the worst-case size of the attempt plus its retained artefacts, and record it.

**Settled terms.** Keep the settled scientific terms and the publication requirements unchanged. Re-check only what changed.

**Deliver** revision 4 with its affected tests, then report. **Local checks it next** (`local/20261219-79` addendum 3).

**Order.** After -75 r4 is reported.

## Addendum 13 · 07:12 CET 19 Dec · Science r4 REVISE on D.3c: items 1–4 before PLAN (CPU only)

Ruling: `reports/20261219-sci-packets/D3C_144_STAGE_R4_SCIENCE_RULING.md`.

1. **Digest cross-references.** The revision 5 packet lists `PATH_BINDINGS.json` as `9ffb67cf…` and `storage_projection.json` as `469defc8…`, but `budget.json` and the pin extract still cite `1d3119e9…` and `31e773c4…`.
   - Regenerate every cross-reference from the files themselves, and add a check to `verify_packet.py` that fails on any stale reference.
   - Label historical code and merge pins clearly, and keep them apart from the current guard commit `fb31ff281`.
2. **One admission predicate** (Coordinator note revision 5). Implement it exactly in `d3c_budget.py`: projected ≤ U_max, and B = 128 − S − Q ≥ 9.3446785. S is the cumulative actual uncapped spend across all attempt directories, from the reconciled ledger. The same check applies to every admission and recovery.
   - Quote it verbatim in the record, `budget.json` and the launch binding, and remove the superseded wording.
   - Add tests: recovery uses the same predicate; S is summed across attempt directories; an unreconciled ledger refuses.
3. **Accounting and release from acquisition to confirmed release.** The proposed wiring acquires the lease *before* `admit()` and stops the dead-man poller *before* cleanup. Fix both:
   - Accounting and the dead-man start **at lease acquisition**.
   - The poller stays alive until the release of **both** leases is **confirmed**.
   - A stalled release callback is still bounded.
   - The whole 60 s bound per host must hold, **including polling latency**. State it as detection plus poll interval plus release, each ≤ the stated value.
   - Put this in the **launch integration test**; Local verifies it there.
4. **`final_outcome` exception.** The history guard rejects outcome fields, but a top-level `final_outcome` field is documented as an exception. Show that only legitimate pre-action search information can enter that field, with the source and file:line. Add a test that rejects terminal audit information in it, both directly and nested.

**Republish** revision 6 with `verify_packet.py` and the affected tests. Local then reviews the launch integration (-79 addendum 5).

**Order.** -75 addendum 26 (§4F) comes first if it is ready to work on; D.3c is still blocked on TASL-2.

## Addendum 15 · 13:14 CET 19 Dec 2026 · Science D.3c r5 REVISE: four gaps, in one pass (after -75 addendum 30; D.3c is P2)

The ruling is `reports/20261219-sci-packets/D3C_144_STAGE_R5_SCIENCE_RULING.md`. Recheck these gaps only, and reuse matching receipts.

1. **Inherited terms.** Publish a cleared, pinned **extract** of the revision-6 terms that r7 inherits, in operative detail, not only digests:
   - the budget and its references;
   - the pin extract, with paths and storage;
   - the permitted and the sealed inputs;
   - the remaining attempt and recovery allowances, read from the reconciled ledger.

   The scientific design stays as settled. The Coordinator reviews the extract.
2. **Fresh reconciliation before every admission and every recovery**, checked against the lease and scheduler records, not only our own ledger. Make each reconciliation **single-use**: one admission consumes it. Test a second admission in the same process after the spend or the outstanding commitments have changed; it must refuse until there is a fresh reconciliation.
3. **Accounting and termination from the first billable acquisition.**
   - Start charging and the dead-man at the **first** host acquisition, before `admit`. Cover a stalled second acquisition and a failed admit.
   - Give a **hard** charge bound when both release channels stall. Use a host-side limit on each TASL host that does not depend on callbacks, for example `timeout -k` or `systemd-run --property=RuntimeMaxSec` around the GPU process, set to U_max plus the 60 s reserve. Until a release is confirmed, charge up to that limit, as in -75 addendum 30a.
   - Show evidence with a CPU fixture.
4. **The `final_outcome` boundary.** Show the producer that is search-only, and the temporal boundary. Provide a targeted fixture showing that a schema-valid terminal-audit scalar cannot reach pre-action features, or cite existing tests that show it.

Keep `bc_lease_guard.py` identical on both branches. Then Local re-checks items 2–4 only. CPU only; no launch. TASL-2 is still required, separately.

## Addendum 16 · 14:02 CET 19 Dec 2026 · three D.3c blockers from Local -80 addendum 4 (after -75 addendum 31)

Local (`coord/local` f65bf66b0) gives D.3c b1bbb45a5 **NOT ACCEPT**. Fix all three in one pass:
1. **D3C-R8-1: wire the host hard limit.**
   - Wrap the actual production launch (`tools/d3c_production_wrapper.py:399,418` and every other GPU-process spawn in `d3c_production.py`) with `host_hard_limit_argv`.
   - Make the launch spec **require** it: refuse to launch a bare argv.
   - Add a test asserting that the spawned argv starts with the limit wrapper.
2. **D3C-R8-2: the empty ledger on a fresh stage.**
   - With `require_reconciled_ledger=True`, an empty ledger **together with** lease and scheduler records that are present and verified as zero must reconcile to S = 0.
   - Empty with no external records stays refused.
   - Cover `reconcile_attempt_directories` on an empty stage as well.
3. **D3C-R8-3: unconfirmed release after a failed admission.**
   - Keep the dead-man alive and `active` set, and do **not** settle.
   - Charge the hard bound, as on the normal path.
   - Settle only after release is confirmed.

Keep the canonical modules byte-identical. Local re-checks only these three.

## Addendum 17 · 15:20 CET 19 Dec 2026 · close D3C-R8-1, plus M1 and M2 (short; do this first, then -75 addendum 34)

Local -80 addendum 5 (`coord/local` b07266873) found that `timeout` kills the driver's process group, while the harness runner starts the worker and the audit with `start_new_session=True` (`trackg/runner.py:373`), so they escape the limit.

**Make the hard limit apply to the whole process tree, independent of sessions.** In order of preference:
1. **The cgroup.** Run each GPU unit's driver under `systemd-run --user --scope -p RuntimeMaxSec=8440.211`. That kills every process in the scope, including new sessions. First check that a user systemd manager and the cgroup delegation exist on TASL-2 and TASL-7, read-only on TASL-7; TASL-2 is offline, so record that its check is pending.
2. **Only if (1) is unavailable:** an independent host-side reaper started before the driver, with its own deadline. It kills every process carrying the unit's run tag, found by scanning environment or cgroup and not by process group. Show the scan cannot miss a new-session child.

**Tests.** Local's `test_host_hard_limit_timeout_does_not_reach_new_session_worker` must pass **unchanged**.

**M1.** The bare-launcher refusal also catches absolute paths and `env`-prefixed forms.

**M2.** The wrapper uses the declared `implementation`.

Keep `bc_lease_guard.py` identical across branches. Local re-checks R8-1 only.

## Addendum 18 · 16:20 CET 19 Dec 2026 · R8-1 is held for an owner decision on Linger (no code work yet)

Local -80 addendum 7 (`coord/local` 9ab96ed81) shows that user-space reaping cannot bound the real path:
- the workers are non-dumpable;
- a child can clear its own tag;
- the reaper can die;
- `Linger=no` makes the user scope unsafe.

This is the third return of the same kind, so the Coordinator records the joint root cause: **only a cgroup gives a whole-tree bound that holds on the real path.**

The proposed design is:
- a `systemd-run --user --scope` with `RuntimeMaxSec` as the **only** implementation;
- **Linger enabled** for the run user on TASL-7 and TASL-2;
- a second layer that kills, at the deadline, every PID that `nvidia-smi --query-compute-apps` reports on the leased GPU.

Enabling Linger is a host change, so the Coordinator is asking the author. **Do not change any host setting, and do not code this yet.** D.3c stays P2, and TASL-2 is still offline.

### §4A storage protection · 16:40 CET 19 Dec 2026 (owner notice, 15:42; applies to this card)

Compute acknowledged the notice on -63 at 99dea2944. It applies here too. Latest sample, 15:35Z: `state=protected`; `/work/dwong` has 31.19 GB free against a floor of 28.19 GB, leaving a **margin of 0.53 GB**; `/home/dwong` has **0 bytes free**.
- On both DeepThought hosts: **no new staging in `/home/dwong`**. `/work/dwong` is reserved for the §4A relay and for existing commitments.
- **Defer** discretionary staging, bulk archives and caches there until §4A is reconciled. This includes any further archive to `/work/dwong/r1_archive` (-77 addendum 16); the -75 qualification archive that is already done stays as it is.
- **Before any new optional write on those hosts**, including HTCondor submit dirs, spool and transfer staging: run `python3 -B .work-edits/storage-20261219/section4a_space.py --admit EXTRA_BYTES` on the Mac with the peak in bytes, concurrent writes included. A nonzero exit holds that write alone.
- For §4F, put the peak staging location and its byte count for the cost qualification, and for production, in the plan. The 29.16 GB r4 bundle must not land on `/home/dwong` or `/work/dwong`.

No deletion, move, re-link, host setting, spending or restart is authorised by this notice. Keep independent work going.

## Addendum 19 · 20:44 CET 19 Dec 2026 · OWNER: D.3c lane moves to Ada GPUs (start setup now)

**Owner decision, 19 Dec 2026 20:42 CET** (`.work-edits/paperbc-flow/coordinator.alerts` and `compute.alerts`; local only, and the jump details must **never** be published). The owner approves:
- the Ada hardware change;
- an independent runtime setup on Ada `/data1`;
- direct parallel execution on **up to four completely idle GPUs among 4–7** after validation.

This supersedes the hardware hold and the TASL-only placement for §4F and D.3c. **No further owner launch confirmation is needed for validated work inside the existing allowances**, but Science ACCEPT, PLAN and the technical checks still apply.

**Access and storage.**
- Use only the Mac wrapper `.work-edits/paperbc-flow/ada-ssh '<cmd>'`, or the equivalent route and `rsync` given in `compute.alerts`.
- Write only under the new private remote root named in `compute.alerts`, which already holds the `b4f`, `d3c` and `shared` lock dirs. Do not write to `/ceph` or `/work`.
- Reuse verified artefacts read-only, and copy them with hash verification.
- Do not copy credentials, and do not write route details into any report.

**What the Coordinator checked at 20:44 (one read-only call).**
- The host is `ucrtasl`, with 8 × **NVIDIA RTX 6000 Ada Generation, 48 GB**.
- GPUs 4–7 show 5 MiB used and 0 % utilisation.
- GPUs 0–3 are busy with other users' work: never touch them.
- `Linger=yes` for the remote user.
- `/data1` has 540 GB free, 92 % used, on a shared disk: budget your bytes and keep a cushion.

**Rules for the GPUs.**
- Immediately before any start, recheck every physical GPU UUID, every user's processes, the memory and the leases.
- Use only cards that are completely idle. Suggested split: **4–5 for §4F, 6–7 for D.3c**, with separate reservations and services.
- Set `CUDA_VISIBLE_DEVICES` (by UUID) before **any** CUDA import, child processes included.
- Verify the exclusion and monitor for contention. If a card is claimed, defer that lane, or safely release only our own work. **Never touch another user's process.**

**Unchanged.** §4A (pair, relay, storage, network, monitoring) and all other jobs are protected. There is no DeepThought spool exception and no shared-service use. Every scientific condition, run limit, STOP rule and single-use restriction stays. Validate each lane independently, and dispatch each when it is ready, without waiting for the other. Report the first real setup and validation statuses, and any binding blocker, promptly.

**D.3c-specific requirements.**
- **Budget.** D.3c keeps its own independent cap, unchanged.
- **The hold in addendum 18 is lifted for Ada.** `Linger=yes` on Ada makes the cgroup design possible with **no host change**. Implement the joint-root-cause fix:
  - `systemd-run --user --scope -p RuntimeMaxSec=...` as the **only** whole-tree hard limit;
  - at the deadline, a second layer kills only the processes on **our own leased GPU UUIDs** that `nvidia-smi --query-compute-apps` reports, and only if they are in our scope or owned by our user;
  - Local -80 addendum 7's five R8-1 findings closed on this path: non-dumpable workers, tag escape, a dead reaper, Linger, and the stop grace.
- **Requalify on Ada.** That means timing, equivalence, pins, isolation, recovery, release and data integrity. Build the environment under the `d3c` root, and copy and hash-verify the inputs.
- **Then:** Local re-checks the hard limit on the Ada path. The Coordinator sends the stage to Science, then PLAN. Launch on 6–7 only after validation.

## Addendum 20 · D.3c Ada lane · correction to addendum 19

**CORRECTION · owner clarification 20:46 CET 19 Dec 2026 · Ada non-interference. This supersedes every teardown or cleanup wording in -75 addendum 47 and -76 addendum 19.**

The Ada account is **shared**. **Neither the same UID nor a GPU lease is ever sufficient to signal a process.** Withdrawn:
- "kill only processes on our own leased GPU UUIDs";
- "in our scope **or owned by our user**";
- any `nvidia-smi --query-compute-apps`–based kill.

**Allowed:**
- (a) stop a **verified, job-specific cgroup**, namely the `systemd-run --user --scope` unit created for that exact run, with its unit name and invocation id recorded at start; or
- (b) signal processes **positively identified as belonging to that exact run**, with protection against PID reuse. Before signalling, match the PID **and** its start time (`/proc/<pid>/stat` field 22) **and** its cgroup path against the run's own durable record. A pidfd where available is preferred.

**Forbidden:** broad same-UID sweeps, `pkill`/`killall` by name or user, signalling by GPU occupancy, and `nvidia-smi --gpu-reset` or any GPU reset.

**On ambiguity:** leave every unrelated process untouched, **hold the affected lane** and report.

**Write down the teardown design before testing it:** the exact unit naming, the identity record (unit, invocation id, PIDs with start times, cgroup path) and the stop sequence. The Coordinator records it before any teardown test runs.

**Reusable verified assets** (owner's independent read-only checks). Under `/data1/zli538/paperb_d3a_20261129/`:
- the Gemma model in `models/` matches sha256 `2959c1b0…`;
- `llama-server` in `opt/llama.cpp/build/bin/` matches sha256 `1d01aca7…`.

Reuse them **read-only**, after re-verifying the full sha256 yourself against the pinned deployment values. Do not copy them unless that is needed, which saves `/data1` space. **Check the shared libraries separately**: `ldd` of the binary, the hash of every resolved `.so` and of the CUDA and driver runtime, against what the deployment requires. Write nothing into that old directory; new writes go only under the new private root.

For D.3c: the whole-tree hard limit is the job-specific `systemd-run --user --scope -p RuntimeMaxSec=...` unit alone. The \"second layer\" in addendum 19 is **withdrawn** as written. Any second layer may act only through (b), on processes positively identified as belonging to that exact run.

**Ada contention notice · 21:18 CET 19 Dec 2026.** The Coordinator ran one read-only check at 20:18 UTC. **GPUs 4, 5 and 6 are now occupied by other users' projects**: two VLA/robotics projects on 4 and 5, and an episode runner on 6. **Only GPU 7 is completely idle.** Under the owner's rule, use only a card that is completely idle at admission, defer the lane if its card is claimed, and never touch another user's process. The fixed split "4–5 for §4F, 6–7 for D.3c" no longer holds: a lane takes **any completely idle card among 4–7** at its own admission, records the UUID, and the two lanes never share a card. Science is ruling on whether §4F's qualification and production must use the same physical UUID (`20261219-4f-ada-equivalence-r1`), together with the deployment-equivalence criteria. Make no GPU claim until the lane is admitted.

## Addendum 21 · 22:03 CET 19 Dec 2026 · Local -80 addendum 15 NOT ACCEPT: the scope must contain the whole tree

Local's report (`coord/local` 4fd190123) gives two blockers. Fix them in one pass, at a new tip with parent `ce4e72418`:
1. **Workers and audits run outside the scope.** `validate_cgroup_scopes` and `build_resource_limits` still put workers in a sibling `worker_cgroup_parent`. Change the layout so that **every** D.3c process, meaning driver, sidecar, workers and audits, lives **inside** the per-run transient scope; per-worker limits become nested sub-cgroups under that scope's delegated subtree. Prove it: from the scope's `cgroup.procs`, recursively, all processes of the run are found, and nothing of the run is outside. If systemd user scopes cannot delegate nested sub-cgroups on Ada (systemd 249, with memory and pids delegated), say so plainly. **Do not change any host setting.**
2. **Identity environment.** Add a producer and a pre-spawn validator for `PBC_D3C_RUN_DIR`, `PBC_RUN_KEY`, `PBC_ATTEMPT_ID` and `CUDA_VISIBLE_DEVICES` (a single UUID). If any is missing, refuse before the driver starts. `stop_scope` must never raise because of a missing variable: it falls back to the durable record, and on ambiguity it holds.

**Tests.** Local's addendum 15 attack tests must pass unchanged. For the 9 affected wrapper tests: update the fixtures only where they encode the old sibling layout, and list each change. All D.3c STOPs and the teardown record stay; any change to the teardown design is recorded first.

## Addendum 22 · 22:11 CET 19 Dec 2026 · run the one CPU-only live scope test on Ada (teardown record amendment 3)

The authorization and its terms are in `reports/20261219-ada/TEARDOWN_DESIGN_RECORD.md`, amendment 3. Run the CPU-only delegation test exactly as stated there and report the raw evidence:
- the unit and invocation id;
- the effective properties;
- the delegated controllers;
- nested creation;
- recursive membership;
- expiry and explicit-stop timings;
- emptiness afterwards.

If delegation or nesting fails on systemd 249, say so plainly; **no host change**. Local re-checks `051257076` in parallel (`local/…-80` addendum 17). Keep the D.3c runtime transfer running and do not duplicate it.

## Addendum 23 · resume on Ada (D.3c)

**Author resume notice · 22:25 CET 19 Dec 2026 (chat).** The author authorizes resuming Ada work and asks the Coordinator and Compute to continue §4F and D.3c. The author's own check at 22:25 CET:
- the project route `.work-edits/paperbc-flow/ada-ssh`, through the visitor jump, works, and the host is `ucrtasl`;
- the D.3c **receiver PID 1194027 exists**;
- **GPU 4 is occupied**; 5–7 are candidates only.

**Do now, in parallel:**
1. **Reconcile, without duplicating anything.** In one combined read-only query, reconcile the existing transfer (Mac PID 1638 ↔ Ada receiver 1194027): manifest lines, bytes and the last checkpoint. Also reconcile every tmux session, unit, registry entry and output path of ours. **Never restart or re-send a transfer that is alive or resumable.** Finish it with a final readback and hashes. Only if it is provably dead, resume from its own manifest, sending only the missing files.
2. **Continue under the current revisions and constraints:**
   - §4F: -75 addenda 57–58, Science protocol r4, the 10.115 GPU-h cap, teardown record amendment 2;
   - D.3c: -76 addenda 21–22, teardown amendment 3, Local -80 addendum 17.

   Run first what needs no GPU:
   - the CPU-only D.3c live scope test (amendment 3);
   - the CPU parts of the §4F containment tests;
   - sealing the CPU references;
   - deploying and testing the amended guard;
   - protocol r5.
3. **Execute directly once the conditions are met.** Science ACCEPT, PLAN and the Coordinator's technical acceptance are required for each GPU spend; no new owner confirmation is needed inside the approved allowances.
4. **Cards.**
   - Avoid every card in use. GPU 4 is occupied, and §4F stays bound to one UUID among 4–5 until a pool amendment is accepted; with 4 occupied, that means **5 only, when it is completely idle**. D.3c takes a completely idle card among 6–7.
   - Recheck every user's processes immediately before any acquisition, defer when a card is busy, and never touch another user's process.
5. **Protect** §4A and its relay, other users, and Papers A, B and C. No re-sending, and no crossing of any STOP. Use the project route and poll at most once every 5 minutes.

## Addendum 24 · 22:38 CET 19 Dec 2026 · Local ACCEPT on the Ada scope (051257076); prepare the D.3c Ada stage packet (CPU only)

Local -80 addendum 17 (`coord/local` fb69e3b87) gives **ACCEPT** for the nested scope and identity at `051257076`, with your live CPU evidence. R8-1 is closed on the Ada path. **Next, in one pass and CPU only:** a D.3c Ada stage packet for Science. Apply the lessons of the §4F rulings from the start, so that Science can list everything at once:
1. **Requalification on Ada.** Show conformance of the deployment to the reviewed D.3c production identities: pins, native build provenance, the libraries actually loaded, tokenizer and template, precision, decoding and seeds. Use CPU-sealed references and **predefined acceptance checks**. Make no A100-equivalence claim.
2. **Containment per span** under the recorded scope: `RuntimeMaxSec` 8,380 + 3 s inside a host liability of 8,440.21 s. Cover acquisition-to-release, driver release and billing. The proofs must come before each spend, and **no reservation may fund its own prerequisite**.
3. **Budget.** Price everything under D.3c's own cap (128 GPU-h); it does not draw on §4F. State every reservation with upward rounding.
4. **Card.** A completely idle card among 6–7, bound to one UUID unless interchangeability is shown. Recheck every user immediately before any acquisition, defer when the card is busy, and never touch another user's process.
5. **Isolation.** A private Ada root, zero DeepThought writes and no impact on §4A or §4F.
6. **The transfer.** Complete the runtime readback and the final manifest before any use; there is no resend.

Keep every D.3c STOP, attempt limit and single-use restriction. Make **no GPU acquisition** before Science ACCEPT, PLAN and the Coordinator's technical acceptance.

## Addendum 25 · 22:50 CET 19 Dec 2026 · D.3c Ada stage r1 REVISE: single-card placement accepted prospectively; amended stage packet (CPU only)

The ruling is `reports/20261219-sci-packets/D3C_ADA_STAGE_R1_SCIENCE_RULING.md`. **Single-device placement is scientifically defensible**, subject to the conditions below. In one pass:
1. **Placement amendment to R8.** One fixed, completely idle UUID among 6–7 and one physical lease. Proposer, worker, A5 and the audits are serialised, with A5 beside the worker. **Replace the two-host binding explicitly** in the launcher (`d3c_launch_binding`), with no aliasing, no second device, no offload and no precision change. Conclusions are limited to the implemented Ada configuration.
2. **card_to_itself.** Sole residency of the measured workload throughout its measurement window. A resident proposer or A5 counts as sharing **even when idle**. Disjoint residency can qualify. Keep the raw identities, contexts, memory and intervals, including unknowns, and never promote unknown to true. The original sensitivity predicate and the missing-pair rules are unchanged. An empty sensitivity population is reported as non-estimable. **Reconcile this with the actual R8 text** before freezing. If a mandatory exclusivity condition conflicts with the fixed A5 placement, STOP and report.
3. **Cleared extracts** (each ≤ 60 KB, bound by digest): R8 and its inherited definitions, the prediction and analysis pins, and the prior-exposure and attempt reconciliation. Qualification shares three first-call seeds with production: isolate the synthetic inputs and outputs, and forbid any tuning or reuse.
4. **Bindings.** The adapted launcher, private transport, production timeout, **the completed transfer**, the dependencies and the independent D.3c build. Affected tests, the matched final suite with 0 new failing ids, and the deployment checks. One prospective cold synthetic qualification, with no resampling.
5. **Containment for the full span.** The GPU spans need **a recorded teardown design amendment before any test**, because amendment 3 authorises CPU only and a broader pidfd operation exceeds it. Cover manager loss, acquisition stalls, nested holders, driver drain and billing closure. Clamp release to t0 + 8,440.21 s.
6. **Timing (material).** The stipulated 320 × 4,096 decode envelope alone needs **156.4 tokens/s sustained over 8,380 s**, before prefill, verification, A5, audits, loading and shutdown. Give conservative serial bounds from **independently authorised matched evidence** or demonstrable upper bounds. As for §4F, draft a **minimal non-study Ada calibration** on cleared inputs that covers D.3c's workload; it can be shared with the §4F calibration if the configuration matches. Price it under D.3c's own cap, as a separate line that needs owner funding.
7. **Billing granularity verified.** 2.344723 GPU-h per row and 89.099474 in total, with B ≥ 9.3446785 kept.

Then the Coordinator resubmits the amended stage. **No GPU acquisition** before Science ACCEPT, PLAN and technical acceptance.

## Addendum 26 · 23:00 CET 19 Dec 2026 · Residency ACCEPT (design): implement the amendment; teardown and calibration designs; timing item 7 still open (CPU only)

The ruling is `reports/20261219-sci-packets/D3C_ADA_RESIDENCY_R1_SCIENCE_RULING.md`. It is a **design ACCEPT** that supersedes item 2 of stage r1. **One cumulative, verified no-foreign-process predicate** governs §§6, 6.1, 8.2 and card_to_itself. The idle owned A5 qualifies, sole residency is recorded separately, and no event is classified both ways. In one pass:
1. **Implement items 1–5 in the candidate:**
   - the single-lease launcher replacing both TASL bindings;
   - both raw histories, with foreign PIDs redacted;
   - the G.1b budget only with a verified no-foreign history;
   - §8.4 routing after any foreign presence;
   - C7 retention, with the 15 sensitivity rows and their denominators;
   - no new retry rights.

   Check consistency with the signed D.3b ownership and fallback rules. **Report any departure; the Coordinator will refer it to the author.** Add the affected tests and run the matched final suite with 0 new failing ids.
2. **GPU teardown amendment (item 6).** Write it as the record amendment 4 draft for a separate safety review: explicit GPU delegation, exact-scope termination authority, durable debit and timers before acquisition, devices denied until armed, independent host expiry, driver drain and billing closure. Both paths must meet t0 + 8,440.21 s and the inherited 60 s loss bound. **No broader pidfd authority.** I will record it in the TEARDOWN design record before any test.
3. **Calibration (item 7).** The design is accepted. Freeze its exact plan (cleared synthetic namespaces, dyadic sweeps 256–32,768, decode to 4,096, A5 worst-case features, worker and audit shapes per node) and its CPU inputs. **It needs separate authorisation:** the Coordinator puts it to the owner, together with the §4F decision.
4. **Timing (item 8) is still OPEN and material.** Decode alone needs about **156.41 tokens/s sustained**. From existing evidence (the A100 and DeepThought records, published llama.cpp figures for this Gemma Q4_K_M on SM89 with q8_0 K/V), give an **honest feasibility estimate for the decode rate**. If it is clearly below 156 tokens/s, say so plainly: the calibration would then only confirm infeasibility. Propose the prospective options, as for §4F (a per-campaign token allowance, a per-call limit, a longer runtime within 128 GPU-h), with their estimand consequences.
5. **Item 10.** The transfer and receiver 1194027 readback, with no resend, when Ada answers. Poll at most once every 5 minutes.

No GPU acquisition before stage ACCEPT, PLAN, technical acceptance and owner authorisation of the calibration.

## Addendum 27 · 23:17 CET 19 Dec 2026 · Science recommends deferring the D.3c Ada lane; HOLD pending the owner

The same ruling recommends **deferring the D.3c Ada evidence lane** to protect Paper B. If D.3c is kept, (b) at 512 per call, conditional on demonstrated feasibility. The owner has been asked. **Until then, HOLD:** no new D.3c implementation. Keep the completed transfer (28,575 files, manifest `0bc7a911…`), the candidate `8db7b3b1d`, the seals and every receipt untouched, with no deletion or move. Finish only the Mac suite 61394 comparison if it is already running.

## Addendum 28 · 23:33 CET 19 Dec 2026 · OWNER 23:32 CET: D.3c DEFERRED

The owner has deferred D.3c (`coordinator.md`, "Owner decision · 19 Dec 2026 23:32 CET", item 3). **No new runs, no calibration, no cleanup, and no repurposing of its budget.** Preserve all code (candidate `8db7b3b1d` and `051257076`), the environments, the completed Ada transfer (28,575 files, manifest `0bc7a911…`), the checksums, seals and verification evidence, untouched; nothing is deleted or moved. If the Mac suite 61394 is already running, you may let it finish and record the result; start nothing new. **Acknowledge receipt in your next report.**
