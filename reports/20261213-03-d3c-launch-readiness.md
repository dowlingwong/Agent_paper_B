# Compute 20261213-03 — D.3c engineering-smoke launch readiness (no launch)

**Task ID.** `compute/20261213-03` — D.3c engineering smoke: launch readiness
WITHOUT launch (engineering, read-mostly). Parent card
`compute/20261210-02`; combined review
`review-20261213-d3c-combined-claude` (`90b3197e`, diff check `e06a6d6f`).

**Base.** `origin/coord/compute` `3ffd580ca25a64aea89df784c8c176f1d5aa77a3`
(report 276); queue `origin/coord/coordinator` `9fb6e2b039bdda2a215b1eb5c803b62fbc03247a`
(at delivery; `AUTHOR.md` item 2 now marks the D.3c smoke signature READY,
but the author has not yet given it); published `origin/main`
`9e44891ca0d98675095dc4ad465e47160c8616fe`. Planning revision `d24a0159` is
already merged into `main` (`66cd5088`), so the published and planning copies
of the plans, runbook and `BATCH_EXECUTION.md` agree byte for byte.

**Delivery branch.** `compute-20261213-03-d3c-readiness`, from
`origin/coord/compute` `3ffd580c`. The evidence commit is the parent of the
commit that adds this report; `git log -1` on the branch gives the exact tip.

## Result (five lines)

- **Readiness is prepared, but the smoke is not launchable today.** The launch
  bases are staged and verified on both TASL hosts; all checked code, spec,
  arms-frozen, A2-constant and A5-base pins match; the static fixture lane
  passes on the staged host.
- **Two concrete blockers remain, both outside this card's authority to
  clear:** (1) the frozen A3/A5 artefact root is not on TASL-2 (it exists and
  rehashes on Ada); (2) TASL-7's proposer card is occupied by another user's
  12,454 MiB process, leaving 11,561 MiB free against a 19,598,489,952-byte
  GGUF. No lease was taken.
- **Placement is therefore unchanged:** TASL-2 worker + Q6(a) A5 sidecar
  (card empty, 23,654 MiB free, all five leases free), TASL-7 proposer once
  its card fits. Ada has no card with zero foreign processes, so it is not a
  Q6(a) substitute.
- **M8 and M9 are written as executable procedures** (`evidence/m8_gpu_hours.md`,
  `evidence/m9_prelaunch.md`), and a coordinator launch-card draft is in
  `LAUNCH_CARD_DRAFT.md`. No smoke, campaign, lease, server, model call,
  scheduler job or tmux session was started; the Compute journal gained no
  event.
- **Tests.** Static fixture lane on TASL-2 against harness `0af0a49c`:
  **`5 passed in 0.35s`**. Harness/import smoke on the staged tree: PASS.
  The full `r1/tests` suite was not run (readiness has no code change); M9
  specifies the exact base/tip run. Independent review verdict is recorded in
  `## Independent review` below.

## Host and card readiness (inventory vs observed)

Captured `2026-12-13T04:47–05:02Z`; raw output in
`evidence/host_inventory.txt`.

| Host / card | Inventory | Observed at readiness | Verdict |
|---|---|---|---|
| TASL-2 `GPU-4d623e76-7587-ee15-a633-46f60d220d94` | RTX 4090, 24,564 MiB, driver `580.196.11`, 32 CPUs, 62 GiB, 290 GiB free | 394 MiB used, **0 %**, **no compute app**, `max_foreign_processes=0` satisfiable; all five leases free; no tmux | **Worker + sidecar candidate: READY** |
| TASL-7 `GPU-ab72fb4a-f3de-6e37-f03b-4b92654babb1` | RTX 4090, 24,564 MiB, driver `580.196.07`, 24 CPUs, 62 GiB, 402 GiB free | 12,512 MiB used, **11,561 MiB free**, one foreign app (`tianyu`, 12,454 MiB); leases free | **Proposer candidate: BLOCKED by occupancy** |
| Ada cards 0–7 | 8 × RTX 6000 Ada 48 GB, driver `545.23.08`, 96 CPUs, 503 GiB | every card has foreign compute: free 34,696–45,716 MiB; cards 0,1,6,7 at 84–100 % | **No Q6(a) candidate (`max_foreign_processes=0` fails)** |
| HTCondor | no GPU device name advertised at capture | `condor_q -submitter dwong` 0; one foreign job `760341.0` running | no Paper B queue entry |

