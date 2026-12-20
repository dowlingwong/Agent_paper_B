# compute/20261219-75 add. 99: kev built and installed (S2a `1988f855…`); N22 Linger=yes; partial trace: `from transformers import AutoModel` FAILS in the runtime (hidden error after `transformers.masking_utils`), kev's numpy/sklearn requirements unmet

Follows `20261220-75-99-kev-build-job/` (`6b094fe54`). The job `pbc-20261220-75-r163-kev-50238e5a` (pane 2687679) finished with `status pass`; the session is gone. It was read once, at 07:35:56Z, after the spacing guard passed (317 s). The research tip is unchanged, `e7bb7cf88`.

## N22 (read-only)

- `Linger=yes` for uid 1008.
- logind `KillUserProcesses` is **false** (busctl `b false`).
- `logind.conf` has only the commented default lines (`#KillUserProcesses=no`), and there is no `logind.conf.d`.
- **Nothing to escalate.**

## Item 1: kev built from the pinned commit only

- **Commit:** `2074cc44256200bb37540103fa4572901faa10f3`, verified HEAD, tree `f57be63de01eda0aaa44740f20c238cc3c7d28ef`, git 2.34.1. `kev_src_files.txt` lists 3,057 entries (`ls-files -s`). The depth-1 fetch of that SHA was the only network use.
- **Build:**
  - PEP 517 `setuptools.build_meta.build_wheel`, using the runtime's hash-locked **setuptools 84.2.1** and **wheel 0.48.0** on CPython 3.12.10.
  - No build isolation, `env -i`, run **inside `unshare -rn`**, so there was no network at all.
  - `build.log` shows it is a pure-Python wheel; nothing was compiled.
- **Wheel:** `runtime/wheelhouse-50238e5a/kev-0.1.0-py3-none-any.whl`, sha256 **`f8fb06f4e969a122d8c1cf0846a62affaf8148e0b5948312fde27f2b388d3f37`**. Its file list is `wheel_files.txt`: 33 `kev/*.py` files plus dist-info.

## Item 2: installed hash-locked; S2a re-bound

- `uv pip install --require-hashes --no-deps --no-build --no-index --find-links <wheelhouse>` with `lock-kev.txt`.
- Freeze: 118 entries, the 117 from the lock plus `kev==0.1.0`.
- **S2a, new:** **`1988f8558f51e677511a3c539ebd53e0edf7da824fa0c987d26a18d03bf8f21f`**. It was the same after the trace. The old value `d44dac37…` was confirmed as unchanged before the install.
- **`uv pip check`: 2 incompatibilities.**
  - kev requires `numpy>=2.5.3`, but the lock and image freeze have **2.4.4**.
  - kev requires `scikit-learn>=1.9.1`, but they have **1.8.0**.
  - The image freeze `50238e5a` holds the same versions. So either the image installed kev without its dependencies, or the freeze's kev differs. **Not reconciled.** Reported only.
- **Disclosure text for 8h r3:** "built locally from the pinned VCS commit; the image's build is not byte-verified".

## Item 3: partial trace FAILS before any base load (`trace.json`, see SHA256SUMS)

- **Same entry and environment as add. 98**, plus `HF_HUB_OFFLINE=1` and `TRANSFORMERS_OFFLINE=1`. Stand-in pin and base. CPU only; torch `2.6.0+cu124`, `cuda_initialized` false.
- **Counts:** 2,933 attempts. `kev` was attempted from `r1/c3/train/model.py:294` and **resolved**.
- **Outcome:** `ModuleNotFoundError: Could not import module 'AutoModel'. Are this object's requirements defined correctly?`
  - It is raised at `kev/model.py:6` (`from transformers import AutoModel, AutoModelForCausalLM, AutoTokenizer, DynamicCache`), from `transformers/utils/import_utils.py:2677`.
  - transformers hides the original error.
  - The last attempts before it were `transformers.integrations.deepspeed` → `deepspeed` (optional; absent) → **`transformers.masking_utils`** (from `transformers/generation/utils.py:48`).
- **Watched names:**
  - `causal_conv1d`, `laya`, `startlux_decide`, `fla`/`flash_linear_attention` and `mamba_ssm` had **0 attempts**.
  - **This is not evidence for model construction**, which was not reached.
- **So the runtime as built cannot import `transformers.AutoModel` on Ada CPU.** The K/P sidecar cannot start even with kev present. The cause is not identified yet. Candidates, as hypotheses only:
  - `masking_utils` needs something that torch 2.6.0 or the CPU-only environment lacks;
  - a package missing from the freeze;
  - the image used a different transformers or torch pairing than its freeze says.
  - Nothing was changed, substituted or built.

## Next (Compute, next round)

1. One CPU-only Ada read job that surfaces the hidden error. It runs `import transformers.masking_utils` and `from transformers import AutoModel` directly, with `TRANSFORMERS_VERBOSITY=debug` and the traceback, in the same runtime, offline. No install.
2. After that, report. If the fix means any version or package change, it goes to the Coordinator, because it touches the image-freeze basis.
3. The full trace through model construction then needs the real Kev base on Ada (a non-§4A path, still to locate).
4. Code items R13, R14, N18–N21 (add. 99), toward one fix tip and then Local's single re-check.

**Job IDs:** r163 `pbc-20261220-75-r163-kev-50238e5a` (2687679) finished, passed and was read. r162 (2604618) and r161 (2516741) were finished and read earlier. **No job is running.** No local branch or worktree was added.
