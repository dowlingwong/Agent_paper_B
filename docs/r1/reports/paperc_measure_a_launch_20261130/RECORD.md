# Paper C measurement (a) — launch record

**Task:** `compute/20261130-10` (launch Paper C measurement (a) now; the new signed card of the
30 Nov 10:20 CET round). **Base:** `origin/main` `cf4ed93bd8f88d50734a1b7564c22ec45c8a9e47`.
**Deliverable branch:** `compute-20261130-10-paperc-a-launch`.
**Record branch tip:** see the report on `coord/compute` (the tip is reported there because a
record cannot contain its own commit hash).

**Status: RUNNING in a detached tmux session on deepthought.** Preflight PASS; the run was
launched from the signed note's exact code, plan and runtime. No STOP at launch. The wrapper
seals the scene on exit (success or STOP). The completion summary is reported in the next
Compute round.

## Authorisation and bindings (checked against published `main`)

| Item | Value |
|---|---|
| Launch note | `docs/r1/authorizations/paperc_measure_a_20261127.md` |
| Note sha256 | `f812aa611e67f6e4200fbaabf1375706235dffc34501bd7b9794d9d1e09a1694` |
| PLAN row | `R1-PAPERC-MEASURE-A-LAUNCH` contains that exact note sha256 (1 line) |
| Joint review | `docs/r1/reviews/PAPERC_MEASURE_JOINT_BINDING_REVIEW_20261130.md` sha256 `7acd61c221eb77c54e798963e2ac301bf92eeee82c680961f5fe974354606bd0` |
| Review binding | contains `Code-Commit: 9f8edcc12a313fba89b58c31ead4b6b34982ff72` and `Verdict: ACCEPTED` |
| Code pin (`paper_commit`) | `9f8edcc12a313fba89b58c31ead4b6b34982ff72`; ancestor of `origin/main` = yes |
| Plan sha256 | `3638543c5a3b9fdb83bee947625d6778e40d3387bedf741d12327bdb25ec74db` |
| Runtime sha256 | `fdf2fbf33f68af9ddb8eda3af01bf62154168e2c7cf42f6a1ba4de3a4f0e624f` |
| Workers | 16 (signed) |
| Registry | `paperC/seeds/registry_v1.json` sha256 `15ed0260952ace21c635c4c06dadbbe3bf41c8a4a557f9cce30f8842c495f0f9` |

The (a) launch does not need the (b) registry extension; `paperc_guarded_first_instances` is a
(b)-only block and the current registry is the one the (a) note names.

## Plan reproduction

From the clean code checkout at `9f8edcc1`, with the published checkout at `cf4ed93b` as input:

```sh
PYTHONPATH=paperC/src python3 -m paperc.incumbent_audits prepare --paper "$PUBLISHED" --out "$PLAN"
```

The reproduced file is byte-identical to the signed plan sha256 (`3638543c…`). Its counts match
the note and the pre-declaration: **144 memory-mode roots** (4 nodes × 18 instances × 2 modes),
**452 retained edges**, **496 unique node/seed-block/configuration jobs**, **4,960 seed
executions**, and **72 ten-seed blocks** `10,900,000–10,900,719` (first block
`10900000–10900009`, last block `10900710–10900719`).

| node | mode | roots | retained edges |
|---|---|---:|---:|
| digits_mlp | append_only_summary | 18 | 126 |
| digits_mlp | none | 18 | 45 |
| openml_credit_approval | append_only_summary | 18 | 49 |
| openml_credit_approval | none | 18 | 19 |
| openml_ionosphere | append_only_summary | 18 | 41 |
| openml_ionosphere | none | 18 | 20 |
| tabular_mlp | append_only_summary | 18 | 122 |
| tabular_mlp | none | 18 | 30 |

Published input hashes (all match the note):

| Input | sha256 |
|---|---|
| `results/r1/pilot/C3_sweep_index_20261028T033315Z.json` | `812468e26c0901a6cb5b3241f44a46fd4d1d2e498d172b76d63b1e91f6d835ab` |
| `results/r1/evidence/C3_sweep_classification_20261028.json` | `bb6d891c499f0fc187726ed7c8c1e1bce107a029b9106ccb95115989c0c0f1dc` |
| `results/r1/noise/D28_REPAIR_20261027/summary.json` | `3d12ce058c584d862b683bf9e0c79b8c1f7609343c7b62b839c00c4a83c34310` |
| `paperC/seeds/registry_v1.json` | `15ed0260952ace21c635c4c06dadbbe3bf41c8a4a557f9cce30f8842c495f0f9` |
| Sweep 1 harness | HEAD `6adf3859de66c4814fcf376eed59880fbd8eeaf7`, `git status --porcelain --untracked-files=no` empty |

