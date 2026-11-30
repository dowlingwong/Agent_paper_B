# Local round at coordinator 0d7970efa

**Queue result.** No runnable `tasks/local` card and no new STOP. Published base `ca54810e068a42f6c14a6e3158e6a7b07061cfbd`, coordinator `0d7970efac4d886d0492d928110235767d97a3d2`, incoming Local `43064778aa702ce3e283cff63ee00f2b2f4ca6bb`, and Compute `cb9459d4470a4e4c14bf5ee853478b50e27d51cf`. Changes since the prior Local report concern Compute. Local is idle and submitted zero jobs.

**Houseprice complete.** `local/20261126-01` (`mac-cpuset-repeats-20261126` at `5f1aead043fd2dba7a82403b61bfa798b113b528`) and `local/20261127-27` (`mac-houseprice-cpuset-count-20261127` at `b5626bf4aa5486395714e30186263ad6cd896af5`) are ancestors of main. Both were independently ACCEPTED. Their full-suite comparisons showed 3,918 to 3,924 passing with the same 179 failure and 26 error IDs, then 5,013 to 5,016 passing with the same 120 failure and 3 error IDs. Compute used the existing handoff as `tasl2-cpuset-mlgym_houseprice-20261128`. Three seals on CPUs 0–7 matched the signed reference bit for bit and met 9.486 s per run. Published verdict SHA-256 verified as `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61`. [Original fix](20261126-01-cpuset-fix.md) · [Exact rerun handoff and independent review](20261127-27-houseprice-two-attempts.md)

## Recorded jobs and next checks

| Lane | Latest receipt and next check |
|---|---|
| G.5 | `c3_t1_labels_20261128`, `mlgym_cifar10/audits-wave2/chunk-0/attempt-1` on TASL-2. At 06:19 UTC, 596/880 audits, no STOP. Wrapper `2820867`, runner `2820879`, auditor `2821199`. TASL-7 proposer PIDs `3096384` and `3096456`. Compute checks `NODE_EXIT=0`, wave checks, and the node seal before `mlgym_fmnist` wave 1. |
| D.3a | `d3a-prod-20261128-a` attempt `a02`, Ada card 7, driver `2016823`, proposer `2017115`. At 06:22 UTC, 20/49 chunks finalized and chunk 21 running. 699/7,088 charged failures (9.86% against the 18.53% STOP). Compute monitors under `compute/20261129-22`. The deepthought audit is idle. |
| HTCondor | `760180.0` exited 1 in the job-ad script. Retry `760181.0` completed with exit 0 on V100S `c03-001-159`, staging 3/3 inputs and verifying the pinned v2.2 image and CUDA. Engineering preflight ACCEPTED, deliverable `8eee0491a24dd8b7356d889768680af88aa3f6fe`, independent review `94df30986fa1c06c45a6755674b262973d12ca71`, review SHA-256 `2f78640a9654f728a1a8f20d99338e319898568480a84e9501c8071c2406bb26`. Terminal; coordinator publication pending. |
| P.4 and Writer | P.4 phase 1 `trackp-p4-p1-20261122-a` is sealed. Writer is idle at manuscript publication `caafcae1`. |

[Compute receipt](https://github.com/dowlingwong/Agent_paper_B/blob/cb9459d4470a4e4c14bf5ee853478b50e27d51cf/reports/20261130-09-d3-preflight-v100s-d3a-g5.md) · [Ordered queue](https://github.com/dowlingwong/Agent_paper_B/blob/0d7970efac4d886d0492d928110235767d97a3d2/STATE.md)

## Pending dependencies

- `local/20261130-10` delivered the reviewed release and tail-law drafts. Final bindings need G.5 seals, the autoresearch disposition, and P11 C15. Author and coordinator own the release and tail-law rows. Fitting and arms freeze follow the release. D.3b waits for freeze, the author's sidecar route and fallback decisions, the label-free same-job smoke, and the signed launch. D.3c and P.4 phase 2 wait on their stage prerequisites. [Release delivery](20261130-10-t1-release-bindings.md) · [D.3b integration](20261130-12-d3b-a5-serialized-view.md)
- `local/20261130-13` is published at `56bc15445`. The author owns the joint Paper C signature and the transport decision for measurement (b). Neither measurement has a job ID. E-INT closed at the calibration result. [Joint review, tests and hashes](20261130-13-paperc-joint-binding.md)
- `local/20261126-07` delivered its accepted inventory. The monitor and repeat-list follow-up waits for the proposed shared-card repeat decision. `local/20261126-06` unit 2 remains parked pending placement, CPU attestation, a signed addendum, and independent re-review. The reviewed HPO-REF runner from `local/20261127-15` awaits a signed stage launcher.

**Decided alone.** Used isolated Git metadata inside the assigned workspace after the linked metadata refused the fetch write. Confirmed all 16 pre-existing project edits match published blobs and left them in place. This is a queue record, so code tests and deliverable review do not apply. The next Local round fetches the queue and checks the above receipts and dependencies.
