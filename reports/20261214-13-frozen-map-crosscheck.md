# `compute/20261213-13` — budget-pilot frozen-map read-only cross-check (part: Local `local/20261214-01`)

**Task.** `compute/20261213-13` (budget-pilot readiness on Ada), read-only cross-check requested by
`local/20261214-01` (`local-20261214-01-nonce` `fb521887e`; coordinator STATE 07:07/12:44 and card
`20261213-10` route ruling "Other ready Compute work (pilot -13 Ada half, frozen-map cross-check) may
proceed meanwhile").
**Result: PASS — the frozen private bytes are internally consistent and reproduce the recorded
first-disjoint allocation, with zero collisions against the pinned 10cd31084 exclusions. No private
value was printed, logged, committed or sent off the Mac; no registration, resampling, lease, model,
GPU, campaign or launch.**

## What was checked (read-only, on the Mac)

- Frozen file SHA-256 and canonical JSON SHA-256 both equal the accepted freezes pin
  `45f42ce453f314f4996c256f5f0e2f8a3a79e4009ef1e669899cdcf453feafde`; schema
  `paper_b_budget_pilot/v1`, recorded NumPy `2.4.4`, 7 tasks in the pinned order, 8 roots per task.
- Adjacent `assignment.json` binds `map_sha256 = 45f42ce4…` and `master_sha256 = sha256(str(master))`;
  its 112 positional rows match the frozen order and every `(root key, cap, slot, nonce)` exactly, with
  one consistent root index per root across both caps.
- Every root/cap structure was checked: 56 distinct roots/instance seeds (range 6901–6956), 10 distinct
  audit seeds per root in [100000000, 200000000), 2 cap slots per root, nonce in 0–255, verify bases in
  [300000000, 400000000), 80×2 verify pairs equal `verify_base + 10*j + {0,1}`, 80×3 manager draws equal
  the D26 SHA-256 formula from each recorded stream, and `stream = sha256(canonical([schema, master,
  root_key, slot, nonce]))`.
- All 45,417 integers (1 master + 56 instances + 560 audits + 17,920 verify + 26,880 proposer draws)
  are distinct. They are disjoint from the 83 distinct pinned exclusion intervals derived from the
  metadata file (88 descriptors: 26 closed reserved blocks + 62 half-open Paper C blocks), whose
  raw SHA-256 `b850cb402e91bd219ebeb0ad2e5f95e02e421a84955235513d9c40d0de1e6eb6` equals the pinned
  `10cd31084` `registry_metadata.json`.
- Allocation replay from the frozen master verified the first-disjoint rule without searching for new
  nonces: for every root and both caps in frozen order, every smaller nonce was unavailable and the
  recorded nonce was the first available 240-draw stream, with all prior allocations and pinned
  exclusions reserved.
- The local NumPy 2.4.6 check reproduced all 56 audit streams, the per-task root order and every
  verify-base draw; the frozen file records NumPy 2.4.4. This confirms version-stable deterministic
  reproduction of the recorded assignment on the desk.

## Limits and next

- The frozen metadata marks actual prior D26 manager streams, later Paper C reservations and pending
  reservations as incomplete/not stored. At launch Compute must still check this same frozen map
  against actual prior D26 values, current Paper C reservations and pending coverage; any collision or
  gap is a STOP and no nonce is reselected.
- This is the independent Compute cross-check of Local's frozen bytes; no code or source file was
  changed and no separate worker review branch is required for a read-only computation. The read-only
  check script contains no private values and is kept outside Git.
- Next: `compute/20261213-10` route-1 code delivery/tier-E; the Ada service half of `-13` remains
  blocked on the unsigned declaration (`run_id`, `stage_manifest`, Local's accepted runner on main).
