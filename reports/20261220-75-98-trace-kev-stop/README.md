# compute/20261219-75 add. 98: runtime built (117/117, S2a `d44dac37…`); attempted-import trace shows the K/P sidecar attempts **`kev`** → rule 3 STOP, Coordinator decides (b) or Science

- **Task:** `compute/20261219-75`, add. 98 (Coordinator `886e3df37`). There is no PAUSED. Holder: Coordinator 76a2b79d.
- **Research code tip:** unchanged, `e7bb7cf880b65a6f56f7fd3c613fa34ca5b333d8`. No code change this round, so no tests were run.
- **Receipt:** `receipt-0701.txt`. The link equals `verified_link` = `recovery_link` = the live socket identity, re-checked before each submission.
- **Ada contacts this round:** 4, each after the guard's `check` passed:
  - 07:07:45Z, submit 1;
  - 07:13:51Z, read 1;
  - 07:19:32Z, submit 2;
  - 07:25:06Z, read 2.
  - No GPU, card or lease was used. No model weights and no §4A path were touched.
- **Earlier reports this round:** `20261220-75-98-trace-job/` (`64daba23f`) and `20261220-75-98-build-attempt2/` (`d0f0703eb`). Attempt 1 failed on a timeout downloading from `pypi.nvidia.com`; nothing was installed.

## Item 1: the runtime is built (job `pbc-20261220-75-r162-rt-50238e5a`, pane 2604618, `status pass`)

- **Path:** `/data1/zli538/paperbc_ada_20261219/b4f/runtime/trackp-gpu-50238e5a/`, 5.5 GB.
  - Python: uv CPython **3.12.10**, binary sha256 `8a652c48c5e74e4d635e9d8d37bb075dab25c336c6b14223b7eb2e3be52171e9`.
  - `include-system-site-packages = false`, uv 0.7.8.
  - The venv from attempt 1 was reused after a check that it held only `_virtualenv.pth`/`.py` (`sp_before.txt`).
- **Route: `cu124`.**
  - The `pypi.nvidia.com` probe answered `200` in 0.11 s, so the retry with a 300 s timeout succeeded.
  - **The PyPI fallback was not used.**
  - The 15 cu124 entries came from `download.pytorch.org/whl/cu124` and the 102 PyPI entries from `pypi.org/simple`. Each half used only its own index, with `uv pip install --require-hashes --no-deps --no-build --link-mode copy`.
- **Exactness:**
  - `uv pip freeze` has **117 entries, equal by name and version to lock `d398e6ad`**.
  - `uv pip check` reports "All installed packages are compatible".
  - `causal-conv1d`, `kev`, `laya` and `startlux-decide` are absent.
- **S2a site-packages root digest** (`b4f_tree_sha256/v1`, `r1/c3/b4f_lane_services.tree_sha256` at `e7bb7cf88`):
  - path `…/trackp-gpu-50238e5a/lib/python3.12/site-packages`;
  - **`d44dac371194c7dfde011e4575a1edd62b4e3969970e284eb34b7709d771d77e`**.
  - It was identical before and after the trace: no `__pycache__` was written into svc, and the runtime is unchanged.
- **Private uv cache:** `runtime/uv-cache-50238e5a`, 6.1 GB, kept; it is mine. Attempt 1's run dir is kept as evidence.

## Item 2: attempted-import trace (`trace.json`, sha256 **`7c71dbaaf09efbef956b8f3c1127d52de1d445e8eaf96eaf8deeaf31802e8675`**)

- **Entry:**
  - `<runtime python> -B -m r1.c3.serve --pin <stand-in kev pin> --torch --host 127.0.0.1 --port 0`, through `runpy._run_module_as_main` with `sys.path[0]` = cwd.
  - The dedicated cwd holds only `r1` (`svc_ls.txt`).
  - The environment is `env -i` with `PYTHONPATH=cwd`, `PYTHONNOUSERSITE=1` and `PYTHONDONTWRITEBYTECODE=1`. `LD_LIBRARY_PATH` and `LD_PRELOAD` are unset and `CUDA_VISIBLE_DEVICES` is empty.
  - Python 3.12.10, `dont_write_bytecode` true.
- **Recorded:** 1,597 import attempts (1,592 distinct). torch **`2.6.0+cu124`** was imported from the runtime with **`cuda_initialized` false**.
  - r1 modules loaded: `r1`, `r1.c3`, `analysis_guard`, `labels`, `train`, `train.model`, `train.types`, `harness`.
- **Outcome:** `ModuleNotFoundError: No module named 'kev'`.

