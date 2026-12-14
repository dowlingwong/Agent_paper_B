# `compute/20261213-13` — independent interval recheck of Local's pilot seed table

**Result: PASS at the interval level; 0 collisions with the 83 distinct reserved intervals;
the three blocks are mutually disjoint; the two pinned Paper C registries are unchanged between
`10cd31084` and `origin/main` `dceffdd78`. D26 actual streams and later Paper C reservations remain
INCOMPLETE; no seed was assigned, reserved or drawn.**

This is the Compute recheck requested by `local/20261214-01` item 3 and the coordinator's 14 Dec
~05:37 acceptance ("subject to Compute -13 recheck"). Read-only: no GPU, lease, model, campaign,
label, evaluation, test or audit value was read or written.

## Inputs

| Item | Value |
|---|---|
| Local branch / commit | `local-20261214-01-seed-block` @ `a1dc0241a382499c71c863b155ea3075fbaa31dc` |
| Local proposal | `docs/r1/reports/budget_pilot_seed_block_20261214/PROPOSAL.md`, sha256 `fbce5f74138ab53ba7ab6b44d1c52a8e566a50c3237b919942559bbc62855b9c` |
| Local review | `review-20261214-01-seed-block` @ `07fa02682ced336d182f6724eff340b7911e907d`; review sha256 `3adcc51203bcba37723165d52b3393a9027bbed8e4e89d5fcc37aec1622459f1` (synthetic work only) |
| Compute registry metadata | `10cd31084`, `registry_metadata.json` sha256 `b850cb402e91bd219ebeb0ad2e5f95e02e421a84955235513d9c40d0de1e6eb6` |
| Recheck input | `input.json` sha256 `171743c34fd6c2ed89c73054e265fdb0724b0af5053c9cde5890fadf5a7193bb` |
| Checker | `check_local_seed_table.py` |

## Result

| Purpose | Local bounds `[lo, hi)` | Distinct draws if valid | Synthetic min–max | Collisions with 83 |
|---|---|---:|---|---:|
| Instance | `[6901, 6957)` | 56 | 6901–6956 | **0** |
| Audit | `[100000000, 200000000)` | 560 | 100205463–199989905 | **0** |
| Verification | `[300000010, 400000801)` | 17,920 | 301219528–399312023 | **0** |

The checker normalizes the 26 Paper B closed blocks to half-open, keeps the two committed Paper C
registries' half-open blocks, deduplicates the 88 descriptors to 83 intervals, and tests
`max(lo) < min(hi)` for each Local block against each reserved interval. Result:
`collisions: []`, `verdict: PASS`. The three Local blocks are pairwise disjoint. Both synthetic
extrema fall inside their declared block and outside every reserved interval; this is a bound-level
check, not a reproduction of every synthetic draw.

`paperC/seeds/registry_v1.json` (`e1f57ddd…`) and `paperC/seeds/registry_e2_extension_v1.json`
(`de958af7…`) are byte-identical at `10cd31084` and `origin/main` `dceffdd78`; their hashes match
the `sources` entries in the registry metadata. No later Paper C registry file is present in the
pinned coverage.

## Open items

1. **Actual prior D26 draws are not stored in the pinned checkout.** The only reviewed D26 evidence
   is the derivation (`manager_seed(campaign_id, budget_index, repetition, revision_attempt)` =
   first 4 bytes of SHA-256, big-endian) and the committed Paper C check
   `manager_seed("pc-guarded-first-digits_mlp__s62000",0,0,0) = 3705560136`. The pilot must
   enumerate its actual D26 values at launch (the harness is external) and compare them with
   Local's map; Local's proposal also says the final private exact-draw check follows complete
   inputs and approval. This recheck cannot certify that gap.
2. **Later Paper C reservations beyond the two committed registries are unenumerated.** They are
   flagged, not passed.
3. **No reservation.** The table is not reserved, assigned or written to a registry by this work;
   the coordinator's acceptance and the declaration are separate.
4. **Ada half of `compute/20261213-13` is still open:** deployment/service manifest, two cleared
   lanes with P1, A/A and isolation trials, the four-charge verify test, the measured cost model and
   device replay. It waits on the pilot declaration/pins and the accepted block.

## Files and hashes

| File | sha256 |
|---|---|
| `check_local_seed_table.py` | (in `SHA256SUMS`) |
| `input.json` | `171743c34fd6c2ed89c73054e265fdb0724b0af5053c9cde5890fadf5a7193bb` |
| `registry_metadata.json` | `b850cb402e91bd219ebeb0ad2e5f95e02e421a84955235513d9c40d0de1e6eb6` |
| `recheck.json` | (in `SHA256SUMS`) |
| `receipt.txt` | (in `SHA256SUMS`) |
| `REPORT.md` | (in `SHA256SUMS`) |

`SHA256SUMS` seals the subset; `sha256sum -c` verifies it.

## Decided alone

Used the pinned `10cd31084` metadata rather than re-deriving the registry in this run, because the
request is a recheck of the same table against the reviewed metadata; re-verified that the two
Paper C registry files are unchanged at current main. Kept the D26 and later-Paper-C items explicit
rather than treating a formula example as the actual stream. Assigned and reserved nothing.
