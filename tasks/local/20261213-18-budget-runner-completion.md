# local/20261213-18 — budget pilot runner: complete it against declaration rev 3 (after the gate template fix -16 and I2 -17)

Declaration rev 3 a357cdad ACCEPTED (review aa02ccfd0); your runner e4b78927 (local -15) covers W∈{5,40} at launch, cap 80, F/S arms, W=5
verification masking, ten-seed audits, randomized order with shared streams, seed map. Missing: (1) coordinator-signature validator
(`signed_by: coordinator (R1-COORDINATOR-EXPERIMENT-AUTHORITY)`) with rejection tests; (2) the single whole-root infrastructure re-attempt per
rev 3 / BATCH_EXECUTION §4 (counts against the same 65 GPU-h and run/call limits); (3) reconcile every field with rev 3 and integrate as a
batch-scheduler unit (one unit = one root) once I1–I3 close. Tests, matched suite, worker review; the coordinator routes tier-E.