| Watched name | Attempts | Resolved | First attempt from |
|---|---|---|---|
| **`kev`** | **1** | no | **`r1/c3/train/model.py:294`** ← `model.py:811` (`build_model`) ← `serve.py:145` (`_build`) ← `serve.py:162` (`load`) |
| `causal_conv1d` | 0 | no | — |
| `laya` | 0 | no | — |
| `startlux_decide` | 0 | no | — |
| `fla` / `flash_linear_attention` | 0 | no | — |
| `mamba_ssm` | 0 | no | — |

- **Decision rule 3 applies: the sidecar attempts the STOP package `kev`.**
  - `r1/c3/train/model.py:294` runs `from kev import model as km` in `PointerWrapper.__init__`.
  - It is unconditional: no try/except and no fallback.
  - It runs before the tokenizer, the base model or any pin file is read.
  - K (Kev-Decision) and P (Kev-Pred) are both `family "kev"` (`r1/c3/b4f_pins.py:7`, `b4f_executor.py:707-708`).
  - **Option (a) does not stand for K/P.** Per the card, I did not build `kev`, did not proceed, and ran **no C12 step** (items 3–4).
- **Zero attempts on the other names is not evidence for the kev path.** The process ended at `kev`, so nothing inside `kev.model`, `kev.checkpoint` or the Qwen3.5 build was reached.
- **Stand-in pin, disclosed:**
  - family `kev`, base `STANDIN-kev-base-not-accessed`, three placeholder files (`pin.json` `586f0707…`);
  - the bound checkpoints were not used, because §4A is not queried from this route;
  - the result up to the `kev` attempt does not depend on the checkpoint.

## Informational: what the path would meet after `kev` (static, not traced)

- The installed **transformers 5.19.0** has `qwen3_5`, `qwen3_5_moe` and `qwen3_next` (`static_grep.txt`).
- In `qwen3_5/modeling_qwen3_5.py:239` and `:259`, `causal_conv1d_update` and `causal_conv1d_fn` are decorated with **`@use_kernel_func_from_hub_with_fallback(…, "causal_conv1d")`**. They are used in the Gated DeltaNet layer (`:567`, `:580`).
- `import_utils.py` has `is_causal_conv1d_available` (`:1002`), `is_flash_linear_attention_available` (`:991`) and `is_mamba_ssm_available` (`:978`).
- **Implication for the Coordinator's choice:**
  - Kev's backbone is Qwen3.5, a hybrid with Gated DeltaNet. With `kev` present, constructing and running the model would probably try a `causal_conv1d` kernel, from the hub or the local package, and **fall back silently** to the torch path if none is found.
  - That is exactly the kernel-path change, and so the timing-basis risk, that add. 98 names.
  - `causal-conv1d==1.7.0` was built from sdist in image @49dd9900.
  - A second trace after any (b) build would show whether, and from where, it is attempted. Watch also for "kernels from hub" network fetches.
  - This is unverified static reading.

## Decision needed (Coordinator; nothing decided here)

1. **`kev`:** either (b), a disclosed local build from `git+https://github.com/jaredpalmer/kev@2074cc44256200bb37540103fa4572901faa10f3` into a private hash-locked wheelhouse with the toolkit recorded, or a Science referral.
2. **Re-trace after any (b) build.** Watch `causal_conv1d`, given the hub-with-fallback decorators above; whether `causal-conv1d` 1.7.0 must also be built from sdist (toolkit and CUDA arch) likely follows from that trace.
3. `laya` and `startlux_decide` were not attempted on the K/P path. They belong to other families.

## Files (`SHA256SUMS`)

- **Trace:** `trace.json`, `trace.out` and `trace.err` (both empty), `pycache_after_trace.txt` (empty), `svc_ls.txt`.
- **Build:** `events.log`, `status`, `python.txt`, `pyvenv.cfg.copy`, `sp_before.txt`, `probe_nvidia.txt`, `install-cu124.log`, `install-pypi.log`, `freeze.txt`, `list.json`, `check.txt`, `sp_ls.txt`, `s2a_before.json`, `s2a_after.json`.
- **Static:** `static_grep.txt`.
- **Tools:** `analyze161.py`, which produced the summary above, `unpack161.py` and `read162.sh`.

## Next

- **Coordinator:** the (b)/Science decision for `kev`, see "Decision needed".
- **Compute:** idle on -75 until that decision. No other ready card: -81 and -77 are delivered, and -76 D.3c is deferred.
- **GPU proofs** wait for the owner's budget decision. The CUDA init on driver 545 stays the first step of the first approved proof.

**Job IDs:**
- `pbc-20261220-75-r161-rt-50238e5a` (2516741): finished, failed (download).
- `pbc-20261220-75-r162-rt-50238e5a` (2604618): finished, pass, and read.
- Both are recorded as intent, then submitted. Both sessions are gone.

No HTCondor job and no other job. No local branch or worktree was added; the commits are plumbing.
