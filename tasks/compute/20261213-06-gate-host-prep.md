# compute/20261213-06 — P0 gate host preparation, values-free (no staging of inputs, no step 5) — before -05 and -04

Main bc28e7230 carries the reviewed gate wrapper (d3_gate_output.py 2973deb8…). The execution card follows local/20261213-10 and its re-check.
Prepare, without staging inputs or running any gate step:
1. Gate host and checkout: a fresh detached checkout of main (the card will pin the final commit), tracked-clean; the Python ($PY) that
   satisfies the gate's NumPy pin (the gate STOPs on NumPy 1.24.3; worker venv NumPy 2.4.4 passes) — record path and versions.
2. G.5 staged root: identify the T1 (g5) release root from receipt 18f2fb90… and propose its staged location (replacing
   `<staged-g5-release-root>`), with a copy plan and a hash record method. Do not copy test partition bytes yet; do not open any.
3. Run the values-free `_verify_receipts` preflight on the host receipt paths for 5cdc1989… / ac08fce0… / 18f2fb90…; record PASS/FAIL only.
4. Draft the exact command block for the card (host, checkout, $PY, ATTEMPT.json exclusive create, order primary → dup_secondary →
   wdbc_sensitivity, commit/push of each artifact with hash-only checks), consistent with Local's updated plan once it lands.
No value printed; any refusal is a STOP and a report. Precondition 8 (proof checks of T4 Prop. 7/9 before the read) is already met:
docs/r1/theory/author_packets_20261122/AI_PROOF_CHECK_20261123.md + SPOT_CHECK_COORDINATOR_20261123.md.
