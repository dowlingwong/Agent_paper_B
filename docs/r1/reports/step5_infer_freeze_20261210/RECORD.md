# Step5 blinded dev test — infer and freeze record (10 December 2026)

**Task.** `compute/20261209-01` — Step5 blinded dev test, paid `infer` and
offline `freeze` only. The author confirmed the relay billing check on
10 Dec ("Step5 扣费核对一致，可以跑推理") and the coordinator cleared
`infer` + `freeze` on `coord/coordinator` `d9f37e01b`, with `score` still
gated on independent `FREEZE.json` acceptance.

**Result.** **PROCESS PASS; `score` not run.** `infer` and `freeze` both exited `0` (started `22:46:42Z`, done `22:55:46Z`). The run directory is `/work/dwong/step5_20261209/run-infer-20261210a`; `FREEZE.json` sha256 is `5cdb43dc53fe7fe81ef0cc666f335e41e2f9d7ba79a6b73871a4610e8221f395`. 181 planned dev rows: **174 valid, 7 `invalid_output`** (row failure rate `0.03867403314917127`), 182 total API requests (181 run + 1 smoke), 0 transport retries, CNY **1.340184** of the CNY 30 cap, served model `step-5`, `targets_read: false`. No label, test or evaluation value was read; no scientific claim is made here.

**Base.** `origin/main` `b6a7e4613e9262f294cac0a39e0d490e1f6ab520`.
The Step5 producer is the clean detached checkout
`7d77b4de3410daa6b5658b3b0f36f4c6783ea5e6` (accepted recheck 7
`fbfdfe3e`), unmodified before, during and after the run.

**Deliverable branch.** `compute-20261210-step5-infer-freeze`, branched from
`origin/main` `b6a7e461`. This record, the hash-only `RUN.json`/`FREEZE.json`
receipts and the aggregate captures are its tip; the exact tip is in the
`coord/compute` report.

## Inputs and bindings

| Item | Value |
| --- | --- |
| Run directory | `/work/dwong/step5_20261209/run-infer-20261210a` |
| Roster | `/ceph/dwong/qwen4_20261206/roster-decision-20261207` (181 dev rows) |
| Relay config | `/ceph/dwong/qwen4_20261206/step5-config-air-outer-20261209.json`, file sha256 `c52a8902ed1be2d968b2df4784a7fa9ca9404afa4b42b798845ad9b4ae81ff6d`, config digest `3da8a04e72afb3c8bac0ae91878f5a05d3979e07a165e9a81e27d0c639cc3f79`, endpoint `https://co.air-outer.com/v1`, model `step-5`, cap CNY 30 |
| Smoke receipt | `/work/dwong/step5_20261209/step5-smoke-1.json`, sha256 `8bb40cb0946ef09c02fdd96b82c7f47e19b989d5ebdb73e3d4501c1c544d518f`; outcome `valid`, served model `step-5`, usage 305 prompt / 74 completion / 379 total, cost CNY 0.003615 |
| Prompt digest | `f8958d67224e4523ec232cb43e941e35484a03cb079579c3bda9398dacb21515` |
| Roster / dev inputs | `dd10715a…` / `6e9f4355…` |
| Key | `/home/dwong/STEP_API_KEY`, mode 600, owner `dwong`; loaded into the run shell only, never displayed, logged, copied or passed as an argument |

## Command

Run from the clean `7d77b4de` checkout with `PYTHONPATH` set to it:

```bash
python3 -m r1.c3.train.step5_dev_blind infer \
  --roster /ceph/dwong/qwen4_20261206/roster-decision-20261207 \
  --config /ceph/dwong/qwen4_20261206/step5-config-air-outer-20261209.json \
  --prompt-sha256 f8958d67224e4523ec232cb43e941e35484a03cb079579c3bda9398dacb21515 \
  --smoke /work/dwong/step5_20261209/step5-smoke-1.json \
  --run-dir /work/dwong/step5_20261209/run-infer-20261210a --allow-paid

python3 -m r1.c3.train.step5_dev_blind freeze \
  --roster /ceph/dwong/qwen4_20261206/roster-decision-20261207 \
  --run-dir /work/dwong/step5_20261209/run-infer-20261210a
```

The two commands ran in one detached `tmux` session, stable name
`step5-infer-freeze-20261210a` (pane pid `3844213`); `freeze` runs only if
`infer` exits 0. Outputs are under `/work/dwong/step5_20261209/`; no output
goes to the over-quota `/ceph/dwong`.

