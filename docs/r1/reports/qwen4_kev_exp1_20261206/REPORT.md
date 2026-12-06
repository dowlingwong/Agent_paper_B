# Qwen4 and Kev immediate-edit forecast pilot — Exp 1 run record

Task `compute/20261206-03` (priority 1). Development only. Base `03f9b24792d5ef7d2b42c35e9f53f2cab61cc4b4`;
task branch `compute-20261206-03-qwen4-exp1-run`. Protocol:
`docs/r1/proposals/QWEN4_KEV_EXP1_PROTOCOL_20261206.md`
(sha256 `d7bd9cc46e9186d7e9e57299b7e5d630c37bc31bf7023827fe07f7805e98c730`; see `run-record.json` for the exact value).

## Result

All six prediction files exist, pass the ID/vector and SHA-256 checks, and are handed off by
host path and digest. **No dev score is computed here**; Local owns scoring. The common valid
dev intersection is **124/181 rows (68.51 %)**, 21 search starts, because Qwen4 returned 56
`invalid_output` and 1 `truncated` on the dev roster. The common valid **training** intersection
is **540/757 rows (71.33 %)**, 42 search starts; this is the aligned training set for Exp 2.

| arm | train valid | train invalid | dev valid | dev invalid |
|---|---:|---|---:|---|
| Qwen4-35B-A3B Q4_K_M | 540 / 757 | 216 `invalid_output`, 1 `truncated` | 124 / 181 | 56 `invalid_output`, 1 `truncated` |
| Kev-0.8B (Phase 1 seed 0, Stage S best) | 757 / 757 | 0 | 181 / 181 | 0 |
| Kev-4B (Phase 1 seed 0, Stage S best) | 757 / 757 | 0 | 181 / 181 | 0 |

Qwen4 dev valid rows by task: digits_mlp 13/19, openml_breast_w 7/16, openml_climate 16/29,
openml_credit_approval 21/29, openml_ionosphere 15/23, openml_sonar 21/27, tabular_mlp 31/38.
Kev and train-mean have full coverage on every task. Qwen4 was given one attempt per row; the
invalid responses were refused exactly as the frozen protocol requires (bare 12-value JSON
array, sum within 0.001, no retry). They are coverage losses, not re-runs.

## What ran

**Qwen4 teacher — deepthought2, L40S card 0.** Checkpoint
`ggml-org/Qwen4-35B-A3B-GGUF` revision `d41263c4956a3c8eaec6b6f3b7139b0f82fb7f2e`,
Q4_K_M, three GGUF parts at the protocol SHA-256s (`model-sha256.txt`). llama.cpp
`527b67126edabbaec810786ef4ffa98046f6e7b0`; server binary
`5cfbb3d174279f1b6a15bead2b5fdfe4f1b6e285852a7af85dbe0f88798cf29f`; context 8,192;
max 256 generated tokens; temperature 0; top-p 1; seed 20261206; thinking off;
single sequence; fresh request per row. Driver `r1/scripts/qwen4_kev_infer.py`
sha256 `206b0fb5dcbef45dbf74370ea026f00e54c5b1cbb157fa3273adec70b827768f`.
A label-free synthetic smoke returned a valid 12-bin array, no reasoning content, and
394 total tokens (`smoke-teacher.json`).

Runs: train 757 rows, 573.477 s; dev 181 rows, 139.121 s. The per-receipt `tokens`
fields cover **valid rows only**: train 397,120 prompt + 39,180 completion; dev 104,761
prompt + 8,831 completion; total **549,892 valid-row tokens**. The all-row count recovered
from the server log is **668,631 tokens** (train 468,056 + 56,190; dev 131,076 + 13,309),
plus 394 smoke-request tokens. Teacher-only inference cost **0.1979 GPU-h**.

**Kev forecasters — Ada, RTX 6000 Ada 48 GiB.** Same BF16/SDPA native wrapper and pointer
temperature 1 as Phase 1; batch 16. Kev-0.8B used GPU 0 (`GPU-9be33fd1…`), base revision
`dc7cdfe2ee4154fa7e30f5b51ca41bfa40174e68`, checkpoint tree
`f5ffa25ce1979d96bbeefd7b19d7d97600a82c50677184cd412461231d2634be`. Kev-4B used GPU 1
(`GPU-aa340032…`), base revision `1001bb4d826a52d1f399e183466143f4da7b741b`, checkpoint tree
`f3eef8f8ca3f199266c71f7cdede4df6da6940f82add8591e75d56cb6ad37286`. Full base-file,
checkpoint-manifest and lease records are in the per-arm receipts.
Wall times: 0.8B dev 21.462 s, train 39.856 s; 4B dev 37.163 s, train 98.980 s;
**0.0549 GPU-h** total. No foreign processes were present on either card at start/end.

