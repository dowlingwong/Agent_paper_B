# compute/20261219-75 add. 98 items 1–2: Ada job submitted (runtime build + attempted-import trace); static finding: the K/P sidecar imports `kev` unconditionally

- **Task:** `compute/20261219-75`, add. 98 (Coordinator `886e3df37`). There is no PAUSED. Holder: Coordinator 76a2b79d.
- **Research code tip:** unchanged, `e7bb7cf880b65a6f56f7fd3c613fa34ca5b333d8`.
- **Receipt:** Coordinator `receipt-0701.txt` (read 07:01:52Z, `issues []`, phase work). Its link equals `round.json` `verified_link` = `recovery_link` = the live socket identity `16777233:350220246:1797724581403847707`, re-checked at 07:07Z just before the intent.
- **Ada contacts this round:** 1, the submit at 07:07:45Z. The spacing guard reported 488 s since the 06:59:19Z stamp. No GPU, card or lease was used, and the job touches no model weights and no §4A path.

## Job

- **tmux `pbc-20261220-75-r161-rt-50238e5a`**, pane PID **2516741**, on ada_server, started 07:07:51Z.
  - The journal holds the intent, recorded before submission, and then the submitted record with `remote_id` `tmux:pbc-20261220-75-r161-rt-50238e5a 2516741`.
  - Run dir: `/data1/zli538/paperbc_ada_20261219/b4f/pbc-20261220-75-r161-rt-50238e5a/`.
  - The launch refuses if the run dir, `runtime/trackp-gpu-50238e5a`, `runtime/uv-cache-50238e5a` or the session already exists.
- **Bundle:**
  - `deploy.tgz` sha256 `b2ed634b9b9aba7fa54a3c516b826be81897236525d799589ee48b871c263f2e`, 867 files, checked on Ada before extraction.
  - `manifest` `5551c468…`.
  - `rt.sh` `ec6b3c09…` and `trace_imports.py` `44127c97…`.
  - The `r1/` tree at `e7bb7cf88` (`git archive`).
  - The stand-in pin `pin.json` `586f0707…`.
- **Item 1, the build:**
  - New `b4f/runtime/trackp-gpu-50238e5a` on uv CPython 3.12.10 (`uv venv`, so pip is not seeded), with a private uv cache `runtime/uv-cache-50238e5a` and copy links.
  - Lock `d398e6ad` (117 entries) is split by the source index recorded in `lock_sources.json` (`476eaa2f…`), using `split_lock.py`:
    - `lock-cu124.txt` `7169dac0…`: 15 entries, installed from `download.pytorch.org/whl/cu124` only;
    - `lock-pypi.txt` `3262e876…`: 102 entries, installed from `pypi.org/simple` only.
    - Each entry's text is copied byte-for-byte, and the union equals the lock.
  - Both halves are installed with `uv pip install --require-hashes --no-deps --no-build`. No package can come from the other index.
  - Then the job records freeze, list and `pip check`, and the S2a site-packages root digest (`b4f_tree_sha256/v1`, using `r1/c3/b4f_lane_services.tree_sha256` at `e7bb7cf88`).
- **Item 2, the trace:**
  - The sidecar is the production entry path, `<runtime python> -B -m r1.c3.serve --pin … --torch`, run through `runpy._run_module_as_main` with `sys.path[0]` = cwd. This is what `-m` does.
  - The dedicated cwd holds only `r1`. The environment is `PYTHONPATH=cwd`, `PYTHONNOUSERSITE=1`, `env -i`, with `LD_*` unset and `CUDA_VISIBLE_DEVICES` empty.
  - A `sys.meta_path` finder at position 0 logs every attempted import, including failed optional ones, with the calling file and line. It never resolves anything itself.
  - The watched names are `causal_conv1d`, `kev`, `laya`, `startlux_decide`, `fla`, `flash_linear_attention` and `mamba_ssm`.
  - After the trace, the S2a digest is computed again to show the runtime did not change.
  - An informational read-only grep of the installed transformers `qwen3*` models for `causal_conv1d`, `fla` and `mamba_ssm` follows.
- **No C12 step in this job.** Add. 98 rule 3 stops after the trace if a STOP package is attempted.
- **Mac mechanics test** (system Python 3.9, no torch), on the exact bundle:
  - manifest OK;
  - the pin verified;
  - the trace stopped at `r1/c3/serve.py:158 import torch` with `ModuleNotFoundError`;
  - no `__pycache__` was written.

## Static finding (read from `e7bb7cf88`; the trace is to confirm it)

- **K and P are Kev-family sidecars:**
  - `r1/c3/b4f_pins.py:7` defines "K (Kev-Decision), P (Kev-Pred)", with pins `kev_decision_model` and `kev_pred_model`;
  - `b4f_executor.py:707-708` requires routing channel `kev_sidecar`.
- **The path to the import:** `serve.main` → `Sidecar.__init__` (`pin.verify()`) → `TorchLoraLoader.load` (`serve.py:158` `import torch`) → `_build` → `build_model("kev", …)` (`r1/c3/train/model.py:810-811`) → `PointerWrapper.__init__`.
- **The import is unconditional:** `r1/c3/train/model.py:294` runs `from kev import model as km`, with no try/except and no fallback.
  - It runs before the tokenizer, the base model and any checkpoint is read.
  - In a runtime without `kev`, a K/P sidecar cannot start.
- **Expected trace result:** an attempt on `kev` from `r1/c3/train/model.py:294`, ending in `ModuleNotFoundError`. Under add. 98 rule 3 that means option (a) does not stand for K/P. I will report and stop, and the Coordinator decides between (b) and Science.
- **What the trace cannot show:** with `kev` absent, any later attempts are invisible. These include `kev.model`, `kev.checkpoint`, and whatever the hybrid (Gated DeltaNet) Qwen3.5 path tries for `causal_conv1d` or `fla`.
  - Note: `fla-core` and `flash-linear-attention` 0.5.2 are in the lock; `causal-conv1d` is not.
  - The informational grep covers the transformers side only.
- **Stand-in pin, disclosed:**
  - It is family `kev`, with base `STANDIN-kev-base-not-accessed` and three placeholder files whose sha256 values are verified as `Pin.verify` requires.
  - The bound K/P checkpoints were not used, for two reasons. §4A is not queried from this SSH route. And the `kev` import comes before any read of the pin's files or the base.
  - So the outcome up to the first STOP-package attempt does not depend on the checkpoint.

## Next

- Read `status`, `events.log`, `trace.json`, `s2a_*.json`, `freeze.txt` and `check.txt` once, after 07:12:45Z (≥ 5 min), from one loop.
- Then publish the trace with its SHA-256, the S2a digest and the build manifest, and apply the decision rule.

**Job IDs:** Ada tmux `pbc-20261220-75-r161-rt-50238e5a` (pane 2516741) is running. There is no HTCondor job and no other job of mine. No local branch or worktree was added; this report is a plumbing commit.
