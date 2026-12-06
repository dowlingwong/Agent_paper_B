# Independent tier-E review: Qwen4/Kev Exp 1 forecasts and Exp 2 distillation run records

Reviewer: independent tier-E reviewer (scratch clone; committed bytes only; no host access).
Date: 6 Dec 2026. Development-only evidence (runbook §2, "Qwen4 and Kev priority experiments (6 Dec 2026)").

| | Branch | Reviewed tip |
|---|---|---|
| Exp 1 | `compute-20261206-03-qwen4-exp1-run` | `df506897b7abe044fc31ece55d8c8110c63cee05` |
| Exp 2 | `compute-20261206-04-kev-exp2-run` | `d0f581b637f30d73e2772dad469fa185f418fdf3` |

This review branch (`review-20261206-qwen4-exp12-runs`) starts at the Exp 1 tip, with the Exp 2 tip
merged in. The merge was clean: Exp 2 is based on `f43b8e6b`, and the only shared change is the
main-line `docs/r1/PLAN.md` row it inherits.

Frozen authorities checked on `main`:

- Exp 1 protocol `docs/r1/proposals/QWEN4_KEV_EXP1_PROTOCOL_20261206.md`, sha256 `d7bd9cc4…c730`. This
  matches `run-record.json`.
- Exp 1 code `r1/c3/train/qwen4_pilot.py`, sha256 `c8c8779d…4ab7`.
- Exp 2 package `docs/r1/proposals/QWEN4_KEV_EXP2_DISTILLATION_20261206.md`, sha256 `53395de0…8dcd`. This
  matches `run-record.json`.
- Exp 2 code `r1/c3/train/kev_distill_pilot.py`, sha256 `06b62af9…68c7`. It is the same at `03f9b247`,
  on `main` and at the Exp 2 tip.

**Verdict (Exp 1): ACCEPTED WITH MAJORS.** The six prediction files may go to Local scoring as
frozen. Before the record is used as the final cost/settings evidence, M1 and M2 must be corrected
in the record (text/metadata only; no rerun needed).

**Verdict (Exp 2): ACCEPTED WITH MAJORS.** The paired design was executed as packaged, and dev scoring
may proceed. Before merge, M3 must be fixed by force-adding one file.

No BLOCKING finding. I found no label or outcome leakage and no use of dev results. The frozen
model, decoding and roster pins were respected.

---

## 1. Inference driver vs the frozen protocol (Exp 1)

`r1/scripts/qwen4_kev_infer.py` (sha256 `206b0fb5…768f`) is byte-identical to the
`code.driver_sha256` value in all six receipts.

**Inputs and leakage.** The driver opens only the manifest and the `{split}.inputs.jsonl` named in it,
and checks that file against the roster manifest digest (`P.read_rows(..., record["files"][name])`) and
its row count. It never opens a targets file, and the strings `targets`, `y`, `soft` and `delta_hat`
do not appear in it.

- **Qwen4** receives `P.teacher_messages(row["prompt"])`. This is the accepted builder: system text plus the
  four projected fields (`state`, `proposal`, `question`, numbered `options`). It refuses any other
  field and any other bin order. The proposal ID, node and instance are not placed in the message; the ID
  is attached from the request side.
- **Kev** receives `DecisionPrompt(state, proposal, question, options)` built from the same projection. This
  is checked by `decision_prompt`, which rejects extra fields and reordered bins (tested).
- The prompt text comes from the accepted `prepare`. That uses `sft_data.campaign_prompts` with
  `ledger_prefix=rows[:i]` (previous trials only), `current_best_before` and the pinned tokenizer pool
  (`tokenizers=None` → `pool_tokenizers()`). It also checks replayed features against the audited table.

All arms therefore see identical pre-execution inputs, with no current-edit outcome or audit label in
them. I could not inspect the data rows themselves; they are correctly kept off the branch.

**Output contract and invalid rule.** I checked these behaviours by reading the code and with a mocked-server
probe that I ran (five rows: valid, sum 0.99, fenced JSON, `finish_reason=length`, sum 0.998):

- The driver sends exactly one request per row, with no retry loop. The default `--strict-requests` is off,
  so a request failure becomes `request_failed`; none occurred.
- `finish_reason == "length"` becomes `truncated`.
- Any non-bare array, wrong length, out-of-range or non-finite value, or sum outside ±0.001 becomes
  `invalid_output`. This goes through the accepted `P.parse_teacher`, which renormalizes once.
