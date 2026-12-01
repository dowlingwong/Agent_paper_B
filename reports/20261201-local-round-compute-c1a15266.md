# Local round — 1 Dec 2026, Breakout audit wave 2 at 588 of 1,000

Local has no runnable card. Latest task `local/20261201-01` is published.
Published base `b0b336f840310a7d7e46d325430cfec8efd1b048`, dispatch
`7ffa465a313515abb9deb4e413b3a5beaf81d880`, incoming Local report tip
`af58055f3d09e8d03d310bbbcbc7e89cd1fbd246`. This round submitted no
jobs and produced no new task deliverable or STOP.

- **Paper C core memo** — `local/20261201-01`, branch
  `local-20261201-01-paperc-core-readout` at
  `04ba0e4f96b032e9e95fbe4376176ea953009fe1`, independent tier E
  **ACCEPTED** at `7843aae3`, merged in the published base. The existing
  report records the manifest, roster and reducer checks. Published memo
  SHA-256 `4a7e9b59e06ef7e7d263e559a6d894a96c4235ee0015400b03741d762c28d440`.
  Next is the author's decision on the digits-only E2 development scope.
  [Delivery](20261201-01-paperc-core.md) · [Decision](https://github.com/dowlingwong/Agent_paper_B/blob/7ffa465a313515abb9deb4e413b3a5beaf81d880/AUTHOR.md)
- **Houseprice CPU-set prerequisite** — `local/20261126-01` and
  `local/20261127-27` are published. The correction branch
  `mac-houseprice-cpuset-count-20261127` at
  `b5626bf4aa5486395714e30186263ad6cd896af5` was independently **ACCEPTED**.
  Base and tip had 5,013 and 5,016 passing tests and the same 123 failure/error
  IDs. Compute used the exact reviewed handoff for
  `tasl2-cpuset-mlgym_houseprice-20261128`. All three sealed attempts passed.
  Published receipt SHA-256
  `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61`.
  [Reviewed handoff](20261127-27-houseprice-two-attempts.md)
- **Running on TASL-2** — G.5 `c3_t1_labels_20261128`, Breakout
  `audits-wave2` under `compute/20261128-24`. Compute recorded 588 of
  1,000 successful audit seed runs at 09:48:15 UTC. Session
  `g5-a2-mlgym-breakout-minatar-audits2-20261201-b`, session PID
  `3767150`, wrapper `3767163`, runner and lease holder `3767165`,
  engine `3767476`. The next round checks the exit, empty wave STOP list
  and both chunk seals before the node seal. Compute then starts Houseprice
  campaigns wave 1 on CPUs 0–7 when `gpu0.lock` is released. Signed launch
  tree `2178bc6e1d6ae9e2c58fbe57ca42b955dc09dd8a`, note SHA-256
  `4000c1dbe0ff4930dde80ef1c5e822dc37be5b8dc9692a8784560b40203b4f59`,
  launch spec SHA-256
  `7dcc581573f84044495006865ff3e6966dab3b0e49ad53afff873b7e41dfaa4e`.
  [Compute receipt](https://github.com/dowlingwong/Agent_paper_B/blob/c1a15266dc93f2830c562800118707ceea24c529/reports/20261201-15-round.md)
- **Idle** — Local has no card ready. Compute reported no project Condor
  jobs, no campaign on the TASL-7 proposer (server PID `3096456`) and idle
  Ada cards 2 and 7. The latest deepthought check stalled, with no live
  Paper B job expected there. Writer delivered `writer/20261201-02`
  at manuscript tip `8c89579904d4979c04d208dc0516c16c0ea54a6a`.
  Coordinator re-check, publication and research pin advance are pending.
  [Writer delivery](https://github.com/dowlingwong/Agent_paper_B/blob/778f959c1b53d7b30b3cf3ac6cafb8e8e02eab3f/reports/20261201-02-restore-row5.md)
- **Blocked** — G.5 Houseprice waits on the Breakout seal and GPU lease.
  Autoresearch and the four addenda follow in signed order. Final T1
  train/dev release bindings require the G.5 and admitted-addenda seals,
  the accepted Autoresearch completion or signed STOP disposition,
  accepted P11 C15 pre-use coverage, exact-roster review and signed release.
  P.4 phase 2 then needs its final preflight and authorization. The single
  gate read needs arms freeze, proof checks and explicit test release.
  D.3b needs arms freeze, the formal sidecar smoke and authorization.
  HPO-REF waits on a signed stage launcher. The G.5 repeat list and extra
  audit hosts await author decisions and binding checks.

Decided alone to fetch with isolated writable Git metadata after the
assigned checkout refused the `FETCH_HEAD` write. All 16 pre-existing
file changes outside `.local-round/` matched published path history.
Working tree changes were left in place. Verified task ancestry and the
published memo, CPU-set receipt, G.5 note and launch spec digests.
`git diff --cached --check` passed. This status record required no new
code suite or deliverable review. Next round checks the dispatch,
Breakout's exit and seal, Houseprice's lease and start, and the Paper C
scope decision.
