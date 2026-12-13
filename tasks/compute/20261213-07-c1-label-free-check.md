# compute/20261213-07 — C1 rebind: 576-campaign LABEL-FREE provenance check on the proposed pin (after -06; parallel P1)

From local/20261213-03 (report fbef1f86): preparation branch `local-20261213-03-c1-chain-rebind` @ aeb5373d6d2eafd79737d72ce707a77b47be449a,
handoff docs/r1/reports/c1_chain_rebind_20261213/COMPUTE_HANDOFF.md (clean detached data-root pin, byte-identical binding d17f4d22…, fresh
output directory, exact command). Run exactly that label-free check on the authorized host (existing train/dev data only). No C1 rate, no
test partition, no label value read or printed; counts, hashes and PASS/FAIL only. Any refusal or unexpected file is a STOP and a report.
Record host, HEAD, binding hash, receipt sha256 and timings; commit the receipt to a Compute branch; report for coordinator + Local.
The rebind itself still needs the author's decision on R1-C1-CHAIN-REBIND (draft C1_CHAIN_REBIND_DRAFT_20261213.md); C1 does not block the gate.

## 13 Dec 09:40 — attempt 2 cleared (coordinator)
Attempt 1 STOPPED correctly before any run (report 18a16e60; dirty data-root left untouched). Local revised the handoff:
`local-20261213-11-c1-handoff-revision` @ 8ec46e23a790ad02f1298abe3339c2dbe602bb4b (report 6d097f75; worker review accepted). Follow the
revised COMPUTE_HANDOFF.md exactly: NEW clean detached checkout at the pin (objects fetched from origin), explicit read-only input paths,
fresh attempt directory `attempt-02`. Never write into or modify /work/dwong/s2_audit_20261122/paper. Label-free only; counts, hashes,
PASS/FAIL. Any refusal or unexpected file = STOP and report. Priority: next Compute card.
