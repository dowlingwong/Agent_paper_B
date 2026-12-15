# `compute/20261213-10` — launch-08 preparation stage 2: draft binding + Gate A PASS, ready for Gate B

**Task.** `compute/20261213-10` (D.3c engineering smoke), coordinator card on
`origin/coord/coordinator` `465c5879cb9a794b2ce9d9488e24d1fb036e8b4c` ("15 Dec ~02:15 — FS-1 PASS;
4e023faf merged + R1-D3C-FOREIGN-SHARE published; continue launch-08"), following the published
`R1-D3C-FOREIGN-SHARE` row on `origin/main` `3d8859fe2c6c1e3aef35e20c29a3eab3d0849847`.
Engineering only; no lease, proposer, watchdog process, sidecar, GPU worker, model call, campaign
or protected read.

**Base SHAs at round start.** `origin/main` `3d8859fe2c6c1e3aef35e20c29a3eab3d0849847`;
`origin/coord/coordinator` `465c5879cb9a794b2ce9d9488e24d1fb036e8b4c`;
`origin/coord/compute` `fe2f8489eea3b03f3b006665ac24b9f8827798a6`; planning revision
`origin/codex/paper-bc-restart-dec13` `d24a0159efe51d4ca382e2299a9fb592050d93fa`.
Deliverable/launch commit (published, unchanged): `4e023faf137e3ca1904e14f2b6714bc34e4a4b20`
(tree `4661f1794054883892e3ae458dbd5d5f8e077c9a`); harness
`51c4a1695ad04b2a0bf87f3bc017d9ffffc59b09` (tree `932aabe52a243091b8e284d0622c6fb8e632e849`).
Assigned worktree and its staged changes were left untouched; this report and evidence are on the
clean task branch `compute-report-20261215-10-launch08-prep2`.

**Next action stated before work.** Finish launch-08 prep with FS-2 (watchdog hash/argv bound,
wrapper EXIT/signal release trap, full 4-arm rehearsal) and report the draft binding + Gate A
hashes for the coordinator's Gate B. Do not start a proposer, watchdog, lease or launch before
Gate B and the published addendum I/go line.

## Result (five lines)

- **Launch-08 scopes created on TASL-2 (no lease, no GPU job).** Worker scope
  `d3c-smoke-worker-launch08-20261215a.scope` (`memory.max` `8589934592`, `memory.swap.max` `0`,
  cgroup `/sys/fs/cgroup/user.slice/user-1008.slice/user@1008.service/app.slice/d3c-smoke-worker-launch08-20261215a.scope`);
  driver scope `d3c-smoke-launch08-driver-20261215a.scope` with `tmux -L d3c-l08` main pane pid
  `3362352` verified in the driver cgroup. Scope record copied to evidence (`scope-record.txt`).
- **One preparation attempt failed before Gate A and is preserved; attempt c succeeded.**
  Attempt b (`d3c-launch08-prep-20261215b`) stopped in the local builder's assertion
  `len(prior-attempts-v7.attempts) == 7` (it is 6 attempts, current 7) before any gate; root
  `/home/dowling/r1_tracks/d3c_launch08_prep_20261215b`, `prep2.exit=2`, and partial binding dir
  `/home/dowling/r1_tracks/d3c_smoke_20261213a/launch-binding/launch08-failed-prep-b-20261215`
  are preserved untouched. Attempt c (`d3c-launch08-prep-20261215c`, script sha256
  `72527333…`, builder `a9067fdb…`) finished `DONE 2026-12-15T01:22:41Z` with `gate_rc=0`.
- **Draft launch-08 binding complete (FS-2 watchdog bound; wrapper EXIT/signal trap).**
  `prior-attempts-v8.json` covers attempts 1..7 (adds launch-07 STOP `8ba0f774…`, seal
  `8529284d…`, paper commit `c4a3a538…`); `runtime-08.json` binds the clean `launch-08/paper` and
  `launch-08/harness`, the new scopes, the launcher, and
  `proposer_release_watchdog` (sha256 `747f7cc8…`, planned TASL-7 path
  `/home/dowling/r1_tracks/d3c_proposer_20261215a/runtime/d3c_proposer_release_watchdog.py`, argv
  `python3 … --proposer-dir /home/dowling/r1_tracks/d3c_proposer_20261215a/proposer --lease
  /home/dowling/r1_locks/gpu0.lock --bind 100.106.74.51 --port 8097 --token-file
  /home/dowling/r1_tracks/d3c_proposer_20261215a/proposer/release-token.txt`, health
  `http://100.106.74.51:8097/health`, release `http://100.106.74.51:8097/release`,
  `token_in_bound_files=false`). `run-launch-08.sh` installs `EXIT` + `INT`/`TERM`/`HUP` traps
  that POST `/release` with `X-D3C-Release-Token` on any driver exit and preserve the driver rc.
  The draft keeps the launch-07 TASL-7 attestation (`4890f2b2…`, observed
  `2026-12-14T21:38:13Z`) only for static checks; fresh proposer + live watchdog + G8-1 re-bind
  follow Gate B.
- **Draft Gate A PASS, exit `0` (01:22:26–01:22:40Z, inside launch-08 driver scope).** Static walk
  PASS (bindings, file pins, final/launch fixtures, preconditions `PASS campaigns 8`, prior
  attempts `[1..7]`, watchdog hash/argv + wrapper trap static, `OUT_ROOT_ABSENT True`); driver
  dry walk PASS (same plus `validate_bindings`, `validate_runtime_files`, launch fixture call
  index 21, worker cgroup 8 GiB/swap 0, draft `LIVE_PROPOSER_CHECKED False`); fork+join probe
  PASS (child joined `…/ar_probe-launch08_…`, removed); full 4-arm value-free stub rehearsal PASS
  (A0/A2/A3/A5 × seeds 79001/79002 all `PRE_WORKER_SETUP_PASS`, tampered-data refusal PASS,
  extra-symlink refusal PASS, seal rc 0); wrapper trap check PASS (`bash -n`, dummy-server
  dynamic exits rc 0, rc 7 and SIGTERM→143 preserved with 3 token-authenticated `POST /release`);
  watchdog binding static PASS. **Live watchdog armed (`GET /health`) is intentionally not
  checked in the draft** because no proposer/watchdog may start before Gate B; the final Gate A
  after G8-1 sets `D3C_GATE_A_LIVE=1` and must show `GET /health` armed plus the 0600 token
  files. No lease, sidecar, GPU worker, model call, campaign or protected read was used.
- **Review verdict: none yet on this draft; Gate B requested/pending.** The published tier-E
  review `39ce780d…` accepted driver `4e023faf` with FS-1..FS-3; the draft addresses FS-2
  binding/trap and FS-1/matched-suite exclusions are carried in `matched-suite.json` (sha256
  `8d269e14…`: observed new FS-1 flake excluded; missing base M9 race ID; zero new after
  exclusion). TASL-2 GPU idle (402 MiB, no compute apps), attempt root `launch-08` absent;
  TASL-7 GPU idle (48 MiB, no compute apps, no tmux/lease); no other Paper B job running.

## Draft hashes for Gate B

| Item | Value / sha256 |
|---|---|
| launch commit / tree | `4e023faf137e3ca1904e14f2b6714bc34e4a4b20` / `4661f1794054883892e3ae458dbd5d5f8e077c9a` |
| harness / tree | `51c4a1695ad04b2a0bf87f3bc017d9ffffc59b09` / `932aabe52a243091b8e284d0622c6fb8e632e849` |
| independent review (tier-E) | `39ce780d16c0fc7e36ecdb82440dc0d4500576e4` |
| driver / runner / sidecar | `5fdb5744…` / `01dbac13…` / `feb9e250…` |
| watchdog `d3c_proposer_release_watchdog.py` | `747f7cc8cbf7b488233fefc71f95d654445cd09ba03580e616eb8d6fcea38209` |
| addendum I draft `ADDENDUM_D3C_20261215I.md` | `ee47d9d5218d43c6d72fc6cffb38f879c69145af85ff1cb456beafbea153a1f3` |
| runtime-08 | `6952c2c52070e16746645a7e68615b33c87432f3cbeddab9ce014490dcf68cc1` |
| launch-08 spec | `e0a74e78979f756b8ea5240a9c194946430b7986c3afaf4227e566cb2e5cceac` |
| prior-attempts-v8 | `bfc53b0e2e88740caa5e662d80bbccce21b01bc966c710b27be6af2f554b87a9` |
| run-launch-08.sh | `5d8a8a9e78ac56bd8f6d58918da93c852305ef80cba677d3d86c3f68afaa49d7` |
| final-fixture receipt | `b99e3a30af4c7a783be8fd898e92a71e29d20fe6f8fa005408b8caee577f412c` |
| launch-fixture receipt | `b5e55caedbfea2eb60a09ed1f7e9ec236b8e60b02b6345a24d90d3e285ceb31d` |
| matched-suite receipt | `8d269e1462e6a20b817542eb7db49f924a8f3023b73a6b603a065c63a8bd0e3b` |
| snapshot policy | `cf5a3d383edc08243e63a86901a9d65abf1632ec8b75f1bd9a8c55df785f19d9` |
| paper file-pins map | `d411440fcee4f836ffc5cc4b0c5b65b8cfea4f8a46fa71711cf30677970e145b` |
| harness file-pins map | `9b389949e9c219824cc0ecd06b17045a84c7073be7a4d918c9162fdbb810194d` |
| `static_walk_08.py` / `gate_a_dry_08.py` | `bf912b0c…` / `0826e0d8…` |
| `run-gate-a-08.sh` / `probe_join_08.py` | `4865adf1…` / `8805f611…` |
| `wrapper_trap_check_08.py` / `watchdog_check_08.py` | `f7a5b811…` / `32554fbd…` |
| `rehearse_arms_08.py` / `rehearsal-env.json` | `21aee14d…` / `573a3ce7…` |
| `BUILD_SUMMARY.json` | `1c3c98db479dd941c89b227a7b83e9ed0fca354c59e5e7f7b23abcecfae55014` |
| `gate-a-08.txt` / `gate-a-08.exit` | `293deff0…` / `9a271f2a…` |
| `gate-a-dry-08.json` | `3a964bc451d738234dfac013b3a534925504b90cf244fe1ae7cda841c07b4058` |
| `gate-a-wrapper-trap-08.json` | `e09406388d03221bd633552447a1a10205b5e632c4cd8c18317dc202b21da387` |
| `gate-a-watchdog-08.json` | `5b3748d8a7b94ed075f38df8ffb486f48ab82891e9dc3eb7372279fca9c63a6c` |
| `rehearsal-summary.json` / `rehearsal/SHA256SUMS` | `e09fd1ed…` / `0d2f1b5e…` |
| prep c `prep-SHA256SUMS` / `DONE` | `a8f1fc73…` / `e693220e…` |
| evidence dir `SHA256SUMS` | `5c75af41b9b1b4688d190e2b7170748e0607aff96beb801b067ca75970436305` |

`launch-fixture-receipt.json` hash equals the launch-07 value `b5e55cae…` because the fixed
launch fixture depends only on the pinned E1 record call 21, sigma and A5 digest, not on the
attempt number/paths; it was regenerated offline against `launch-08.json`/`runtime-08.json`.

## Journal and remote state

| Key | Host | State |
|---|---|---|
| `d3c-launch08-prep-20261215b` | TASL-2 | **STOP terminal** exit 2 before Gate A (builder assertion); root `/home/dowling/r1_tracks/d3c_launch08_prep_20261215b` and `launch-binding/launch08-failed-prep-b-20261215` preserved; tmux `-L d3c-l08` window `prep2` pane `%1` holds `sleep 86400` anchor |
| `d3c-launch08-prep-20261215c` | TASL-2 | **DONE** `2026-12-15T01:22:41Z` `gate_rc=0`; root `/home/dowling/r1_tracks/d3c_launch08_prep_20261215c`; tmux `-L d3c-l08` window `prep3` pane `%2` holds `sleep 86400` anchor |
| scopes (infrastructure) | TASL-2 | `d3c-smoke-worker-launch08-20261215a.scope` and `d3c-smoke-launch08-driver-20261215a.scope` active; `tmux -L d3c-l08` main pane `%0` pid `3362352` |

Intent recorded before submission; attempt c `submitted` recorded with remote ID; the missed
`submitted` recording for attempt b was reconciled to its actual remote root/script hash
(`aba3777c…`) and terminal exit 2. No duplicate remote work; no active job on TASL-2/TASL-7.

## What happens next / round state

1. **Coordinator Gate B** on addendum I draft `ee47d9d5…`, `runtime-08.json` `6952c2c5…`,
   `launch-08.json` `e0a74e78…`, `run-launch-08.sh` `5d8a8a9e…` (watchdog binding + trap logic)
   and the full 4-arm rehearsal seal `0d2f1b5e…`. Do not launch before Gate B and publish.
2. **After Gate B accept (G8-1):** start a fresh TASL-7 proposer under `gpu0.lock` + adapter and the
   bound watchdog `747f7cc8…` with argv in `runtime-08.json` on `100.106.74.51:8097`; create
   0600 token files on TASL-7 and TASL-2 (token value never in any bound file); copy the watchdog
   to `/home/dowling/r1_tracks/d3c_proposer_20261215a/runtime/`; re-bind only proposer-derived
   fields in `runtime-08`/`launch-08`/addendum I and regenerate the wrapper/Gate A scripts;
   run final Gate A with `D3C_GATE_A_LIVE=1` (static, dry walk with live proposer, probe,
   wrapper trap, watchdog live `GET /health`, token files 0600; draft rehearsal seal reverified
   because non-proposer bytes are unchanged). Report final hashes for diff-only Gate B.
3. **Then coordinator publishes addendum I + writes "D.3c launch-08 go".** Copy published bytes
   to host, verify, set `ADD_SHA`, rerun Gate A on published bytes (any failure STOP, no lease),
   then run `run-launch-08.sh` ONCE from `tmux -L d3c-l08` main pane inside the launch-08 driver
   scope with the worker scope alive; wrapper trap releases the TASL-7 proposer via watchdog on
   any driver exit and preserves rc. Report per-campaign worker successes/durations, GPU-h,
   charges, tokens, call/run, peak memory, foreign-process `card_to_itself` records, release
   record and any STOP.
4. **Current idle/blockers:** Compute has no other runnable card this round; launch-08 launch is
   blocked on coordinator Gate B and then the fresh-proposer/G8-1 go; `compute/20261213-13`
   remains blocked on declaration pins/runner/seed block (not runnable in this round). Next round
   should check for a new coordinator card / `origin/main` addendum I publication and inspect
   keys `d3c-launch08-prep-20261215c` (DONE) and the preserved failed attempt b.

**Decided alone:** chose watchdog bind `100.106.74.51:8097`, fixed fresh-proposer root name
`d3c_proposer_20261215a` for G8-1 binding, separate TASL-7/TASL-2 0600 token file paths, and
started prep attempt c after preserving attempt b's failed root and partial binding directory.
