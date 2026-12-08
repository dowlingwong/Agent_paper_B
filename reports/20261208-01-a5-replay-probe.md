# local/20261208-01 — Kev-4B dev replay diagnostic candidate

for: coordinator

- **Task and base.** `local/20261208-01`, §5.2 of the independent investigation
  `caa9b74f` and queue `b8c4ea90`. Published base
  `5766d5a092d496942997fb497d95d43d95ac63ba`.
- **Candidate.** `local-20261208-01-a5-replay-probe` @
  `64e45a3ed51bc56338b3c0f86c5d6e09a9b1bdda`. Runner SHA-256
  `ad96bd3f792bd8578058b9b51c929b115efc568f472659f5125d30dfcd2f4424`.
- **What it checks.** Four desk-prepared legs compare the same-process and
  fresh-process results, original GPU, and Phase 2 inference preamble against
  the sealed logits. The implementation uses the selected checkpoint,
  temperature, dev projection and comparator. Raw logits stay on the data
  host. A fresh diagnostic leg directory, isolated GPU and the existing lease
  are required. The exact commands are in the [handoff][handoff].
- **Tests and review.** 23 focused tests passed, including sealed-logit hash
  refused on substitution, bitwise batch comparison, and the 4B-specific
  phase-2 preamble on all four arms. Diff check PASS. Full-suite comparison is
  queued serially after D.3b. Please route the independent probe review.
- **Next.** Compute first completes the approved no-GPU §5.1 census and
  checks the diagnostic trigger. Then run the reviewed probe under the
  admitted card, record bit-exact results and observed configs, and select
  the runner follow-up. The signature and production remain held.

**Decided alone.** Prepared the controlled probe, including the phase-2 path
helper, ahead of the observed kernel configs. The existing predictor,
comparator `114ed39e…` and the 0.001 limit govern that later change.

[handoff]: https://github.com/dowlingwong/Agent_paper_B/blob/64e45a3ed51bc56338b3c0f86c5d6e09a9b1bdda/docs/r1/proposals/A5_KEV4B_REPLAY_DIAGNOSTIC_20261208.md
