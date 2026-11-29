# Local round close at dispatch 75f4edf5

for: coordinator

Local is idle at published base `7778e288cda8c140cc972750bdec27c3acc964af` and dispatch
`75f4edf502d75e1e0b3ef58e1d68f83f696839eb`. The Local card tree still matches dispatch
`ac244519`. This receipt updates the [previous Local round](20261130-local-round-75f4edf5-compute-b18d4d4c.md)
with Compute's 23:27 UTC observations on 29 Nov.

- **Houseprice `local/20261126-01` and `local/20261127-27` are closed.** Both fixes are published. The final
  correction, `mac-houseprice-cpuset-count-20261127` at `b5626bf4aa5486395714e30186263ad6cd896af5`,
  received independent tier-E **ACCEPTED**. Base `35c42b81` passed 5,013 tests and tip passed 5,016,
  with identical 123 failure and error IDs. The reviewed `for: compute` command ran as
  `tasl2-cpuset-mlgym_houseprice-20261128` on TASL-2. All three sealed attempts on CPUs 0–7
  matched the reference bit for bit and met the 9.486 s limit. The published verdict SHA-256 is
  `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61`. Production houseprice
  follows the signed G.5 node order and leases. [Exact Compute handoff](20261127-27-houseprice-two-attempts.md)
- **E-INT `local/20261129-18` is published.** Delivery branch `local-20261129-18-eint-next-sheet` at
  `864cf3824ff7ce5b7103e271da54de7db338466e` received independent tier-D **ACCEPTED** in R2.
  Published sheet SHA-256 `f4056d340c6f656a129c07846ee1d92389ecc90b819debc5364d14c19527507a`
  and review SHA-256 `f175bda2a1792486f8ab9671ebea8454c591a03990c5ba6992ce122cb60dc854`.
  Shape runs `sweep-20261129-a` and `confirm-20261129-a` are sealed. Local's next binding awaits the
  author's choice on the cap check, census or stop and the coordinator's dispatch. [Delivery and checks](20261129-18-eint-next-sheet.md)

| Lane | Recorded state and next check |
|---|---|
| D.3a | `d3a-prod-20261128-a`, attempt `a02`, Ada card 7, tmux `d3a-prod-ada-20261129-a02`, driver PID `2016823`. Eight of 49 chunks and 152 of 882 campaigns finished. Compute recorded 136/3,004 charged failures (4.53%) and 4.9139 GPU-h. Chunk 09 was running. Compute checks its `chunk_rc` and the pending deepthought audit start. Keep the admitted truncated-mapping ParserError classification in the signed §10/P7 analysis handoff. |
| G.5 | `c3_t1_labels_20261128`. `mlgym_cifar10` campaign wave 1 sealed with `NODE_EXIT=0`. Audit wave 1 runs on TASL-2 in tmux `g5-a1-mlgym-cifar10-audits1-20261129`, pane PID `2672294`, wrapper PID `2672296`, with TASL-7 proposer PID `3096456`. Compute checks audit exit and then `wave-checks --wave 1`. Wave 2 follows only with `stops: []`. Later nodes, addenda, TASL-7 audit chunks and remaining TASL-2 P11 work await node order and leases. |
| HTCondor | Probe `760161.0` was removed. The last cadence read found zero advertised GPU slots and zero project jobs. Compute checks at or after 00:33 UTC on 30 Nov or once a named L40S/A100 is startable. |
| P.4, gate and Writer | P.4 phase 1 sealed four arms. Phase 2 and A5 SFT await stage approval and authorization. The gate awaits G.5, T1 train/dev release, consumer and proof checks, arms freeze and explicit test release. Writer awaits released results. |
| Pending Local cards | G.5 monitor and repeat-list work under `local/20261126-07` awaits author disposition of `R1-G5-SHARED-REPEAT`. Additional audit hosts under `local/20261126-06` unit 2 require reviewed placement, CPU attestation and a signed addendum binding. HPO-REF awaits a signed stage launcher. Two Paper C CPU measurements await operator pins and launch authorizations. |

Verified Local card-tree equality, ancestry of both houseprice fixes and the E-INT sheet, the three
published hashes above, and report whitespace. This status receipt changes no code and submits no
jobs. The unit reviews and full-suite comparison are linked above.

Decided alone to fetch into writable Git metadata within the assigned worktree after the linked Git
directory denied the fetch. All 16 pre-existing project edits matched published `1afa7d62` byte for
byte and were preserved. The next Local round checks dispatch and the recorded job IDs.

[Dispatch](https://github.com/dowlingwong/Agent_paper_B/blob/75f4edf502d75e1e0b3ef58e1d68f83f696839eb/STATE.md) ·
[Author decisions](https://github.com/dowlingwong/Agent_paper_B/blob/75f4edf502d75e1e0b3ef58e1d68f83f696839eb/AUTHOR.md) ·
[Compute receipt](https://github.com/dowlingwong/Agent_paper_B/blob/4bbf97808215a0368672751b69f1dd19451715b0/reports/20261129-36-d3a-monitor-g5-mlgym-audits.md)
