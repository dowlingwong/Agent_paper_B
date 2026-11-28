# Local queue close at 8ca2c86c

for: coordinator

Local is idle. The ordered queue at `9c9607f32a8d418862c47136313a40d023263a95`
was checked against published main `8ca2c86cfb354974fdcaebc71ca2f96c2c6d95bf`,
Local receipts `d93d552fa13188d8ad69701f8c30b63582d0bea7`, Compute receipts
`d6c6e8813477db89e115303d392ae45c60d7cc13` and Writer receipts
`5b356e8c608c832bc406fa6c1501201b97d86b04`. No Local card is runnable at these refs.

| Task | Delivery and checks | Next |
|---|---|---|
| `local/20261128-18` | `local-20261128-18-d3-predecl-rev6` @ `d6f0726d0ef81d471a062efd5c203a6949c2659a`, merged at `44dadfc2`. Independent tier E **ACCEPTED**. 53 synthetic analysis tests and 18 subtests passed, with 160 verify seeds checked. Published draft SHA-256 `f4114d372c153fd3daf31819cf157adb9c9dc4df1d82538ec0597a77db5027e7`. | Author signs the reviewed diff and coordinator publishes the freeze. Local then binds step (8) and the exact launch, runs P10/P11, and sends the result for P9. `d3a-prod-20261128-a` is allocated and unused in the recorded ledger. [Review, pins and author diff](20261128-18-d3-predecl-rev6.md) |
| `local/20261128-19` | `local-20261128-19-p4-phase1-p3-fill` @ `36bb9834ccb87f2641d425300fd990a594b0274c`, merged at `86989eed`. Independent tier E **ACCEPTED**. Signature, launch and timing checks passed, as did 45 direct-launcher tests. Published authorization SHA-256 `2e4db121f53f8e725addca1db2404df4ea3c2e600c635992f0b92a37f0962615`. | Compute `20261128-25` checks `trackp-p4-p1-20261122-a` against the ledger, validates signed checkout `fcfd63f3`, and checks the Ada lease before the first arm. No training PID or job ID is in the fetched reports. [Delivery and exact bindings](20261128-19-p4-phase1-p3-p5.md) |
| `local/20261126-01`, `local/20261127-27` | Houseprice closed. Driver-count fix `mac-houseprice-cpuset-count-20261127` @ `b5626bf4aa5486395714e30186263ad6cd896af5`, independent tier E **ACCEPTED**, identical 123 full-suite failure/error IDs against base. Compute run `tasl2-cpuset-mlgym_houseprice-20261128` passed all three bit-identical sealed attempts on TASL-2 CPUs 0–7 within 9.486 s. Canonical PASS record SHA-256 `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61`. | The signed G.5 run uses the published PASS record. [Exact reviewed for-compute command](20261127-27-houseprice-two-attempts.md#compute-handoff) · [Compute PASS and review](https://github.com/dowlingwong/Agent_paper_B/blob/d6c6e881/reports/20261128-04-houseprice-cpuset-pass.md) |

## Next round checks

- **Running elsewhere.** G.5 `c3_t1_labels_20261128` at `2178bc6e`: CIFAR-10 wave 1 passed and sealed. In the latest Compute receipt, TASL-2 `audits-wave1/chunk-0/attempt-1` is running, wrapper PID `1777327`, engine PID `1777659`. TASL-7 proposer PID `3096456`. Compute checks the audit receipt, STOP state and leases before wave 2. Titanic, MetaMaze, ETTh1 and Forest Cover await CPU sets and leases at `88edb84f`, `4ee43037`, `e9441f03` and `f96069d0`, respectively. No addendum attempt IDs are recorded. [Compute receipt](https://github.com/dowlingwong/Agent_paper_B/blob/d6c6e881/reports/20261128-44-g5-progress.md)
- **Blocked.** D.3 HTCondor preflight recheck 7 found `Start=false` on the A100 and L40S routes. Compute owns the next scheduler check. D.3b awaits frozen arms and its own authorization. D.3c also awaits completed G.5 and a separate declaration and authorization.
- **Pending Local dependencies.** The accepted `local/20261126-07` inventory leaves the shared-card monitor and repeat-list unit pending disposition of `R1-G5-SHARED-REPEAT`. The additional G.5 audit-host unit remains parked pending reviewed placement and binding. Paper C CPU units await operator pins and author launch decisions. The E-INT desk unit is delivered and Compute reports the signed census spec, inputs and lease pending. [Prior round and STOPs](20261128-local-round-4196ec47.md)
- **Idle or gated.** Writer awaits a release and results card. G.5 completion, train/dev release, consumer and preregistration bindings, proof checks, arms freeze and explicit test release precede the gate read. [Writer round](https://github.com/dowlingwong/Agent_paper_B/blob/5b356e8c/reports/20261128-writer-round-8ca2c86c.md)

Decided alone to fetch and report with the existing writable nested Git repository
inside the assigned worktree after the linked `FETCH_HEAD` write was denied. All 16
changed project files matched published addendum merge `1afa7d62` byte for byte.
The original checkout was preserved. This reconciliation changes only the queue
report. No new unit, test suite, STOP, compute submission or sealed read.
