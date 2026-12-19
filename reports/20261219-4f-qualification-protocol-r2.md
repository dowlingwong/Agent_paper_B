# §4F Option A qualification protocol r2

compute/20261219-75 addenda 44 and 46 · Science r1 REVISE · CPU design only · no execution authority. Companion JSON SHA-256 6d69b54a4a286f0d01cc7761415b847b8bc4ffd4a11cb7c7ba3806417996a9d7

## Fixed engineering fixtures

Use only the four ordered rows below. Keep one serial A100 job per start, fresh matched resets per arm, 16 campaigns and 200 CPU audit fits. One attempt each, no retry or resume. Limit each campaign to 20 worker runs, 80 manager calls and 80 sidecar forecasts. Keep the r1 deployment and workload identities in the companion JSON. No outcome, metric or contrast access.

The released D3a and D3b records match each task, instance and ordered audit list in 7 and 2 rows respectively. Import only the 44 integer IDs. Recomputed 110 registries at 2abadb886. The unchanged production checker still fails. Preserve add. 42 qualification_seed_check.json (178542b6d5bc5a96532e4419f36ab03617b441a5ab01522cdb24283a8f0aa25f). The JSON enumerates every match. Four instances and forty audits each hit their own D3 set and the Paper C esyn_rng_root recorded range [0,10000). No §4A pilot or confirmation or §4F production intersection. Registry declarations only were used for Paper C. The fixture manifest draws no Paper C data, generator, checkpoint, RNG state or output. Before use compare the exact collision multiset and all exclusions again, attest an isolated empty namespace and a digest allowlist of B development inputs, reject aliases, mounts or restored state linking Paper C. Any other hit, replay prohibition or missing proof stops reuse. Replacement requires fresh workload verification.

| Task | Start | Seed | Audit seeds | Arm order |
|---|---|---|---|---|
| digits_mlp | `digits_mlp__s6212` | 6212 | 6811–6820 | `K, P, L, X` |
| tabular_mlp | `tabular_mlp__s6211` | 6211 | 6801–6810 | `P, L, X, K` |
| openml_climate | `openml_climate__s6210` | 6210 | 6791–6800 | `L, X, K, P` |
| openml_credit_approval | `openml_credit_approval__s6214` | 6214 | 6831–6840 | `X, K, P, L` |

## Qualification guard amendment · proposed only

Owner decision add. 46 at a1636b34b2dc6794da228c334e74dc0dba670e2b supersedes add. 44 budget terms. Approved engineering total 7.146 GPU-h = 25,725.6 card-seconds including 3,024 s prior spend. Preserve production 260 GPU-h, refit 2 GPU-h and CPU 48 h. No code change. The 5,675 s ceiling alone leaves 1.6 s for rehearsal. Current 60 s scheduler cadence plus any positive teardown exceeds that ceiling at 5,615 productive seconds. No demonstrated fit.

Propose a strictly tighter enforceable reservation. Let T=5615 for qualification and 95 for rehearsal, from first card acquisition including staging. Require allowed_job_duration=T and periodic_hold=(JobStatus == 2 && (CurrentTime - JobCurrentStartDate) >= T), plus hold on any eviction before rematch. Require actual maximum scheduler evaluation gap 5 s including load, independent absolute submit-host hold every 1 s from deadline regardless of heartbeat, and 1 s in-job poll. A job expression cannot set pool cadence. Verify scheduler policy and effective start clock before admission. Do not change host settings. Require an independent hard path if either callback stalls.

Reserve ceil(T+5+L+E) with fixed upper allocations L=18 s for enforcement through confirmed GPU release and E=2 s for clock error, acquisition offset and billing rounding combined. Thus reserve T+25, never reduce on an observed fast sample. L and E are acceptance criteria, not measurements. The 35 s gap to 5675 is not spendable. Require guaranteed bounds including worst phase, failure modes, timer resolution and load before relying on them. If unverified, the arithmetic fits only hypothetically and all starts remain held.

Request explicit qualification-only replacement of the 1 GPU-h start guard with U=T/3600 GPU-h, H=25/3600 and R=0 (no retry). Keep exact integer seconds in comparisons. The extra 1 h production reserve would block job four. Bind profile, class, key, stage, attempt and allowance digest across PLAN, manifests, budget, JDL and live ClassAd, wrapper, both watchdogs, launch validator, durable receipts and reconciliation. Reject stale 3599/3600/3660 or mixed profiles. Rehash and retest before use.

At 2abadb886 the amendment touches

- r1/c3/b4f_guards.py:37–69,151–175,345–383. Set unit deadline T, reserve 25, hard limit and charge T+25, scheduler limit T. Replace observed 0.804 with the verified envelope. Use detection 5, release 20 including poll, callback window 19 total. Retain independent scheduler enforcement.
- Same file lines 406–481,532–646,720–795,849–890. Bind cap, projected defaults, reserve and balance, active and outstanding fields, uncertainty fallback, stop threshold, unconfirmed charge, actual and reconciled events. Hold T+25 once, even across restart, until release and billing are confirmed. Count any excess immediately and stop. No capped actuals.
- r1/c3/b4f_runner.py:831,865,896 passes matching projection to admission and acquisition. tools/b4f_job_wrapper.py:132–177,193–200,343–346 validates exact profile, timers and receipt. tools/b4f_submit_deadman.py:59–65,86–116,168–226,241–251 needs absolute hold independent of heartbeat and callback progress, tightened timeouts and cadence. Bind external submit policy and recovery ledger to these values. No existing receipt proves this profile.

