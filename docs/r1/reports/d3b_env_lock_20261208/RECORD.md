# Compute 20261208-01 — D.3b campaign-environment lock: 8-package overlay, frozen-venv-untouched rehearsal, A3 reproduction PASS (proposal only; no signed install)

**Task ID.** `compute/20261208-01` (D.3b first priority), follow-up to the independent
review of the environment proposal (`review-20261208-d3b-env-prep-claude` @ `e1982a32`,
CHANGES REQUIRED: B1 blocking, M1–M2 major). This record answers **B1**, **m3**, **m4**,
**m5**, and **M1**. It is **proposal only**: nothing was installed into the signed
rev 7 campaign venv or shim, and no signed file, pin or note changed.
**Base.** `origin/main` `18af12b7883d55715985f4beed33b15e8f8c2cef`; queue
`origin/coord/coordinator` `9e9f92be0edcbba1d291c458e66762873f743889`.
**Host.** `ucrtasl` / `zli538`; CPU-only rehearsal; no GPU used.
**Scratch root.** `/data1/zli538/paperb_d3b_smoke_20261208/env-lock-20261208b`.
**Stage-b addendum (8 Dec 05:40 card):** m1 ruled wording is applied to the m6 paragraph
and the reproduction-script docstring; m4 adds the P.4-interpreter import and GitHub
`ls-remote` check. Both are appended sections below.

## Result (five lines)

- **The missing-dependency list in the review was still incomplete: `tqdm` is also
  absent.** The committed pre-install freeze (`sha256 4dea727f…`, 50 lines) contains
  `httpx2`, `httpcore2`, `regex`, `packaging`, `pyyaml` and `requests`, but **not**
  `tqdm`. Without it `import transformers` fails with `ModuleNotFoundError: No module
  named 'tqdm'`. The corrected minimal set is **8** distributions: the original five
  plus `narwhals==2.29.0` (lightgbm top-level import), `filelock==4.2.4`
  (huggingface_hub import) and `tqdm==4.67.3` (transformers import).
- **New hash-pinned binary-only lock.** `requirements.in` sha256
  `6a6a69e5e74676f005acdec4d714c53e80cff18dee698fc00ab71d8c4184c805`;
  `requirements.lock` sha256
  `d0c167878bebf28b80979f18657f1c6d5ebdec22c944a4cc08560f137fc1ba06`.
  It is `--no-deps`, and the rehearsal installed with
  `--only-binary :all: --require-hashes` into a **scratch overlay**, never the signed
  venv. The 8 exact wheel filenames and sha256 values are in `captures/wheel-hashes.json`.
- **The signed rev 7 environment is byte-unchanged.** Before and after the rehearsal the
  campaign `uv pip freeze` is the same `4dea727f9797d727a09f59cec07f199a0c2324afad9c25de76a0a8871c9930f6`
  (50 lines); the interpreter is still `89b2f516…` (3.11.12) and the shim tree still
  `b69a44d0…`. `libgomp.so.1` resolves from `/lib/x86_64-linux-gnu/libgomp.so.1` for
  `lib_lightgbm.so`.
- **Rehearsal PASS with the shim first and the overlay second on `PYTHONPATH`:** all 12
  target imports succeed; all **six** staged tokenizer snapshots load with
  `pool_tokenizers(local_files_only=True)` (`laya` 50,368; each Qwen/StartLux 248,077);
  the frozen A3 booster loads with `lightgbm.Booster` and predicts a finite `(2, 12)`
  matrix whose rows sum to 1.
- **M1 PASS (first receipt, disclosure corrected):** `d3.learned.load_a3` (engineering
  A3 record, not the signed arms-frozen record) recomputes **all 6,658** committed A3
  calibrated predictions on the label-free gate-source table rows. 3,697 rows are
  bit-exact; the maximum absolute difference is `1.1102230246251565e-16`; **0** rows
  exceed `1e-12`. This is equality within float64 rounding, not a changed predictor.
  **Correction (m6, below):** those 6,658 rows include label-free held-test proposal
  features, so this receipt is a disclosed record, not the binding one. The successor
  receipt is restricted to the **3,355 train/dev rows** and passes with the same bound.

## Why the extra three packages

