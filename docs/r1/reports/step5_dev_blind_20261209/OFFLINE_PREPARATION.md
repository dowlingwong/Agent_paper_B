# Step5 blinded development test — offline preparation record

**Status:** offline preparation complete and author parameters recorded; **paid execution is waiting for `STEP_API_KEY` in the `deepthought` process environment**. The recheck-5 fixes (option (ii)) are delivered on `compute-20261209-01-step5-r6` and await the final independent recheck. This is not a development result and does not answer the RPS or net-utility questions yet.
**Task branch:** `exp/step5-dev-blind-20261209`.
**Base commit:** `04de87637c377080a5b77553ebc835851aae2a04`.
**Implementation commit at preparation:** `150bf476045168cd386457e44e68bf0aa49c10b1`. **Post-review fix branch:** `compute-20261209-01-step5-r6` (final tip `daa1d1929`; code commit `d6513295c` carries the recheck-5 option (ii) fix and `daa1d1929` restores the p9/p11 regression tests). The earlier `compute-20261209-01-step5-minpub` branch (`92203e0c`) is the option (b) delivery.
**Data host:** `deepthought`; CPU-only input audit and estimate.
**Paid API requests sent:** 0. **Target/label files read:** 0. **Test/evaluation rows read:** 0.

## Result in five lines

- The original 757/181 roster, 21 dev starts, seven tasks, dev input bytes, original Qwen4-valid 124-ID set and Qwen4/Kev-4B prediction bytes all match the frozen Exp 1 records.
- A resumable, budget-capped Step5 producer and a freeze-gated paired RPS/decision scorer are implemented and independently reviewed through recheck 4; recheck 5 found one blocking interval-shape defect and one cross-row-set remainder. This revision reads the real 3 × 2 interval layout, adopts the coordinator's option (ii) minimal decision publication and awaits the final recheck.
- The prediction protocol, failure policy, public-summary allowlist and reproduction commands are fixed in [the protocol](../../proposals/STEP5_DEV_BLIND_PROTOCOL_20261209.md).
- The author selected `deepthought`, `https://api.stepfun.com/v1`, `step-5` and a CNY 30.00 cap; `STEP_API_KEY` is still absent from both checked `deepthought` processes, so no smoke or dev request was sent.
- The China-site public-list-price worst case is **CNY 13.772752**, or **CNY 16.53** with 20% headroom, below the author's cap.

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
- `r1/tests/test_step5_dev_blind.py` — 62 offline tests;
- `docs/r1/proposals/STEP5_DEV_BLIND_PROTOCOL_20261209.md` — frozen protocol and commands.

The true counts at `65e36c559` are **45 Step5 tests / 71 focused**: 45 Step5 tests plus the 26 existing Qwen4/Kev inference, pilot-scorer and decision-value tests. The joint-suppression fix adds three tests (p5b-joint, p5c-joint, orphaned smoke marker); the per-scope fix added four (p9 cross-comparison, per-scope RPS, the publication-guard refusal and a coarse-bin case that option (b) later removed); and the option (b) minimal-publication fix replaces the cell-level cases with the p11 zero-support regression plus support/derived-contrast/guard tests. The delivered r6 tip carries **61 Step5 tests / 87 focused** (61 Step5 plus the same 26 existing Qwen4/Kev tests); the focused suite is **87 passed** at `daa1d1929`. The p14 fix below adds one Step5 test, so the p14 tip carries **62 Step5 tests / 88 focused**. The Step5 tests cover the original prompt projection, bare-array validation, truncation, cache-aware cost, HTTP retry classification, budget reservation, exact agreement with the frozen Kev accounting formula, exact RPS/bootstrap agreement with `qwen4_pilot.score`, missing-pair denominators, zero coverage, public-summary privacy, ID-based resume, non-retryable failures, crash recovery, model-ID enforcement, freeze bindings and pre-label prediction preflight. Three additional tests use a local loopback HTTP server, not StepFun, to exercise the real `urllib` request path, the official `cached_tokens` usage field, HTTP 429/`Retry-After`, and refusal to follow an authenticated redirect. A full synthetic 181-row integration test also runs `infer → freeze → score → public summary` on temporary files and verifies the 181/124 denominators and absence of row IDs from the public JSON. No external request or project label read is made by these tests.

