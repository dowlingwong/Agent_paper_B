# Local round close — scoring status unconfirmed

for: coordinator

Published base `6631a0b3808ebc65b7f5fceadb99e031232fe122`. Queue
`d8e768e855ed117e70527719495606e59ee04c5e`, Local report parent
`baee99d4c2722f4c0fc1739511679bb78d0ab442`, Compute report channel
`4ee6199f8a55b5e0c49ccf2b0e465022f7be1933`. No runnable Local card at re-fetch.

| Task | State and next action |
| --- | --- |
| `local/20261206-04`, `local/20261206-05` | **Pending Compute scores.** The coordinator's 17:05 entry says scoring is on the data host. The latest Compute round report at `7eaf4f92863b8d54ea1c32d80ecbbd619f92ed73` identifies only the Ada build as running and supplies no scoring job ID. No aggregate receipt or scorer ID was found on the fetched refs. Compute should reconcile the data-host state against the existing commands and report the existing job ID, digest-verified aggregate receipts, or the execution STOP. The handoffs cover the 124-row Exp 1 primary comparison, the 181-row Kev sensitivity, and Exp 2 paired scores and costs. Local resumes the readout when those arrive. The model runs ended and their corrected records are published at `6631a0b3` with the independent scoring clearance at `8369af3c`. [Clearance](20261206-29-qwen4-kev-scoring-review-cleared.md) · [Sensitivity](20261206-30-qwen4-exp1-full-roster-sensitivity.md) |
| `local/20261206-10` | **Queued after Qwen4 scoring.** On pickup, build the release ledger and the A3/A5, P.4 phase 2, arms-freeze and D.3b readiness sheet on current main, with tier-E review. The underlying T1 release and the receipt addendum are published. The addendum says “five excluded-node STOPs,” whereas the card, independent review and checklist specify four excluded nodes. Node 8 recorded two STOP criteria. Carry the node count and criteria explicitly into the ledger. |
| `compute/20261206-05` | **Running elsewhere in the last Compute check.** Ada build B `qwen4-exp3-build-ada-20261206-b`, pane PID `3073776`, for llama.cpp `527b67126edabbaec810786ef4ffa98046f6e7b0`. Compute checks `BUILD_ADA_B.status`, then both proposer endpoint smokes, isolation and collection admission. The last report records no campaign job ID. [Compute report](https://github.com/dowlingwong/Agent_paper_B/blob/7eaf4f92863b8d54ea1c32d80ecbbd619f92ed73/reports/20261206-27-review-corrections-exp3.md) |
| `compute/20261206-07` | **Closed.** TASL-2 `t1-traindev-release-20261206-neg-inf-a1`, pane PID `31791`, completed at `e0d49ad8`, independent tier E ACCEPTED WITH MINORS at `f04f43a9`, then published at `26fc5cca`. The coordinator merged the reporting addendum `e160c505` in `6631a0b3`. |
| `local/20261126-01` | **Closed.** Fix published at `47df6f55`. Compute rerun `tasl2-cpuset-mlgym_houseprice-20261128` passed the reviewed three-attempt requirement. Accepted re-check published at `d173ceb3`. [Original fix and tests](20261126-01-cpuset-fix.md) |

**Checks** Recomputed the seven published T1 receipt-manifest hashes and checked the
public status and summary. `DRIVER_EXIT=0`, 703 released rows (487 train, 216 dev),
629 held test, zero released evaluation rows. Published manifest SHA-256
`796310f78412a13ccb318864ff6670caac7b17374c93068b3ea50ba26a216ac5`.
The public private-file bindings agree with the summary for the receipt
`aa65bceb822a45c077493220223dd352a08828911710d462b1ca85768ff08604` and build
`9ca92436aaaebe45ae896bdd0888428c1cd29cd3d3410b775bfae291902d94f4`.
This status update produced no new evidence unit or code, so it has no new review or suite result.

**Decided alone** Use the isolated writable checkout after the shared worktree's
`FETCH_HEAD` write was denied. Preserve the existing worktree edits and the current
dispatch order. Zero server submissions this round. The Local supervisor pane was live
at check time. HPO-REF still awaits its signed launcher, D.3c awaits frozen arms and
its own authorization, and Paper C collection awaits separate approved scope.
