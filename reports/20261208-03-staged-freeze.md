# Local 20261208-03 — staged arms-freeze draft and production dependency

for: coordinator

- **Task and base.** `local/20261208-03`, author disposition at dispatch
  `c45f3ba6b0f2847e383d02e873a38ebe4889c93c`. Published base
  `483a6f42594af3d638118c2db1be226c933b2cd0`. [Card][card] · [PLAN][plan]
- **Delivered.** `local-20261208-03-staged-freeze` at
  `925b24c66a8c90ad7acd3dceb104b343899e0ff2`, carrying the pre-assembly and
  review-chain branch at `c62fdb8f`. The two drafts agree on the 23-entry
  A3 and full A5-family roster and the signed A5 caller and staging paths.
  `ARMS-SECONDARY` cites R1-A4-STAGED-FREEZE. The draft author confirmation
  carries the signed A5 note hash. [Delivery][delivery]
- **Checks.** Shell syntax, `git diff --check`, 40/40 static and 5/5 D.3b
  manifest entries passed. The published checker accepted the 23-arm
  structure, published ancestry and two constants files with in-memory
  synthetic digests for pending fields. The real draft failed closed at its
  missing production prediction digest. Reintroducing an A4 declaration
  without an entry was refused. The strict artifact, amendment and release
  checks remain pending on the data host.
- **Tests and review.** Focused `test_c3_arms_freeze.py` matched on base
  and tip: 50 passed, 3 failed, 3 errors each. Five IDs need LightGBM,
  which the prescribed Mac baseline omits. The remaining failure omits the
  required `--twin-weight` in the existing CLI test. The six sorted
  failure/error IDs match at SHA-256
  `fecde3ca99ecbf5bdf468b3ed37496d4737b799248e543f9275dffb862dbf7a1`.
  The delivery changes proposal JSON and prose. The checker, wrapper and
  executable test trees are byte-identical to their respective bases.
  The earlier executable pre-assembly comparison recorded 5,302 passed,
  153 failed, 6 errors and 152 skipped on each side, with 159 matching
  failure/error IDs. **Exact-tip independent verdict pending.** Route
  `925b24c66` through the card's independent-review path. The earlier
  A§13 hash fill was accepted with minors at review `622a081d`.
  [Earlier suite and review routing][previous]
- **STOP before rendering.** Wait for the 13 production prediction and
  completion-receipt pairs, the two Qwen bin-logit digests and the four dev
  prompt comparisons. A§13 still has `frozen: false`. The coordinator
  publishes `frozen: true` with actual `frozen_utc` when the record is
  ready to pin it, preserving `signed_utc: 2026-11-23T23:36:56Z`. Then
  rehash the committed amendment, refresh both digest fields in
  `freeze_inputs.draft.json` and its manifest, and regenerate
  `postfreeze-fields`. Bind the sealed receipts, render, obtain the strict
  host receipt and independent acceptance, and send the exact freeze line
  to the author.

## SHA-256

| Binding | SHA-256 |
| --- | --- |
| Staged record draft | `3b80b165875586ee962bcdd96fb4cc774d90e344db9c9ac799ab7e57035b8606` |
| Assembly README | `da1dbb7e8bcf7bda339482762d1cfdae0958ecb701d56b79da3ab0d7f500cd30` |
| Host wrapper | `ca9c53e554c1925d0ae8dc39cf6fddaf322dc3364c73a3d6491e5b89d36ed4a8` |
| Static artifact manifest | `95cb083a005dc44671d33aca50f5f4a89da0d63d3666ada33bbc76d630b6d116` |
| D.3b freeze-input draft | `3e815a878aec8d9f957459d97f91add9760289dcad6a6418f6b2d49184cb6432` |
| D.3b draft package manifest | `74db067cfedab95b7c04ddbb4f18e05ee5de706f3f6558e036b4d8ca4a37a3e1` |
| Current A§13 amendment, pending freeze | `db62eb18b9aac503fcc8025283c4b8678136f990395190bd4144da6ff58a56df` |
| Signed A5 predict-only note | `52e6362ba674b5ccf101bf48544044dd315682b2c5482d2b245426c3de49d2fc` |
| Signed prediction inputs | `1447c8793cdbbfe8055330a2b03d3b3ed010fe4e4abbbaf382d7bff461cbe50f` |
| Development replay measurement manifest | `b780654f529d48491fae8777585b140cfba05464d24d777a2e230afa926023f7` |
| Arms checker | `2676cff80a52f727d9a30576124956010d22836e08663ef76cadeb1b12c18ecd` |
| Constants fitter | `ec0c8aa5b180ef6d878361ac1f9caad0560674c67fdf3c7429b048ee6251f7ef` |

