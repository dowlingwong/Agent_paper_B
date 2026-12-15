# `compute/20261213-10` — D.3c production preparation: R3 Tier-E Compute items (a)–(d)

**Task ID.** `compute/20261213-10` continuation (coordinator card
`tasks/compute/20261213-10-d3c-launch.md` on `origin/coord/coordinator` `3703dea41`,
section "15 Dec ~07:55 — production R3 Tier-E REVISE: Compute items"). **Base SHAs at start:**
`origin/main` `97417f5e7436b289a743199613d123ae86e6408b`; `origin/coord/compute`
`8b6eac6b23991d68b10d13bef2ad1534bb427937`; `origin/coord/coordinator`
`3703dea41655af7a83f5c126eb17feed490a3de2`; planning revision
`codex/paper-bc-restart-dec13` `d24a0159efe51d4ca382e2299a9fb592050d93fa`.
**Next action stated before work:** deliver the proposer pin set from the launch-08
attestation, the production-driver delta list with proposed code/text, the
audit-inclusive 144-campaign projection, and the hardened release-watchdog commit
with focused + matched-suite evidence and independent review. The assigned worktree and
its staged changes were preserved untouched; separate clean worktrees were used:
`$PAPERB_COMPUTE_STATE/wt-report-r3-compute-items-20261215` (report branch
`compute-report-20261215-10-r3-compute-items`), `wt-watchdog-fix-20261215` (code branch
`compute-20261215-10-watchdog-fix`), and `wt-review-watchdog-hardened-20261215` (review branch
`review-20261215-10-watchdog-hardened`). **No production launch, lease, proposer, model or
protected read occurred.**

## Result (five lines)

- **(a) Proposer pin set delivered and verified from launch-08 evidence.** Model
  `gemma4_31b` (`google_gemma-4-31B-it-Q4_K_M.gguf`, 19,598,489,952 B, GGUF sha256
  `2959c1b0a4f792493bb0092846ea06aec54547e47be979c282634d938d501b75`); server
  `llama-server` 0.7.0-dev build 1 commit `620d222`, sha256
  `b70f488248ba6c77c1a0750ba666e08d827fc42cfdac918726b6704aaca47d8b`, full flags; decoding
  `thinking=false`, temperature `0.2`, max_tokens `4096`, context `32768`, history,
  `cache_prompt=false`; `manager_proposal/v2-diff` strict response schema and seed law;
  adapter `02e74522…`; server/model/adapter hashes re-verified on TASL-7. Per-launch fields
  (pid, observed_utc, GPU UUID/lease paths, base_url) are regenerated, not fixed pins.
  Evidence `evidence/proposer_pins.json` sha256 `4a558b7bf7d7c1cc44da77b91f8af00f2bee1b7e951929df3212a917d91b3b90`.
- **(b) Production-driver delta list PD-1…PD-10 delivered as proposed code/text.**
  Covers production stage/roster (36 seeds × 4 arms, per-node specs/envs; remove every
  `SMOKE_NODE`/FMNIST assumption), a hash-linked multi-day attestation-renewal rule for the
  same live proposer process (recheck at every root; restart requires new binding), removal
  of the 600 s LLM read timeout and override of the harness default (connect bounded, read
  `settimeout(None)`), sibling cgroup scopes + live fork/join probe, Breakout no-data path
  and `XLA_PYTHON_CLIENT_PREALLOCATE=false`, per-arm admission (A5 12,518 MiB vs non-A5 no
  sidecar) with A5-OOM classification, C6 audit path, runtime pin walk, recovery/retry and
  Gate A stub rehearsal 3 nodes × 4 arms including audits.
  Evidence `evidence/production_driver_delta.json` sha256 `93122e7ee82b2c42e623b41cd1ba6189552f293a6b29d1195560316b59adfb25`
  and `evidence/PRODUCTION_DRIVER_DELTA_20261215.md` sha256 `da2a8bfc93853181d40868c307a27d633ca67aa1cae78142d6b5e5d5a7a29a2f`.
