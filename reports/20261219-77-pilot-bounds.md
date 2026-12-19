# compute/20261219-77 — C SGD-DL 64-root development pilot: measured bounds, no-resumption rule, cost guard, pre-admission checks and raw-trace plan

- **Task ID / base.** `compute/20261219-77` addendum 7 (tier 2 preparation for the C §4E
  development pilot; **no submission, run, GPU lease or CIFAR data read**). Fetched coordinator
  card `fbac1cb748d7d727a146e8a4db4faeb1687b584c`, `origin/main`
  `d4f06c705067cbaa4ac9065ef2af6444ad79fc75`, `origin/coord/compute`
  `00c39fa2d78d828b703790a453da0d0b57f838e7`, `origin/coord/infra`
  `4e87d725d5246ef04a7db7d46e0bfc9ba8b35474`. **Pause/holder checked first:** `PAUSED` absent;
  holder `76a2b79d-…` pane `%40` live; queue RUNNING. No new worktree or local branch; **-63
  untouched and first**; D.3c P2 preserved; no protected read.
- **Read inputs.** Card addendum 7; `reports/20261219-c-sgddl-pilot-stage/STAGE_REQUEST.md`
  (request `2634467e…`); Science ruling `reports/20261219-sci-packets/C_SGDDL_PILOT_STAGE_SCIENCE_RULING.md`
  (REVISE, item 3); Codex receipt `coord/infra` 320e28a91
  `reports/20261219-09-sgddl-receipt.md`; Codex seed audit `coord/infra`
  `reports/20261219-17-sgddl-seed-check.md` (seed plan `7c46a5bd4963c60eeddb086c9a294a9d949e9a87180dde4223d4fab574ea5762`,
  stage inputs `9b850d1d99a7740d991957a097d3ab7baa785ac68479fe126adb5ca452b29b93`); Local
  `-78` addendum 6 (branch `88a072a6098409837f497a3e5bc3680d8487f5d5`, pilot source
  `84df7cd3…`, restoration source `9fa712b5…`); Local `-74/-78` report; TASL-7 read-only
  host/path/environment metadata at 01:47–01:50Z (no CIFAR file bytes opened).

## Bounds (to be applied by Compute as sole submitter after Science ACCEPT + PLAN)

| Resource | Bound and admission enforcement |
|---|---|
| **CPUs** | One locked disjoint 4-CPU group on TASL-7, **CPUs 4–7** (`flock -n ~/r1_locks/cpus-4-7.lock`, `taskset -c 4-7`), same set as -77; read live locks first and never overlap D.3c or another lease. Single-thread env: `OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1`, `CUBLAS_WORKSPACE_CONFIG=:4096:8`. Locks released cleanly at exit. -77 locks were released and no compute apps were present at 01:47Z. |
| **Host RAM** | Hard ceiling **8 GiB for the process tree** (`MemorySwapMax=0`) in a delegated cgroup v2 scope (`systemd-run --user --scope -p MemoryMax=8G`, available on TASL-7: user systemd running and memory controller present), plus a monitor that kills the process group and records a STOP/infrastructure failure above 8 GiB. Admission requires `MemAvailable ≥ 16 GiB`; at 01:50Z TASL-7 had 62,162,652 kB available. |
| **GPU memory** | Measured -77 peak torch-allocated memory **740,194,816 B (706 MiB)**. Pilot ceiling **2 GiB (2,048 MiB)** GPU memory, ≥ 2× the measured peak. Admission requires exactly one visible GPU matching the lease UUID `GPU-ab72fb4a-f3de-6e37-f03b-4b92654babb1` (`CUDA_VISIBLE_DEVICES` unchanged for the whole job), no foreign compute apps (`gpu-before.pids` empty), and `memory.free ≥ 21,000 MiB` (24,025 MiB free at 01:50Z). UUID mismatch or foreign process = STOP before any training. |
| **Storage** | Measured -77 results: root-0 **2,839,059 B**, root-1 **2,840,651 B** (108 files total; checkpoint ~2.365 MB per root). 64 roots (32 per prefix) = **≈181.75 MB (0.173 GiB)**; 2× headroom **≈363.5 MB (0.34 GiB)**; plus the 5 GiB batch free-space margin requires **≥ 5.4 GiB free** on the output volume. TASL-7 had 311,010,960 KB (~296.6 GiB) free at 01:50Z. Fresh exclusive output directory; parent/logs kept separate from results; no reuse. |
| **Calls** | **Zero paid API calls or external cloud/network model calls**; no model service, no keys read; local torch training only; official `test_batch` never staged or read and `split="test"` denied before I/O (training-only copy of `data_batch_1..5`). |
| **Task wall timeout** | Hard task timeout **1,800 s** (`timeout --signal=TERM --kill-after=10s 1800s`) and outer lease watchdog killing the process group and releasing the two locks at **1,830 s**. Worst-case held card time ≤ 1,830 s = **0.508333 GPU-h**, inside the remaining balance. |

## Recovery rule: no resumption

**One attempt only.** The launcher performs one invocation on a fresh output directory
(`out_dir.mkdir(exist_ok=False)`; a second invocation refuses before writing) and has no
automatic retry or resume loop; exceptions write `STOP.json` and exit, and our outer wrapper
does not relaunch. On an infrastructure failure or a release of the card for a ready D.3c pair
(only at a complete root boundary), the pilot **stops incomplete**: completed roots and the
failure/STOP record are kept and reported, the missing roots are reported as not run, and nothing
is resumed, replaced or repeated in this stage. No sample is shrunk or replaced after outcomes.

## Cost guard against actual spend

- Booked C spend before launch: **0.017873252 GPU-h** (-77 qualification); C cap **2.25 GPU-h**;
  remaining **2.232126748 GPU-h**.