Total measured inference cost for all six files: **0.2528 GPU-h**. This boundary excludes
`llama-server` start-up/model load and the smoke request (review n2).

## Frozen inputs and exclusions

Roster manifest sha256
`dd10715af6c5b79fd81c16ed65a5be7654a89e0669a6c05d2b794db08573eb9b`,
757 train / 181 dev rows, 42 / 21 search starts, seven primary nodes. The published
Sweep 2 train/dev release receipt is `de95b218…`. Exclusions: 1,100
`no_audited_material_target`, 180 `pre_dup_train_repeat`, 10
`pre_dup_train_repeat+kev_phase1_repeat`, 301 `wdbc_sensitivity_only`. The manifest lists
21 dev starts that also occur in the Kev Phase 1 fit/selection exposure; the exact
proposal-key filter is in the manifest. Parsed train/dev targets and the exclusions sidecar
remain on the data host; no label rows were copied into an input or onto this branch.

## Handoff (predictions are not committed)

| file | host path | sha256 |
|---|---|---|
| Qwen4 train | `/ceph/dwong/qwen4_20261206/preds/pred-qwen4-train.jsonl` | `69620f090ead6e55f88f43c2b194204f90bd1e038325c54a26ea7273f3104b36` |
| Qwen4 dev | `/ceph/dwong/qwen4_20261206/preds/pred-qwen4-dev.jsonl` | `a6b40e7f647805b74d8384cf3b6a98d7de066584b557cc75edfd5152919a7e71` |
| Kev-0.8B train | `/data1/zli538/paperb_qwen4_20261206/pred-kev-0.8b-train.jsonl` | `a939110661980db8632fd02375144707d1d54adc4c69d08648830bc0e0d0de1d` |
| Kev-0.8B dev | `/data1/zli538/paperb_qwen4_20261206/pred-kev-0.8b-dev.jsonl` | `74e7be62098f6a16935dece5dc7f437a8d378a914f2efeace653808d750dd5f8` |
| Kev-4B train | `/data1/zli538/paperb_qwen4_20261206/pred-kev-4b-train.jsonl` | `c8840cc4285d10cb23bcb91fd1174bd592390b7f83a863af128c1ba426d76af1` |
| Kev-4B dev | `/data1/zli538/paperb_qwen4_20261206/pred-kev-4b-dev.jsonl` | `429bdea08c2bfc3806b980e27a106f319001105928ebe94cd4078fc3df0a8ded` |

The frozen roster is at `/work/dwong/qwen4_20261206/roster-20261206` (deepthought), copied
byte-identically to `/ceph/dwong/qwen4_20261206/roster-exp1` (deepthought2) and
`/data1/zli538/paperb_qwen4_20261206/roster-20261206` (Ada). Qwen4 train predictions and the
train targets were staged on Ada for Exp 2; dev targets stay on the data host for scoring.
Scoring command (Local, after this record is accepted):

```sh
python -m r1.c3.train.qwen4_pilot score \
  --roster /work/dwong/qwen4_20261206/roster-20261206 \
  --roster-sha256 dd10715af6c5b79fd81c16ed65a5be7654a89e0669a6c05d2b794db08573eb9b \
  --qwen4 <pred-qwen4-dev.jsonl> --qwen4-sha256 a6b40e7f… \
  --kev-08b <pred-kev-0.8b-dev.jsonl> --kev-08b-sha256 74e7be62… \
  --kev-4b <pred-kev-4b-dev.jsonl> --kev-4b-sha256 429bdea0… \
  --out <fresh-score.json>
```

## Verification performed

- Each JSONL was checked against the manifest-bound roster: exact ID set, no duplicates,
  one record per row.
- Every `probabilities` vector has 12 finite values in [0,1] summing to 1 within 1e-6;
  every non-vector row uses only the three allowed failure codes.
- Receipt row counts and prediction SHA-256s were re-derived from the files and match.
- File SHA-256s above were computed locally from copies fetched from the two hosts.
- The code used on Ada is byte-identical to this branch's `qwen4_pilot.py`,
  `kev_distill_pilot.py`, `qwen4_kev_infer.py`, `qwen4_cifar_pilot.py` and the four
  Track P training modules.

## Decision taken alone

