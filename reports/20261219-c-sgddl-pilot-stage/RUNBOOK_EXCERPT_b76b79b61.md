<!-- Verbatim excerpt of docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md at research main b76b79b61, lines 55–90 and 147–175. -->
**R1-BC-PARALLEL-DEC19 · 19 December 2026.** The author authorized parallel work, additional
compute and execution of these three studies. The operating limits below implement that decision.
This order supersedes the wait for §4A in Local -70, the desk-only limit for the SGD-DL pilot
and the D.3c scheduling deferral. It preserves the three questions, all prior attempts and closed
reads. Start independent engineering now. Each evidence stage proceeds on its own merits.

| Work | Where to run | New allocation | First action |
|---|---|---|---|
| B §4A · running | deepthought2, existing L40S pair and CPUs. Existing deepthought copy and Mac relay | No change to R1-B-4A-CONFIRMATION | Keep -63 running, monitored and blind. Preserve its audit, release, storage and leases. |
| B §4F · four policies | NEMO2 H200 first. TOpAS A100 fallback. Use an independently qualified configuration | 2 GPU-h engineering, 2 GPU-h for both refits, 260 GPU-h for campaigns, 48 CPU-h for audits | Compute submits a bounded dual-service test. Local implements the deployment and Science fixes the design from -70 in parallel. |
| B D.3c · harder tasks | TASL-7 proposer and TASL-2 worker plus A5, both RTX 4090 | 80 GPU-h across both cards including engineering, at most 144 production campaigns | Repair and recheck the Linux test failure on TASL-7. Check TASL-2 connectivity and environment independently. |
| C §4E · SGD-DL | One free TASL-7 RTX 4090 lease | 2.25 GPU-h total including restoration and up to 64 development roots | Local implements the v1.1 wrapper. Compute stages training files and measures two restoration roots. |

**Scheduling and charges.** The additional GPU ceiling is **346.25 GPU-h**. Charge actual held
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
#### C SGD-DL pilot

Follow [DACBench v1.1](../proposals/DACBENCH_DEFINITIONS_20261215.md#c--sgd-dl-checkpoint-forks).
Use only CIFAR-10 training batches in canonical order, 45,000 for training and 5,000 for validation.
Deny test loading. Hash the split and pin deterministic FP32, seeds, optimizer and sample order.
Publish the prediction digest before computing any validation map. Keep engineering roots out of
the development sample. Use one root per prefix rate and compare all three epoch-six actions from
the uninterrupted checkpoint and two fresh restores through epoch ten (100 epoch units total).
Stop on any state, tensor, batch, loss or sibling mismatch. Record timings and peak memory.
After restoration passes, use up to 64 new development roots balanced between the two prefixes,
with the exact count fixed before the run. Check support, rank, divergences and failures with the
v1.1 rules. Report only pilot feasibility and development results. No held-out evaluation, larger
collection, new autoresearch forks or trajectory training under this allocation.

The [restoration receipt](https://github.com/dowlingwong/Agent_paper_B/blob/320e28a9167d85dd3e86aa478036539a74fb7074/reports/20261219-09-sgddl-receipt.md)
records 100/100 epoch units on the TASL-7 RTX 4090, with 0.017873252 GPU-h charged.
Start the development ledger at 2.232126748 GPU-h remaining. Reuse this qualification for the
verified implementation and environment. Report any pin changes before relying on it.

**Dispatch.** Coordinator publishes the changed cards immediately. Compute owns submissions and
recovery. Local owns implementation and affected tests. Send ready records to Science independently.
For each evidence stage bind execution, scoring, specified reads, reporting and publication in one
Science ACCEPT and PLAN entry, then launch and collect automatically within those limits. No repeat
budget vote within scope. Reuse the existing watcher and [batch procedure](BATCH_EXECUTION.md).
Log the next clearing event for an unavailable host or failed dependency and continue the other lines.

### Research scope and resource priority

**R1-BC-ICML-FOCUS · 16 December 2026.** Freeze new directions until the author changes
