# Step5 blinded development test — offline preparation record

**Status:** offline preparation complete; **paid execution is waiting for author parameters**. This is not a development result and does not answer the RPS or net-utility questions yet.
**Task branch:** `exp/step5-dev-blind-20261209`.
**Base commit:** `04de87637c377080a5b77553ebc835851aae2a04`.
**Implementation commit:** `150bf476045168cd386457e44e68bf0aa49c10b1`.
**Data host:** `deepthought`; CPU-only input audit and estimate.
**Paid API requests sent:** 0. **Target/label files read:** 0. **Test/evaluation rows read:** 0.

## Result in five lines

- The original 757/181 roster, 21 dev starts, seven tasks, dev input bytes, original Qwen4-valid 124-ID set and Qwen4/Kev-4B prediction bytes all match the frozen Exp 1 records.
- A resumable, budget-capped Step5 producer and a freeze-gated paired RPS/decision scorer are implemented and independently reviewed with no remaining blocking finding.
- The prediction protocol, failure policy, public-summary allowlist and reproduction commands are fixed in [the protocol](../../proposals/STEP5_DEV_BLIND_PROTOCOL_20261209.md).
- `STEP_API_KEY` was absent from both checked processes; endpoint/region, exact model ID and total budget are still missing, so no smoke or dev request was sent.
- The provisional public-list-price worst case is **USD 1.9090**, or **USD 2.30** with 20% headroom; the author must confirm the actual model, region, rates and cap.

## Source experiment and commit record

The current task branch starts at `04de87637c377080a5b77553ebc835851aae2a04`. The original protocol names base `1171f19f69f00b35d453e65c98d894f81dd9f47e`; the Exp 1 run record names base `03f9b24792d5ef7d2b42c35e9f53f2cab61cc4b4`. The relevant documentation history ends at `81ffa59a98c00130b3d13aa5e137e0525f28d78f` for the Exp 1 run record and `58232af115655d9853a0c650184559466ee2f11e` for the Kev-4B decision-value result.

Read records:

- `canon/COMPUTE.md`;
- `docs/r1/proposals/QWEN4_KEV_EXP1_PROTOCOL_20261206.md`;
- `docs/r1/reports/qwen4_kev_exp1_20261206/REPORT.md`;
- `docs/r1/reports/qwen4_kev_scoring_20261206/REPORT.md`;
- `docs/r1/reports/kev_decision_value_20261207/REPORT.md`.

The original `/work/dwong/qwen4_20261206/roster-20261206` path is gone. The surviving `/ceph/dwong/qwen4_20261206/roster-decision-20261207` copy has the exact frozen manifest and input bytes, so it is the scoring-side roster used here. No target was rebuilt or modified.

## Frozen input audit

The final data-host audit receipt is `/ceph/dwong/qwen4_20261206/step5-offline-audit-20261209-final2.json`, SHA-256 `5960707f846deb543fe46edaa9e90b938a1d86a86dc5db7086ce3ec67e5d3668`.

| Item | Value |
|---|---|
| Manifest | `dd10715af6c5b79fd81c16ed65a5be7654a89e0669a6c05d2b794db08573eb9b` |
| Train inputs | `df983c813a81bf149327c15a42fde40607374c3a737d01b519ee842e84adb35f` |
| Dev inputs | `6e9f43553195db6a3501eec07e3081779c908d06bad67a271bf8b5e902664580` |
| Dev IDs | `105473b7b3fa13b5d8dd6896ed2bc8fa27facc93c535253e90b9b3ab5d351720` |
| Qwen4-valid 124 IDs | `993b17e59bf986211b0baddf8bd5893296c770940ca1befea849f6d708fe6ea1` |
| Serialized dev messages | `f8958d67224e4523ec232cb43e941e35484a03cb079579c3bda9398dacb21515` |
| Qwen4 dev predictions | `a6b40e7f647805b74d8384cf3b6a98d7de066584b557cc75edfd5152919a7e71` |
| Kev-4B dev predictions | `429bdea08c2bfc3806b980e27a106f319001105928ebe94cd4078fc3df0a8ded` |
| Producer code | `c0086b31da73d83dd1cc424ad636b45600ae1c2263ed41d91c78163a7cd4895e` |

The audit verifies 757 train rows, 181 dev rows, 21 dev search starts and seven tasks. Each task has three starts. Dev task counts are 19/16/29/29/23/27/38. All 21 dev starts also occur in Kev Phase 1 selection data; the exact proposal-key filter left no retained dev configuration-pair overlap. The target files are present, but their hashes were deliberately **not** checked and their bytes were **not** opened before prediction freeze.

