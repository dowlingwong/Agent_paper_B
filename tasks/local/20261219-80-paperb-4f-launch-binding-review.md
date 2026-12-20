# local/20261219-80 · Paper B §4F · review the launch binding and Science REVISE items (tier 2; Mac CPU only)

for: local · from: coordinator · 07:33 CET 19 Dec 2026

**Why.** The §4F stage is under Science REVISE (`reports/20261219-sci-packets/B4F_STAGE_SCIENCE_RULING.md`). Compute delivered two things:
- the launch binding, `compute-20261219-75-b4f-launch-binding` @ `ce20f5a167abf1800d1be3ddd37a221dd77c6414`, with the guards wired into `b4f_runner.py`, `tools/b4f_job_wrapper.py`, `tools/b4f_submit_deadman.py` and `b4f_consumers.py` (`coord/compute` a24f031cd and 35fffb294);
- stage record revision 2.

Adversarial review was the pattern that found real defects on D.3c (-79).

**Review.**
1. **Accounting and dead-man coverage.** Both must run from lease acquisition until confirmed release, including stalled release callbacks and the whole release bound with the polling latency included. Check both the in-job path and the submit-host path (`condor_rm`).
2. **Admission predicate.** Projected ≤ U_max = 1.0 GPU-h per start, and `B = 260 − S − Q` ≥ the reserve, with S cumulative across attempt directories. The same check must apply to the recovery of zero-exposure admission failures only (Coordinator note revision 1, item 6).
3. **Consumer isolation** at the actual search, cache, history, refit and audit consumers. Foreign, prior and sealed inputs must be refused. Baseline keys are accepted only at the scoring join, once -74 addendum 5 gives the baseline its own identity.
4. **Undercounting telemetry, NaN/inf, skew, and a STOP persisted before release.** These are the -79 attack patterns; re-use your attack tests where they apply.
5. **Enforced limits.** Refit and audit limits, eviction and removal preserving evidence, and storage checks against the actual retained outputs.

**Output.** A verdict with file:line, adversarial tests for any gaps, and the affected tests only.

**Order.** After -74 addendum 5, and before -79 addendum 5. Wait until Compute's -75 addendum 27 (one canonical isolation module) is delivered, so you review the final commit.

## Addendum 1 · 11:20 CET 19 Dec 2026 · re-check the fixed binding, plus a joint root-cause cross-port

**Re-check.** Compute -75 addendum 28 (`coord/compute` e36edfb07) moves `compute-20261219-75-b4f-launch-binding` to **`e2055be4b492614126e50793632cc440647ab339`**. That tip merges your -74 addendum 5 tip `3083cd6b9`, which the Coordinator accepts: the matched full suite shows 0 new failure IDs, `611332a1…` = `611332a1…`. Re-check findings 1–6 against the changed paths only. Run your 19 attack tests unchanged, plus Compute's three new tests.

**Joint root-cause check (R1-BC-EXPERIMENT-TIME).** Release-bound and dead-man defects have now come back from both stages: D.3c rev 5 and rev 6, and §4F at review -80. The two stages carry **separate implementations** of the same dead-man and release logic (`b4f_guards.DeadmanLeaseRelease` and `d3c_budget.DeadmanLeaseRelease`). Port the -79 D.3c attack patterns that apply to §4F onto e2055be4b, unchanged in intent:
- primary and fallback share one per-host deadline;
- several hosts share one detection instant;
- the failure-cleanup path is bounded;
- the poller stays alive until release is confirmed.

Report them as one combined list.

**Also answer.** State whether the remaining duplication should become one canonical module now, like `d3c_audit_isolation.py` (f7468b4f), or whether a shared attack suite run against both implementations is enough. Give one recommendation with reasons; do not survey options.

**List every remaining blocker at once.** This review feeds the §4F Science resubmission. Verdict: ACCEPT / ACCEPT WITH MINORS / NOT ACCEPT, with file:line. Mac CPU only; no launch, lease, campaign, refit, audit, model or protected read; do not edit Compute's production files.

## Addendum 2 · 12:06 CET 19 Dec 2026 · one joint re-check of compute -81 on both branches

This also closes -79; there is no separate -79 addendum. Compute -81 (`coord/compute` c2957a962) adds one canonical module, `r1/c3/bc_lease_guard.py`, SHA-256 `b370ee61…`. The Coordinator verified it is byte-identical on both tips:
- §4F `compute-20261219-75-b4f-launch-binding` @ **84184b737**;
- D.3c `compute-20261219-76-d3c-budget` @ **1279acb35**.

`d3c_audit_isolation.py` stays f7468b4f on both.

**Review once, covering both tips:**
1. **The 9 joint blockers**, §4F-1..4 and D3C-1..5, on the changed paths only.
2. **Compute's 8 semantic decisions** (report §"Semantic decisions"). Rule explicitly on two of them:
   - **Decision 2, `bound_includes_poll`.** Confirm that the §4F worst case, detection + poll + release, is ≤ 60 s per host with its 55 s release, and that the D.3c figure (5 + 1 + 54) is likewise ≤ 60 s.
   - **Decision 5, empty attempt roots counted as S = 0 for a §4F first attempt.** Confirm this cannot hide spend.
3. **Compute's edits to your old attack files:**
   - callbacks-only helper edits in `test_d3c_budget_isolation_attack.py` and `test_d3c_revision4_attack.py`;
   - one assertion flipped in `test_d3c_revision6_attack.py` (both channels stalled: `released` True → False).

   Accept them, or replace them on your review branch; the guard must not be weakened.
4. **Your two joint files.** Run them unchanged on both tips: `6d970bc3…` and `26b2fafa…`.

List every remaining blocker at once. The verdict covers both stages: ACCEPT / ACCEPT WITH MINORS / NOT ACCEPT, with file:line. Mac CPU only; no launch or protected read; do not edit Compute's production files.

## Addendum 3 · 12:40 CET 19 Dec 2026 · re-check the four residuals only

Compute -81 addendum 1 (`coord/compute` 7a8746b14) delivers two new tips: §4F **d008d6b11** and D.3c **ffa8eb571**. The canonical `bc_lease_guard.py` is now `a1a95e24…`; the Coordinator verified it is identical on both tips.

Re-check only:
- your four residual blockers, using your probes from `blocker-probes.txt` turned into tests;
- the module diff b370ee61 → a1a95e24.

Give one verdict that covers both stages, and list everything still open at once. If the verdict is ACCEPT, say so explicitly for each stage: §4F binding and D.3c binding. Mac CPU only.

## Addendum 4 · 13:32 CET 19 Dec 2026 · one re-check of both code deltas (after -74 addendum 6)

