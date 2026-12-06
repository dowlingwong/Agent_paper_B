# P.4 phase 2 / A5 launch record

**Task ID.** `compute/20261206-12` — P.4 phase 2 / A5 launch on Ada (Paper B mainline).
**Base.** `origin/main` `bb65b23dffac512a2103af6a27e686eb18ac4816` (the carded signed
publication is `14c48b21`; later merges to `bb65b23d` are docs-only, and `authorize`
accepts them).
**Card.** `tasks/compute/20261206-12-p4-phase2-launch.md` on `origin/coord/coordinator`.
**Run ID.** `trackp-p4-p2-a5-20261206-a`.

## Result

- **PASS at `roster` and `authorize`.** `roster` rc 0: 396 admitted grid cells plus the
  72 learning-curve cells (250/500/1,000 below the actual training counts; 2,000 not
  eligible). `authorize` rc 0 returned the signed binding below. No refusal, no STOP.
- **Both full-population variants built.** Actual post-filter counts are pooled
  `train 1904 / val 371` (manifest `9e6dd3c1…`) and sweep2_only `train 1311 / val 371`
  (manifest `a51d7ad4…`). The remaining eight admitted folds build inside the driver.
- **First grid cell PASS.** `full/pooled/kev-0.8b-lr1e-5-s0/attempt-01` finished
  `EXIT=0` at `23:24:18Z`: `complete.json` present, `stop: null`, 0.131006574 step GPU-h,
  0.186675419 held device-h, `other_processes_start/end` both `{count: 0}`. It is the
  first completed cell and the driver skips it rather than repeating it.
- **Production grid launched detached.** tmux `p4p2-grid-20261207` (pane pid `1412272`)
  started `run-p4p2-all.sh` at `23:25:15Z`: build all admitted folds, 395 remaining grid
  cells, per-fold `select`/`calibrate`, then 72 learning-curve fits. No campaign has a
  STOP as of this record; fits start after the remaining builds.
- **No new signed condition and no change to the note, spec, caller, preflight or pinned
  harness.** The only addition is the orchestration driver (hashes below).

## Authority and bindings

| Field | Value |
|---|---|
| Signed note | `docs/r1/authorizations/trackp_p4_phase2_20261206.md` sha256 `a86a33983bfb478c70cbac584ceae5ef92bf21fb4e9dfbe9ed359f1ffba38409` |
| Published decision | `R1-P4-PHASE2-A5-LAUNCH` in PLAN §10 at `14c48b21` |
| Launch spec | `r1/scripts/htcondor/trackp_p4/p4_phase2_spec_20261206.json` sha256 `184cf4149f9dc6d3d4b66d3553837459275dcffb1ef931b738e7e41d3bad12ac` |
| Project-signed launch commit | `4b79adc34be97353213ea36217c6b3340f44c43f` (parent `5951ab04`; spec is the only added file) |
| Data caller | `a951e25c430c5626786829f87417dbf76c32fe60` (clean checkout, `git status` empty) |
| `DATA_SPEC.json` | sha256 `a978eb5efeb3e432b2ab1885f558cc26d1a90f95d385a6308fdf42d49c8f1cfb` |
| Final preflight | `captures/final-preflight.json` sha256 `b0e87eb7904f314281233be878f2a1ec242e8148d4ac14be8f453f69d18075df` (unchanged accepted capture; 14/14 guard cases PASS in `guard.log`) |
| Published main read by `authorize` | `bb65b23dffac512a2103af6a27e686eb18ac4816` |

`authorize` output (`captures/authorize.json`, `captures/authorize-verify.json`):
`{"project_signed_launch_commit": "4b79adc3…", "published_main": "bb65b23d…",
"spec_sha256": "184cf414…"}`. Both runs are byte-identical.

## Host and staging

