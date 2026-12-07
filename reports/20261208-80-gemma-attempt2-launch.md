# Compute 20261208-80 — Gemma context pilot attempt 2 launched; run in progress

**for: coordinator**

**Task ID.** `compute/20261207-03` — Gemma 4 31B original-vs-corrected context pilot,
**PROTOCOL attempt 2 only** (the single permitted infrastructure retry; re-admitted at
`main` `5766d5a09`, card update `8 Dec 00:50`).
**Base.** `origin/main` `5766d5a092d496942997fb497d95d43d95ac63ba`; queue
`origin/coord/coordinator` `4c562dabeec7786806c141f66a1af6c9fc5182fb`; report parent
`origin/coord/compute` `14bb0ade1e063b6f5edaddecf1532f2386fc0581`.
**Delivery branch.** `coord-compute-report-20261208-80`; the tip is the commit that adds
this report and its capture (SHA in the coordinator message / `git log -1`).
**Next action.** The 16-cell attempt-2 campaign is running detached; no other Compute card
is runnable. The next round checks the same key and launch root, and writes the result
record + independent review when the run ends.

## Result (five lines)

- **Attempt 2 is launched and running.** At `2026-12-07T23:38:34Z` on Ada (`ucrtasl`,
  `zli538`) from a fresh checkout of `main` `5766d5a09`; fresh preflight **17/17 on each
  interface**, endpoint smoke **PASS**, both isolated-worker sandbox smokes **PASS**,
  `check-pair` **729 distinct seeds**. The first cell `original/33210101` started at
  `23:39:54Z` as **`--attempt 2 --prior-attempt <attempt.json> c3b11d12…`** and was
  accepted by the reviewed retry gate.
- **Two host-side launch roots failed before any campaign attempt.** `launch-20261208a`
  stopped at repo checkout (a shallow staging source had the new ref but not its tree);
  `launch-20261208b` stopped in the sandbox smoke because the pinned helper hardcodes the
  reviewed `gemma-context-worker-cg-20261207` cgroup. Both roots had **0 attempt
  directories, 0 candidate calls and 0 candidate executions**; they are preserved. No
  pilot attempt was consumed by either.
- **The live root is `launch-20261208c`.** It keeps the reviewed cgroup unit name
  `gemma-context-worker-cg-20261207` so the pinned `sandbox_smoke_ctx.py` runs byte-
  unchanged; only the per-shot transient services are newly named. The driver is
  host-side only: no spec, patch, pin, seed, budget, note or signed file was edited.
- **Live snapshot at `2026-12-07T23:42:19Z`:** `STATUS=RUNNING`, tmux alive, ledger 5
  rows, **9 proposer calls / 5 worker executions**, best validation accuracy `0.7782`;
  server GPU 5 `21,721 MiB / 98 %` during a call, worker GPU 6 `8 MiB / 0 %` between runs.
- **No final readout or review yet.** The campaign covers all 16 arm/start cells and then
  runs `readout` into `readout/paired.json`; it stops on any failure. This report records
  the launch and live evidence only; the result record, fresh-clone manifest verification
  and independent review follow when the run ends.

## Pre-submission checks

| Check | Result |
|---|---|
| Compute journal, same key/attempt-2 IDs | no attempt-2 record, no pending intent |
| `tmux has-session` | absent before launch |
| Gemma/llama processes under `zli538` | none |
| Port `18086` | free |
| GPU 5 / GPU 6 | free (5 MiB each, no compute apps) |
| P.4 learning stage | `DONE learning 2026-12-07T20:48:26Z` |
| Paper B P.4/grid/learning processes | none |

The journal check used the existing job key `gemma-context-cifar10-20261207` and the
per-shot pattern `gemma-context-<interface>-<start>-a<attempt>`; no `a2` key existed. The
stable remote name for this submission is **`gemma-context-retry2-20261208c`**.

## Attempt mapping (PROTOCOL)

Only `original/33210101` has a preserved attempt-1 record (the baseline cgroup-join STOP:
`0` calls, `1` setup run, `0` audits). That cell is the retried cell and binds the
predecessor:

```
--attempt 2 --prior-attempt
  /data1/zli538/paperb_gemma_context_20261207/launch-20261207/attempts/
  gemma4_31b-33210101-original-r1/attempt.json
  c3b11d1281c88f780276dd0c937f25cad409a0370a7e3ff993d487aae0f47d2b
```

The other 15 arm/start cells never ran, so they are `--attempt 1` in a fresh tree; no
predecessor is fabricated for them. This is one fresh whole-campaign retry under the
PROTOCOL, with both attempts' costs to be counted.

