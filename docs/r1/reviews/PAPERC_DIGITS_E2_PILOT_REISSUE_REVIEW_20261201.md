# Independent Tier-E review — Paper C digits E2 reissue draft

Task: `local/20261201-06`  
Base-Commit: `b2b7580a374e94b725e773805bd276d3db98a6be`  
Reviewed-Commit: `cac5a2e39ac9ac0f43280cd5ec5aff663f7770fd`  
Verdict: ACCEPTED

The independent review accepts the route proposal, unsigned authorization draft and decision sheet for author consideration. The implementation, Compute preflight and signed launch authority require their own reviews and bindings.

## Recheck

The first draft at `10f5d51090e6277cda88b10530a3bb7ec120d2bc` used “replay” both for key reuse and for the collection proposed for analysis. Stage design §1 excludes replay observations from the denominator, whereas §3 permits declared seed-key sharing for replay. The revised draft requires a new author row designating a02 as the single replacement collection, explicitly excludes a01 and diagnostic replay observations, and keeps incomplete a02 coverage at `relevance unevaluated`. The revised watcher proposal publishes the hold before attempting recovery and names watcher/proposer PID and start-identity changes in the revocation test. No remaining findings in the draft.

## Checks

- Verified the published a01 signature digest against the STOP summary and matched the account against R1-PAPERC-E2-STAGE-A. The CPU total is 21 starts + 412 candidate runs + 911 audits = 1,344. The 413 calls and 1,344 executions leave 4,387 and 12,516 respectively. The draft keeps the per-root ceilings and preserves partial work when an aggregate cap binds. Durable pre-dispatch accounting covers starts, candidates, audit executions and every manager call.
- Recomputed the canonical manifest independently from the published registry and roster rules. All 60 ordered roots and 14,400 unique possible proposer keys reproduced SHA-256 `c65bb4d992c0f16a33cf68c9c8786291552611d0478d24e82bc9d8da0fc09265`. The existing seed manifest and collision fixture passed with `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=paperC/src python3.11 -m pytest -q -p no:cacheprovider paperC/tests/test_e2_pilot.py::test_seed_manifest_and_collision` (1 passed).
- Verified the draft specifies a new attempt identifier and distinct output, scratch, seal and admission paths with a freshness check still required. The previous note and its signed row remain historical. The new note is `approved: false`, with code/spec/review pins pending until implementation and preflight.
- Verified recovery is limited to a route hold with a fresh watcher, identical admitted proposer and successful re-attestation. An affected or ambiguous manager call ends the attempt and remains charged. Paper B demand, uncertain occupancy, identity or lease changes, and stale admission close the window. Resource-probe bounds govern availability under R1-NO-TIMEOUT (4). The acceptance cases cover label-free recovery, revocation, interrupted calls, both caps and duplicate claims.
- Verified the option sheet covers hardened reissue, reissue with existing route behavior, and closing at relevance unevaluated. The time figures are planning proxies, and both reissue options need a new signature. `git diff --check` passed. The review covered three new Markdown files. The full `r1/tests` comparison applies when executable changes are proposed.

| Reviewed artifact | SHA-256 |
| --- | --- |
| `PAPERC_DIGITS_E2_PILOT_REISSUE_DRAFT_20261201.md` | `1e0d8fcdbc1c71bd72ab4a1ecac3e9084f7ad966fa5d13f7cfb6c7119d832836` |
| `PAPERC_DIGITS_E2_ROUTE_HARDENING_20261201.md` | `de4ad57214bdd7af2064f05e184365524ea89508661713d32fe0b631f537652d` |
| `PAPERC_DIGITS_E2_REISSUE_OPTIONS_20261201.md` | `72cc33f412d6615a435f1accd1c34da986c776f91582b107c912cf8a8a40a193` |