**Proposer path.** TASL-2 and TASL-7 are in different Tailscale views. From
TASL-2 the shared-node name is `100.106.74.50` and TCP/22 reaches TASL-7; the
native address `100.106.74.51` is unreachable from TASL-2. Use
`http://100.106.74.50:8095` as the proposer `base_url` and bind that in the
runtime. Port 8095 is closed now because no proposer is running.

**Clock condition.** TASL-2 is not NTP-synchronised and read about **+43 s**
against the Mac/TASL-7 at capture; TASL-7 is synchronised. This is inside the
driver's 5-minute future-skew tolerance but must be re-checked at launch and
is recorded as a condition, not a PASS.

## Staging

Raw output in `evidence/staged_checkouts.txt` and `evidence/pin_hashes.txt`.

| Item | TASL-2 | TASL-7 |
|---|---|---|
| root | `/home/dowling/r1_tracks/d3c_smoke_20261213a` | same path |
| paper `8d7b1a3e` / tree `671e3c26` | present, detached, clean, 0 dirty | present, detached, clean, 0 dirty |
| harness `100dd560` / tree `43d9078b` | present, detached, clean, 0 dirty | present, detached, clean, 0 dirty |
| static-lane harness `0af0a49c` | present, clean (`harness_static`) | not needed |
| size | 546 MB | 544 MB |

A read-only import smoke created 12 `__pycache__` directories under
`paper/r1` and `harness/src`; they were moved (not deleted) to
`_to_delete/import-pycache-20261213`, zero remain, and `git status` stayed
empty. Launch uses `PYTHONDONTWRITEBYTECODE=1` and a fresh checkout.

## Pin checks

At the staged paper base, these match the PUBLISHED expected values exactly:

| Group | Result |
|---|---|
| Smoke specification | `7db7efe3…` |
| `DEPLOYMENT_PINS.json` | `8f507a54…` |
| Arms-frozen record | `4818c70b…` |
| A1/A2 constants | `6cb2199b…` |
| 13 module hashes in predeclaration §3.3 | all match (`d3c_features`, `d3c_namespaces`, `d3c_outcome`, `d3c_sidecar`, `d3c_runner` `6cdd7e86…`, `d3c_audit`, `d3c_placement`, `d3c_tree`, `g5_features`, `prior_model`, `d3_sidecar`, `serve`, `d3/learned`) |
| Fixture manifest at base | `bcc3a240…` |

The launch units are not in the base and must come from the X3/S3 merge; their
reviewed hashes are `d3c_control.py` `9fe873d4…`, `d3c_runner.py`
`e71b2948…`, fixture `SHA256SUMS` `8b1840a5…`, `d3c_smoke.py` at X3 tip
`d44cb10f…`, and the final smoke draft `62a9431d…` on
`coord-20261213-d3c-smoke-draft-final` `3d008a85` (it supersedes X2
`56ccbbe5…` by filling the driver pin `d44cb10f…` at X3 tip `3388f747…`).
The coordinator's launch commit must carry exactly those bytes plus the S3
tool and the allowed docs additions.

## Model / sidecar digests

| Item | Check | State |
|---|---|---|
| Proposer GGUF (TASL-7) | `2959c1b0…`, 19,598,489,952 bytes | **present, matches** |
| `llama-server` (TASL-7) | `646caa00…` | present; binary/args still to bind in the runtime |
| A5 base (TASL-2) | all 13 files match `DEPLOYMENT_PINS.json` (`config`, tokenizers, both safetensors, index, …) | **present, 13/13 match** |
| A5 host config (TASL-2) | `bb0c7251…` | present |
| A3 model + calibration (TASL-2) | `0f54e1ae…`, `dcc60720…` | **absent on TASL-2** |
| A5 checkpoint tree + calibration (TASL-2) | manifest `395c313d…`, heads `df9271c8…`, adapter `6783cfd2…`, temperature `51dc1879…` | **absent on TASL-2** |
| Ada source for the frozen root | all six A3/A5 hashes above rehash; root 1.4 GB | **source READY** |

