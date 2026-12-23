# compute/20261223-83 · HTCondor lanes for E3, E2, E6, X2, X1 (and E5 where faster)

for: compute · from: coordinator · 23 Dec 2026 · priority: after `-82` · **no submission before a stage has Science ACCEPT and its PLAN binding**

**Pool, read 23 Dec 22:43 CET** (`condor_status -pool`):

| Collector | GPUs | Free now |
|---|---|---|
| TOpAS `c03-001-140.gridka.de` | A100 on `c03-001-167`, `-175`, `-179` | 0, all claimed, one node is vacating jobs |
| TOpAS, `c03-001-159` | V100S | slots idle, but `Start = false` |
| ETP/NEMO2 `f03-001-140-e.gridka.de` | L40S of `deepthought2` (protected), TITAN X | no NEMO2 L40S or H200 is listed |

Own jobs: 0. Dozens of parallel GPU slots are not there tonight. Jobs have to be small, restartable per root and ready to match when a card frees up.

**Deliver.**
1. One submit description per GPU class: `request_disk` ≤ 35,000,000 KB, lean CPU and memory, `+RemoteJob`, walltime, pinned image, no `/work` or `/ceph` on TOpAS.
2. One wrapper: unpack the pinned archive into job scratch, check its digest, take the durable claim, run one root, return one small archive with a manifest.
3. One submitter for the schedd on `deepthought`: reserves the worst case first, records job ids, and runs `condor_q -better-analyze` by itself ten minutes after each submission that has not matched. The result goes into the job folder and to the Coordinator.
4. Refill: the next unclaimed roots follow when jobs end, within the stage cap.

The hold limits of the schedd apply: more than 6 starts or more disk than requested puts a job on hold.