- A response with reasoning content aborts the whole run instead of being scored.
- Kev outputs pass through a float64 softmax of the raw pointer logits; any non-finite vector is
  recorded as `invalid_output`.

The interchange matches what `qwen4_pilot.predictions` accepts.

**Frozen settings.** Each request sets temperature 0, top-p 1, `max_tokens` 256 (CLI default and the
receipt value), seed 20261206, `stream` false and `chat_template_kwargs.enable_thinking=false`. There are
no tools and no conversation state; each request is fresh. Context 8,192 is not set by the driver: it is
a server setting (see M2). For Kev:

- BF16, SDPA, `PointerWrapper.load` and a check that the pointer temperature is 1.0. The Stage S
  `temperature.json` is in the checkpoint tree but is not read by `load`, so the separately fitted dev
  temperature is not applied, as the protocol requires.
- The checkpoint tree is verified against the manifest's `best_tree_sha256`, and every base file against
  the Phase 1 staged-weight record.

**Tests.** `/Users/wongdowling/anaconda3/bin/python3.11 -m pytest r1/tests/test_qwen4_kev_infer.py
r1/tests/test_qwen4_pilot.py r1/tests/test_kev_distill_pilot.py` on the merged branch gives
10 passed and 1 skipped (`test_kev_distill_pilot`: no torch on this Mac, as recorded at `03f9b247`).
The three new tests are thin (see m1).

## 2. Hashes, receipts, roster and model/server pins

**Exp 1:**

- `shasum -c MANIFEST.sha256` passes for all 12 files. `run-record.committed_artifacts` equals the
  manifest, and every listed file is tracked.
- In all six receipts, the recomputed `base_tree_sha256` and `checkpoint_tree_sha256` match. The
  checkpoint manifest digest equals `checkpoint_files["manifest.json"]`, and
  `base-manifest-kev08.json` equals the Kev-0.8B receipt's `base_files`.
- The checkpoints are `lr1e-05_s0/stage_s/best` (0.8B) and `lr0.0001_s0/stage_s/best` (4B), both
  seed 0.
- The GGUF part hashes in `model-sha256.txt` equal the protocol table, and the revision is `d41263c4…`. The
  llama.cpp commit `527b6712…` is consistent with the props `build_info` value `b1-527b671`. The server
  binary hash is recorded.
- The roster manifest sha256 `dd10715a…eb9b` is identical in all receipts and in the run record. The counts
  (757/181 rows, 42/21 starts) and exclusions (1,100 / 180 / 10 / 301) are consistent across the report and
  `run-record.json`.
- The receipt counts sum to the row totals (540+216+1=757; 124+56+1=181). Per-task valid counts sum
  correctly.

**Exp 2:**

- All three `fit-seed-*.json` and the run record are consistent:
  - roster `dd10715a…`
  - teacher `69620f09…`, the Exp 1 Qwen4 train file
  - checkpoint manifest `a0503eb5…` and tree `f5ffa25c…`, the same as the Exp 1 Kev-0.8B receipts
  - base manifest `71c11afc…`, the sha256 of Exp 1's committed `base-manifest-kev08.json`
  - `kl_weight` 0.5
  - the six dev prediction sha256s, which agree between `fit.json`, the run record and the report
- `shasum -c` **fails** for `gpu-lease.jsonl`, which is not committed (see M3).

**Not verifiable from committed bytes:** the roster `manifest.json` itself, including the Phase 1
`best_tree_sha256` and selected-LR binding. It is not committed (m3). The chain is enforced by the
accepted `prepare` (seal → job record → arm pin → seed-0 full checkpoint at `selected_lr`) and by the
driver's tree check. I accept that chain but could not re-derive it.

## 3. Qwen4 invalid rate: reporting, consequences and likely cause

**Honest reporting.** The rate is stated in the headline of both reports and in the caveats (28.5 % train,
31.5 % dev). The report gives per-task dev coverage, and per-task train coverage is in `run-record.json`.
The consequences are stated: the Exp 1 common intersection is 124/181 rows on 21 starts (no task lost), and the
Exp 2 training set is 540 paired rows for both arms.

The invalid rate varies widely by task:

| task | train invalid | dev invalid |
|---|---|---|
| openml_breast_w | 28/95 (29 %) | 9/16 (56 %) |
| openml_climate | 31/95 (33 %) | 13/29 (45 %) |
| tabular_mlp | 40/132 (30 %) | 7/38 (18 %) |
| digits_mlp | 22/123 (18 %) | — |
| openml_credit_approval | 40/105 (38 %) | — |

