# D.3b attempt-03 preparation — W1–W6 (9 Dec 2026, not run)

**Task ID.** `compute/20261208-01`, D.3b HOLD section (9 Dec 00:45,
`review-20261208-d3b-attempt03-claude` @ `590fa334`, NOT ACCEPTED).
**Base.** `origin/main` `f8c0680d1cb44b3ada7c181d4627c548a72f5514`;
queue `origin/coord/coordinator` `cb04bec2f`.
**Status.** Prepared, **not run**. No attempt-03 production chunk, no GPU
campaign, no proposal, no sealed-root write, no label or test read.

This branch carries the wrapper candidate and the engineering checks the
HOLD card asks for. The chunk-01 erratum and the two missing seal
manifests are on `compute-20261208-d3b-prod-launch` @ `604e92b36`.

## Result (five lines)

- **B0 diagnosis confirmed.** All 360 chunk-01 worker runs failed with
  `ImportError`/`ModuleNotFoundError: numpy._core._multiarray_umath` under
  `Python 3.10 from "/usr/bin/python3"`; the wrapper never set `PATH`, so
  `python3 train.py` resolved the system interpreter against a cp311
  overlay. The D.3a runtime driver did
  `export PATH="$(dirname "$PYTHON"):$PATH"`. Erratum and counts:
  `compute-20261208-d3b-prod-launch` @ `604e92b36`.
- **W1/W2/W3/W6 prepared in the wrapper/launcher.** Explicit start tag
  with earlier-seal verification and a `chunk_roots.json` map; campaign
  venv first on `PATH`; inherited HF cache variables unset; supervisor
  started from `env -i` with an allowlist that never passes `*TOKEN*`.
  `bash -n` passes; the wrapper diff against the rejected attempt-03
  candidate is `captures/wrapper-vs-attempt03.diff`.
- **W2 engineering check PASS.** One real `digits_mlp` worker with the
  byte-identical sealed `train.py` ran under the fixed environment:
  `rc=0`, `success=true`, interpreter
  `/data1/zli538/paperb_d3a_20261129/venv/bin/python3` (3.11.12), wall
  1.725 s. No campaign, roster entry, GPU or label/test read. The stdout
  may contain a validation metric and stays on Ada; only its SHA-256 and
  byte count are recorded.
- **W5 tokenizer check PASS.** The six pinned tokenizer snapshots under
  the chosen `HF_HOME` (`…/paperb_p4_phase2_20261206/assets/hf/hub`)
  match the issued smoke receipt file-for-file; no
  `HF_HUB_CACHE` override is needed.
- **W4 prepared, not applied.** Both a02 ledgers (tag 01 A3/digits_mlp,
  tag 02 A5/digits_mlp) are ready with `state: infrastructure_lost`,
  a sealed loss receipt and `a03` as the current attempt. They are used
  only if the coordinator/author classifies the a02 loss that way.

## W1–W6 disposition

| Item | What was prepared | Evidence | State |
|---|---|---|---|
| W1 | `D3B_START_TAG=01..14`; earlier tags verified read-only (`sha256sum -c --strict`) in this root or in `D3B_PRIOR_ROOT`, and recorded in `chunk_roots.json` with the actual root + seal; roster tags never renumbered | wrapper lines 56–59, 272–284, 330–337; `bash -n` | prepared |
| W2 | `export PATH="$(dirname "$PY"):$PATH"` before any `python3`; one real worker check | wrapper line 36; `captures/w2/`; `W2_PASS` | **PASS** |
| W3 | `unset HF_HUB_CACHE HUGGINGFACE_HUB_CACHE TRANSFORMERS_CACHE`; `HF_HOME` pinned to the P.4 assets cache | wrapper lines 74–77; W5 PASS | prepared |
| W4 | a02 loss ledgers for tags 01 and 02 (not applied) | `captures/w4/retry-ledger-0*.json` | prepared |
| W5 | Hash the six snapshots as `snapshot_tokenizers` does, compare with the smoke receipt, override only on a difference | `captures/w5/`; `W5_PASS` | **PASS** |
| W6 | `start_supervisor.sh --prepare-only` writes `env -i` allowlist launcher; logs names, never values; no `*TOKEN*`; fresh root guard | `captures/w6/`; env dry run on card 5, tmux NOT started | prepared |

