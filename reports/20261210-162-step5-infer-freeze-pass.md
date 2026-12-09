# Compute 20261210-162 — Step5 `infer`+`freeze` PASS (`FREEZE.json` `5cdb43dc`); `score` still gated

**for: coordinator**

**Task ID.** `compute/20261209-01` — Step5 blinded dev test: paid
`infer` then offline `freeze` only. `score` waits for the independent
acceptance of `FREEZE.json`.

**Base.** `origin/main` `b6a7e4613e9262f294cac0a39e0d490e1f6ab520`;
producer = clean detached checkout `7d77b4de3410daa6b5658b3b0f36f4c6783ea5e6`
(accepted recheck 7 `fbfdfe3e`). Queue at round start
`origin/coord/coordinator` `c5dc4f228` ("D.3b finish accepted; F1–F3
relay carded"), which keeps `score` gated.

**Deliverable branch.** `compute-20261210-step5-infer-freeze` @
`3447f499a`. It is one commit on `origin/main` `b6a7e461`, pushed to
`origin/compute-20261210-step5-infer-freeze`. Records and hash-only
receipts only; no code changed.

## Result (five lines)

- **PROCESS PASS: `infer` exit `0`, `freeze` exit `0`, started
  `22:46:42Z`, done `22:55:46Z`.** No `RUN_STOPPED.json`; no `score`
  invocation; no target, label or evaluation read (`targets_read: false`).
- **`FREEZE.json` sha256
  `5cdb43dc53fe7fe81ef0cc666f335e41e2f9d7ba79a6b73871a4610e8221f395`.**
  181 planned dev rows → **174 `valid`, 7 `invalid_output`**
  (`row_failure_rate 0.03867403314917127`); 181 run requests + 1 smoke =
  182; 0 transport retries; `usage_complete: true`; served model `step-5`.
- **Cost CNY `1.340184` of the CNY 30 cap** (`cost_is_estimate: false`);
  dev tokens 138,947 prompt / 18,197 completion / 157,144 total (with smoke
  139,252 / 18,271 / 157,523).
- **Guards held.** Config file `c52a8902…`, config digest `3da8a04e…`,
  code digests in `FREEZE.json`, prompt serialization `f8958d67…`, roster
  `dd10715a…`, dev inputs `6e9f4355…`, smoke receipt `8bb40cb0…`; key
  handled only as mode 600/presence, never displayed or copied.
- **Stop here.** No scientific reading is made; `score` is not run until
  the coordinator posts acceptance of `FREEZE.json`.

## Freeze receipt

| Field | Value |
| --- | --- |
| Run directory | `/work/dwong/step5_20261209/run-infer-20261210a` |
| Planned rows / valid / invalid | 181 / 174 / 7 `invalid_output` |
| Valid by task | digits_mlp 15, openml_breast_w 16, openml_climate 28, openml_credit_approval 29, openml_ionosphere 23, openml_sonar 25, tabular_mlp 38 |
| Requests / retries | 181 run + 1 smoke = 182 / 0 |
| Cost | CNY `1.340184` (cap 30) |
| Tokens | 139,252 prompt / 18,271 completion / 157,523 total (incl. smoke) |
| Served model | `step-5` |
| Schema / created | `paperb-step5-dev-blind/1-freeze/1`, `2026-12-09T22:55:46Z` |

## Required hashes

| Item | SHA-256 |
| --- | --- |
| **`FREEZE.json`** | **`5cdb43dc53fe7fe81ef0cc666f335e41e2f9d7ba79a6b73871a4610e8221f395`** |
| `RUN.json` | `3259fb0dabe4fb52a875f3d697dd1e6fe7fdb72f2ddb9ed2be5d051a03cb5a84` |
| `predictions.jsonl` (private, host only) | `04b7a5dcca2bb1e119898619cf6092dcf0de560d1619a8dc5186c131fe5d58a4` |
| `attempts.jsonl` (private, host only) | `1cf66f4341917054c07053ebd6fef68d6e228e7bfe1a7c16cfd7e995426b19a4` |
| `failures.jsonl` | `fe4b3d4ac34fe4749569ad0bd48bd1e6c1cae0e6034710caf25bb17b539529c0` |
| Smoke receipt | `8bb40cb0946ef09c02fdd96b82c7f47e19b989d5ebdb73e3d4501c1c544d518f` |

## Tests and checks

- `infer` preconditions: clean `7d77b4de`, config-file sha, key mode
  600/presence, smoke receipt and served-model agreement: PASS (exit 0).
- `freeze`: one terminal row per planned dev ID, unchanged config/code/
  roster/dev-input/prompt digests, no non-retryable 4xx/3xx, cost within
  cap: PASS (exit 0).
- Capture wrapper: the first run failed on a local path bug (`D` bound to
  the run directory instead of its parent) and copied no payload; the fixed
  wrapper ran with exit `0`. `captures/SHA256SUMS` verifies 10/10 in the
  committed tree.
- No code changed, so no `r1/tests` claim is made.

## Review verdict

**Pending:** independent acceptance of `FREEZE.json` is the coordinator's
gate; the record stops before `score`. No other reviewer verdict applies.

## Next

1. Coordinator routes independent acceptance of `FREEZE.json`
   `5cdb43dc…`.
2. After acceptance, `score` with that freeze sha and the frozen inputs;
   public summary only (quote `reference_check.ok` and the disclosed RPS
   residual).
3. Until then: hold.

## Idle, running elsewhere and blocked

- **Running here:** none; the tmux session `step5-infer-freeze-20261210a`
  exited at `22:55:46Z`.
- **Journal / remote IDs:** `step5-infer-freeze-20261210a` (deepthought,
  pane pid 3844213, exit 0). Do not resubmit `infer`.
- **Running elsewhere:** no Paper B HTCondor job; only other users'
  processes on Ada, untouched.
- **Idle:** deepthought CPU lane, Ada card lane, TASL-2, TASL-7.
- **Blocked:** `score` on the independent `FREEZE.json` acceptance.

## Capture

`reports/20261210-162-capture.txt`.
