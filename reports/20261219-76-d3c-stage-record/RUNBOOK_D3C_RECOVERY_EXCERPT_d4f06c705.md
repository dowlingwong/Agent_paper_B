# Cleared runbook excerpt · complete "B D.3c recovery" section

Source: `docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md` at research main commit
`d4f06c705067cbaa4ac9065ef2af6444ad79fc75`; file sha256
`30d85b7a8d35003e341881ef5da5c414a738a953d05b4ea7abaf5697121199ee`; lines **135–159**
(complete section, from `#### B D.3c recovery` through the line before `#### C SGD-DL pilot`).

```text
 135  #### B D.3c recovery
 136  
 137  Retain the [prior Linux STOP](https://github.com/dowlingwong/Agent_paper_B/blob/10d9b4a3f0e2641b83940f73ce5fedf4100b6c08/reports/20261215-10-linux-receipts-b-stop.md).
 138  Reproduce the timestamp false positive, test a structured comparison with positive and negative
 139  fixtures, and obtain clean matched Linux receipts on the corrected version. Check leases, watchdog,
 140  interpreter and dataset pins. Reuse the [engineering measurements](../reports/d3c_smoke_20261215/D3C_144_CAMPAIGN_PROJECTION_20261215.md)
 141  for CIFAR-10, FashionMNIST and Breakout MinAtar. Preserve the CIFAR worker reserve and separate JAX
 142  environment for Breakout. Verify the two hosts together before the first production unit.
 143  Keep the descriptive 36 starts × A0/A2/A3/A5. The [audit-inclusive projection](https://github.com/dowlingwong/Agent_paper_B/blob/00c39fa2d78d828b703790a453da0d0b57f838e7/reports/20261219-76-d3c-stage-record/budget.json)
 144  corrects the initial 80 GPU-h scheduling allowance on 19 Dec. The 77.68 GPU-h covers search alone.
 145  Allow 33.8642 GPU-h for distinct audit trees with both leases held, giving 111.5442 GPU-h
 146  before engineering and recovery. The **128 GPU-h** limit leaves 16.4558 GPU-h for those
 147  costs. Keep the prior 13.564692 GPU-h smoke on its historical ledger. Reserve both cards
 148  whenever both are held. Do not rely on identical outcomes to reduce audit costs.
 149  The 167.6042 GPU-h stress case exceeds the cap. Before each four-arm start update projected
 150  costs from elapsed time only. Stop if the remaining full unit and recovery cannot fit.
 151  Preserve incomplete evidence and report the gap. Do not drop starts or draw from another line.
 152  The historical 150 GPU-h reporting line grants no additional budget. Keep the prior smoke separate.
 153  Resolve the STOP on a fresh attempt and obtain the production stage decision and launch note.
 154  
 155  The [TASL-7 Linux rerun](https://github.com/dowlingwong/Agent_paper_B/blob/e723372621d7aaadd442c08e7f554f1d92735a62/reports/20261219-12-d3c-release.md)
 156  was attempt c. Its [terminal receipt](https://github.com/dowlingwong/Agent_paper_B/blob/00c39fa2d78d828b703790a453da0d0b57f838e7/reports/20261219-75-76-status.md)
 157  passed with zero new failures after the pre-existing R1-D3C-M9-RACE-EXCLUSION. Retain the raw
 158  67 and 68 failure counts and both earlier attempts. Recheck TASL-2 connectivity and both leases
 159  before GPU work. Update stage pins and the budget file to the limits above before dispatch.
```

## Dispatch paragraph (role/check binding)

Same file, lines **180–185**:

```text
 180  **Dispatch.** Coordinator publishes the changed cards immediately. Compute owns submissions and
 181  recovery. Local owns implementation and affected tests. Send ready records to Science independently.
 182  For each evidence stage bind execution, scoring, specified reads, reporting and publication in one
 183  Science ACCEPT and PLAN entry, then launch and collect automatically within those limits. No repeat
 184  budget vote within scope. Reuse the existing watcher and [batch procedure](BATCH_EXECUTION.md).
 185  Log the next clearing event for an unavailable host or failed dependency and continue the other lines.
```