The independent read-only reviewer first found blocking resume/freeze/privacy issues; those were fixed. Recheck 3 (`review-20261209-step5-recheck3-claude` @ `8de2a994`, verdict at `5d7e7c10`) accepted the within-comparison joint rule but found the cross-comparison additive channel p9: `U(step5,mean) = U(step5,kev) + U(kev,mean)`. The next fix applied one suppression flag per scope to decisions and RPS, published only an anonymous coarse bin for a largest-case entry, and added a publication guard that refused a scope mixing published and suppressed comparisons. Recheck 4 (`review-20261209-step5-recheck4-claude` @ `d3dfffbf`, verdict at `669e3ec8`) closed p9 but found **p11**: `agree` rows contribute structural zeros, so a published task cell of at least five rows can have an effective support of one to four rows; its structural guard passed while five single-row label gains were recovered exactly. The coordinator chose **option (b), minimal decision publication**. This revision (`compute-20261209-01-step5-minpub`) publishes decisions only as aggregate counts and one pooled `net_utility` estimate, gated on xor-actual-keep support of at least five rows and derived additive-contrast support of at least five rows per scope; every task cell, the equal-task value, all direction value fields and the per-case entries remain private. The false linear-span claim is removed from the guard docstring and protocol. That option (b) delivery is superseded by the recheck-5 revision below.

### Recheck 5 fixes (option (ii), 9 Dec 2026)

Recheck 5 (`review-20261209-step5-recheck5-claude` @ `b5fc70ba`) found one blocking and one major finding. The r6 branch fixes both without changing the frozen roster, prompts, model settings or cap:

- **p0 (blocking):** `public_summary` crashed on real scorer output because `_net_utility_ci` expected a 2 × 3 interval while the pilot's `_estimate` stores a 3 × 2 list (one `[low, high]` pair per estimate column). The fix reads `ci95[2][0:2]` (with the old 2 × 3 layout still tolerated for hand-built records). The hand-built 2 × 3 fixtures are replaced by the real layout, and a new end-to-end test runs real `score_rosters` output with qualifying decisions through `public_summary` and the guard, so the production branch is exercised rather than a shaped stand-in.
- **p12/p13 (major, coordinator option (ii)):** pooled decision values are published only for the two `full_181` comparisons `step5_vs_train_mean` and `step5_vs_kev-4b`. They are published only when both xor-actual-keep supports and the gain-level `c1 − c2` support (shared rows whose right-arm actual keeps differ) each reach **5** rows; the `c1 + c2` direction is implied and not checked separately; otherwise both publish counts only. `reference_kev-4b_vs_train_mean` and every `qwen4_124` decision value remain private (their counts may be published), which closes the cross-row-set remainder. The p9 and p11 regression tests are retained, and the guard refuses a published reference, any `qwen4_124` decision, a partial allowlist, an extra decision field or a support below 5. Protocol §6 records option (ii).

At `daa1d1929` the focused suite is **87 passed** (61 Step5 + the 26 existing Qwen4/Kev tests), and the full suite is base-clean at **81 identical failure IDs** with **5,449 passed**. No paid request was sent and no target or label was read for these fixes.

### Recheck 6 fix (p14, 9 Dec 2026)

Recheck 6 (`review-20261209-step5-recheck6-claude` @ `221471fd`) closed p0, p12, p13 and every earlier probe and left one MAJOR, p14: `_derived_decision_support` counted shared rows where the two comparisons' **net utility** differed. Net utility also contains the known `-0.1 * net_runs` term, so rows where the right arms differ only in running could inflate the support of `c1 - c2` to 5 while its gain coefficient was supported by one row; the reviewer recovered one row's true gain to 1e-9. The fix counts shared rows where the two comparisons' **right-arm actual keep** `(right_run ∧ right_keep)` differs, drops the separately computed `c1 + c2` check as implied by the other two supports, adds the p14 regression test (train mean never runs; Kev-4B keeps 1 row and runs without keeping on 4; Step5 keeps 8), and states the gain-coefficient support in protocol §6. The focused suite at the p14 tip is **88 passed** (62 Step5 + the same 26 existing Qwen4/Kev tests). The full suite at the p14 code commit `7fd2d01b3` is **81 failed / 5,450 passed / 148 skipped / 71 subtests passed**, rc 1, 571.28 s (log sha256 `5aa24f7d4e11fdf9326599d0e97d9b07939a8f165eb59448aa863a1e4b5a6e50`); the FAILED/ERROR node-ID set is identical to the full-history base `5c62ca5f` (81/81, no tip-only ID) and the pass delta versus base is +26. No paid request was sent and no target or label was read.

