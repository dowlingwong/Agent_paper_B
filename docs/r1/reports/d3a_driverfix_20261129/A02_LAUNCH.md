# D.3a production attempt a02 — launched (compute/20261129-20 item 2)

**Task `compute/20261129-20` item 2.** Base `origin/main` `fe181bac5055d29e0e3f13543e4a56eb1f4b2871`.
Deliverable branch `compute-20261129-20-d3a-driverfix`. Attempt **a02** started
`2026-11-29T18:29:38Z` on Ada (`ucrtasl`, user `zli538`), after the sealed a01 STOP and the
R2-reviewed driver fix (`D3A_DRIVER_FIX_20261129.md`, `driver 02505155…`).

Attempt a01 stays sealed at
`/data1/zli538/paperb_d3a_20261129/work/d3a_prod_launch_20261129/driver_launch_20261129`
(endpoint-identity STOP, rc 90, before any chunk). No campaign directory existed before a02
(`production_dirs_before=0`); the production run id `d3a-prod-20261128-a` is consumed by a02.

## Launch

| Item | Value |
|---|---|
| Attempt | `a02` |
| Started (UTC) | `2026-11-29T18:29:38Z` |
| tmux / pane | `d3a-prod-ada-20261129-a02`; pane pid `2016805` |
| Launcher | `record/run_production_a02.sh`; wrapper `2016805`; driver `2016823` |
| Server | pid `2017115`, card 7 `GPU-3719bd35-06de-4674-7c7a-e56136fed589`, 21,682 MiB at first check |
| Capture | `/data1/zli538/paperb_d3a_20261129/work/d3a_prod_launch_20261129/driver_launch_a02_20261129` |
| Output | `/data1/zli538/paperb_d3a_20261129/runs/<ARM>__<node>__r0` |
| Layout | 49 chunks = 7 arms × 7 nodes × 1 repetition; 882 campaigns; 18 instances per node |
| Projection | 33.83 GPU-h against the 140 GPU-h reporting threshold (not a STOP) |

## Prelaunch checks (all PASS, `captures/a02_launch/PRELAUNCH_CHECKS.txt`)

- Checkout HEAD `421559da246170f3dcc53a815f5151b58821d6fb`; `outside_docs_diff_lines=0`;
  `r1_dirty_lines=0`; published main `fe181bac…`.
- Authority overlay from published main, byte-identical: `docs/r1/PLAN.md`,
  `docs/r1/authorizations/d3a_20261129.md` (`80e65daf…`, `approved: true`),
  `D3_PREDECLARATION_DRAFT_20261129_R7.md` (`25960536…`).
- Note run id `d3a-prod-20261128-a`; paper commit `421559da…`; manifest `2b7e4470…`;
  chunks TSV `2114b881…`; driver `02505155…`; `run_id_ledger_state=launch_stopped_before_campaign`,
  `used_by=[]`; no prior production run directory.
- Card 7 empty (5 MiB, 0 apps), `gpu7` and `cpus-64-79` leases free, 1.6 TiB free, no other
  P.4/D.3/E-INT process of ours.

## Evidence at start (`captures/a02_launch/`, seal verifies)

```
18:29:39Z gpu_binding index=7 uuid=GPU-3719bd35... lease=.../gpu7.lock
18:29:40Z environment_check_pass
18:29:40Z leases_taken gpu=.../gpu7.lock cpu=.../cpus-64-79.lock wrapper=2016823
18:29:41Z probe_rc=0
18:29:46Z server_ready=1 pid=2017115
18:29:46Z endpoint_check_pass tag=ready
18:29:46Z endpoint_check_pass tag=chunk_01
18:29:46Z chunk_start tag=01 launch=.../A0__digits_mlp__r0.json out=.../runs/A0__digits_mlp__r0
```

The first chunk then ran: `runs/A0__digits_mlp__r0/campaigns/` and `retry_ledger.json` exist,
`trial-013` logged with `val_score 0.977716`, the proposer answered `POST /v1/chat/completions
200`, and the server held 21,682 MiB on card 7. This is the first executed chunk of the
production driver; the `chunk_01` endpoint check passed before it.

Key hashes: `A02_BINDING.json` `90ed533c…`, `endpoint_check_chunk_01.json` `473faaf5…`,
`driver.log` (early snapshot) `adff70c5…`, `run_id_ledger_a02.json` in the same capture.

## Review

The reviewed driver is the R2 object: `docs/r1/reviews/D3A_DRIVER_FIX_REVIEW_20261129_R2.md`
on `compute-20261129-20-driverfix-review` @ `bf5e977b8fb7a4ec61fe72491e2783ea2760398f`,
file sha256 `7c034254e7d4f700b9218e02a412fcde6cbcec0a4152d717a848a07e3209fb4b`, verdict
**ACCEPTED WITH MINORS**. The remaining minors are record-evidence wording (supplement
precondition file, a01 log inference, wrong-card `failed`/`reason`, tested-commit label); they
are applied on the deliverable branch without changing the driver.

## What happens next

1. The driver runs the 49 chunks sequentially under one server on card 7. Each chunk has its own
   `endpoint_check_chunk_NN.json`; a guard or chunk failure seals the scene and stops the line.
2. Each compute round reports `chunks_done/49`, campaigns done/882, worker-failure rate against
   the 18.53 % stage STOP, and GPU-h against the 140 threshold.
3. A STOP is sealed and reported; a lost chunk is rerun whole in a new attempt directory on the
   same GPU model (infrastructure failure, not an outcome).
4. The audit runs on deepthought after the campaigns, under the signed K = 10 seed set and the
   e1 basis; no test/label/evaluation value is read here.

**Decided alone:** to install the reviewed driver into the production record and re-run the full
prelaunch check rather than reuse the a01 result; to write a separate `A02_BINDING.json` and
`run_id_ledger_a02.json` so the a01 ledger and scene stay untouched; to capture an early launch
snapshot now and report the long run by progress each round. No request edited, no other user's
process or file touched, no `main` push, no deletion.