I ran the teacher dev inference on the already-provisioned deepthought2 L40S after the
signed Paper C fork released card 0, and both Kev arms on two free Ada cards. No remote
request, model, prompt, decoding setting or roster was changed. The teacher's malformed
responses were left as coverage losses rather than re-prompted.

## Caveats

- The Qwen4 invalid rate is high (28.5 % train, 31.5 % dev) and is the dominant limitation of
  the teacher comparison. No retry or parser relaxation was applied.
- The teacher's train and dev runs were completed in one tmux session; the dev run began after
  the train receipt was written, so the two files are independent and both carry their own
  receipt.
- Wall time includes model load; Kev costs are wall-based, not token-based.

## Independent-review corrections (record-only; no rerun)

These corrections answer `review-20261206-qwen4-exp12-runs` (M1, M2, m7, m1; m4/n2 noted).
They change no prediction, receipt, roster, model, prompt or decoding setting.

### M1 — token accounting for refused rows

The six prediction receipts remain the frozen evidence; their `tokens` fields are valid-row
counts. The all-row counts below were recovered from the server's per-request timing lines
(`prompt eval ... / N tokens` and `eval ... / M tokens`), not from a re-run:

| Split | Requests | Valid rows | Valid prompt | Valid completion | All-row prompt | All-row completion | All-row total |
|---|---:|---:|---:|---:|---:|---:|---:|
| train | 757 | 540 | 397,120 | 39,180 | 468,056 | 56,190 | 524,246 |
| dev | 181 | 124 | 104,761 | 8,831 | 131,076 | 13,309 | 144,385 |
| total | 938 | 664 | 501,881 | 48,011 | 599,132 | 69,499 | **668,631** |

The smoke request contributed 321 prompt + 73 completion = 394 tokens (not included above).
Source: `/ceph/dwong/qwen4_20261206/logs/server2.log`, sha256
`406b93b91bcce24fc6e51c3a320a11e19323c94f39bbaa2c3cc8008a60ac7514`, 939 request blocks
(the smoke block plus 938 inference requests). The raw text of refused responses was **not
retained** by the run, so the invalid-rate cause cannot be re-diagnosed from this record. The
coverage loss is task-dependent (18–56 % on dev), not random (review m4), so the 124-row
common intersection is teacher-selected; this is a limitation of the comparison, not a
rerun trigger.

### M2 — exact serving command and context

The exact launch command is committed as `server-launch.sh`, byte-identical to the host
script `/ceph/dwong/qwen4_20261206/qwen4_serve2.sh` (sha256
`f2447aef74a68aa4b63a1a713ff6e20aeaf09808912e6731e1974168c60f0f2e`):

```sh
CUDA_VISIBLE_DEVICES=0 \
  /ceph/dwong/qwen4_20261206/llama-master/build4/bin/llama-server \
  -m Qwen4-35B-A3B-Q4_K_M-00001-of-00003.gguf \
  --host 127.0.0.1 --port 8080 --alias qwen4-35b-a3b \
  -c 8192 -ngl 99 --parallel 1 --jinja --reasoning off \
  --temp 0 --top-p 1 --seed 20261206
```

The effective context is **8,192** from `-c 8192`; `server2.log` independently records
`n_ctx_slot = 8192` and `n_slots = 1` at model load. The receipts' `props` lack `n_ctx`
because the driver read a top-level field while llama.cpp nests it under
`default_generation_settings`; the launch script and server log are the authoritative source
for this run, and the record now carries both.

### m7 — teacher GPU occupancy

No `gpu_lease` or occupancy record exists for the teacher runs. The server loaded at
`2026-12-06T13:49:27Z` and its log's last write is `2026-12-06T15:01:52Z`; the signed Paper C
fork released deepthought2 L40S card 0 at 13:32Z (merged `90af5eba`). The record therefore
does not claim exclusive occupancy for the teacher runs; the limitation is stated rather
than filled with a reconstructed lease.

### m1 — response-handling tests

`r1/tests/test_qwen4_kev_infer.py` now exercises the real `teacher()` path with a mocked
transport for: valid output, sum-out-of-tolerance `invalid_output`, `finish_reason=length`
truncation, a request failure, reasoning-content refusal, and valid-only token accounting.
No driver behaviour was changed for the recorded run.

## Next

Exp 2 (`compute/20261206-04`) is unblocked: the 540-row aligned teacher training set and the
accepted student package are present. Exp 3 (`compute/20261206-05`) still needs its two
proposer servers and isolation preflight before collection.
