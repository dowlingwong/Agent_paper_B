# Budget-pilot seed-registry metadata — Compute -13, part 1

**Task.** `compute/20261213-13` (budget-pilot readiness on Ada), part 1 only: the registry
metadata handoff Local asked for in `local/20261213-18-registry-handoff` (items 2–4). No GPU,
lease, model, proposer, campaign, launch, retry or protected read. No seed assigned or reserved.
Engineering and metadata only.

**Base.** `origin/main` `bb5dcae4f77737910220f6eeb1889c1a1280a5f9`; the receipt is generated
from that commit. The unsigned declaration is `paper_b_budget_pilot_20261213.md` at
`writer-20261213-21-budget-declaration-r3-p1` `4a059f57` (draft sha256
`284eb1fedf3f10cbcc728f6e7c3704bdd73853e317aad9e3b1f4104a60b920ca`). The design is
`PAPER_B_BUDGET_SCALING_20261213.md` v1.1 at `24dea8d2`.

**Result in five lines.**

- **Registry metadata PASS, candidate block unresolved.** The pinned reserved set is enumerated
  from D.3 revision 7 §§4.1–4.2, `r1/c3/d3_analysis.py` `RESERVED_SEED_NAMESPACES`, the D.3c
  namespace law and both committed Paper C registries. All source paths, revisions and SHA-256
  are in `registry_metadata.json` and `receipt.txt`.
- **No collision for the candidate.** A proposed pilot block (`instance 6901–6908`,
  `audit 24001–24560`, `verify 900000–917919`) meets **0** reserved intervals. It is a proposal
  only: the coordinator must accept or replace it before Local freezes the 56-root map.
- **The natural generator extension is blocked.** Extending `e1b_collect._instance_seed` to
  `k = 18..25` (seeds 280–356) collides with `paperC/seeds/registry_v1.json` `e1b_instances`,
  which reserves the whole formula range `[100, 997)`. A fresh numeric block is therefore
  required; the declaration's "sampled under the D.3 start generator" cannot be read as the raw
  `_instance_seed` formula.
- **D26 actual streams are not stored.** `manager_seed(...)` lives in the external
  `autoresearch` harness. Paper C's fork manifest shows the actual proposer seeds are 32-bit
  integers (up to ≈4.1e9). The pilot's D26 values must be enumerated at launch and checked
  against Local's map; a low verify block can collide with a 32-bit value by chance.
- **Paper C coverage is the two committed registries.** Later Paper C reservations beyond
  `registry_v1.json` and `registry_e2_extension_v1.json` are not enumerated; this is flagged, not
  silently passed.

## What is covered

| Source | sha256 | Role |
|---|---|---|
| `docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md` | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` | signed D.3 rev 7; seeds §§4.1–4.2 |
| `r1/c3/d3_analysis.py` | `e10118d32203b77e35399c72ddd63f442dd3fb137b2f6f72830ffd69576c42bb` | `RESERVED_SEED_NAMESPACES`, `check_namespaces` |
| `r1/c3/p3_split.py` | `fd3e436af4729b3588bb3ae4a9b249f74b7eec734293cf2f7b578241b0be2207` | T0 instance-seed formula |
| `r1/c3/d3c_namespaces.py` | `72dbf25d3fbcd7e6225c6149a8209dec70b176977dd2b8a141e0fc5dae6dc165` | D.3c namespace law |
| `docs/r1/authorizations/D3C_PREDECLARATION_DRAFT_20261212.md` | `2e2a5471633a03ffcd81feed94213a572c6f89daafef9bfc5b6320e989d25125` | D.3c roster and blocks |
| `docs/r1/authorizations/hpo_ref_20261210.md` | `b2c4fa1fa5116ff498c2dbcc48f66ff1aa5767ab8f3ac6ea04b1a62ecc9de96e` | HPO-REF reuses D.3 blocks |
| `paperC/seeds/registry_v1.json` | `e1f57ddd7d4c627fcbf9e5548b169efd4f890e8708a56c75b5461b5179fdc733` | Paper C registry v1 |
| `paperC/seeds/registry_e2_extension_v1.json` | `de958af79eb73647f795305bcfe5a309ef55116fafc1d6f2cb25eeb7a2cdc68f` | Paper C E2 extension |
| `paperC/seeds/digits_e2_fork_manifest_20261205.json` | `055a64c8f5498fb1298d0ef11809aa9fc947cf3a876754a43648623b455e2d5d` | Paper C actual proposer seeds (32-bit) |

Reserved set: 88 descriptors, 83 distinct intervals after deduplication (the two Paper C
registries describe some Paper B ranges a second time). The 39 containment pairs are broad
declared ranges with their sub-blocks (for example Track S); there are **0** partial internal
overlaps. The full interval list is `registry_metadata.json`.

## Proposed pilot block

| Block | Interval | Size | Derivation |
|---|---|---:|---|
| instance | `6901–6908` | 8 seeds × 7 tasks = 56 roots | eight fresh numeric seeds, reused across tasks as the instance id includes the node |
| audit | `24001–24560` | 560 | 56 roots × 10 fresh audit seeds |
| verify | `900000–917919` | 17,920 | 56 roots × 2 caps × 80 budget indices × 2 pairs |

Why 6901: it is outside the D.3 blocks (`6201–6218`, `6301–6329`, `6501–6679`, `6701–6880`),
outside B.2 (`7001–7010`) and outside the Paper C `e1b_instances [100,997)` formula range. The
audit block `24001–24560` is clear of `20010–20801` and Track S (`30000+`). The verify block
`900000–917919` is clear of Track S audits (`100000–799999`) and the Track S oracle blocks
(`1000000–3000000`).

**This block is not yet a registry.** It is a candidate that Local's frozen map must be built
against after the coordinator accepts it. If the coordinator prefers a different block, only the
three intervals change; the collision checker reruns in seconds.

## Open items that block signature

1. **Coordinator assignment of the pilot block.** Needed before Local freezes
   `roster_order_seed_map_sha256`.
2. **Actual D26 streams.** Not in the registry; enumerate the pilot's manager seeds from the
   harness at launch and compare them with Local's map. The 32-bit range makes a low verify block
   a small but non-zero numeric collision risk; a block above `2^32` removes it.
3. **Paper C subsequent reservations.** Only the two committed registries are covered.
4. **Everything else on `compute/20261213-13`:** Ada deployment and service manifest, two cleared
   lanes and P1 reservation, A/A and cancel-isolation trials, the four-charge W=5 test, the
   measured cost model with p99 per root, and device replay against Local's final map. Those need
   the accepted block and the Ada host; none was touched here.

## Decided alone

Read-only metadata work; proposed the candidate block and left the assignment to the coordinator;
kept the D.3c, HPO-REF and Paper C reservations as separate namespaces rather than renumbering
them; did not import the harness or open any D.3/Paper C campaign output.

## Reproduction

```
python3 docs/r1/reports/budget_pilot_registry_20261214/check_pilot_namespaces.py
```

The script reads only the nine pinned sources (through `git show` at `bb5dcae4f` for the two
Paper C registries) and writes `registry_metadata.json` and `receipt.txt` beside itself. It opens
no campaign, label, evaluation or audit file.