Serial worst case in card-seconds, outstanding zero before each admission. Require cap minus settled minus outstanding ≥ new reservation and previous release confirmed.

| Job | Settled before | New liability | Headroom after reservation |
|---|---:|---:|---:|
| Rehearsal | 3024 | 120 | 22581.6 |
| Digits | 3144 | 5640 | 16941.6 |
| Tabular | 8784 | 5640 | 11301.6 |
| Climate | 14424 | 5640 | 5661.6 |
| Credit | 20064 | 5640 | 21.6 |

Maximum 25,704 s = 7.14 GPU-h. No second rehearsal. Owner decisions still needed for the start and reserve amendment, any host policy change needed to guarantee cadence, and any departure from existing hardware, spending or storage rules. No exception requested for storage. Wait for relay closure and admission. No Linger or hardware switch. Science must accept short-bound transfer and the exact protocol. Coordinator must verify technical evidence, publish PLAN and release the exact operation.

## Rehearsal and staging held

No submission. Require explicit release of one 120 s reservation inside 7.146. Mac or TASL-7 could simulate clocks, callback stalls, ledger recovery and corrupted partial copies with zero DeepThought bytes. Neither proves slot release, schedd behavior or billing. No host change.

After clearance use a disposable non-study job with the exact production-relevant slot, profile and transfer policy. Check scheduler, history, sessions, journal, attempts and reports for the stable key before recording intent and then submitted ID. Disable retries, automatic release and second execution. Spool with ON_EXIT_OR_EVICT and a single-use token. Use one A100 and no study inputs. Stall both release callbacks until termination. Record scheduler event times and independent monotonic GPU/process samples, bracket clock offsets, compute upper latency as latest confirmed release minus earliest hold evaluation plus timing uncertainty, round upward to whole seconds and compare to 18. Verify billing against the acquisition interval and E separately. Any unresolved timing blocks transfer to the long job. Timestamp acquisition, watchdog, scheduler evaluation, hold, eviction, process disappearance, GPU UUID release, return to available slot and final billed history. Include clock skew, polling and billing granularity. Require independently bounded release and billed duration ≤120 s (qualification ≤5640 s) even at worst phase. A single observed latency cannot certify a maximum.

Write known partial files and signed lengths and hashes before the stall. Capture the hold-induced eviction in that same job. Prevent requeue on eviction, retrieve while held into an empty sink, compare every byte count and SHA-256 to producer receipts before authorized removal. Verify hashes again afterwards, one start and no replay in history. Keep sealed evidence and outstanding liability on uncertainty.

Both DeepThought hosts remain closed to writes. Add. 43 measured historical input transfer 29,162,928,357 B. Spool on root plus one output and retrieval gives 29,170,616,483 B before other costs. Recalculate peak for exact deployment including concurrent writes, eviction, retained copies, logs and metadata. Require successful §4A --admit for all incremental bytes, entries and 5 GiB cushion per volume. No new /home or /work staging. Alternate route requires equivalent deployment and occupancy.

## Frozen timing and size

Partition card time from acquisition to release into disjoint worker training/verification, manager serving, K/P sidecar forecast/refit load, controller/ledger/copy/hash and once-per-start shared staging, cold startup, occupied waits, teardown and transfers. Attribute concurrent spans once by that order. L/X sidecar is zero. Assign residual occupied time to shared. Reconcile interval union to occupancy and reconcile each bill separately including rounding. Unexplained gaps or overlap invalidate calibration.

For each arm and component use max(floor, maximum over four starts). Floors in seconds in that order are 174.37001648545265, 1060.82430550875, 112.39092852630387 (zero L/X), 14.6709575. Shared S=max(390.4028234890284, maximum shared over starts). Use exact decimals. c=ceil_12(max((sum of 16 arm-component maxima + S)/14400, total billed card seconds/57600)) GPU-h per campaign. m=min(52,floor(260/(30.8 c))), N=7m. Stop for m<2. Floors alone give c≥0.389905958231, m≤21, N≤147. Any failure, truncation or STOP invalidates qualification. Preserve charges and sealed outputs. Freeze roster, cost, prediction, analysis and exposure digests before production. No resizing after exposure.

## CPU accounting

At the original maximum 364+4+2=370 units of 50 fits, 18,500 fits at 9.213626373626374 s leave 2,347.912 s total overhead or about 6.3457 s/unit. Keep the stricter STOP above 9.213626 s per fit. At frozen N require (N+6)×50×9.213626373626374 plus all overhead, failures and recovery ≤172800 CPU seconds. Reconcile actual consumption and outstanding reserves before every unit. Stop on breach.

## Admission checklist

Require live holder and no pause, exact Science ACCEPT, PLAN, technical checks, signed owner amendments, cleared paths and hashes, matching workload, isolated fixtures, fresh output, storage admission and changed-bound receipts. Check zero duplicate intents and jobs, allowed attempts, balances, lease, GPU UUID and occupancy, slot, image, binary, code and all model hashes. Verify distinct loaded K/P weights against separate refit and consumption receipts before campaigns. Require the exact stage and revision 3 prediction digest 78d5ccb3760ccbc856f146a1d757023b607a1614b17c2f56730031f44569ed6c with divergence quote checked against add. 42. Record technical status and timing only. No scientific release.
