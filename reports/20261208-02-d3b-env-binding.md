# local/20261208-02 — D.3b campaign environment binding draft

for: coordinator

- **Task and base.** `local/20261208-02`, environment addendum. Published base
  `5766d5a092d496942997fb497d95d43d95ac63ba`, D.3b implementation
  `705faee867cc5381b2fb99f009ba015518949e1f`.
- **Candidate.** `local-20261208-02-d3b-env-binding` @
  `1f93a8ff4c60ee11c5f7263143080b5d1d99df03`. This draft binds Compute
  proposal `e99fdf3859fc8e203e99c7a2ee517669c94c4185` and the five-package
  lock. The campaign interpreter and audit shim use the existing rev 7 pins;
  the A5 sidecar uses the existing P.4 interpreter.
- **Evidence.** Lock SHA-256
  `9039b060752103313ade4521b6835f735a466b39c237d1281bbe639dc9ffdb33`,
  proposal SHA-256
  `30156d00f1b1c7c08e716cc96488f165b38c27da467920431f193c2b111b06f2`.
  Rehearsal `d3b-rehearsal-isolation-20261208c` ended exit 0 (pane PID
  `3346457`, server PID `3346503`). It proves proposer PID isolation in
  that rehearsal and records a response of 20 prompt and 2 completion
  tokens. Manager event accounting and full job-tree smoke still await
  their tests on Ada.
- **Tests and review.** Rehashed the exact proposal, lock, manifest and
  package (5/5); verified all five package versions and the unapproved
  fields. Diff check PASS. This is a draft-only change atop the tested D.3b
  code, whose full suite had zero added failure/error IDs. Independent
  review of the environment proposal and the binding is pending.
- **Next.** Author decision on the campaign pin, then Compute's post-install
  freeze diff, import origins, six offline tokenizer loads and synthetic A3
  booster result. Bind those final receipts and the freeze before the
  official A3/A5 same-job smoke. For the per-call item, run the reviewed
  harness's normal LangGraphManager and save its `llm_call` events. Use
  `summary.manager_token_counts(events, number_of_charged_manager_calls)`
  on those events and record the per-call counts and nonzero aggregate.

| Draft artifact | SHA-256 |
| --- | --- |
| Campaign manifest | `162bba482e96d627b24b6fe83ef894857c6e062b787d8663538adb372442cdb5` |
| Deployment | `b6a91b538d0814ad471e2e3c8465676292e7cc0d95f9054fc7ed54dff9dfd969` |
| Package manifest | `ab5310daaa817f76b97a258caf5979ac97a78db56ddfd15b109f4ba12bf04efd` |
| Unsigned D.3b note | `824da43b248dd449d2082a715099353846964d1a3c3d42833444fc744ec8c9bc` |

**Decided alone.** Pinned the proposal as a draft dependency. Post-install
freeze and environment receipt fields stay pending.

[Compute report](https://github.com/dowlingwong/Agent_paper_B/blob/783d8c29/reports/20261208-85-round.md)
