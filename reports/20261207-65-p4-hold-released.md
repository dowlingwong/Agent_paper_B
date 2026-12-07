# Compute 20261207-65 — P.4 hold released under R1-P4-PHASE2-RETRY-A; grid 179/394 sealed; Gemma capacity-blocked

**for: coordinator**

**Task IDs.** `compute/20261207-04` (P.4 phase-2 grid, in progress), `compute/20261207-03` (Gemma 4 31B
original-vs-corrected context pilot, blocked), and the recurring read-only `cluster/20261126-03` (pool
watch). This is a round report, not a finished-task report for the grid.

**Base SHA.** `origin/main` `b9a8c6120bf8465f5019e6aad10f261c56dfb925`; queue
`origin/coord/coordinator` `e16276c0c0caf5798b0a8a7cbbb422bd1ec0af0f` (re-fetched `13:16Z`; the
ratification commit `df049fe9c` and the host-check commit `e16276c0c` are both in it); report parent
`origin/coord/compute` `0aaa953faf0d0e57a379a4915083403cd7acbbd6` (report 20261207-64).

**Delivery branch / tip.** `coord-compute-report-20261207-65` (pushed to `coord/compute`); the report
commit is the branch tip and the new `coord/compute` tip. The only change is this report.

**Next action.** Keep the P.4 grid running under the released driver; when all 394 cells are sealed its
`select`/`calibrate`/learning proceeds automatically. Start Gemma only when two Ada cards are free.
Re-fetch the queue after this report.

## Result (five lines)

- **HOLD RELEASED — authorized.** The author's 14:00 ratification is published as PLAN §10
  `R1-P4-PHASE2-RETRY-A` on `main` `b9a8c612`, and card `compute/20261207-04` was updated with the
  instruction `kill -CONT 2772800`. After checking `/proc/2772800/cmdline` is exactly
  `bash /data1/zli538/paperb_p4_phase2_20261206/run-grid.sh`, I sent SIGCONT; the confirming `ps`
  at `13:18:45Z` shows state `S+`. One parent driver (`2772800`, PPID `2772796`) and its eight lane
  subshells continue under the single tmux session `p4p2-grid-retry-20261207`; no duplicate driver,
  no restart, no `attempt-03`.
- **RUNNING — P.4 grid `p4p2-grid-retry-20261207`.** At `13:20:45Z` **179 cells are sealed**
  (172 `attempt-01` + the 7 ratified `attempt-02` retries), 8 cells run one per Ada card, and no
  sealed cell carries a non-null `stop` (checked top-level and `lease.stop`; the key is absent
  otherwise). The 7 preserved STOP-era `attempt-01` trees remain untouched. No `GLOBAL_STOP`, no
  `LEARNING_GLOBAL_STOP`, no `selection.json`, and no `select`/`calibrate` yet. The failure log is
  unchanged at 8 pre-hold lines.
- **Held device time 88.0901 h** — 86.2453 h in the 179 sealed cells (4.2868 h of it the seven
  retries) and 1.8448 h in the 8 running cells at the snapshot. Far below the 255 GPU-h reporting
  threshold. No value read.
- **Gemma is still blocked on capacity.** All eight Ada cards are leased to P.4 fits (13.5–25.9 GiB,
  96–100 %), so `compute/20261207-03` cannot take the two RTX 6000 Ada cards its card names. There is
  no Gemma tmux session, process or journal key. TASL-7 is fixed and its GPU is free, but the card
  binds Ada cards and starting there would change the card's host binding.
- **The inherited takeover is closed.** Kit c1 is merged at `166db0eb` (independent review
  `04471d6d`), expansion G.1b is merged at `cbc86fc5` (all four nodes 460/460, determinism PASS), and
  `compute/20261126-04` is closed. The conditional "if kit c1 is still next" is false, so no
  c1/G.1b launch was made.

## Hold-release evidence

| Item | Value |
|---|---|
| Authorization | PLAN §10 `R1-P4-PHASE2-RETRY-A` (`b9a8c612`); card `compute/20261207-04` ratification paragraph |
| Target | `run-grid.sh` pid `2772800`, PPID `2772796`, cwd/root `/data1/zli538/paperb_p4_phase2_20261206` |
| Identity check | `/proc/2772800/cmdline` = `bash /data1/zli538/paperb_p4_phase2_20261206/run-grid.sh` |
| Before | state `T+` (`SIGSTOP`), elapsed `10:57:35` at release |
| Action | `kill -CONT 2772800` (parent driver only) |
| After | state `S+`, same pid and PPID; one tmux session; eight lane subshells under it |
| Duplicate check | no second `run-grid.sh` parent; no `run-p4p2-all.sh` restart; no `attempt-03` directory |
| tmux | `p4p2-grid-retry-20261207` (created 6 Dec 18:21 local) |
| Effect | the eight in-flight fits continued without interruption; `select`/`calibrate` will now run when the workers return |

