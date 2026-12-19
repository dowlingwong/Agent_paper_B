# §4F · Coordinator technical acceptance of the launch-binding code · 20:34 CET 19 Dec 2026

**Scope.** This covers the code at `compute-20261219-75-b4f-launch-binding` @ `2abadb8861471cbfa393018556561766e9e32e6c` (stage record revision 8d), together with the effective stage manifest in Compute -75 addendum 42 (`coord/compute` 84a45ce89). This is technical acceptance only. It authorizes no qualification, launch, read or spend.

**Independent review.** Local -80 addenda 6 and 8–13 attack-reviewed the code. The final verdict, addendum 13 (`coord/local` 52d0d95e7), is **ACCEPT for the code as a whole**. Every Local attack file, addenda 6 to 12, passes unchanged. `verify_packet.py` gives 203 of 203 checks.

**Matched final-release suite** (Compute -75 addendum 42):
- The candidate full suite at 2abadb886 has 190 unique FAILED/ERROR ids.
- The published release baseline (Local -74 addendum 4, base `710ca9c14`, reused by Local -78 addendum 11) has 184 ids.
- **0 ids are missing and 6 are new.** All 6 are shared-repository reference conditions, not code failures:
  - 3 need `refs/remotes/origin/c1-chain-checkout-20261210`, which has since been archived;
  - 3 fail a temp-repo push because the shared local `main` is now ahead, at 4dbd604e8.
- A targeted run of exactly those 6 tests at release base `a4c3262c6`, in the same environment, fails identically (`baseline-targeted-fail-ids.txt` `319004c0…`).
- The candidate differs from the release base only by 15 added files. The existing tests are byte-identical.
- **Accepted: 0 new code-failure ids.**

**The Coordinator's own checks:**
- the advertised branch tip exists on origin;
- the chain `8be50642e` → `2abadb886` is a fast-forward;
- the search-divergence quote has been copied unchanged into `PREDICTION_AND_ANALYSIS.md` revision 3, sha256 `78d5ccb3…`.

**Decision: technical ACCEPT** for the code and the effective manifest at 2abadb886. Still open:
- Science stage ACCEPT;
- the qualification-protocol ruling, covering seed reuse, the 0.804 s termination gap, and §4A staging;
- owner approval of the engineering cap and the job bound;
- the measured c and N;
- PLAN.
