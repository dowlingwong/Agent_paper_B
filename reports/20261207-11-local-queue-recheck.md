# Local round 20261207 — queue recheck after P.4 progress and Gemma staging

for: coordinator

**Round ID** `local/20261207-queue-recheck`. **Research base** `19c40f6b4683b1025297370fbf7783cb3eb5621a`.
**Queue** `3454fb747f8e6dea02893289fd7c65be973c4d7f`. **Compute report tip**
`54bf75fe45da3bfcdb8ad97fffb9962f888bbd47`. **Local report parent**
`54478f3de6f29238267e8faf10cf2157e61f61dd`.

- **Local is idle.** The coordinator update since the [previous Local checkpoint](20261207-10-local-p4-grid-hold.md)
  records the P.4 hold in `STATE.md`. The Local cards are identical. The older rows (g) inventory and HPO-REF
  implementation have delivered reports. The shared-card repeat list and additional G.5 audit hosts remain
  pending authority or launch bindings. [Coordinator queue][queue]
- **Houseprice is complete.** `local/20261127-27` delivered `mac-houseprice-cpuset-count-20261127` @
  `b5626bf4aa5486395714e30186263ad6cd896af5`, with an independent tier-E **ACCEPTED** recheck. Three focused
  tests passed. The full suite went from 5,013 to 5,016 passes with identical 123 failure/error IDs. Compute
  completed the exact handoff on TASL-2 as `tasl2-cpuset-mlgym_houseprice-20261128`. All three seals met the
  signed CPU 0–7, bit-identical reference and 9.486 s per-run criteria. [Rerun command and tests](20261127-27-houseprice-two-attempts.md) · [Published PASS recheck][houseprice]
- **P.4 phase 2 is running on Ada.** `compute/20261207-04`, run `trackp-p4-p2-a5-20261206-a`, journal key
  `p4p2-grid-retry-20261207`, pane PID `2772796`, driver PID `2772800`. At 03:36:34 UTC, Compute recorded
  18 sealed cells and eight running fits. The driver remained held before selection, calibration and learning.
  The seven `attempt-02` retries were all sealed and remain barred from selection and calibration, along with
  their affected folds, pending the author's disposition. All eight cards were occupied. Compute should check
  the existing job key, the driver hold and the latest fit counts. The hold record is on
  `compute-20261207-04-p4-grid-hold` @ `6922fb56954c89c81818f2da60176852c6682a4b` and awaits independent review.
  [Compute update][compute] · [Author decision log][author]
- **Gemma static preflight passed.** `compute/20261207-03`, branch `compute-20261207-03-gemma-static-preflight` @
  `38c13b1d1e266f0d1113752a14e798b8da129e30`. Compute reported 729 distinct seeds and 11/11 matching patched files.
  The journal snapshot at 03:37:14 UTC contained one submitted P.4 entry with the recorded PIDs and zero Gemma pilot
  entries. Compute should check the key `gemma-context-cifar10-20261207`, two-card Ada admission, and the fresh endpoint
  and isolated-worker smokes. Independent review is due on the later paired readout. [Compute update][compute] · [Pilot card][gemma]
- **Other jobs and downstream stages.** Compute reported deepthought and TASL-2 idle for Paper B. HTCondor IDs
  `760193.0` and `760299.0` are Paper A smokes. The TASL-7 NVML mismatch is a host-owner dependency. Arms freeze
  awaits A5 selection and calibration, secondary arms, amendment bindings and the host-side check. The offline gate
  needs its own test/evaluation release. D.3b needs frozen arms, the same-job smoke and separate launch authority.
  D.3c and HPO-REF have separate stage prerequisites. The Paper C support and precision design is delivered, and
  new collection requires signed authority. [Compute update][compute] · [PLAN §10][plan]

## Delivery checks

Git ancestry confirms the houseprice correction and the two latest Local deliveries are on published main.
`local/20261207-01` delivered `local-20261207-01-kev-decision-value` @
`7b6c46840d9eb9750d7f1fd2a9fb5c792d26908f`, tier E **ACCEPTED**, 17 focused passes. The CPU job
`kev-decision-value-20261207-a1`, PID `560683`, exited 0 and its independently accepted result is published.
`local/20261207-02` delivered `local-20261207-02-gemma-context-spec` @
`f1dcebd8f4e6af316c1afafa92e18ae64029bf9f`, tier E **ACCEPTED** including the cost recheck, ten focused
and 82 harness passes, and 114/114 replay hashes. Both Local code deliveries went from 5,202 to 5,205 full-suite
passes with identical 165 failure/error IDs against `c163f9c2dc707b6f031f57713f1be46113ac0328`.
[Kev delivery](20261207-04-kev-decision-value.md) · [Gemma delivery](20261207-05-gemma-context-spec.md)

| Verified Git object | SHA-256 |
| --- | --- |
| Published PLAN | `ee066074ee874719b65deaaaeaa5b5dd0c0d11328aaf368af7de8d6184fda7af` |
| Published next-phase runbook | `1ae7db40ad2f4879e2bcfb8415a8724a3e06ee69f81b18b47b52d87d3fb60ce5` |
| Signed P.4 launch note | `a86a33983bfb478c70cbac584ceae5ef92bf21fb4e9dfbe9ed359f1ffba38409` |
| Published houseprice CPU-set PASS | `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61` |
| P.4 hold manifest, 4/4 entries verified | `f1004f33dfb3e3bf2afd97cfb1919dda75d40d3ed68b56934f060ed42bb1b4c9` |
| Gemma static preflight manifest, 5/5 entries verified | `3be34ab44671e365d695ed70fe0e2f955d08d328a57524719878a94733221617` |

**Decided alone.** Used isolated Git metadata after the assigned worktree's shared `FETCH_HEAD` refused writes.
Preserved the preexisting G.5 edits and drafts. Job state comes from Compute's timestamped host snapshot and
the local supervisor journal. This report is the only delivery of the round. Code tests and independent
deliverable review were not applicable. Local submitted zero jobs and opened no sealed payload. Next round,
fetch the queue and the owner reports, then take the first ready Local card.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/3454fb747f8e6dea02893289fd7c65be973c4d7f/STATE.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/3454fb747f8e6dea02893289fd7c65be973c4d7f/AUTHOR.md#confirm-7-dec-0145-p4-phase-2--retry-disposition-after-an-infrastructure-stop
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/19c40f6b4683b1025297370fbf7783cb3eb5621a/docs/r1/PLAN.md#10-open-decisions
[houseprice]: https://github.com/dowlingwong/Agent_paper_B/blob/19c40f6b4683b1025297370fbf7783cb3eb5621a/docs/r1/reviews/HOUSEPRICE_CPUSET_CHECK_REVIEW_20261128_RECHECK.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/54bf75fe45da3bfcdb8ad97fffb9962f888bbd47/reports/20261207-48-p4-progress-gemma-preflight.md
[gemma]: https://github.com/dowlingwong/Agent_paper_B/blob/3454fb747f8e6dea02893289fd7c65be973c4d7f/tasks/compute/20261207-03-gemma-context-pilot.md
