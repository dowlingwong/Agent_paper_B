# D.3b campaign environment and launch prep: independent recheck (Claude, tier E)

**Rechecked.**
- Compute `compute-20261208-01-d3b-env-lock` @ `9613641409c0a2b5e74ecdd2c231607ebde28f0e`
  (`docs/r1/reports/d3b_env_lock_20261208/`).
- Local `local-20261208-02-d3b-parity` @ `8be8f38a047e379b7870e1ca54894b16a46f89f9`.

The prior review is `review-20261208-d3b-env-prep-claude` @ `e1982a32` (CHANGES REQUIRED: B1; M1–M2; m1–m5; n1–n2). This
branch is `8be8f38a` with `96136414` merged cleanly.

**Method.**
- I read only committed bytes, in a scratch clone. I opened no sealed payload, label, test partition or credential.
- I checked lock hashes against PyPI's published digests.
- I inspected the wheels for transformers 5.19.0, huggingface-hub 2.2.0, lightgbm 4.7.0 and scikit-learn 1.8.0 without
  running them. Each was sha256-checked first.
- I read the harness at `9bb41680` from a local clone.
- I ran the tests with `/Users/wongdowling/anaconda3/bin/python3.11`.

## Status of the prior findings

| Item | Status |
|---|---|
| B1 incomplete `--no-deps` set | **RESOLVED** |
| M1 A3 identity | **RESOLVED with disposition**: 1.11e-16 accepted; bit-exactness is not needed. The scope wording and the card wording need fixing (m6, m7). |
| M2 difference list / CPU set | **RESOLVED for the CPU set.** The difference list needs two more entries (m8). |
| m1 sidecar `PYTHONPATH` | RESOLVED |
| m2 `/proc/<pid>/environ` check | RESOLVED |
| m3 binary-only install | RESOLVED |
| m4 overlay rather than in-place | RESOLVED. The venv freeze is `4dea727f…` before and after. |
| m5 captures / `sys.path` | RESOLVED |
| n1 zero token counts | RESOLVED. Counts must now be positive. |
| n2 missing event gives a STOP | Stated in the smoke spec, step 5 |

## B1: the lock is complete for every import on the D.3b campaign path

**Evidence committed and verified.**
- `captures/freeze-campaign.txt` hashes to `4dea727f9797d727…`, the rev 7 campaign freeze, 50 lines.
- `captures/shim-listing.txt` shows the shim holds only numpy, pandas, scipy, sklearn, joblib, threadpoolctl,
  cloudpickle, dateutil and tzdata.
- The freeze and the shim together lack narwhals, filelock and tqdm. openai 3.41.0 no longer depends on tqdm.
- The freeze has httpx2/httpcore2 2.16.2, regex 2026.11.25, pyyaml 6.0.3, packaging 26.4 and typing-extensions 4.16.0.
  Each meets the floor that transformers and huggingface-hub declare.
- The new lock is `d0c167878bebf28b…`, with `requirements.in` `6a6a69e5…`. It adds the original five packages plus
  narwhals 2.29.0, filelock 4.2.4 and tqdm 4.67.3.
- Each package's hash set equals PyPI's published set exactly (2/2/6/2/17/24/2/2).
- `install-verbose-selected.txt` and `wheel-hashes.json` record the exact wheel uv selected. Every one is a
  py3-none-any wheel, an abi3 manylinux_2_17 wheel, or the lightgbm manylinux_2_28 wheel, each with its locked hash.
- `libgomp.so.1` resolves.
- All `captures/SHA256SUMS` entries verify.

**The rehearsal passed with the four unmet declared requirements absent.** Those are click, fsspec, hf-xet and typer.
- The overlay sits after the shim and both sit before the venv's site-packages.
- All 12 module origins are as expected: numpy, scipy, pandas and sklearn from the shim, the eight added packages from
  the overlay.
- `pool_tokenizers(local_files_only=True)` loaded all six snapshots.
- The A3 booster loaded and predicted.

**Static check that click, fsspec, hf-xet and typer are never imported on the paths D.3b uses.**
- The D.3b paths are: snapshot lookup with `local_files_only=True` under `HF_HUB_OFFLINE=1`, then
  `AutoTokenizer.from_pretrained` on a local path, then the tokenizer call in `count_tokens`, then LightGBM
  `Booster(model_file=…)` and `predict` on a NumPy matrix.