The full repository suite was run on Ada (`ucrtasl`, P.4 interpreter, `CUDA_VISIBLE_DEVICES=""`, CPUs 32-63) in full-history worktrees. At the prior reviewed tip `669e3ec8` it reports **81 failed / 5,440 passed / 148 skipped / 71 subtests passed**, rc 1, 686.74 s; the full-history base `5c62ca5f` reports **81 failed / 5,424 passed / 148 skipped / 71 subtests passed**, rc 1. The FAILED/ERROR node-ID sets are **identical** and the pass delta is +16. At the option (b) code tip `0a60f2eda49dc8e6383079d52b8e39541cbb1a92` it reports **81 failed / 5,441 passed / 148 skipped / 71 subtests passed**, rc 1, 472.84 s (log sha256 `7eb0e2d89e6bf4ec9306af2b03e9dd7cf2cb67fb8b1ee4a530c8a6c54a004c57`). At the r6 code commit `d6513295c` it reports **81 failed / 5,447 passed / 148 skipped / 71 subtests passed**, rc 1, 700.42 s (log sha256 `37c1935e5de1534055d19c4ff191614cca32a7be70400aa7a03097a7e36d4258`). At the final r6 tip `daa1d1929` it reports **81 failed / 5,449 passed / 148 skipped / 71 subtests passed**, rc 1, 568.57 s (log sha256 `608e5ff5d8984589b9ab56711e96e62ee9b551af5f05b4f914b2e99bb5b8b50f`). In every comparison the FAILED/ERROR node-ID sets are **identical** at 81/81 with no tip-only ID; the pass delta versus base is +25 at the final tip. The 81 base failures are host/interpreter-side; the comparison is base-vs-branch, not green. No result from the earlier shallow checkout (`5d7e7c10`, 20 spurious missing-history failures) is used.

## Post-review fixes (9 Dec 2026)

The independent review at `6c24484f` (`review-20261209-step5-dev-blind-claude` @ `b85e5b94`) found one blocking and three major findings. The fix branch addresses them without changing the frozen roster, prompts, model settings or cap:

- **B1 (blocking):** a non-retryable HTTP 4xx now writes `RUN_STOPPED.json` and exits with no terminal prediction and no `FREEZE.json`. `infer` refuses to resume the stopped run and `freeze` refuses it; `freeze` also refuses any stale attempt carrying an HTTP 4xx other than 408/429. The crash-recovery path applies the same rule instead of converting the failure into a terminal `request_failed` row.
- **M1:** `infer` fsyncs `attempt.pending.json` before each send, with the proposal ID, attempt number, conservative reservation and token bounds. Resume charges that reservation as one `request_failed` attempt (`error_class: PendingAttemptLost`), so a crash after the send cannot hide a billed request and the two-attempt cap is never exceeded. If the final attempt row is already durable, only the marker is removed. `freeze` refuses an un-recovered marker. `IncompleteRead`, `UnicodeDecodeError` and malformed usage/body are converted to transport failures and count against the same cap.
- **M2:** the public summary no longer publishes decision cell values. Decisions are limited to aggregate counts and one pooled `net_utility` estimate with its interval, published only when its xor-actual-keep support and every derived additive contrast in the scope have at least **5** rows; otherwise the whole scope publishes counts only. RPS keeps the 5-row cell rule and complementary suppression. The protocol states both rules and their scope.
- **M3:** the protocol now pre-declares that the `±0.001` tolerance and 1024-token cap are kept knowingly despite Exp 1's roughly 30 % invalid outputs, and that low coverage is read from valid counts, failure reasons and paired denominators without imputation or re-prompting.
- **m1:** `smoke` accepts repeated `--prior-smoke` receipts, charges their cost before a new request, and records their hashes and cumulative cost; `infer` refuses a receipt whose declared prior receipts are not all supplied.
- **m3:** `score` compares the scorer `code_hashes()` with the frozen producer code and refuses a mismatch.
- **m4:** every score now writes a `reference_check` line for the Kev-4B-minus-train-mean pooled RPS, expected `+0.002732` within `1e-6`, and prints it.
- **m5:** the protocol records the post-smoke dashboard check that `completion_tokens` includes reasoning and that account usage equals the smoke receipt; nested `prompt_tokens_details.cached_tokens` remains deliberately ignored, which over-charges.

