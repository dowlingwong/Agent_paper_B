# compute/20261213-15 — sweep-1 table hash confirmation (read-only)

**Task.** `compute/20261213-15` — confirm the sealed sweep-1 table hash for the gate template.
**Base.** `origin/main` `80431e48fb3c7f3ca1d0a53fb9074a7b7a2a9026`.
**Delivery.** Branch `compute-20261213-15-sweep1-table-hash` @ `4cda5ee4a6cdd757fea977becd366bf9404a7ec4`.
**Host.** deepthought, 2026-12-13T12:09:44Z and 12:09:50Z (UTC), user `dwong`, read-only.
**Result.** CONFIRMED: the sweep-1 test receipt's `inputs.proposals_sha256` is the **sealed** table
`b713c42338c42cea6991ee8ac8e598183fc79c22aeef6a2e8539c7f971dd57c4`. The arms-v3 rebuild table is a
different file (`d0048567…`) and is **not** the table the receipt binds. A gate template that stages the
arms-v3 table for sweep-1 is refused before any partition is opened.

## Sweep-1 candidates

| Location | `proposals.jsonl` sha256 | `configs.json` | `build.json` | Note |
|---|---|---|---|---|
| `/ceph/srv/dwong/paperb/b2-ab79b4ce-20261119T002306Z/table` (sealed) | `b713c42338c42cea6991ee8ac8e598183fc79c22aeef6a2e8539c7f971dd57c4` | `b585b72758668a17c65b842c204e3c08253ee6c7af92c34c9a8bc8b4a53882df` | `c14a68aec5ce8e408923930b63ba057503f14bd82b6e1f077879c3deb03a48ee` | matches the receipt |
| `/work/dwong/htcondor_prep_20261114/w2_3_rebuild_20261115/tables/c3_features_v3_20261115T232007Z` (arms v3) | `d0048567a4bedb8618bc174b0103ba07e71194de853c883d16699dab9afcd1d5` | `b585b72758668a17c65b842c204e3c08253ee6c7af92c34c9a8bc8b4a53882df` | `7f56619c2cc5ef2145ace44350baac3bc7906433e279a284e9627a2452e1b643` | not the receipt's table |

The sealed table's `build.json` (`c14a68ae…`) and `configs.json` (`b585b727…`) also equal the values
recorded in `RECEIPT_sweep1_test.json` (`integrity.completion.build_sha256`,
`integrity.completion.configs_sha256`). The arms-v3 table shares `configs.json` but not `proposals.jsonl`
or `build.json`, so the difference is the proposal table itself, not a staging accident.

## Table path bound by each of the three committed test receipts

The receipts record hashes, not paths. The paths below are the ones the execution plan binds for each
source (`docs/r1/proposals/C3_GATE_C1_READ_EXECUTION_PLAN_20261212.md` §3.2), and each was hashed on
deepthought here.

| Source | Tier | Table path | `proposals.jsonl` (receipt pin) | `build.json` | `configs.json` |
|---|---|---|---|---|---|
| `sweep1` | T0 | `/ceph/srv/dwong/paperb/b2-ab79b4ce-20261119T002306Z/table` | `b713c42338c42cea6991ee8ac8e598183fc79c22aeef6a2e8539c7f971dd57c4` | `c14a68ae…` | `b585b727…` |
| `sweep2` | T0 | `/work/dwong/s2_audit_20261122/table` | `379b17ca0783571f87724fc1687d02dfb4084d7ebcec69ab296e855de02197d9` | `bbb2a95c…` | `de6d63b5…` |
| `g5` | T1 | `/ceph/dwong/paperb_t1_release_20261206/table` | `e00dcaaa8590fad716cee165f1cd579dd9efb7f33219e253e705794f4f334e88` | `9ca92436…` | absent (not bound by this receipt) |

All three receipts are at `head` `70ba7fcee49eb864c6e2a22463c60bade2f50821`; `sweep1` and `sweep2`
bind split v1 `b5967dd7…`, `g5` binds split v2 `4dd46796…`.

## Evidence

`reports/20261213-15-sweep1-table-hash/evidence/deepthought-hashes.txt`
sha256 `bbb5cfe841bbce879663a35c4caecad54c324e3c74a184685e0532710d1ddc0d`
(`SHA256SUMS` beside it). The file contains only names, sizes and hashes.

## What this does not do

No label, evaluation or partition file was opened; no `release`, `stage_inputs`, gate or C1 step ran; no
file was written on the host. The only reads were `ls`, `stat` and `sha256sum` on proposal/config/build
table files.

## Decided alone

Hashed both sweep-1 candidate tables plus the sweep-2 and g5 table paths so that the path/hash ambiguity
is closed for the gate template in one read-only pass, rather than only the two sweep-1 candidates the
card names.

## Next

`local/20261213-16` corrects the plan template to the sealed sweep-1 table
`/ceph/srv/dwong/paperb/b2-ab79b4ce-20261119T002306Z/table` (`b713c423…`), with a path-to-pin test; the
gate rerun follows that fix's tier-E acceptance and its execution card. Reported `for: local`.
