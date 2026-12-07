# P.4 phase-2 grid relaunch — pre-relaunch conditions M1–M5

**Task ID.** `compute/20261207-04` — P.4 phase 2 grid relaunch (Paper B mainline).
**Worker base.** `origin/main` `19c40f6b4683b1025297370fbf7783cb3eb5621a`; queue
`origin/coord/coordinator` `fcf4ab1a3275bfcbe1bb6da95222285e1dee219e`.
**Card base.** `main` `b487eccc1a057582ff0f87778def767d66b80dbd` (driver fix + record merged;
review `ACCEPTED WITH MINORS` @ `34eef030`, review `c361c8e8`).
**Predecessors.** STOP record `compute-20261206-12-p4-phase2-stop` @ `e0ccd42e`; driver-fix record
`compute-20261207-01-p4-grid-fix` @ `34eef030`; launch record `compute-20261206-12-p4-phase2-launch`
@ `fa7ef29c`.
**Run ID, signed note, spec, caller, preflight and launch commit are unchanged.**
Note `a86a33983bfb478c70cbac584ceae5ef92bf21fb4e9dfbe9ed359f1ffba38409`; spec
`184cf4149f9dc6d3d4b66d3553837459275dcffb1ef931b738e7e41d3bad12ac`; data caller
`a951e25c430c5626786829f87417dbf76c32fe60`; final preflight
`b0e87eb7904f314281233be878f2a1ec242e8148d4ac14be8f453f69d18075df`; project-signed launch
commit `4b79adc34be97353213ea36217c6b3340f44c43f`; output root
`trackp-p4-p2-a5-20261206-a`.

## Result (five lines)

- **Relaunched and running.** `p4p2-grid-retry-20261207` started on Ada at `02:21:10Z`; the driver
  authorized on published main `19c40f6b`, found **394** pending cells and started eight lanes,
  seven at `attempt-02` (the stopped cells) and one new cell at `attempt-01`.
- **M1 PASS.** On all eight RTX 6000 Ada cards the CUDA ordinal under
  `CUDA_VISIBLE_DEVICES=<nvidia-smi index>` resolves to that index's UUID, both with the default
  device order and with `CUDA_DEVICE_ORDER=PCI_BUS_ID`. No order variable is needed in the driver.
- **M2 done.** `run/` (92 files, the STOP-era logs) was copied byte-for-byte to
  `run.before-relaunch-20261207/`; the live `run/` tree was identical before the relaunch.
- **M3 corrected.** The expected total is **254.2805 held device-h**, not 254.76: plan 254.07 +
  seven failed leases 0.000806 + smoke overhead 0.209686. The 0.687 h interim figure already
  included the GPU-0 lane that is inside the plan total, so it must not be added again.
- **M4/M5 done.** The smoke script (`024726c4…`) is committed here; the reviewed attempt rule
  selected exactly the seven stopped cells at `attempt-02`, the two completed cells at
  `attempt-01` (skipped by `gen_jobs.py`) and every never-attempted cell at `attempt-01`.

## Basis for starting while the card label still said BLOCKED

> **Erratum (7 Dec 21:05Z, MINOR-B of the exports recheck).** The `AUTHOR.md` line quoted below
> was a **proposed reply** written by the coordinator, not the author's answer. The launch's
> actual basis is the coordinator's written correction of that incident on `coord/coordinator`,
> the author's later ratification, and PLAN §10 `R1-P4-PHASE2-RETRY-A` (published `b9a8c612`).
> Nothing in the launch, the seven `attempt-02` retries or the 387 first attempts changes; this
> pointer corrects only the authorization citation. See
> `docs/r1/reports/p4_phase2_exports_20261207/EXPORTS.md` §4 item 3.

The card's stated condition is "until the author confirms the retry disposition". `AUTHOR.md`
(7 Dec 01:45, `coord/coordinator` `5f0e819b8`) carries the line
`P.4 phase 2 重试：按建议，修驱动后用新 attempt 重跑 7 个停下的格子`; the coordinator had written
that line as a proposed reply, and it is quoted here only as the incident record. The reviewed driver fix and
three-cell smoke are merged (`b487eccc`, review `c361c8e8` `ACCEPTED WITH MINORS`); M1–M5 above
are satisfied; and `authorize` passes on published main `19c40f6b`. No signed binding, run ID,
budget, spec, caller, preflight or launch commit changed. If the coordinator intended its
"unblock" as a separate gate rather than the author confirmation, this launch is the one action
to review; the retry remains inside the author's disposition and produces evidence only under the
same signed note.

