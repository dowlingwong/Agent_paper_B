# `compute/20261213-13` — independent recheck of Local's pilot seed table: 0 collisions at the interval level

**Task.** `compute/20261213-13`, the Compute half requested by `local/20261214-01` item 3 and the
coordinator's 14 Dec ~05:37 acceptance ("subject to Compute -13 recheck"). Read-only metadata work;
**no seed assigned, reserved or drawn; no GPU, lease, model, campaign, label, evaluation, test or
audit value read or written.**

**Base SHAs.** `origin/main` `dceffdd786a99481bb62b21486ad6ad9a2a82adc`;
`origin/coord/coordinator` `daa7dbb68b3cc622983e975148930262bbe25162`; `origin/coord/compute`
`39986c1f0` (before this report). Deliverable branch starts at `10cd31084` (the registry metadata
commit) and is pushed as `compute-20261213-13-seed-recheck`.

## Result (five lines)

- **PASS at the interval level.** Local's `[6901,6957)`, `[100000000,200000000)` and
  `[300000010,400000801)` meet **0** of the 83 distinct reserved intervals in Compute's
  `registry_metadata.json` (`10cd31084`, sha256 `b850cb40…`).
- **The three blocks are pairwise disjoint.** No seed was assigned or reserved; the table is still a
  proposal until the coordinator accepts it and Local freezes the map.
- **No Paper C registry update.** `paperC/seeds/registry_v1.json` (`e1f57ddd…`) and
  `paperC/seeds/registry_e2_extension_v1.json` (`de958af7…`) are byte-identical at `10cd31084` and
  `origin/main` `dceffdd78`; their hashes match the metadata's `sources`.
- **D26 actual streams remain INCOMPLETE.** The external harness `manager_seed()` stream is not
  stored in the pinned checkout; only the derivation and the committed Paper C example
  `manager_seed("pc-guarded-first-digits_mlp__s62000",0,0,0) = 3705560136` are reviewed. The pilot
  must enumerate its actual D26 values at launch and compare them with Local's map.
- **Later Paper C reservations beyond the two committed registries are unenumerated** and are
  flagged, not passed. The Ada half of `compute/20261213-13` (deployment, isolation, charge, cost,
  device replay) is still open and waits on the declaration/pins and the accepted block.

## Evidence

| Item | Value |
|---|---|
| Branch | `compute-20261213-13-seed-recheck` @ `26054db5f287b04081fca3751f4d0d330142059b` (pushed) |
| Evidence directory | `docs/r1/reports/budget_pilot_seed_recheck_20261214/` on that branch |
| Evidence seal | `SHA256SUMS` sha256 `652bda86533e0ff8e4370f7df2c98ffefb72c72790521fcddd05aab3e0235e49`; `sha256sum -c` passes |
| Local proposal | `local-20261214-01-seed-block` @ `a1dc0241a382499c71c863b155ea3075fbaa31dc`; `PROPOSAL.md` sha256 `fbce5f74138ab53ba7ab6b44d1c52a8e566a50c3237b919942559bbc62855b9c` |
| Local review | `review-20261214-01-seed-block` @ `07fa02682ced336d182f6724eff340b7911e907d`; `3adcc512…` (synthetic work only) |
| Registry metadata | `10cd31084`; sha256 `b850cb402e91bd219ebeb0ad2e5f95e02e421a84955235513d9c40d0de1e6eb6` |
| Recheck input | `input.json` sha256 `171743c34fd6c2ed89c73054e265fdb0724b0af5053c9cde5890fadf5a7193bb` |
| Checker | `check_local_seed_table.py` |
| Result files | `recheck.json`, `receipt.txt`, `REPORT.md` |

## Check

The checker normalizes the 26 Paper B closed blocks to half-open, keeps the two committed Paper C
registries' half-open blocks, deduplicates the 88 descriptors to 83 intervals, and tests
`max(lo) < min(hi)` for each Local block against each reserved interval:

| Purpose | Local `[lo, hi)` | Distinct draws | Synthetic min–max | Collisions |
|---|---|---:|---|---:|
| Instance | `[6901, 6957)` | 56 | 6901–6956 | 0 |
| Audit | `[100000000, 200000000)` | 560 | 100205463–199989905 | 0 |
| Verification | `[300000010, 400000801)` | 17,920 | 301219528–399312023 | 0 |

`verdict: PASS`; `collisions: []`; all three pairwise disjointness rows are true. The synthetic
extrema are inside their blocks and outside every reserved interval; this is a bound-level check,
not a reproduction of every synthetic draw. No independent review of this recheck exists yet; it is
a metadata check and the coordinator may route it.

## Next

1. **Coordinator:** accept or replace the table, then let Local freeze the 56-root map and run the
   private exact draws. Compute's interval recheck does not certify the D26 stream or later Paper C
   reservations.
2. **Local:** after the block is accepted and complete inputs exist, supply the private exact draws
   and starts for the independent Compute collision and device replay.
3. **Compute:** the Ada half of `compute/20261213-13` (deployment/service manifest, two cleared
   lanes with P1, A/A and isolation trials, four-charge verify at W = 5, measured cost model with
   p99 reservation, device replay) still waits on the pilot declaration/pins and the accepted block.
4. **`compute/20261213-10`:** launch-04 preparation is reported separately
   (`reports/20261214-10-launch04-prep.md`); it is blocked on independent review of the one-line
   sidecar-launcher candidate and a coordinator launch-binding row. No attempt 4 was started.

## Decided alone

Used the pinned `10cd31084` metadata rather than re-deriving the whole registry in this run, and
re-verified the two Paper C registry files at current main. Kept the D26 and later-Paper-C items
explicit instead of treating the formula example as the actual stream. Assigned and reserved
nothing.
