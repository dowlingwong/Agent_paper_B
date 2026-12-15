# D.3c launch-binding addendum r10 — `d3c-smoke-20261213b` attempt 8, launch-08 (draft for Gate B)

**Task.** `compute/20261213-10`. **Stage.** `d3c_smoke`, engineering only.
**Signed note.** `D3C_SMOKE_AUTHORIZATION_20261213.md`, sha256 `519ff57ea324680a3dac75a616ebb6a9dddc000df178e8e8347bc03f5ffb0440`.
**Launch commit.** `4e023faf137e3ca1904e14f2b6714bc34e4a4b20`; harness `51c4a1695ad04b2a0bf87f3bc017d9ffffc59b09`.
**Independent review.** `review-20261213-d3c-combined-claude` @ `39ce780d16c0fc7e36ecdb82440dc0d4500576e4` (foreign-share tier-E ACCEPT `4e023faf`; conditions FS-1/FS-2/FS-3; driver `5fdb57445fe7dd15359174c0fe89b590a1e432aa27b6c9be334a5ace14082df5`, launcher `feb9e25097e7434d0c682d267d89ac37992700d6cf85c60cb89009182696622c`, watchdog `747f7cc8cbf7b488233fefc71f95d654445cd09ba03580e616eb8d6fcea38209`).
**Supersedes.** `D3C_SMOKE_LAUNCH_ADDENDUM_20261214H.md` (sha256 `7d67e94da9539fa9ae62d33a1330d6fde482dada09f82f9b768cc28c1919bff5`). The signed note, launch id, hardware class, A2/A3/A5 pins, dataset, start_code, worker_runtime and attempt-1..7 seals are unchanged.
**Status.** Draft for Gate B; not published. No worker lease, sidecar, campaign, proposer start, watchdog start or protected read is part of this preparation. `runtime-08.json` still carries the last TASL-7 proposer attestation (`4890f2b2…`, observed `2026-12-14T21:38:13Z`, copied as `proposer_attestation.launch08.draft.json`) only so the static/dry-walk checks can run; per the coordinator card the fresh proposer and watchdog start only after Gate B, so a fresh attestation/identity/adapter argv and the matching runtime-08/launch-08/addendum I re-bind are required before publication and launch. The draft attestation is valid until `2026-12-15T21:38:13Z`.

**Basis of this retry.** `launch-07` stopped at `2026-12-14T22:28:23Z` when the co-tenancy monitor saw a transient foreign compute process during A0/`mlgym_fmnist`/s79001 run `s012` (`count=1`, `memory_mib=890`; `STOP.json` `8ba0f774…`, seal `8529284d…`). 0/8 campaigns completed; the partial A0 campaign had 13 ok worker runs (s000–s012) and 12 ledger rows. Engineering only, no outcome; no OOM in our scopes; proposer released `2026-12-14T22:55:23Z`. All earlier attempts 1..6 remain bound in `prior-attempts-v8.json`; attempt 7 is added with its paper commit `c4a3a538d4accf47fe0251a0c954635ed9ed3747` and preserved seal.

**Foreign-share rule fix (driver `5fdb57445fe7dd15359174c0fe89b590a1e432aa27b6c9be334a5ace14082df5` at `4e023faf137e3ca1904e14f2b6714bc34e4a4b20`).** A mid-run foreign compute process is now recorded (sample index/time, count, memory, unknown-memory count), the run and campaign are marked `card_to_itself = false`, and the campaign continues. STOP remains for the signed/R1-CARD-SHARE infrastructure losses (foreign process together with timeout/OOM, kill, reset, lost connection) and for 3 failed monitor samples; the admission rule stays zero foreign processes at admission and at each campaign end. This withdraws `R1-D3C-MONITOR-RETRY`'s stop-on-any-foreign-process rule, as recorded in published PLAN §10 15 Dec (a) `R1-D3C-FOREIGN-SHARE`. Driver supersession chain: `d44cb10f…` → `83d68cce…` (`R1-D3C-DRIVER-SUPERSESSION`) → `95aeb575…` (`R1-D3C-PIN-SUPERSESSION-2`) → `c03b6dd9…` (`R1-D3C-ROUTE1-SUPERSESSION`) → `a2228957…` (`R1-D3C-MONITOR-RETRY`) → `5fdb57445fe7dd15359174c0fe89b590a1e432aa27b6c9be334a5ace14082df5` (`R1-D3C-FOREIGN-SHARE`). Harness, sidecar launcher, runner and all other pins are unchanged from launch-07.

