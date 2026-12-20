# compute/20261219-75 add. 137 condition 1 · corrected probe proved before attempt 2 (local, CPU only)

Coordinator tip ae161e8f0 (add. 137), `PAUSED` absent, holder 76a2b79d. Base `origin/coord/compute` c97b284da.

## The proof (`probe_proof.sh`, logs `probe_new2.log`, `probe_old2.log`)

- **Outer environment:** `env -i PATH=/usr/bin:/bin:/usr/sbin:/sbin`. This is stricter than `env -u AR_HARNESS_ROOT`
  because no outer variable is present at all. Recorded inside: `AR_HARNESS_ROOT=<unset> PYTHONPATH=<unset>`; the
  only names present are `PATH PWD SHLVL _`.
- **Fresh job dir per run**, staged like `cpu.sh` stages it: code = `git archive` of `r1/ tools/` at
  `01e23e4ccfa5002f765b8bd9b762d991933b9725`; harness = the depth-1 `.git` at `9bb416805175149eb87b71f28d77530572aa4bce`,
  then `reset --hard` (HEAD re-read in the job dir).
- **Probe text:** `cpu.sh` lines 9–13 (J, key, exports, `out/`) and 40–51 (the interpreter probe and the version
  line), **verbatim** from the file with the asserted sha256. Only line 8 (`B=`) is replaced by a local root.
- **Disclosed substitution:** on the Mac, the first Ada candidate `B/runtime/venv-9bb4168` is a symlink to the Mac
  venv directory (Python 3.12.8); the second candidate is absent. It proves the probe logic and its environment,
  not the Ada interpreter (attempt 1 already showed that both Ada candidates exist and run).

| Run | cpu.sh | Result |
|---|---|---|
| `new-2` | corrected `fbe5d835d6345a104ca7bf9f06c9906034cf54325c1b61c15f4a634c3ff84998` | **selects the first pinned candidate**, imports `sklearn, numpy, scipy, pandas, yaml, r1.c3.b4f_executor, r1.c3.b4f_controller`; `runtime.txt` = candidate path, 3.12.8, sklearn 1.9.1, numpy 2.5.5; rc 0 |
| `old-2` (negative control) | attempt 1 `6736af8a75e2e84d7f9b491fc37c8361c2f92f775e13c66202831b27d50f1089` | refuses both candidates with `RuntimeError: harness src not found at <job>/autoresearch_harness/src; set AR_HARNESS_ROOT` via `r1/harness.py:25`, `no runtime`, rc 5: **the attempt 1 failure, reproduced** |

The `roots: command not found` line in both logs is expected. The extract does not include the `roots()` function,
which is called only on the no-runtime path.

A first `new` run (`probe-job-new`, log `probe_new.log`) refused for a reason in my stand-in, not in the probe.
I had linked only `bin/python`, which hides the venv's `pyvenv.cfg`, so Python ran as the base interpreter
without sklearn. It is kept, not counted. The fix links the venv directory (run `new-2`).

## What the probe and the parts read from the outer environment (add. 137 condition 1, second half)

`cpu.sh` sets explicitly: `B J key PY OML TASKS`; exported `CUDA_VISIBLE_DEVICES="" PYTHONDONTWRITEBYTECODE OMP/MKL/
OPENBLAS_NUM_THREADS HOME=$J TMPDIR=$J/tmp LANG TZ`; per call `PYTHONPATH=$J/code AR_HARNESS_ROOT=$J/harness`
(probe line 42 and `run()`), `XDG_RUNTIME_DIR DBUS_SESSION_BUS_ADDRESS` (`run()`); it removes `LD_PRELOAD` on every
Python call. **Inherited from the outer environment** (on Ada: the tmux server's global environment):

| Variable | Read by | Effect / exposure |
|---|---|---|
| `PATH` | the shell (`sha256sum tar git find sort findmnt systemd-run pgrep systemctl du`); `b4f_ladder_measure.py:236/269` (the audit prepends the runtime's `bin/` and then resolves `python3`) | the worker runtime is pinned by the prepend; tools resolve from the outer PATH |
| `PWD` | `J=$PWD` (line 9) | set by `tmux new-session -c` to the new job dir |
| `PYTHONPATH` | only the version line 51 (informational; no explicit value there) | probe and parts set it; `stage_caches.py` runs `-I` |
| `PYTHONHOME PYTHONSAFEPATH PYTHONWARNINGS PYTHONHASHSEED PYTHONNOUSERSITE` | the interpreter, in the probe and in `run()` | not set by `cpu.sh`. Attempt 1's probe got as far as the harness import on both Ada interpreters, so `PYTHONHOME` was not broken there |
| `PYTHONPYCACHEPREFIX` | `r1/c3/b4f_executor.py:144` | bytecode location only (`-B` and `PYTHONDONTWRITEBYTECODE` are set) |
| `B4F_AUDIT_REQUIRED_MODULES` | `b4f_executor.py:1522` (default `numpy`) | not set by `cpu.sh`; an outer value would change the audit's module check |
| `B4F_AUDIT_PYTHON / _HARNESS_ROOT / _SCRATCH_ROOT` | `b4f_executor.py:1516/1517/1563/1661` | **set in-process** by the audit part (`b4f_ladder_measure.py:267–273`) before use |
| `D3_GUARD_SS_BIN D3_GUARD_PROC_ROOT D3_GUARD_NVIDIA_SMI_BIN` | `r1/c3/d3` guard (defaults `ss`, `/proc`, `nvidia-smi`) | only if the guard runs; `CUDA_VISIBLE_DEVICES` is empty |
| `LLAMACPP_* DEEPSEEK_* HF_HUB_CACHE RESNET_TRIGGER_FAST_SEARCH` | harness backends | not on the digits/tabular/OpenML CPU fit path |

There is no further unset requirement of the attempt 1 kind (a variable the code needs and the probe lacks). No
change to `cpu.sh`: add. 137 binds the sha256 exactly.

## Attempt 2 payload (built, not yet submitted at this commit)

Key / job dir `pbc-20261220-75-r178-ladder-a2-01e23e4cc` (new). Code manifest `d58c5241…bb1c`, **identical to
attempt 1**; harness 9bb41680; `cpu.sh` `fbe5d835…4ff84998`; `stage_caches.py` `55406e5f…643c` (unchanged); payload
`305e075c63a3db0c8ac068731425e707384ed7ccc225cc975b58fb3c5a8f5a52` (9,572,935 B); `launch.sh`
`13f814a9b9602c46e85be777d6ae7469060f1a00815ffdc5e0900e2d6f40f747`. The gzip hashes differ from attempt 1 only through
the gzip timestamps. Builder: `make_launch2.py`.
