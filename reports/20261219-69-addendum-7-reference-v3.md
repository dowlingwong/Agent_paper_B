# compute/20261219-69 addendum 7 — reference v3 for the C reproduction stage (tier 1, Mac CPU)

- **Task ID / base.** `compute/20261219-69` addendum 7 (P1, tier 1, Mac CPU only, reference
  outputs), card on fetched `origin/coord/coordinator`
  `fbac1cb748d7d727a146e8a4db4faeb1687b584c`; `origin/main`
  `d4f06c705067cbaa4ac9065ef2af6444ad79fc75`; `origin/coord/compute`
  `544ac529f8ea11e53de41ac683832469dc376901`. **Pause/holder checked first:** local `PAUSED`
  absent; holder `76a2b79d-65d0-4c04-a0d3-d6927049c233` pane `%40` live; queue RUNNING.
  **-63 untouched and first**; no protected or Local read; no B GPU/CPU, remote job, new data
  or canonical edit.

## Result (five lines)

- **Reference v3 DONE; no v2 value changed.** `reference_outputs_v3.json` (787,140 bytes,
  schema `paperc_repro_v1`) sha256
  **`f63dbb305a3e1ce9006678ea4ccc5e21f9c808d5b334217f98361b41797148cd`**; script
  `make_reference_v3.py` sha256
  **`d7fbf5c582f48da0def82e9847234da5662b747396c93a1c5faa325ace96fe4d`**; verification
  `v3_verification.json` sha256
  **`80ff4b8cdfaed19191af07460255302719749e710ca8d008de3f0b09382904fb`**; run log
  `run_log.txt` sha256 `0c4592f3…`; published with `CPU_ACCOUNTING.md` and `SHA256SUMS`
  (`2f65d2acd045df5c22b133e8a4986a76f78f52b1d616681bc84c2020620d1ca5`; 8/8 entries verify) in
  `reports/20261219-69-addendum-7-reference-v3/`.
- **Per-seed cancellation counts added and checked.** For every level (`none`, `weak`,
  `current`, `strong`, `disclosure`), group (`all`, `single`, `opposing`, `null`) and seed
  0–31, `levels/<L>/fitted_per_seed/by_group/<g>/counts` now has `c_zero_cells` and
  `c_zero_switch` integer lists (ordered seeds 0–31; means also added under
  `.../means/counts`). Their 32-seed means equal v2's
  `rules/fitted/groups/<g>/cancellations/{raw_count,switch_count}` for **all 20 level×group
  pairs** (recorded in `checks.reference_v3.per_seed_cancellation_checks`): at every level
  `all` = `85000/1` / `169159/16`, `single` = `8500/1` / `834/1`, `opposing` = `68000/1` /
  `34869/4`, `null` = `8500/1` / `16339/16` (example current/all per-seed switches sum
  338,318 over 32 seeds, mean `169159/16`).
- **Inputs verified fail-closed and recorded.** At start the script checks SHA-256 of all **14**
  inputs under `pins/` against `pins_sha256.txt` (sha256
  `6c2a7de2c591e0db57cfc5a6df38baaa0729547446618a1fc649d3a1e6e477db`) and STOPs on any
  mismatch. All 14 matched; the verified list (path, sha256, bytes) is in
  `inputs_verified` in the output, including `PREDICTION.md`
  `9a2441feab8bf0f0ea7fc1a875e05f247389961a71d50e7ff102f62046fec6a3` and
  `predictions.jsonl` `24b73344d68c97b08d9dd9f7bd76b91382318943b4b59f98552f35c474468169`.
- **Exact variance added for every level and group.** `sd_squared_exact` is the exact rational
  sample variance (divisor 31) of the 32 ordered per-seed fitted `G`; it is present at
  `levels/<L>/derived_intervals/<g>/sd_squared_exact`,
  `levels/<L>/fitted_per_seed/derived_intervals_by_group/<g>/sd_squared_exact`,
  `levels/<L>/fitted_per_seed/by_group/<g>/derived_interval_G/sd_squared_exact` and
  `levels/<L>/fitted_per_seed/by_group/<g>/sd_squared_exact` (20 unique values). Its square
  root rounded to 12 significant digits equals v2's `sd` for all 20 (e.g. current/all
  `960167360176897820895385966783/2518706515749232275177812021754149732352`).