| Item | Value |
|---|---|
| Host / account | Ada (`ucrtasl`) / `zli538`, 8 × RTX 6000 Ada 48 GB, driver `545.23.08` |
| Root | `/data1/zli538/paperb_p4_phase2_20261206` |
| `LAUNCH` | `launch-4b79adc3` at `4b79adc3`, clean |
| `CALLER` | `paper` at `a951e25c`, clean |
| `PREFLIGHT` | `captures/final-20261206/final-preflight.json` |
| `HARNESS` | `/data1/zli538/paperb_p4_20261127/harness` |
| `ASSETS` | `/data1/zli538/paperb_p4_phase2_20261206/assets` (`models/<registry-key>` + phase-1 `hf` cache) |
| Released inputs | `inputs/tables/{sweep1,sweep2,g5}`, `inputs/indexes/sweep2.json`; three `RECEIPT.json` paths attested and pinned against `DATA_SPEC.json` |
| Output root | `out/trackp-p4-p2-a5-20261206-a` (new private attempt collection) |

The three released train/dev receipts are staged through the private data route and
re-verified on Ada against `DATA_SPEC.json`; no label partition body and no evaluation
file is in the preflight staging area. The private label bodies remain on the data host.

## Roster

| Lane | Cells | Step GPU-h (proxy) |
|---|---:|---:|
| Full population (4 arms × 2 variants × 3 rates × 3 seeds) | 72 | 35.13 |
| Nine admitted folds (2 Kev arms × 2 variants × 3 rates × 3 seeds) | 324 | 155.44 |
| Learning curves (4 arms × 2 variants × 3 points × 3 seeds) | 72 | 12.68 |
| **Total** | **468** | **203.25** |
| Held device-hours with the signed 25 % allowance | | **254.07** |

The signed reporting threshold is **255 held device-hours**: reaching it is a report to
the author, not a stop (`R1-NO-TIMEOUT`). The 2,000-row point is not eligible for either
variant: actual train counts are 1,904 and 1,311.

## Builds completed before the grid

| Variant | train / val | `table_rows` | `manifest_sha256` | `build-receipt` |
|---|---:|---:|---|---|
| `pooled` | 1904 / 371 | 11,657 | `9e6dd3c1e013bee7b78187a4949ad0fa609104b5ae9114d36d5ffac4188b1e55` | `captures/build-receipt-pooled.json` |
| `sweep2_only` | 1311 / 371 | 6,658 | `a51d7ad4749c4fdc1a3f96c8a5375a487e9adce9f2b4111176bb55ecf776834c` | `captures/build-receipt-sweep2_only.json` |

Both receipts bind the same `4b79adc3` launch, `a951e25c` caller, `184cf414…` spec and
`bb65b23d` published main. The full builds were produced after `authorize` passed; two
earlier build starts stopped before any cell existed (`uv` missing from the
non-interactive PATH; inputs not yet staged) and are recorded in `launch/RETRY_NOTES.md`.
No grid cell was created by either.

## First completed cell

| Field | Value |
|---|---|
| Cell | `full / pooled / kev-0.8b / lr 1e-5 / seed 0 / attempt-01` |
| Status | `EXIT=0 2026-12-06T23:24:18Z` (`captures/smoke-status.txt`) |
| `complete.json` | `captures/smoke-complete.json`; `stop: null` |
| Step GPU-h | `0.13100657424941245` |
| Held device-h | `0.18667541862931103` (23:13:04Z–23:24:16Z) |
| Card | GPU 0 (`GPU-9be33fd1-…`), `gpu0.lock`; free-memory floor passed |
| Other processes | start `{count: 0, memory_mib: 0}`; end `{count: 0, memory_mib: 0}` |
| Best tree / prediction | `c5d50921907f4c1b684397abe6edefeaeae8a491cecb1f1b9683a628bd61caa3` / `39594c342c8885d3ffb150321b565d48ce5b572492d9b8e7b2056c2d75cb6e9a` |
| Suites | `5ec6df008636216959e30bdb83d282e73425a92a1cfd82a71053cb1cd50334c3` |

