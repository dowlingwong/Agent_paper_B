# Paper C digits E2 relevance pilot — a02 authorization draft

```text
stage: paperc_digits_e2_relevance_pilot
task: local/20261201-06
approved: false
signed_by: pending
attempt_id: 20261201T1430Z-a02
paper_commit: pending
spec_path: pending
spec_sha256: pending
review_path: pending
review_sha256: pending
```

Draft of author option A. The executable, spec and review fields require a subsequent reviewed implementation and
Compute binding receipt. The coordinator must bind a new signed path and PLAN row and dispatch only from the
exact published launch commit. The ID is a proposed unused roster claim identifier. Compute verifies freshness
before signing and again before dispatch. Align the new row, spec and note with the single-claim route disposition
below and retain the original signed a01 note and row as historical records.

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

For either reissue option the current runner requires code changes. Its spec binder requires the original upper
bounds, launch path and task key. Its per-root counters assume the full roster budget. Implement a separate a02
authority binding and exact lower attempt-wide ceilings that reserve each charge before dispatch, including all
candidate-run paths. Verify that every dispatched CPU operation passes the guard and that no runner entry point
can claim a02 twice or reset its charge ledger. The signed branch must pin the reviewed code, prior STOP summary,
manifest and spec hashes, and the accepted review. The binding must still fail closed against published authority.

## Fixed roster and seed disposition

Run the exact ordered roster `s54000` through `s54059`, including all complete and partial a01 root IDs.
Use all the original per-root train/split seeds, reserved audit ranges, potential proposer keys and bootstrap key.
The published [seed registry extension](../../../paperC/seeds/registry_e2_extension_v1.json) reserves the exact
pilot block `[54000, 54060)` and audits `[10500000, 10560000)`. Hold the canonical manifest SHA-256 at
`c65bb4d992c0f16a33cf68c9c8786291552611d0478d24e82bc9d8da0fc09265` and rerun the disjointness checker.

The author may approve reuse of all a01 seed keys under the [stage design's key-sharing exception for replay](../../../paperC/docs/PAPERC_DIGITS_E2_STAGE_DRAFT_20261201.md#3-seed-and-resource-proposal).
Require the new PLAN row to designate a02 as the single replacement collection for the §1 relevance analysis.
The new attempt recomputes all starts, proposals and audits from scratch. Only a02's eligible observations enter
the relevance denominator, with 60 planned campaign clusters and each cluster counted once. Exclude all a01
observations, diagnostic replay and repeated trajectories. a01 contributes only to stage accounting and the
resource incident disclosure. Incomplete a02 coverage leaves relevance unevaluated. A fresh seed block would
require an author decision, a reviewed reservation and manifest amendment, and renewed overlap checks. Later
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
retains priority on both hosts throughout. The final note will include the preflight and launch command bound
to the new exact code and spec.

For option A the admitted watcher may temporarily hold future operations while the same route recovers under the
reviewed protocol. A live forward after reconnect is required before work resumes. Code or proposer identity mismatches and other protocol
errors and resource revocation retain their STOP rules. Transport loss that interrupts or makes a manager
exchange ambiguous seals the attempt, as does a hold that cannot recover. Report the reason, exact spent charges,
coverage, wrapper exit, job ID, re-attestation or close record, and seal receipt digest. Verify all bytes before
writing the seal receipt. A further attempt requires a fresh decision with updated stage accounting.
[Proposed route checks](../proposals/PAPERC_DIGITS_E2_ROUTE_HARDENING_20261201.md)
