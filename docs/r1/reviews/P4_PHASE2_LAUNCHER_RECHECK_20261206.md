# Independent Tier-E recheck of the P.4 phase 2 launcher

Task `local/20261206-13`. Rechecked candidate
`23d41fe8b14267c528c918d154f721451512bcb3` and launcher commit
`5951ab04013f508d453c6cc114a1b157a2f093bd` against base
`30980ab3efd2363bded6abb255831509c4d38c98`. I used a detached checkout
of the committed candidate, the public bindings and synthetic tests.
No Ada job, protected-data read, project signing or publication was
performed.

- **B1 closed.** The launcher reads the production `model.MANIFEST`
  and hashes the files listed there. The weighted fit fixture now writes
  that filename and completes a fit and suite report.
- **B2 closed.** Both Kev candidates use their native `softmax12`
  readout. Both primary Qwen controls use `linear12`, which is the
  signed fresh LayerNorm/linear head. The unsigned note identifies
  the separate secondary bin-token reporting scope.
- **B3 closed.** `choose_arms` explicitly includes the overall primary
  Kev in the per-arm calibration roster. The regression test reproduces
  the near tie from the initial review and verifies both choices now
  point to the same primary candidate. The integration fixture verifies
  uncalibrated selection followed by seed-zero calibration.
- **M1 closed for this launcher.** The fit, selection and calibrated
  completion receipts now bind the recomputed checkpoint tree. The
  handoff identifies the separately reviewed freeze-pin conversion,
  including the fields used by the D.3b binder. The existing arms-freeze
  validator remains the downstream acceptance check.
- **M2 closed for the GPU code and resource tally.** Runtime receipts
  name the host. The fit drops the forecaster and synchronizes/releases
  its CUDA allocations before releasing the device lease. The lease
  receipts record held hours and foreign occupancy at the start and end.
  A synthetic shared-card OOM is classified as infrastructure. The
  handoff uses empty cards first, records stopped-attempt costs, and
  calls for reporting at 255 held device-hours under R1-NO-TIMEOUT.
- **m1 closed.** The runtime helper boundaries convert their specific
  refusal classes into the launcher's STOP response.

**Operational minor.** Carry the existing R1-COMPUTE Paper A
waiting-card check into the Compute dispatch report for Ada. It is an
operator prerequisite before fitting and is separate from checking
Paper B job IDs and leases.

The two focused phase-2 test files passed **15/15** in the detached
candidate. The diff check passed. The unsigned draft parses with 17
distinct keys. The recheck confirmed the matching launch digest and
receipt digest, the caller's host and SFT configuration hashes and the
launcher's byte identity at the proposed signing parent.

| Reviewed binding | SHA-256 |
| --- | --- |
| Exact launch spec | `184cf4149f9dc6d3d4b66d3553837459275dcffb1ef931b738e7e41d3bad12ac` |
| Unsigned stage note | `a0c8ad52dca9d8a6980e91c7ae326c8fa5581999e410451373e00f013b26387d` |
| Final Ada preflight | `b0e87eb7904f314281233be878f2a1ec242e8148d4ac14be8f453f69d18075df` |
| Data spec | `a978eb5efeb3e432b2ab1885f558cc26d1a90f95d385a6308fdf42d49c8f1cfb` |
| Signed G.5 readings amendment | `6c7c215694fa2a40a9571b99862ac1ee4e8634e9c8663118d623b83f3ad0ebd8` |

**Verdict: ACCEPTED WITH ONE OPERATIONAL MINOR** for the Local launcher,
exact spec and unsigned stage note. The card's coordinator-side
published-fixture authorization simulation and full-suite comparison,
the verified one-file project commit, and the author's signature and
publication remain production prerequisites.
