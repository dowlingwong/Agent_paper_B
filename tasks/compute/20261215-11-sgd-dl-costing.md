# compute/20261215-11 — DACBench step 3 (desk, parallel): cost SGD-DL and specify checkpoint restoration (R1-BC-DACBENCH)
Runbook §4E order 3; docs/r1/references/DACBench_study.md. Desk work only (no GPU run): per-run cost of SGD-DL on our hosts (TASL-7 now; TASL-2 when back;
Ada/deepthought), checkpoint size/frequency, a restoration spec that makes paired replay exact (what state must be saved: weights, optimizer, RNG, data order),
and a fork-block budget estimate. Engineering only; detached work (R1-LOCAL-BRANCH-LIMIT). Do not disturb the running Linux receipts job. Report.

## 16 Dec ~00:25 — definitions v1.1 ACCEPTED and on main (11c9cdf3, docs/r1/proposals/DACBENCH_DEFINITIONS_20261215.md). Update the SGD-DL spec to match:
record each root's prefix rate (0.001/0.01 by root parity — do not hard-code 0.01 for epochs 1–5); redo sizing per prefix; add the divergence checks (failed
runs scored at 20 nats per v1.1). Desk only; one reused slot. Report.