- **No v2 value changed.** Recursive comparison over all v2 leaves: **7,251 v2 leaf values
  preserved, 0 changed** (7,107 under `levels`); only the top-level identity metadata
  (`task`, `reference_version`, `note`, `supersedes`, `completion`) was updated and the new
  fields/checks/sources/field mappings added (`checks.reference_v3.v2_measured_values_changed
  = 0`). Observable rule and all v1/v2 measured fields are byte-for-value unchanged.

## CPU accounting (Mac CPU, Python 3.14.5, exact `fractions.Fraction`)

Full table in `CPU_ACCOUNTING.md`:

- **v3 accepted run:** `python3 -B make_reference_v3.py`, **2.1384 CPU-s process** (2.6589 s
  wall); one v3 run, no failed or development v3 invocation. **v3 cap 10 CPU-min cumulative =
  600 CPU-s; used 2.1384 CPU-s (0.03564 CPU-min), remaining 597.8616 CPU-s.**
- **v2 accepted run:** 192.4239 CPU-s process (195.8388 s wall), separate.
- **Earlier separate runs:** `-67` addendum 1 (`check_67_add1.py`) **52.09 CPU-s**;
  `-69` addendum 3 (`design_69_add3.py`) **146.97 CPU-s** (wall 150.20 s).
- **v2 development/failed invocations (five):** script-development failures before accepted
  output (dict-key bug; B/H/M mass double-count caught by v1 reconciliation; two
  metadata/serialization preservation-check bugs; Path JSON-log bug after JSON written).
  None published; **their per-run CPU-s were not recorded in the surviving logs and are
  reported as unrecorded (not estimated)**.
- Sum of the four listed accepted reference/check runs: 393.6223 CPU-s (6.560372 CPU-min),
  separate from the v3 cap and from the unrecorded v2 development invocations.

## Verification, tier and handoff

- **Checks built into the script and `v3_verification.json`:** 14/14 pinned hashes verified
  before computation; 128 fit digests and 37 profiles checked; cancellation means equal v2
  at 20/20 level×group (recorded per level/group); exact `sd_squared_exact` at 20/20 with
  square root matching v2 `sd` at 12 significant digits; 7,251 v2 leaves preserved with 0
  measured changes; v3 cap accounting recorded. Tier 1 development reference; no science
  review, technical acceptance or author signature requested; no repository code changed and
  no full suite needed.
- **`-63` preserved:** untouched; Mac relay latest line `2026-12-19T01:38:35Z
  SHARED_VERIFIED files=77 list_sha256=5e09d4ee… attempt=1` for
  `openml_breast_w__s11100053`; no audit started, no outcome value opened, no service,
  lease, lock or root touched. (Previous round's watcher line at 01:36:00Z:
  `complete_attempts=158`, `attempt_dirs=159`, `pair_checks_pass=52`,
  `pair_checks_nonpass=0`, `pair_hours_used=9.302290485964882` of `243.313125`,
  `services_alive=2`.)
- **Slots / branches / inherited name.** Report slot
  `/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-report-round-close-z-20261215T204536Z`
  reused, clean detached at fetched `origin/coord/compute` tip `544ac529f` after
  `tools/worktree_budget.py --check-reuse` passed; pushed without force. Zero new worktrees,
  zero new local branches. Worktrees **321/32** (inherited excess, additions frozen), local
  branches **24/20** (inherited over-limit; Compute created none). Inherited worker-home
  local name `compute-20261209-round155` = `b787b04b9bc52df53fcedafec55c928a1e639bcf`
  unchanged, with pre-existing staged/WIP state preserved; remaining dependencies for
  Coordinator collection after acceptance: live `-63` and that pre-existing worker-home
  state. No remote job, no protected read, no B resource.
- **Next:** Coordinator/Local bind reference v3 (and updated KEY_MAP/SPEC bindings) in the C
  reproduction stage packet for Science; no evidence claim, no new collection, `-68` remains
  parked.