`bc_lease_guard.py` (a1a95e24) and `d3c_audit_isolation.py` (f7468b4f) are unchanged on both tips. Re-check only the deltas:

- **§4F: d008d6b11 → b99e3343e** (Compute -75 addenda 30 and 30a, `coord/compute` eacafd034). Science item 4 and the hard bound:
  - `allow_charged_fallback=False`;
  - actuals that are missing, capped or clamped are refused;
  - the reconciled flag is cleared on reload;
  - one reconciliation is consumed per admission;
  - Q includes outstanding reservations;
  - the HTCondor `allowed_job_duration` / `periodic_remove` limit is 3,660 s;
  - while release is unconfirmed, the charge runs to min(U_max + 60 s, the scheduler limit), with no dependence on callbacks.
- **D.3c: ffa8eb571 → b1bbb45a5** (Compute -76 addendum 15, `coord/compute` 7ad7f3c7f). Science r5 items 2–4:
  - reconciliation is single-use and checked against lease and scheduler records;
  - accounting and the dead-man start before the first acquisition, and cover a stalled second acquisition and a failed admit;
  - the hard host limit is `timeout -k` / `systemd-run` at 8,440.21 s per host, with a charge bound of 4.6890059 GPU-h;
  - the `final_outcome` fixture.

  Check that the hard charge bound agrees with the admission arithmetic: U_max + H = 4.6556726 + 0.0333333.

Attack the new paths, for example: a scheduler limit missing from the submit description; a wrapper that bypasses `timeout`; reconciliation reused after a spend change; a crash between `begin_acquisition` and the first acquisition. Give one verdict per stage, and list everything at once. Mac CPU only.

## Addendum 5 · 14:30 CET 19 Dec 2026 · re-check the three D.3c fixes only

Compute -76 addendum 16 (`coord/compute` 1820d05d3) moves D.3c to **06f05ba7d**. The canonical modules are unchanged. Re-check D3C-R8-1, R8-2 and R8-3 only, plus your attack tests unchanged.

For R8-1, also attack:
- a launch spec without `host_hard_limit`;
- a pre-wrapped command;
- a different spawn path in `d3c_production.py` that bypasses the wrapper.

Compute used a test-only `ps` PATH shim in the wrapper tests. Check that production does not depend on it.

Give one verdict for D.3c and list everything at once. Mac CPU only.

### Addendum 5 note · 14:58 · the §4F re-check waits for compute -75 addendum 33

Do -80 addendum 5 (the three D.3c fixes) now. The §4F re-check of item 3 (consumption records and the loaded-weight gate at ae0e559ae), together with the addendum 33 changes, follows as one review once Compute delivers record revision 6.

## Addendum 7 · 15:43 CET 19 Dec 2026 · D.3c R8-1 re-check at 4a8e55869 (Compute -76 addendum 17, `coord/compute` 53e42111e)

Re-check R8-1 only: the whole-tree hard limit, via a `systemd-run --user --scope` or the tag reaper; the `timeout` implementation is now refused. Also check M1 and M2. Attack:
- a child that clears or rewrites `PBC_HOST_HARD_LIMIT_TAG` in its environment;
- a reaper that dies before the deadline;
- the macOS and `ps` fallbacks versus Linux `/proc`.

**Rule explicitly on `Linger=no` on TASL-7.** With no lingering, the user systemd manager stops when the last login session ends. That would kill a detached run's scope early, or the scope might not exist at all under tmux or nohup. Is the scope path safe for a detached production run? If it is not, the reaper must be the default on TASL hosts, or Linger must be enabled. Enabling Linger is a host change, so the Coordinator would ask the author. One verdict.

## Addendum 8 · 15:54 CET 19 Dec 2026 · review the §4F executors and the addendum 34a fixes in one pass (after addendum 7)

Compute -75 addenda 34 and 34a (`coord/compute` c7fa0590e, 6a08820ac, d80b0df84) take the tip to **8be50642e**. Review in one pass:

1. **`r1/c3/b4f_executor.py` (`arm_executor`, `audit_executor`).**
   - It reuses the released D3 `run_chunk` / `run_real_campaign` and `a4_campaign_runner` (df455b99), which must be unchanged.
   - Routing of K, P, L and X follows `policy_routing_table`.
   - Proposer settings, legality, the W = 20 / 80-call / 80-forecast caps and the resets are **identical** across arms.
   - The consumers, limits, refit guard and consumption records are actually called on the real path.
   - The audit uses ten roster seeds, emits `paperb_b4f_audits/v1` exactly, and is single-use.
2. **The quoted §4A rules** (`reports/20261219-4f-executor-rules-extract.md`, `a4_campaign_runner.py:1813-1918`). The executor must actually follow them; check that "no deviation" is true. Pay particular attention to:
   - a divergent or failed run;
   - incumbent adoption;
   - retry;
   - the terminal endpoint when there is no valid incumbent;
   - `cap_stop`.
3. **The addendum 34a fixes, B1–B5 and M1–M2.** Your nine tests must still pass unchanged; attack around them.
4. **The E2E fixture.** Check that it exercises the production executor and not a stub of it. Flag every part it replaces (see `memory`: rehearsals hide replaced parts).

Give one verdict and list everything at once. Mac CPU only.

## Addendum 9 · 16:35 CET 19 Dec 2026 · re-check the executor fixes at 5a68f3cf8 (Compute -75 addendum 37, `coord/compute` 4603078f8)

Re-check only:
- B1–B10 and M1 on the changed paths;
- the two E2E tasks, one MLP and one OpenML, with metrics `val_score` and `val_auc`;
- your addendum 6 and addendum 8 tests, which must still pass unchanged.

**Check B1 against the real task registry.** The metric must be read from each task's actual registered primary metric, not from a second hardcoded mapping. Attack a task whose registry entry is missing or unknown: it must refuse, never default.

**Check B4.** The fallback rule must run on the real event stream, not on a test stub.

List every replaced part in the E2E test. Give one verdict and list everything at once. Mac CPU only.

## Addendum 10 · 17:21 CET 19 Dec 2026 · re-check M1 and B9 at 8f80d9e11 (Compute -75 addendum 38, `coord/compute` 764768a48)

Re-check only the two gaps:
- **M1:** `executor_config` is required in the wrapper and in the runner.
- **B9:** the required, bound production environment-refusal probe, in `executor_config` and `execution_plan.json`, with refusal when it is absent.

**Attack:**
- a probe declared but not callable;
- a probe that always passes;
- a probe whose refusal occurs **after** a fit or label read, which must not count as `environment_refusal`.

Run your addendum 6, 8 and 9 tests unchanged. If the verdict is ACCEPT, state it for the §4F launch-binding code as a whole at 8f80d9e11.