- **typer:** imported only in `transformers/cli/*` and `huggingface_hub/cli/*`.
- **click:** imported only in `huggingface_hub/inference/_mcp/*`.
- **fsspec:** imported only in `huggingface_hub/hf_file_system.py`. Nothing in transformers imports `HfFileSystem` or
  fsspec.
- **hf_xet:** every import is inside a function body that runs only for network transfers
  (`file_download.py:554`, `hf_api.py:14666/14888`, `utils/_xet.py:284`). `_snapshot_download` and
  `_xet_progress_reporting` import no hf_xet at module level, and offline `local_files_only` never transfers.
- **tqdm** is now installed, and tqdm progress bars need nothing further.
- If any of the four were imported anyway, the import would fail loudly. Python would raise ImportError and the run
  would stop. Behaviour could not change silently.

**D.3a-paired code is unaffected.**
- No module in the harness `src/` or in the seven T0 node `benchmark.py` files imports any of the eight packages.
  The only grep hit is sklearn's `ColumnTransformer(transformers=…)` argument.
- scikit-learn 1.8.0 refers to none of them, apart from a LightGBM-comparison helper in
  `ensemble/_hist_gradient_boosting/utils.py` that is not reached.
- `r1/c3/control.py`, `rules.py` and `prior_model.py` are byte-unchanged since the D.3a paper commit `421559da`.
- This matters because worker processes inherit `PYTHONPATH` and so will also see the overlay. The checks above show
  they never import from it.

**The rehearsal's code is effectively the reviewed code.** It ran from a checkout at `64e45a3e`. These files are
byte-identical to `8be8f38a`: `train/serialize.py`, `train/serialize_t1.py`, `arms.py`, `arms_freeze.py`,
`d3/adapter.py`, `d3_sidecar.py`, `serve.py`, `prior_model.py` and `train/metrics.py`. `d3/learned.py` differs only by
the new deployment check and preflight arguments; `load_a3` is unchanged.

## M1: 1.11e-16 is acceptable, and bit-exactness does not matter for D.3b decisions

**Result.** `a3_reproduction.json` (`db021ddb…`) covers 6,658 rows:
- 3,697 rows are bit-exact;
- the maximum absolute difference is 1.1102230246251565e-16, which is 2⁻⁵³ (one ulp for values in [0.5, 1));
- 0 rows differ by more than 1e-12.

The booster `0f54e1ae…`, the calibration `dcc60720…` and the predictions `ba72b524…` equal
`docs/r1/reports/arms_t1_20261206/MANIFEST.sha256`.

**Where the difference comes from.** The booster and calibration bytes are the frozen ones, so the prior digest is the
frozen digest. The Python version (3.13.15 versus 3.11.12) is not the cause. Last-ulp differences of this size usually
come from the host's floating-point library, such as the CPU-specific vectorised code paths behind `exp` in the
softmax and the temperature calibration.

**How A3 enters D.3b decisions.** It enters only through `TableArmPrior.moments` → `(π, μ, τ)` in two rules:
- the screen, `rules.execute`: execute iff V*(π, μ, τ, σ) ≥ g;
- the keep rule: Δ̂ > t*(μ, τ, σ).

The argmax over bins (`greedy_bin`) is used only by A6, and A6 is not entered.

**Could a threshold comparison flip?** In principle, yes. Against the fit host's numbers, a comparison flips only if
V* lies within about 1e-16 (relative) of g, or Δ̂ lies within about 1e-16 of t*. That cannot be ruled out
mathematically, but it is a measure-zero event at float64 rounding. More importantly:
- no D.3b or G7 step compares D.3b's A3 outputs or decisions with `predictions.json` or with any fit-host value;
- inside D.3b, the predictor runs deterministically on the Ada host, so all 126 A3 campaigns use one fixed function
  of the frozen artifacts;
- the gate statistics already computed from the committed predictions are not recomputed in D.3b.

Bit-exactness therefore does not bear on any D.3b decision or threshold. The right acceptance criterion is three
conditions:
1. the prior digest equals the frozen digest;
2. no row differs by more than 1e-12;
3. A3 predictions are deterministic within D.3b.

All three hold.

## M2: CPU pinning equals D.3a, and the difference list is close to complete

**CPU parity.**
- The manifest now has `route.cpu_affinity = "64-79"` and `route.cpu_lease_path = /data1/zli538/r1_locks/cpus-64-79.lock`.
  Those are the D.3a values, and `d3a_production_ada_20261129/check_records.py:73–74` asserts the same.
