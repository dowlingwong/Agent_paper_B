# `compute/20261213-10` — D.3c production pre-declaration binding table (for `writer/20261215-01`)

**Task.** `compute/20261213-10` continuation; coordinator card `tasks/compute/20261213-10-d3c-launch.md`
on `origin/coord/coordinator` `73605099c` ("15 Dec ~06:50 — smoke CLOSED; next = production
preparation", item 2). **Status.** Delivered binding table for the D.3c production pre-declaration
rebind; no production launch, no proposer, no lease, no protected read, no signed file/pin/result
changed. Engineering context only; the production stage still needs its own reviewed pre-declaration
(`writer/20261215-01`), tier-E review, coordinator signature and separate launch note.

**Task ID, base SHA and next action stated before the work.** `compute/20261213-10`;
`origin/main` `97417f5e7436b289a743199613d123ae86e6408b`; `origin/coord/coordinator`
`73605099cb344c60f5c2e9b593dc593458a91c8c`; `origin/coord/compute`
`b31756e23f9d1845860b265ef9c25510a2b798df`; planning revision
`codex/paper-bc-restart-dec13` `d24a0159efe51d4ca382e2299a9fb592050d93fa`. Next action: post the
table of every binding the production pre-declaration needs at the final commits, including the
smoke-derived engineering requirements; publish the release-watchdog fix on its own code branch
for independent review. The assigned worktree and its staged changes were preserved untouched; this
deliverable uses a separate clean worktree
`$PAPERB_COMPUTE_STATE/wt-report-binding-table-20261215` on branch
`compute-report-20261215-10-production-binding-table` (base `origin/coord/compute` `b31756e23`).
The release-watchdog fix is on its own branch `compute-20261215-10-watchdog-fix`.

## Result (five lines)

- **All 29 paper pins and 4 harness pins were re-hashed at the final commits and match.** Final paper
  code candidate `4e023faf137e3ca1904e14f2b6714bc34e4a4b20` (tree
  `4661f1794054883892e3ae458dbd5d5f8e077c9a`); published main carrying the same pinned bytes
  `97417f5e7436b289a743199613d123ae86e6408b` (tree
  `e5182c1c807bea0e1b3142599ca591a2cc70c4bd`; no pinned file changed); harness
  `51c4a1695ad04b2a0bf87f3bc017d9ffffc59b09` (tree
  `932aabe52a243091b8e284d0622c6fb8e632e849`). Driver `5fdb5744…`, runner `01dbac13…`, sidecar
  launcher `feb9e250…`, analysis `da298be1…`; watchdog fix candidate
  `tools/d3c_proposer_release_watchdog.py` sha256
  `3cbb56fdd1476ba48f1fa123390f34c3b47dd8f1a8ad73807c273ed6c3516c9f` on
  `compute-20261215-10-watchdog-fix` @ `65e4f7b38` (independent review ACCEPT with minors,
  conditional on the matched paper suite; coordinator records the final hash).
- **Smoke-derived production requirements:** worker reserve **≥ 1,110 MiB** (CIFAR measured peak
  1,110 MiB > smoke 1,024 MiB by 86 MiB); **`mlgym_breakout_minatar` worker uses `jax312`**
  (`torch312` for CIFAR/FMNIST); Q6(a) beside-worker sidecar still fits for every node (available
  after sidecar 14,802 MiB; CIFAR requires 12,518 spare 2,284; Breakout requires 12,360 spare
  2,442; FMNIST 12,518 spare 2,284); reporting line **150 GPU-h** = max(150, projection 77.68
  central; lower 61.89; sensitivity 133.74), report not STOP.
- **Rules to bind unchanged in the text:** R1-D3C-FOREIGN-SHARE admission zero-foreign, mid-run
  foreign recorded with `card_to_itself = false` and campaign continues, STOP only on the note's /
  R1-CARD-SHARE infrastructure losses or 3 failed monitor samples; R1-D3C-MONITOR-RETRY bounded
  3-try monitor retry (0.5/1/2 s backoff, recorded retries, ≤ ~23.5 s unobserved gap per sample);
  fixed release watchdog closes inherited fds, sends heartbeat every ~5 s from the launch wrapper
  and auto-releases on 30 s silence (within 60 s), wrapper closes fd 9 when starting it.
- **No scientific change is requested.** Roster (3 nodes × 12 instances × 4 arms = 144 campaigns),
  arms A0/A2/A3/A5, W = 20, call cap 80, memory `history`, K = 10 paired audits, policies
  (`counted_in_w`, `per_call`), seed namespaces, sigma pins, analysis bytes and all scientific
  wording stay as in the accepted design. The smoke §4.5 desk assessment recommends **not** adding
  a fifth margin-reference arm; any such addition is an author decision/proposal, not an edit to the
  pre-declaration.
- **Loose ends:** `compute/20261213-13` Ada half remains blocked on the unsigned budget-pilot
  declaration pins/Local runner; TASL-2 SSH was unreachable from ~05:28Z through this round (last
  verified state before timeout: both preflight jobs exited, no lease/process); TASL-7 is healthy and
  hosts the detached watchdog-suite job `d3c-watchdog-fix-suites-20261215b` (focused PASS 6/6; matched
  paper suite base→tip running). No production work starts before the signed pre-declaration and
  separate launch note.

## 1. Stage fields and scientific contract (keep unchanged)

| Field | Final value / source |
|---|---|
| `stage` | `d3c_t1_descriptive` |
| `nodes` | `mlab_cifar10`, `mlgym_fmnist`, `mlgym_breakout_minatar` |
| `arms` | `A0`, `A2`, `A3`, `A5` (four arms; no fifth margin arm) |
| `instances_per_node` | `12` (36 instance seeds 71001–71036; 360 audit seeds 72001–72360; 5,760 reserved verify seeds 73001–78760; unchanged) |
| `worker_run_budget` | `20` (`counted_in_w` baseline inside W) |
| `proposer_call_cap` | `80` (calls 21–80 beyond G.5 training index range: keep the disclosed transfer-condition sentence) |
| `memory` | `history` |
| `paired_audit_K` | `10` |
| `baseline_policy` | `counted_in_w` |
| `verify_seed_policy` | `per_call`; `fixed_verify_call_index: null` |
| `secondary_outcomes` | `R1-D3-OUTCOMES2 (b) and (d) only` |
| `sidecar_placement` | `Q6(a) beside_worker` (all three node fits PASS with the production reserve) |
| `reporting_threshold_gpu_hours` | **150** = `max(150, 77.68)` (projection central 77.68; lower 61.89; full-call-cap all-Breakout sensitivity 133.74); reaching 150 is a report under R1-NO-TIMEOUT (3), not a STOP |
| Analysis | `da298be13b8a38a8339dfa1c3de67484da7a4031cd2d58cc36e65faa717466ca` (`r1/c3/d3c_outcome.py`), 10,000 paired bootstrap draws, PCG64 seed `20261211`, linear 95% percentile intervals, no Holm/confirmatory verdict |
| Seed namespace | C9 PASS record `ca8bdb13b8d7d3efb4099bbdf7bfd8a206911f5574e760bebc30291c10e0c4c0`; formulas unchanged (`audit_seed`, `verify_seed`) |
| Sigma source | G.1b sigma summary `945abc0a7ced28a7ffa27905c3282b7ad4b25ed6f9c49de01ca7c595491e7a67` (`mlgym_fmnist` 0.0040357128669948296, `mlab_cifar10` 0.018578266872881336, `mlgym_breakout_minatar` 7.7516153743556515) |
| Arms-frozen record | `docs/r1/arms_frozen/C3_ARMS_FROZEN_20261208.md` `4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178` |
| A2/A3 constants | `docs/r1/reports/arms_t1_20261206/a1_a2_constants.json` `6cb2199b2aee3ce6491cafcd1785269ca1e4e07b797381b00ee8cb2f6536965c`; A3 checkpoint `0f54e1ae3bba649a1bf8beb07a26b5b64fb0a2e87eb1eef3952b4865152a5bf3`; A3 calibration `dcc60720dcbdb2371a8a13061357c715d3f2c98ac0f4dcede21aa5a4eedb78d8` |
| A5 deployment manifest | `docs/r1/proposals/d3c_sidecar_20261211/DEPLOYMENT_PINS.json` `8f507a54d4b79459236667b65a15db96ba12bbf49705177c508960143f21ffcd`; composite digest `a27ed3f1cd136a8aaef6104f84d40c39defa7ecee3138b7b3a75a00c14caea0e`; temperature `1.0392511862253513` |
| Smoke specification | `docs/r1/proposals/D3C_CODE_DIFF_SIDECAR_SMOKE_SPEC_20261130.md` `7db7efe3bbdbdd5c3a068d4231d96257e2aa16ee021142df795cacf4c089d4d9` |
| Smoke authority | `D3C_SMOKE_AUTHORIZATION_20261213.md` `519ff57ea324680a3dac75a616ebb6a9dddc000df178e8e8347bc03f5ffb0440`; published result row `R1-D3C-SMOKE-RESULT` on main `97417f5e7` |

## 2. Final commits, code files and hashes

| Binding | Value |
|---|---|
| `paper_code_candidate` | `4e023faf137e3ca1904e14f2b6714bc34e4a4b20` (tree `4661f1794054883892e3ae458dbd5d5f8e077c9a`) |
| `launch_paper_commit` | `97417f5e7436b289a743199613d123ae86e6408b` (published main carrying the same 29 pinned bytes; coordinator may use a later publication commit, e.g. after merging the watchdog fix, provided all 29 pins stay identical) |
| `harness_commit` / tree | `51c4a1695ad04b2a0bf87f3bc017d9ffffc59b09` / `932aabe52a243091b8e284d0622c6fb8e632e849` |
| Driver `r1/c3/d3c_smoke.py` | `5fdb57445fe7dd15359174c0fe89b590a1e432aa27b6c9be334a5ace14082df5` (chain `d44cb10f` → `83d68cce` → `95aeb575` → `c03b6dd9` → `a2228957` → `5fdb5744`; rows R1-D3C-FOREIGN-SHARE / R1-D3C-MONITOR-RETRY / R1-D3C-ROUTE1-SUPERSESSION / R1-D3C-PIN-SUPERSESSION-2 / R1-D3C-DRIVER-SUPERSESSION) |
| Runner `r1/c3/d3c_runner.py` | `01dbac1380350e405aeccb9c6707a2ccd800a24c387888916e2b30ee3fabecd0` |
| Sidecar launcher | `feb9e25097e7434d0c682d267d89ac37992700d6cf85c60cb89009182696622c` (`docs/r1/reports/20261214-10-consolidated/evidence/d3c_sidecar_launcher.py` on main) |
| Health adapter | `02e745223e5cc35eb64a10c9d1e103740ceb32637a55a7d8a6a61be4cce51c8d` |
| Release watchdog (fix) | `tools/d3c_proposer_release_watchdog.py` sha256 `3cbb56fdd1476ba48f1fa123390f34c3b47dd8f1a8ad73807c273ed6c3516c9f`; code branch `compute-20261215-10-watchdog-fix` @ `65e4f7b38ff2cc67fb76a96da9ca90933a7c2d3c`; independent review `review-20261215-10-watchdog-fix` @ `15e2cc787` (`REVIEW.md` `63a18f35184fb8c8b672c38b11cef5252d4a0f03e5fb57e49eedefb47105419b`), verdict ACCEPT with minors M1–M4, conditional on matched paper suite; coordinator records final hash. Supersedes launch-08 watchdog `747f7cc8…` |
| Release watchdog test | `r1/tests/test_d3c_proposer_release_watchdog.py` sha256 `8bb971ce7e20be93e273f485b51decc051f844c660b6bd2700939a6001e747b6` |
| Smoke root seal digest | `1cd1566de0a5935ce6cfa9e03de5a0ed0dd5c178238e65c00233a67ce1d5a71e` (21,614 entries) |
| `smoke-summary.json` | `c792f2d11d94999161709cd6805e7a89588fe414597cb2f27c2e0b800c76388f` |
| Engineering summary (sealed) | `docs/r1/reports/d3c_smoke_20261215/D3C_SMOKE_ENGINEERING_SUMMARY_20261215.md` `5cd0148c62f4608b429c6c7895708f9de8b9858cd77aceb6be31d4ee67b61e16`; independent review `REVIEW_engineering_summary.md` `bf0a1ef339abeeab8c726b5ec219a198d29fde412bdd8431ee96e51de6be4854` (review branch tip `3f48044b5de1de17e58f48a031058599ebebb9e9`) |
| 144-campaign projection (sealed) | `docs/r1/reports/d3c_smoke_20261215/D3C_144_CAMPAIGN_PROJECTION_20261215.md` `f5051ff18471f2a8147751f343c6967455c3d9e42dceb8d31704c838f0a73955`; `projection.json` `282cce4c61d21e023c1788aa5dd219b3b12a90efb805e8e2f78d9583adae69db`; `node-preflight-summary.json` `8987d6e45806b467400cb95978b1a0a74daef99d754430a4f945ba0979bcbe07`; evidence `SHA256SUMS` `98edfce752066855432a23d752390d2391c6f784636838f710ec88edfb109da7`; independent review `REVIEW_projection.md` `a96bbf3a4cf8b9f048c251dde6abf7854e919c2696d2966886a3e81b414c9c7d` (review branch tip `42a326b8e2004e7d6c7a0b4ad0515ca1cf10916e`) |

Make `smoke_receipt_sha256` bind the root seal digest `1cd1566d…` (and optionally add the
summary/summary-review/projection fields above); do not leave `<pending>`.

### 2.1 Paper file pins (29; re-hashed at `4e023faf` and `97417f5e7`, all match)

| Path | SHA-256 |
|---|---|
| `docs/r1/arms_frozen/C3_ARMS_FROZEN_20261208.md` | `4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178` |
| `docs/r1/proposals/D3C_CODE_DIFF_SIDECAR_SMOKE_SPEC_20261130.md` | `7db7efe3bbdbdd5c3a068d4231d96257e2aa16ee021142df795cacf4c089d4d9` |
| `docs/r1/proposals/d3c_sidecar_20261211/DEPLOYMENT_PINS.json` | `8f507a54d4b79459236667b65a15db96ba12bbf49705177c508960143f21ffcd` |
| `docs/r1/reports/arms_t1_20261206/a1_a2_constants.json` | `6cb2199b2aee3ce6491cafcd1785269ca1e4e07b797381b00ee8cb2f6536965c` |
| `r1/c3/d3/learned.py` | `edc3a2aada2e9d7c1d8ff5692da83349743c7be8733033b915003e34f4bc3f71` |
| `r1/c3/d3_sidecar.py` | `dd35e2e687927d36253635bdfb17f0fc028c96ab7caacb78d48d2eb256ce813e` |
| `r1/c3/d3c_audit.py` | `dc7493f26c53187a95248d14e0afed90bf1f7004bfd86f18481498c5c479825e` |
| `r1/c3/d3c_control.py` | `9fe873d44b29f75ee8bd0f5c97d6a002051d6f7c606523d8e72f744d2ee827f3` |
| `r1/c3/d3c_features.py` | `4a296bf35c1985021e1c9ca9a5043c75ad54cfc918b6be6cf5c2811862be729e` |
| `r1/c3/d3c_namespaces.py` | `72dbf25d3fbcd7e6225c6149a8209dec70b176977dd2b8a141e0fc5dae6dc165` |
| `r1/c3/d3c_outcome.py` | `da298be13b8a38a8339dfa1c3de67484da7a4031cd2d58cc36e65faa717466ca` |
| `r1/c3/d3c_placement.py` | `2e5d82fe5281e2862882ae793b3307ce3d83f964b3e8939739b1015acedf6743` |
| `r1/c3/d3c_runner.py` | `01dbac1380350e405aeccb9c6707a2ccd800a24c387888916e2b30ee3fabecd0` |
| `r1/c3/d3c_sidecar.py` | `d1007edcf9839784985be1749f8b7dc6dbd17e786093b61e5cd837c38d30e851` |
| `r1/c3/d3c_smoke.py` | `5fdb57445fe7dd15359174c0fe89b590a1e432aa27b6c9be334a5ace14082df5` |
| `r1/c3/d3c_tree.py` | `863bb247e31d65aeaa74d5ae56de9c18e71a237b19bf14aa5a87043bc3e591cd` |
| `r1/c3/prior_model.py` | `4418c08343f573262c052876af62c23a4fdb6d1638e93ae33fd0435d07c01fc9` |
| `r1/c3/serve.py` | `70062c60e2d987d7b2368e12965d48ff9f08819e64e20840150d1ce30ba73a5e` |
| `r1/scripts/configs/trackp_ada_v1.json` | `bb0c7251a5d47e04e82e33c738160be317bfbf59984b82a0d611b0798c4fa908` |
| `r1/tests/fixtures/d3c_fixed_smoke/README.md` | `31bda5e9a7c135085eda1837c11aa7a024131dfc179a60e311621d2f6a3755ef` |
| `r1/tests/fixtures/d3c_fixed_smoke/SHA256SUMS` | `8b1840a50d0dc738083bc0660bf2da7f0b9c70efb9af0fd20d5c0d137329fd2d` |
| `r1/tests/fixtures/d3c_fixed_smoke/a0_proposals.json` | `9da47750cc724b90f5d91fb639ddd5176914eb28a72652328506487a62a17ac0` |
| `r1/tests/fixtures/d3c_fixed_smoke/baseline_receipt.json` | `7fd5c303180a1226945170661f5383b1875c46b035f23d22b542301f7a65aee1` |
| `r1/tests/fixtures/d3c_fixed_smoke/controlled_proposals.json` | `bd51f1718aeacde99f398796205f47cb3cf03beb8361c0452d9670a381112e05` |
| `r1/tests/fixtures/d3c_fixed_smoke/e1_record.json` | `f9948ba0979266154cb7ef7121ef2fdf8b07af87c55f2da2c24775549a8b859a` |
| `r1/tests/fixtures/d3c_fixed_smoke/expected.json` | `ce106d9e09f3398e0081496211ca90ca8acf2b67d2b5ccb850a6863f70bd9a01` |
| `r1/tests/fixtures/d3c_fixed_smoke/node_spec.json` | `2c177489dfea61b2550f85f929ae19cccc4e11a6976d3e2c0bfc98a55f505be2` |
| `sweep2/t1_tasl/g1b_tasl_spec.json` | `7ff3c95b963a2f1690461ca58dc98bec7ad79e31ccbbe159c57004716a8cc5f7` |
| `sweep2/t1_tasl/g5_features.py` | `b857da4026b7f354b56114f898fd356d4d4cd3960b1f9187e214e4c4f5f8d047` |

### 2.2 Harness file pins (4; verified at `51c4a169`)

| Path | SHA-256 |
|---|---|
| `src/autoresearch/trackg/campaign_v2_diff.py` | `2abe6e06905c74a81372ceab8fddfcb60df5e6e7b8e867af90dfa0a433e57b74` |
| `src/autoresearch/trackg/controller_v2_diff.py` | `3be5418ab4edc8d5ea0757ed06ca315b8f9925f0126aa669bfac1815cb747f6d` |
| `tests/trackg/test_trackg_d3c_c123_integration.py` | `35549596fd32daddac08d3aad9eac03d6dff6240063b466c68bf68a30ee5c3b8` |
| `tests/trackg/test_trackg_d3c_verify_seed_provider.py` | `afd41ee146a0e52fda91613ae2d86b745939ed6b8675e95872553a679c847251` |

Pin-supersession chains for the addendum stay as published: sidecar
`ac192057…` → `d62fa66a…` (R1-D3C-PIN-SUPERSESSION-2) → `feb9e250…`
(R1-D3C-ROUTE1-SUPERSESSION); harness commit `100dd560…` → `51c4a169…`
(R1-D3C-ROUTE1-SUPERSESSION). Driver chain ends at `5fdb5744…` (R1-D3C-FOREIGN-SHARE).

## 3. Node-specific production requirements (from preflights and smoke)

| Node | Worker interpreter | Environment | Worker peak / reserve | Node manifest-list sha256 | Dataset manifest sha256 | Preflight |
|---|---|---|---:|---|---|---|
| `mlab_cifar10` | `/home/dowling/r1_tracks/t1_tasl/envs/torch312/bin/python` | Python 3.12.16, torch 2.6.0+cu124, NumPy 2.5.4 (`torch312`) | peak **1,110 MiB** (402 idle + 708 incremental); **production reserve ≥ 1,110 MiB** | `1693274e5c77288a4c62c0a3d1338ca2bf3db32a50aba8ab2aaae81d01754e46` | `43fdf860d14167926815428e09cb507f491cc7504fec8fd228bc2d8974f408a3` | PASS 3/3 seeds (1,950 steps, val size 5,000, mean train 2.621 s; failed attempt 1 import-order preserved/disclosed) |
| `mlgym_fmnist` | `/home/dowling/r1_tracks/t1_tasl/envs/torch312/bin/python` | `torch312` | peak **990 MiB** (smoke workerpeak source; covered by 1,110 reserve) | `a53c0d8e4a1ec4e814a0b3d71dccc5d04ebcfab32262887d2de1718cd72a02bd` | `24cb34483c5a23b4e7a198ac2840044171f2668d4f8cb3fe8b5e53ac69cadc32` | smoke PASS 8/8 campaigns; workerpeak report 85ab1b0a3 (`reports/20261213-10-workerpeak/summary.json`) |
| `mlgym_breakout_minatar` | `/home/dowling/r1_tracks/t1_tasl/envs/jax312/bin/python` | Python 3.12.16, JAX 0.4.35, NumPy 2.5.4 (**`jax312`**) | peak **952 MiB** (402 idle + 550 incremental; covered by 1,110 reserve) | `36cd924f98e66b3c82664ee1b540551d766fea36044b184fce122102d667094e` | none (gymnax simulated environment; no data dir) | PASS 3/3 seeds (2,000,000 env steps → 2,000,064; mean train 22.826 s) |

**Admission and fit (production reserve).** Card total 24,564 MiB, observed idle 402 MiB, sidecar
reserve 9,360 MiB, headroom 2,048 MiB → available after resident sidecar 14,802 MiB. With
`required_worker_mib = 1,110`: CIFAR required 1,110 + 9,360 + 2,048 = 12,518 (spare 2,284, PASS);
Breakout required 952 + 9,360 + 2,048 = 12,360 (spare 2,442, PASS); FMNIST required 12,518
(spare 2,284, PASS). The smoke reserve 1,024 MiB is **not** valid for production: it is 86 MiB
short of the CIFAR peak 1,110 MiB. Sidecar peak measured node-independently: 9,748 MiB total =
402 idle + 9,346 incremental (≤ 9,360 reserve by 14 MiB); health digest `a27ed3f1…`; 3 fixture
forecasts 6.4317 s warm-up then 0.0780/0.0776 s; 12 finite normalized bins.

The projection and preflights are bound by `D3C_144_CAMPAIGN_PROJECTION_20261215.md`
`f5051ff1…`, `projection.json` `282cce4c…`, `node-preflight-summary.json` `8987d6e4…`,
`SHA256SUMS` `98edfce7…`; review `a96bbf3a…` (tip `42a326b8e`). Raw evidence root on TASL-2:
`/home/dowling/r1_tracks/d3c_node_preflight_20261215a` (preserved; 107 s preflight lease =
0.0297 GPU-h separate from smoke attempts). Production launch note must re-stage each node from
harness `51c4a169`, use the node-specific environment above, and re-run the final fixture/identity
checks in the final launch environment before admission.

## 4. Smoke-derived rules the production pre-declaration must state

1. **Foreign-share / co-tenancy (R1-D3C-FOREIGN-SHARE, PLAN §10 15 Dec (a)).** Admission still
   requires `max_foreign_processes = 0` (and zero foreign processes at each campaign end). A
   mid-run foreign compute process is **recorded** in `co_tenancy` (sample index/time, count,
   memory; no foreign PID stored), the run and campaign are marked `card_to_itself = false`, and
   the campaign continues. STOP remains for the signed note's / R1-CARD-SHARE's infrastructure
   losses (foreign process together with timeout/OOM, a kill, reset or lost connection) and for
   three failed monitor samples. The stop-on-any-foreign-process clause of
   R1-D3C-MONITOR-RETRY is withdrawn.
2. **Bounded co-tenancy monitor retry (R1-D3C-MONITOR-RETRY, PLAN §10 14 Dec (h)).** A failed
   co-tenancy sample (OSError, non-zero exit/signal, 5 s timeout, unparsable output) is retried up
   to 3 times with 0.5/1/2 s backoff; every retry/error is recorded in the run's `co_tenancy`
   record (so the unobserved gap is bounded at ≤ ~23.5 s per sample and visible); three failures
   STOP. Error text is sanitized of foreign PIDs.
3. **Release watchdog (follow-up from smoke close-out; code on
   `compute-20261215-10-watchdog-fix` @ `65e4f7b38`, sha256 `3cbb56fd…`; independent review
   `review-20261215-10-watchdog-fix` @ `15e2cc787`, ACCEPT with minors M1–M4, conditional on the
   matched paper suite).** The TASL-7 watchdog:
   - closes inherited fds above stderr at startup (so an inherited `gpu0.lock` fd 9 cannot make
     its own lease check report busy), and the launch helper must also start it with `9>&-`;
   - serves `GET /health`, token-protected `POST /release` and
     `POST /heartbeat`; the first heartbeat arms the heartbeat check so a staged/attested proposer
     is not auto-released before its wrapper starts;
   - auto-releases the proposer when heartbeats stop for `--heartbeat-timeout-s` (default 30 s;
     bounded termination + 10 s lease-end wait, within the 60 s requirement) with
     `trigger = "heartbeat_timeout"` in `release-record.json`; the wrapper must POST a heartbeat
     about every 5 s while the driver/wrapper is alive, preserve the driver rc, and POST `/release`
     on any exit/signal; G8-2 per-round PID checks remain as fallback for wrapper SIGKILL before
     the next launch code re-binding.
4. **Retry rules.** No automatic retry of a live attempt (`max_infra_reruns = 0` as in the signed
   smoke note): an infrastructure loss under R1-CARD-SHARE stops that attempt, seals it and
   requires coordinator authorization under R1-COORDINATOR-EXPERIMENT-AUTHORITY (and a new attempt
   binding); the retry reruns the **whole affected production attempt** (all 144 campaigns) on the
   same hardware class in a fresh attempt root, binds `d3c_prior_attempts/v1` with every prior STOP
   and its paper/harness commits, and keeps the same seeds, arms, caps and hardware class. Rerun
   only for the allowlisted infrastructure loss, never for an outcome; preserve failed attempts.
   The bounded monitor retry in item 2 is the only in-campaign retry. Proposal-budget hits bound
   by R1-G1B-TIMEOUT apply only when `card_to_itself = true`.
5. **GPU-hour reporting.** Production reporting line = **150 GPU-h** (`max(150, 77.68)`); report
   reaching it to the author at once and continue; count all held leases on both cards once per
   physical card, including staging, failed attempts, retries and the release watchdog/proposer
   lease, under R1-NO-TIMEOUT (3).

## 5. What `writer/20261215-01` should change, and what it should not

- Rebind the existing D.3c production pre-declaration draft's every `<pin>`/pending field to §2
  values above (`paper_code_candidate`/tree, `launch_paper_commit`, `harness_commit`/tree,
  driver/runner/launcher/watchdog, `analysis_sha256`, seed/sigma/smoke spec, `smoke_receipt_sha256`
  = root seal digest, arms/deployment/fixture pins) and replace the old 1,024 MiB reserve,
  Fashion-MNIST-only runtime framing and 150-GPU-h "replace if higher" wording with §3/§4 values.
- Keep the scientific claims, arms (A0/A2/A3/A5; no margin arm), roster/seeds, W = 20, call cap 80,
  memory `history`, K = 10 paired audits, policies (`counted_in_w`, `per_call`), analysis bytes and
  the calls 21–80 disclosure unchanged. Do not add a fifth arm: smoke §4.5 recommends against it;
  if a margin reference is wanted later it is a separate author proposal.
- Cite the PLAN rows `R1-D3C-SMOKE-RESULT`, `R1-D3C-FOREIGN-SHARE`, `R1-D3C-MONITOR-RETRY` and the
  sealed smoke summary/projection/reviews. Flag any place where the smoke suggests a scientific
  change as a proposal for the author, not an edit.
- The production launch note still needs a fresh independent review of the exact launch commit,
  regenerated final/launch fixtures and matched suites at the final commits, plus the launch
  binding addendum; no production lease/model starts before that.

## 6. Running, idle, blocked

- **Running (ours):** TASL-7 detached tmux job `d3c-watchdog-fix-suites-20261215b` (pane `%1` pid
  `3650763`; root `/home/dowling/r1_tracks/d3c_watchdog_fix_suites_20261215b`) — focused watchdog
  tests PASS 6/6 (0 skips; independent reviewer rerun also 6 passed, old-vs-new inherited-fd check
  PASS); matched paper suite base `97417f5e7` vs tip `65e4f7b38` in progress at this report.
  Failed first attempt `…20261215a` (test fixture `mkdir` bug, fixed test-only in `65e4f7b38`)
  preserved at its root and in the journal.
- **Idle:** TASL-7 GPU idle (no proposer/lease; test job is CPU-only); no Paper B job on Ada,
  deepthought or ETP. **TASL-2 unreachable by SSH since ~05:28Z** (last verified: preflight jobs
  terminal, no lease/process, GPU idle); next round should recheck TASL-2 reachability and host
  health before any remote work there.
- **Blocked:** `compute/20261213-13` Ada half waits on unsigned budget-pilot declaration pins,
  accepted seed block and Local runner; production D.3c waits on `writer/20261215-01` draft →
  tier-E review → coordinator signature → separate launch note. Stale boot items
  (`compute/20261126-00`, `compute/20261126-04` kit c1, G.1b wait) remain superseded.

## 7. What happens next

1. Coordinator/Writer: `writer/20261215-01` drafts the production pre-declaration from this table;
   coordinator runs tier-E review, signature and launch note.
2. Coordinator: independent review of `compute-20261215-10-watchdog-fix` @ `65e4f7b38` is
   ACCEPT with minors (review branch `15e2cc787`, `REVIEW.md` `63a18f35…`), conditional on the
   matched paper suite; after that PASS record the final watchdog hash (current `3cbb56fd…`) and
   publish/merge the code branch as appropriate; production launch resolves the final
   `launch_paper_commit`.
3. Next compute round: collect `d3c-watchdog-fix-suites-20261215b` terminal evidence, copy the
   report/evidence, update the journal terminal overlay, and check TASL-2 reachability; no new
   production job unless the signed pre-declaration + launch note authorize it.
