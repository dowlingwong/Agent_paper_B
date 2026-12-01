# Local round — 1 Dec 2026, Breakout audit wave 2 at 528 of 1,000

Published base `b0b336f840310a7d7e46d325430cfec8efd1b048`, coordinator queue
`2415e61867848f03328348f5529599380ce5decd`, and Compute report tip
`7b329dc017e3c33c0af92234d977dc525d273a06`. Local has no runnable card.
This checkpoint produced no task deliverable, test run, review or STOP.

- **Local deliveries.** The Paper C core memo (`local/20261201-01`) is
  published. Branch `local-20261201-01-paperc-core-readout` tip
  `04ba0e4f96b032e9e95fbe4376176ea953009fe1` is an ancestor of the base.
  The independent tier-E verdict was ACCEPTED at `7843aae3`. The
  [delivery report](20261201-01-paperc-core.md) contains the validation
  and hashes. The author owns the decision on digits-only E2 development.
- **Houseprice prerequisite.** `local/20261126-01` and the correction
  `local/20261127-27` are published. The correction at `b5626bf4` was
  independently ACCEPTED. Its base and tip suites had 5,013 and 5,016
  passes and the same 123 failure/error IDs. Compute used the
  [reviewed handoff](20261127-27-houseprice-two-attempts.md) for run
  `tasl2-cpuset-mlgym_houseprice-20261128`. All three sealed attempts
  passed. Published receipt SHA-256
  `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61`.
- **Running elsewhere.** Under `compute/20261128-24`, TASL-2 G.5
  Breakout audit wave 2 reached 528/1,000 seed runs at 09:12 UTC in the
  [Compute receipt](https://github.com/dowlingwong/Agent_paper_B/blob/7b329dc017e3c33c0af92234d977dc525d273a06/reports/20261201-14-round.md).
  Session `g5-a2-mlgym-breakout-minatar-audits2-20261201-b` PID `3767150`,
  wrapper `3767163`, runner `3767165`, engine `3767476`. Compute checks
  successful exit, empty wave STOP list and both chunk seals, then seals
  the node. Houseprice campaigns wave 1 follows once `gpu0.lock` is
  released, from signed clean base `2178bc6e1d6ae9e2c58fbe57ca42b955dc09dd8a`
  on CPUs 0–7. Note SHA-256
  `4000c1dbe0ff4930dde80ef1c5e822dc37be5b8dc9692a8784560b40203b4f59`.
  Launch spec SHA-256
  `7dcc581573f84044495006865ff3e6966dab3b0e49ad53afff873b7e41dfaa4e`.
- **Idle.** Local has no ready card. Compute reported an empty project
  Condor queue, idle Ada cards 2 and 7, and TASL-7's proposer alive
  (server PID `3096456`) with no campaign using it. Deepthought has no
  known live Paper B job and Compute's latest direct check stalled.
  Writer was dispatched `writer/20261201-01` for the published D.3a results.
- **Blocked.** Houseprice waits on the Breakout seal and GPU lease.
  Autoresearch and the four addenda follow in signed order. Final T1
  bindings wait on G.5 and admitted-addenda seals, the published
  Autoresearch disposition, accepted P11 C15 pre-use coverage, exact-roster
  review and signed release. P.4 phase 2 then needs final preflight and
  authorization. Arms freeze comes before the single gate read and D.3b's
  formal smoke and authorization. HPO-REF waits on its signed stage
  launcher. The G.5 repeat list and extra audit hosts remain pending on
  author decisions and binding checks.

Decided alone to fetch with writable Git metadata inside the assigned
worktree after the linked metadata refused a `FETCH_HEAD` write. All 16
pre-existing changed files outside `.local-round/` match published path
history. Verified task ancestry and the published CPU-set receipt, note,
launch spec and core memo digests. No jobs were submitted. Next round
checks new dispatch, the Breakout seal and Houseprice launch, and the
Paper C scope decision.