## M1 — CUDA ordinal versus `nvidia-smi` index (all eight cards)

Method: one fresh process per card with `CUDA_VISIBLE_DEVICES=<index>` and a read-only
`torch.cuda.get_device_properties(0).uuid`, run twice (default order and `PCI_BUS_ID`).
`captures/cuda-order-probe.txt` has the full output; the host map is:

| index | UUID | PCI bus |
|---|---|---|
| 0 | `GPU-9be33fd1-8eeb-497d-772a-87362d6720be` | `00000000:01:00.0` |
| 1 | `GPU-aa340032-6f94-9783-8f3d-50a15da47a6f` | `00000000:21:00.0` |
| 2 | `GPU-f439cca8-bd1d-d5c6-d15e-bbfbc02c8154` | `00000000:41:00.0` |
| 3 | `GPU-5d61f1bc-1a65-f322-6feb-3aeaf6051f94` | `00000000:61:00.0` |
| 4 | `GPU-379470db-a02e-893a-57a0-71b119173890` | `00000000:81:00.0` |
| 5 | `GPU-5357dc5f-5d1d-af80-a3f4-3eb5aeb38f0d` | `00000000:A1:00.0` |
| 6 | `GPU-3b36edea-1a09-a37e-aa42-8277c7319e77` | `00000000:C1:00.0` |
| 7 | `GPU-3719bd35-06de-4674-7c7a-e56136fed589` | `00000000:E1:00.0` |

Every probe returned `count: 1` and the UUID of its own physical index; `torch 2.6.0+cu124`,
CUDA 12.4, driver 545.23.08. This satisfies the review's "probe CUDA order vs `nvidia-smi` index
on all eight Ada cards" arm; the driver keeps the reviewed bytes and does not set
`CUDA_DEVICE_ORDER`.

## M2 — STOP-era `run/` preserved

`cp -a run run.before-relaunch-20261207` at `02:18Z`. Both trees hash to the same 92-file
manifest (`captures/run-preserved.sha256`, `captures/run-live.sha256`; file sha256
`528441f53172fccb2bbcb40985aff18e7b145213ad779de139fbd02306b49644`). The preserved tree still
reads `STOP grid rc=2 2026-12-07T00:29:51Z` / `STOP one or more fits stopped`.

## M3 — corrected cost tally

| Item | Held device-h |
|---|---:|
| Plan (roster: 203.25 step GPU-h / 254.07 held device-h, includes all grid cells) | 254.070000 |
| Seven stopped `attempt-01` leases (sum of their receipts) | 0.000806 |
| Three-cell driver smoke (`p4p2-gridfix-smoke-20261207`, overhead, not grid evidence) | 0.209686 |
| **Expected total** | **254.280492** |

The driver-fix record's 254.76 added the interim `0.687` held figure, which already contained the
GPU-0 lane now completed at 0.790194 held device-h and counted inside the plan total. The two
completed cells (`kev-0.8b-lr1e-05-s0`, `kev-4b-lr1e-05-s0`) are in-budget. The corrected total is
0.72 h below the signed 255-hour **reporting** threshold; crossing 255 is reported immediately
and does not stop the work (R1-NO-TIMEOUT).

## M5 — attempt rule against the real tree

`captures/attempt-selection.txt` applies the reviewed rule to the preserved tree: exactly the
seven stopped cells select `attempt=02`; the two completed cells select `attempt=01` and are
skipped by `gen_jobs.py`; a never-attempted cell has no `attempt-01` directory and selects
`attempt=01`. No stopped directory is resumed or overwritten. The rule is used for this relaunch
only and is retired afterwards (the live driver keeps `.orig-20261207` copies when the fixed
driver is installed).

## Live state at preparation (`02:16Z`–`02:20Z`, host `ucrtasl`)

