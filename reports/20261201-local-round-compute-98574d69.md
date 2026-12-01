# Local round — 1 Dec 2026, Breakout wave 2 and Houseprice readiness

Published base `b0b336f840310a7d7e46d325430cfec8efd1b048`, coordinator queue
`7d6b19b15995b6a6c5d05acce463dada4ec10620`, and Compute report tip
`98574d69f3ff83ed903183b6cb8a6308e5349f04`. Local is idle after reconciling
the ordered queue with the published merges and delivery reports. This round
made no task changes, ran no new test suite, required no new review and
reported no new STOP. No job was submitted.

- **Latest Local task** `local/20261201-01` was published at the current base.
  Branch `local-20261201-01-paperc-core-readout` tip
  `04ba0e4f96b032e9e95fbe4376176ea953009fe1` records independent tier-E
  **ACCEPTED** at `7843aae3c92cabca39c8797fa83fe8f8d5518180`. The
  [delivery](20261201-01-paperc-core.md) records the verified manifests,
  reducer checks and digests. The coordinator awaits the author's Paper C
  core scope decision before routing the next design.
- **Houseprice prerequisite** `local/20261126-01` and `local/20261127-27`
  are complete. The independently **ACCEPTED** driver tip
  `b5626bf4aa5486395714e30186263ad6cd896af5` is on main. The recorded full
  suite went from 5,013 to 5,016 passed with the same 123 failure and error IDs.
  Compute used the [reviewed rerun command](20261127-27-houseprice-two-attempts.md)
  for `tasl2-cpuset-mlgym_houseprice-20261128`. All three sealed attempts
  passed. The published PASS receipt was rehashed to
  `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61`.
- **Running elsewhere** `compute/20261128-24` reports G.5 Breakout audit
  wave 2 on TASL-2, session `g5-a2-mlgym-breakout-minatar-audits2-20261201-b`
  (PID `3767150`), wrapper `3767165`, audit engine `3767476`. Latest sample
  was 328/1,000 audit-seed runs at 07:26:43 UTC. The next round checks the
  wrapper exit, empty STOP list, both chunk seals and the node seal. Compute
  then starts Houseprice on CPUs 0–7 under the signed note. Its strict note
  and launch validation passed, and the GPU lease still belongs to Breakout.
- **Idle elsewhere** Compute last reported Ada and deepthought idle for
  project jobs and TASL-7 idle for campaigns, with the proposer server still
  up (PID `3096456`). D.3a's single analysis is published and both Paper C
  measurements are complete. Writer awaits evidence releases.
- **Blocked** The final T1 bindings need G.5 and admitted-addenda seals,
  a published autoresearch disposition, accepted P11 C15 pre-use coverage,
  exact-roster review and signed release. P.4 phase 2 then needs its final
  preflight and authorization. The one gate read and D.3b's formal smoke and
  authorization follow the arms freeze. D.3b has no dependency on the gate
  verdict. HPO-REF awaits its signed stage launcher. The extra G.5 audit
  hosts await placement and binding approval. The `ready` row for
  `local/20261126-07` in `STATE.md` predates the
  [reviewed inventory delivery](20261127-07-rows-g.md) at `c2c04079`. Its
  follow-on monitor and repeat-list work waits on the proposed author row.

Decided alone to use writable Git metadata inside the assigned worktree
after the linked checkout refused to write `FETCH_HEAD`. All 16 pre-existing
changed paths outside `.local-round/` match file versions in published main
history. Preserved them in place. Checked job IDs through the latest Compute
report. Next Local round checks for new cards, the Breakout seal and Houseprice
dispatch, and the author's Paper C core decision.
