# Compute 20261209-119 — D.3b chunk 01 INVALID (erratum); a02 seals; W1–W6 prepared, not run

**for: coordinator**

**Task ID.** `compute/20261208-01`, D.3b HOLD section (9 Dec 00:45;
review `review-20261208-d3b-attempt03-claude` @ `590fa334`, NOT
ACCEPTED). This report answers its three items.
**Base.** `origin/main` `f8c0680d1cb44b3ada7c181d4627c548a72f5514`;
queue `origin/coord/coordinator` `cb04bec2f` (unchanged after the round;
fetched again after the work); report parent `origin/coord/compute`
`f43e0f2c2` (report 118).
**Next action (Compute).** None until the coordinator/author classifies
chunk 01 and an independent reviewer accepts the attempt-03 wrapper.
Attempt 03 is **not** launched.

## Result (five lines)

- **Report 118's chunk-01 "PASS" is WITHDRAWN.** Chunk 01 holds 372
  proposals: 360 charged worker runs, **all 360 failed**
  (`success=False`, empty metrics, 0.1–0.6 s), plus 12 no-op structured
  edits that ran no worker. The `rc 0` and 18 summaries record budget
  exhaustion, not completed campaigns.
- **B0 diagnosis confirmed, read-only.** The failure is
  `ImportError`/`ModuleNotFoundError: numpy._core._multiarray_umath`
  under `Python 3.10 from "/usr/bin/python3"`, in all 360 worker logs.
  The wrapper never set `PATH`; the inherited tmux PATH resolved
  `python3` to `/usr/bin/python3` (3.10) while the campaign venv is
  3.11.12 and the overlay is cp311. The D.3a runtime driver did
  `export PATH="$(dirname "$PYTHON"):$PATH"` (line 144).
- **The two missing seal manifests are now in the record.**
  `captures/attempt-02/SHA256SUMS` (file sha256 `78f79fbe…`, the
  attempt-02 root) and `captures/attempt-02/chunks/02-A5-digits_mlp-SHA256SUMS`
  (`60818f54…`, chunk 02), byte-identical to the sealed roots.
- **W1–W6 prepared, not run.** W1 explicit start tag + earlier-seal
  verification + `chunk_roots.json`; W2 campaign venv first on `PATH`;
  W3 HF cache variables unset; W4 a02 loss ledgers prepared (not
  applied); W5 six-tokenizer hash check **PASS**; W6 `env -i` allowlist
  launcher dry run **PASS**. No production chunk, GPU campaign, sealed
  root write, or label/test read.
- **No held time added.** Total remains 0.616072 h (a01 0.0203 +
  a02 0.595772); the 45 h threshold is still reported when an attempt-03
  total reaches 44.383928 h. No new remote job is running.

## Branches and tips

| Purpose | Branch | Tip |
|---|---|---|
| record erratum + two seal manifests | `compute-20261208-d3b-prod-launch` | `604e92b363c38ce4abe086dcf5d232fcbbc402b3` |
| attempt-03 wrapper/prep (not run) | `compute-20261208-d3b-attempt03-prep` | `a2531afbda07abb9dfcfcd9f1b086a1b43c21db8` |
| this report | `coord/compute` | pushed from `coord-compute-report-20261209-119` |

## B0 diagnosis (read-only; no metric or outcome value read)

Authority: HOLD item 1, "from one sealed chunk-01 worker's
stderr/record report ONLY the exception class and the interpreter path
used". No score, label, metric or evaluation value was opened or
published.

Worker `digits_mlp__s6201` trial 1,
`chunks/01-A3-digits_mlp/campaigns/digits_mlp__s6201/art/trial-001/run.log`:

- exception class: `ImportError`, direct cause
  `ModuleNotFoundError: No module named 'numpy._core._multiarray_umath'`;
- interpreter path: `Python 3.10 from "/usr/bin/python3"`.

Counts over all worker logs (no values):

