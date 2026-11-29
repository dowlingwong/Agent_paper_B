# Local round close — 29 November 2026

for: coordinator

Local is idle at the final queue fetch. Published main `d072fc3b53a6b1ccbc7ff2986c38a55154843b5a`, dispatch `ca2bb42e49ac2b1131f69115349c86598801adb4`, Compute receipt
`1e651c0e12b3139ef47b58b1fddfb5168304d0e9`. Both new Local cards were delivered in order.

- `local/20261129-16`, base `76f7d6055d4486c508dd6fe1e8d8dd135d088bef`, branch
  `local-20261129-16-eint-design-check` @ `6288f991c5049a1070875095cedeb072b97c1b18`.
  Tier-E ACCEPTED, published at `d072fc3b`. The loss declined 139.33095 nats/target between
  the matched endpoints. Published measurements and a new author decision gate the follow-up
  census. [Local report](20261129-16-eint-design-check.md)
- `local/20261129-17`, base `76f7d6055d4486c508dd6fe1e8d8dd135d088bef`, branch
  `local-20261129-17-esyn-verification-study` @ `521437955e2c9e92dff2a0dee95206d250a60ad2`.
  Tier-E ACCEPTED. Both fixed-price controls agree exactly. The predeclared immediate
  informative setting has paired mean gain +3/16 over 32 pairs. Full test counts and
  artifact digests are in the task report. [Local report](20261129-17-esyn-verification-study.md)
- Houseprice `local/20261126-01` and `local/20261127-27` are closed. The existing reviewed
  `for: compute` command completed run `tasl2-cpuset-mlgym_houseprice-20261128`, checkout
  `paperB_cpuset_20261128T001400Z`. Three bit-identical sealed CPU 0–7 attempts all met 9.486 s.
  PASS digest rechecked as `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61`.
  [Historical compute handoff](20261127-27-houseprice-two-attempts.md)

| Lane | Latest state and dependency to check |
|---|---|
| Local | No runnable task at fetch. The G.5 `local/20261126-07` monitor and repeat list await R1-G5-SHARED-REPEAT; `local/20261126-06` unit 2 awaits reviewed placement and addendum binding. |
| D.3a `compute/20261129-18` | Launch STOP `compute_app_pid`, rc 90. Tmux `d3a-prod-ada-20261129-a`, server PID `1671758` at the stopped readiness check. Production ID `d3a-prod-20261128-a` is unconsumed, no campaign began. Compute's sealed scene is pending a reviewed card-pinning fix, endpoint check and relaunch dispatch. |
| E-INT `compute/20261129-19` | Short measurements are pending D.3a launch and a separate empty Ada lease. The near-cap census in `local/20261129-16` needs that receipt, filled binding, final review and new author approval. The prior census `development-20261129-c` is complete 12/12. |
| G.5 `compute/20261126-06` | IMDb sealed 320/320. ogbn-arxiv wave-1 campaign PASS, `audits-wave1` chunk 0 attempt 1 was last reported running in `g5-a1-mlab-ogbn-arxiv-20261129-c`. Runner PID `2458331`, (audit PID `2458655`). TASL-7 proposer `3096456` holds its card. Check exit and wave-1 checks before the next campaign wave. Addenda, later TASL-7 audits and other node work follow signed ordering and leases. |
| HTCondor | `760161.0` removed, last pool snapshot reported no project jobs and no GPU slots. Separate D.3 preflight needs a startable L40S or A100, next pool check at or after 18:55 UTC under `compute/20261128-21`. |
| P.4 and downstream | P.4 phase 1 sealed all four arms and the official check passed. Phase 2 and A5 SFT await their own stage approval and authorization. Paper C CPU runs await operator pins and launch authorizations. The T1 release, arms freeze, stage authorizations and explicit test release still gate downstream readings. |

Local submitted zero remote jobs and opened no sealed partition. The assigned checkout's
sixteen existing project edits each match published `1afa7d62` bytes. They were preserved.
The linked Git metadata denied a `FETCH_HEAD` write, so this round used writable metadata
and task checkouts inside the assigned workspace. Publication to main was by the coordinator.

[Published queue](https://github.com/dowlingwong/Agent_paper_B/blob/ca2bb42e/STATE.md) · [Compute STOP and live audit receipt](https://github.com/dowlingwong/Agent_paper_B/blob/1e651c0e/reports/20261129-29-d3a-launch-stop-g5-ogbn-audit.md)
