# Independent tier E review — Gemma CIFAR-10 context-line pilot

Task `local/20261207-02`. Candidate `7b00c80f65b6e1d6a3bd2d6f3f0fd3002414ddbd`, base
`c163f9c2dc707b6f031f57713f1be46113ac0328`. Fresh reviewer, isolated scratch. No host work,
model execution, sealed partition, private payload or test-label access. Existing harness tests
run on synthetic fixtures. Published Exp 3 development ledgers were read for source-only replay.

## Checks

- Rebuilt both checkouts from `cbf7a0030d73fbc73e2735a6b0e33f25ddf04a98` with `patch -p1`
  and applied the context patch with `git apply` on corrected only. The corrected campaign hash
  is `2e6e650991260d3622337bcaf4a30f318d1f497e013e1502835348b9a0e71447`.
  The private helper `diff_support.py` is identical between arms and matches the pin
  `4e07609b0e0f8f2d8b08c6bbb95161d14001c40199d25bdecdec9844003992a0`.
- Replayed sixteen historical ledgers. Baseline code-state hashes agree. All 114 kept states
  agree (75 Gemma, 39 Qwen). 187/204 Gemma refusals become textually applicable and 0/23 Qwen
  refusals change. m3 closes. Replay executes no proposed code.
- Checked paired spec loading and CLI forwarding. Both arms share the frozen Gemma model,
  decoding, training-only binding, audit schedule and 20/80 limits. Paired namespace check
  reports 729 assignments (8 starts, 80 audit seeds, 640 request seeds, one bootstrap seed)
  with no clash against the bound registries and historical pilot. The live protocol requires a
  fresh host admission, the same exclusive worker and serving layout, and fresh attempts.
- Pinned source unit and prior CIFAR pilot tests, 10 passed. Harness campaign and recount tests,
  82 passed. The pinned-function probes cover the one admissible change, already valid diff,
  duplicate source line, changed lines, a second mismatch, multi-file diff, multiple candidates
  and non-UTF-8 source. n5–n6 close.
- The synthetic paired readout verifies that final validation accuracy drives the contrast,
  suppressed starts remain visible, and wrong attempt namespace and duplicate dispositions
  refuse. The earlier Qwen4/Gemma pilot retains its gain-difference estimand.

## Round 1 finding — correction provenance was dropped on recorded STOPs

The candidate adds the original diff and corrected-text SHA-256 to the mutable campaign entry
before invoking the worker. The `IntegrityError` and record-gate STOP paths append new reduced
rows instead of that entry, so both drop the original diff, flag and SHA-256. A corrected proposal
is then absent from the stopped attempt's corrected total. A no-execution fake runner confirmed
ordinary `discarded` preserves the digest, and both `stop_integrity` and `stop_unisolated` omit it
after the corrected bytes have been forwarded. Preserve this provenance on those STOP rows with
no change to STOP decisions, rerun rules or usable evidence, test both paths, then refresh the
patch, corrected harness and corrected spec hashes.

ROUND 1 VERDICT: NOT ACCEPTED @ `7b00c80f65b6e1d6a3bd2d6f3f0fd3002414ddbd`.

## Round 2 — repaired STOP provenance and exact re-pinning

Reviewed exact commit `764960cba0c36ebdcc11b6036ff7563cbf22e357` from a new Git archive.
The two exceptional ledger rows now retain the campaign entry containing the original proposer
text, correction flag, and SHA-256 of the bytes passed to the worker. The STOP decisions,
exception propagation and outcome eligibility retain their prior behavior. The attempt-level
correction total includes the corrected STOP row. The synthetic committed probe exercises both
recorded STOPs, and an independent fake runner separately passes ordinary `discarded`,
`stop_integrity` and `stop_unisolated`. Only the corrected interface receives the patch.

Rebuilt both pinned harnesses from scratch and matched every patched file and both baseline
scripts. Exact bindings on this round:

| Artifact | SHA-256 |
| --- | --- |
| Original spec | `b354fd3419eaf28ee8b6a6243e1f54c7c261583c360f09f43daeb1b5e1eeebcd` |
| Corrected spec | `5c7b057960fee6c0d809d2686a338e23012814400892df3795946a44aef1783e` |
| Corrected context patch | `86c9fb508295eee2a4eeea59c7ef7a59ab3b87b94299dd5cdd49f7d757d2f239` |
| Corrected campaign implementation | `56da1dc2b3cfc0769b6eb2ee5bc3c2f81c8a8d944b3fd46b7157387155cfea17` |

Focused local tests **10 passed**. Harness campaign and recount tests **82 passed**. Namespace
check **729 assignments**, and exact replay **114/114 kept states**, with Gemma **187/204** and
Qwen **0/23** refusals made applicable. `git diff --check` passes. The later full-suite comparison
is a separate delivery check. Future host admission and result review are separate from this
code and protocol review.

FINAL VERDICT: ACCEPTED @ `764960cba0c36ebdcc11b6036ff7563cbf22e357`.
# Independent addendum — Gemma CIFAR-10 planning cost

Task `local/20261207-02`. Spot-checked `3f19ecfe46f04e361405615c19f716dbad2af8db`
against independently accepted executable and spec commit `764960cba0c36ebdcc11b6036ff7563cbf22e357`.
The diff consists of the previously issued review and the final cost paragraph in `PROTOCOL.md`.
The specs, hashes, harness patch, code and tests have no diff. `git diff --check` passes.

At the bound planning inputs, 1,280 × 60 s = 21.3333 hours of sequential proposer requests and
656 × 13.347 s = 2.4321 hours of worker execution. Under the stated assumption that both cards
stay leased for both phases, held time is 23.7655 GPU-h per card and 47.5309 GPU-h combined
before startup and overhead, which rounds to 23.8 and 47.5. The paragraph keeps this conditional
on the planning assumptions. No model or session job was started for this check.

FINAL VERDICT: ACCEPTED @ `3f19ecfe46f04e361405615c19f716dbad2af8db`.