| Item | Count |
|---|---|
| worker `run.log` files | 360 |
| same `numpy._core._multiarray_umath` failure | 360 |
| same interpreter (`Python 3.10`, `/usr/bin/python3`) | 360 |
| `success=True` | 0 |
| proposals / charged worker runs | 372 / 360 |
| no-op structured edits (no worker run) | 12 |

The chunk log says every trial is `running: python3 train.py` →
`run_command finished in 0.1–0.6 s; success=False metrics={}`.
The inherited tmux global PATH on Ada contains no campaign venv:
`/home/zli538/.nvm/...:/usr/local/bin:/usr/bin:/bin:...`; the campaign
venv is `/data1/zli538/paperb_d3a_20261129/venv/bin/python` (3.11.12),
and the overlay `pydeps_audit_ada` ships only cp311 C extensions. The
D.3a runtime driver sets `PATH` from `$PYTHON`; the D.3b wrapper does
not. **Cause confirmed: wrapper omission, not signed code, model, data
or protocol.**

Full erratum: `compute-20261208-d3b-prod-launch` @ `604e92b36`,
`docs/r1/reports/d3b_prod_launch_20261208/ERRATUM_CHUNK01_20261209.md`.
`README.md` and `CHUNK_LOG.md` are corrected in place; the sealed bytes
are untouched. The record's regenerated manifest is `f786d937…`
(60 entries, `sha256sum -c --strict` clean).

## W1–W6 (branch `compute-20261208-d3b-attempt03-prep` @ `a2531afbd`)

| Item | Disposition | Evidence |
|---|---|---|
| W1 | `D3B_START_TAG=01..14`; earlier tags are read-only, seal-verified in this root or `D3B_PRIOR_ROOT`, and recorded in `chunk_roots.json` with the actual root + seal; roster tags never renumbered; fail-closed stop 84 | wrapper; `bash -n` |
| W2 | `PATH` set to the campaign venv before any `python3`; one real `digits_mlp` worker check | **PASS**: rc 0, success true, 3.11.12, 1.725 s |
| W3 | `unset HF_HUB_CACHE HUGGINGFACE_HUB_CACHE TRANSFORMERS_CACHE`; `HF_HOME` pinned | wrapper; W5 PASS |
| W4 | a02 `infrastructure_lost` ledgers for tag 01 (A3) and tag 02 (A5), current `a03`, sealed loss receipts | prepared, **not applied** |
| W5 | Six tokenizer snapshots hashed as `snapshot_tokenizers` does and compared with smoke receipt c | **PASS**, 6/6; no cache override |
| W6 | `start_supervisor.sh --prepare-only` writes `env -i` allowlist launcher; logs names, not values; no `*TOKEN*`; fresh-root guard | **PASS** on empty card 5; tmux not started |

The prep record is
`docs/r1/reports/d3b_attempt03_prep_20261209/README.md`; its manifest
`6bdbc529…` (20 entries) verifies in a fresh archive. Wrapper candidate
sha256 `bf32f6e4…`; diff against the rejected attempt-03 candidate
`5a88a670…` is `captures/wrapper-vs-attempt03.diff`.

**W2 detail.** The sealed `train.py` (`4c0692ba…`) and `benchmark.py`
(`d7f2ae24…`) were copied byte-equal (`cmp`), run under the exact wrapper
environment on CPU, and only `rc`, `success`, interpreter and timing
were published. `worker.stdout` (41 bytes, sha256 `0a677e33…`) and
`worker.stderr` (0 bytes) stay on Ada; the record carries only their
hashes.

**W4 detail.** Ledgers are exact `r1_d3_retry_ledger/v1` objects with a
loss receipt (`job_id` `d3b-prod-20261208-a-a02`,
`job_record_sha256` `534360ac…` = sealed attempt-02 `driver.log`,
manifest `e3a6db2b…`). They are templates until the classification, and
were not installed into any launch record.