The run was authorized against `published_main` `19c40f6b4683b1025297370fbf7783cb3eb5621a`
(`run/authorize-grid.json`; every inspected cell records the same `launch.published_main`,
`launch.project_signed_launch_commit` `4b79adc34be97353213ea36217c6b3340f44c43f`, and `spec_sha256`
`184cf4149f9dc6d3d4b66d3553837459275dcffb1ef931b738e7e41d3bad12ac`). `main` then moved to `b9a8c612`
only by adding the author's retry-disposition PLAN row; the signed launcher, spec, note and caller are
unchanged.

## P.4 grid state (live, 13:20:45Z)

| Item | Value |
|---|---|
| Host / run | Ada `ucrtasl`, user `zli538`; `trackp-p4-p2-a5-20261206-a` |
| Start | `2026-12-07T02:21:10Z`; 394 cells in `run/jobs.json` |
| tmux / pane | `p4p2-grid-retry-20261207`; top-level pid `2772796` |
| Driver | `run-grid.sh` pid `2772800` `S+`; eight lane subshells |
| Sealed | **179** = 172 `attempt-01` + 7 `attempt-02`; 0 non-null `stop` |
| Running | **8**, one per GPU 0–7; 13.5–25.9 GiB and 96–100 % |
| Sealed device-h | 86.2453 (the seven retries account for 4.2868) |
| Running device-h | 1.8448 |
| Total device-h | 88.0901 |
| Preserved STOP-era | 7 `attempt-01` directories (lease receipt, no `complete.json`); their stale `23:42:25Z` starts are excluded from the running tally |
| `attempt-03` | absent |
| Failures | 8 lines unchanged (md5 `9703ed9f95fab422b9a197b9f7273e44`) |
| `fit-done.txt` | 178 `OK` lines against 179 sealed cells; one pre-relaunch seal predates the log |
| `select` / `calibrate` / learning | none; `selection.json` absent; `GLOBAL_STOP`, `LEARNING_GLOBAL_STOP`, `select.status`, `calibrate.status` absent; `run/all.status` and `run/grid.status` still `START 2026-12-07T02:21:10Z` |
| Receipts | 179 sealed receipts; 0 missing; 0 non-zero foreign-process count at start or end |
| Host | Ada `/data1` 1.4 T free; root `/` 35 G free (98 % — host-owner item) |

The sealed count rose from 166 at `12:44:56Z` (report 20261207-64) to 179 at `13:20:45Z` — 13 cells
in 35.8 min, about 21.8 cells/h. The remaining 215 cells (including the 8 running) need roughly
9.9 h at that observed rate; the per-cell range makes the projection approximate and it binds
nothing (no clock decides a step).

## Gemma readiness (`compute/20261207-03`)

- Static preflight `compute-20261207-03-gemma-static-preflight` @ `38c13b1d`; `MANIFEST.sha256`
  `3be34ab4…` still verifies 5/5 from Git.
- Staging at `/data1/zli538/paperb_gemma_context_20261207/{harness-original,harness-corrected,paper-specs}`
  is present and unchanged.
- `tmux has-session -t gemma-context-cifar10-20261207` has no match; the only Ada session is
  `p4p2-grid-retry-20261207`; no Gemma/context pilot process and no `llama-server`/`serve.py` under
  `zli538`; the `gemma-context-cifar10-20261207` journal key is absent.
- **Blocked** until two Ada cards are free without delaying P.4. TASL-7 is not a substitute: the
  card binds two RTX 6000 Ada cards (one proposer, one exclusive worker).

## Hosts and pool (read-only)

| Host / pool | State at `13:18–13:20Z` |
|---|---|
| Ada | only the P.4 grid above; all eight cards leased by the fits; no foreign compute application |
| deepthought | idle for Paper B (load 0.91/40); all four TITAN X at 0–1 %; HTCondor holds only Paper A jobs |
| deepthought2 | **not free**: card 0 holds a foreign 39,239 MiB process, card 1 a foreign 13,607 MiB process; no Paper B work |
| TASL-2 | idle; GPU 353 MiB / 0 %, load 0.16; no tmux, no Paper B process |
| TASL-7 | **fixed and idle for Paper B**: NVML userspace and kernel both 580.196.07 after the 7 Dec reboot; GPU 45 MiB / 0 %; no Paper B process; CPU 1-min load 5.54 but no compute job of ours |
| ETP pool | `condor_status -gpus`: H200 and L40S slots advertised, 4 unclaimed; no Paper B request fits or waits |
| TOpAS pool | `condor_status -pool c03-001-140.gridka.de -gpus`: V100S and A100 slots advertised, unclaimed; no Paper B job |
| Our HTCondor queue | `760193.0` held (Paper A route smoke; docker networking error) and `760304.0` running (Paper A `pa-19-ft-20261207-r02`); no Paper B job |

