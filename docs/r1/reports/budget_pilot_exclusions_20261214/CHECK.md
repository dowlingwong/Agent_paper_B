# local/20261213-18 · Candidate exclusions · STOP before map freeze

Desk check on bb5dcae4f77737910220f6eeb1889c1a1280a5f9 under
R1-B-BUDGET-PILOT-COSTING. No assignment, reservation, start generation,
launch, retry or protected read. The unsigned P1 draft at
4a059f57bffdf77ded3c9a5e4521c7918f7570c2 (SHA-256
284eb1fedf3f10cbcc728f6e7c3704bdd73853e317aad9e3b1f4104a60b920ca)
requires complete coverage before freezing the roster (§ on seeds, lines 146–178).

## Independent metadata checks

At 10cd31084d729f8340d0a4b8cab2970a2d72a94f under
docs/r1/reports/budget_pilot_registry_20261214, SHA256SUMS hashes to
2335330d11be3d4b4afe47d54c00f317c5680cdf7bc751c1460f6b9b803479d4.
All four entries match, including registry_metadata.json
b850cb402e91bd219ebeb0ad2e5f95e02e421a84955235513d9c40d0de1e6eb6.
All nine source digests match the base blobs.

Convert closed intervals to half-open by adding one to the upper endpoint.
Combine reserved_blocks and paper_c_blocks (88 records, 83 distinct intervals).
Both Paper C registries' blocks are represented, including the E2 real
reservations. All numeric v1 paper_c_claims values fall within listed intervals.
All seven ranges specified numerically at P1 lines 173–175 are present.
For each candidate [l,h), count entries [a,b) with l < b and a < h.

| Purpose | Proposed inclusive range | Entries intersected | Runner compatibility |
|---|---|---:|---|
| Instance | 6901–6908 | 0 | 56 starts would repeat 48 numeric values counting occurrences after first use |
| Audit | 24001–24560 | 0 | Right count, outside the generator's range |
| Verification | 900000–917919 | 0 | Right count, outside the generator's range |

The three proposed ranges are mutually disjoint. This checks only the listed
inventory. The proposed instance reuse fails even with a complete inventory.

## Why the current runner cannot use this proposal

Read r1/c3/budget_pilot.py at 4bc8c502d1d7d961335cf8276e3c3abf98d64982
(SHA-256 2575c429ee8665679eb5a1de8348376ae373e8627d30603bc118de37c6c24373).

- Lines 99–142 require a complete registry, prior D26 draws and unique
  numeric seeds across the master and all starts. Distinct task names
  cannot resolve the duplicate integers. Compute's metadata is preliminary.
- Lines 89–91 and 154–173 draw ten audits per root in [100000000,200000000)
  and a base per root and cap in [300000000,400000000). Verification adds
  10j and 10j+1 for j from 1 to 80. The possible seed envelope is
  [300000010,400000801). Neither envelope intersects a listed interval.
  Going above the 32-bit domain would fail seed() at lines 45–46.
- The 56 × 2 × 80 × 3 potential proposer positions require deterministic
  enumeration and collision checks, including prior actual draws. A range
  check cannot prove these checks or replay. No master or draws chosen.

## Decision requested

Recommend 56 unique instance integers (6901–6956 also has zero intersections
in this snapshot), subject to start-generator validation and coordinator
assignment. Preserve the runner's draws and register exact resulting audit
and verification values after checking a complete prior inventory. Do not
reserve the entire envelopes. If compact blocks are required, commission a
reviewed generator revision before assigning them. Keep pilot allocations
distinct from prior exclusions or the runner will reject its own starts.

Compute should supply actual prior D26 draws, later Paper C and pending
reservations including a positive statement of coverage, and a reviewed
registry with the allocation distinguished from exclusions. Coordinator
should bind generator, master, start identities and registry conventions.
Then Local can check the complete map and hand it to Compute for independent
collision and device replay. Scheduler admission under lock, serialization,
isolation, costs, review and signature remain separate gates.
