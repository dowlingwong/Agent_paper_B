# Independent tier-E review: first T0/T1 test-release decision package (Claude)

Code-Commit: `b98aca9ad3e7202be2e11c46c8b509bac527ae39` (draft `docs/r1/proposals/C3_TEST_RELEASE_ROWS_DRAFT_20261212.md`, sha256 `48cb6f8e7b7b239674dd5bd806f485d9192d8e6bc46e09648252ed99fb453833`; implementation under test `7afb2cfcb23f02f4d3f231df99e2b016446acc03`; binding `bd7c6a325bb781495da7ed6e92deefaf8f2ccf21`; supersession draft `2ff38b162def65b2a62f4836f034e512e3e3a6db`; Writer report `b4a12e2e`)
Verdict: **ACCEPTED WITH MINORS.** Both decision cells are byte-identical to `release.row_text` at `7afb2cfc`. Inserted verbatim after a simulated supersession push, they pass the full live and sealed release checks for T0 and T1. The only placeholder is the signed-copy SHA-256. The fixes below are wording in the author summary. They are needed so the author signs with every consequence stated, but none changes a decision cell.

Rules followed: fresh clone, no label or evaluation value read, no partition opened, and publication only on local refs in a throwaway clone with a nonexistent remote. For D.3 I checked only that the quoted figures appear in their sources; I did not open their values.

## 1. Row texts against the code at `7afb2cfc`

I extended my real-shape dry run (R1/R2):

1. main `33e4625f` ← `--no-ff` `7afb2cfcb` ← `--no-ff` `bd7c6a32`.
2. A simulated signed copy of supersession draft `2ff38b16`. Header set to `**Signed (SIMULATION ONLY).** Companion …`, `signed_by: SIMULATED AUTHOR`, `frozen_utc: 2026-12-12T12:00Z`. Signed-copy sha `db046280f2e6c49b87c668d3173908651a21f0c6909551de8807f9d3877e6ebd`.
3. The row from `supersession_row_text`, published.
4. The **two table lines taken verbatim from the Writer's draft**, with only `<SIGNED_SUPERSESSION_SHA256>` replaced, in a new dated author section, published.

| Check | T0 (`R1-S2-LABELS-TEST-RELEASE`, split v1 `b5967dd7…`) | T1 (`R1-T1-LABELS-TEST-RELEASE`, split v2 `4dd46796…`) |
| --- | --- | --- |
| Cell equals `release.row_text(tier, "test", …)` byte for byte | yes | yes |
| `check_supersession` | PASS | PASS |
| `release_row(writing=True)` | PASS | PASS |
| `check_prerequisites` | PASS (unit 5 bound, chain committed, A4 supplementary, supersession bound) | PASS (same) |
| `check_prerequisite_proof` (release commit = HEAD) | PASS | PASS |
| `test_released` | True | True |
| Protected opens | none | none |

Further checks:

- **T0 published alone** passes the same way. T1 then STOPs as absent. The cross-tier A4 check compares only the rows that are present, so separate pushes are mechanically possible (see §4).
- **Split hashes** match the published train/dev rows: T0 v1 as in `R1-S2-LABELS-TRAINDEV-RELEASE`, T1 v2 as in `R1-T1-LABELS-UNSEAL`.
- **Shared tuple.** The primary, A4, amendment and supersession tuple is identical across the tiers.
- **Other modules.** `release_checks.py` does not parse the row. `a4_freeze.py` accepts it through `check_disposition` and `check_publication`, which ran inside `check_prerequisites`.

## 2. Placeholders

The only placeholder is `<SIGNED_SUPERSESSION_SHA256>`, the one value that cannot be known before the author signs the supersession copy. The release commit `7afb2cfc…` is fixed and required, as the draft says. The PLAN publication commit and the execution HEAD are rightly left to the proof and the receipt. Everything else is fixed and matches published bytes: prereg `aa1a961b…`, tail-law `edcd696a…`, primary record `4818c70b…`, A4 record `2a47a64e…`, A4 amendment `139339a6…`, both splits.

## 3. Release-order summary against PLAN and the preregistration

The summary is correct in substance. Every cited row ID exists once in PLAN §10. The access limits match PRE-T1 A ("a later read with more T1 nodes is not allowed"), PRE-SECONDARY (the cross-proposer table needs a later signed amendment) and R1-A4-STAGED-FREEZE (no late A4). Fixes:

