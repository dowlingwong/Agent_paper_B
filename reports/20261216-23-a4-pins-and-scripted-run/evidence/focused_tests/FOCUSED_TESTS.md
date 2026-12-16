# Focused tests on final prepared scripts (deepthought, 2026-12-16T19:01Z)

All tests ran in fresh /tmp directories under /tmp/pbc-20261216-23-prep; no service,
GPU, campaign, real root write or sealed data access.

- a4_job.py sha256 70d58eef76ca9bb7b0b0af2f6d2f41258c7f1169bab49431565bc8932bb62f7a
- lease_runner.py sha256 409cd5882d20d9758a2d709ea1bcd3f2bea867c8866b36df90e9ff92c6300b26
- run_audit.sh sha256 de4fc433b576dbddf72ca7d90e6bb47af574e087fb3f0f9bf6b7be427b16f91a

1. test_pairhours_helper.py (sha256 20eaaf6d32c007af22d99982134b43bfa0588ea60890b0c8eeeb3ded885b6e45) -> PAIR_HOURS_HELPER_TESTS_PASS.
   Covers 0 h empty root, closed release 1 h, overlapping service union 1 h, disjoint service +0.25 h, current lease, earlier lease without release using guardian end record, STOP on no end evidence, STOP on service stop without start.
2. test_lease_runner_new.py (sha256 fdb92b26bb6f05e1d62e1854ff9310c36e2a41fcb77f279a81579ef212fd5e05) -> normal_rc 0; LEASE_RUNNER_NORMAL_AND_KILL_TESTS_PASS.
   Covers child env PAPERB_A4_LEASE_* variables, guardian end record, SIGKILL wrapper, command group end, no release record after kill. First attempted base copied a stale observed.json with lease=true and was refused as designed; fresh base used the real at-rest observed.json (lease=false).
3. test_audit_state_max_final.sh (sha256 5371a9d9ba7d037044abab3ce16c82b39b07cca75e3fa51264d82c7973cfaf65) -> state_max_rc=0, status COMPLETE.
   Covers max(audit_fits_state.fits_started=7, audit_records.audit_fits.used=5)=7, prior_started=7, started_this_run=60, used=67, limit=80; receipt records prior 7 and source line; invalid state STOPs with no output directory.
