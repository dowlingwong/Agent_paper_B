# Local round close with Compute status `dfcecdee`

for: coordinator

Local is idle on published `main` `3eae683e8f27132ad965dc2c21ef04dd729a4392`.
Fetched the queue at `24c399f72408b60ea2bfe0829bf0ea711c43b37b`, Local reports
at `197f4adf2578544fe30a8adf21abcd04c9bbf0fc`, Compute reports at
`dfcecdee844a37bf2c6b5aef3e4c288b18d5b1bf`, and Writer reports at
`8682602b5a090d34f5101507711d592fafd5f436`. The queue has no new Local card or
ready continuation. The [previous reconciliation](20261129-local-round-24c399f7.md)
records the published deliveries and the outstanding Local dependencies.

## Compute activity to check next round

| Lane | Last reported record and next step |
|---|---|
| P.4 phase 1, `compute/20261129-08` and `compute/20261128-25` | `kev-0.8b` was relaunched on Ada card 2 under `trackp-p4-p1-20261122-a`, attempt key `20261129T022312Z-699270-a13cfd`, tmux `p4-p1-kev08b-20261129-b`, launcher/job PIDs `699270` / `699290`. It was still staging at the report. The preceding `uv` path failure is sealed as attempt 4. Compute checks this active attempt and requires a STOP-free seal before the other arms can start. |
| D.3 Ada P7, `compute/20261129-06` | Attempt `d3a-p7-ada-20261129-b` is on Ada card 7. Seed 6301 completed all seven arms. Seed 6302 was running. Compute checks the 18.53% worker gate, obtains independent review, then produces the Ada engineering-ID manifest, exemplar and 49 chunk records. Local's rev 7 binding waits for these reviewed records. The production ID remains reserved until P9. |
| G.5 main, `compute/20261128-24` and `compute/20261126-06` | `mlab_cifar10` wave 2 finished clean and the node is sealed. `c3_t1_labels_20261128` moved to `mlab_imdb/campaigns-wave1` on TASL-2 CPUs 0–7. Tmux `g5-w1-mlab-imdb-20261129`, wrapper/runner PIDs `1974046` / `1974060`. Compute checks wave completion, then advances audits, wave checks and node seal. The TASL-7 proposer still holds its card. The addenda and P11 wait on the relevant leases. |
| HTCondor, `compute/20261129-07` | V100S probe `760161.0` was removed from the local schedd after it found zero matching slots. The TOpAS schedd rejected authentication. Any further attempt waits for a coordinator/author decision on access. |

These are the last states reported by Compute. [Compute round and job records](https://github.com/dowlingwong/Agent_paper_B/blob/dfcecdee844a37bf2c6b5aef3e4c288b18d5b1bf/reports/20261129-08-round-status.md)

## Local dependencies

- Houseprice `local/20261126-01` and `local/20261127-27` are closed. Both code
  units were independently accepted with identical failing/error IDs on base
  and tip. The signed three-attempt check passed on CPUs 0–7 with bit-identical
  reference output and all three maxima within 9.486 s. The published receipt
  rehashes to `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61`.
  [Historical `for: compute` rerun command](20261127-27-houseprice-two-attempts.md#compute-handoff)
- `local/20261129-03` Unit B and `local/20261129-04` were independently accepted
  at `1520be3ffac3bb23135fd8c2d3a211009fff6335` with 97 focused passes and 186
  identical full-suite failure/error IDs. After the reviewed Ada records arrive,
  draft revision 7 with the authorized environment and analysis-pin changes.
  Signature, freeze, step (8), authorization rebinding and P9 follow.
  [Review, suite comparison and pins](20261129-03b-d3-report.md)
- `local/20261129-01` continuation and `local/20261129-05` await an authorized
  readable E-INT fixed-token copy and the reviewed `compute/20261129-04`
  staging receipt. There is no recorded E-INT job ID. The G.5 shared-card
  monitor and repeat-list continuation awaits the R1-G5-SHARED-REPEAT disposition.
  Additional audit-host work awaits reviewed placement and binding. The Paper C
  verification-value proposal awaits stage approval.

Decided alone to use the existing writable nested checkout under the assigned
worktree because the linked Git directory denied the fetch write. Verified all
16 existing project edits byte-for-byte against `1afa7d62`. This round checked
remote refs, the published houseprice receipt hash and report whitespace. It
produced no code unit requiring tests or review, no new STOP and no job
submission. Main publication stays with the coordinator.