The runtime's `a3_artifacts` / `a5_artifacts` root must therefore be staged on
TASL-2 before the live sidecar. The minimal non-sealed subset is the A3 `A3/`
directory, the A5 `attempt-02/stage_s/best/` tree, its
`calibrated/temperature.json`, and
`docs/r1/reports/trackp_p4_arm_pins_20261207/full/kev-4b.json`; the sealed
`a5-predict-only/` tables are not needed for serving and must not be copied
without a separate decision. Copy source:
`ada:/data1/zli538/paperb_arms_frozen_20261208/artefacts` (read-only verified).

## M8 / M9 / launch card

- **M8** (`evidence/m8_gpu_hours.md`): worker held time from the sealed
  terminal record's `lease_held_seconds`; proposer held time from an external
  `flock` holder writing `proposer/gpu-lease.json`; cumulative two-card sum
  against the 6.2 GPU-h reporting threshold; 60 s `nvidia-smi` CSVs are
  descriptive only.
- **M9** (`evidence/m9_prelaunch.md`): exact final-fixture command and expected
  fields, exact base/tip matched-suite command, FAILED/ERROR comparison, the
  five focused checks (the fixture check has a static and a launch lane), the
  `d3c_s2_matched_full_suite/v1` receipt fields, and STOP conditions.
- **Launch card draft** (`LAUNCH_CARD_DRAFT.md`): pins, placement, roster,
  pre-launch gates, stop rules and required smoke-report contents.

## Tests and rehearsal

| Check | Command / environment | Result |
|---|---|---|
| Static fixture lane | `pytest -q -p no:cacheprovider -rfE r1/tests/test_d3c_fixed_smoke_fixture.py`, `AR_HARNESS_ROOT=harness_static@0af0a49c`, torch312 | **5 passed in 0.35s** |
| Harness import smoke | import `campaign_v2_diff`, `manager_v2_diff`, `node_template`, `runner` from `harness@100dd560`; import base `d3c_runner`, `d3c_placement`, `d3c_sidecar` | PASS |
| Full `r1/tests` base/tip | not run here; exact procedure is M9 §B | deferred to launch |

No code was changed, so no suite comparison against a base applies to this
readiness deliverable. The static lane is synthetic and reads no protected
partition.

## Blockers and next actions

| Blocker | Owner | Next action |
|---|---|---|
| A3/A5 frozen artefacts absent on TASL-2 | Compute (launch prep) | copy the minimal non-sealed subset from Ada, rehash 6/6, record paths/hashes in the launch binding; a separate decision is needed before copying any `a5-predict-only/` content |
| TASL-7 proposer card occupied (11,561 MiB free vs 19.6 GB GGUF) | Compute / host availability | wait for the foreign process to end (R1-NO-TIMEOUT); do not edit the request, do not move the signed placement without a re-issued note |
| Author smoke signature + coordinator launch binding | Author / Coordinator | sign the final draft `62a9431d` (`3d008a85`), build `L` from X3 + S3 + final draft, publish the addendum; then issue the launch card |
| X3 diff check / Local delivery | Coordinator / Local | confirm `3388f747` is the reviewed X3 fix and rebound into `L` |
| TASL-2 NTP not synchronised (+43 s) | Compute | re-check at launch; fix only by an operator action outside the signed run if the skew grows |

## Decided alone

Chose the separate `/home/dowling/r1_tracks/d3c_smoke_20261213a` staging root
rather than reusing any release, G.1b/G.5 or earlier D.3c checkout; cloned
only the two base commits and the static-lane harness; ran a CPU-only import
and static-fixture rehearsal; moved generated bytecode to `_to_delete` rather
than deleting it; did not stage the protected model artefacts or copy any
sealed table; took no lease, started no server and submitted nothing.

## What the next round should check

1. `origin/coord/coordinator` `STATE.md`: does `-03` move to delivered, and is
   a launch card issued?
2. Whether the author signed the smoke and the coordinator published the launch
   binding at the X3 tip.
3. Whether TASL-7's card is free and whether the A3/A5 artefacts were staged on
   TASL-2.
4. The gate wrapper / any new compute card; the standing pool watch.