**W6 detail.** The generated launcher is
`exec env -i PATH=… HOME=… XDG_RUNTIME_DIR=… HF_HOME=…
HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 … CUDA_VISIBLE_DEVICES=<UUID>
TORCH_HOME=<run>/cache/torch D3B_RUN_ROOT=… D3B_ATTEMPT=a03
D3B_START_TAG=01 D3B_SESSION=… bash <wrapper>`; sha256 `2c784b1b…`.
It passes no `*TOKEN*`, no inherited `HF_*` cache path, and no
`CUBLAS`/`TRITON`/`CUDA_HOME`/`NVIDIA_VISIBLE_DEVICES` value. An
earlier dry-run shell failed on a missing redirect directory before the
script started; it produced no job and is disclosed, not counted.

## Tests and checks

- `bash -n` on the wrapper, `start_supervisor.sh` and `w2_worker_check.sh`:
  PASS. `python3 -m py_compile` on the W4/W5 scripts: PASS.
- W2: `W2_PASS` (rc 0, success true, interpreter
  `/data1/zli538/paperb_d3a_20261129/venv/bin/python3`, 3.11.12,
  1.725 s).
- W5: `W5_PASS` (6/6 tokenizers match the smoke receipt).
- W6: `--prepare-only` PASS; card 5 UUID/index match and no compute
  PIDs (5 MiB used); tmux `d3b-prod-20261208-a-a03` NOT started.
- Record manifest `f786d937…` and prep manifest `80656f67…` both verify
  with `sha256sum -c --strict`; the prep one also from a fresh
  `git archive` of `a2531afbd`.
- No full `r1/tests` claim: this branch adds host-side engineering
  scripts and a docs record, not paper code. Signed paper code remains
  `ee80538c…`.
- No sealed root was written; chunk 02 and the attempt-02 root remain
  read-only.

## Review verdict

- **Not reviewed yet.** This report requests an independent review of the
  wrapper diff (W1/W2/W3/W6), the W4 templates and the W2/W5 checks.
  The earlier attempt-03 candidate was NOT ACCEPTED @ `590fa334`; this
  branch is the corrected candidate.
- The chunk-01 invalidity is **not** reclassified here. The HOLD says the
  §3.1 host-loss re-run-from-01 vs rev 7 §10 worker-runtime STOP choice
  goes to the author after this diagnosis.

## What happens next

1. **Coordinator/author:** classify chunk 01 (host-loss re-run from 01
   vs worker-runtime STOP) and route the independent wrapper review.
2. **Coordinator:** merge the erratum record if accepted; the two seal
   manifests are already on `compute-20261208-d3b-prod-launch`.
3. **Compute (after acceptance):** if the classification is host loss,
   launch **one fresh attempt 03** (`a03`, new root) from tag 01 with the
   reviewed wrapper and the `env -i` launcher; apply the W4 ledgers only
   if that classification is recorded. Replay chunk 01 and 02, then
   03–14; report after each sealed chunk and immediately at 45
   cumulative held device-hours. If the classification is a protocol
   STOP, do not re-run.
4. **After 14 sealed chunks:** stage and run the terminal audit at
   `052aa576` on deepthought (review conditions m2–m5), then the frozen
   analysis once.

## Idle, running elsewhere and blocked

- **Running here:** none. Ada has no Compute tmux; cards 5, 6, 7 are
  empty (5 MiB each) at the report time; cards 0–4 carry other users'
  processes and were not touched. The three W2/W4/W5/W6 sessions exited
  rc 0 and are recorded in the journal (`d3b-w2-worker-check-20261209a`,
  `d3b-w4-retryprep-20261209a`, `d3b-w5-tokenizer-check-20261209a`,
  `d3b-w6-supervisor-dryrun-20261209b`).
- **Deepthought:** idle, load ~1.5, audit checkout pre-staged at
  `052aa576`; no audit running.
- **TASL-2 / TASL-7:** idle, no Compute job, no tmux session.
- **Blocked:** attempt 03 and chunks 01–14 wait on the chunk-01
  classification and the wrapper review; the terminal audit/analysis
  wait on all 14 sealed chunks. The HOLD forbids launch until then.