**Proposer auto-release watchdog (FS-2).** As immutable TASL-7 launch machinery, bound in `runtime-08.json` under `proposer_release_watchdog` and staged at `launch-binding/launch08/d3c_proposer_release_watchdog.py` (copied to `/home/dowling/r1_tracks/d3c_proposer_20261215a/runtime/d3c_proposer_release_watchdog.py` before the G8-1 rebind): sha256 `747f7cc8cbf7b488233fefc71f95d654445cd09ba03580e616eb8d6fcea38209`; argv `["python3", "/home/dowling/r1_tracks/d3c_proposer_20261215a/runtime/d3c_proposer_release_watchdog.py", "--proposer-dir", "/home/dowling/r1_tracks/d3c_proposer_20261215a/proposer", "--lease", "/home/dowling/r1_locks/gpu0.lock", "--bind", "100.106.74.51", "--port", "8097", "--token-file", "/home/dowling/r1_tracks/d3c_proposer_20261215a/proposer/release-token.txt"]`; it binds `100.106.74.51:8097` and serves `GET /health` at `http://100.106.74.51:8097/health` and token-protected `POST /release` at `http://100.106.74.51:8097/release`. `run-launch-08.sh` installs an `EXIT` trap plus `INT`/`TERM`/`HUP` traps that POST `/release` with the `X-D3C-Release-Token` header on any driver exit and preserve the driver's exit code; the token value is never written into any bound file (TASL-7 token file `/home/dowling/r1_tracks/d3c_proposer_20261215a/proposer/release-token.txt`, host copy for the wrapper `/home/dowling/r1_tracks/d3c_smoke_20261213a/runtime/d3c-proposer-release-token.launch08.txt`, both mode 0600, created only at G8-1). Draft Gate A verifies the bound hash, argv and wrapper trap statically; the final Gate A after G8-1 shows the watchdog armed via its `GET /health`.

**Pin supersession chains (Gate B rule).** `pin_supersessions` records the chains starting at the signed note values:
`sidecar`: `ac192057befe2d2ebf10f6af03e02ab121bc35cdcb901f18b1fc248de0106857` → `d62fa66a0885fd25458c41353fc7c4ef1f55115dfce509a3868a415f52dd5851` (row `R1-D3C-PIN-SUPERSESSION-2`) → `feb9e25097e7434d0c682d267d89ac37992700d6cf85c60cb89009182696622c` (row `R1-D3C-ROUTE1-SUPERSESSION`);
`harness_commit`: `100dd560a3819853aebe2d366eca581e0bd3014a` → `51c4a1695ad04b2a0bf87f3bc017d9ffffc59b09` (row `R1-D3C-ROUTE1-SUPERSESSION`).
Both chains are unchanged from addendum H and end at the launch spec values.

**Preparation receipts at the launch commit.** Fresh clean checkouts at `4e023faf137e3ca1904e14f2b6714bc34e4a4b20` (tree `4661f1794054883892e3ae458dbd5d5f8e077c9a`) and `51c4a1695ad04b2a0bf87f3bc017d9ffffc59b09` (tree `932aabe52a243091b8e284d0622c6fb8e632e849`) on TASL-2. Final-fixture receipt regenerated by `tools/d3c_final_fixture_receipt.py --launch-spec` at `4e023faf137e3ca1904e14f2b6714bc34e4a4b20` on harness `51c4a1695ad04b2a0bf87f3bc017d9ffffc59b09` (sha256 `b99e3a30af4c7a783be8fd898e92a71e29d20fe6f8fa005408b8caee577f412c`); launch-fixture receipt rebuilt offline from the launch spec/runtime (sha256 `b5e55caedbfea2eb60a09ed1f7e9ec236b8e60b02b6345a24d90d3e285ceb31d`); matched full-suite receipt from paper base `8d7b1a3ebfb9b378a9dc4f162754dc1f9419c9e4` / tip `4e023faf137e3ca1904e14f2b6714bc34e4a4b20` has 0 new FAILED/ERROR ids after the documented FS-1 one-id flake exclusion and the missing base M9 race ID (sha256 `8d269e1462e6a20b817542eb7db49f924a8f3023b73a6b603a065c63a8bd0e3b`); focused lanes passed with zero skips. The checkouts `launch-08/paper` and `launch-08/harness` are clean and detached at those commits. No worker lease, GPU worker, sidecar start, campaign or protected read was used.

**History.** `launch-01` (`f65d58a1…`, seal `a1f287e1…`), `launch-02` (`5a3cadd6…`, seal `9b26a1f3…`), `launch-03` (`6c86e2f7…`, seal `19b6a505…`) on `e277cf48…`; `launch-04c` (`a22eb8f5…`, seal `5408cb73…`) and `launch-05` (`b9fa746f…`, seal `9e39a4d9…`) on `c2bdf9aa…`; `launch-06` (`dc68f287…`, seal `4445c19b…`) on `d50ef40e…`; `launch-07` (`8ba0f774…`, seal `8529284d…`) on `c4a3a538d4accf47fe0251a0c954635ed9ed3747` are bound in `prior-attempts-v8.json`. The `launch-04` and `launch-04b` preparations stopped before any attempt root was created and are not prior attempts.

