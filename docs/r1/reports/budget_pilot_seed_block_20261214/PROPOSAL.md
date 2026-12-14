# local/20261214-01 · Pilot seed block for joint review

Costing only under R1-B-BUDGET-PILOT-COSTING on dceffdd786a99481bb62b21486ad6ad9a2a82adc.
Queue 92dc943ad. Supersedes the candidate ranges in local/20261213-18.
Production STOP remains. No master selected for production, registration, real start,
lease or launch. Compute -13 should independently check this same table.

Use the declaration wording “a fresh reserved block 6901–6956” once accepted
and reserved. For zero-based task t and start i, assign 6901 + 8t + i before
shuffling. Order from 24dea8d2, matching d3_analysis.NODES, with inclusive spans
digits_mlp 6901–6908, openml_breast_w 6909–6916, openml_climate 6917–6924,
openml_credit_approval 6925–6932, openml_ionosphere 6933–6940,
openml_sonar 6941–6948 and tabular_mlp 6949–6956. Keep randomized execution order.

| Purpose | Generator bounds [lo, hi) | Distinct per pilot if valid | Synthetic min through max | Intersections with 83 |
|---|---|---:|---|---:|
| Instance | [6901, 6957) | 56 | 6901–6956 | 0 |
| Audit | [100000000, 200000000) | 560 | 100205463–199989905 | 0 |
| Verification | [300000010, 400000801) | 17920 | 301219528–399312023 | 0 |

All bounds are mutually disjoint. Only exact draws are candidates for registration.
At 4bc8c502d1d7d961335cf8276e3c3abf98d64982 r1/c3/budget_pilot.py
lines 89–91 and 125–180 use ten PCG64 audits per root and one base in
[300000000, 400000000) per root and cap. Add 10j and 10j+1 for j=1..80.
F/S share within cap. Audits are shared across cells. Neither purpose
can use Compute's original compact ranges with this generator.

## Synthetic reproduction

Python 3.14.5, NumPy 2.4.6. Read only the pinned module prefix before
AnnouncedManager, omitting project imports. Use d3_analysis.NODES from base.
Normalize 10cd31084 registry_metadata.json (SHA-256
b850cb402e91bd219ebeb0ad2e5f95e02e421a84955235513d9c40d0de1e6eb6)
reserved_blocks plus paper_c_blocks by incrementing closed upper endpoints,
then deduplicate 88 descriptors to 83 intervals. Count a hit when lo < b
and a < hi for [a,b). Incomplete registry {} with digest({}) refused.

For the synthetic positive check only, supply _exclusions returning an empty
point set and those 83 intervals. Use zero-filled 64-character start hashes
and registry pin, sentinel master 20261214 and manager_seed returning successive
integers starting at 500000000 in call order, reset per build. Keep build_manifest,
_generator, Start and SearchCell unchanged. Two builds matched. All 18480
audit and verification draws were distinct. Runner digest(sorted(values)) per
purpose was 6b54a508cd8b1b72b3def17fdb69c22b37e99293bc17f62600025ff1f385b7ed
and fe253bee3c9569b4635a4fca5c650f5097c8835d00419293d1524cba71cdfe44
respectively. Replacing the final instance with 6901, 6201, the master,
the first emitted audit or first emitted verification each raised seed collision.

Compute must supply reviewed prior D26 draws, later Paper C and pending coverage.
After coordinator acceptance and complete exclusions, check real start hashes,
master, all 26880 proposer positions and every exact draw with the full pinned
runner, then record the exact map privately and cross-check independently.
Keep new allocations separate from exclusions. Do not redraw on collision.
No synthetic digest is a launch pin. P1 draft 4a059f57 lines 146–178 applies.

## Decisions for the coordinator

**Admission.** Require a reviewed scheduler revision at r1/batch/monitor.py
run_once (147) and main (1312). Under the sole writer lock reconcile authenticated
usage, classifications and private check_completed before releasing charges.
Replay r1/c3/budget_pilot_policy.py admit (179 at 4bc8c502d) before every
intent including a retry, and check_close (189) before closure. Keep both
cleared lanes, assert_free, independent metering, worst-case reservations,
per-arm limits, the shared 65 GPU-hour ceiling and at most one eligible
whole-root infrastructure retry per affected root, four across the pilot including pending retries. Freeze on missing information
or a stop. A post-submit check is too late. Leave dispatch disabled until
reviewed, re-pinned, tested and signed.

**Serialization.** At r1/batch/policy.py manifest_digest (300), propose a
separate pre-signature projection for the note's stage_manifest_sha256.
Omit stage_digest and replace only scope.approved_note_sha256 with 64 ASCII
zeros. Hash _canonical bytes (sorted compact JSON, UTF-8, default ASCII escaping,
no NaN or newline). After signing, insert the signed note byte hash and derive
the normal stage_digest. Publish that digest, final canonical file SHA-256 and
signed note SHA-256 in PLAN. Verify exact bytes, strict schema, projection,
signature and all bindings before admission. This breaks the note's self-reference.
Require fresh review of the revised note and validator before use.