So the common intersection is a task-skewed and possibly content-selected subset; openml_breast_w keeps
7 dev rows. The record says "dominant limitation" but does not say that the loss is non-random (m4).

**Exp 2 used the same 540 rows, steps, seeds, order and selection for both arms.** I verified this
structurally and from the records:

- `_fit` builds a single `rows` list (the training IDs with a valid teacher vector) and passes it to
  `train_pair`, which loops both arms over that object.
- Before each arm, `seed_everything(seed)` is called and an identical `TrainConfig` is built. The per-seed
  `train_config_sha256` values are equal across arms (`5d1687b2…`, `bdebe5ae…`, `d496be6d…` for seeds 0, 1, 2).
- Both arms record `steps=68 = ceil(540/8)`. A direct arm on all 757 rows would have needed 95 steps.
- Final-step checkpoints are `step_0000068` for both arms. `stopped_at == total_steps` is enforced, and
  there is no early stopping or dev calibration.
- All three fits record the identical 217-ID exclusion list (216 `invalid_output` + 1 `truncated`) and
  identical `paired_by_task` counts.
- `KL_WEIGHT = 0.5` is a module constant in the accepted package (accepted at `83c52601`, 12:46 UTC). The
  fits ran 14:06–14:09 UTC, and no dev score exists anywhere in either record.

**Is the invalid rate a prompt/format artefact? Probably, at least in large part.** I am reporting this,
not fixing it.

- *Truncation at 256 tokens is not the main cause.* Only 1 row per split was `truncated`. Valid rows average
  72.6 (train) and 71.2 (dev) completion tokens, and the synthetic smoke used 73. 256 tokens is about 3.5×
  the length a valid answer needs.
- *The ±0.001 sum tolerance combined with the model's two-decimal output style is the likeliest cause.* The
  smoke shows Qwen4 writing 12 two-decimal values (`[0.02, 0.01, …, 0.10]`). With two-decimal values, any
  sum other than exactly 1.00 is at least 0.01 off, ten times the tolerance. A greedy model that
  rounds 12 probabilities independently will often total 0.99 or 1.01. Such vectors are refused, although
  after the protocol's own single renormalization they would differ from an accepted vector by at most
  about 1 %. The system prompt says "They must sum to 1" but sets no decimal precision. The protocol's smoke
  was one hand-made synthetic prompt whose answer happened to sum to exactly 1.00. It checked that a valid
  array *could* be returned, not the validity rate on realistic prompts. A label-free validity check on a
  few train inputs would have exposed the problem before the freeze.
- *Other possible causes:* markdown fences, prose around the array, or 11/13 values. All of these are refused
  by the "bare array" rule, which my probe confirmed for a fenced reply.
- *These causes cannot be told apart from the record,* because the driver keeps neither the raw response
  text nor the token usage of refused rows (M1).

Decoding was greedy and the prompts are fixed. Re-issuing the same requests for the **train** invalid IDs
only would very likely reproduce the raw texts (llama.cpp is not guaranteed bit-exact), as a label-free
diagnostic. It would not replace any frozen prediction. This is for the author/Coordinator to decide;
any parser or tolerance change is a protocol change and needs review before dev scoring.

## 4. No dev result used for fitting or selection

- **Exp 1** has no fitting step. The Kev weights are frozen Phase 1 seed-0 checkpoints, chosen by a rule
  that does not depend on dev. No dev score is computed, the dev targets stay on the data host, and scoring
  is deferred to Local after acceptance.
- **Exp 2** has a fixed configuration and KL weight, final-step selection, and dev predictions emitted only after
  each final checkpoint (`train_pair`). It started 14:06 UTC. The Qwen4 dev predictions existed by
  14:02 UTC but were not scored, and the package makes Exp 2 independent of the teacher's dev
  performance. I found no evidence of dev use.

## 5. Costs

**Exp 1 teacher:**

- (573.477 + 139.121) s = **0.19794 GPU-h**. This is plausible: about 0.76 s per row for ~72 output
  tokens on an L40S with a 3B-active MoE.
- The receipt timestamps are consistent: train 13:49:58 + 573 s, then dev starts at 13:59:33.
- Server start-up and model load, and the smoke, are outside this boundary and not disclosed (n2).

