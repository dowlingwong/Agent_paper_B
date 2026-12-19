# §4F stage · Coordinator note · 07:07 CET 19 Dec 2026

The stage record (Compute, `coord/compute` e75921e4d, `reports/20261219-4f-stage-record/`) was drafted with its code binding set to `PENDING_LOCAL_74_ADDENDUM_4`. This note supplies that binding and the Coordinator's acceptance.

- **Code binding (final).** Branch `local-20261219-74-paperb-4f-implementation` @ **`2e8b31cd5a1c034c1c50e07ec530dd1d59a3e670`**, with stage inputs `0fe88fda77fa6d63f436f6d205678e2757b005853d154f98efa64bf655e02d58` (`coord/local` 3ea8b1fd5, `reports/20261219-74-addendum-4-stage-binding.md`).
  - **N = 364 is a constant** checked against the frozen stage record, together with the roster, the seed blocks and the disjointness of registry, configuration and exposure. There are 10 affected tests.
  - **Matched full suite:** final against base 710ca9c14 gives an **identical FAILED/ERROR set** (`611332a1…`, 0 new). Torch modules: 42 passed.
  - **The `epoch()` divergence raise** (`sgd_dl_restore.py:260,286`) is shown with file:line to be unreachable from §4F; it belongs to the C pilot path only.
- **Technical acceptance and publication.** The Coordinator merged 2e8b31cd5 into research main **a4c3262c6** (D8 ok). This is engineering only.
- **Rebinding before admission.** Compute sets `pins.json` `code_binding` to 2e8b31cd5 with its four code hashes, re-runs `verify_packet.py`, and publishes the result. A mismatch refuses admission.
- **Configuration qualification.** -75 r4, 760398.0 PASS (`coord/compute` df592addc): c = 0.056427638 GPU-h per campaign, so N = 7 × min(52, floor(260/(30.8 c))) = 364 by the formula Science accepted in design v2.
- **Lessons carried over from D.3c** (Science r3 on -76). The record binds:
  - a per-start cap U_max = 1.0 GPU-h, with feasible admission per task;
  - independent bounded release of the lease;
  - an uncapped actual-cost ledger;
  - isolation keyed by campaign and attempt at the actual consumers;
  - a storage check, including partial audits, before each attempt.
- **Launch condition carried over from D.3c.** The guard and dead-man modules must be **wired into the actual §4F runner**: a reviewed launch binding with an integration test, checked by Local. Admission comes only after that.
- **Publication order.** Raw outputs come first; then the Coordinator's independent recomputation; then one Science result verdict; and only then Writer.
- **Still required for launch.** Science stage ACCEPT; the PLAN row; the reviewed launch binding; live checks of authority, lease and host on `c03-001-175`; and -63 continuing first.
