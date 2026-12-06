# Local round close — T1 release published, scoring pending

**Queue snapshot** Published `main` `1afcfd84cb3ee53ca7858f1391a6e40b76d4a7f2`,
`coord/coordinator` `1343c9a2596eab971810d24eaa8e469729bebe7f`, Compute reports
`4ee6199f8a55b5e0c49ccf2b0e465022f7be1933`. No desk-ready Local card at re-fetch.

| Task | State | Next check |
| --- | --- | --- |
| `local/20261206-04`, `local/20261206-05` | Local packages published at `03f9b247`. Aggregate scoring routed to Compute on deepthought under the frozen scorers, with the independent scoring clearance at `8369af3c`. Both model runs finished. | Check for the digest-verified Exp 1 paired 124-row score and 181-row Kev sensitivity, and Exp 2 paired three-seed score with timings. The teacher sessions `qwen4-teach-train-dt2-20261206` and `qwen4-serve-dt2-20261206` ended. No scorer job ID or aggregate receipt is recorded on the fetched report refs. Local owns the comparative readout when the aggregates arrive. [Clearance and handoffs](20261206-29-qwen4-kev-scoring-review-cleared.md) |
| `local/20261206-10` | Pending in queue order after Qwen4 scoring. T1 train/dev release is published at `26fc5ccaa1410e3638c52699254e0463066724f1`. | On pickup, build the release ledger and A3/A5, P.4 phase 2, arms freeze and D.3b readiness sheet on latest published `main`. Include `compute-20261206-07-t1-neg-inf-addendum` @ `e160c505205462d7cf63160deacac310b069c92c` only with its actual review/publication status. [Card](https://github.com/dowlingwong/Agent_paper_B/blob/1343c9a2596eab971810d24eaa8e469729bebe7f/tasks/local/20261206-10-t1-release-ledger-next.md) |
| `compute/20261206-05` | Compute owns Exp 3 preparation. Ada validation-only data prep `qwen4-exp3-prep-20261206-a2`, pane PID `2684175`, exited 0. No campaign job ID in the fetched records. | Check llama.cpp transfer `bash-c668760c28f84498`, the two runtime smokes, isolation and collection admission. [Compute update](https://github.com/dowlingwong/Agent_paper_B/blob/4ee6199f8a55b5e0c49ccf2b0e465022f7be1933/reports/20261206-25-qwen4-exp1-exp2.md) |
| `compute/20261206-07` | TASL-2 `t1-traindev-release-20261206-neg-inf-a1`, pane PID `31791`, completed at `e0d49ad8ca029195780b23db644922c6f65b9ca5`. Independent ACCEPTED WITH MINORS at `f04f43a9`, then published. | One attempt complete. Check the reporting addendum for m1–m3. The coordinator's publication leaves test and evaluation access under their separate release requirements. [Published receipt](https://github.com/dowlingwong/Agent_paper_B/blob/26fc5ccaa1410e3638c52699254e0463066724f1/docs/r1/reports/t1_traindev_neg_inf_20261206/REPORT.md) |
| `local/20261126-01` | Houseprice fix published at `47df6f55`. Compute rerun `tasl2-cpuset-mlgym_houseprice-20261128` passed the reviewed three-attempt requirement. Accepted rerun review published at `d173ceb388f55fd91966fa6b080cdb0f8d1a658d`. | Closed. |
| `local/20261206-09` | Paper C desk design published in `1afcfd84`; independent tier E ACCEPTED at `3fe3b4a0`. | A later collection stage requires a separate signed scope. HPO-REF awaits its signed stage launcher, D.3c awaits frozen arms and its own authorization, and the rows-(g) repeat-list proposal awaits disposition. |

**Verification** Recomputed the six published T1 receipt-manifest hashes at `1afcfd84`,
checked `DRIVER_EXIT=0` and verified aggregate counts of 487 train, 216 dev, 629 held test
and zero released evaluation rows. Manifest SHA-256
`e97daa37a0c423286867c04739094e833eade36058b1868b949b403849b161b2` and private receipt
binding `aa65bceb822a45c077493220223dd352a08828911710d462b1ca85768ff08604`.
No code or evidence unit was produced this round, so there is no new review or suite result.

**Decided alone** Use isolated writable Git metadata after the assigned worktree's shared
`FETCH_HEAD` write was denied. Verified the 16 existing G.5 expansion paths against the
published binding `1afa7d62` and left them in place. The existing `paperb-local` supervisor
pane is alive for its configured 30-minute recheck. This round submitted zero server jobs.
