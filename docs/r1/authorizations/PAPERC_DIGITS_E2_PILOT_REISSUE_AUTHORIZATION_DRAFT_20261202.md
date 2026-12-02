# Paper C digits E2 relevance pilot — a02 authorization draft

```text
stage: paperc_digits_e2_relevance_pilot
task: local/20261202-02
approved: false
signed_by: pending
attempt_id: 20261201T1430Z-a02
paper_commit: 68f3aa8d20dcdbaea1563f20f6a12a9f91c30be7
spec_path: docs/r1/proposals/PAPERC_DIGITS_E2_PILOT_REISSUE_SPEC_DRAFT_20261202.json
spec_sha256: 3c6eebbb193099589f72637e9989af2f584329a7b2e02a68f3e142a0d35d5d88
review_path: docs/r1/reviews/PAPERC_DIGITS_E2_REISSUE_IMPLEMENTATION_REVIEW_20261202.md
review_sha256: 301ba2f4edbf357c2db59acf1995584e85f934c9f941c18485d5688e36d18f13
preflight_path: docs/r1/reports/paperc_digits_e2_reissue_20261202/PREFLIGHT.md
preflight_sha256: pending
```

Preparation is approved by R1-PAPERC-E2-REISSUE-A. The separate launch
signature follows independent Local implementation acceptance, the
reviewed Compute supervisor and watcher, and accepted label-free
failure injection on the bound route. The coordinator publishes the
signed note at `docs/r1/authorizations/paperc_digits_e2_pilot_reissue_20261202.md` and the separate author
row `R1-PAPERC-E2-PILOT-REISSUE-LAUNCH` with the signed note's SHA-256.
The accepted implementation review and accepted preflight each contain
the exact binding lines `Code-Commit`, `Spec-SHA256` and `Verdict: ACCEPTED`.
The preflight also contains `Attempt-ID: 20261201T1430Z-a02`. Its digest binds
the exact supervisor and watcher script hashes, runtime, route, fresh
resource window and failure-injection receipt.

## Prior attempt and aggregate limits

Attempt `20261201T1430Z-a01` ended with a sealed resource STOP. The record reports 20 complete of 60 planned
roots, one partial and 39 unstarted, and `relevance unevaluated`. Preserve its output, scratch and seal as
separate records. The coordinator must confirm the charges before signing, including the partial root.
[Published STOP summary](../reports/paperc_digits_e2_pilot_20261201/STOP_SUMMARY.json)

| Charge | Stage ceiling | a01 consumed | a02 maximum |
| --- | ---: | ---: | ---: |
| Manager calls | 4,800 | 413 | **4,387** |
| CPU executions | 13,860 | 1,344 | **12,516** |

The per-root ceilings remain 80 calls and 20 candidate runs, with one measured start and K = 10 fresh
joint audits per distinct retained configuration and its predecessor. Across the new attempt the runner
must enforce both lower totals before dispatching each operation by counting calls, including revisions
and transport failures, and all actual start, candidate and audit executions, including partial roots.
Record durable pre-dispatch charge claims and reconcile actual starts at seal. Treat an uncertain claim
as spent for enforcing the cap. A cap refusal seals the attempt as `relevance unevaluated` with per-root
coverage. All 60 roots are planned and worst-case spend can exceed the remaining caps. The program may
exhaust a cap before completion. It must preserve the fixed order and audit coverage rules.

The executable spec pins the original spec, a01 STOP summary, manifest,
analysis and a02 runner. The runner persists a charge claim before each
dispatch. The sealed accounting reports the completed-root totals and
the difference between all issued claims and those totals. Every issued
claim, including an uncertain one, is treated as spent.

## Fixed roster and seed disposition

Run the exact ordered roster `s54000` through `s54059`, including all complete and partial a01 root IDs.
Use all the original per-root train/split seeds, reserved audit ranges, potential proposer keys and bootstrap key.
The published [seed registry extension](../../../paperC/seeds/registry_e2_extension_v1.json) reserves the exact
pilot block `[54000, 54060)` and audits `[10500000, 10560000)`. Hold the canonical manifest SHA-256 at
`c65bb4d992c0f16a33cf68c9c8786291552611d0478d24e82bc9d8da0fc09265` and rerun the disjointness checker.

R1-PAPERC-E2-REISSUE-A authorizes using all original seed keys for the
single replacement collection. a02 recomputes all starts, proposals and
audits from scratch. Only a02's eligible observations enter the relevance
denominator, with 60 planned campaign clusters and each cluster counted
once. a01 contributes to stage accounting and the resource incident
disclosure. Incomplete a02 coverage leaves relevance unevaluated. Later
development and prospective reservations stay reserved for their declared uses.

The selected start, method (SPT-1 at `h = 0`), G2 prior, proposer settings, eligible decisions, noise units, stakes,
coverage requirements, relevance thresholds and analysis are those in the original stage. Keep the
[original launch note](paperc_digits_e2_pilot_20261201.md) as the reference for their pinned inputs and existing
runtime and sealing checks. Forks, restore, prospective runs and model training on collected records still
require separate authorization.

## Fresh paths, admission and seal

| Path use | Proposed a02 path |
| --- | --- |
| Output | `/ceph/dwong/paperc_digits_e2/20261201T1430Z-a02` |
| Scratch on deepthought2 | `/tmp/paperc_digits_e2_20261201T1430Z-a02` |
| Seal | `/ceph/srv/dwong/paperb/paperc_digits_e2/20261201T1430Z-a02` |
| Compute admission receipt | `/ceph/dwong/paperc_digits_e2_dispatch_20261201T1430Z-a02/admission.json` |