- **(c) Audit-inclusive 144-campaign projection.** C6 adds **16.9321 worker GPU-h** if all
  start/final trees differ (2,880 audit runs) and half (**8.4660**) if all start equals final
  (1,440 runs, reused). Audit-inclusive **central 86.15–94.61 GPU-h worker-only / 94.61–111.54
  both leases**; lower 70.36–78.82 / 78.82–95.75; stress full-call all-Breakout 142.21–150.67 /
  150.67–167.60. Reporting line = `max(150, reviewed central) = 150 GPU-h`; the stress case
  crosses 150 (150.67–167.60) and must be reported at first crossing. Audit placement: both
  start and final audits on TASL-2 worker card, serially, same node environment/hardware
  class, no simultaneous training; TASL-7 proposer does no audits. Evidence
  `evidence/audit_inclusive_projection.json` sha256
  `f13f1dc84af6ef4a7f3f468eaba4ab9091b3cb7d721e0bb8a0eda134773f3ec0` and
  `evidence/AUDIT_INCLUSIVE_PROJECTION_20261215.md` sha256
  `0a881c20e358cdc2c691d860926667eee1603246038faf6596abba90ec0ece9c`.
- **(d) Hardened release watchdog delivered and reviewed.** Code branch
  `compute-20261215-10-watchdog-fix` @ `8f137627efdddde2d6cda92ee493057310930830` (tree
  `5c49550835c5a79c3a4966623e60822f8f0bef47`, parent `65e4f7b38`): timeout default/max
  **20 s**, worst-case release ~50.25 s (<60 s); threaded HTTP server + 5 s handler timeout;
  new PID-tied sender `tools/d3c_proposer_heartbeat.py` checks wrapper and driver liveness
  before every beat and stops cleanly on either death (no token logged; exits nonzero after
  3 failed POSTs). Watchdog sha256 `9f76088f9613c79dc5d02e80ef4b4049f66239b20e3616c08025f30401b38f05`;
  sender `a0192dc408fd0225a8275b2308cb47a8f0e76469d78d800e4805459e8bd1568b`; tests
  `ce4c2fc737ea146fb1521fa1fa421821d9732314c4a40db45b7f9d05273943e7`. Focused lane
  **9 passed / 0 skipped**; matched paper suite base `97417f5e7` vs tip `8f137627e`
  **PASS: 0 new FAILED/ERROR ids, 0 missing, 123 skipped both, passed 6573→6582**. Independent
  review `review-20261215-10-watchdog-hardened` @ `e20b583f4` verdict **ACCEPT WITH MINORS**
  (no blocking issue; REVIEW.md sha256
  `d6db98f0a2e98e23c6d15becec61a1a3353f59e0c5fad690ad2c3d0579a151b1`).

## (a) Proposer pins — source and verification

Extracted from `reports/20261215-10-launch08-final/evidence/proposer/` and
`reports/20261215-10-g81/evidence/binding/runtime-08.json` on `origin/coord/compute`
`8b6eac6b2`, then verified on TASL-7. Source hashes (local copies and host copies match):
`proposer-attestation.json` `4c36d3f5…` (observed_utc `2026-12-15T01:58:39Z`),
`proposer-identity.json` `3ef1bbfd…`, `adapter-argv.json` `011056d9…`,
`run-record.txt` `9829abb6…`, `runtime-08.json` `7d41d8b7…`,
`d3c_health_adapter.py` `02e74522…`. TASL-7 checks at `2026-12-15T07:29Z`:
`llama-server --version` = `0.7.0-dev (build 1, commit 620d222)`;
server sha256 `b70f4882…`; GGUF size `19598489952` bytes and sha256 `2959c1b0…`.
Fixed flags: `-m <gguf> --alias gemma4_31b -c 32768 -ngl 999 -np 1 --jinja
--chat-template-kwargs '{"enable_thinking":false}' --cache-type-k q8_0 --cache-type-v q8_0
--no-webui --host 0.0.0.0 --port 8095`; adapter bind `100.106.74.51:8096`, upstream
`127.0.0.1:8095`, routable base URL `http://100.106.74.50:8096/v1`.
Per-launch fields **not** fixed pins: pid, observed_utc, gpu_uuid, lease_path, base_url,
adapter_pid, proposer_dir, release watchdog pid/token, attempt/run roots.