The cell was produced by the reviewed launcher with the exact signed inputs and the
accepted preflight. It is the first grid cell; `gen_jobs.py` counts 395 remaining.

## Detached production run

| Field | Value |
|---|---|
| tmux / pane pid | `p4p2-grid-20261207` / `1412272` |
| Driver | `run-p4p2-all.sh` → `run-grid.sh` → `run-learning.sh` |
| Start | `2026-12-06T23:25:15Z` |
| Status files | `run/all.status`, `run/grid.status`, `run/learning.status` |
| Logs | `run/grid.log`, `run/learning.log`; per-cell `run/fits/`, `run/learning/` |
| Lanes | 8, one GPU per lane, balanced by 0.8B/4B cost (loads 124/124/124/124/124/123/123/123) |
| Remaining grid cells | 395 |
| Learning cells queued after `select full` | 72 |

Every `fit` is one fresh process with a per-cell `fit.lock`, the reviewed `gpuN.lock`,
`gpu-lease.jsonl`, `lease-start.json` and `lease-receipt.json`; one completed attempt per
cell, and a failure touches a global STOP rather than retrying. Empty cards are taken
first; a shared card must satisfy the same free-memory floor. `gen_jobs.py` skips any
cell that already has `complete.json`, so a lost worker round cannot duplicate the first
cell.

Orchestration hashes (also in `MANIFEST.sha256`):

| File | sha256 |
|---|---|
| `launch/run-grid.sh` | `cac252d177a2a33f4c7bd2ca811c8300c4c2fe2059cda48368d7b1aa53a4a322` |
| `launch/gen_jobs.py` | `2f45dcc8f63d3023585b175bf602cecf2b3c34752a55b6a9937c777130aae228` |
| `launch/run-learning.sh` | `36e9f696b656a475fcd37676ccc8c49ded5c8820a25b249592236d415eada001` |
| `launch/gen_learning.py` | `d62da573f9a1b091b4680013e3bc435363e362c2702d993b9c65ac32194c184a` |
| `launch/run-p4p2-all.sh` | `7f55059c70ffb254b336967e352cf0df7a041da91c8080b3a1c6e0c1dd0f3a33` |

## Tests and checks

- `roster` rc 0; `authorize` rc 0, byte-identical on the original and re-check run.
- The reviewed launcher's own guards ran on every invocation: `-IB` isolation, clean
  caller at `a951e25c`, one signed launch commit, exact preflight, admitted grid cell,
  per-cell lock and GPU lease.
- `run-grid.sh` and `run-learning.sh` pass `bash -n`; `gen_learning.py` compiles.
- First cell: `complete.json` present; `checkpoint_digest`, `predictions.json` and
  `suites.json` written; `stop: null`; no foreign process on the card at start or end.
- No proposal-level predictions, training rows or local diagnostics are copied off the
  data host; this record carries counts, bindings and hashes only.

## Next

1. The next Compute round looks up tmux `p4p2-grid-20261207` and the status/log paths;
   it does not resubmit. It reports cells done, held and active GPU-h, any STOP, and the
   first point at which held GPU-h passes 255.
2. On `GLOBAL STOP` or a non-zero fit: preserve the cell, do not rerun it under the same
   `--attempt`; report the STOP with the attempt directory and log line.
3. When `run/all.status` is `DONE grid+learning`: seal the private artifact tree on Ada,
   run the final `select`/`calibrate` checks, and prepare the aggregate/hash handoff for
   the arms freeze. The independent review of the sealed record is required before any
   value is used. The private predictions and training rows stay on the data host.
4. Test/evaluation release and the D.3b launch each need their own authorization; this
   record does not open either.

## Decided alone

Resumed the interrupted launch instead of resubmitting it; accepted the completed first
cell as the first grid cell after confirming its binding and `stop: null`; added a
learning-curve driver so the full signed 468-cell roster runs in one detached session;
kept the grid in tmux and recorded its stable name and pane pid before submission. No
signed condition, cap, host binding, input or pin was changed.
