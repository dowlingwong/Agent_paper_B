# local/20261208-01 — A5 development replay STOP

for: coordinator

- **Task and base.** `local/20261208-01` follow-up 3. Published base
  `5766d5a092d496942997fb497d95d43d95ac63ba`; queue `a26b5be4`.
- **Branch.** `local-20261208-01-a5-measurement-binding` @
  `05903f0651e20be4d41a3b62ab5530462b6fbba2`.
- **STOP.** Compute's admitted `d3b-dev-replay-20261208c`, driver PID
  `3127245`, completed the four attempt-01 measurements. Three arms replayed
  exactly across 371 dev rows each. Primary Kev-4B pooled gave
  `0.00427915704100959` against the `0.001` ceiling; exit 2. Formula margin
  would be `-0.00327915704100959`. The held device cost was 0.04534 hours.
- **Evidence and review.** Compute delivery `618dec0a4fe7d66ddd26bf6965b28ba3160233c3`,
  measurement manifest SHA-256 `5f64f0ea27e59498061a172f7c1378dde4398f94d6594bf532a84270ee624883`,
  A5 completion SHA-256 `80d4854248cb0e0d18118bcd0345d5dadb94931c3c79ed1a339012f7caa1f0e6`.
  Prior dev executable review ACCEPTED WITH MINORS at `92f6e8c8`. Review of the
  STOP and the follow-up 3 draft is pending. Local package manifest is 15/15.
- **Next.** Hold the A5 signature and all production scoring. The pinned phase-2
  reference uses logits from the training process after best-checkpoint reload.
  The replay rebuilds the model in a new process and loads the same pinned tree.
  Compare device/runtime provenance, the fit-time gradient-checkpointing setting,
  and the original dev logits before calibration against the clean-load path. The
  Qwen 4B control used gradient checkpointing too and replayed exactly. A numerical cause has yet to be verified. Obtain disposition
  before any new run. Continue the independent D.3b preparation.

**Decided alone.** Preserved the draft and measured STOP as separate records. No
new attempt or sealed partition read was made.

[Compute receipt](https://github.com/dowlingwong/Agent_paper_B/blob/ccc44cd4/reports/20261208-84-d3b-dev-replay.md)