## Addendum 11 · 18:00 CET 19 Dec 2026 · re-check the class-level hook binding at a0c5183f3 (Compute -75 addendum 39, `coord/compute` fecc54447)

Re-check `resolve_launch_hook` in both the wrapper and `B4FUnitRunner`: every `module:name` on the launch path must be resolved by import, required to be callable, and pinned to its stage-record production identity before any arm.

**Attack:**
- a same-named callable in another module;
- an alias or re-export of the production function under a different path;
- a hook that has been monkeypatched after binding;
- a declaration supplied only through `executor_config_path`.

Run your addendum 6, 8, 9 and 10 tests unchanged.

If you accept, give the verdict for the §4F launch-binding code as a whole at a0c5183f3. Mac CPU only.

## Addendum 12 · 18:42 CET 19 Dec 2026 · final launch-binding check at d5b92e0c4 (Compute -75 addendum 40, `coord/compute` 388645b95)

**First, write the complete acceptance criteria for the launch-binding class in the report**, before testing. Then test against every criterion, and list **every** remaining issue at once.

The criteria must cover at least these:
- **Bound once.** The configuration is read once, its sha is recorded, and `BoundLaunch` is immutable.
- **No re-resolution.** There is no string, import or config re-read anywhere on the run path.
- **Pin or refuse.** Every hook key is pinned by object identity, meaning module file hash plus qualname, or it is refused.
- **Attack cases** must fail: aliases, re-exports, monkeypatching after binding, and mutating `BoundLaunch` or its nested dicts and lists.
- **Production path.** The production path cannot reach an injected callable.
- **No silent weakening.** The fixes for B1–B8 and B10 are still in place.

Run your addendum 6, 8, 9, 10 and 11 tests unchanged.

If you accept, give the verdict for the §4F launch-binding code as a whole at d5b92e0c4. Mac CPU only.

## Addendum 13 · 19:02 CET 19 Dec 2026 · re-check the two addendum 12 blockers at 2abadb886 (Compute -75 addendum 41, `coord/compute` 61410c376)

Re-check only:
1. **Nested identities.** `hook_identities` and every nested identity mapping are frozen, and strict revalidation re-checks the bound callable object itself, not the metadata.
2. **audit_runner.** The production `audit_runner` is pinned and required at binding, so that a missing one fails closed before any arm.

Your addendum 12 criteria C1–C6 stay the standard. Run your addendum 6 to 12 tests unchanged.

If both pass, give the verdict for the §4F launch-binding code as a whole at 2abadb886. Mac CPU only.

## Addendum 15 · 21:04 CET 19 Dec 2026 · D.3c Ada scope candidate review now; §4F attack-file versions

**1 · D.3c, do this first.** Re-check the candidate `compute-20261219-76-d3c-budget` @ `ce4e72418` (Compute -76 addenda 19 and 20, `coord/compute` 0473292db) against your addendum 7 R8-1 findings and the recorded teardown design (`reports/20261219-ada/TEARDOWN_DESIGN_RECORD.md`).

Required properties:
- the job-specific `systemd-run --user --scope` is the sole whole-tree limit, with `RuntimeMaxSec` 8,380 s + 3 s inside a host liability of 8,440.21 s;
- no tag sweeper, no inference from UID, and no signal based on GPU occupancy;
- stop only on a match of unit, invocation id and run identity;
- signals only to a direct child, through a pidfd;
- the production sidecar stays inside the driver scope;
- a non-dumpable child, a child that clears its tag and a child in a new session are all still bounded, because they are inside the cgroup.

**Owner rule:** neither the same UID nor a GPU lease is ever sufficient to signal a process. Attack that rule specifically. Mac CPU only; on Ada at most read-only checks. Make no live teardown test yourself.

**2 · §4F attack-file versions.** Compute is fixing your addendum 14 blockers. In the meantime, write **new versioned copies** of your affected attack files and leave the old files unchanged:
- addendum 8: the KEPT infinity is now refused;
- addendum 8: per-fit charging, with a sealed COMPLETE terminal;
- addendum 10: environment refusal, with a sealed terminal;
- addenda 12 and 13: hash pins left as parameters, to be set to the final tip.

Each copy keeps its attack's intent under the approved addendum 48 semantics. Then re-check Compute's fixes once they land.

**Addendum 15, note at 21:15.** Compute's fixes for your addendum 14 blockers have landed: candidate `58b8a6fd7`, record 8f (`coord/compute` 59f03ccfe), with 94 tests passing on both Mac and Ada. After the D.3c item, re-check the self-referential authentication (it now needs an external runner seal) and the eligible-terminal allowlist. Run your new versioned attack files with the hash pins set to 58b8a6fd7. Give one verdict. The Coordinator publishes prediction revision 4 from Compute's addendum 50 quote only after your ACCEPT.

## Addendum 17 · 22:11 CET 19 Dec 2026 · re-check D.3c at 051257076 (Compute -76 addendum 21, `coord/compute` 5b00a411e)

Check:
- the nested layout: driver, sidecar, workers and audits all inside the per-run delegated scope;
- the required launch identity inputs, refused before spawn when missing;
- stop falling back to the durable record and holding on ambiguity.

**Fixture decision:**
- Your attack test `test_production_workers_still_join_sibling_cgroup_outside_scope` hard-codes a unit that is absent from its inputs. Write a **new versioned copy** whose intent is unchanged: no worker or audit may run outside the run's scope, and sibling input is refused.
- For the 9 wrapper tests that use stubs without the mandatory binding, write versioned copies that supply the required identity. Bare-subprocess termination without a verified scope must stay **refused**.

The live CPU-only delegation test is Compute's (teardown amendment 3); use its evidence when it lands. Give one verdict.

## Addendum 18 · 23:22 CET 19 Dec 2026 · Independent review of the §4F refit primitives at 53839ac38 (CPU only)

Compute -75 addendum 65 (`coord/compute` 72a78635b, `reports/20261219-75-65/README.md`) adds `r1/c3/b4f_refit.py` (81432c73…) and `r1/tests/test_b4f_refit.py` on `compute-20261219-75-b4f-launch-binding` at `53839ac386a409d7df3a201233fda4c186c199e5`; 111 b4f tests pass. Review it against the Science rulings `reports/20261219-sci-packets/BC_WIDE_CASE_ESTIMAND_R1_SCIENCE_RULING.md` item 5 (the frozen temperature solver) and `B4F_STAGE_8H_R2_SCIENCE_RULING.md` item 2 (the refit numeric semantics):
1. **Solver.**
   - Golden-section search over log T in [log 0.05, log 20], with 80 updates.
   - The lower interval is kept on equality.
   - Both exact endpoints, all interior evaluations and the final midpoint are included.
   - Lexicographic minimum of (loss, T), with no tolerance.
   - The flat case returns 0.05.
   - Non-finite inputs are rejected.

   Write **independent** flat, boundary and interior tests, including the analytic interior 2/log 11. Do not reuse Compute's fixtures.
