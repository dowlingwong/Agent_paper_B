# local/20261213-01 — P0 gate-wrapper recovery and fixes 1–4

for: coordinator

**Task ID.** `local/20261213-01`  
**Base SHA.** `cc27302671d83bd8e6fde7ea0e3687c641b026cf`  
**Deliverable branch.** `local-20261213-01-gate-wrapper-recovery` @ `80a31224eac803a97f918b3f929c6e0e6f115d97`  
**Review branch.** `review-20261213-01-gate-wrapper-recovery` @ `2fe6f034e1abb5d4af3693fc4d38a32e93faa0b5`  
**Queue read.** `origin/coord/coordinator` `d1d3bcdf13ae6aed2543e47e35c057a1d64f588b`; `origin/main` `9e44891ca0d98675095dc4ad465e47160c8616fe`.

## Result (five lines)

- Recovered the broken-checkout wrapper work into a valid task branch and completed review fixes 1–4: real T0-v1/T1-v2 release parsing, single-read operator rules with fetch-before-published-check, all three accepted receipt pins plus both prediction pins before staging, and synthetic negative/crash coverage.
- Focused gate/C1 guards: **44 passed**. Production release-parser refusal matrix: **29 passed, 31 deselected**. Values-free `_release_record()` probe on published main: **PASS**.
- Matched full `r1/tests` in valid checkouts: base **94 failed / 5,605 passed / 179 skipped / 28 errors** → tip **94 failed / 5,625 passed / 179 skipped / 28 errors**; the **122 FAILED/ERROR IDs are identical**, zero new and zero missing.
- Fresh-agent review: **FINAL VERDICT: ACCEPTED**; no blocking findings. All 11 supersession-pinned files are unchanged.
- No host job, lease, model run, sealed/test/evaluation read, gate statistic or C1 rate was produced. This delivery grants no execution authority; C1 remains separately blocked.

## Deliverables and hashes

| Item | SHA-256 / commit |
|---|---|
| Base | `cc27302671d83bd8e6fde7ea0e3687c641b026cf` |
| Final deliverable tip | `80a31224eac803a97f918b3f929c6e0e6f115d97` |
| Review tip | `2fe6f034e1abb5d4af3693fc4d38a32e93faa0b5` |
| `r1/c3/d3_gate_output.py` | `2973deb819d48171d31d6702e9eb90687c128587ea617b0932410119309c1eb9` |
| `r1/tests/test_d3_gate_output.py` | `2847460596f2fb4f36f67d6abefc79321ad362fd15d49dc6e2bcf711ff63e5e9` |
| Failure/error ID list | `977cf014e1c7f33bd1e022f704437326c55fb5f222e385aae1c8f99ae742282f` |
| Base full-suite log | `1bf5b87cec17a0275e56425f4caa7e391c65bd68d94372c37aa79c5ddc22a5fc` |
| Tip full-suite log | `ac8ed6dbb4244efd5b73b0c2389caf0e57824af27629092b2bf97b565344c7e7` |
| Independent review record | `8371a97539f5865a0af9ac7c069b41f0e7eb12f3fadd2f67df9e4f39670daf75` |

Evidence is under `docs/r1/reports/gate_c1_read_prep_20261212/` on the deliverable branch; its `SHA256SUMS` covers all 37 tracked evidence files. The 27 migration-only failure IDs are individually disposed as broken-Git-pointer artefacts.

## Review trail

Fresh reviewer `gate-wrapper-reviewer` independently ran the 44-test guard lane, the 29-test release-parser matrix and the values-free real-row probe, verified all evidence hashes and the unchanged supersession pins, and accepted candidate `80a31224e`.

## What happens next

1. Coordinator performs its tier-E/diff review and merges the deliverable and review branches when accepted.
2. Before staging, publish the three committed test-receipt copies named by the plan and verify the proof-check/spot-check conditions.
3. Issue the separate gate execution card. Compute then stages once, captures `primary`, `dup_secondary`, `wdbc_sensitivity` in order under the one-operator/shared-attempt rules, and publishes only the authorized hash-checked artifacts.
4. C1 stays blocked pending `local/20261213-03` and the author's rebind decision; it does not block the gate.

**Decided alone:** preserved the existing recovery checkout and evidence, regenerated the matched-suite summary, retained ignored logs explicitly, and kept the fix scoped to the unpinned wrapper/tests plus values-free documentation.