- Whole 64-root estimate: 64 × 0.0035746504 = **0.2287776256 GPU-h** (linear from -77:
  0.017873252 × 20/100 per root); with guard **0.5 GPU-h**:
  `0.017873252 + 0.2287776256 + 0.5 = 0.7466508776 ≤ 2.25` → **PASS**; remaining after guard
  **1.5033491224 GPU-h**.
- Hard wall timeout 1,800 s = 0.5 GPU-h and outer watchdog 1,830 s = 0.508333 GPU-h keep actual
  held time within the remaining balance even on a full timeout (`0.017873252 + 0.508333 = 0.526207
  ≤ 2.25`; remaining 1.723793 GPU-h).
- Actual held card-seconds (including startup/staging) are charged from the lease start. At each
  complete root, update actual spend and stop before admitting the next root if the remaining
  balance cannot cover the whole root plus recovery. Preserve incomplete evidence and report the
  gap; no borrowing from §4A, §4F or D.3c.

## Pre-admission checks (all must pass or the launch is refused)

1. **Authority and queue:** no pause; holder matches; card + Science ACCEPT + PLAN entry for this
   stage; Coordinator technical acceptance and publication of the final pilot code; exact launch
   commit; remaining balance as above.
2. **Deployed code:** `git rev-parse HEAD` = `88a072a6098409837f497a3e5bc3680d8487f5d5`; clean
   deployed tree; `sgd_dl_pilot.py` sha256 `84df7cd3c5bad4e23d675723dd77381367795b2c6392cd950be0f49f622631b`;
   `sgd_dl_restore.py` sha256 `9fa712b57048b175bf5e2fd2cd1d4a394b9ea70b7a20b3af297bcde603def61d`;
   `--commit` argument equals deployed HEAD; fresh output directory (refuses if it exists).
3. **Environment equal to -77 receipt:** interpreter
   `/home/dowling/r1_tracks/t1_tasl/envs/torch312/bin/python` (Python 3.12.16, torch 2.6.0+cu124,
   NumPy 2.5.4), CUDA 12.4, driver 580.196.07, cuDNN 90100, GPU
   `GPU-ab72fb4a-f3de-6e37-f03b-4b92654babb1`; exactly one visible GPU matching the lease;
   GPU0 + CPUs 4–7 locks acquired; free GPU ≥ 21,000 MiB; no foreign compute apps; host RAM
   ≥ 16 GiB available and 8 GiB scope limit; disk ≥ 5.4 GiB free. Reuse -77 qualification only if
   every one of these dependency hashes/values matches; any mismatch refuses the launch.
4. **Seed roster:** `plan_roots(64)` digest
   `7c46a5bd4963c60eeddb086c9a294a9d949e9a87180dde4223d4fab574ea5762`; 64 roots balanced 32/32
   between prefixes 0.001/0.01 (even/odd roots), 1,280 planned epoch units, 726 distinct seeds,
   zero collisions across 109 registries and the 8,021,776-record LeadingOnes ledger
   `530546d9…`; engineering roots 0/1 under `split="engineering"` excluded from development
   `fit` roots; stage-inputs digest `9b850d1d…` matches the published seed audit.
5. **Data/order/split digests:** training-only dir with official CIFAR-10 `data_batch_1..5`
   only, MD5s `c99cafc1…, d4bba439…, 54ebc095…, 634d1841…, 482c414d…` and pinned SHA-256s
   (same five as -77 `train.sha256`); canonical order; 45,000 train / 5,000 validation split;
   `batches.meta`/`test_batch` absent or denied; loader test-split denial demonstrated before
   I/O.
6. **Attempt ledger and budget:** no prior pilot attempt; write durable intent (stable remote
   name, host, kind, key) before launch; one attempt, no auto-retry; booked spend
   `0.017873252`, remaining `2.232126748`, guard check as above; no other active C job; `-63`
   and D.3c files/leases untouched.

## Raw-trace verification after the run

Before Local's summary-only analysis, Compute will verify the raw output tree and publish a
manifest on `coord/compute`:

- **Completeness:** 64 root directories `root-0`…`root-63`; each has `root_record.json`,
  `complete.json`, `root_record.schema` `paperc_sgd_dl_pilot_root/v1`, `split="fit"`, matching
  root/prefix/seed roster; `checkpoint.pt` with its `manifest.json`; `prefix-1.json`…`prefix-5.json`
  unless a recorded prefix failure stops the root (empty root kept, zero forks, not replaced);
  `action-0`…`action-2` each with `action.json` and `epoch-6.json`…`epoch-10.json` unless a
  recorded divergence stops that action (trigger kept, 20 assigned from trigger onward, earlier
  epoch-6 target kept); root `complete.json` equals `root_record.json`; `summary.json` matches
  `COMPLETE.json` hash when complete, or `STOP.json` equals the recorded infrastructure stop;
  missing roots on an incomplete stop are reported as not run, never replaced.
- **Hashes:** SHA-256 every regular file under the fresh results directory, emit a sorted
  `manifest.json`/`manifest.sha256` listing relative path, size and SHA-256 for every file
  (including checkpoint, traces, action/root records, config, summary/STOP), verify
  `checkpoint.pt` and state fingerprints against root records, verify no non-finite values except
  recorded divergences, and publish the manifest digest and counts (roots completed/missing,
  files, bytes) on `coord/compute` before Local scoring. The raw tree and STOP records are
  retained. **Stated before the work:** task `compute/20261219-77` addendum 7; base
  `origin/coord/compute` `00c39fa2d`; next action was to measure the bounds from the -77 receipt
  and TASL-7 and write this report; no launch is requested or made here.
