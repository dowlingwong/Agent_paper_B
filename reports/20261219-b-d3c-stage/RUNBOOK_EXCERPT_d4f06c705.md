<!-- Verbatim excerpt of docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md at research main d4f06c705: lines 55–90 (allocation and charges) and 135–146 (B D.3c recovery). -->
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

#### B D.3c recovery

Retain the [prior Linux STOP](https://github.com/dowlingwong/Agent_paper_B/blob/10d9b4a3f0e2641b83940f73ce5fedf4100b6c08/reports/20261215-10-linux-receipts-b-stop.md).
Reproduce the timestamp false positive, test a structured comparison with positive and negative
fixtures, and obtain clean matched Linux receipts on the corrected version. Check leases, watchdog,
interpreter and dataset pins. Reuse the [engineering measurements](../reports/d3c_smoke_20261215/D3C_144_CAMPAIGN_PROJECTION_20261215.md)
for CIFAR-10, FashionMNIST and Breakout MinAtar. Preserve the CIFAR worker reserve and separate JAX
environment for Breakout. Verify the two hosts together before the first production unit.
Keep the descriptive 36 starts × A0/A2/A3/A5. The [audit-inclusive projection](https://github.com/dowlingwong/Agent_paper_B/blob/00c39fa2d78d828b703790a453da0d0b57f838e7/reports/20261219-76-d3c-stage-record/budget.json)
corrects the initial 80 GPU-h scheduling allowance on 19 Dec. The 77.68 GPU-h covers search alone.
Allow 33.8642 GPU-h for distinct audit trees with both leases held, giving 111.5442 GPU-h
before engineering and recovery. The **128 GPU-h** limit leaves 16.4558 GPU-h for those