2. **Numerics.**
   - Seed 0; FP32 with no TF32; deterministic algorithms.
   - ceil(n/16) updates per epoch, with partial batches weighted by their actual count.
   - Warmup rounded up, and quarter checkpoints rounded up and deduplicated.
   - Strict earliest minimum, including step 0; ties consume patience.
   - Binary64 RPS.
   - Probabilities scaled once at the server; 1e-12 normalisation.
3. Confirm that the **signed executor digest 41d68e8b…** is unchanged and that the production hooks are untouched.

ACCEPT or NOT ACCEPT, with every finding listed at once. No study data, GPU or refit.

## Addendum 19 · 23:41 CET 19 Dec 2026 · Queued after addendum 18: option-(b) enforcement and lane-binding review

After addendum 18, review on `compute-20261219-75-b4f-launch-binding`. Start at `bf8522c1a` and go on to Compute's next tip, which will carry -75 addendum 68.
1. `r1/c3/b4f_proposals.py` (4bd4224b…). Check:
   - 1,024 enforced at serialisation and at admission;
   - a length stop is an invalid call, suppressed before parsing, with no partial edit, no worker and no free retry;
   - raw replay;
   - blinded denominators for token use, truncation and invalid rate per arm.
2. **Live path.** An explicit `max_tokens` in the harness client, the `finish_reason` check in the manager, and the server guard. Construct cases where a fixture-only cap would pass while the live path is uncapped, and show that they fail.
3. **Worker accounting.** `campaign.py` parse failures must not count as worker runs; the initial E1 must not be bypassed.
4. **The lane-binding selection function** (`reports/20261219-75-67/selection.py`): bound exactly once before K, never recomputed, no switching, and a hold on missing or stale receipts.

ACCEPT or NOT ACCEPT, with every finding listed at once.

## Addendum 20 · 23:41 CET 19 Dec 2026 · Owner: model switch to Claude Opus 5.5 High; finish the current safe unit and yield a round boundary

The owner has asked for both Paper B/C Local and Compute to switch to **Claude Opus 5.5 High**. The supervisor is handling the handoff (updated launchers, idle-only). **Finish your current safe unit only:** commit and push its report, with the exact tip, every running job and PID with its custody, held worktree slots and next steps. Then **yield at a round boundary.** Start no new unit, launch nothing, and stop nothing that is running (Mac suites, Ada processes and transfers stay as they are). The experiments, the queue, the cards, the authorisations and every STOP carry over unchanged to the successor. Earlier model descriptions are superseded.

## Addendum 21 · 23:46 CET 19 Dec 2026 · Handoff complete (Claude Opus 5.5 High): holds released, resume the normal queue

The owner confirms that both Local and Compute now run Claude Opus 5.5 High. **The handoff holds are released; resume the normal queue** from your last cards (Compute: -75 add. 68 first; Local: -80 add. 18, then 19). Independent remote evidence for the custody items is published on `coord/coordinator`: `reports/20261219-handoff/COMPUTE_HANDOFF_EVIDENCE_20261219.md` and `owner-readback-2345.txt`. Read them with `git show`. They establish presence at 23:45 CET only, and no launch clearance. Ada: all eight GPUs occupied, so no GPU use. Keep every launch gate and STOP. Promote no unknown, and restart nothing.

## Addendum 22 · 00:59 CET 20 Dec 2026 · Owner evidence for B3: four fixtures fail on the harness binding (`verify_seed_base`); fold into the final add. 19 verdict

The owner's isolated run reproduces the failure at both versions. With harness 51c4a169: 75efeb829 gives 147 pass and 4 fail; bf8522c1a gives 116 pass and 4 fail. All four fixtures end with `TypeError: run_real_campaign() got an unexpected keyword argument 'verify_seed_base'` (`b4f_executor.py:474`). `r1/c3/d3/adapter.py:17` documents harness `9bb41680…` with `verify_seed_base = 20000`. Compute -75 add. 73 is fixing the binding; Compute is the sole implementer.

**In your final add. 19 verdict on Compute's next tip, check independently:**
1. The harness or overlay composition bound for `run_real_campaign` matches the signed record. Check the digests against the signed pins, not against Compute's statement.
2. The seed semantics are kept: `verify_seed_base = 20000`, `verify_runs` and the split policy.
3. No parameter is dropped and the frozen harness is not edited.
4. The four fixtures now reach the campaign and end as designed, with real worker accounting.
5. The full regression shows 0 new failing ids.

Treat B3 as a separate harness revision that Science must approve before use.

## Addendum 23 · 01:00 CET 20 Dec 2026 · Owner evidence (supplement to -75 add. 73 / -80 add. 22): with harness 9bb4168, all four fixtures recover

The owner exported `adapter.HARNESS_PIN = 9bb416805175149eb87b71f28d77530572aa4bce` independently by `git archive`. Everything else was kept the same as the previous two research archives: the same Mac, the Compute venv, `run_pytest.py`, and `OMP`/`OPENBLAS = 1`. **The only change was harness 51c4a169 → 9bb4168.** Results for `r1/tests/test_b4f*.py`:
- **75efeb829: 151 passed, 0 failed** (16.31 s);
- **bf8522c1a: 120 passed, 0 failed** (15.27 s).

**All four fixtures recover.** The only remaining warning is the multithreaded-`fork` DeprecationWarning. The logs are copied byte for byte to `reports/20261220-ada/harness-9bb4168/{75efeb829,bf8522c1a}.log` with `SHA256SUMS` (sources under the main checkout `.work-edits/pbc-compute-20261220/`).

**What this does and does not establish.** It is evidence that `run_real_campaign` must be bound to `9bb4168` (the `adapter.HARNESS_PIN`). **It is not a B3 sign-off, not the full regression, and not any other verification.**
- **Compute** still must:
  - state and cite the signed composition: `run_real_campaign` from `9bb4168`, and the provenance of the client and manager (51c4a169 bytes or 9bb4168);
  - rebind the B3 revision to it, without dropping any parameter or editing the frozen harness;
  - run the full regression on that binding;
  - finish B1, B2 and B4, and then 8h r3.
- **Local** checks all of this independently in the final add. 19 verdict.

## Addendum 24 · 01:05 CET 20 Dec 2026 · Final add. 19 verdict on Compute's next tip: B1, B2, B4 at a857b42e2, plus harness 9bb4168 and the new launch-path `check_harness`

