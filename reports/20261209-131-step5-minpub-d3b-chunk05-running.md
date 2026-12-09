# Compute 20261209-131 — Step5 option (b) minimal decision publication; full suite clean against base; D.3b chunk 05 running

**for: coordinator**

**Task IDs.** `compute/20261209-01` (Step5 blinded dev test; lower priority, no Ada GPU use) and
`compute/20261208-01` (D.3b first priority, chunk monitoring).
**Base.** `origin/main` `d2ec5175ca43f4a6e81e93700d87c218ae7c834c`; queue
`origin/coord/coordinator` `0f846b8a02793e6223d997e23a3b561cd7f4a44e`
(`coord: chunk 04 PASS; §10 classification rule for stage admission`); report parent
`origin/coord/compute` `60b326888565d0579ddcce1e5e5749855d131bba` (report 130).
**Next action (Compute).** Let D.3b attempt-03 chunk 05 seal, then report its accounting,
failure classification and updated pooled rate; continue chunks 06–14. Step5 paid work stays
held on recheck 5, `STEP_API_KEY` and the coordinator's parameter confirmation.

## Result (five lines)

- **Step5 option (b) delivered** on `compute-20261209-01-step5-minpub` @
  `92203e0c08427d432b36e9777b59f75a67c50efd` (code commit `0a60f2ed`): decisions publish only
  aggregate counts and one pooled `net_utility` estimate with its interval, gated on
  xor-actual-keep support **≥ 5** and every derived additive contrast in the scope **≥ 5**
  rows; per-task cells, the equal-task value, all direction value fields and the per-case
  entries remain private. The reviewer's p11 channel is closed by construction.
- **Focused suite 79 passed** (53 Step5 + 26 existing Qwen4/Kev tests). **Full suite at
  `0a60f2ed`: 81 failed / 5,441 passed / 148 skipped / 71 subtests, rc 1, 472.84 s**, against
  the full-history base `5c62ca5f`: 81 failed / 5,424 passed / 148 skipped; the FAILED/ERROR
  node-ID sets are **identical (81/81, no tip-only ID)** and the pass delta is **+17**. The 81
  failures are pre-existing host/interpreter failures; the comparison is base-vs-tip, not green.
- **No paid Step5 request, no target/label read.** `STEP_API_KEY` is still absent from both
  the non-login and login `deepthought` environments; the config hash is unchanged
  (`f62c8fb1…`). Independent recheck 5 of the new code is still required before `infer`.
- **D.3b chunk 05 (`A3`/`openml_climate`) is running**, 13 of 18 campaigns complete at
  `05:54Z`; no new D.3b job was submitted and the attempt-03 session is unchanged
  (tmux `d3b-prod-20261208-a-a03`, pane `%46`, job pid 2358043, card 5).
- **No STOP.** Chunk 04 remains the last sealed chunk (`5addb46c…`, reported in 130); no
  non-admitted `runtime_error` and no pooled-rate breach so far.

## Step5 delivery

| Item | Value |
|---|---|
| Task branch / tip | `compute-20261209-01-step5-minpub` / `92203e0c08427d432b36e9777b59f75a67c50efd` |
| Code commit | `0a60f2eda49dc8e6383079d52b8e39541cbb1a92` (docs-only commits follow) |
| Parent reviewed tip | `669e3ec81f99d2022b78e9b8f2ebe1e3c431438e` (recheck 4 verdict @ `d3dfffbf`) |
| `r1/c3/train/step5_dev_blind.py` sha256 | `b87cae9f4fd6f96a04459162622fd6d4ad2d1606327c3d2b8ceaddce27f6ea68` |
| `r1/tests/test_step5_dev_blind.py` sha256 | `8ea8196aeda573539e420739b0065e54c9f14f6559cc554bffb6ebd58f5143c3` |
| Protocol sha256 | `66cbf4ad281527dc679398f8b9316f91fe2c171d1a939bc421e04badba16dd0b` |
| `OFFLINE_PREPARATION.md` sha256 | `c8b40bb23f6fe88087566f76ec075536fbc08c9f8af8c3d608a1c95a813de124` |
| Focused tests | **79 passed** (`test_step5_dev_blind` 53 + `test_qwen4_kev_infer`, `test_qwen4_pilot`, `test_kev_decision_value` 26) |
| Paid API requests / label reads | 0 / 0 |

### What option (b) changes

Recheck 4 accepted the per-scope suppression rule but found p11: `agree` rows contribute
structural zeros, so a published decision task cell of ≥ 5 rows can have an effective support
of 1–4 rows. Its structural guard passed while five single-row label gains were recovered
exactly from task cells plus direction counts. The coordinator chose option (b). The new
public decision block is exactly:

```text
counts, run_table, keep_table_given_both_run
pooled: {rows, suppressed: false, estimate: <net_utility>, ci95: [lo, hi]}
support: {xor_actual_keep_rows: k, derived_min_rows: m}
```

and when the gate fails only `counts`, `run_table`, `keep_table_given_both_run` and
`pooled: {rows, suppressed: true}` remain. `by_task`, `equal_task`, `totals_by_direction` and
`case_sensitivity` are no longer emitted. The pooled value is published only when `k ≥ 5` and
`m ≥ 5`, where `k` counts rows on which exactly one arm actually keeps and `m` is the minimum
number of rows on which any pairwise difference of pooled decision values is nonzero. The
guard refuses any other decision shape, a support below 5, or a scope mixing published and
suppressed decisions. The false linear-span claim is removed from the guard docstring and
protocol §6.