## Preflight (deepthought, 30 Nov 2026 ~09:02–09:05Z)

| Check | Result |
|---|---|
| Worker runtime | PASS against the runtime's `expected_worker`: `python3` = `/ceph/dwong/r1_prepare_20261025/venv/bin/python3`, realpath `…/cpython-3.13.15…/bin/python3.13`, scikit-learn 1.8.0 / numpy 2.4.4 / scipy 1.17.1 / pandas 3.0.3, `package_list_sha256 a089bbf1…` |
| CPU window | 40 logical CPUs, `sched_getaffinity` width 40, load 1.09, 353 GiB RAM free; 16 workers leaves 24 ≥ the required 10 free |
| Paper B priority (R1-PAPERC-30NOV-DECISIONS (3)) | No D.3 audit or arms work on deepthought at dispatch; G.5 runs on TASL-2/TASL-7 and D.3a on Ada card 7. deepthought CPU demand from Paper B: none. CPU work allowed |
| Space | `/tmp` 78.1 GB free, 156,352,335 free inodes; `/ceph` 355.7 TB free |
| Attempt paths | absent before launch |
| Checkouts | `$PAPER` clean at `9f8edcc1`; `$PUBLISHED` clean at `cf4ed93b` with `origin/main` freshly fetched to the same commit |

## Launch

| Field | Value |
|---|---|
| tmux session | `paperc-measure-a-20261130` (deepthought), pane pid 2236953 |
| Attempt | `20261130T0925Z-a01` |
| Start (UTC) | `2026-11-30T09:03:29Z` |
| Scratch | `/tmp/paperc_measure_a_20261130T0925Z-a01` |
| Out | `/ceph/dwong/paperc_measure_a/20261130T0925Z-a01/out` |
| Seal | `/ceph/srv/dwong/paperb/paperc_measure_a/20261130T0925Z-a01` |
| Command | `python3 -m paperc.incumbent_audits run --paper $PAPER --published $PUBLISHED --plan $PLAN --runtime $RUNTIME --scratch $SCRATCH --out $OUT` |

The wrapper (`run_measure_a.sh`, copied to `/ceph/dwong/paperc_measure_a_20261130/`) captures the
host/runtime record before the run and, on exit, copies the plan, runtime, log, status and `out/`
to the seal directory and writes `SHA256SUMS.txt` and `SEAL_STATUS.json`. A STOP scene is sealed
the same way and is not deleted.

## Observed rate and resource note (not a STOP)

The note's sizing uses the earlier 4,660-run Sweep 1 B.2 receipt (22m 44s, 16 workers) and
estimates about 24 minutes / 6.5 worker-slot hours. The observed rate on the D.3 node set is
slower: at `09:13Z`, 8 of 496 configuration jobs were complete, 84 seed rows, 1,126.2
worker-seconds (0.313 worker-hours). A digits_mlp configuration takes ~140 s for its ten seeds
(the first seeds include data/first-run cost; the log's slowest seed was 305.2 s). The observed
first-batch rate is therefore several times slower than the note's 24-minute projection; the run
is expected to take hours, and the exact wall time and worker-slot hours will be reported at
completion rather than projected here.

This is a resource-reporting item, not an evidence-validity STOP: no wall-clock limit decides a
check or outcome (R1-NO-TIMEOUT), the note sets no cap, and all pins are exact. The actual
compute will be reported at completion and the coordinator can decide whether the sizing note
needs a correction. No assertion or request was changed.

## What happens next

1. The wrapper seals on exit. The next round verifies `summary.json` (or `STOP.json`), the seal
   manifest and the per-worker journals, computes the actual CPU hours, and reports the result
   with the independent review.
2. Measurement (b) waits on `local/20261130-14` publishing the registry extension with sha256
   `e1f57ddd…`; it is not started here. The (b) proposer and route are as the signed note says.
3. D.3a and the G.5 `mlgym_fmnist` audit continue in parallel; their standing monitor reports
   cover them.

## Checks and tests

No repository code changed, so no `r1/tests` suite applies. The independent checks are the
binding hashes above, the exact plan reproduction, the worker-runtime probe, the CPU/space
preflight, and the run's own internal checks (published note/PLAN binding, review acceptance,
code and harness pins, plan reproduction, host and affinity, cache hashes).