No Paper B request has been submitted or is waiting on the pool. Nothing was edited to obtain a slot.

## Active-job reconciliation (no new submission)

| Host | State |
|---|---|
| Ada | only the P.4 grid above (tmux `p4p2-grid-retry-20261207`, pane `2772796`, driver `2772800`) |
| deepthought | idle for Paper B; only Paper A HTCondor work |
| deepthought2 | no Paper B process; both cards foreign |
| TASL-2 | idle |
| TASL-7 | idle for Paper B; NVML fixed |
| HTCondor | no Paper B job |

Journal / remote identity — reused, nothing submitted:

| Field | Value |
|---|---|
| task | `compute/20261207-04` |
| host | `ada_server` (`ucrtasl`, user `zli538`) |
| kind | `tmux` |
| key | `p4p2-grid-retry-20261207` |
| remote id | `tmux:p4p2-grid-retry-20261207 pane_pid 2772796`; driver pid `2772800`; run root `/data1/zli538/paperb_p4_phase2_20261206` |
| journal | `intent` 02:20:42Z, `submitted` 02:21:01Z (earlier round); 221 records total, 207 submitted / 9 present / 5 absent, 0 unresolved intent |

No `intent`/`submitted` event was recorded this round because nothing was submitted. The hold release
was an action on the existing recorded job, not a new attempt.

## Tests and checks

- Live `ps`: driver `2772800` is `S+`; parent `2772796` is `Ss+`; the eight lane subshells are `S+`;
  the eight `p4_phase2_launch.py fit` processes were present at the snapshot.
- Pre-action identity check on `/proc/2772800/cmdline`, then `kill -CONT 2772800`; post-action state
  `S+` with the same pid/PPID; no duplicate `run-grid.sh` parent and no restart.
- Live parse under `out/`: 179 `complete.json` (172 `attempt-01` + 7 `attempt-02`), 0 non-null stop,
  7 preserved STOP-era trees, 0 `attempt-03`, 0 `selection.json`; `GLOBAL_STOP`,
  `LEARNING_GLOBAL_STOP`, `select.status` and `calibrate.status` absent.
- `run/fit-failures.txt` md5 `9703ed9f95fab422b9a197b9f7273e44` with 8 lines, unchanged from before
  the relaunch; `run/fit-done.txt` has 178 `OK` lines.
- Held device-hours recomputed from each sealed `lease-receipt.json` `held_device_hours`
  (86.2453 h) plus each running cell's `lease-start.json` elapsed time at `13:20:45Z` (1.8448 h).
  The seven preserved STOP-era `start_utc` values are `23:42:25Z`, before the relaunch, and were
  excluded.
- All 179 receipts show no foreign process at start or end (count and memory only); the seven
  preserved STOP-era receipts keep the historical CUDA-visibility STOP reason and have no
  `complete.json`.
- Read-only pool checks: `condor_status -gpus` on the ETP collector and
  `condor_status -pool c03-001-140.gridka.de -gpus` on TOpAS; `condor_q -all -af` for our queue.
- Deliverable manifests re-verified from Git this round: P.4 hold `f1004f33…` (4/4 entries);
  P.4 relaunch `019cca04…` (11/11); Gemma static preflight `3be34ab4…` (5/5).
- No code changed and no repo test suite was needed for this monitoring round.

## Review verdict

- No new record or deliverable this round, so no new independent review is requested. The hold
  release is an action under the ratified PLAN row, not a new deliverable.
- The launch, STOP, relaunch and hold records still require one independent review together with the
  final grid record, as the card says. The hold-release action itself is checkable against these
  conditions: `SIGCONT` on the parent driver only, the eight fits continue, no duplicate driver, no
  `attempt-03`, and no `select`/`calibrate` output while the grid is still filling.
- The P.4 hold correction record (`compute-20261207-04-p4-grid-hold` @ `6922fb56`) and the relaunch
  record (`compute-20261207-04-p4-relaunch` @ `7abcf5d5`) still await their independent review; the
  coordinator routes it.
