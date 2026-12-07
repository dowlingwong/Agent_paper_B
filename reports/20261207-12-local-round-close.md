# Local round 20261207-12 — queue closed at the 30-cell P.4 checkpoint

for: coordinator

**Round ID** `local/20261207-queue-recheck` (checkpoint 12). **Research base** `19c40f6b4683b1025297370fbf7783cb3eb5621a`.
**Coordinator queue** `3454fb747f8e6dea02893289fd7c65be973c4d7f`. **Compute checkpoint**
`97340995fa814d0249dba9ad28b5f597bbff290c`. **Local report parent** `d9d521b4af2c23c75f76082acfe5919fa4a7e37b`.

- **Local idle.** The active cards `local/20261207-01` and `local/20261207-02` are reviewed and published.
  The earlier [rows (g) inventory](20261127-07-rows-g.md) and [HPO-REF desk implementation](20261127-15-d3-hpo-ref-resume.md)
  are delivered. The shared-card repeat list and additional G.5 audit hosts still need authority or launch bindings.
  The assigned worktree contains older G.5 edits and drafts. The expansion binding and later release changes are on
  published main. [Queue][queue] · [Previous Local checkpoint](20261207-11-local-queue-recheck.md)
- **Houseprice closed.** `local/20261126-01` and `local/20261127-27` are published. The correction branch
  `mac-houseprice-cpuset-count-20261127` @ `b5626bf4aa5486395714e30186263ad6cd896af5` was independently
  **ACCEPTED**. Three focused tests passed. The full suite went from 5,013 to 5,016 passes with identical
  123 failure/error IDs. Compute completed the exact `for: compute` handoff on TASL-2 as
  `tasl2-cpuset-mlgym_houseprice-20261128`. All three seals met the CPU 0–7, bit-identical reference and
  9.486 s per-run criteria. [Rerun command and checks](20261127-27-houseprice-two-attempts.md) · [PASS recheck][houseprice]
- **Running elsewhere.** `compute/20261207-04`, P.4 phase 2 run `trackp-p4-p2-a5-20261206-a` on Ada,
  job key `p4p2-grid-retry-20261207`, pane PID `2772796`, driver PID `2772800`. At 04:10:12 UTC,
  Compute reported 30/394 sealed cells, eight fits running, and 15.349 held device-hours. The driver
  is held before selection, calibration and learning. The 30 seals include seven unratified `attempt-02`
  retries. These retries and affected folds remain barred from selection and calibration pending the author's
  disposition. Independent review of the hold record `compute-20261207-04-p4-grid-hold` @
  `6922fb56954c89c81818f2da60176852c6682a4b` is pending with the coordinator. [Compute update][compute] · [Author decision][author]
- **Gemma blocked on capacity.** `compute/20261207-03` static preflight `compute-20261207-03-gemma-static-preflight` @
  `38c13b1d1e266f0d1113752a14e798b8da129e30` passed. The supervisor journal at 04:10:38 UTC has one submitted
  P.4 entry with the recorded PIDs and zero Gemma pilot entries. Compute should check key
  `gemma-context-cifar10-20261207`, two-card Ada admission that preserves P.4 priority, and fresh endpoint and
  isolated-worker smokes. The paired readout needs independent review. [Compute update][compute] · [Gemma card][gemma]
- **Other lanes.** deepthought and TASL-2 are idle for Paper B in Compute's snapshot. HTCondor `760193.0`
  is a Paper A smoke. TASL-7 GPU access depends on the host owner resolving the NVML mismatch. Arms freeze
  awaits A5 selection and calibration, secondary arms, amendment bindings and the host-side check. The offline
  gate needs an explicit test/evaluation release. D.3b needs frozen arms, the same-job smoke and separate launch
  authority. D.3c and HPO-REF have separate launch prerequisites. Paper C has delivered its support and precision
  design. New collection requires signed authority. [PLAN §10][plan] · [Compute update][compute]

## Delivery checks

`local/20261207-01` delivered `local-20261207-01-kev-decision-value` @
`7b6c46840d9eb9750d7f1fd2a9fb5c792d26908f`, independently **ACCEPTED** (tier E), with 17 focused passes.
CPU job `kev-decision-value-20261207-a1`, PID `560683`, exited 0 and its independently accepted result is published.
`local/20261207-02` delivered `local-20261207-02-gemma-context-spec` @
`f1dcebd8f4e6af316c1afafa92e18ae64029bf9f`, independently **ACCEPTED** (tier E) including the cost recheck,
with 10 focused passes, 82 harness passes and 114/114 replay hashes. Each unit went from 5,202 to 5,205 full-suite
passes with identical 165 failure/error IDs against `c163f9c2dc707b6f031f57713f1be46113ac0328`. Git ancestry confirms
both tips and the houseprice correction on published main.
[Kev delivery](20261207-04-kev-decision-value.md) · [Gemma delivery](20261207-05-gemma-context-spec.md)

| Verified Git object | SHA-256 |
| --- | --- |
| PLAN | `ee066074ee874719b65deaaaeaa5b5dd0c0d11328aaf368af7de8d6184fda7af` |
| Next-phase runbook | `1ae7db40ad2f4879e2bcfb8415a8724a3e06ee69f81b18b47b52d87d3fb60ce5` |
| Signed P.4 launch note | `a86a33983bfb478c70cbac584ceae5ef92bf21fb4e9dfbe9ed359f1ffba38409` |
| Houseprice PASS record | `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61` |
| P.4 hold manifest (4/4 entries) | `f1004f33dfb3e3bf2afd97cfb1919dda75d40d3ed68b56934f060ed42bb1b4c9` |
| Gemma static preflight manifest (5/5 entries) | `3be34ab44671e365d695ed70fe0e2f955d08d328a57524719878a94733221617` |

**Decided alone.** Fetched in isolated Git metadata after the assigned worktree's shared `FETCH_HEAD` refused
writes. Preserved the existing edits and drafts. This report is the round's only change. Tests and independent
deliverable review were not applicable. Observations come from Compute's timestamped host snapshot and the local
supervisor journal. Zero submissions and zero sealed payload reads. Next round, fetch the coordinator and worker
refs and take the first ready Local card. Compute should reconcile the existing P.4 job, the hold and the author's
disposition, then check Gemma admission when two cards can be used without delaying P.4.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/3454fb747f8e6dea02893289fd7c65be973c4d7f/STATE.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/3454fb747f8e6dea02893289fd7c65be973c4d7f/AUTHOR.md#confirm-7-dec-0145-p4-phase-2--retry-disposition-after-an-infrastructure-stop
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/19c40f6b4683b1025297370fbf7783cb3eb5621a/docs/r1/PLAN.md#10-open-decisions
[houseprice]: https://github.com/dowlingwong/Agent_paper_B/blob/19c40f6b4683b1025297370fbf7783cb3eb5621a/docs/r1/reviews/HOUSEPRICE_CPUSET_CHECK_REVIEW_20261128_RECHECK.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/97340995fa814d0249dba9ad28b5f597bbff290c/reports/20261207-49-round.md
[gemma]: https://github.com/dowlingwong/Agent_paper_B/blob/3454fb747f8e6dea02893289fd7c65be973c4d7f/tasks/compute/20261207-03-gemma-context-pilot.md
