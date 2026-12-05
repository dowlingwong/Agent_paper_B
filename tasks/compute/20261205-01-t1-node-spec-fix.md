# compute/20261205-01 — T1 node-spec digest fix (re-routed from local/20261205-01; FIRST priority)

R1-T1-FIX-ROUTE (`main` `96c50f3c`; author, 5 Dec): Local is out of quota until 10 Dec, so Compute implements
`tasks/local/20261205-01-t1-node-spec-canonical-fix.md` exactly (items 1–5): canonical comparison in `g5_assemble.node_metric()` using the pinned
harness's existing rule; all eight node-spec checks as a metadata-only preflight before any seal read or archive hashing; tests (valid passes;
altered digest / altered YAML / missing spec STOP; ordering asserted); why C15 missed it + minimal re-coverage; the release-package delta (executable
diff base, C15 candidate-code manifest and pins, ledger) and whether any signed T1 cell or pin changes.

Desk work on a branch `compute-20261205-01-t1-node-spec-fix` from current `main`; no sealed read, no TASL-2 job. Report the exact candidate tip and
your own test results. Do NOT self-review: the coordinator routes an independent Claude tier-E reviewer and runs the full suite base vs merge.

## Round 2 (5 Dec, after independent review) — fix before re-review

Independent Claude tier-E review `docs/r1/reviews/T1_NODE_SPEC_FIX_REVIEW_20261205.md` on branch `review-20261205-01-t1-node-spec-fix` @ `8732b643`:
**NOT ACCEPTED @ 4694361e** — the code fix is confirmed correct (canonical rule = harness at cbf7a003/ccdb3774/d2ce4701; 9/9 real blobs; ordering
before any seal read). Fix on the same branch:
- **B1 (blocking):** `r1/tests/test_t1_g5_addendum.py::test_release_routes_mlgym_to_primary_and_1gc_to_own_output` passes at base, fails at the
  candidate (`KeyError: 'nodes'` from the new preflight at `g5_assemble.py:787`). Monkeypatch `node_spec_preflight` there, ideally with a fake that
  asserts the base-roster and addendum calls happen before `derive`. Run every test file that imports `g5_assemble`, base vs candidate.
- **M1:** keep `docs/r1/proposals/T1_TRAINDEV_RELEASE_BINDINGS_DRAFT_20261130.md` byte-identical (PLAN cites its sha256 `13badbba…` as the signed
  package); put the corrected executable-diff base, the node-spec preflight snippet (m4) and the delta in a separate file.
- **M2:** RECORD must say the two pins (executable-diff base, C15 candidate manifest) change and go to the author for confirmation under
  R1-T1-FIX-ROUTE; the cell text does not change.
- Minors worth taking: m1 (check git's return code in the preflight), m3 (test that an addendum-node mismatch stops before the main seal opens).
Then report the new tip; the coordinator re-routes the same reviewer for a delta recheck and finishes the full suite. A/A launch
(`compute/20261205-02`) may start after this delivery.