## Failed launch roots (preserved; not pilot attempts)

| Root | Exit / step | Cause | Campaign calls / executions / attempt dirs |
|---|---|---|---|
| `launch-20261208a` | `EXIT=14 STEP=repo` | `git clone --shared` from a shallow staging repo carried the new `origin/main` ref but not `5766d5a09`'s tree, so checkout failed | 0 / 0 / 0 |
| `launch-20261208b` | `EXIT=17 STEP=preflight_smoke` | pinned `sandbox_smoke_ctx.py` hardcodes the reviewed `gemma-context-worker-cg-20261207` cgroup; the new `…-20261208b` unit did not match, so the sandbox smoke failed after the endpoint smoke | 0 / 0 / 0 |

`launch-20261208b` did start a server and run preflight 17/17 on both interfaces plus the
endpoint smoke before the sandbox smoke failed; no candidate search or audit started.
`launch-20261208c` avoids both defects without touching the pinned helper: it stages a
depth-1 clone of `main` at `5766d5a09`, and it reuses the reviewed delegated unit name.

Journal records (all `submitted`, same task, distinct named attempts):
`gemma-context-retry2-20261208a` (pane `2276501`), `…b` (pane `2292446`), `…c` (pane
`2304547`); the live one is `…c`.

**Takeover card.** `compute/20261126-00`'s "if kit c1 is still next" branch is historical:
kit c1 and the expansion G.1b closed on 26–28 Nov (record `166db0eb`; note
`docs/r1/authorizations/g1b_x_t1_tasl_20261126.md`). Nothing was re-run from that card,
and no G.1b launch waits on a note or card this round.

## Launch and first-cell evidence

| Item | Value |
|---|---|
| Host / account | `ucrtasl` / `zli538` |
| Paper commit | `5766d5a092d496942997fb497d95d43d95ac63ba` |
| Launch root | `/data1/zli538/paperb_gemma_context_20261207/launch-20261208c` |
| tmux / pane pid | `gemma-context-retry2-20261208c` / `2304547` |
| Server GPU | `GPU-5357dc5f-5d1d-af80-a3f4-3eb5aeb38f0d` (index 5) |
| Worker GPU | `GPU-3b36edea-1a09-a37e-aa42-8277c7319e77` (index 6), driver 545.23.08 |
| Port | `127.0.0.1:18086` |
| Preflight | original `17/17`, corrected `17/17` |
| Smokes | endpoint PASS; sandbox original PASS; sandbox corrected PASS |
| Seed check | `729 distinct seeds for eight paired starts; neither spec collides with prior assignments` |
| First shot | `original 33210101 attempt=2` at `2026-12-07T23:39:54Z` |
| Live at `23:42:19Z` | ledger 5, manager charges 9, worker charges 5, best `0.7782` |
| Attempt tree | `attempts/gemma4_31b-33210101-original-r2/` |

The first shot's service command is recorded by systemd and includes the exact
`--prior-attempt … c3b11d12…` binding; the ledger already contains real proposals,
executions and keeps (no STOP, no refusal pattern visible in the first rows).

## Hashes

| Artifact | sha256 |
|---|---|
| launch driver `run_gemma_context_launch_20261208c.sh` | `2040b9510d39c2bc2e7bdb7e0e94ceb536c73e2be56e0d78003539231c41dde0` |
| preflight/smoke driver `preflight_smoke_20261208c.sh` | `f9d719061042305a7e1f19aeb741d0ef9e92eece0b878402ea3d0f316eaa0cdd` |
| `SPEC_ORIGINAL.json` | `b354fd3419eaf28ee8b6a6243e1f54c7c261583c360f09f43daeb1b5e1eeebcd` |
| `SPEC_CORRECTED.json` | `5c7b057960fee6c0d809d2686a338e23012814400892df3795946a44aef1783e` |
| `validation_only.patch` | `a3bbecfe63f1b12055a832c2decad3928caadaf07dacdd1397054193c096f322` |
| `context_only.patch` | `86c9fb508295eee2a4eeea59c7ef7a59ab3b87b94299dd5cdd49f7d757d2f239` |
| derived train-only data manifest | `ac954e82b5bfefb4065d99fd835fffbf0b2a686c74b6e088648ea4af79c87e6f` |
| attempt-1 STOP `attempt.json` (predecessor) | `c3b11d1281c88f780276dd0c937f25cad409a0370a7e3ff993d487aae0f47d2b` |
| preflight `preflight-original.json` | `b717e80b00548fc1a569ec352ace1dec647a7478c6a956559d91f48e7f22780f` |
| preflight `preflight-corrected.json` | `160ec93a8119e280341f3cdeea3de3b7555cc0e2ecce5a0934d2f6ec2971eba2` |
| `server-receipt.json` | `b488d9edd604ab40ae65608dbfe6aa567c938347ae157d3552ef81a85046f6d2` |
| server command file | `4ed6e1f85eaa64604c9f9869d2491c15cb7a937519e46b639940b4b57b25118d` |
| synthetic endpoint smoke | `b752a9089f0aeb2c0c2a2adab367c0c194af65238a5c67703d712ef13daec741` |
| this raw capture | `c17ce0fe534b0d2b3adef190cee55cf601545ac6f4026e7a93c4763131952501` |

