# local/20261206-13 — P.4 phase 2 (A5): reviewed launcher + exact unsigned launch note (Paper B mainline)

Final Ada preflight merged on `main` `30980ab3` (review `P4_PHASE2_FINAL_PREFLIGHT_REVIEW_20261206.md` ACCEPTED WITH MINORS @ 71fd1f1a). Complete
the stage note `docs/r1/authorizations/TRACKP_P4_PHASE2_A5_AUTHORIZATION_DRAFT_20261206.md` per the review's item-6 list:
- `phase2_second_guard_preflight_sha256: b0e87eb7904f314281233be878f2a1ec242e8148d4ac14be8f453f69d18075df` (NOT the guard receipt e2c5fd4c; one key only).
- A reviewed project launcher that wires the weighted loader, fit grid and per-suite reporting, at a `project_signed_launch_commit` that keeps the caller
  at `a951e25c` (if it cannot, redo the data spec and preflight); the launch `spec_sha256`; a reserved `run_id`.
- `stage_reporting_threshold_gpu_hours` proposed against 203.25 / 254.07 GPU-h, with device-hours and occupancy shown separately and the capacity caveat
  (full 896-token length inferred, not measured).
- The costed roster and the autoresearch leave-one-suite-out STOP disclosed; no prose lines of the form `word: …` (the parser reads them as keys).
- Bind the signed readings amendment 6c7c2156 in the note text and say it is textual (review m5); the exact proposed `R1-P4-PHASE2-A5-LAUNCH` PLAN row
  carrying the note path `docs/r1/authorizations/trackp_p4_phase2_YYYYMMDD.md` and sha256 placeholder.
Launcher code: tests + independent tier-E; the coordinator runs the full suite and simulates `authorize` on a published fixture before the author signs.