**Final binding.** The launch spec is `e0a74e78979f756b8ea5240a9c194946430b7986c3afaf4227e566cb2e5cceac` (attempt 8, root `launch-08`); the runtime is `6952c2c52070e16746645a7e68615b33c87432f3cbeddab9ce014490dcf68cc1`. The sidecar command names `launch-08.json`, `runtime-08.json`, the fresh `…-launch-08.json` intent, the clean `launch-08/paper` at `4e023faf137e3ca1904e14f2b6714bc34e4a4b20`, the accepted launcher `feb9e25097e7434d0c682d267d89ac37992700d6cf85c60cb89009182696622c` and a fresh ownership token. The fixed pins are `paper_file_pins_sha256` `d411440fcee4f836ffc5cc4b0c5b65b8cfea4f8a46fa71711cf30677970e145b` and `harness_file_pins_sha256` `9b389949e9c219824cc0ecd06b17045a84c7073be7a4d918c9162fdbb810194d`.

```json
{
 "driver_sha256": "5fdb57445fe7dd15359174c0fe89b590a1e432aa27b6c9be334a5ace14082df5",
 "final_fixture_receipt_path": "/home/dowling/r1_tracks/d3c_smoke_20261213a/launch-binding/launch08/final-fixture-receipt.json",
 "final_fixture_receipt_sha256": "b99e3a30af4c7a783be8fd898e92a71e29d20fe6f8fa005408b8caee577f412c",
 "harness_file_pins_sha256": "9b389949e9c219824cc0ecd06b17045a84c7073be7a4d918c9162fdbb810194d",
 "independent_review_commit": "39ce780d16c0fc7e36ecdb82440dc0d4500576e4",
 "launch_fixture_receipt_path": "/home/dowling/r1_tracks/d3c_smoke_20261213a/launch-binding/launch08/launch-fixture-receipt.json",
 "launch_fixture_receipt_sha256": "b5e55caedbfea2eb60a09ed1f7e9ec236b8e60b02b6345a24d90d3e285ceb31d",
 "launch_id_and_fresh_attempt_root": "d3c-smoke-20261213b:/home/dowling/r1_tracks/d3c_smoke_20261213a/attempts/d3c-smoke-20261213b/launch-08",
 "launch_spec_sha256": "e0a74e78979f756b8ea5240a9c194946430b7986c3afaf4227e566cb2e5cceac",
 "matched_suite_receipt_path": "/home/dowling/r1_tracks/d3c_smoke_20261213a/launch-binding/launch08/matched-suite.json",
 "matched_suite_receipt_sha256": "8d269e1462e6a20b817542eb7db49f924a8f3023b73a6b603a065c63a8bd0e3b",
 "note_sha256": "519ff57ea324680a3dac75a616ebb6a9dddc000df178e8e8347bc03f5ffb0440",
 "paper_file_pins_sha256": "d411440fcee4f836ffc5cc4b0c5b65b8cfea4f8a46fa71711cf30677970e145b",
 "pin_supersessions": {
  "harness_commit": [
   {
    "from_sha256": "100dd560a3819853aebe2d366eca581e0bd3014a",
    "plan_row": "R1-D3C-ROUTE1-SUPERSESSION",
    "to_sha256": "51c4a1695ad04b2a0bf87f3bc017d9ffffc59b09"
   }
  ],
  "sidecar": [
   {
    "from_sha256": "ac192057befe2d2ebf10f6af03e02ab121bc35cdcb901f18b1fc248de0106857",
    "plan_row": "R1-D3C-PIN-SUPERSESSION-2",
    "to_sha256": "d62fa66a0885fd25458c41353fc7c4ef1f55115dfce509a3868a415f52dd5851"
   },
   {
    "from_sha256": "d62fa66a0885fd25458c41353fc7c4ef1f55115dfce509a3868a415f52dd5851",
    "plan_row": "R1-D3C-ROUTE1-SUPERSESSION",
    "to_sha256": "feb9e25097e7434d0c682d267d89ac37992700d6cf85c60cb89009182696622c"
   }
  ]
 },
 "prior_attempts_path": "/home/dowling/r1_tracks/d3c_smoke_20261213a/launch-binding/launch08/prior-attempts-v8.json",
 "prior_attempts_sha256": "bfc53b0e2e88740caa5e662d80bbccce21b01bc966c710b27be6af2f554b87a9",
 "schema": "r1_d3c_launch_binding/v1",
 "snapshot_policy_path": "/home/dowling/r1_tracks/d3c_smoke_20261213a/launch-binding/launch08/snapshot-policy.json",
 "snapshot_policy_sha256": "cf5a3d383edc08243e63a86901a9d65abf1632ec8b75f1bd9a8c55df785f19d9"
}
```