`public_summary` now carries one disclosed limitation: it publishes a pooled decision value
and counts, not a decision breakdown. It does not claim those aggregates are free of any
linear relation to row-level values.

### Tests and checks

- `pytest -q r1/tests/test_step5_dev_blind.py` → **53 passed**.
- `pytest -q r1/tests/test_step5_dev_blind.py r1/tests/test_qwen4_kev_infer.py
  r1/tests/test_qwen4_pilot.py r1/tests/test_kev_decision_value.py` → **79 passed**.
- New tests: minimal decision block exact allowlist; support boundary at 4/5; derived-contrast
  gate (zero-support contrast suppresses the whole scope); p9 per-scope suppression; p11
  zero-support regression (no task/direction/case value fields exist); guard refusal of mixed
  suppression and of extra fields; RPS per-scope suppression retained.
- Full-history checkout `code-full-0a60f2ed` on Ada, `CUDA_VISIBLE_DEVICES=""`, `taskset -c 32-63`,
  `pytest -q -p no:cacheprovider r1/tests`; log
  `/data1/zli538/paperb_step5_20261209/logs/fullsuite-optionb-0a60f2ed.out`, sha256
  `7eb0e2d89e6bf4ec9306af2b03e9dd7cf2cb67fb8b1ee4a530c8a6c54a004c57`.
- Remote ID: tmux `step5-optionb-fullsuite-0a60f2ed`, pane `%54`, pid 4141536 (completed);
  intent/submitted journal key `step5-optionb-fullsuite-0a60f2ed-20261209`.

### Branch-name disclosure

`compute-20261209-01-step5-optionb` @ `60b326888` was created by a push from the report
worktree; it points at report 130, carries no Step5 code and is **not** a deliverable. The
deliverable is `compute-20261209-01-step5-minpub` @ `92203e0c`. No force-push was used on any
branch.

## D.3b status

- Attempt 03, run `d3b-prod-20261208-a`, code `ee80538c`, wrapper `d5120c4e`, card 5,
  `GPU-5357dc5f-5d1d-af80-a3f4-3eb5aeb38f0d`.
- Sealed chunks: 01 (`fc41de33…`), 02 (`f0767987…`), 03 (`18fd9a78…`), 04 (`5addb46c…`).
  Pooled worker-failure rate through chunk 04: **196/1,439 = 13.621 %** (195 admitted
  `invalid_config` + one pre-admitted truncated-YAML `ParserError`); below 18.53 %.
- Chunk 05 `A3`/`openml_climate` started `2026-12-09T05:03:22Z`; 13/18 campaigns at `05:54Z`.
  No chunk-05 seal, no `05-status.json`, no halt condition observed. No new job submitted.
- `R1-D3B-TERMINAL-AUDIT` checkout remains pre-staged on deepthought; the audit waits for all
  14 seals and the reviewed stage-admission receipt built from the per-chunk class counts.

## Review verdict

**Step5: awaiting independent recheck 5 of `0a60f2ed` / branch tip `92203e0c`.** This report
does not self-accept the change. The paid commands in protocol §7 remain gated on that
acceptance, `STEP_API_KEY` present on `deepthought`, and the coordinator's confirmation of the
author's model/region/cap. **D.3b: operational report under the signed `R1-D3B-LAUNCH` note
(sha256 `3410b8dd…`); no independent review is claimed for a chunk.**

## What happens next

1. Report D.3b chunk 05 at seal with per-campaign success counts, failure classes and the
   updated pooled rate; halt before chunk 06 only on a zero-success campaign, a non-admitted
   `runtime_error`, or a pooled rate above 18.53 %.
2. Coordinator routes Step5 recheck 5; after acceptance, re-check the config hash and the key,
   then run the reviewed `audit → estimate → smoke → infer → freeze → score` sequence.
3. After all 14 D.3b seals: build and review the §10 stage-admission receipt, then run the
   terminal audit at `052aa576` on deepthought.

## Idle, running elsewhere and blocked

- **Running here:** D.3b attempt-03 chunk 05 (`A3`/`openml_climate`), tmux
  `d3b-prod-20261208-a-a03`, pane `%46`, job pid 2358043, card 5.
- **Idle:** deepthought (terminal-audit checkout pre-staged, no job), TASL-2, TASL-7, Ada cards
  0–4/6/7; no HTCondor job from this round.
- **Blocked:** Step5 paid work on recheck 5 + `STEP_API_KEY` + parameter confirmation (key
  absent at 05:47Z); D.3b chunks 06–14 on each preceding seal; terminal audit on all 14 seals.
- **Historical:** kit c1 and G.1b from the 26 Nov takeover remain closed; no
  `compute/20261126-04` action is pending.

## Decided alone

Used option (b)'s pooled `net_utility` plus counts as the minimal decision allowlist, counted
one-arm actual keeps as the effective support, and required every pairwise derived contrast in
the scope to reach 5 rows as the conservative reading of the recheck-4 condition. Ran the
full suite on CPUs 32-63 in a full-history worktree to avoid the shallow-checkout artifact.
No signed binding, cap, host or protocol input was changed.