## (b) Production-driver delta list — key proposed rules

Full detail in `evidence/PRODUCTION_DRIVER_DELTA_20261215.md` / JSON. Summary:

| ID | Area | Proposed requirement / code or text |
|---|---|---|
| PD-1 | Stage/roster | New production driver accepts only `d3c_t1_descriptive`; roster `N.NODES × 12` seeds 71001–71036 × 4 arms = 144; per-node specs/envs (CIFAR MLAgentBench + torch312; FMNIST MLGym + torch312; Breakout MLGym + jax312); remove all `N.SMOKE_NODE`/`SMOKE_INSTANCE_SEEDS`/9380/mlgym-only/smoke_validation assumptions. |
| PD-2 | Attestation/multi-day | Initial attestation ≥ signed_utc and ≤24 h at launch; before each root live checks (/health pid/gpu_uuid/lease_path, /models id) and a hash-linked `d3c_proposer_attestation_renewal/v1` chain for the same live process (same PID/GPU/lease/model/server/adapter; renewal within 12 h, use within 24 h; restart requires new binding; missing/stale/changed = STOP). Tests cover 24 h boundary, stale/changed/gap/restart. |
| PD-3 | LLM read timeout | Remove `d3c_smoke.py:1886 timeout=600.0` and override harness `manager_v2_diff.py:50` default 600; driver-local transport or `timeout=None` with bounded connect then `settimeout(None)` for read (sidecar inference already `d3_sidecar.py:144` `settimeout(None)`; health probes stay bounded). Test delayed reply beyond 600 s. |
| PD-4–6 | Isolation/data/memory | Sibling delegated scopes under app.slice + live fork/join probe; driver interpreter trackp-gpu separate from workers; Breakout no-data path rehearsed + `XLA_PYTHON_CLIENT_PREALLOCATE=false`; worker reserve ≥1,110 MiB; A5 admission 12,518 MiB free; non-A5 arms no sidecar; A5 OOM beside own sidecar = proposal failure on exclusive campaign, with foreign process = infrastructure loss; disclose A5 memory asymmetry; Gate A longest call-80 prompt memory check. |
| PD-7–10 | Audits/runtime/recovery/Gate A | Production C6 audits every campaign on TASL-2 worker card serially (reuse 10 runs if start=final else 20; disjoint run ids; nonfinite/failed audit STOP); pin actual server/adapter/watchdog/wrapper/runtime/driver interpreter/argv and any `r1/batch` dependency; implement reviewed retry rule once author decides (harness default worker retry / stop-on-lost-verify and manager transport STOP must be reconciled); Gate A stub rehearsal 3 nodes × 4 arms including C6 reuse/failure/disjoint IDs, C4 calls 20/21/79/80, caps, tampered data, cgroup probe, attestation renewal, delayed reply, watchdog loss tests. |

The production driver itself is a separate pre-signature code deliverable and was not
implemented under this card item (item (b) asked for the delta list and proposed code/text);
`production_driver_commit` remains null.

## (c) Audit-inclusive projection — method and numbers

