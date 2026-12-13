# local/20261213-10 — P0: enforce the gate-wrapper minors in code before the one-time read (small; do NEXT)

Wrapper merged to main bc28e7230 (d3_gate_output.py 2973deb8…). Coordinator tier-E review `review-20261213-gate-wrapper-claude` 1d9d2ae2:
ACCEPTED WITH MINORS — four safeguards exist only as operator rules. The read can happen once, so the coordinator decided to enforce them
in code first. On a new branch from main bc28e7230, with regression tests from the reviewer's probes:
M1 (d3_gate_output.py:301-312) refuse dup_secondary / wdbc_sensitivity unless the primary capture exists and is published.
M2 (:116-124) hash the prediction files themselves into build.json.predictions (not constants).
M3 (:103) refuse the committed receipt copy as the "host" receipt path; host path and committed copy must both exist and hash-match.
M4 (:191-193) stage_inputs fetches and refuses if step 5 is already published.
Plan text (docs/r1/proposals/C3_GATE_C1_READ_EXECUTION_PLAN_20261212.md): M5 stale base/receipt text; §3.4 → ANY refusal is a STOP
(R1-TEST-RELEASE-ATTEMPT-2-DEVIATIONS); exact commit/push commands for step 5, each step-6 capture and the utility that work without
moving a capture directory and without pulling over untracked captures (the reviewer showed a pull over untracked captures fails);
a concrete exclusive-create command for ATTEMPT.json; hash-only checks per push (R1-GATE-RECEIPTS-AND-ARTIFACT-PUSH); gate_report.json
is first opened by the coordinator's reviewer, not by Compute. Never edit the 11 pinned files. Focused tests with the gate-prep venv
(NumPy 2.4.4) + matched full suite; worker review; report. The same tier-E reviewer re-checks; then the gate execution card is issued.