## W2 details

- Source node: sealed `chunks/01-A3-digits_mlp/campaigns/digits_mlp__s6201/node/`
  (`train.py` `4c0692ba…`, `benchmark.py` `d7f2ae24…`), copied byte-equal
  and checked with `cmp`.
- Environment: `PATH=<campaign venv>/bin:$PATH`,
  `PYTHONPATH=pydeps_audit_ada:pydeps_d3b_overlay_20261208`,
  `AR_HARNESS_ROOT`, `HF_HOME`; HF cache variables unset; no
  `CUDA_VISIBLE_DEVICES`.
- Result: `rc=0`, `success=true`, `Python 3.11.12`, 1.725 s. Only
  `w2-result.json` is committed; `worker.stdout`/`worker.stderr` stay on
  Ada (stdout 41 bytes, sha256 `0a677e33…`; stderr empty).

## W4 details

- Ledger 01: `a02` loss receipt + `a03` current, chunk A3/digits_mlp.
  Ledger 02: the same for A5/digits_mlp.
- `job_id` `d3b-prod-20261208-a-a02`; `job_record_sha256`
  `534360ac85fadc98f305b4a3413369ba62dcc52410369c70c0721f37ba8725b3`
  (sealed attempt-02 `driver.log`); manifest `e3a6db2b…`.
- `receipt_sha256`: `50fbd7f4…` for tag 01 and `c74ed79c…` for tag 02. The
  files are exact `r1_d3_retry_ledger/v1` objects, but they are **not**
  installed into any launch record.

## W6 details

- `start_supervisor.sh --prepare-only 5 <UUID> <fresh-root> a03 01` on
  empty card 5 generated `supervisor_env.sh` (sha256 `2c784b1b…`) and
  `launch-env-names.txt`. It refused an existing/sealed root, checked the
  UUID/index and that the card had no compute PIDs (5 MiB used).
- The generated launcher is `exec env -i PATH=… HOME=… XDG_RUNTIME_DIR=…
  HF_HOME=… HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 …
  CUDA_VISIBLE_DEVICES=<UUID> TORCH_HOME=<run>/cache/torch
  D3B_RUN_ROOT=… D3B_ATTEMPT=a03 D3B_START_TAG=01
  D3B_SESSION=… bash <wrapper>`. It contains no `*TOKEN*` name and no
  inherited `HF_*` cache path, `CUBLAS`, `TRITON`, `CUDA_HOME` or
  `NVIDIA_VISIBLE_DEVICES`.
- One earlier dry-run shell failed on a missing redirect directory before
  the script started; it produced no job and is not counted. The recorded
  run is `-b` (`d3b-w6-supervisor-dryrun-20261209b`, journal submitted).

## Tests

| Check | Result |
|---|---|
| `bash -n` wrapper, launcher, W2 script | PASS |
| `python3 -m py_compile` W4/W5 scripts | PASS |
| W2 real worker check | `W2_PASS`, rc 0, success true |
| W5 six-tokenizer hash check | `W5_PASS`, 6/6 |
| W6 `--prepare-only` env generation | PASS, tmux not started |
| Wrapper diff vs rejected attempt-03 candidate | `captures/wrapper-vs-attempt03.diff` |
| Sealed roots touched (write) | none; only read |

No full `r1/tests` suite is claimed for this branch: it adds engineering
host-side scripts and a docs record, not paper code. The signed paper
code remains `ee80538c…`.

## What is not done

- **No attempt 03 launch.** The wrapper is a candidate for review; the
  production run still waits on the chunk-01 classification and the
  coordinator's acceptance of this wrapper.
- No chunk is replayed; chunk 01 remains invalid and chunk 02 remains the
  pre-campaign environment stop from attempt 02.
- The a02 retry ledgers are not applied to any launch record.

## Review request

Review the wrapper diff and the W1–W6 mapping against the HOLD card.
Check in particular: (a) `PATH` is set before every `python3` use;
(b) W1 never writes into an earlier run root and fails closed on a bad
seal; (c) the `env -i` allowlist has no credential/token variable and no
inherited foreign cache; (d) W4 ledgers are only templates until the
classification. An independent reviewer should reproduce W2 and W5 from
this branch on Ada (both are CPU-only and label-free).
