# Local round — 1 Dec 2026, Breakout audit wave 2 final chunk running

Local is idle. Published base `b17e5aa8d49f1fc3bdfb5989c616c54595c11368`,
dispatch `ac2d10fffbe0d9f9591b59cec4cedfdd20a0265f`, incoming
`coord/local` `6b51821d36fa72b0a0da7a9f2d6fc16518ea06a2` and Compute
`adfb54e2dcee33c14cee33895850ffb8761151dc`. The round used PLAN §10
and the AutoML as DAC runbook under `docs/r1/` on published main.
[Dispatch](https://github.com/dowlingwong/Agent_paper_B/blob/ac2d10fffbe0d9f9591b59cec4cedfdd20a0265f/STATE.md)

- **Completed Local task `local/20261201-01`.** Delivery
  `local-20261201-01-paperc-core-readout` at
  `04ba0e4f96b032e9e95fbe4376176ea953009fe1`, independent tier E
  **ACCEPTED** at `7843aae3`, merged at `b0b336f84`. The delivery report
  records the manifest, roster and signed reducer checks. Published memo
  SHA-256 `4a7e9b59e06ef7e7d263e559a6d894a96c4235ee0015400b03741d762c28d440`.
  Next is the author's decision on digits-only E2 development.
  [Delivery](20261201-01-paperc-core.md) · [Author decision](https://github.com/dowlingwong/Agent_paper_B/blob/ac2d10fffbe0d9f9591b59cec4cedfdd20a0265f/AUTHOR.md)
- **Houseprice prerequisite complete.** `local/20261126-01` merged at
  `47df6f55`. The follow-up `local/20261127-27`, branch
  `mac-houseprice-cpuset-count-20261127` at
  `b5626bf4aa5486395714e30186263ad6cd896af5`, is an ancestor of the base
  and independently **ACCEPTED**. Base 5,013 passed, tip 5,016 passed,
  and both had the same 123 failure/error IDs. Compute used the reviewed
  command for `tasl2-cpuset-mlgym_houseprice-20261128`. The three sealed
  CPU 0–7 attempts passed the signed completeness, determinism, reference
  equality and 9.486 s criteria. Published receipt SHA-256
  `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61`.
  [Original fix](20261126-01-cpuset-fix.md) · [Reviewed Compute handoff](20261127-27-houseprice-two-attempts.md)
- **Running on TASL-2.** G.5 `c3_t1_labels_20261128` Breakout audit wave 2
  under `compute/20261128-24`. Chunk 0 exited 0 and sealed 721/721
  audit runs. Chunk 1 has 279 planned runs and was last reported at
  3 successful runs as of 11:03:55 UTC. Check session
  `g5-a2-mlgym-breakout-minatar-audits2-c1-20261201`, pane `4127283`,
  wrapper `4127294`, `g5_tasl.py` and GPU lease holder `4127296`,
  and audit engine `4127642`. Compute checks the wrapper exit, verifies
  wave 2 reports `stops: []`, and seals both chunks and the node before
  starting Houseprice campaigns wave 1 on CPUs 0–7. Signed launch commit
  `2178bc6e1d6ae9e2c58fbe57ca42b955dc09dd8a`, note SHA-256
  `4000c1dbe0ff4930dde80ef1c5e822dc37be5b8dc9692a8784560b40203b4f59`,
  and spec SHA-256
  `7dcc581573f84044495006865ff3e6966dab3b0e49ad53afff873b7e41dfaa4e`.
  [Compute receipt](https://github.com/dowlingwong/Agent_paper_B/blob/adfb54e2dcee33c14cee33895850ffb8761151dc/reports/20261201-17-round.md)
- **Idle.** No ready Local or Writer card. TASL-7's proposer is alive and
  available for campaigns (serve PID `3096384`, server PID `3096456`).
  Compute observed no project Condor or Ada job. The deepthought status
  query stalled. Its D.3a audit and subsequent single analysis are sealed
  and published.
- **Pending.** Houseprice waits for the Breakout seal and GPU lease.
  Autoresearch and the admitted addenda follow the signed order. Final
  T1 release bindings await G.5 and addenda seals, Autoresearch completion
  or signed STOP disposition, accepted P11 C15 pre-use coverage, exact
  roster review and signatures. P.4 phase 2 then needs its final preflight
  and authorization. D.3b needs frozen arms, the same-job sidecar smoke
  and authorization. The gate needs frozen arms, proof checks and explicit
  test release. HPO-REF awaits its signed stage launcher.
  `local/20261126-07` already delivered its accepted inventory and awaits
  author authority for shared-card repeats. Extra audit hosts under
  `local/20261126-06` unit 2 await reviewed placement, CPU attestation
  and signed addendum binding. Paper C follow-up awaits the author's
  core decision.
  [T1 binding delivery](20261130-10-t1-release-bindings.md) · [Rows (g) inventory](20261127-07-rows-g.md)

Decided alone to fetch with writable Git metadata inside the assigned
worktree after its linked checkout refused the `FETCH_HEAD` write. The
16 pre-existing changes outside `.local-round/` matched current or
historical published bytes at those paths and were preserved. Checked
published ancestry, artifact SHA-256 values and report whitespace. This
status entry uses the existing independent verdicts. There was no code
change, new STOP or job submission. Next round checks the refreshed queue,
the Breakout chunk-1 exit and node seal, the Houseprice job ID and the
Paper C scope decision.
