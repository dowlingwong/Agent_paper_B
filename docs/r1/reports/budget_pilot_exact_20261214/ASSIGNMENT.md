# local/20261214-01 · Pre-assignment collision check

Coordinator 19b2a185f authorized the fixed first-disjoint rule after
the STOP at 7e4eb6b66. This check uses the same private master and
preserves the original candidate. The resulting map SHA-256 is
`45f42ce453f314f4996c256f5f0e2f8a3a79e4009ef1e669899cdcf453feafde`.

The private record binds the master hash and every selected nonce by
root position, identity, cap and slot. The assignment uses the checked
first candidate's starts and order, NumPy 2.4.4, harness 9bb416805,
metadata 10cd31084 and the two Paper C registries on dceffdd78.
At each cap in runner order, try nonce 0 through 255 in order. Take
the first stream whose 240 draws are unique and disjoint from the
snapshot and already reserved values in this private calculation.
No other search. Preserve all non-proposer draws. The rule follows
4bc8c502d before freezing. This metadata-only calculation leaves the
production runner's complete-registry guard unchanged.

The check covered one master, 56 instances, 560 audits, 17,920
verification values and 26,880 proposer positions. All 45,417 integers
are unique with zero intersections against the pinned exclusions.
No evidence, registry write, campaign, lease, retry or launch.

Freeze only after independent verification. Compute -13 then checks
the frozen bytes read-only. Keep the master, positional record and
map private. At launch check the frozen assignment against actual prior
D26 streams and current Paper C and pending reservations. Stop on any
collision or gap. Never rerun nonce selection against updated exclusions.
The production validator needs a separate frozen-map check before use.
