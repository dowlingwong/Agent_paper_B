# compute/20261219-75 add. 98: build attempt 1 failed on a download; attempt 2 submitted

Follows `reports/20261220-75-98-trace-job/` (`64daba23f`). The research tip is unchanged, `e7bb7cf880b65a6f56f7fd3c613fa34ca5b333d8`.

## Attempt 1: `pbc-20261220-75-r161-rt-50238e5a` (pane 2516741), finished `status fail_install_cu124`

Read once at 07:13:51Z, when the session was already gone. Events:
- 07:07:52Z: start, then `venv_ok` (uv CPython 3.12.10, binary sha256 `8a652c48…`, uv 0.7.8).
- 07:09:58Z: `install_cu124 rc 1`. uv resolved all 15 cu124 entries, but the download of `nvidia-cusparse-cu12==12.3.1.170` failed. The cu124 index points that wheel to `https://pypi.nvidia.com/…/nvidia_cusparse_cu12-12.3.1.170-py3-none-manylinux2014_x86_64.whl`, and the request failed after 3 retries with "operation timed out".

What this means:
- **This is an infrastructure failure, not a lock problem.**
- **Nothing was installed:** the runtime holds only the empty venv, 92 KB. The private uv cache holds 1.1 GB of completed downloads.
- The PyPI half, the S2a digest and the trace did not run.
- `/data1` has 442 GB free.

Files: `install-cu124.log` (sha256 `6699bebe…`), `events.log`, `status`, `python.txt` and `venv.log`, as read.

## Attempt 2: `pbc-20261220-75-r162-rt-50238e5a`, pane PID **2604618**, started 07:19:38Z. Running

- **Journal:** intent recorded before submission, then submitted with `remote_id` `tmux:pbc-20261220-75-r162-rt-50238e5a 2604618`.
- **Ada contacts:** the 07:13:51Z read and the 07:19:32Z submit. The spacing guard passed each time (357 s and 331 s).
- **Launch guards:**
  - attempt 1's session must be gone and its status must be `fail_install_cu124`;
  - the venv and cache must exist, and the new run dir must not.
  - Run `rt2.sh` reuses the venv **only if its site-packages holds nothing but `_virtualenv.pth`/`.py`**, and reuses the private cache.
- **Bundle:**
  - `deploy2.tgz` `2efd686f…`, 869 files, and `manifest2` `58903cc2…`;
  - `rt2.sh` `6895b302…`;
  - `trace_imports.py`, the pin and the r1 tree, unchanged from attempt 1.
- **Change from attempt 1:**
  1. The job probes `pypi.nvidia.com` once (HEAD, 30 s) and records the result.
  2. It retries the cu124 half (15) from `download.pytorch.org/whl/cu124` with `UV_HTTP_TIMEOUT=300`.
  3. **Only if that fails:** torch comes from the cu124 index only (`lock-cu124-torch.txt` `22160af1…`). The 14 `nvidia-*`/`triton` entries come from `pypi.org/simple` only (`lock-cu124-rest.txt` `5228967d…`). Both files are byte-for-byte slices of `lock-cu124.txt`, made by `split2.py`.
     - Both indexes are the published lock header's own install indexes.
     - `--require-hashes --no-deps --no-build` still admits only the locked sha256s. If PyPI's file differs from the locked hash, the install fails; it is never substituted.
     - Events record the route taken (`route cu124` or `route split`).
  4. Then the rest is as in attempt 1: the PyPI half (102), freeze/list/check, S2a, the import trace, S2a again and the static grep. There is no C12 step.

## Next

- One read, no earlier than 07:24:38Z.
- Then the trace result, under add. 98 rule 3. The expected outcome is an attempt on `kev` from `r1/c3/train/model.py:294`; see the static finding in `20261220-75-98-trace-job/README.md`.

**Job IDs:** `pbc-20261220-75-r161-rt-50238e5a` (2516741) has finished and failed. `pbc-20261220-75-r162-rt-50238e5a` (2604618) is running. There is no other job. No local branch or worktree was added.
