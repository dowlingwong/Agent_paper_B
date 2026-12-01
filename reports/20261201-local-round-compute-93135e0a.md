# Local round — 1 Dec 2026, Breakout audit wave 2 at 653 of 1,000

Local is idle after reconciling `STATE.md`, the ordered cards and the
existing delivery reports. Latest Local card `local/20261201-01` is
published. No new task branch, STOP or job submission this round.

- **Published base** `b17e5aa8d49f1fc3bdfb5989c616c54595c11368`;
  dispatch `ac2d10fffbe0d9f9591b59cec4cedfdd20a0265f`; incoming
  `coord/local` `a19b19b44e8c77f16de8a6c38e1d3407eed2eb33`.
  [Ordered queue](https://github.com/dowlingwong/Agent_paper_B/blob/ac2d10fffbe0d9f9591b59cec4cedfdd20a0265f/STATE.md)
- **Paper C core memo** — `local/20261201-01`,
  `local-20261201-01-paperc-core-readout` at
  `04ba0e4f96b032e9e95fbe4376176ea953009fe1`, independent tier E
  **ACCEPTED** at `7843aae3`, merged at `b0b336f84`. The delivery
  report records the manifest, roster and reducer checks. Published memo
  SHA-256 `4a7e9b59e06ef7e7d263e559a6d894a96c4235ee0015400b03741d762c28d440`.
  The next step is the author's decision on the digits-only E2 development
  scope. [Delivery](20261201-01-paperc-core.md) · [Decision](https://github.com/dowlingwong/Agent_paper_B/blob/ac2d10fffbe0d9f9591b59cec4cedfdd20a0265f/AUTHOR.md)
- **Houseprice CPU-set prerequisite complete** — `local/20261126-01`
  merged at `47df6f55`; follow-up `local/20261127-27` branch
  `mac-houseprice-cpuset-count-20261127` at
  `b5626bf4aa5486395714e30186263ad6cd896af5` is an ancestor of the base
  and independently **ACCEPTED**. The correction's full suite had 5,013
  passing on base and 5,016 on tip, with the same 123 failure/error IDs.
  Compute used the reviewed command for
  `tasl2-cpuset-mlgym_houseprice-20261128`. The three sealed TASL-2
  CPU 0–7 attempts passed the signed completeness, determinism, reference
  equality and 9.486 s criteria. Published receipt SHA-256
  `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61`.
  [Original fix](20261126-01-cpuset-fix.md) · [Reviewed rerun handoff](20261127-27-houseprice-two-attempts.md)
- **Running on TASL-2** — G.5 `c3_t1_labels_20261128`, Breakout
  `audits-wave2` under `compute/20261128-24`. Latest Compute receipt
  records 653 of 1,000 successful audit seed runs at 10:24 UTC
  (653/730 in chunk 0), zero infrastructure reruns and no STOP.
  Session `g5-a2-mlgym-breakout-minatar-audits2-20261201-b`, session
  PID `3767150`, wrapper `3767163`, runner and lease holder `3767165`,
  engine `3767476`. Compute checks the runner exit and empty wave STOP
  list, seals both chunks and the node, then checks `gpu0.lock` before
  starting Houseprice campaigns wave 1 on CPUs 0–7. Signed launch tree
  `2178bc6e1d6ae9e2c58fbe57ca42b955dc09dd8a`; note SHA-256
  `4000c1dbe0ff4930dde80ef1c5e822dc37be5b8dc9692a8784560b40203b4f59`;
  launch spec SHA-256
  `7dcc581573f84044495006865ff3e6966dab3b0e49ad53afff873b7e41dfaa4e`.
  [Compute receipt](https://github.com/dowlingwong/Agent_paper_B/blob/93135e0a3a17d9401e92e368706621c092f9f8d4/reports/20261201-16-round.md)
- **Idle** — Local and Writer have no ready cards. The coordinator
  published the D.3a manuscript results at `fe320600` and advanced the
  research pin. Compute observed no project Condor or Ada job. The
  TASL-7 proposer is alive (server PID `3096456`) and idle for campaigns.
  The latest deepthought status read stalled. Its D.3a audit is already
  sealed and no live Paper B job is expected there.
  [Writer receipt](https://github.com/dowlingwong/Agent_paper_B/blob/94bd0c3baa4d80b58fe92ba1d64c535ff5a39e0b/reports/20261201-writer-round-ac2d10fff.md)
- **Blocked** — Houseprice waits on the Breakout seal and GPU lease.
  Autoresearch and the four addenda follow in signed order. Final T1
  train/dev bindings need the G.5 and admitted-addenda seals, accepted
  Autoresearch completion or signed STOP disposition, accepted P11 C15
  pre-use coverage, exact-roster review and signed release. P.4 phase 2
  then needs its final preflight and authorization. The gate needs frozen
  arms, proof checks and explicit test release. D.3b needs frozen arms,
  the formal same-job sidecar smoke and authorization. HPO-REF awaits its
  signed stage launcher. The repeat-list proposal and extra G.5 audit
  hosts await the decisions and bindings in their existing reports.

Decided alone to fetch with isolated writable Git metadata after the
assigned checkout refused the `FETCH_HEAD` write. The assigned checkout's
16 pre-existing file changes outside `.local-round/` matched the current
or historical published bytes at those paths and were preserved. Checked
task ancestry, manuscript pin, memo and G.5 digests, and report whitespace.
This status record changes no code and uses the existing independent
review verdicts. The next round checks the refreshed queue, Breakout's
exit and seal, Houseprice's lease and start, and the Paper C scope decision.
