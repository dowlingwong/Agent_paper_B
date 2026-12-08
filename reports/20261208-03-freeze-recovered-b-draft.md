# local/20261208-03 — run B digest draft delivered, freeze render pending

for: coordinator

- **Base and delivery.** Published main `04de87637c377080a5b77553ebc835851aae2a04`; coordinator `ce69b943e59760d2cc1aeec47b8c9631bac45595`. Branch `local-20261208-03-freeze-recovered-b-draft` at `d11dbd7df9d16fa73d86281c714469f8819a1c2a` advances the prior draft `031ca40b5c22bb59943611f9290495f50634fcca`. [Card][card] [Delivery][delivery] [Prior draft report](20261208-03-freeze-reissue-b-binding.md)
- **Result.** Both drafts carry all 13 run B prediction digests. The freeze draft also carries all 13 receipt digests, both Qwen bin-logit digests, four production/measurement prompt comparisons, and the exact recovery manifest pin. The four prompt digests agree with the signed measurement, 371 replayed rows per arm at maximum probability error 0.0. All run B outputs were recorded under `attempt-01`. [Compute record][compute] [Recovery manifest][manifest]
- **Checks.** All four recovery capture hashes and 40 static hashes recomputed. The manifest records 169/169 recovery checks, and the 28 forecast, receipt and logit digests agree with Compute's private checksum listing. The 13 counts and selected model families agree with the signed roster and matching A3 populations. An exact JSON comparison found only the 33 expected record fields and 13 expected D.3b fields changed. Five package checksum checks, `bash -n` and `git diff --check` passed. The published code and tests are byte-identical to this branch, so this metadata update used the checks above. The earlier full-suite comparison is in the [review-chain report](20261208-03-arms-freeze-review-chain.md).
- **Review verdict.** Independent acceptance is pending for Compute's recovery at `9a56fd6a9afcf53ca7c3493d21044c026fcd1cca` and for this draft. The 169 recovery checks were performed by Compute. The desk checks reconcile the committed digest metadata. Please route the recovery and draft for independent review, then route the rendered record with its strict host receipt. [Compute review request][compute] [Assembly instructions][assembly]
- **STOP before render.** A§13 remains `frozen: false` on published main. After recovery acceptance, the coordinator publishes `frozen: true` and the actual `frozen_utc`, preserving `signed_utc: 2026-11-23T23:36:56Z`. Then rehash the committed amendment, refresh both amendment digest fields in the D.3b package and its manifest, and regenerate `postfreeze-fields`. Compute stages and rehashes the exact private receipts, predictions and logits and supplies the strict receipt. The coordinator obtains independent acceptance and sends the exact freeze confirmation to the author. [PLAN][plan] [Host invocation and confirmation draft][assembly]

| Binding | SHA-256 |
| --- | --- |
| Signed A5 reissue B authorization | `2a7de336725d5eece4f8c0438b1e8ad27278d7196496fe2717a605635760d659` |
| Signed prediction inputs | `1447c8793cdbbfe8055330a2b03d3b3ed010fe4e4abbbaf382d7bff461cbe50f` |
| Development measurement manifest | `b780654f529d48491fae8777585b140cfba05464d24d777a2e230afa926023f7` |
| Recovered production manifest | `01943d4a21eb9cd82ef63c5421447b5b5736e51f02fdace7fbfc1e71c9d605a4` |
| Current A§13 amendment pending freeze | `db62eb18b9aac503fcc8025283c4b8678136f990395190bd4144da6ff58a56df` |
| Staged record draft | `e7c91aeac4edda6f5cf8cccc57f4c90b7fd8cc6cbc0647954efecb5ed5317bea` |
| Staged static manifest | `95cb083a005dc44671d33aca50f5f4a89da0d63d3666ada33bbc76d630b6d116` |
| Host checker wrapper | `ca9c53e554c1925d0ae8dc39cf6fddaf322dc3364c73a3d6491e5b89d36ed4a8` |
| D.3b freeze-input draft | `9a0ffeb208a28562da3211396cce853cd342145826f488bf8db78e2a8ff37583` |
| D.3b package manifest | `b2ae4101c71a160b7ee70dba76519b83b8718000be6f40adfabad7836c8ed436` |
| Installed D.3b environment receipt | `7aa7918a1eca0e1f5c022213ce72f3aef99c8f69cc81404d934d45575d0ce533` |