**Exp 1 Kev:** (21.462 + 39.856 + 37.163 + 98.98) s = **0.05485 GPU-h**, which includes model load. The lease
start/end times are consistent with the wall times, and no foreign process was present.

**Exp 1 tokens are misreported.** "549,892 tokens" is valid rows only (M1). Extrapolating the mean
prompt length to all rows gives roughly 557k train + 153k dev prompt tokens. That makes the true total about
0.75M or more including completions, not 0.55M.

**Exp 2:**

- The sum of the six `total_seconds` is 572.211 s = **0.15895 GPU-h**, matching the record. The leases
  (14:06:02–14:09:15, etc.) bracket each seed's two runs.
- Teacher plus students is 0.3568 GPU-h, as stated.
- Training tokens are not reported, although the package asks for them (m5).
- The "incremental" boundary is misdescribed (m6).

## 6. Manifests and committed files

- **Exp 1:** the manifest verifies. All 12 listed files are tracked, and none is git-ignored.
- **Exp 2:** `gpu-lease.jsonl` is listed in `MANIFEST.sha256` and `run-record.committed_artifacts` and cited in the
  report, but it is **not committed**: it matches the `.gitignore:49 *.jsonl` rule, so it needed `git add -f`.
  I reconstructed it from the six lease records inside the committed `fit-seed-*.json` (sorted by
  UTC, default `json.dumps`, one per line). The result hashes to exactly the listed
  `c8acdba8…a8d`, so no evidence is lost, but the committed manifest does not verify (M3).

---

## Findings

### BLOCKING

None.

### MAJOR

- **M1 (Exp 1): the cost and diagnostic record for refused teacher rows is incomplete, and the token total
  is mislabelled.**
  - In `teacher()` (lines 112–127), the `continue` for `truncated` and `invalid_output` comes before the
    usage accumulation. Prompt and completion tokens are therefore summed over valid rows only, which my
    mock probe confirmed: prompt 20 counted for 5 requests of 10.
  - REPORT.md presents 549,892 as the teacher's token cost without qualification.
  - The driver also discards the raw response text of refused rows, so the cause of the 28–31 %
    invalid rate cannot be diagnosed from the record.
  - Fix (record only): relabel the token figures as valid-row-only and give an estimate or bound for all rows.
    State that the raw refused outputs were not retained. Future runs of the driver should
    accumulate usage before classifying and keep the raw text of refused rows in a sidecar.
- **M2 (Exp 1): the exact serving command and effective server settings are not recorded.** The protocol
  says: "Compute records the exact serving build, command, effective settings and GGUF checksums before
  collection." Build, binary and GGUF hashes are present, but:
  - The `llama-server` command line (context, `--parallel`, `--jinja`, reasoning format, KV-cache type,
    GPU layers) appears nowhere.
  - The receipts' `props` lack `n_ctx`. The driver reads a top-level `n_ctx`, but llama.cpp nests it
    under `default_generation_settings`.
  - Context 8,192 and `parallel: 1` are only asserted in `run-record.json`, or come from
    `smoke-teacher.json`, whose producer is not committed.
  - Thinking-off is supported by the template's `effort == 'off'` branch, the absence of
    `reasoning_content`, and roughly 72-token completions, so I do not doubt the decoding setting. The
    record still lacks a required item.
  - Fix: commit the launch command (from the tmux history, process list or server log), or state that it
    cannot be recovered.
- **M3 (Exp 2): a listed artefact is not committed, so `shasum -c MANIFEST.sha256` fails.**
  `gpu-lease.jsonl` is git-ignored (`*.jsonl`) and was not force-added. Its content is exactly
  reproducible from the committed fit records (verified by hash), so this is a packaging defect, not
  missing evidence. Fix: `git add -f docs/r1/reports/qwen4_kev_exp2_20261206/gpu-lease.jsonl`.
- **P1 (protocol-level, reported, not counted against either record): the invalid-output rule is likely a
  format artefact that the protocol should have anticipated.** See §3. The protocol pairs a ±0.001 sum
  tolerance with no instruction on output precision, and then renormalizes anyway. Its smoke tested one
  synthetic prompt rather than the validity rate. The result is a ~30 % coverage loss, probably not at
  random:
  - The dev invalid rate ranges from 18 % to 56 % by task.
  - Exp 1 compares all arms on a teacher-selected 68.5 % subset.
  - Exp 2 compares students trained on a teacher-selected 71 % of the training roster. This preserves the
    paired comparison, but neither arm is the full-roster direct SFT.

  For the author/Coordinator: if the teacher result is to be promoted, revise the output contract and
  re-freeze it under review. Options include stating the decimal precision, a looser pre-renormalization
  tolerance such as 0.02, or an explicit allowance for fences. When Local scores, it should also report
  Kev and train-mean on the full 181 rows as a descriptive coverage sensitivity, so the cost of
  restricting to the intersection can be seen.