- **F1 (gate needs both tiers).** In the authority table, "the release rows for the tiers supplied" is misleading. PRE-T1 A allows one primary gate read, and `d3_gate_output._release_record` calls `release_row` for **both** tiers and refuses unless they agree. The gate read therefore waits for both test rows and both tiers' receipts. Say so in item 2 and in the table.
- **F2 (A4 calibration wording).** Only the no-effect zero holds "by construction": bin 0 is the inert bin, so soft[0] is 0 on executed rows. Improvement probability 0.475 is a fitted constant, because raw `p_positive` showed no monotone relation to the conditional target on dev. Suggested text: "calibration mapped no-effect probability to 0 (by construction: bin 0 is the inert bin) and, finding no monotone relation on dev, improvement probability to the constant 0.475; A4 is effectively a size-only forecaster (R1-A4-CALIBRATION-DISCLOSURE)."
- **F3 (A4 placement).** "Report A4 per node after the gate step" is a presentation choice, not a governed order. State it as: "a descriptive per-node secondary read under PRE-SECONDARY A, no verdict, not a gate input, from the same receipts."
- **F4 (PRE-SECONDARY scope).** Item 2 lists only PRE-DUP and PRE-WDBC. PRE-SECONDARY A also brings, all descriptive and none a verdict:
  - g = 0.05 / 0.2 σ_node recomputation;
  - per-mode runs;
  - leave-one-suite-out and leave-one-node-out fold analyses (fold arms, `fold_analysis.py`);
  - the secondary arms' per-node test table (A4 among them).

  List them, or say "the PRE-SECONDARY A descriptive reads".
- **F5 (D.3 sources).** The D.3b figures (+0.231, [+0.028, +0.433], Holm p = 0.129) occur in `d3b_final_20261210/r1_d3_outcome_v2.json`, and partly in `signed_d3b_note.md`. Not all of them occur at that precision in the linked `AUTHOR_TABLE.md`. Link the source that carries them; I did not check the values themselves.

## 4. Decisions the draft leaves implicit

The author should make these explicitly in the signing message.

- **D1. One push or two.** Both work mechanically. Full C1 needs only T0. A4 per-node and the PRE-SECONDARY reads per tier need that tier. The **primary gate read needs both**. Recommendation: publish both rows in **one** push, as the draft's single section implies, and say so.
- **D2. Release commit.** Citing `7afb2cfc` is **mandatory**, not a choice. `check_prerequisites` requires the supersession `implementation_commit` to equal the row's release commit, and the release step requires the running `release.py` to be byte-identical to that commit's. Compute may execute at any **later published** main commit, but only if all of the following hold:
  - it descends from the test-row commit;
  - the 11 effective pins are unchanged;
  - the 10 C1 chain dependencies are unchanged since the test row;
  - `c1_rates.py` still equals the signed unit-5 hash;
  - the checkout has fetched `origin/c1-chain-checkout-20261210`.

  State this in "Before production".
- **D3. A row is a lock lift.** As soon as a valid test row is on published main and the prerequisites pass, `release.test_released(tier)` returns True, and `guard_raw_label_path` stops refusing that tier's raw audit and evaluation files. This happens before any receipt exists. The draft's access limits ("raw sealed blocks remain outside analyst inputs") are therefore a policy promise from that moment, not a code lock. The author should sign knowing this.
- **D4. Release runs.** T0's one row covers two release-step runs (`source=sweep1` and `source=sweep2`, stage `test`). T1's row covers `source=g5`. Each needs its own train/dev receipt and integrity check, and each refusal goes through the STOP procedure. Name the run order and that a refused run is not retried without a new authorization (or cite the governing STOP rule).

## 5. Signature sentences (placeholders = post-supersession values)

One push (recommended):

> 签首次测试发布：R1-S2-LABELS-TEST-RELEASE（T0，P3 v1）与 R1-T1-LABELS-TEST-RELEASE（T1，P3 v2），按审阅后的草案 `C3_TEST_RELEASE_ROWS_DRAFT_20261212.md`（sha256 `<REVISED_DRAFT_SHA256>`）原文，G.5 代码钉替换签署件 sha256 `<SIGNED_SUPERSESSION_SHA256>`，发布步骤 `r1/c3/release.py` @ `7afb2cfcb23f02f4d3f231df99e2b016446acc03`；两行在同一推送中写入 PLAN §10 新的作者日期节并推 main；知悉行发布即解除该层原始标签锁，主门槛读取待两层收据齐备后只读一次。

If the author chooses two pushes, sign the T0 row alone and the T1 row later with the same tuple:

> 签 T0 测试发布 R1-S2-LABELS-TEST-RELEASE（P3 v1），按草案 sha256 `<REVISED_DRAFT_SHA256>` 原文，代码钉替换签署件 sha256 `<SIGNED_SUPERSESSION_SHA256>`，发布步骤 @ `7afb2cfcb23f02f4d3f231df99e2b016446acc03`，推 main。

> 签 T1 测试发布 R1-T1-LABELS-TEST-RELEASE（P3 v2），与 T0 行同一 A4／代码钉元组，按草案 sha256 `<REVISED_DRAFT_SHA256>` 原文，代码钉替换签署件 sha256 `<SIGNED_SUPERSESSION_SHA256>`，发布步骤 @ `7afb2cfcb23f02f4d3f231df99e2b016446acc03`，推 main。

`<REVISED_DRAFT_SHA256>` is the sha of the draft after F1–F5 and D1–D4 are written in; the current draft sha is `48cb6f8e…`. The decision cells themselves need no change.

FINAL VERDICT: ACCEPTED WITH MINORS @ b98aca9ad3e7202be2e11c46c8b509bac527ae39