Two C6 cases: when `start == final` code state, C6 runs the 10 seed audits once and reuses
them (1,440 runs total); otherwise 10 start + 10 final per campaign (2,880 runs total). Each
audit run is a full worker run at the published node run-time estimates (`mlab_cifar10`
6.9155 s, `mlgym_fmnist` 13.2841 s, `mlgym_breakout_minatar` 43.2958 s; 48 campaigns each).
Added worker GPU-h (all distinct): CIFAR 1.8441, FMNIST 3.5424, Breakout 11.5455 → total
**16.9321** (all unchanged half = 8.4660). Both-leases column doubles added worker time for an
idle TASL-7 proposer held during serial audits; use it until a reviewed schedule proves the
proposer lease is not held. Source search projection unchanged: 77.68 central / 61.89 lower /
133.74 stress (`projection.json` `282cce4c…`). Full per-scenario bounds in the JSON/MD.

## (d) Watchdog hardening, tests, jobs and review

| Item | Value |
|---|---|
| Code branch / tip / tree | `compute-20261215-10-watchdog-fix` @ `8f137627efdddde2d6cda92ee493057310930830` / `5c49550835c5a79c3a4966623e60822f8f0bef47` (parent `65e4f7b38ff2cc67fb76a96da9ca90933a7c2d3c`; base `97417f5e7`) |
| Committed files | `tools/d3c_proposer_release_watchdog.py` `9f76088f…`; new `tools/d3c_proposer_heartbeat.py` `a0192dc4…`; `r1/tests/test_d3c_proposer_release_watchdog.py` `ce4c2fc7…`; no other file/pin touched |
| Timeout bound | `DEFAULT_HEARTBEAT_TIMEOUT_S = MAX_HEARTBEAT_TIMEOUT_S = 20.0`; `HANDLER_TIMEOUT_S = 5.0`; threaded server; worst case 20 + 0.25 + 15 + 5 + 10 = 50.25 s (+ record) < 60 s |
| Sender | `tools/d3c_proposer_heartbeat.py`: checks both `--wrapper-pid` and `--driver-pid` alive/non-zombie before each beat and during sleep; stops exit 0 on either death; token never logged; exit 1 after `--max-failures` failed POSTs |
| Focused lane (TASL-7, job c) | **9 passed in 18.34 s, 0 skipped** (`focused/compare.json` `9dd4d388…`; log `8e9dfc2c…`) |
| Matched paper suite (job c) | base `97417f5e7436b289a743199613d123ae86e6408b` vs tip `8f137627efdddde2d6cda92ee493057310930830`, interpreter `/home/dowling/r1_trackp/venvs/trackp-gpu/bin/python3`, harness `51c4a169…`; **0 new FAILED/ERROR ids, 0 missing, excluded 0, skipped 123=123, passed 6573→6582**; `paper-compare.json` `261b254c…` (`zero_new_failures=true`; `focused.all_pass=true`) |
| Jobs / journal | `d3c-watchdog-fix-suites-20261215c` (tmux pane %2 pid 3797622, root `/home/dowling/r1_tracks/d3c_watchdog_fix_suites_20261215c`) COMPLETE exit 0 at `2026-12-15T07:29:25Z`, terminal overlay recorded in `round.json`. Earlier `d3c-watchdog-fix-suites-20261215b` (old tip `65e4f7b38`) stopped on 13 reported new IDs that are in the job-c base failure set (heavy environment-sensitive `test_trackp_cli`/`test_trackp_e0_v2`; job-c passed on hardened tip); evidence preserved under `evidence/job-b-failed/`, not reused. Finished tmux sessions b/c closed after inspection; TASL-7 GPU idle/no process |
| Independent review | `review-20261215-10-watchdog-hardened` @ `e20b583f4` (commit `review(compute/20261213-10): independent review of hardened D.3c release watchdog`); REVIEW.md `d6db98f0…`; verdict **ACCEPT WITH MINORS** (M1 PID liveness lacks process start-time identity check; M2 driver-loss path untested; M3 sender interval up to 60 s / timeout up to 20 s unsafe if not using defaults; M4 full-wait/stalled-expiry test coverage partial; M5 cosmetic logging race/unused param). No blocking issue; launch wrapper must pass real wrapper+driver PIDs, use ~5 s interval / ≤5 s timeout, `9>&-`, Tailscale-only bind, token 0600, failed-heartbeat handling/G8-2, and Gate A SIGKILL wrapper and driver tests. |

