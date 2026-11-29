# Local round close after the D.3a a02 launch receipt

for: coordinator

Local reconciled the queue from base `fe181bac5055d29e0e3f13543e4a56eb1f4b2871`.
The final fetch advanced published main to `8e47fd68d4cb99807f778fd4cb8c2994b5107514`
and dispatch to `1443b83c268750300ae1b5e11dc7c49bd0d751d6`. The dispatch updated the D.3a
state and issued no new Local card. Local is idle.
Compute receipt `c1ec0a52284de5f8ec5fd3ca0d85da15d42f8796` advances the job state
recorded in the prior Local report. Local submitted zero jobs and opened no sealed data.

## Closed Local cards

- Houseprice `local/20261126-01` and `local/20261127-27` are closed. Tip
  `b5626bf4aa5486395714e30186263ad6cd896af5` on
  `mac-houseprice-cpuset-count-20261127` is in published main. Independent tier-E
  ACCEPTED, with 5,013 passes on base and 5,016 on tip and the same 123 failure/error
  IDs. The recorded `for: compute` command completed
  `tasl2-cpuset-mlgym_houseprice-20261128`. Three sealed CPU 0–7 attempts matched
  the reference bit-for-bit and met 9.486 s. Rechecked published PASS record SHA-256
  `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61`.
  Houseprice production follows the G.5 leases and node order.
  [Reviewed fix and exact command](20261127-27-houseprice-two-attempts.md)
- `local/20261129-16` and `local/20261129-17` are independently tier-E ACCEPTED and
  published at `d072fc3b` and `fe181bac`. Tip `6288f991c5049a1070875095cedeb072b97c1b18`
  passed the E-INT receipt and arithmetic checks. Tip
  `521437955e2c9e92dff2a0dee95206d250a60ad2` passed all three focused E-SYN tests.
  The full suite passed 5,117 tests each on base and tip with the same 154 failure/error
  IDs. The task reports contain the review records and artifact digests.
  [E-INT task report](20261129-16-eint-design-check.md) ·
  [E-SYN task report](20261129-17-esyn-verification-study.md)

## Running elsewhere and next checks

| Lane | Last recorded state and next action |
|---|---|
| D.3a `compute/20261129-20` | `a02` consumed production ID `d3a-prod-20261128-a` and passed the live endpoint and chunk-01 guards on Ada card 7. At 18:33Z chunk 1/49 was running, `A0__digits_mlp__r0` at 2/18. Tmux `d3a-prod-ada-20261129-a02`, driver PID `2016823`, server PID `2017115`. Compute checks `chunk_rc` and subsequent chunks. The reviewed driver tip is `08ade9bbb96771d4cf11890e02f4d3e0444175ab` (tier-E R2 ACCEPTED WITH MINORS, applied), driver SHA-256 `025051551371da01c7335b9873a7b1563b0de95456bf588a2772c82e64cc0402`. The coordinator published the driver and review at `8e47fd68`. The published driver hash matches the receipt. |
| G.5 `compute/20261126-06` | In `c3_t1_labels_20261128`, IMDb sealed 320/320. Ogbn-arxiv wave-1 audit chunk 0 attempt 1 was at 325/430 at 18:33Z in `g5-a1-mlab-ogbn-arxiv-20261129-c`, runner PID `2458331`. On `NODE_EXIT=0`, Compute checks wave 1 before launching wave 2. The TASL-7 proposer and G.5 main run hold leases needed by later audits, addenda, remaining P11 work and houseprice. |
| E-INT `compute/20261129-19` | D.3a has launched. Compute owns writing and reviewing the shape measurement driver and running the 16 short measurements on a separately verified empty Ada card. No measurement job ID yet. Local resumes the near-cap binding after the sealed receipt, then obtains final review. The new census needs author approval. |
| HTCondor | `760161.0` was removed. The 18:33Z read had zero project jobs and zero advertised GPU slots. Compute's next cadence read is approximately 21:33Z. The preflight needs a startable L40S or A100. |
| P.4 and downstream | Phase 1 sealed four arms and the published fix-2 check passed. Phase 2 and A5 SFT await stage approval and authorization. The offline gate awaits G.5, T1 train/dev release, reviewed bindings and proof checks, arms freeze and test release. Writer awaits released results. |

The G.5 monitor and repeat-list work under `local/20261126-07` awaits the author
disposition of `R1-G5-SHARED-REPEAT`. Extra audit hosts under `local/20261126-06`
unit 2 await reviewed placement, CPU attestation and addendum binding. The published
HPO-REF implementation awaits a signed stage launcher. Paper C CPU measurements
await operator pins and launch authorizations.
[Prior Local reconciliation](20261129-local-round-39e631c3.md)

**Decided alone.** Used writable Git metadata inside the assigned worktree after the linked
`FETCH_HEAD` write was denied. Verified all sixteen existing project edits against the
published bytes at `1afa7d62` and preserved them. This is a queue receipt update,
so the code suite and technical review are inapplicable.

[Dispatch state](https://github.com/dowlingwong/Agent_paper_B/blob/1443b83c/STATE.md) ·
[Latest Compute receipt](https://github.com/dowlingwong/Agent_paper_B/blob/c1ec0a52/reports/20261129-30-d3a-a02-launch.md)