| Package | Version | Evidence |
|---|---|---|
| `transformers` | 5.19.0 | P.4 serializer stack / v2.2 freeze |
| `tokenizers` | 0.23.3 | same |
| `huggingface-hub` | 2.2.0 | same |
| `safetensors` | 0.8.0 | same |
| `lightgbm` | 4.7.0 | A3 run-I environment |
| `narwhals` | 2.29.0 | lightgbm 4.7.0 imports it at module top; version is the A3 fit environment |
| `filelock` | 4.2.4 | `huggingface_hub.utils._fixes` imports it; P.4/v2.2 version |
| `tqdm` | 4.67.3 | `transformers` imports it; P.4/v2.2 version |

`click`, `fsspec`, `hf-xet` and `typer` remain unmet declared requirements of
`huggingface-hub`/`transformers`; none is imported by the exercised paths. `pyyaml`,
`httpx2`, `httpcore2` and `regex` are present at or above their floors (`pyyaml` is
listed as `pyyaml` and imports as `yaml`; the audit script's name check reports it as
unmet, a false negative). The full declared-requirement audit is in
`captures/rehearsal.json`.

## Evidence

| Item | Value |
|---|---|
| Host / account | `ucrtasl` / `zli538` |
| Campaign interpreter | `/data1/zli538/paperb_d3a_20261129/venv/bin/python`, 3.11.12, `89b2f516…` |
| Audit shim | `/data1/zli538/paperb_d3a_20261129/pydeps_audit_ada`, tree `b69a44d0…` |
| Pre/post campaign freeze | `4dea727f9797d727a09f59cec07f199a0c2324afad9c25de76a0a8871c9930f6` (both) |
| `requirements.in` | `6a6a69e5e74676f005acdec4d714c53e80cff18dee698fc00ab71d8c4184c805` |
| `requirements.lock` | `d0c167878bebf28b80979f18657f1c6d5ebdec22c944a4cc08560f137fc1ba06` |
| Overlay target | scratch `…/env-lock-20261208b/overlay` (85 MB, 8 dists) |
| Install method | `uv 0.7.8`, `--target`, `--no-deps`, `--require-hashes`, `--only-binary :all:` |
| `libgomp` | `/lib/x86_64-linux-gnu/libgomp.so.1` |
| Rehearsal JSON | `captures/rehearsal.json`, sha256 `…` (see `captures/SHA256SUMS`) |
| A3 reproduction JSON | `captures/a3_reproduction.json`, sha256 `…` |
| A3 booster / calibration | `0f54e1ae…` / `dcc60720…` (match `arm_entry.json`) |
| A3 committed predictions | `predictions.json` sha256 `ba72b524…` |
| A3 targets | `sweep2` 5,012 + `g5` 1,646 rows = **6,658**; `sweep1` 4,999 is not a gate source |
| A3 result | 3,697 exact rows; max abs diff `1.1102230246251565e-16`; 0 rows > `1e-12` |
| Wheel filenames + sha256 | `captures/wheel-hashes.json` |
| `sys.path` order | repo, scratch, shim, overlay, repo, stdlib, venv `site-packages` |

The `sys.path` line above is the important m5 evidence: the shim is before the overlay
and both are before the venv's `site-packages`, so NumPy/SciPy/scikit-learn/pandas still
resolve to the shim. The exact `PYTHONPATH` string and module origins are recorded in
`captures/rehearsal.json`.

## M1 A3 reproduction detail

The rehearsal builds an **engineering** arms-frozen record containing only the A3 entry
from the committed `arm_entry.json`, points `load_a3` at the copied artifacts, and then
loads the released gate-source table rows (`load_table_rows`, which refuses label keys).
It calls the same `_CalibratedA3.predict` path (`arms.LGBMPrior` + the frozen
temperature) that D.3b will use. The A3 artifacts were copied from
`/ceph/srv/dwong/paperb/arms_t1_20261206/a3/A3` and hash-checked against the record.

This deliberately does **not** bind the signed arms-frozen record — that record does not
exist yet, and the coordinator/Local own it. The check answers the review's M1 question:
the Python 3.13.15 → 3.11.12 difference does not change the A3 predictor.

## Correction — m6 train/dev-only successor receipt; m9 scripts

**Correction base.** `origin/main` `18af12b7883d55715985f4beed33b15e8f8c2cef`; queue
`origin/coord/coordinator` `685a13030a0d577a6ad60b9d40ebaf1ff27b03da` (m6 ruling).

