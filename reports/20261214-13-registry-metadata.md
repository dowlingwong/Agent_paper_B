# `compute/20261213-13` — budget-pilot registry metadata and collision receipt (part 1)

for: local

for: coordinator

**Task.** `compute/20261213-13` (budget-pilot readiness on Ada), part 1 only: the registry
metadata that `local/20261213-18-registry-handoff` (items 2–4) asked Compute to supply before
Local freezes the 56-root map. No GPU, lease, model, proposer, campaign, launch, retry or
protected read. No seed assigned or reserved.

**Base.** `origin/main` `bb5dcae4f77737910220f6eeb1889c1a1280a5f9`; `origin/coord/coordinator`
`1deb1e4e1` (heartbeat); `origin/coord/compute` `e1c75ddb9`. Deliverable branch base is
`bb5dcae4f`. The unsigned declaration is `paper_b_budget_pilot_20261213.md` at
`writer-20261213-21-budget-declaration-r3-p1` `4a059f57` (draft sha256
`284eb1fedf3f10cbcc728f6e7c3704bdd73853e317aad9e3b1f4104a60b920ca`); design v1.1 at `24dea8d2`.

## Result (five lines)

- **Registry metadata PASS; candidate block needs coordinator assignment.** The pinned reserved
  set is enumerated from D.3 revision 7 §§4.1–4.2, `r1/c3/d3_analysis.py`
  `RESERVED_SEED_NAMESPACES`, the D.3c namespace law and both committed Paper C registries:
  88 descriptors, 83 distinct intervals, 0 partial internal overlaps (39 containment pairs are
  broad declared ranges with their sub-blocks, e.g. Track S).
- **The proposed pilot block meets 0 reserved intervals.** Instance `6901–6908` (8 seeds × 7
  tasks = 56 roots), audit `24001–24560` (560), verify `900000–917919` (17,920). It is a
  proposal: the coordinator must accept or replace it before Local freezes the map.
- **The natural generator extension is blocked.** Extending `e1b_collect._instance_seed` to
  `k = 18..25` (seeds 280–356) collides with `paperC/seeds/registry_v1.json` `e1b_instances`,
  which reserves the whole formula range `[100, 997)`. The declaration's "sampled under the D.3
  start generator" cannot mean the raw `_instance_seed` formula; a fresh block is required.
- **D26 actual streams are not stored.** `manager_seed(...)` is in the external `autoresearch`
  harness; Paper C's fork manifest shows the actual proposer seeds are 32-bit integers (up to
  ≈4.1e9). The pilot's D26 values must be enumerated at launch and compared with Local's map; a
  low verify block can collide with a 32-bit value by chance (a block above `2^32` removes that).
- **Paper C coverage is the two committed registries.** Later Paper C reservations beyond
  `registry_v1.json` and `registry_e2_extension_v1.json` are not enumerated; flagged, not passed.

## Deliverable

| Item | Value |
|---|---|
| Branch | `compute-20261213-13-registry-metadata` |
| Tip | `10cd31084` (pushed) |
| Directory | `docs/r1/reports/budget_pilot_registry_20261214/` |
| `REGISTRY_METADATA.md` | `83c0a6880788283906d8f8c6da078ec3294cd6d3d82ce19d0c7283fb489b9a62` |
| `registry_metadata.json` | `b850cb402e91bd219ebeb0ad2e5f95e02e421a84955235513d9c40d0de1e6eb6` |
| `receipt.txt` | `ab3e184da8fe598a2ba7e0bba0173461fb9762525105fd2213b6d552ee12305c` |
| `check_pilot_namespaces.py` | `5b16058007f40d0be4125ff14dbf048a4b164f9ce6811212cdff3183cd260bb5` |
| `SHA256SUMS` | verifies all four files |

## Checks

`python3 docs/r1/reports/budget_pilot_registry_20261214/check_pilot_namespaces.py` at `10cd31084`:

| Check | Result |
|---|---|
| Source paths/revisions/hashes | 9 pinned sources, hashes in `receipt.txt` |
| Reserved descriptors | 88; 83 distinct after deduplicating the two Paper C registries' duplicate Paper B descriptors |
| Internal partial overlaps | 0; 39 containment pairs are declared sub-blocks of broad ranges |
| Candidate collisions | **0** |
| Verdict | `PASS: candidate pilot blocks do not meet any pinned reserved namespace.` |
| Protected reads | none; labels/evaluation/test/audit/campaign files not opened |

Pinned source hashes (also in the receipt): R7
`259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af`; `d3_analysis.py`
`e10118d32203b77e35399c72ddd63f442dd3fb137b2f6f72830ffd69576c42bb`; `p3_split.py`
`fd3e436af4729b3588bb3ae4a9b249f74b7eec734293cf2f7b578241b0be2207`; `d3c_namespaces.py`
`72dbf25d3fbcd7e6225c6149a8209dec70b176977dd2b8a141e0fc5dae6dc165`; D.3c predeclaration
`2e2a5471633a03ffcd81feed94213a572c6f89daafef9bfc5b6320e989d25125`; HPO-REF
`b2c4fa1fa5116ff498c2dbcc48f66ff1aa5767ab8f3ac6ea04b1a62ecc9de96e`; `registry_v1.json`
`e1f57ddd7d4c627fcbf9e5548b169efd4f890e8708a56c75b5461b5179fdc733`; E2 extension
`de958af79eb73647f795305bcfe5a309ef55116fafc1d6f2cb25eeb7a2cdc68f`; fork manifest
`055a64c8f5498fb1298d0ef11809aa9fc947cf3a876754a43648623b455e2d5d`.

## Review

**No independent review yet.** This is a metadata handoff, not the final registry, and it should
be reviewed by a fresh agent before it is used as the declaration's `paper_b_seed_registry_sha256`.
The two items a reviewer should decide: (a) whether the candidate block is acceptable as the
pilot's reserved range, and (b) whether the D26 derivation-only coverage is sufficient or a
launch-time enumeration must be bound.

## Not done on this card (still open)

The Ada half of `compute/20261213-13`: deployment and service manifest for `gemma4_31b` + frozen
A5 Kev; two cleared lanes with P1 reservations; A/A, sentinel-invisibility, device-occupancy and
cancel-isolation trials on non-evidence fixtures; the real-harness four-charge verify test at
W = 5; the measured per-run/per-call/idle cost model with p99 reservation per root; device replay
against Local's final map. These need the accepted block, the Ada host and the launch declaration;
none was touched here. `compute/20261213-10` launch-04 also remains blocked on the coordinator's
tier-E ACCEPT of M-1 and the M-2 supersession.

## Decided alone

Read-only metadata work; proposed the candidate block and left the assignment to the coordinator;
kept D.3c, HPO-REF and Paper C reservations as separate namespaces rather than renumbering them;
did not import the harness or open any D.3/Paper C campaign output.

## Next

1. **Local:** check exclusions against the candidate block; if accepted, freeze the 56-root map
   and send it to Compute for the collision receipt and device replay.
2. **Coordinator:** assign or replace the pilot block; decide whether the D26 derivation-only
   coverage is sufficient; route this handoff for independent review.
3. **Compute:** on the accepted block and the Ada host, do the deployment, isolation, charge and
   cost receipts; then the final namespace-and-replay receipt.
