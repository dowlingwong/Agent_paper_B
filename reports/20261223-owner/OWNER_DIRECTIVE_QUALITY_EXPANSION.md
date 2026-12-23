# Owner directive · 23 December 2026 · received 22:38 CET

The wording as received.

Owner directive (23 Dec 2026) — Publish R1-BC-QUALITY-EXPANSION-DEC23 & R1-BC-QUALITY-X2-X1-DEC23 ("推 main") and accelerate parallel execution via HTCondor GPU clusters:

1. Reconcile & Publish to main ("推 main"):
   - Check holder and unpaused state first. Fetch `origin/main` (3afee9259) and cleanly integrate the Author's uncommitted canonical updates in `/Users/wongdowling/Documents/agent_paper_B` (`docs/r1/PLAN.md` rows `R1-B-4A-REPEAT-1878`, `R1-BC-QUALITY-EXPANSION-DEC23`, `R1-BC-QUALITY-X2-X1-DEC23`, `docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md`, `docs/r1/runbooks/PAPER_BC_PREDICTION_PLANNING.md`, `canon/PAPER_B_PLAN.md`, `canon/PAPER_C_PLAN.md`, `canon/PAPER_BC_PLAN.md`, and related local canonical/runbook edits).
   - Verify `git diff origin/main -- docs/r1/PLAN.md` is additions-only in §10, run `plan_row_check.py` and `analysis_guard.require_d8_confirmation()`, and publish to `origin/main` via merge commit (no squash, rebase, or force-push).
   - Immediately update `STATE.md`, create/supersede the corresponding role cards on `coord/coordinator`, and signal all newly runnable roles (`tools/paperbc_flow.py signal <ROLE>`).

2. Hard Protection on §4A (`deepthought2`) & Immediate Right-Sizing of §4F:
   - Keep `deepthought2` strictly protected for `R1-B-4A-REPEAT-1878` (`slot 1878` single blind repeat -> remaining 11,282 audit fits -> `local-60` single-use release -> single Science result verdict -> Writer 114 confirmation fields). Stage zero competing CPU, GPU, or `/work` I/O on `deepthought2`.
   - Apply the §4F right-sizing rule immediately (`N <= 84` starts / `<= 60 GPU-h` cap or offline replay fallback at the 24 Dec checkpoint) so `E3, E4, E5, E2, E6, X2, X1` take first claim on GPU capacity.

3. Maximize Throughput on HTCondor GPU Clusters (TOpAS A100 + ETP/NEMO2) & Parallel Hosts:
   - Use HTCondor (submitted from `deepthought` schedd to `c03-001-140.gridka.de` TOpAS A100 and `f03-001-140-e.gridka.de` ETP/NEMO2 L40S/H200) as the primary high-concurrency GPU engine for `E3`, `E2`, `E6`, `X2`, and `X1` (and containerized `E5` starts if faster than waiting on serial TASL cards), while using idle `TASL-7` RTX 4090 immediately for `E4` (`CIFAR-10 SGD-DL`, where environment/restoration is already verified) and `TASL-7 + TASL-2` / idle `Ada` cards (4–7) as parallel lanes.
   - To make HTCondor jobs match and finish fast:
     (a) Shard multi-start stages across independent `root_id`s so dozens of HTCondor GPU slots run concurrently under `BATCH_EXECUTION.md`, while keeping all arms of any single paired start on the SAME hardware class and pinned Track P v2.2 container image (`sm_80` / `sm_89` verified, `R1-HOST-FREE`).
     (b) Keep `request_disk <= 35,000,000 KB` (`R1-TRACKP-I2-DISK`) and lean RAM/CPU ClassAds so jobs match available A100/L40S slots immediately rather than idling in queue.
     (c) Follow `ABC-STORAGE-20261219`: build one hash-pinned minimal code/input archive per stage (never assume `/work` or `/ceph` mounts on TOpAS workers), transfer explicitly into job sandboxes, unpack in node-local scratch, and use one atomic durable claim + worst-case GPU-second budget reservation per start.
     (d) Require `Compute` to run `condor_q -better-analyze` within 10 minutes on any queued ClassAd that has not matched, diagnose constraints immediately, and continuously refill free slots across independent starts without per-root manual confirmation.

4. Immediate Wave-1 Parallel Dispatch & Continuous Stage Pipeline (`R1-BC-CONTINUOUS-DISPATCH` / `R1-BC-STAGE-SCOPE`):
   - Right now (0 GPU wait):
     * Dispatch `Local` / `Compute` on `E1` (`R1-C1-SEVERITY-READONLY` C1/L1 exact five-class loss breakdown, 10-seed audit-SE drop check, parameter-family × phase table, and 15–20-case dev incumbent-poisoning replay — staged strictly off `deepthought2`).
     * Dispatch `Writer` on Paper C `decomposition.tex` (`G_full = 0.00147344` grid arithmetic + `56.41%` observable-gain column) and the 11-slide dual-unit (`sigma_d` + raw pp/AUC) standalone deck.
     * Pipeline `Local` and `paperb-science` to prepare and review the pinned Tier 3 stage packets in priority order: `E4` (`SGD-DL` multi-stage Q2 + Q1 timing) & `E3` (`Kev-4B-NoEdit` + 140-root `2×2` fork) -> `E5` (`D.3c-Core` 24 starts × 3 arms) -> `E2` (`compute-68` + closed-loop `A2-PriorDecay` 126 starts) -> `E6` (`§4B-Core` `W=5 vs 40`) -> `X2` (`L3` LONO zero-shot & `M3` Nemotron-Lightning transfer) -> `X1` (168-start / 672-campaign end-to-end `2×2`).
   - As soon as each stage receives Science `ACCEPT` and its PLAN binding, launch directly on HTCondor / eligible GPUs in the same round without waiting for another routine Author vote. Enforce the approved ceilings (`100 GPU-h / 100 CPU-h` for `E1–E6`; `125 GPU-h / 30 CPU-h` for `X2 + X1`), preserve all STOPs and other users' processes, and report active HTCondor slot counts, match status, and first batch progress in Chinese.