**m6.** The first M1 receipt above covered all 6,658 gate-source rows. Those rows include
label-free proposal features of held-test instances, so the record's earlier wording that
"no test proposal was read" was wrong. **Stage-b m1 ruled wording (verbatim): "scored
train/dev only; the feature tables were loaded in full, as in the A3 fit; no labels
read".** No label or evaluation value was read, and the A3
values compared were already committed by the A3 fit; the coordinator ruled that this
does not extend authority. The 6,658-row receipt stays on the record as a **disclosure**,
but it is not used for binding. The successor receipt below restricts the same
`_CalibratedA3.predict` comparison to the P3 **train and dev** instances only.

| Item | Value |
|---|---|
| Script | `a3_reproduce_traindev.py`, sha256 `8811c08f37e1f6a87bbc385687bcc17c3e4ec18e51a0ffe77d8c16988d7e2b9a` (m1 docstring wording; the earlier `ceb28bde…` bytes produced the receipt captured below and differ only in the docstring) |
| Receipt | `captures/a3_reproduction_traindev.json`, sha256 `7a97751e2c82c61e177e20b764cb79f302b31350fb1595d734e46bcfe192b3dc` |
| stderr | `captures/a3_reproduction_traindev.err`, empty (`e3b0c442…`) |
| Interpreter / overlay | campaign 3.11.12, shim first then the scratch 8-package overlay, `libgomp` as in the rehearsal |
| Split file | `r1/c3/splits/c3_p3_split_v2.json`, sha256 `4dd46796e50ec188b5f89ebc8f4c04e6ab60a5056f124538936dd1bb5d6ae53a` (v2: the four expansion nodes need its T1 block; the original T0/T1 entries are byte-identical to v1) |
| All gate-source rows | 6,658: train 2,249, dev 1,106, test 3,303 |
| Successor targets | **3,355** (train + dev) |
| Exact rows | **1,839** |
| Max absolute difference | `1.1102230246251565e-16` |
| Rows > `1e-12` | **0** |
| Nonzero rows | 1,516 (min nonzero `1.0842021724855044e-19`, max `1.1102230246251565e-16`) |

**`distinct_diffs: [0.0]` (m9).** The field is the sorted set of each row's maximum
absolute difference, originally rounded to 15 decimal places. Every difference is at or
below `1.11e-16`, so all of them collapse to `0.0` at that precision and the field cannot
distinguish an exact row from a sub-`1e-15` row. That is why it prints a single `0.0`
even though 1,516 of 3,355 rows are not bit-exact. The successor receipt now also prints
the unrounded set (`distinct_diffs`), the 15-decimal set
(`distinct_diffs_rounded15`), and `n_nonzero_rows` / `min_nonzero_diff` /
`max_nonzero_diff`, so the distinction is explicit.

**m9 scripts.** The rehearsal and both reproduction scripts are committed beside this
record: `rehearse_overlay.py` (`2dcf3f174da65916d2c06aa5a451840454aacc083057bf08870ef076393bb17c`),
`a3_reproduce.py` (`e3a9ad46dd416d8fad78562e9709e5d8326b099f45c3f37945fc45c6bcaa7584`)
and `a3_reproduce_traindev.py` (`8811c08f…`; the captured receipt was produced by the
earlier `ceb28bde…` bytes, which differ only in the m1 docstring wording). They are the exact bytes that produced the
captured JSON on Ada.

**n5.** The sidecar `torch.get_num_threads()` value belongs to the official same-job
smoke, which has not run; it stays an open acceptance item for that smoke and is not
claimed here.

## Stage-b m4 — P.4 sidecar interpreter import and GitHub reachability

**m4 (8 Dec 05:40 card item).** Under the bound P.4 interpreter, with `AR_HARNESS_ROOT`
set, `-m r1.c3.d3.learned` resolves and imports the D.3b learned module; the launch
gate's `git ls-remote` to GitHub also succeeds from `ucrtasl`.

