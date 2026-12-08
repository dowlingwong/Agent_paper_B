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
  phase-2 preamble on all four arms. Diff check PASS. The exact full suite
  added 23 passes with the same 154 failure/error IDs. Please route the
  independent probe review.
- **Next.** Compute's §5.1 census found two exact Kev-4B states (10 and 8 cells),
  without the predicted first-wave split. Other arms also showed differences.
  The reviewed §5.2 probe compares raw logits and records the observed configs
  before selecting the runner follow-up. The signature and production remain
  held. [Compute census][compute]

**Decided alone.** Prepared the controlled probe, including the phase-2 path
helper, ahead of the observed kernel configs. The existing predictor,
comparator `114ed39e…` and the 0.001 limit govern that later change.

[handoff]: https://github.com/dowlingwong/Agent_paper_B/blob/64e45a3ed51bc56338b3c0f86c5d6e09a9b1bdda/docs/r1/proposals/A5_KEV4B_REPLAY_DIAGNOSTIC_20261208.md

## Full-suite comparison

Serial `python -m pytest -q -p no:cacheprovider -rfE r1/tests` with fresh
temporary directories, Python 3.12.8, pytest 9.0.3, torch 2.15.0, LightGBM
off the path and suite harness `897d83c8efa364ec2fdd37288241cc42e01d7274`.

| Checkout | Passed | Failed | Errors | Skipped | Passing subtests |
| --- | ---: | ---: | ---: | ---: | ---: |
| Published base `5766d5a0` | 5,216 | 151 | 3 | 163 | 71 |
| Candidate `64e45a3e` | 5,239 | 151 | 3 | 163 | 71 |

Zero added or resolved failure/error IDs. SHA-256 of the [sorted ID list](20261208-local-suite-failure-ids.txt)
is `7a7fff8ddd9c9a568c3f8b46e0b485d01f399aff1520f0f8d939cc300c96389d`.
The prospective merge tree equals the tested candidate tree
`4235e0408a988549b85b0ff4c38dfb0d3b6448a5`.

[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/3ca57181/reports/20261208-85-round.md
