# local/20261214-01 · Private first-candidate review

**ACCEPTED for the STOP only.** Keep the initial assignment private and halted.
No clearance for registration, a replacement stream, launch, or device replay.

I independently reviewed the sole change from dceffdd786a99481bb62b21486ad6ad9a2a82adc
to 9cedbe7ffccdf5d3efd3ef40949a750b6b0c9772. STOP.md has SHA-256
22d822e568ab5529d0e160a97fd40094ff5522f58663f574087388edef9061cc.
The diff check passed. The private directory had mode 0700. All four
recorded hashes matched. The metadata bytes matched 10cd31084 and the
two current Paper C registry hashes matched the metadata.

Using independent read-only Python checks with NumPy 2.4.4 and clean
harness 9bb416805175149eb87b71f28d77530572aa4bce, I verified canonical
serialization, the existing master binding, all seven editable-file
start hashes, root and cell permutations, cap assignments, audit and
verification streams, and each D26 draw at the recorded nonce zero.
I did not execute the original check script or sample an alternative.
I converted all 88 descriptors to closed intervals, yielding 83 distinct
intervals. Each of the 45,417 integers was unique and clear of the
additional point exclusions.

| Purpose | Count | Distinct interval hits by value |
|---|---:|---:|
| Master | 1 | 0 |
| Instances | 56 | 0 |
| Audits | 560 | 0 |
| Verification | 17,920 | 0 |
| Proposer | 26,880 | 33 |

There were 40 matching value–interval pairs because of nested ranges.
The earlier envelope check did not cover proposer draws. This result is
specific to the first candidate. The fixed nonce loop at 4bc8c502d
could change the assignment and must await a ruling under coordinator
55c83254a and the no-redraw text in Writer 5c42d055. The Compute
cross-check and launch-time D26 and later Paper C checks remain separate.
No protected read, registry change, remote job or software test suite.