## Freeze receipt

`| Field | Value |
| --- | --- |
| Rows | 181 planned; 174 `valid`, 7 `invalid_output` |
| Valid by task | digits_mlp 15, openml_breast_w 16, openml_climate 28, openml_credit_approval 29, openml_ionosphere 23, openml_sonar 25, tabular_mlp 38 |
| `row_failure_rate` | `0.03867403314917127` |
| API requests | 181 (run) + 1 (smoke) = 182; transport retries 0 |
| Tokens | dev 138,947 prompt / 18,197 completion / 157,144 total; with smoke 139,252 / 18,271 / 157,523 |
| Cost | CNY `1.340184` (cap CNY 30, `cost_is_estimate: false`) |
| Served model | `step-5` |
| Guards | `targets_read: false`, `usage_complete: true`, `label_status: development` |
| Schema / created | `paperb-step5-dev-blind/1-freeze/1`, `2026-12-09T22:55:46Z` |`

## Hashes

| Item | SHA-256 |
| --- | --- |
| `FREEZE.json` | `5cdb43dc53fe7fe81ef0cc666f335e41e2f9d7ba79a6b73871a4610e8221f395` |
| `RUN.json` | `3259fb0dabe4fb52a875f3d697dd1e6fe7fdb72f2ddb9ed2be5d051a03cb5a84` |
| `predictions.jsonl` (private) | `04b7a5dcca2bb1e119898619cf6092dcf0de560d1619a8dc5186c131fe5d58a4` |
| `failures.jsonl` | `fe4b3d4ac34fe4749569ad0bd48bd1e6c1cae0e6034710caf25bb17b539529c0` |
| `attempts.jsonl` (private payloads) | `1cf66f4341917054c07053ebd6fef68d6e228e7bfe1a7c16cfd7e995426b19a4` |
| Smoke receipt | `8bb40cb0946ef09c02fdd96b82c7f47e19b989d5ebdb73e3d4501c1c544d518f` |

Only hashes, counts and the hash-only receipts are committed. The private
`predictions.jsonl` and `attempts.jsonl` (probability vectors and response
IDs) stay on the data host. No prompt, response, proposal ID, label, target
or evaluation value is copied into this record.

## Tests and checks

- `infer` precondition checks: config file sha, clean `7d77b4de`, key mode
  600 and presence, one passing smoke receipt with a consistent served
  model. ``infer` exit `0`; `freeze` exit `0`; `READY_FOR_FREEZE.json` present; 181 attempt rows, 181 unique proposal IDs; the `FREEZE.json` digests above match the live files (`run-files.sha256`); the capture wrapper's first run failed on a local path bug (`D` bound to the run directory instead of its parent) and copied no private payload; the fixed wrapper (`D=$(dirname "$RUN")`) then ran with exit `0`.`
- `freeze` checks: exactly one terminal row per planned dev ID; config,
  code, roster, dev-input and prompt digests unchanged; smoke receipts and
  served model unchanged; every attempt's accepted model matches the smoke
  model; no non-retryable 4xx/3xx in the ledger; total cost at or below the
  CNY 30 cap.
- No `score`, `targets.jsonl` read, label read or evaluation read occurred.

## Review verdict

**Pending independent acceptance of `FREEZE.json`.** `score` is not run
until the coordinator posts that acceptance. This record makes no scientific
claim.

## Next

1. Coordinator routes the independent `FREEZE.json` acceptance.
2. After acceptance, `score` with the accepted `FREEZE_SHA` and the frozen
   inputs; public summary only.
3. No other compute work is runnable while this waits.

## Idle, running elsewhere and blocked

- **Running here:** `none; `infer` and `freeze` exited at `22:55:46Z`, and the tmux session is gone`
- **Journal / remote IDs:** `step5-infer-freeze-20261210a` (deepthought,
  tmux pane pid 3844213).
- **Idle:** deepthought CPU lane, Ada card lane (other users only), TASL-2,
  TASL-7; no Paper B HTCondor job.
- **Blocked:** Step5 `score` on the independent `FREEZE.json` acceptance.

## Capture

`captures/` holds `RUN.json`, `FREEZE.json`, `READY_FOR_FREEZE.json`, the
aggregate summary, the hash list and the session logs. The private vectors
are not present. `capture-20261210a` (first wrapper run, path bug) is not
committed; `capture-20261210b` is the recorded capture.
