# Compute 20261208-99 — A5 predict-only production **PROTOCOL STOP** (`KeyError 'sha256'`)

**for: coordinator**

**Task ID.** `compute/20261208-01` (D.3b first priority), section "AUTHORIZED (8 Dec 11:50): A5
predict-only production run — start now".

**Base.** `origin/main` `483a6f42594af3d638118c2db1be226c933b2cd0`; queue
`origin/coord/coordinator` `6c643e11de1587a05262a1cd07732ca193ef3cbb` (fetched this round; no newer
Compute card exists). Report parent `origin/coord/compute`
`82807babad079983c6c738640e65d399938e128d`.

**Delivery branch.** `compute-20261208-a5-predict-stop` @
`dd4844cab80b8006bd43b5f345f0ef257e871dad` (parent `483a6f42`, signed main).
Record: `docs/r1/reports/a5_predict_only_stop_20261208/`.
**Report branch.** `coord-compute-report-20261208-99` (this commit).

## Result (five lines)

- **STOP, protocol class.** Four admitted full-arm attempts and one fold diagnostic stopped with
  `STOP: 'sha256'` (`KeyError('sha256')`) after the model forward and before any prediction file was
  written. No `predictions.json`, `qwen-bin-logits.json` or `complete.json` exists in either the driver
  root or the production root. No prediction vector, test label or evaluation value was persisted or read.
- **Root cause is a deterministic code defect in the signed commit**, not a card, image, input or
  infrastructure failure: line 703 of `r1/scripts/htcondor/trackp_p4/p4_predict_only.py` rebinds
  `source` to `inputs["tables"]["sweep2"]`, and line 757 reads `source["sha256"]`; the sweep-2 table
  source has only `extract`, `index`, `index_sha256`, `table`, `table_sha256`. The `--dev-replay-only`
  branch skips line 703, which is why the four-arm development replay passed.
- **No retry was made.** The protocol permits attempt 2 only for an infrastructure STOP with verified
  card loss; all five receipts are `stop_class: "protocol"`, `attempt: 1`. The attempted
  `attempt-01` directories are preserved.
- **Device hours:** 0.534046 held h for the four production arms; 0.556309 h including the 0.022263 h
  fold diagnostic. The 12 h reporting line was not reached.
- **Relaunch requires a code fix and a new signed note/re-issue** with a new `code_commit`, because
  `authorize()` binds the note to `12789891` and rejects a changed checkout. The arms, inputs,
  checkpoints, kernel settings and 0.0001 tolerance are unaffected. A one-line rename fix and a
  regression-test requirement are in the record.

## Evidence and hashes

| Item | Value |
|---|---|
| run id | `trackp-p4-p2-a5-predict-20261208-a` |
| code checkout | `127898913820e203cf84acbc692bcd4817238ba7` (clean; `authorize` rc 0) |
| signed note | `docs/r1/authorizations/trackp_p4_predict_only_20261208.md`, sha256 `52e6362ba674b5ccf101bf48544044dd315682b2c5482d2b245426c3de49d2fc` |
| inputs manifest | sha256 `1447c8793cdbbfe8055330a2b03d3b3ed010fe4e4abbbaf382d7bff461cbe50f` |
| `p4_predict_only.py` | sha256 `99feab6ee636a4f6705cca68ea0860f835fcc5fdea6df99c36d6c73843487798` |
| `RECORD.md` | sha256 `6a4e7da899785b3abfe975707e3679b4ff43f7260402de5cd9787ff6f3e37cbe` |
| `REVIEW.md` | sha256 `20fb282b5b4c6d9428bc11f839ce1f344d65b64d551b5208ce64e61509e8d3ae` |
| `SHA256SUMS.txt` | sha256 `a2dbefeaab20cb1aab5dd8566a9761cdf20fafc359514e4de63258de25b65d90` (43 entries) |
| stderr stops | `1b9e92e2…` (A5), `ac2f3f52…` (kev-0.8b), `b077e367…` (qwen-0.8b), `8e8c7ed2…` (qwen-4b) |

## Tests and review

- No repository code changed; the record's `sha256sum -c SHA256SUMS.txt` passes 43/43.
- Independent review `REVIEW.md`: **FINAL VERDICT: EVIDENCE SUFFICIENT** (rechecked after the minor
  wording fixes). F1–F7 were wording/provenance matters; the record now records the stderr hashes, the
  A5-vs-control dev-replay provenance (`bd7c2189`/`561c2e51…` vs `12789891`/`1447c879…`), the fact that
  vectors were computed in memory but never persisted, the `authorize.json` schema, and the
  receipt-vs-timestamp device-hour difference. The reviewer's residual note that the measure branch
  "returns before" line 703 is an if/else skip is non-material and does not change the verdict.
- Tests run: `sha256sum -c` on the record bundle; leg `rc`, stderr and lease receipts independently
  recomputed by the reviewer. No `r1/tests` suite applies (no code change).

## What happens next

1. **Coordinator disposition.** Treat this as the pending protocol STOP under the note; do not relaunch
   the signed run. Decide whether to card the one-line fix (`source` → `table_source` at lines 703–711,
   keeping `source["sha256"]` at 757) and a regression test that exercises the production branch.
2. **Author re-issue** is required after the fix because the signed note binds `code_commit`. The run id
   can be kept or re-suffixed; a new `attempt-01` per arm is needed (the existing protocol-stop
   directories must not be reused).
3. **Freeze path.** Local's arms-frozen record cannot complete the A5-family prediction digests until
   the predict-only outputs exist. Keep it as a draft/placeholder; D.3b's same-job smoke and launch
   stay behind the freeze.
4. **Independent deliverable.** The D.3b environment receipt is separate and PASS; see the companion
   report `reports/20261208-100-d3b-env.md` (branch `compute-20261208-d3b-env` @
   `bc0231a4600e70aa2d00579cd98a011de003dbec`).

**Decided alone.** Preserved all five failed attempts instead of retrying; ran one fold diagnostic in a
separate scratch root to separate a full-arm-only fault from a common one; did not patch the signed
checkout, change the tolerance, or start a campaign.