Keep the existing exclusive roster lock. Record a fresh Compute journal ID before dispatch, verify all
destination paths and IDs against the job record, and bind the watcher, server and admitted identity to a02.
Compute verifies the prior job has exited and sealed. Use the same CPU allocation, interpreter, worker
settings, proposer GPU and two-hop loopback route as specified for a01. Obtain the reviewed label-free binding
preflight at the new launch pin and recheck availability and live identity immediately before starting. Paper B
retains priority on both hosts throughout. The exact candidate commands are below. The accepted preflight binds the supervisor and watcher script bytes and their live identities.

For option A the admitted watcher may temporarily hold future operations while the same route recovers under the
reviewed protocol. A live forward after reconnect is required before work resumes. Code or proposer identity mismatches and other protocol
errors and resource revocation retain their STOP rules. Transport loss that interrupts or makes a manager
exchange ambiguous seals the attempt, as does a hold that cannot recover. Report the reason, exact spent charges,
coverage, wrapper exit, job ID, re-attestation or close record, and seal receipt digest. Verify all bytes before
writing the seal receipt. A further attempt requires a fresh decision with updated stage accounting.
[Proposed route checks](../proposals/PAPERC_DIGITS_E2_ROUTE_HARDENING_20261201.md)

## Watcher receipt and manager boundary

Use the [a01 admission fields](paperc_digits_e2_pilot_20261201.md#resource-admission-and-preflight)
with the a02 attempt ID. The admitted watcher keeps the same bound identities
and atomically publishes the full receipt. Add the following fields.

- `checked_monotonic_ns` is the Linux `time.monotonic_ns()` value for
  the fresh heartbeat on the runner's host and boot, in addition to
  `checked_utc`. A heartbeat at least 10 seconds old is stale.
- `route_state` is `ready` while admitted and `hold` during recovery.
  Publish the hold before checking recovery. Start `route_generation` at
  integer 0 and increment it on entry to every hold. Keep the new
  generation across its recovery.
- During `hold`, set `route_hold_started_monotonic_ns` at the detected
  failure. Keep the same start and generation across heartbeats.
  The runner refuses a hold at 20 seconds. Recovery needs two
  consecutive successful forwarded probes of the pinned model and
  the complete route, proposer, watcher, runtime, lease, CPU and Paper B
  re-attestation from the reviewed design. The watcher allows at most
  three recovery polls, nominally five seconds apart.
- Revoke immediately for Paper B demand, uncertain occupancy, identity
  changes, unavailable leases, bad pins or persistent failure.
  Revoke through `paper_b_clear: false` or `route_state: revoked` and
  publish `revocation_kind` as `protocol` for a confirmed change to a
  pin or identity, or `resource` for availability and Paper B demand.
  Omit `revocation_kind` in ready or hold receipts. Preserve the exact
  reason in the Compute log.

Before root entry and every manager or CPU dispatch, the runner waits
for a fresh admitted receipt. The runner persists the charge claim and then
rechecks admission before dispatch. A refusal keeps the claim in the
attempt's conservative accounting. Each manager call uses the pinned
single-attempt transport and must return on the same ready generation
before its proposal enters the campaign. Connection loss, timeout or
an ambiguous in-flight reply leaves one charge and stops the attempt
without an ordinary proposal outcome. In-flight CPU work that was
admitted remains charged. Paper B retains priority on both hosts.

## Preflight and operator command

Run from the exact clean code checkout on deepthought2 with the pinned
harness checkout. Set `PAPER` to the code checkout, `HARNESS` to the pinned
harness, `SPEC_FILE` to the verified spec copy outside the code tree, and
`CPUSET` to the live admitted 63-CPU affinity set. Refresh Git before each
invocation. The preflight makes no manager request or worker execution
and claims no roster. Separately record the reviewed label-free failure
injections required by the route design and verify supervisor and
watcher process identity and hashes before each launch.

```sh
cd "${PAPER:?}" || exit 1
git fetch origin || exit 1
test "$(git rev-parse HEAD)" = 68f3aa8d20dcdbaea1563f20f6a12a9f91c30be7 || exit 1
export PATH="/ceph/dwong/r1_prepare_20261025/venv/bin:$PATH"
export PYTHONPATH="$PAPER/paperC/src" PYTHONDONTWRITEBYTECODE=1
export AR_HARNESS_ROOT="${HARNESS:?}" LLAMACPP_BASE_URL=http://127.0.0.1:18095/v1
export LLAMACPP_CACHE_PROMPT=false
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
admission=/ceph/dwong/paperc_digits_e2_dispatch_20261201T1430Z-a02/admission.json
taskset -c "${CPUSET:?}" python3 -m paperc.e2_pilot_run --paper "$PAPER" \
  --spec "${SPEC_FILE:?}" --window "$admission" --preflight
```

After the separate author signature and coordinator publication, recheck
availability, exact pins, path freshness and dispatch key, then proceed
in the same shell and environment.

```sh
git fetch origin || exit 1
taskset -c "${CPUSET:?}" python3 -m paperc.e2_pilot_run --paper "$PAPER" \
  --spec "${SPEC_FILE:?}" --window "$admission"
```