- The CPU lease is on FD 8 and the GPU lease on FD 9, as in the D.3a driver (`production_driver.sh:183–186`).
- D.3a set no thread-count variables; its driver has no `*_THREADS` line.
- `job_gpu.check_cpu_binding` enforces six conditions before every `exec` and every `check`:
  - the affinity is a contiguous 16-CPU range;
  - `sched_getaffinity(0)` equals that set;
  - the lease file name is `cpus-<range>.lock`;
  - FD 8 is the same file as the lease (`samestat`);
  - a non-blocking `flock` on FD 8 succeeds;
  - none of `OMP/MKL/OPENBLAS/NUMEXPR_NUM_THREADS` is set.
- The supervisor is started under `taskset` with the UUID in its environment at exec. The same
  MemoryMax=20G / MemorySwapMax=0 scope wraps the campaign, as in D.3a.
- The manifest has one CPU set, so D.3b jobs serialise on `cpus-64-79.lock`. D.3a likewise ran on one card. This is
  safe, and capacity planning should assume it.

**The difference list in the draft D.3b note.** It now lists:
- the proposer port change 8095 → 18087;
- the sidecar on port 18088;
- the binary-only overlay after the shim;
- A3 inference under Python 3.11.12 against a fit under 3.13.15.

Rev 7 §6 also lists "paper code outside the D.3b controller units" among the pins that must be byte-identical. Two more
items are needed; see m8.

## New findings in this recheck

### MINOR

- **m6. The A3 receipt's scope statement is wrong.**
  - **What was run.** The reproduction ran on all 6,658 gate-source rows. These include the held-test-split proposal
    slots; the A3 table's 61 `neg_inf` rows include 26 held-test rows (ADDENDUM m3).
  - **What the record says.** The Compute record states "no test proposal … was read". Local's card asks for
    label-free **train/dev** rows.
  - **What was not read.** No labels: `load_table_rows` refuses label keys. The A3 fit job already committed
    predictions on those rows, so no new value was produced.
  - **Fix.** Correct the record's statement. Then either (a) the coordinator disposes that the label-free features of
    the committed test-slot proposals are within existing authority, or (b) Compute re-runs the comparison restricted to
    train/dev rows. That re-run is CPU-only and takes minutes. Bind whichever receipt is admitted.
- **m7. The card and the draft-note wording conflict with the accepted result.**
  - The draft note now requires "byte-identical A3 calibrated train/dev reproduction".
  - PROTOCOL requires "max absolute difference 0", and its draft decision requires an "exact A3 reproduction receipt".
  - The receipt shows a maximum difference of 1.11e-16, so these conditions would fail as written.
  - Replace them with: frozen prior digest; no row differs by more than 1e-12; deterministic within D.3b.
  - This must be done before the author decides, because the decision line cites the receipt.
- **m8. Two entries are missing from the difference list.**
  1. **Paper code.** Between the D.3a paper commit `421559da` and `8be8f38a`, these changed: `d3/adapter.py`,
     `d3/campaign_chunk.py`, `d3/summary.py`, `d3/assemble.py`, `d3/learned.py`, `d3/job_gpu.py`,
     `d3/audit_launcher.py`, `d3_sidecar.py` and `dataset.py`.
     - All are D.3b-gated, audit-side or table-loading only. The A0/A2 path in `adapter` only creates the event store
       earlier, with no change in behaviour.
     - `control.py`, `rules.py` and `prior_model.py` are unchanged.
     - The D.3b launch code is still unwritten: `campaign_chunk` refuses stage b. The signed note should list the final
       launch commit's path-level diff against `421559da` with this classification.
  2. **Workers.** The overlay is also on worker processes' `PYTHONPATH`. They do not import from it (shown above), but
     the entry should say so.
- **m9. The rehearsal and reproduction scripts are not committed.** `a3_reproduction.json` reports
  `distinct_diffs: [0.0]` alongside max 1.11e-16 and 3,697 exact rows, and this is unexplained. Commit the scripts that
  produced `rehearsal.json` and `a3_reproduction.json` so the field meanings and the row selection can be audited.

### NIT

- **n3. Tokenizer calls are not yet exercised.** The rehearsal loaded the six tokenizers but did not call them. The
  nine-case smoke runs A5 forecasts through `D3SidecarRuleController`, which serialises with them. Its receipt should
  record one `count_tokens` result per pool tokenizer and show the serialized-prompt digest equals the P.4 serializer's.