### MINOR

- **m1 (Exp 1): the tests for the new driver are thin.** The three tests cover `decision_prompt`
  and `_write_jsonl` only. None covers the response classification (valid, renormalized,
  `invalid_output`, `truncated`, `request_failed`, abort on reasoning content), the single-attempt
  guarantee, ID attachment, request-body settings, the Kev non-finite path, or
  `_checkpoint_tree`/`_check_base`. My mock probe confirmed the teacher behaviours, but a mocked-`_post`
  unit test should be added.
- **m2 (Exp 1): the driver ran before it was committed or reviewed.** The Kev runs ran at 13:19–13:22 UTC, and
  the driver commit `320ac06e` is 13:39 UTC. The receipted driver hash equals the committed bytes, so
  the provenance holds, but the producer had no review before execution. This review is its
  first independent check, and it comes before dev scoring.
- **m3 (Exp 1): the roster `manifest.json` is not committed, only its sha256.** It holds no label rows
  (provenance, counts, start IDs, file hashes). Committing it would let a reviewer verify the Phase 1
  `best_tree_sha256` and selected-LR binding, and the exposure counts, from committed bytes.
- **m4 (Exp 1): the transfer scope and non-random coverage loss are not stated.**
  - The report says the roster was "copied byte-identically" to deepthought2 and Ada, and also that dev targets
    stay on the data host. The protocol says to transfer only the matching input JSONL. The record should list
    which roster files went to each host.
  - The caveats should note that the Qwen4 coverage loss is task-dependent (18–56 % on dev), not
    only "high".
- **m5 (Exp 2): training tokens are not reported.** The package asks for "actual GPU-time, tokens and wall time".
- **m6 (Exp 2): the timing boundary is misdescribed and the "incremental cost" is not given as packaged.**
  - The REPORT says "`train s` excludes model construction". In `train_pair`, however, `start` is taken
    before `seed_everything` and `make()`, so `train_seconds_including_setup` *includes* model
    construction and checkpoint load.
  - Each seed always ran `direct` first, so the about 25 s/seed "direct slower" gap is very likely a
    cold-start and order effect.
  - The package asks for distill − direct by seed and in aggregate, which would be −24.8, −25.1 and −24.5 s,
    and −74.4 s in total. The run record's `incremental_direct_train_seconds` and
    `incremental_distill_train_seconds` are per-arm totals, not increments.
  - Correct the wording, and state that the sign is an artefact of the fixed arm order.
- **m7 (Exp 1): the teacher runs have no GPU occupancy or lease record.** They ran on deepthought2 L40S card 0
  after the Paper C fork released it. Unlike the Kev and Exp 2 runs, nothing shows that the card was free
  during the teacher runs, and wall-based GPU-h depends on that.

### NIT

- **n1:** The progress print in `teacher()` is skipped on refused rows because it comes after `continue`.
- **n2:** The "Total measured inference cost 0.2528 GPU-h" boundary excludes `llama-server` start-up and
  model load and the smoke. Say so next to the figure.
- **n3:** The Exp 2 `fit.json` records no code digest for `kev_distill_pilot.py`. This is package
  behaviour; byte identity rests on the Exp 1 report's statement and on the file being unchanged from
  `03f9b247` to the Exp 2 tip.
- **n4:** The chat template prepends its own system block ("Reasoning effort is set to off."), so Qwen4
  sees two system turns. This is harmless and the same for every row. Note it for the future protocol revision.

---

FINAL VERDICT (Exp1): ACCEPTED WITH MAJORS (M1, M2; record-only corrections; predictions may be scored as frozen) @ df506897b7abe044fc31ece55d8c8110c63cee05
FINAL VERDICT (Exp2): ACCEPTED WITH MAJORS (M3: force-add gpu-lease.jsonl so the manifest verifies; dev scoring may proceed) @ d0f581b637f30d73e2772dad469fa185f418fdf3
