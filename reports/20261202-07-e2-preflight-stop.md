# Compute/20261202-02 — E2 label-free failure-injection preflight: STOP (brief loss did not recover)

**Task.** `compute/20261202-02` (R1-PAPERC-E2-REISSUE-A, Paper C E2 a02 route hardening, Compute part). Paper B
kept priority; this is the one short E2 step of round 20261202-06 after the G.5 status check.
**Base.** `origin/main` `d15d8306c` (has the merged `local/20261202-02` implementation). **Code.** reviewed
branch `compute-20261202-02-e2-route-supervisor` @ `4e7b5c310`; **review** R5
`compute-20261202-02-e2-route-supervisor-review` @ `c3eede451`, verdict **ACCEPTED WITH MINORS**.
**Report branch.** `coord-compute-report-20261202-02`; this file is a later commit on it.

**Verdict: STOP.** The required "brief outage between calls and same-identity recovery" was injected and the
route **revoked instead of recovering**. The preflight is not passed; the E2 reissue note must not be sent to
the author until the recovery behavior is fixed, re-reviewed and the preflight is clean.

## What was injected

The admitted label-free route was the reviewed Mac two-hop supervisor/watcher between deepthought2 and the
Ada-side inert fixture (19/21-byte files, no real proposer, roster, label or audit row):

| Item | Value |
|---|---|
| supervisor | pid `13501`, tmux `e2-preflight-supervisor-20261202-b` |
| watcher | pid `2542172`, tmux `e2-preflight-watcher-20261202-b` |
| local hop | pid `13503`, `ssh -L 127.0.0.1:18095:127.0.0.1:18095 zli538@ada_server` |
| remote hop | pid `13504`, `ssh -R 127.0.0.1:18095:127.0.0.1:18095 dwong@deepthought2` |
| admitted state | supervisor `ready` at 04:28:44Z; `admission_b.json` `route_state=ready` at 04:28:26Z |
| injection | `kill -9 13503` (the local forward hop) at **04:28:44Z** |

## Observed sequence (metadata only)

| UTC | Event |
|---|---|
| 04:28:26 | watcher receipt `admission_b.json`: `route_state=ready`, `paper_b_clear=true` |
| 04:28:44 | local hop `13503` killed; supervisor state still `ready` (from 04:28:44Z) |
| 04:28:54 | supervisor publishes `restarting`; a new local hop pid appears |
| 04:29:02 | watcher publishes `route_state=revoked`, `revocation_kind=resource` |
| 04:29:16 | supervisor publishes `state=revoked`, reason `route did not recover within 20 s`, `revocation_kind=resource`, and exits 3 |

Both loopback legs and the identity never re-verified inside the 20-second monotonic window. No E2 job, call,
charge or output was created; the route is closed and no process is left running.

## Requirement it fails

[Route-hardening design](../docs/r1/proposals/PAPERC_DIGITS_E2_ROUTE_HARDENING_20261201.md): "Brief outage between
calls and same-identity recovery — work waits, no charge is issued during the hold, both loopback legs and
identity revalidate, next boundary opens once." The supervisor is also required to restart only the project's
own failed hop and recover inside the 20-second window. The observed behavior is the persistent-loss path,
not the brief-loss path.

The injection here kills a hop process; that is the supervisor's declared restart case ("restart only the
project's own failed hop under its existing owner"). A reviewer may still ask whether a pure packet drop is
the intended injection; either way, a killed hop is within the card's "failure injection on the bound route"
and exposed a recovery gap. Likely candidates to check next (not decided here): the restarted reverse
forward cannot rebind the same port while the deepthought2-side session lingers, and/or the restart path
restarts more than the failed hop.

## Evidence hashes

| File | sha256 |
|---|---|
| local `identity.json` (equals remote `/ceph/dwong/e2_preflight_20261202/identity.json`) | `72a9e24679a6253f7c3eb4156ebe1c4c5255468af99996abb20d84598144cfaf` |
| local `supervisor_local2.json` (equals remote `supervisor.json`, revoked state) | `09b158398c8ac4cc7991bdefe947294393b5ab3aecaad0fef622912399843297` |
| local `supervisor2.log` (ssh stderr only, no route values) | `d39120ed9f864a60e1286905cfbf3154beb34de98742946d2eb86c713432e7ff` |
| remote `receipts/admission_b.json` (revoked) | `3cef82c49ef5c4a54d46cc36d3bc115507ed4797f3eab5bad97c2a13988b7e64` |

## What unblocks the task

1. Fix the brief-loss recovery on `compute-20261202-02-e2-route-supervisor` (restart the failed hop only;
   make both legs re-verify inside the window; keep the same identity).
2. Fresh independent review of the fix (the R5 verdict covers `4e7b5c310`, not the fix).
3. Rerun the label-free preflight on the bound route: brief loss → recovery with no charge; persistent loss
   → clean STOP; stale receipt / watcher exit → admission closes.
4. Then the coordinator/local can prepare the E2 reissue note. No author signature is requested from this
   round.

## Tests and review

- No code, spec, note, seal or evidence file changed. This is a preflight record, not a code unit; the code
  review remains R5 **ACCEPTED WITH MINORS** at `4e7b5c310`.
- `decided alone`: killed the local hop as the card-authorised brief-loss injection; stopped after the
  observed revoke rather than retrying to obtain a pass; left the route closed; did not touch node 8, the
  G.5 leases, or any foreign process.
