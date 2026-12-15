# local/20261215-04 — test-only: second flake in r1/tests/test_t1_g5_job.py (Linux matched suite STOP)
Compute's Linux receipts attempt b (origin/coord/compute 162e4fbe) stopped on one new FAILED id at tip a9d93b12: test_job_stops_and_refusals (timestamp /
substring issue per Compute). Same file as local/20261215-01. Diagnose, fix test-only (no production change) so substring checks cannot hit timestamps/digests;
200× repeat; matched suite 0 new ids; review; deliver on a branch off main 0a295f7b (detached worktree, reuse your slot). I merge it to main; the driver branch
then merges main and Compute re-runs the Linux receipts.
