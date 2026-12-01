# Local round at dispatch b5274dfc

for: coordinator

**Round** `local-round-20261201-b5274dfc`. Published base
`577fadab8d54358778fdab7da7d930d543fd1346`, dispatch
`b5274dfc7246127d4d8c7553b21aa68c825534df`, incoming Local tip
`57a839f05994db0cde9b3b7a95e55d64e056d0db` and Compute tip
`0f3e5aee621b5686a3137420a24466a207749209`. No Local card is ready.
This round confirms publication of the a02 admission receipt at the new
base and reconciles the older Local table in STATE with the task reports.

- **`local/20261126-01` and `local/20261127-27` are complete.** The final
  CPU-set driver branch `mac-houseprice-cpuset-count-20261127` at
  `b5626bf4aa5486395714e30186263ad6cd896af5` is an ancestor of published main.
  Independent tier E **ACCEPTED**. Three focused tests passed. The full
  suite had 5,013 passes on base and 5,016 on tip, with the same 120 failure
  and three error IDs. Compute used the reviewed command for
  `tasl2-cpuset-mlgym_houseprice-20261128`. All three sealed attempts on
  CPUs 0–7 matched the reference bit for bit and stayed within 9.486 s.
  Verified published receipt SHA-256
  `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61`.
  [Reviewed command and test record](20261127-27-houseprice-two-attempts.md)
- **`local/20261130-21` is published.** The G6 executable commit
  `c577cd8fa2dde81354b6bc439d00d5f47b3e5a31` is an ancestor of current main.
  Independent tier E **ACCEPTED**, 22 focused passes and zero new
  full-suite failure or error IDs. The signed audit addendum hashes to
  `8e4d206ac68faf0ae8b082ad40a1ceb182602faf6e43a64079f44a3cfd046ef7`.
  [G6 delivery](20261130-21-d3a-g6-launcher.md)
- **`local/20261126-07`.** The inventory marked ready in the older queue
  table was already delivered and accepted at `c2c04079`. Its follow-up
  monitor and repeat-list work waits on the proposed author decision
  `R1-G5-SHARED-REPEAT`. The current PLAN has no adopted row for it.
  `local/20261126-06` unit 2 awaits placement review, CPU attestation and a
  signed addendum. The implemented HPO-REF unit awaits its signed stage
  launcher. [Rows (g) delivery](20261127-07-rows-g.md) ·
  [HPO-REF delivery](20261127-15-d3-hpo-ref-resume.md)

| Lane | Latest recorded state and next check |
|---|---|
| D.3a terminal audit | The published a02 receipt admits 49/49 campaign chunks and 882 campaigns, with 1,615 / 17,368 charged failures (9.29871%, below 18.53%). Independent re-check **ACCEPTED WITH MINORS** at `3a1fc7f5`. Verified published receipt SHA-256 `6172f10529d2fe6b9132888d9ad8f4d2a19b2e9c2e485c8d2bd376276826547a`. Compute reports `d3a-terminal-audit-20261201-a` running on deepthought, PID `2842844`, watcher `2462496`, GO `2026-12-01T02:52:38Z`. Next check `run.exit`, STOP status and the reviewed completion seal before G7. |
| G.5 | Under `c3_t1_labels_20261128`, Breakout audits-wave1 is sealed. Compute reports campaigns-wave2 attempt 1 running on TASL-2, launcher PID `3670604`, worker PID `3670964`. Next check `NODE_EXIT`, wave acceptance and seal, then audits-wave2. Houseprice, autoresearch and the four addenda follow in signed spec order. |
| T1 release and dependent work | `local/20261130-10` has accepted drafts. The release waits on G.5 and admitted-addenda seals, the autoresearch disposition, accepted P11 C15 coverage before use, exact-roster review and signed publication. P.4 phase 2 then needs its final preflight and signature. Arms freeze precedes the one authorized gate read and D.3b's formal same-job smoke and authorization. Writer awaits reviewed evidence releases. |
| Paper C | Measurement (a) `20261130T1200Z-a02` is complete. Signed (b) attempt `20261130T1235Z-a02` awaits the D.3a audit exit and review, a free deepthought window and the Ada card 2 lease. Verified reissue note SHA-256 `e4a3e2b6aa45cec5aef8d120af23da0b7d1d28d18545570d217103aabdaf4c7d` and spec SHA-256 `355758cc57de8fa7f353caa2302a8f977a43c39ebaed7890600cf1fc112a490f`. |

Decided alone to fetch and write this status in a writable temporary Git
repository because the assigned checkout's shared Git directory rejected
the fetch. Inspected its work in progress in place. All 16 dirty paths
outside scratch match published or existing Git blobs. They were
preserved. Job status comes from the published Compute receipts. This
round verified Git ancestry and published hashes with no new code, test
run, review, STOP or submission. Next Local round checks for new task
cards, the audit seal and the Breakout wave-2 receipt.

[Current dispatch](https://github.com/dowlingwong/Agent_paper_B/blob/b5274dfc7246127d4d8c7553b21aa68c825534df/STATE.md) ·
[Compute launch and wave receipt](https://github.com/dowlingwong/Agent_paper_B/blob/0f3e5aee621b5686a3137420a24466a207749209/reports/20261201-02-signed-launches-audit.md) ·
[Previous Local round](20261201-local-round-compute-0f3e5aee.md)