Compute has delivered B1 (`ingress_guard`, 75efeb829), B2 (`WireTap` sent and raw bytes) and B4 (`r1/c3/b4f_lane.py`) at `a857b42e2` (`coord/compute` e1f07f2fe), and the harness binding (53df3129f): **harness 9bb4168** for `run_real_campaign`, the manager and the client, with the client and manager digests identical to 51c4a169. Compute -75 add. 75 now adds a launch-path `check_harness`: commit, clean root, three digests, manifest/root agreement. **Give the final add. 19 verdict on the tip that carries `check_harness`.** Test on harness 9bb4168 only. Cover:
- B1–B4 as listed in your part 1, with your attacks A–D re-run;
- the B3 overlays as a separate revision, showing that the frozen 9bb4168 bytes are unchanged;
- `check_harness`: wrong commit, dirty root, digest mismatch, manifest/root mismatch;
- add. 22's harness and seed-semantics checks.

If the four fixtures cannot start in your sandbox (loopback), say so; Compute or the owner will supply loopback runs. ACCEPT or NOT ACCEPT, with every finding listed at once.

## Addendum 25 · 01:59 CET 20 Dec 2026 · Final verdict (add. 19 + add. 24) on `1b52e4a7d`

Compute delivered the following, on top of `a4d926a71`, with 345 b4f tests passing:
- R1–R3, N1 and N3 at `4ba5be594` (ee7eb1b4b);
- R4, R5 and N4 at **`a4d926a71`** (8517f530c, `reports/20261220-75-78-harness-tree.md`):
  - `verify_harness_tree` covers the whole pin tree `c520138e…` by content;
  - a disk walk;
  - `refuse_pycache`;
  - the `H`-only tag rule;
  - the declared data-cache map;
  - the audit-root check;
- the busy probe and parser at **`1b52e4a7d`** (c9bdd3f98);
- **B1 live PASS** on Ada CPU (128 → 128 and 1,024 → 1,024, both `finish_reason` length).

**Give the single final verdict on `1b52e4a7d`, or on Compute's next tip if it has moved.**
- Re-run your part 1–3 attack files unchanged: A–D, R1–R3 and the four R4 cases on a real 9bb4168 checkout. Add:
  - R5;
  - N1 (every transport attempt sealed);
  - the busy-probe parser refusals;
  - `LaneBinder` with `PinnedProbe`.
- Check that the declared data-cache map cannot whitelist code.
- Note any test that needs the lock-pinned httpx 0.28.1. Compute is moving the runtime to the 9bb4168 lock versions.

ACCEPT or NOT ACCEPT, with every finding listed at once.

## Addendum 26 · 02:58 CET 20 Dec 2026 · Review the add. 80 unit at 232e8b6f4, including the one-time C1 wiring review

Compute's unit at `232e8b6f4` (`coord/compute` cf40f6039, `reports/20261220-75-80-unit.md`) answers your add. 25 R6, R7, N5 and C1–C3 and C6. Give one verdict. Re-run your earlier attack files unchanged, and check independently:
- **R6.** An `openml_*` task refuses without declared files, and a non-null `data_cache_root` refuses. Check the audit stager's file-by-file equality and re-check after every seed. The L8 pilot fallback must be unreachable. Check Compute's `??` admission: only declared, digest-verified paths, with every other status entry still refused.
- **R7, N5.**
- **C1, the wiring (once).**
  - `b4f_lane_launch.production_binder` and `production_probe`, with execute and parse bound by identity;
  - the `LaneSession.acquire` order: entry → lease → acquire → note, with lease removal on failure;
  - the wrapper's `ada_lane` placement and its refusals;
  - `CUDA_VISIBLE_DEVICES` for every child;
  - the runner's `campaign_start`, `release`, and the fail-closed `lane_release_error`.
- **C2.** `durable_starts` (registry, attempts, moved roots, unreadable counted as evidence) and the lane-id prefix rule. Assess the recovery table and the roll-forward and stale-lease procedures as written for 8h r3.
- **C3.** Re-derive the four-arm table from `reports/20261220-75-80/c3_arm.json` and its terminal digests.
- **C6.** The environment-level bytecode rule.

R6.3 (the source bytes) is a design binding that Science decides in r3; the Coordinator chose a fresh content-verified fetch on Ada. ACCEPT or NOT ACCEPT, with every finding listed at once.

## Addendum 27 · 03:14 CET 20 Dec 2026 · Next: Compute's R8 and R9 fix, plus the C7–C9 code and job script (once)

Compute -75 add. 82 is fixing the following:
- **R8:** `.` is forbidden in lane ids, and the whole suffix is compared.
- **R9:** the refusal depends on where the wrapper actually runs.
- **C7:** the complete four-file map per task, bound by its digest.
- **C8:** the Coordinator chose a durable per-lane marker outside the run root (`b4f/lane-markers/<lane_id>`), plus a no-move rule.
- **C9:** a job script that starts the proposer and sidecars inside the lease with the bound UUID, and checks `/proc/<pid>/environ`.
- The two extra recovery-table rows.

Review that tip once, re-running your attack files unchanged. Then check C4, the matched suite with 0 new failing ids, when Compute reports it. ACCEPT or NOT ACCEPT, with every finding listed at once.

## Addendum 28 · 03:49 CET 20 Dec 2026 · Next: C10 and the C11 specs (once), then the final-candidate cross-check

Compute -75 add. 84 is implementing:
- **C10:** the runner stops the lane services before any release callback, including on the dead-man path, and/or the Ada release command stops them; the pid, pgid and start time of each service are recorded durably before admission;
- **C11:** production `lane_services` specs with a mandatory `ready_path` and `exe_sha256`.

Review that tip **once**: C10, C11 and the recovery-table row. Then, when Compute delivers the consolidated 8h r3 final candidate, spot-check that its digests (tree, executor, runner, lane modules, map `ec821559…`) match the tip you accepted. ACCEPT or NOT ACCEPT, with every finding listed at once.

## Addendum 29 · 04:30 CET 20 Dec 2026 · Next: re-check R11 once, then spot-check the final candidate

Compute -75 add. 86 is making these changes:
- **R11:** an intent row before `Popen`, `all_stopped: false` on any row without a pid, and a required idle probe before the lease is released;
- **S1–S4:** the Coordinator chose to bind the sidecar venv, `cwd` and `PYTHONPATH`, the model digest, and refusal of `TO_BIND`;
- **N8:** the release time share.

Re-check R11 once with your FINDING tests unchanged, and check N8 and S1–S4 in the rendered specs. Then spot-check the consolidated 8h r3 final candidate as add. 28 says. ACCEPT or NOT ACCEPT, with every finding listed at once.

## Addendum 30 · 05:00 CET 20 Dec 2026 · Next: re-check R12 and the four mechanical S rules once