New tests cover the STOP without freeze, crash recovery of a non-retryable failure, pending-reservation charging against the two-attempt cap, RPS small-cell and per-scope suppression, the minimal decision block and its support boundary, the derived-contrast gate, per-scope suppression of the additive cross-comparison channel (p9), the p11 zero-support regression, the p14 gain-level support regression, the publication-guard refusals and the orphaned smoke-marker refusal. At `65e36c559` the focused suite was **71 passed** (45 Step5 plus 26 existing Qwen4/Kev tests); at the r6 tip it is **87 passed** (61 Step5 plus the same 26); at the p14 tip it is **88 passed** (62 Step5 plus the same 26). No paid request was sent and no target or label was read for these fixes.

## Cost estimate

The final China-site estimate receipt is `/ceph/dwong/qwen4_20261206/step5-cost-estimate-cn-20261209.json`, SHA-256 `7e20dcd22ad6f37fdc90223f3e7ccc1cd50e0de59a9a32ecf5b503b4b7bb61be`. The private config is `/ceph/dwong/qwen4_20261206/step5-config-cn-20261209.json`, SHA-256 `f62c8fb1661a540ba1605921e1a462d6bb461c0791b21221bf39626d98d1ecbf`.

The author-selected config uses the China-site public StepFun `step-5` prices: CNY 7.00/million cache-miss input tokens, CNY 0.70/million cache-hit input tokens and CNY 20.00/million output tokens. Output pricing includes reasoning. Sources: [Step 5 model](https://platform.stepfun.com/docs/zh/guides/models/step-5), [Chat Completions](https://platform.stepfun.com/docs/zh/api-reference/chat/chat-completion-create), [pricing](https://platform.stepfun.com/docs/zh/guides/pricing/details).

| Worst-case item | Value |
|---|---:|
| Dev rows | 181 |
| Transport attempts per row | 2 |
| Smoke attempts | 2 |
| Total requests | 364 |
| Prompt-token reservation | 902,576 |
| Completion-token cap | 372,736 |
| Cache-miss cost | CNY 13.772752 |
| Recommended cap with 20% headroom | CNY 16.53 |
| Author cap | CNY 30.00 |

This treats every input token as a cache miss and reserves the full 1024-token output cap for every attempt. It is not an actual bill. The author must supply the real endpoint, exact model ID, currency, rates and cap before `smoke` or `infer` can run.

## Remaining blocker

The author has supplied the execution host (`deepthought`), China-site endpoint (`https://api.stepfun.com/v1`), exact model ID (`step-5`) and CNY 30.00 total cap. The only missing item is `STEP_API_KEY` in the execution-process environment. Both the non-login and login-shell `deepthought` checks returned absent; the key was not read from any secrets file.

Until the author injects the key and a fresh presence check passes, the two research questions remain unanswered: there is no Step5 dev RPS estimate and no Step5 action-change net-utility estimate.

## Reproduction and next step

The exact commands are in [the protocol](../../proposals/STEP5_DEV_BLIND_PROTOCOL_20261209.md#7-reproduction-commands). After the author injects the key and its presence check passes, the order is: offline `audit`/`estimate` → paid synthetic `smoke` → dev-only `infer` → label-free `freeze` → independent acceptance of the `FREEZE.json` digest → data-host `score` → English development report and Chinese conclusion. No prompt or prediction protocol will be changed after dev scores are visible.

## Decided alone

Created the independent branch from the current checkout without touching the author's pre-existing modified or untracked files; reused the surviving byte-identical roster copy; kept all row-level artifacts on the data host; used the author-selected China-site public StepFun list price for the offline estimate; and stopped before any paid request because the process key was absent.