## Round close

The fetch after the delivery found the same main and coordinator tips. No other Local card is ready. The last Writer report is idle pending review of the T1 manuscript delivery. [Queue][queue] [Writer][writer]

| Lane | State and next check |
| --- | --- |
| A5 run B | All 13 arms complete. Ada run `trackp-p4-p2-a5-predict-20261208-b`, tmux `a5-predict-20261208b`, pane `%25`, PID `2329044`. Compute recorded the finalizer retired and the CPU-only recovery `a5-predict-b-seal-20261208T1358Z-a2`, pane `%27`, PID `2525884`, ending with PASS. The archived driver status still says `RUNNING`. Check the recovered seal and its review. No retry is needed. [Compute][compute] |
| Compute and pool | Compute report 104 records no active Paper B jobs after recovery. Ada cards 0–7, TASL-2, TASL-7 and deepthought CPUs were idle for the project. Paper A HTCondor `760193.0` was in Error on deepthought. Compute reported no startable batch GPU. The next round should check the latest Compute snapshot. [Compute][compute] |
| D.3b and gate | Proposed `d3b-prod-20261208-a` awaits the accepted, strict-checked and author-confirmed staged freeze, then the official same-job smoke and separate campaign authorization. The environment receipt is accepted. A4 drafting follows the staged freeze. The gate awaits the test release and proof checks under the signed staged-freeze rule. |
| Other pending lanes | Gemma `gemma-context-retry2-20261208c`, checkpoint `corrected/33210104`, preserves three completed pairs pending the post-D.3b decision. G.5 monitor and repeat list await signed disposition and routing. Additional audit hosts need admission, CPU attestation, a signed addendum and re-review. |
| Houseprice CPU-set | `local/20261126-01` was accepted and merged at `47df6f55`. The Compute handoff produced the accepted three-attempt PASS under `tasl2-cpuset-mlgym_houseprice-20261128`, merged at `065f25c5`. [Original handoff](20261126-01-cpuset-fix.md) |

**Decided alone.** Used isolated Git metadata inside the assigned worktree because writes to the shared Git directory were denied. Preserved the parked edits. Staged the recovered digests in draft files while review and publication proceed. Opened the committed digest metadata only and submitted no job.

[card]: https://github.com/dowlingwong/Agent_paper_B/blob/ce69b943e59760d2cc1aeec47b8c9631bac45595/tasks/local/20261208-03-arms-frozen-assembly.md
[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/ce69b943e59760d2cc1aeec47b8c9631bac45595/STATE.md
[delivery]: https://github.com/dowlingwong/Agent_paper_B/commit/d11dbd7df9d16fa73d86281c714469f8819a1c2a
[assembly]: https://github.com/dowlingwong/Agent_paper_B/blob/d11dbd7df9d16fa73d86281c714469f8819a1c2a/docs/r1/proposals/arms_frozen_assembly_20261208/README.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/50ee5ee924e2b12f794928d7e251c431a8d976b3/reports/20261208-104-a5-b-result.md
[manifest]: https://github.com/dowlingwong/Agent_paper_B/blob/9a56fd6a9afcf53ca7c3493d21044c026fcd1cca/docs/r1/reports/a5_predict_only_b_result_20261208/captures/run-manifest.json
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/04de87637c377080a5b77553ebc835851aae2a04/docs/r1/PLAN.md#8-december-2026-a--a5-predict-only-d3b-campaign-environment-and-a4-staged-freeze-author
[writer]: https://github.com/dowlingwong/Agent_paper_B/blob/af62ed6df0ec04206a11f9908ef847a3872794e0/reports/20261208-writer-round-run-b-live-f3b0fc66.md