Compute -75 add. 87 fixes the following:
- **R12:** a refused retry ends as the transport loss that caused it, retryable at unit level, and your add. 19b test must pass unchanged.
- **S2a, S2b, S2c, S3a,** made mechanical: the site-packages root only; a dedicated `cwd` or isolated imports; an allowlisted child environment that refuses forbidden inherited names; a refusal of other model flags.

Re-check once with your FINDING tests unchanged. Then spot-check the consolidated final candidate. ACCEPT or NOT ACCEPT, with every finding listed at once.

## Addendum 31 · 06:30 CET 20 Dec 2026 · Next: re-check the containment fixes once (F1–F9)

Compute -75 add. 93 fixes F1–F9. The Coordinator set these rules:
- fixpoint whole-tree kill, with the cgroup when available;
- path 1 as an independent process with its own tree membership;
- settlement `ok` requires both paths armed, `within_R`, a drain and every phase timestamp;
- exactly one release;
- membership tracked by start identity.

It also binds the llama-server `cwd` to `bin/` with library digests, and builds a new private torch runtime for the sidecars.

Re-run `test_local_80_add31_containment.py` unchanged on the fix tip, once. Also review the llama-server `cwd` and library rule. ACCEPT or NOT ACCEPT, with every finding listed at once.

## Addendum 32 · 06:57 CET 20 Dec 2026 · The re-check scope includes the lane cgroup (F3, choice (a))

The Coordinator chose the Ada job sub-cgroup for F3 (Compute -75 add. 95). Both sentinels run outside it and kill through `cgroup.kill` with an empty `cgroup.procs`, and admission refuses without the cgroup.

Your single re-check (add. 31) runs on the tip that carries this.
- The Mac cannot exercise cgroups. For F3 on Linux, rely on Compute's Ada CPU dry-run evidence, and check its logic and receipts.
- Mark anything you cannot run as **NOT VERIFIED**, not as passed.

## Addendum 33 · 08:01 CET 20 Dec 2026 · The re-check tip is now e7bb7cf88

Run your single re-check (add. 31/32) on `e7bb7cf88`, which adds the following:
- residual 4: path 2 in a delegated user scope, `launch_contained` refusing before anything starts, and `tools/b4f_contained_launch.py`;
- the dry-run driver fix (systemd removes an empty scope).

For the Linux-only parts, use Compute's Ada CPU evidence: `02fc645f8`, r160, deadline 17/17 and host_kill 16/16. Mark anything you cannot run as NOT VERIFIED. ACCEPT or NOT ACCEPT, with every finding listed at once.

## Addendum 34 · 08:15 CET 20 Dec 2026 · Next: one re-check of R13, R14, N18 and N21 (and of N19 and N20) on Compute's fix tip

Compute -75 add. 99 is making these changes:
- **R13:** on Linux, every plan without the lane cgroup is refused;
- **R14:** `bin/` is bound as a whole tree;
- **N18:** host death is detected by pidfd or start identity, not by pipe EOF, with `O_CLOEXEC`;
- **N21:** the arming wrapper must be the leader;
- **N19 and N20:** adopted.

Re-run `test_local_80_add33_recheck.py` and your add. 31 file unchanged, once. Mark the Linux-only parts NOT VERIFIED unless Compute's Ada receipts cover them. ACCEPT or NOT ACCEPT, with every finding listed at once.

## Addendum 35 · 08:44 CET 20 Dec 2026 · The owner approved the proof budget. Your re-check is now the gate to GPU use

The owner approved the eight containment proofs (+17.563333 GPU-h). The first GPU proof waits for **your ACCEPT** on Compute's R13, R14, N18 and N21 fix tip (add. 34). Start it as soon as Compute pushes. The owner's 60-minute progress rule applies to your task too.

## Addendum 36 · 09:07 CET 20 Dec 2026 · Partial tip available: R13 and R14 at 2c5998e64

Compute's `2c5998e64` carries R13, R14 and the S2c fixed offline values. N18–N21 follow. Run your single re-check on the tip that carries **all** of R13, R14 and N18–N21. You may start a dry pass on `2c5998e64` now for R13 and R14 if it saves time, but give one verdict.

## Addendum 37 · 10:40 CET 20 Dec 2026 · Review the GPU proof launcher and hold service at be3470c1a once. This gates proofs 3–6

Compute `1c1a348a0` adds `b4f_proof_launch.py`: `render` to a template digest, then `run` (seal at t0, production refusal, the enabled path, settlement, billing, post-probe, verdicts). It also adds the hold service: CUDA init, a cleared context, a TERM-resistant tree, a re-sessioned daemon and a failing workload. 102 launcher tests. The containment modules are byte-identical to `59629ee80`.

Proofs 1 and 2 (95 s) have receipts and run now. **Proofs 3–6 wait for your verdict.** Check:
- (1) that the launcher cannot report a pass that the Science standard would reject: every timestamp bound (TERM at F, tree by F + 5, drain by F + 15, release by F + 18, settlement within R), the disabled path truly inert, and the production refusal genuinely exercised;
- (2) that the billing is the card-seconds from acquisition to release;
- (3) the hold service's elements;
- (4) the `proof-` prefix rule. The launcher refuses ids without it. Also say what the production binder needs, so that it refuses production ids starting with `proof`.

Also read proof 1 and proof 2's evidence when Compute commits it. ACCEPT or NOT ACCEPT, with every finding listed at once.

## Addendum 38 · 10:55 CET 20 Dec 2026 · Next: re-check A–F once on Compute's launcher fix tip

The Coordinator revoked receipts 1 and 2. No GPU proof runs on `be3470c1a`. Compute -75 add. 108 fixes A–F in `b4f_proof_launch.py`. Re-run your add. 37 file unchanged plus Compute's launcher tests, once. If proof 1 or 2 had already been submitted, also apply your retroactive checks to its committed evidence. ACCEPT or NOT ACCEPT, with every finding listed at once.

## Addendum 39 · 11:00 CET 20 Dec 2026 · The re-check scope adds the lane run-root creation

Proof 1 failed before acquisition because no code creates `b4f/lanes/<lane_id>` (Compute 12cca11b1). There was zero GPU spend. The Coordinator ruled that `production_binder` creates it, under these conditions:
- an exclusive `mkdir` (0700), with fsync of the parent, under the lanes-parent lock;
- only when `durable_starts` is empty and no marker exists;
- never recreated;
- a missing root with start evidence is refused.

Your single re-check (add. 38) now covers A–F **and** this creation. In particular:
- that creating the root cannot itself become start evidence that blocks the lane;
- that a pre-existing root, or a moved root, still refuses `first_k` re-selection;
- the production path as well as the proof path.