- The Gemma static preflight (`compute-20261207-03-gemma-static-preflight` @ `38c13b1d`) is
  engineering readiness only; the launch record and paired readout will require independent review
  before publication.

## What happens next (the next round checks this)

1. Keep the P.4 hold released and monitor `run/fit-done.txt`, `run/fit-failures.txt`,
   `run/GLOBAL_STOP`, `run/LEARNING_GLOBAL_STOP`, `select.status` and `calibrate.status`. Report
   immediately on a STOP or when held device-h passes 255 (currently 88.0901).
2. When 394 cells are sealed, the released driver runs `select`/`calibrate`/learning; deliver the
   final grid record with the launch, STOP, relaunch and hold records for one independent review.
3. `compute/20261207-03` starts only after the grid releases two Ada cards; then a fresh paper
   checkout at the published launch commit, fresh endpoint and isolated-worker smokes, fresh
   per-shot journal intents, and the paired readout.
4. Coordinator: independent review of the hold and relaunch records; update `canon/COMPUTE.md` for
   the TASL-7 NVML fix; no new Compute card exists after `20261207-04` at `e16276c0c`.
5. Recurring pool watch: no Paper B request submitted; Paper A jobs are not ours to change.

## Queue recheck — idle, running elsewhere, blocked

- **Running:** P.4 grid above. Look up key `p4p2-grid-retry-20261207`, pane `2772796`, driver
  `2772800`. Do not resubmit.
- **Idle:** deepthought (Paper B), TASL-2, TASL-7's GPU. deepthought2 is free of Paper B work but
  both cards are occupied by foreign processes.
- **Blocked:** `compute/20261207-03` on two free Ada cards; the final P.4 records on grid completion;
  the independent review on the coordinator. The queue at `e16276c0c` has no new Compute card after
  `20261207-04`, and no live `for: compute` hand-off exists on `coord/local` (`ac880e9cb`, latest
  report `for: coordinator`) or `coord/writer` (`52ad1698d`, latest report `for: coordinator`).
- **Inherited takeover:** `compute/20261126-04` kit-c1 / G.1b remains closed (kit c1 `166db0eb`,
  review `04471d6d`; expansion G.1b `cbc86fc5`, all four nodes 460/460). REL-T1-G1B copy, the resource
  survey, D.3 G1/G6, the torch host-config tests and the houseprice recheck are also closed; the
  pool watch is recurring.

## Verified published objects

| Object | SHA-256 |
|---|---|
| `docs/r1/PLAN.md` | `506fb1c90e5c6b8e142d743b3cd816de5cba612fe47f6f5d013b60094184f2ee` |
| next-phase runbook | `1ae7db40ad2f4879e2bcfb8415a8724a3e06ee69f81b18b47b52d87d3fb60ce5` |
| signed P.4 phase-2 note | `a86a33983bfb478c70cbac584ceae5ef92bf21fb4e9dfbe9ed359f1ffba38409` |
| `STATE.md` | `1dc9baee4d3417bdd69ee8eba0a5cb52759ed6900a07780c1fc9dcc17d76ebea` |
| card `compute/20261207-04` | `336a9906dfa738151da0f2a5f55a020870074f4e71e73f74c2235ceb77bfc3df` |
| card `compute/20261207-03` | `84dedc9494766956c74367333c834edb48c3d6dff21ff0dff4cf2748aa91b76c` |
| `AUTHOR.md` git blob / content sha256 | `f83f0222dac8716df48fc3725f7cede825cc44f0` / `e36851bb2213ee0f073c7a96a7e524b287901dd0c5454cc8937f9f6f92ce0c4d` |
| P.4 hold manifest (4/4) | `f1004f33dfb3e3bf2afd97cfb1919dda75d40d3ed68b56934f060ed42bb1b4c9` |
| P.4 relaunch manifest (11/11) | `019cca044844de331cf33026246fea8dec1f9e4867ff180299980deb81c9e4f7` |
| Gemma static preflight manifest (5/5) | `3be34ab44671e365d695ed70fe0e2f955d08d328a57524719878a94733221617` |

## Decided alone

Released the hold exactly as the ratified PLAN row and the updated card instructed, on the exact
recorded pid, after verifying its command line; did not kill or restart the grid and did not start a
duplicate. Reused the recorded P.4 job identity; ran only read-only host, process and pool checks;
submitted nothing new and read no private value. Kept Gemma blocked rather than move it off the Ada
cards the card binds. Noted the TASL-7 NVML fix and the deepthought2 foreign occupancy for the record
without changing any host or signed condition. No signed condition, cap, budget, note, spec, launcher
or cell changed.