| Item | Value |
|---|---|
| Code checkout | `ee04e1b968bc98f2339c883d0244a972f2e58f25` (`Gate the stage-b A3 and A5 entry on exact published authority`) in `/data1/zli538/paperb_d3b_stageb_20261208/code-ee04e1b9` |
| Interpreter | `/data1/zli538/paperb_p4_20261127/venv/bin/python` → `/data1/zli538/paperb_p4_20261127/uvpython/cpython-3.12.10-linux-x86_64-gnu/bin/python3.12` |
| Interpreter sha256 | `8a652c48c5e74e4d635e9d8d37bb075dab25c336c6b14223b7eb2e3be52171e9` (symlink and resolved binary) |
| Python / torch / transformers | `3.12.10` / `2.6.0+cu124` / `5.19.0` |
| lightgbm / numpy | `4.7.0` / `2.4.4` |
| `AR_HARNESS_ROOT` | `/data1/zli538/paperb_p4_20261127/harness` |
| `python -m r1.c3.d3.learned --help` | rc `0`; module argparse usage printed, stderr empty |
| Import introspection | rc `0`; `r1.c3.d3.learned.__file__` is the checkout's `r1/c3/d3/learned.py`; stderr empty |
| `git ls-remote https://github.com/dowlingwong/Agent_paper_B.git refs/heads/main` | rc `0`; `18af12b7883d55715985f4beed33b15e8f8c2cef refs/heads/main` |

Captures: `captures/stageb-m4/` (`import.json`, `import.{rc,err}`, `m-help.{out,err,rc}`,
`interpreter.sha256`, `code-head.txt`, `git-ls-remote.txt`); hashes in
`captures/SHA256SUMS`.

Reading: the sidecar's P.4 interpreter (3.12.10) can import the D.3b learned module that
the campaign (`3.11.12`) will use, with the harness root visible; the launch gate's
GitHub `ls-remote` works from the same host. This is an import/reachability check only —
no model, tokenizer, GPU or campaign was started.

## What is still required before the author is asked

1. Independent review of **this revised lock and receipt** (candidate branch
   `compute-20261208-01-d3b-env-lock`). The previous review's B1 is answered; M1 is
   answered; M2 (ports/CPU affinity/Python difference listed in the D.3b note) is a
   Local/coordinator note item, not an environment-install item.
2. The author's Level 2 decision on the campaign-pin change under rev 7 §6/§13 item 13,
   ideally as the review's proposed `R1-D3B-ENV` text with the new lock sha256.
3. Local re-pins the lock/manifest; a separately reviewed application unit installs it
   into the chosen target (the recommended **separate overlay after the shim**, which
   this rehearsal exercised) and records the post-install freeze.
4. The official nine-case same-job smoke still waits for the arms-frozen record and the
   A5 predict-only signature; this record does not start it.

## Tests and review

- No repository code, spec, pin, note or signed file changed. No `r1/tests` suite was run:
  there is no code diff. The rehearsal runs the actual `r1.c3.train.serialize`,
  `r1.c3.arms_freeze` and `r1.c3.d3.learned` code under the D.3b interpreter.
- **Stage-b m1:** the ruled wording is now verbatim in the m6 paragraph above and in the
  `a3_reproduce_traindev.py` docstring; the script's only change is that docstring, and
  the captured receipt still corresponds to the earlier bytes (difference disclosed).
- **Stage-b m4:** the import/reachability check above ran on `ucrtasl` (CPU only); it
  imported the module and performed one `git ls-remote`, starting no model or campaign.
- No GPU, no label or evaluation value was read. The table copies are label-free
  proposals; the A3 outputs are the committed predictions, not labels. The first M1
  receipt did read label-free held-test proposal features (m6 correction above); the
  successor receipt is train/dev-only and is the one intended for binding.
- Independent review: **pending** on the revised lock. The m6 train/dev-only receipt is
  a correction the coordinator requested; Compute claims no verdict.

## Idle, running, blocked

- Running (ours): none.
- Idle: Ada cards 0–7, TASL-2, TASL-7, deepthought CPU.
- Blocked: the author's campaign-pin decision; Local's re-pin; the arms-frozen record;
  the official same-job smoke; the A5 predict-only signature.

## Decided alone

Added `tqdm` after the import rehearsal proved the review's list incomplete; added
`filelock` and `narwhals` as required imports; used a scratch `--target` overlay and
never touched the signed venv; copied the frozen A3 artifacts and label-free table rows
to Ada for M1; created an engineering-only A3 record to exercise `load_a3`; did not
install into the signed environment, change a pin, or open a test partition.