## Implementation and offline verification

New files:

- `r1/c3/train/step5_dev_blind.py` — input audit, cost estimate, synthetic smoke, resumable dev inference, freeze and paired scorer;
- `r1/tests/test_step5_dev_blind.py` — 32 offline tests;
- `docs/r1/proposals/STEP5_DEV_BLIND_PROTOCOL_20261209.md` — frozen protocol and commands.

The focused suite is **58 passed**: 32 Step5 tests plus the 26 existing Qwen4/Kev inference, pilot-scorer and decision-value tests. The Step5 tests cover the original prompt projection, bare-array validation, truncation, cache-aware cost, HTTP retry classification, budget reservation, exact agreement with the frozen Kev accounting formula, exact RPS/bootstrap agreement with `qwen4_pilot.score`, missing-pair denominators, zero coverage, public-summary privacy, ID-based resume, non-retryable failures, crash recovery, model-ID enforcement, freeze bindings and pre-label prediction preflight.

The independent read-only reviewer first found blocking resume/freeze/privacy issues; those were fixed and the final review reported **no remaining blocking issue**. The reviewer's earlier start-ID concern was withdrawn after re-reading `_estimate`: `by_task.search_starts` is an integer count, not a list.

The full repository suite was also attempted. The first run stopped at collection because this Mac lacks PyTorch. With the two torch-only modules excluded and the real harness checkout supplied, the preparation branch produced 206 failures, 4,937 passes, 184 skips and 25 errors; the clean base produced 207 failures, 4,917 passes, 175 skips and 25 errors. The failure/error ID comparison found **zero branch-only IDs** and one unrelated base-only ID. This full-suite comparison ran during preparation before the last transport-accounting-only change; the final focused suite above is the authoritative 58-pass check for the delivered code. The repository-wide suite is not claimed clean.

## Cost estimate

The final estimate receipt is `/ceph/dwong/qwen4_20261206/step5-cost-estimate-20261209-final2.json`, SHA-256 `964fa9f5f7571135c3dd6aa2e74b2666259d9d1328cbde1d250296851b749414`.

The provisional config uses the public StepFun `step-5` model and international endpoint solely to price a worst case: USD 1.00/million cache-miss input tokens, USD 0.10/million cache-hit input tokens and USD 2.70/million output tokens. Output pricing includes reasoning. Sources: [Step 5 model](https://platform.stepfun.ai/docs/en/guides/models/step-5), [Chat Completions](https://platform.stepfun.ai/docs/en/api-reference/chat/chat-completion-create), [pricing](https://platform.stepfun.ai/docs/en/guides/pricing/details).

| Worst-case item | Value |
|---|---:|
| Dev rows | 181 |
| Transport attempts per row | 2 |
| Smoke attempts | 2 |
| Total requests | 364 |
| Prompt-token reservation | 902,576 |
| Completion-token cap | 372,736 |
| Cache-miss cost | USD 1.9089632 |
| Recommended cap with 20% headroom | USD 2.30 |

This treats every input token as a cache miss and reserves the full 1024-token output cap for every attempt. It is not an actual bill. The author must supply the real endpoint, exact model ID, currency, rates and cap before `smoke` or `infer` can run.

## Missing author parameters

1. Exact StepFun execution endpoint and region (HTTPS base URL ending in `/v1`).
2. Exact model ID available to the author's account in that region.
3. Total cost cap with currency, covering smoke, dev requests and retries.
4. `STEP_API_KEY` injected into the chosen execution-process environment. The Mac and `deepthought` processes checked here did not have it.

Until these are supplied, the two research questions remain unanswered: there is no Step5 dev RPS estimate and no Step5 action-change net-utility estimate.

## Reproduction and next step

The exact commands are in [the protocol](../../proposals/STEP5_DEV_BLIND_PROTOCOL_20261209.md#7-reproduction-commands). After the author fills the parameters and the key is present, the order is: offline `audit`/`estimate` → paid synthetic `smoke` → dev-only `infer` → label-free `freeze` → independent acceptance of the `FREEZE.json` digest → data-host `score` → English development report and Chinese conclusion. No prompt or prediction protocol will be changed after dev scores are visible.

## Decided alone

Created the independent branch from the current checkout without touching the author's pre-existing modified or untracked files; reused the surviving byte-identical roster copy; kept all row-level artifacts on the data host; used the public StepFun list price only for a provisional offline estimate; and stopped before any paid request because the required author parameters and process key were absent.