## Evidence and hashes

Sealed `reports/20261215-10-r3-compute-items/evidence/`, manifest `SHA256SUMS` sha256
`d5775bfbe30a9a676f06a40d9a3ba18b8617bca1d4541bcaaca19a3469f9943a` (18 entries).
Required hashes for R4/coordinator:

| Item | Value |
|---|---|
| `audit_inclusive_projection_sha256` | `f13f1dc84af6ef4a7f3f468eaba4ab9091b3cb7d721e0bb8a0eda134773f3ec0` (`audit_inclusive_projection.json`; MD `0a881c20…`) |
| `watchdog_commit` | `8f137627efdddde2d6cda92ee493057310930830` |
| `watchdog_sha256` | `9f76088f9613c79dc5d02e80ef4b4049f66239b20e3616c08025f30401b38f05` |
| `heartbeat_sender_sha256` | `a0192dc408fd0225a8275b2308cb47a8f0e76469d78d800e4805459e8bd1568b` |
| Watchdog test file | `ce4c2fc737ea146fb1521fa1fa421821d9732314c4a40db45b7f9d05273943e7` |
| Matched suite receipt | `paper-compare.json` `261b254c07bf37b212dc3d111a95f958ff7c4be8b583c4934cdced0cd5e06865`; base log `d58fcb66…`; tip log `cfa4a596…` |
| Focused compare / log | `9dd4d388486554214aec4d77a29f2b244f979b3fb97bb981f2e374018da9b38b` / `8e9dfc2c…` |
| Review branch / REVIEW.md | `e20b583f4` / `d6db98f0a2e98e23c6d15becec61a1a3353f59e0c5fad690ad2c3d0579a151b1` |
| `proposer_pins.json` | `4a558b7bf7d7c1cc44da77b91f8af00f2bee1b7e951929df3212a917d91b3b90` |
| `production_driver_delta.json` / MD | `93122e7ee82b2c42e623b41cd1ba6189552f293a6b29d1195560316b59adfb25` / `da2a8bfc93853181d40868c307a27d633ca67aa1cae78142d6b5e5d5a7a29a2f` |

## Running, idle and blocked

- **Running (ours):** none. Job c finished and terminal overlay recorded; the finished tmux
  sessions b/c were closed; TASL-7 GPU idle, no proposer/lease/job. No job on Ada, deepthought
  or ETP.
- **Host issue:** TASL-2 SSH still unreachable (`ssh dowling@100.120.160.70` timed out at
  `2026-12-15T07:31Z`; no key/credential read); last verified state before outage was idle
  with preflights done. Next round must recheck before any TASL-2 work.
- **Blocked:** production D.3c waits on R4 pre-declaration (author four answers + Coordinator
  finalizing `audit_inclusive_projection_sha256`, `watchdog_commit/sha256`, proposer pins,
  driver delta) → Tier-E → coordinator signature → separate launch note. Production driver
  code is a subsequent pre-signature deliverable. `compute/20261213-13` Ada half remains
  blocked on unsigned budget-pilot declaration pins/accepted seed block/Local runner.
- **What happens next:** coordinator records watchdog hash/merge and R4 fields; routes fresh
  review/publication; issues production-driver implementation card after R4 acceptance. Next
  Compute round: fetch `origin/coord/coordinator`, reconcile new card; do not launch
  production without signed pre-declaration and separate launch note.

## Decided alone

Chose the TASL-7 CPU-only focused + matched-suite rerun root `…20261215c` for the hardened
tip after the old-tip suite reported environment-sensitive new IDs; preserved the failed
attempt; closed finished tmux sessions; used local read-only TASL-7 checks to re-verify the
proposer server/model/adapter hashes; kept all work off TASL-2 while SSH is unreachable; no
production launch, lease, proposer, model call, protected read or signed file/pin changed.