- **n4. A zero completion-token count is now a STOP.** A charged call with 0 completion tokens stops the whole campaign;
  it no longer counts as a parse failure. D.3a P7 data shows a minimum of 113 completion tokens over 276 calls, so this
  is acceptable. It should be declared in the note.
- **n5. The sidecar shares the 16-CPU set with the workers.** This affects timing only: worker numerics follow the
  affinity size, which is unchanged. Record the sidecar's `torch.get_num_threads()` in the smoke receipt.

## Tests

- `r1/tests/test_d3*.py` plus `test_c3_sidecar.py` on the merged tree: 584 passed, 9 failed, 4 skipped.
- The 9 failures are the same as on base `5766d5a0`: `test_d3_gate_output` ×8 and
  `test_d3_hpo_runner::test_g6_default_runner_uses_the_bound_openml_cache`. They are local-environment failures.
- The new tests cover:
  - the CPU binding (lease, range, FD, thread variables, affinity);
  - `/proc` environ checks, including CPU-only processes;
  - positive token counts.
- `docs/r1/proposals/d3b_launch_prep_20261208/SHA256SUMS` verifies.
- The manifest's pins equal the `96136414` bytes:
  - lock `d0c16787…`;
  - record `d61956db…`;
  - rehearsal `b6241aed…`;
  - A3 receipt `db021ddb…`.
- The deployment pins the manifest at `f86d029a…`.

## Author decision

The environment change is a rev 7 §6 / §13 item 13 campaign-pin change, so the author must decide it. Ask the author
only after m6 and m7 are dispositioned; m8 can be completed in the signed note.

**Proposed decision (NOT yet given):**

> R1-D3B-ENV: For D.3b only, under rev 7 §6 and §13 item 13, I approve adding to the rev 7 §2 Ada campaign environment
> a separate overlay directory placed after the audit shim on the campaign `PYTHONPATH`. The overlay is installed with
> `uv pip install --target <new overlay dir> --no-deps --require-hashes --only-binary :all:` from lock
> `d0c167878bebf28b80979f18657f1c6d5ebdec22c944a4cc08560f137fc1ba06` (requirements.in
> `6a6a69e5e74676f005acdec4d714c53e80cff18dee698fc00ab71d8c4184c805`, Compute commit
> `9613641409c0a2b5e74ecdd2c231607ebde28f0e`) and contains exactly transformers 5.19.0, tokenizers 0.23.3,
> huggingface-hub 2.2.0, safetensors 0.8.0, lightgbm 4.7.0, narwhals 2.29.0, filelock 4.2.4 and tqdm 4.67.3.
> - The venv `/data1/zli538/paperb_d3a_20261129/venv` stays unmodified (freeze
>   `4dea727f9797d727a09f59cec07f199a0c2324afad9c25de76a0a8871c9930f6`).
> - The interpreter stays `89b2f5166fb529c259aedd43e5f718c60e35d58e630cb40ae6accb48fc4f961a` (Python 3.11.12).
> - The shim stays `b69a44d009d204c44f6c066b630c11a7e7ec96364f421d236fd7be76ec6c0804`, first on `PYTHONPATH`.
>
> I accept these differences from D.3a:
> - proposer port 8095 → 18087, and the P.4 sidecar on 18088;
> - A3 inference under Python 3.11.12 against its fit under 3.13.15, on the basis of receipt
>   `db021ddbb1ef7bafd50fe56d2560b30f89ae0a00d622bc24a55b9816acf9bf70` (frozen booster `0f54e1ae…` and calibration
>   `dcc60720…`; max abs diff 1.11e-16; 0 rows > 1e-12), or of its train/dev-restricted successor if the coordinator
>   requires one;
> - the overlay being visible to worker processes;
> - the listed D.3b-gated paper-code differences.
>
> D.3a's CPU set 64–79, `cpus-64-79.lock` and no thread overrides are unchanged. The post-install receipt (overlay tree
> SHA-256, unchanged venv freeze, module origins, six offline tokenizers, A3 load) is to be bound in the D.3b note
> before the same-job smoke.

FINAL VERDICT: ACCEPTED WITH MINORS (B1, M1, M2 resolved; m6–m7 to fix before the author decision, m8–m9 before the signed note) @ 8be8f38a047e379b7870e1ca54894b16a46f89f9