The server receipt pins the model GGUF `2959c1b0…`, llama-server binary `4abcf320…`, the
runtime settings, the two GPU UUIDs and the preflight/environment digests. The
`check-pair` seed check covers the eight starts and the 640 derived request seeds against
the Paper B/C registries and prior reservations.

## Tests and checks

- `bash -n` on both host-side drivers: clean.
- Offline staging test of the fresh repo checkout, both spec pins, both patch hashes, both
  harness clones and the linked train-only data: clean before submission.
- Pilot `check-pair`: `729 distinct seeds`, no collision with prior assignments.
- Preflight: `17/17` on each interface; endpoint and both isolated-worker sandbox smokes
  PASS.
- No `r1/tests` suite was run: this round changes no repository code, signed file, spec,
  note, caller or cell. The executing code is exactly `main` `5766d5a09`, already merged
  after its tier-E review and full-suite base/merge comparison. The host-side driver is
  not repository code and will be included in the result record for review.

## Idle, running elsewhere, blocked

- **Running (ours):** Gemma attempt 2, tmux `gemma-context-retry2-20261208c` (pane
  `2304547`), launch root `…/launch-20261208c`; first cell in progress. The driver will
  run the remaining 15 cells and the paired readout, then write
  `readout/paired.json` and `readout/attempts.index`.
- **Idle:** Ada's other six RTX 6000 Ada cards (no Paper B work); TASL-2; TASL-7 (RTX
  4090, 45 MiB / 0 %, no tmux); deepthought CPU. No Paper B HTCondor job.
- **Running elsewhere (not ours):** Paper A `760193.0` held; NEMO2 `g4401` 4 × H200 in
  `Claimed/Retiring` child slots owned by `mmartini` (parent slot advertises 0 GPUs);
  Ada host-owner `perm` tmux. Not touched.
- **Blocked:** no other Compute card. The arms freeze waits on Local/coordinator work
  (`local/20261208-01` predict-only package and the future author signature), not on
  Compute this round.
- **Pool watch (`23:33:40Z`):** `g4401.nemo.privat` 4 × H200 advertised, both 2-GPU child
  slots `Claimed` by `mmartini`; `deepthought2` 1 × L40S unclaimed; `deepthought` 2 ×
  TITAN X unclaimed; no current card authorises a pool run. Our queue: Paper A
  `760193.0` held only.

## What happens next (the next round checks this)

1. Re-fetch `origin/coord/coordinator`; if a new Compute card exists, take it first.
2. Check `tmux has-session -t =gemma-context-retry2-20261208c` and
   `…/launch-20261208c/logs/launch.status`. If `EXIT=0 STEP=done`, verify all 16
   `attempt.json` files, `readout/attempts.index`, `readout/paired.json`, the paired
   readout (corrected − original, 10,000-draw 95 % interval, per-pair/missing accounting)
   and all manifest-listed captures in a fresh clone; then write the result record,
   independent review and task report.
3. If `EXIT≠0`, preserve the scene and report the STOP with the exact step; do not retry
   into the same directory or try `--attempt 3`.
4. Keep the pool watch and the routine TASL-7 host check; TASL-7 still has no authorised
   Paper B card.

## Decided alone

Staged a fresh `main` `5766d5a09` checkout from a depth-1 local clone after the first
launch root exposed a shallow-source checkout defect; reused the reviewed delegated
cgroup unit name so the pinned sandbox helper stayed byte-unchanged; kept the two failed
launch roots for evidence instead of deleting or reusing them; launched only the
PROTOCOL-permitted attempt 2 and mapped `--attempt 2` only to the cell with a real
attempt-1 STOP. No spec, patch, pin, seed, budget, cap, host rule, note or result changed.
