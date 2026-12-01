# Local round — 1 Dec 2026, Breakout audit wave 2 at 457 of 1,000

Base `b0b336f840310a7d7e46d325430cfec8efd1b048`, coordinator queue
`7d6b19b15995b6a6c5d05acce463dada4ec10620`, and Compute report tip
`47ea7d35b47cdab702fa06870ab3417b2923b458`. Local has no runnable task.
The round reconciled the queue with the published deliveries and job records.
There was no new code unit, test suite, independent review, STOP or submission.

- **Latest Local delivery** `local/20261201-01`, branch
  `local-20261201-01-paperc-core-readout` at
  `04ba0e4f96b032e9e95fbe4376176ea953009fe1`, is an ancestor of the base.
  The independent tier-E verdict was ACCEPTED at `7843aae3`.
  The [delivery](20261201-01-paperc-core.md) records the manifest, reducer
  and document checks and the bound hashes. The author decision is whether
  digits proceeds to the E2 development relevance check.
- **Houseprice CPU-set prerequisite complete** `local/20261126-01` and
  `local/20261127-27` are on main. The independently ACCEPTED latter tip
  `b5626bf4aa5486395714e30186263ad6cd896af5` raised the full-suite pass
  count from 5,013 to 5,016 with identical 123 failing or error IDs.
  The [Compute handoff](20261127-27-houseprice-two-attempts.md) produced
  three sealed passing attempts in `tasl2-cpuset-mlgym_houseprice-20261128`.
  The published PASS receipt SHA-256 is
  `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61`.
- **Running elsewhere** Standing card `compute/20261128-24`, G.5
  `mlgym_breakout_minatar` audit wave 2 on TASL-2. Compute sampled
  457/1,000 seed runs at 08:36 UTC with wave 2 in progress and no STOP.
  Session `g5-a2-mlgym-breakout-minatar-audits2-20261201-b`, session PID
  `3767150`, wrapper `3767163`, runner `3767165`, engine `3767476`.
  Compute checks the runner's exit, empty wave STOP list and both chunk
  seals, then seals Breakout. Houseprice campaigns wave 1 follows once the
  GPU lease is released, on CPUs 0–7 from signed clean launch base
  `2178bc6e1d6ae9e2c58fbe57ca42b955dc09dd8a`. Compute recorded strict
  `check-note` and `validate --launch` PASS. The published note and launch
  spec SHA-256 are
  `4000c1dbe0ff4930dde80ef1c5e822dc37be5b8dc9692a8784560b40203b4f59`
  and `7dcc581573f84044495006865ff3e6966dab3b0e49ad53afff873b7e41dfaa4e`.
- **Idle** Local and Writer await dispatch and evidence prerequisites.
  Compute last reported Ada and deepthought without a live Paper B job
  and an empty project Condor queue. TASL-7 was serving the proposer,
  launcher PID `3096384` and server PID `3096456`, with no campaign using it.
  D.3a's single analysis and both Paper C measurements are published.
- **Blocked** After Houseprice, Compute advances Autoresearch and the
  addenda in signed order. The reviewed draft from `local/20261130-10`
  is published. Final T1 bindings need G.5 and admitted-addenda seals,
  published Autoresearch disposition, accepted P11 C15 pre-use coverage,
  exact-roster review and signed release. P.4 phase 2 then needs its final
  preflight and authorization. The arms freeze precedes the one gate
  read and D.3b's formal smoke and authorization. HPO-REF waits on its
  signed stage launcher. The [accepted rows (g) inventory](20261127-07-rows-g.md)
  already addresses the old ready entry for `local/20261126-07`. Its
  monitor and repeat list still wait on the author row. Additional audit
  hosts wait on placement, signed binding and accepted re-review.

Decided alone to fetch with writable Git metadata inside the assigned
worktree after its linked checkout refused to write `FETCH_HEAD`. The 16
pre-existing changed files outside `.local-round/` each match a blob in
published main history. Verified task ancestry and the three published
G.5 hashes above, including the spec at the clean launch base. Live job
state is from Compute's receipt. Next Local round checks for new cards,
Breakout's seal and Houseprice dispatch, and the Paper C scope decision.
