### Parallel experiments and budgets

**R1-BC-PARALLEL-DEC19 · 19 December 2026.** The author authorized parallel work, additional
compute and execution of these three studies. The operating limits below implement that decision.
This order supersedes the wait for §4A in Local -70, the desk-only limit for the SGD-DL pilot
and the D.3c scheduling deferral. It preserves the three questions, all prior attempts and closed
reads. Start independent engineering now. Each evidence stage proceeds on its own merits.

| Work | Where to run | New allocation | First action |
|---|---|---|---|
| B §4A · running | deepthought2, existing L40S pair and CPUs. Existing deepthought copy and Mac relay | No change to R1-B-4A-CONFIRMATION | Keep -63 running, monitored and blind. Preserve its audit, release, storage and leases. |
| B §4F · four policies | NEMO2 H200 first. TOpAS A100 fallback. Use an independently qualified configuration | 2 GPU-h engineering, 2 GPU-h for both refits, 260 GPU-h for campaigns, 48 CPU-h for audits | Compute submits a bounded dual-service test. Local implements the deployment and Science fixes the design from -70 in parallel. |
| B D.3c · harder tasks | TASL-7 proposer and TASL-2 worker plus A5, both RTX 4090 | 128 GPU-h across both cards including engineering and audits, 144 production campaigns | Repair and recheck the Linux test failure on TASL-7. Check TASL-2 connectivity and environment independently. |
| C §4E · SGD-DL | One free TASL-7 RTX 4090 lease | 2.25 GPU-h total including restoration and up to 64 development roots | Local implements the v1.1 wrapper. Compute stages training files and measures two restoration roots. |

**Scheduling and charges.** The additional GPU ceiling is **394.25 GPU-h**. Charge actual held
card-seconds across devices, including staging on leased cards, failed starts and retries. One hour
on two cards consumes two GPU-h. No pooling between allocations or borrowing from §4A. Keep a
ledger per line with job ID, attempt, host, resources, committed and spent time, remaining allowance,
and receipt path. Reconcile active reservations before each submission. Fit the next complete unit
and recovery allowance within the balance. Stop admitting work on uncertainty or insufficient
balance. Preserve incomplete units, report the gap and never select a smaller sample after seeing
outcomes. Time limits protect resources only. A timeout cannot assign a scientific result.
Use the tighter of these limits and the approved stage limits. Record CPU, memory, storage, retries
and call bounds in each card. No paid API or external cloud purchases.

Use separate directories, seeds, locks, ports, services and failure records. Reserve deepthought2
for -63. Use deepthought for its copy and scheduler submission without taking its reserved resources.
Use dual-v100 for eligible CPU checks and offline work, and GPU1 for compatible small checks
within the relevant allowance. Keep GPU0 for the desktop. Use the Mac for dispatch, synchronization
and short CPU analyses. Before moving a paired audit, verify the approved environment and
cross-host equivalence. On TASL-7 overlap only disjoint resources. Release the SGD-DL card at a
complete root boundary for a ready D.3c pair. A missing TASL-2 does not hold up C or §4F.

#### B §4F deployment

Use the [four-policy proposal](https://github.com/dowlingwong/Agent_paper_B/blob/bed87780b82c6fa652f84c125965600e560c356a/reports/20261219-70-paperb-4f-four-policy-preparation.md)
with this order replacing its scheduling and cost assumptions. On **new starts** compare
Kev-Decision and Kev-Pred, with fitted LADDER and History-only on the same starts. Exclude the
§4A pilot, confirmation and D.3 rosters. Verify seed and configuration separation. Keep all four
policies of each start on one hardware class with the same proposer. Freeze the primary difference,
precision, analysis, sample size and missingness before launch. The planning envelope is at most
364 starts, 1,456 campaigns, 20 runs and 80 manager calls per campaign, and 50 audit fits per
start (18,200 maximum). At 203–364 starts the L40S estimate is 145–260 GPU-h before retries.
Measure throughput and reserve headroom for the chosen hardware before committing. The larger
worst-case estimates in -70 do not expand this allocation. If the design cannot fit, report the
feasible precision to Science before any evidence run.

1. Check live HTCondor offers including CPUs, memory, disk, remaining duration and container support.
   Use a new isolated submit directory and job ID. Verify assigned devices, pinned binaries, model
   digests and read access inside the job. Stage approved files into TOpAS explicitly. Never assume
   shared ETP mounts. A queued job is distinct from an allocation or a passing test.
2. Keep §4A's two-device validation intact. Use a separate §4F configuration for one-card operation.
   On synthetic prompts load the Gemma proposer and Kev service together. Verify binding to the
   assigned device, forecast validity, repeatability, service isolation, peak memory under representative
   context, sustained latency and teardown. Check storage and recovery at a complete start boundary.
   Test the fallback independently when needed. Change hardware only under the stage's matching rules.
3. Run the two locked refits and paired search under their approved scope. Collect complete four-arm
   starts with paired ten-seed audits. Preserve rejected attempts and all outcomes. Never add arms,
   analysis reads or files to §4A. Do not wait for its result or use it to pick the comparison.

**19 Dec deployment checks.** Apply [design v2](https://github.com/dowlingwong/Agent_paper_B/blob/07bdc78c5b6f8db4c8e402ce256a00905c941b25/reports/20261219-sci-packets/B4F_DESIGN_V2_SCIENCE_RULING.md)
and [Compute -75, addenda 4–6](https://github.com/dowlingwong/Agent_paper_B/blob/07bdc78c5b6f8db4c8e402ce256a00905c941b25/tasks/compute/20261219-75-h200-single-card-dual-service-test.md).
Check both sides of the match with a concrete dry-run job and the raw slot advertisement.
A standalone HTCondor `Start` can be undefined when the expression depends on `TARGET`.
The [TOpAS check](https://github.com/dowlingwong/Agent_paper_B/blob/055b868c630a3e618e607b517b9b19c97e5ca8af/reports/20261219-13-a100-match.md)
matched one A100, 3 CPUs and 65,536 MB of RAM. Recheck live resources at submission.
Transfer pinned input files explicitly. For the corrected A100 probe use the
[verified v3 bundle](https://github.com/dowlingwong/Agent_paper_B/blob/18959959df02744ebc3e34d0c1e7d1d2edbf539c/reports/20261219-16-a100-repair.md).
Immediately before submission re-read the current task and verify the submitter, attempt ledger,
manifest and card assignment checks against that revision. Record the attempt before submitting.
Keep the first two attempts and charge all allocated time. The pilot's CUDA library contains only `sm_89` kernels.
For A100 engineering use the [Track P v2.2 GPU image](../reports/trackp_v22_20261123/V22_BUILD_20261124.md)
whose [build recipe](../../../r1/scripts/htcondor/docker/Dockerfile) includes `sm_80` at llama.cpp
`620d2225c`. Keep both model digests fixed. Record executable and CUDA library hashes, image digest
and service arguments. Qualify isolated and shared service replays before research use.

Prespecify representative timing inputs, arm weights and overheads. Let `c` be measured GPU-hours
per campaign on that one configuration. Freeze `N = 7 × min(52, floor(260 / (30.8 × c)))` before
exposure. This reserves 10% over the projected cost of four campaigns per start. Require two or
more starts per task or return to design review. Keep the primary comparison descriptive at every N.