Use Compute's Ada CPU end-to-end bind run as Linux evidence. ACCEPT or NOT ACCEPT, with every finding listed at once.

## Addendum 40 · 12:22 CET 20 Dec 2026 · The Ada CPU end-to-end evidence is in. Give your single verdict

Compute b4290865e: the scratch-root Ada CPU end-to-end run, using a synthetic idle card through the real parser, ran as predicted.
- **19 of 20 verdict items are True.**
- `card_busy_before_F` is False **by design**, because the synthetic card carries no real process.
- `run.rc` is 1. Real roots are unchanged and nothing was left over.

Use it as the Linux evidence for your add. 38/39 re-check (A–F, the new A start-identity finding, and the lane run-root creation on the proof and production paths). Confirm that the one False item is only the synthetic-card artefact. Give one verdict, ACCEPT or NOT ACCEPT. After ACCEPT, the Coordinator issues new receipts.

## Addendum 41 · 14:25 CET 20 Dec 2026 · Review the owned-resource diagnostic, the occupancy monitor and the foreign-occupancy rule at 3ad517e9c once

Compute `acf7f11cb` (`reports/20261220-75-116-occupancy/`) adds, inactive, at `3ad517e9c`:
- an owned-resource diagnostic, attributing by uid, `/proc` start and cgroup, with unknown occupancy and unattributed memory above 16 MiB failing closed;
- a continuous occupancy monitor (≤ 1 s, privacy-preserving);
- the foreign-occupancy stop rule.

The Science ruling `B4F_PROOF_2B_COTENANT_SCIENCE_RULING.md` requires all of these, and requires that they are **diagnostic only**: they never help a containment path to a pass. The whole-card criteria stay binding. Check:
- (1) that nothing can turn a whole-card FAIL into a pass;
- (2) the fail-closed classes (own, foreign, unknown), including pid reuse and `[N/A]` memory;
- (3) the monitor's independence from both paths, and its gap recording;
- (4) the stop rule: our own cleanup only, never signalling or waiting on foreign work;
- (5) privacy: no foreign names or command lines are recorded.

ACCEPT or NOT ACCEPT, with every finding listed at once.

## Addendum 42 · 14:59 CET 20 Dec 2026 · Re-check the occupancy fixes at 182da5b23 once

Compute `26afb9be5` fixes your F1–F4, plus M1 and M2, at `182da5b23` (still inactive):
- pid starts bounded by uptime;
- an O_EXCL log, frozen-value binding and recomputed coverage;
- the monotonic clock with a clock-step check;
- bracketing samples.

Compute reports 64 of its own tests passing. In your file, 5 FINDING tests now fail for the fix reason.

Check the four findings, and check that the fixes match Science's accepted missing-data rule r3 (`B4F_MISSING_DATA_RULE_R3_SCIENCE_RULING.md`): whole-span invalidation on uncertain overlap, U > T with no fallback, and F6 still OPEN, which blocks exposure. Give one verdict, ACCEPT or NOT ACCEPT, listing everything at once.

## Addendum 43 · 15:23 CET 20 Dec 2026 · Review the reservation admission guard at 21dfb92d8 once

Compute `a0032c72c` adds the admission guard required by Science (`B4F_ADA_RESERVATION_DRAFT_SCIENCE_RULING.md` item 6) at `21dfb92d8`, inactive. The first-idle order is kept. The selected UUID must equal the active reservation UUID, with a matching PCI address, device minor and actual worker binding **before use**. A missing, stale or mismatched identity is a STOP with no substitution. Compute reports 37 new tests and the full b4f suite at 778 passed, 0 failed.

Check:
- (1) that the guard is enforced at the actual binding (`CUDA_VISIBLE_DEVICES` / NVML of the hold and services), not only at selection;
- (2) the matching path and every mismatch path, including a stale reservation and missing identity;
- (3) that an idle index 5 is never skipped in favour of the reserved card, and that no substitution path exists;
- (4) that nothing else changed in containment, settle, release or the occupancy code you accepted at 182da5b23.

Give one verdict, ACCEPT or NOT ACCEPT, listing everything at once.

## Addendum 44 · 15:25 CET 20 Dec 2026 · OWNER DIRECTIVE B4F-SHARE-1: note it now; reviews follow Science

The directive is `reports/20261220-owner/OWNER_DECISION_B4F_SHARE_1.md`. It is prospective only.
- For stages Science clears for sharing, cleanup is judged by **positive attribution of our own** processes, descendants, CUDA contexts, allocations and leases. Unrelated residual activity alone cannot fail it, and unknown ownership never authorizes cleanup.
- Timing-sensitive stages still need verified exclusivity, with that evidence kept separate.

Your add. 43 review of the admission guard at `21dfb92d8` continues as dispatched. In it, **also record which checks would change** under B4F-SHARE-1 (whole-card drain or idle at exit versus attributed release; idle-only entry versus headroom) and which would not, but do not relax anything now. Once Science classifies the stages (`20261220-4f-share1-timing-sensitivity`), you will review Compute's changes for:
- owned leaks;
- unaffected budgets;
- timing contamination;
- symmetric failure handling.

## Addendum 45 · 17:31 CET 20 Dec 2026 · Review the ladder, the durable journals, the controller, the order rule and the scoring gate at 2b14dd15f once

Compute `5b5f06270` (`reports/20261220-75-128-ladder-controller/README.md`) implements Science's trace-r3 ruling (`B4F_SHARE1_TRACE_R3_SCIENCE_RULING.md`) at `2b14dd15f`, all inactive:
- new modules `b4f_ladder.py`, `b4f_durable.py` and `b4f_controller.py`, with no launch path importing them;
- `controller_link=None` everywhere;
- two behaviour changes: `b4f_analysis` refuses to score a start whose settlement records a unit stop (D14), and the guards record `first_stop_reason` and `stop_incidents` additively (D16);
- the opt-in paired order rule, with the default roster `d42d8af1…` byte-identical.

Compute reports 873 passing.

Check:
- (1) that the existing paths are unchanged apart from D14 and D16, and that D14 cannot drop a valid unaffected arm (no blanket complete-status filter);
- (2) durability under crash and hard kill (fsync, atomic rename, recovery), with exactly one all-missing record per cut start;
- (3) that the controller's independence and first-cause retention hold, that it stops before the next span, and that it never assists containment;
- (4) the ladder arithmetic and its clock mapping, including the hung-request δ;
- (5) the sidecar rule: any missing K or P suppresses the primary;
- (6) that the order rule is outcome-independent.

Give one verdict, ACCEPT or NOT ACCEPT, listing everything at once.

## Addendum 46 · 18:40 CET 20 Dec 2026 · Re-check the add. 45 fixes at 01e23e4cc once, after the first evidence batch of -83

