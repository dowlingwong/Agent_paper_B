# compute/20261215-11 — DACBench step 3 (desk, parallel): cost SGD-DL and specify checkpoint restoration (R1-BC-DACBENCH)
Runbook §4E order 3; docs/r1/references/DACBench_study.md. Desk work only (no GPU run): per-run cost of SGD-DL on our hosts (TASL-7 now; TASL-2 when back;
Ada/deepthought), checkpoint size/frequency, a restoration spec that makes paired replay exact (what state must be saved: weights, optimizer, RNG, data order),
and a fork-block budget estimate. Engineering only; detached work (R1-LOCAL-BRANCH-LIMIT). Do not disturb the running Linux receipts job. Report.
