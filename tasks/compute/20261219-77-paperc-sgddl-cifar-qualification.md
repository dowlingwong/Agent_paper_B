# compute/20261219-77 — P0 (C) · SGD-DL CIFAR train-only restoration: environment and 100-epoch qualification on TASL-7 4090 (tier 2 now)

for: compute · written 01:52 CET 19 Dec · after -76's qualification; needs Local -78's code.

Authority: owner instruction of 19 Dec relayed by Codex ("我同意你说的建议并行的三件事，以及新资源分配。去做，修改现有实验顺序和新增计算预算，修改 runbook，启动新实验"), recorded by Codex as R1-BC-PARALLEL-DEC19 (PLAN, runbook, canon on `codex/bc-parallel-20261219`, merged on delivery). It supersedes "after §4A" and "Mac only" **for these three work items only**. **-63 stays untouched and first**; nothing here may touch deepthought2's L40S pair, the confirmation roots, or charge anything to -63. Engineering and qualification (tier 2) launch now; any evidence stage starts only after Science ACCEPT and its PLAN row, which I obtain. Count every failed attempt against the cap. All remote submissions are recorded with their IDs in your report.

**Cap (C): 2.25 GPU-hours including all checks and failed attempts.** On the TASL-7 RTX 4090 under its own lease (D.3c's lease first when both are ready): build the environment for Local -78's train-only restoration code, verify checkpoint save/restore byte-equal, and run one **100-epoch qualification** on the CIFAR training split only (no official test split is touched or loaded). Report environment digest, epoch time, GPU-hours, determinism of restore, and the measured cost of one development root. **The development run (at most 64 roots) starts only after Science ACCEPT and PLAN**, which I obtain from your report and Local's.

## Addendum 1 · 01:56 CET 19 Dec · scope (R1-BC-PARALLEL-DEC19)

Single training split, **two engineering roots and three actions**, 100 epoch units, then at most 64 development roots, all within 2.25 GPU-h. Stage the environment on TASL-7 now, even before Local -78's code arrives and while -75 waits. No official test. One stage decision and PLAN entry per evidence block (I obtain them).

## Addendum 2 · 01:56 CET 19 Dec · implementation by Codex (owner relay)

**The restoration code comes from Codex** (separate branch, posted on `coord/infra`), not from Local; Local reviews it. Stage the environment now; run the restoration qualification with Codex's code once posted and I add its tip here. You remain the only remote submitter.

## Addendum 3 · 02:02 CET 19 Dec · Codex's restoration code is posted — run the engineering check

Branch `codex/bc-sgddl-restore-20261219` at **821ad18f54f610b484ac81fceb20ffeffd3c66bb** (parent research main 710ca9c14); note `coord/infra` 446999cd2 `reports/20261219-06-c-sgddl-restore.md` (script SHA-256 9fa712b5…). Follow that note exactly: fresh output directory; receipt pins interpreter, code bytes, package versions, machine, GPU UUID, CUDA libraries; check card and lease, prediction digest before any validation map, seed collision checks against existing registries; `CUBLAS_WORKSPACE_CONFIG=:4096:8`, single threads, `CUDA_VISIBLE_DEVICES=$LEASED_UUID`; command `python3 -B r1/c3/sgd_dl_restore.py --device cuda --commit 821ad18f… --train-dir "$TRAIN_ONLY" --out "$FRESH_OUT"`; CIFAR-10 `data_batch_1`…`data_batch_5` only (reject wrong checksums or symlinks; no official test access); engineering roots 0 and 1 only. PASS needs all 100 epoch units with live branches and both reloads identical as the note lists. Record actual card time (estimate 0.042–0.111 GPU-h). The 64-root pilot needs Local's development logic, a stage ACCEPT and PLAN. Inside the 2.25 GPU-h cap.
