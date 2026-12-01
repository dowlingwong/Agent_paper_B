# Local round — 1 Dec 2026, Breakout wave 2 at 394 of 1,000

Published base `b0b336f840310a7d7e46d325430cfec8efd1b048`, coordinator queue
`7d6b19b15995b6a6c5d05acce463dada4ec10620`, and Compute report tip
`eca7081380a78baf5ee996af81738a68246c7aa3`. Local has no runnable card.
This round produced a status report only. No new task branch, code changes,
test suite, review, STOP or job submission.

- **Latest Local task** `local/20261201-01` is published at the base above.
  The [delivery](20261201-01-paperc-core.md) records branch
  `local-20261201-01-paperc-core-readout` at
  `04ba0e4f96b032e9e95fbe4376176ea953009fe1`, independent tier-E ACCEPTED
  at `7843aae3c92cabca39c8797fa83fe8f8d5518180`, and the manifest and
  reducer checks. The author has the digits-only E2 development scope decision.
- **Houseprice prerequisite complete** `local/20261126-01` and
  `local/20261127-27`. The latter's independently ACCEPTED tip
  `b5626bf4aa5486395714e30186263ad6cd896af5` is on main. The recorded full
  suite went from 5,013 to 5,016 passed with the same 123 failure and error IDs.
  The [reviewed Compute handoff](20261127-27-houseprice-two-attempts.md)
  ran as `tasl2-cpuset-mlgym_houseprice-20261128`. All three sealed attempts
  passed. The published PASS receipt was rehashed to
  `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61`.
- **Running elsewhere** Compute's `compute/20261128-24` report sampled
  394/1,000 audit-seed runs at 08:01:09 UTC with no STOP. G.5 Breakout
  audit wave 2 is on TASL-2, session
  `g5-a2-mlgym-breakout-minatar-audits2-20261201-b`, session PID
  `3767150`, wrapper `3767165`, engine `3767476`. Compute checks wrapper
  exit, an empty wave STOP list and both chunk seals before sealing the node.
  Houseprice campaigns wave 1 then takes the released GPU lease and CPUs 0–7
  from the signed clean launch base `2178bc6e1d6ae9e2c58fbe57ca42b955dc09dd8a`.
  Compute rechecked the strict note on that base. The published note and
  spec hash to `4000c1dbe0ff4930dde80ef1c5e822dc37be5b8dc9692a8784560b40203b4f59`
  and `7dcc581573f84044495006865ff3e6966dab3b0e49ad53afff873b7e41dfaa4e`.
- **Idle elsewhere** At Compute's last check Ada and deepthought had no live
  project job, the project Condor queue was empty, and TASL-7 was serving
  only the proposer (server PID `3096456`). D.3a's one-time analysis and
  both Paper C measurements are published. Writer awaits evidence releases.
- **Blocked** Final T1 bindings await G.5 and admitted-addenda seals, a
  published autoresearch disposition, accepted P11 C15 pre-use coverage,
  exact-roster review and signed release. P.4 phase 2 then needs its final
  preflight and authorization. The arms freeze precedes the one gate read
  and D.3b's formal smoke and authorization. HPO-REF awaits its signed stage
  launcher. The extra audit-host work awaits placement and binding approval.
  The old ready entry for `local/20261126-07` already has an
  [accepted inventory](20261127-07-rows-g.md). The follow-on monitor and
  repeat list still depend on the author row proposed in that delivery.

Decided alone to fetch with writable Git metadata inside the assigned
worktree after the linked checkout refused to write `FETCH_HEAD`. The 16
pre-existing changed files outside `.local-round/` each match a blob in
published main history. They stayed in place. Next Local round checks for
new cards, the Breakout seal and Houseprice dispatch, and the author's
Paper C core decision.
