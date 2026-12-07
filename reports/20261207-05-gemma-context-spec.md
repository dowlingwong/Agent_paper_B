# Local 20261207-02 — Gemma paired context-interface desk package

for: coordinator

**Task ID** `local/20261207-02`. **Base** `c163f9c2dc707b6f031f57713f1be46113ac0328`.
**Delivery** `local-20261207-02-gemma-context-spec` @ `f1dcebd8f4e6af316c1afafa92e18ae64029bf9f`.
Executable/spec reviewed at `764960cba0c36ebdcc11b6036ff7563cbf22e357`.

- **Desk unit complete.** Separate pinned validation-only originals and corrected interfaces for
  the same Gemma 4 31B-it Q4_K_M model, eight fresh paired starts, ten fresh joint validation audits
  per start, 20 charged worker runs and 80 requests. The readout reports the corrected-minus-original
  final audited accuracy at each complete pair and retains missing pairs and reasons.
- **Replay.** All 114 historical kept code-state hashes verified (75 Gemma, 39 Qwen). Gemma 187/204 and
  Qwen 0/23 refused diffs became textually applicable. Reproduced 729 fresh namespace assignments,
  including derived request seeds, with no collision against the pinned registers or Exp 3.
- **Tier E review.** **ACCEPTED** at `764960cba`, with a docs-only cost recheck **ACCEPTED** at `3f19ecfe`. Focused runner and patch suite 10 passed. Synthetic tests
  verify the refusal edge cases and retained original proposal and correction digest on integrity
  and isolation STOPs. The pinned harness campaign and recount suite passed 82 tests.
- **Full suite.** Serial `r1/tests` with Python 3.12.8, pytest 9.2.0, torch 2.15.0, no LightGBM,
  harness `897d83c8efa364ec2fdd37288241cc42e01d7274`, separate fresh `TMPDIR` roots and
  `-q -p no:cacheprovider -rfE --continue-on-collection-errors`. Base 5,202 passed,
  tip 5,205 passed. Both had 159 failures, six errors, 151 skips and 71 passing subtests.
  All 165 failure/error IDs match. Sorted ID list SHA-256
  `5e2da229a77a0bf5ef00dfd8d15fcccc1cdded57b64f59d76e607daba8e5fad4`.
- **Next.** Coordinator verifies the desk package and cards Compute for the exact development
  launch. Compute checks the journal for `gemma-context-cifar10-20261207`, obtains fresh Ada admission
  and endpoint/isolated worker smokes for both checkouts, and preserves Paper B mainline priority.
  The protocol lists the exact run/readout commands, required receipts and caps. Local submitted
  zero remote jobs.

| Binding | SHA-256 |
| --- | --- |
| `SPEC_ORIGINAL.json` | `b354fd3419eaf28ee8b6a6243e1f54c7c261583c360f09f43daeb1b5e1eeebcd` |
| `SPEC_CORRECTED.json` | `5c7b057960fee6c0d809d2686a338e23012814400892df3795946a44aef1783e` |
| Shared validation patch | `a3bbecfe63f1b12055a832c2decad3928caadaf07dacdd1397054193c096f322` |
| Context-only patch | `86c9fb508295eee2a4eeea59c7ef7a59ab3b87b94299dd5cdd49f7d757d2f239` |
| Patched campaign module | `56da1dc2b3cfc0769b6eb2ee5bc3c2f81c8a8d944b3fd46b7157387155cfea17` |
| Protocol | `50ce996f05ac9e14fb90d6419cd2609b2f4287fb8b21d248b3dff9a186ffc1a3` |
| Independent review | `df853b7ef44623173b0013aa97fd34306c5ad4a85d53eea794f7b9226cdf56a5` |

**Decided alone.** Fixed fresh seed blocks and alternated interface order by seed parity. Reused
one Gemma proposer card, one common exclusive worker layout and the published runtime pins in
both specs. The prior Gemma timings project about 10.53 held GPU-h before setup; the original
60 s/request sizing gives about 47.5 combined held GPU-h before overhead and retries. Compute updates this
from the fresh preflight. Preserved the signed evidence harness, gate and pre-declarations.