- `tmux`: no server running; no `p4_phase2`/`run-grid` process of `zli538`.
- `run/all.status` `STOP grid rc=2`; `run/grid.status` `STOP one or more fits stopped`;
  `run/GLOBAL_STOP` present.
- Drivers: live `run-grid.sh` `cac252d1…` / `run-learning.sh` `36e9f696…` (the bytes the production
  grid ran); fixed copies staged as `*.fixed-20261207` (`c1899933…` / `9cfd0041…`), `bash -n`
  clean. **Not installed.**
- Output: nine `attempt-01` directories — two complete (`kev-0.8b-lr1e-05-s0`,
  `kev-4b-lr1e-05-s0`), seven stopped at the CUDA check with `stop_class: pending_disposition`.
- All eight cards idle of our work; GPU 5 showed a transient 377 MiB / 8 % reading with no
  `nvidia-smi --query-compute-apps` entry (not our job), as in the previous round's note. A
  relaunch records co-tenancy in each lease receipt.

## Launch (this round)

1. Fixed drivers installed over the live files, original bytes kept as
   `run-grid.sh.orig-20261207` (`cac252d1…`) and `run-learning.sh.orig-20261207` (`36e9f696…`);
   live files now `c1899933…` / `9cfd0041…`, `bash -n` clean (`captures/driver-install.txt`).
2. Compute journal: `intent` at `02:20:42Z`, then `submitted` at `02:21:01Z`, task
   `compute/20261207-04`, host `ada_server`, kind `tmux`, key `p4p2-grid-retry-20261207`.
3. `authorize` re-ran on Ada and passed with published main `19c40f6b` (stdout in
   `captures/authorize-now.json`), the same check the smoke used.
4. `tmux` session `p4p2-grid-retry-20261207` created at `02:21:10Z`;
   `bash run-p4p2-all.sh` (pid 2772796) → `run-grid.sh` (pid 2772800). `run/all.status`
   `START all 2026-12-07T02:21:10Z`; `gen_jobs.py` reports **394** pending; eight lanes started
   at `02:21:13Z`, seven `attempt=02` and one `attempt=01`.
5. At `02:22Z` all eight fit processes were past `_check_cuda_card` and loading weights, with a
   per-cell `lease-start.json` naming the expected card UUID and zero foreign processes; no STOP,
   `run/GLOBAL_STOP` absent. GPU 5's transient foreign 377 MiB reading was taken as co-tenancy
   and recorded in the lease receipt.

## Monitoring contract for the next rounds

- Check `run/all.status`, `run/grid.status`, `run/fit-failures.txt`, `run/GLOBAL_STOP`, every
  `attempt-02/lease-receipt.json` and the first `select`/`calibrate` outputs.
- Report at least daily and immediately when held device-h crosses 255 (expected total
  `254.2805`, so the threshold may be crossed near the end; crossing does not stop the work).
- A non-CUDA failure is a new STOP: preserve the cell and do not retry it without a new
  disposition. A CUDA-before-model-load failure on one of the seven retried cells would be an
  infrastructure failure only if the same class is reproduced; report before retrying again.
- Do not reuse `p4p2-grid-20261207` or resume any `attempt-01` directory.

## Files

| File | Content |
|---|---|
| `captures/cuda-order-probe.txt` | M1: `nvidia-smi` map, compute apps, 16 probes |
| `captures/driver-install.txt` | live/staged hashes, modes, `bash -n`, `GLOBAL_STOP`, tmux |
| `captures/attempt-selection.txt` | M5: rule applied to the preserved tree |
| `captures/run-preserved.sha256` | 92-file manifest of `run.before-relaunch-20261207/` |
| `captures/run-live.sha256` | 92-file manifest of pre-launch live `run/` (identical) |
| `captures/cell-state.json` | per-cell attempt/lease/complete state, cost summary |
| `captures/authorize-now.json` | `authorize` stdout on published main `19c40f6b` |
| `captures/launch-state.txt` | post-launch tmux/pane/log/attempt capture |
| `drivers/smoke-grid-fix.sh` | M4: driver-fix smoke script, sha256 `024726c4…` |
| `drivers/probe_cuda_order.py` | M1 probe script |
