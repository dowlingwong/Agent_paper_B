# Paper C digits E2 pilot — proposed R1 route hardening

Task `local/20261201-06`. Engineering design for author option A. Scope is the same Compute-managed Mac two-hop
loopback route, from deepthought2 to the pinned proposer on Ada card 2, port 18095. Availability and release of these
resources remain subject to Paper B priority.

## Observed failure and governing record

The published [a01 STOP record](../reports/paperc_digits_e2_pilot_20261201/STOP_RECORD.md) says watcher 1773104
closed admission at 20:19:33Z after a failed forwarded-path probe. The runner saw the watcher exit, sealed at its
next boundary and reported `relevance unevaluated`. The Mac listener and Ada server were alive when checked later.
This identifies loss of the end-to-end route at the watcher and leaves the failing hop and duration unknown.
Compute also recorded a route loss during C(b) earlier that day. C(b)'s signed re-attempt clause was specific to
that run. The E2 a01 signed note requires sealing on forward or server loss. Its wording controls a01's disposition
and the reissue should make the new PLAN row, note and executable behavior agree.
[Original E2 note](../authorizations/paperc_digits_e2_pilot_20261201.md)

## Proposed behavior

1. **Compute's Mac supervisor.** Keep the Mac awake while the slot is admitted. Supervise the existing forward
   processes, require successful listener setup, use transport keepalives and restart only the project's own
   failed hop under its existing owner. Verify both loopback legs after reconnecting. Use the same endpoints,
   account and credentials. A live local listener alone is insufficient to reopen the route.
2. **Compute's deepthought2 watcher.** The same admitted process records a fresh monotonic heartbeat and
   publishes route state atomically alongside the stable identity fields. A failed, timed-out or malformed
   forwarded `/v1/models` response immediately holds the next work boundary. Only after atomically publishing the hold may the
   watcher begin recovery checks. A route hold may clear only
   after two consecutive successful forwarded probes of the pinned model and a full recheck of Paper B
   availability, CPU admission, the roster lock, both loopback legs, proposer PID and start identity,
   GPU UUID and lease, and pinned runtime. Propose at most three recovery poll rounds, nominally five seconds
   apart, with the checks and hold bounded by a 20-second monotonic window from the first detected failure.
   Bind these parameters in the reviewed preflight, watcher and launch note. If any probe or re-attestation
   stalls past that window, revoke and seal. While the route is held, the watcher continues its Paper B
   and identity checks. Paper B demand, uncertain occupancy, stale or exited watcher, lost server or lease,
   changed identity or a bad pin all revoke immediately. Bounds apply to resource-health checks under
   R1-NO-TIMEOUT (4). A confirmed identity mismatch is reported as a protocol STOP.
3. **Local's runner and transport guard.** Require a fresh watcher state for the admitted job identity
   before a root starts and before each manager call (including revisions), candidate run, start or audit.
   Hold at those boundaries during route recovery. Already-dispatched CPU work may finish, and all dispatched
   work remains charged. Recheck the route generation across a manager call and before using its reply.
   Surface a transport failure or ambiguous reply during a route interruption before proposal handling can
   record a normal parse failure, skip or decision. A transient failure between calls can be repaired and the
   runner can continue at the next boundary with the same proposer and watcher. An affected or ambiguous
   in-flight call seals the attempt as a resource STOP with the partial root preserved and the call charged.
   If a provider layer converts transport errors into ordinary failures, add a pinned adapter or a reviewed
   harness change at the layer that still knows the error type. A definitively received response on a healthy,
   stable route follows the existing proposal handling.
4. **Root re-attempt boundary.** This proposal uses one claim of the fixed roster and one execution of
   each root per attempt. Recovery during a hold can continue only from the same boundary. A terminal
   route loss or interrupted manager exchange ends the attempt. A later per-root re-attempt rule would be
   a separate design choice needing a new signed clause and runner logic: first seal the interrupted root,
   retain all its charges, recheck admission and identity, and use a new root-attempt path with at most one
   admitted result for that root. The C(b) clause alone supplies no such authority for E2.

## Implementation and review before a02

Compute owns the supervisor and watcher. Local owns the runner's hold and freshness checks, per-call transport
classification, hard aggregate charge accounting and new signed-authority binding. Keep the last successfully
verified job/route identity explicit through the hold so a restarted watcher or proposer cannot inherit admission.
Pin the exact code, including the operator scripts and any proposer adapter, alongside the spec and note. Bind
all launch inputs at one published snapshot and review the implementation and full suite against its code base.

Before signing, Compute runs a label-free binding preflight and records the exact hashes and synthetic failure
injections. Exercise the following on the proposed route with a status-only endpoint or equivalent inert fixtures.

| Given | Required observation |
| --- | --- |
| Unbroken R1 path | Watcher and proposer identity stay fixed and admission binds to the draft attempt. |
| Brief outage between calls and same-identity recovery | Work waits, no charge is issued during the hold, both loopback legs and identity revalidate, next boundary opens once. |
| Stalled poll, persistent loss, stale receipt or watcher exit | Admission closes within the bound, the next boundary refuses, the reason is recorded. |
| Paper B demand during recovery, lease loss or a change to the watcher or proposer PID or start identity | Immediate revocation, with no grace. |
| Transport failure or ambiguous reply during a synthetic manager call | Exactly one issued call remains charged. No synthetic failure enters the ordinary proposal or audit outcome stream. |
| Exhaust either aggregate cap on a fixture with a partial root | Next charge is refused, spent work and fixed-roster coverage are sealed, and the result is `relevance unevaluated`. |
| Existing output, scratch or seal path or duplicate roster claim | No second execution or reuse. |

An accepted implementation and a reviewed binding receipt are prerequisites to the separate author signature.
[Unsigned reissue](../authorizations/PAPERC_DIGITS_E2_PILOT_REISSUE_DRAFT_20261201.md)