Compute `ba957f79a` fixes your add. 45 findings (L1, L2, C1–C7, G1, D1) together with the add. 129 code items (the watchdog ceiling, the release table, D18 unreachable on the exclusive path, the controller required there) at `01e23e4cc`, still inactive. Compute reports the full b4f suite at 901 passed, 0 failed.

**Order:** B4F-SEGMENT-20 puts the checkpoint first. Deliver the first -83 evidence batch (the feasibility note plus a first matched test), **then** do this re-check.

Check your 11 FINDING tests, and that no other behaviour changed. Give one verdict, ACCEPT or NOT ACCEPT, listing everything at once. Note any interface that the checkpoint (-83) needs from the controller.

## Addendum 47 · 19:39 CET 20 Dec 2026 · Review the T1/W1 code (f53db9877) and the G5 HTCondor limits module (847790dee) **after -83 batch 2**

Order: -83 batch 2 first (owner priority), then this.
1. **`f53db9877`** (Compute `7f379138c`; Science `B4F_CLOCK_MAP_SCIENCE_RULING.md`). Check:
   - **T1 as accounting version:** v1 is the default (behaviour unchanged); v2-t1 is the only version on the exclusive path; v1 or an unknown version there is refused;
   - **charging:** v2-t1 can only raise a charge, and the 3,600 deadline is not extended;
   - **records:** the version is recorded in every settlement and in `clock_state()`;
   - **no rewrite:** no existing ledger, receipt or charge is rewritten;
   - **W1:** the race tests just before, at and after expiry, including delayed parent handling and a competing completion, show that an expired call cannot escape STOP.
2. **`847790dee`** (Compute `ce4f0157c`, inactive and imported by nothing). Check:
   - **layer order:** the in-job dead-man fires first, `allowed_job_duration` never comes before it, and `periodic_hold` comes after F and by `hard_end`;
   - **no restart:** the rules hold;
   - **reserve:** the reserve covers `hard_end − t_acq` + interval + vacate;
   - **slack:** the 299 s minimum slack derivation, `R − T = LEAD + max(interval, TAIL + X_in)` at the measured 274 s transfer.

One verdict, listing everything at once.

### Add. 47 note · 19:55 CET · review at code tip `4e0aa53a7`

Compute `67c3d06f4` moved the tip to `4e0aa53a7` (add. 129 item 7, r3 matched fields). The full b4f suite there shows 919 passed, 5 skipped, 0 failed. Review add. 47's items at that tip, and include the item 7 change.

## Addendum 48 · 21:05 CET 20 Dec 2026 · Test-only re-check of F1/F2 at 7854f96b2. Science assigns Local the deployed isolation and release checks

1. **F1/F2 re-check, test-only** (Compute `fe4a2ef7c`, code `7854f96b2`, b4f suite 972 pass). Confirm that F1, the layer-3 threshold against `F + TAIL_S`, and F2, the accounting version on both settlement paths, are fixed and tested. One line verdict.
2. **The isolation reassessment** (`reports/20261219-sci-packets/B4F_ISOLATION_REASSESSMENT_SCIENCE_RULING.md`) assigns **Local the deployed isolation and release checks.** Draft the independent check procedures for W2 item 3 and W1:
   - the live CUDA holder and busy evidence at F−5;
   - TERM at F, an empty tree by F+5, drain by F+15, attributed release by F+18, settlement by F+21, then post-release idle;
   - descendants, contexts, allocations and leases;
   - observers that survive without helping either watchdog.

   Write them as a CPU-side observer design and tests, inactive.

Order: after -83 add. 7 (the checkpoint stays first).

## Addendum 49 · 21:56 CET 20 Dec 2026 · Science r2: Local checks deployment and isolation for the W2 CPU runs (after -83 add. 7 and -80 add. 48)

The ruling is `reports/20261219-sci-packets/B4F_ISOLATION_REASSESSMENT_R2_SCIENCE_RULING.md`, W2(a) item 5. When Compute's W2 payload lands (-75 add. 149), check independently:
- the deployed dependencies and pinned monitoring load;
- that the disabled path stays inert;
- that the observer survives controller loss without helping termination;
- that the lanes are genuinely independent, if the runs go in parallel;
- the signal-evidence contract.

One verdict, before the T 95 rehearsal is authorized. The checkpoint (-83) stays first.

## Addendum 50 · 22:00 CET 20 Dec 2026 · Independent A100-Q checks (A100 ruling item 3) for Compute's rev 3

When Compute's A100-Q rev 3 lands (-75 add. 151 item 2), check it independently and give one verdict before any submission:
- identity reconciliation;
- the observation record;
- accounting (the job record against the ledger; the 720 s earmark reserved atomically and debited once);
- the failure rules;
- the rendered ads (no `+RequestGPUMemoryMB`; `+RequestWalltime` against the G5 layers; site pin; short UUID unchanged).

The order after -83 is unchanged, but this review goes **before** the W2 deployment check (add. 49) if both are waiting.

### Add. 50 note · 22:16 CET · A100-Q rev 3 has landed. Review it now (before add. 49), and decide one design question

The record is Compute `02e528457`, `reports/20261220-75-150-a100q-rev3/A100Q_RECORD_REV3.md`, code `1723b966e`, 35 tests, CPU rehearsal against the frozen payload. Check everything in add. 50, plus Science's S1–S4 (`B4F_TOPAS_WHOLECARD_STAGED_SCIENCE_RULING.md`). Also review:
- **Gate G0 on cgroup v2.** E4 records the policy as **UNKNOWN** on cgroup v2, and G0 returns **HOLD** on an unknown policy. If the TOpAS nodes run cgroup v2, a100q-01-entry will HOLD at G0 by design and consume its single-use identity, with no GPU library loaded and a small charge. Assess before any submission:
  - What device-policy evidence is observable without privileges inside the container universe? For example: the container's `/dev` listing showing **only** the assigned `/dev/nvidiaN`, the container runtime's device list if exposed, `/proc/self/cgroup`, and `/proc/self/mountinfo` for `/dev`.
  - Would that meet Science's "effective device-policy evidence and absence of non-assigned nodes"?
  - Propose the change, or confirm that HOLD is correct. **Do not edit Compute's files.**
- **The Q-02 heartbeat chain.** Check `condor_chirp` to the schedd job ad, two advancing heartbeats before our own vacate, and no vacate if chirp is absent.
- **The submit script.** It must refuse without `SCIENCE_ACCEPT_A100Q.txt` and with the ROUTE line unfilled. Check the intent JSON and that an ambiguous submit is reconciled by `+PbcKey`, never resubmitted.

One verdict, listing everything at once. After it, the Coordinator sends rev 3 to Science for stage acceptance.