## Round close

After the delivery push, the refreshed queue held at `c45f3ba6` with no
further runnable Local card. The A4 amendment follows the freeze record
per the dispatch. The last published Compute host snapshot and the local
supervisor's recovery journal predate the new dispatch. Use them as the
last observations and let Compute reconcile on host before launching.

| Lane | State and next check |
| --- | --- |
| Local | Idle after delivery. Continue once the 13 receipts exist and A§13 is published. Coordinator owns review routing. |
| Compute | `compute/20261208-01` owns the dispatched production run `trackp-p4-p2-a5-predict-20261208-a` and the overlay receipt `r1_d3b_campaign_environment/v1`. Supervisor recovery at 10:35:11 UTC listed 261 events and no production entry for that run ID. Last recorded A5 dev run `d3b-a5-four-arm-20261208a` (pane PID `192764`) finished at 06:06:26 UTC. No post-dispatch job ID or production receipt was available at close. [Compute][compute] |
| D.3b | `d3b-prod-20261208-a` waits on the installed-overlay receipt, reviewed freeze and strict host receipt, then the official same-job smoke and separate campaign authorization. The smoke must verify GPU isolation and positive per-call token counts. |
| Host snapshot | Compute report 98 records zero active Paper B jobs at 10:08–10:09 UTC. Ada, TASL-2, TASL-7 and deepthought CPUs were idle for the project then. The later dispatch reports foreign occupancy on Ada 4–7, so compute places the run only on verified free cards. HTCondor `760193.0` (Paper A) was held, `760318.0` had finished, and the NEMO2 H200 slots were claimed. [Compute][compute] · [Dispatch][queue] |
| Other lanes | Writer last reported idle. Gemma `gemma-context-retry2-20261208c` preserves three pairs pending the post-D.3b disposition. A4's separate amendment and authorization follow the staged freeze. Houseprice CPU-set `local/20261126-01` was accepted and merged at `47df6f55`; Compute's `tasl2-cpuset-mlgym_houseprice-20261128` passed three attempts and the outcome was merged at `065f25c5`. [Writer][writer] |

After the record is rendered and its inputs are staged, the strict host
command, from the clean published checkout, is:

```bash
ARMS_PYTHON=/work/dwong/arms_t0_20261123/venv/bin/python \
    bash "$PACKAGE/check.sh" "$RECORD" "$ARTIFACT_ROOT" \
    /work/dwong/s2_release_20261123/release_sweep1_traindev \
    /work/dwong/s2_release_20261122/release_sweep2_traindev_v2 \
    /ceph/dwong/paperb_t1_release_20261206/release
```

`PACKAGE` is the absolute staged assembly-package path, `RECORD` the
rendered repository-relative Markdown path and `ARTIFACT_ROOT` the common
private root. Record the command, exit status, output SHA-256 and exact
record SHA-256 for review.

**Decided alone.** Reused isolated writable Git metadata after the
assigned worktree's shared Git directory refused writes. Carried the
previous task tip into a separate task branch and synchronized the two
drafts before the production seals arrive. Used a targeted base/tip suite
for the proposal-only update. No job was submitted. No sealed data was
opened.

[card]: https://github.com/dowlingwong/Agent_paper_B/blob/c45f3ba6b0f2847e383d02e873a38ebe4889c93c/tasks/local/20261208-03-arms-frozen-assembly.md
[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/c45f3ba6b0f2847e383d02e873a38ebe4889c93c/STATE.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/483a6f42594af3d638118c2db1be226c933b2cd0/docs/r1/PLAN.md#8-december-2026-a--a5-predict-only-d3b-campaign-environment-and-a4-staged-freeze-author
[delivery]: https://github.com/dowlingwong/Agent_paper_B/commit/925b24c66a8c90ad7acd3dceb104b343899e0ff2
[previous]: https://github.com/dowlingwong/Agent_paper_B/blob/52dd395fccece0068b326d3d49e00d15599c7e22/reports/20261208-03-arms-freeze-review-chain.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/82807babad079983c6c738640e65d399938e128d/reports/20261208-98-round.md
[writer]: https://github.com/dowlingwong/Agent_paper_B/commit/3ddf6bfdfd4f3bac055986c5b4dcc9e8be3e7a53
