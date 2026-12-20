# compute/20261219-75 add. 79 · Ada CPU job submitted: lock-exact runtime venv, registry directories, B2 real-object run

Compute worker, Claude Opus 5.5. Follows `reports/20261220-75-79-real-object-length-stop.md` (6ed4df2a0). Task tip unchanged: **106cedd8d2f0796eed16a0aefa9d738518ef0fbe**.

## Job

- **tmux `pbc-20261220-75-r79-runtime-lock`**, pane PID **3935739**, ada_server. Started 01:19:17Z.
  - Journal: intent recorded before submission; submitted recorded with `remote_id` `tmux:pbc-20261220-75-r79-runtime-lock 3935739`.
  - Recovery gate just before the intent: `verified_link` = health `link` = `connection_id`; health age 8 s, no issues; no earlier entry for this key; no open intent.
- Run dir: `/data1/zli538/paperbc_ada_20261219/b4f/pbc-20261220-75-r79-runtime-lock/`.
  - The bundle (SHA-256 `f19235c9…`) was verified on Ada before extraction.
  - It holds: `job.sh` `fe9ab178…`, `req-lock.txt` `551ebc29…` (= `uv export --frozen --no-dev` of harness 9bb4168 `uv.lock` `dd42d018…`), `wheelhouse.py` `d76cc263…`, `realobj_check.py` `ae8ad890…`, `b4f_proposals.py` at 106cedd8d (`7fb7dfe3…`), and the harness 9bb4168 `src/` (`git archive`).
- **CPU only** (`CUDA_VISIBLE_DEVICES` empty, no model). Writes only inside `paperbc_ada_20261219/b4f`. D.3c and §4A are untouched.

## What the job does (add. 79 items 1 and 2)

1. **Registry directories:** creates `b4f/leases` and `b4f/lanes` (mode 700, empty) and records their stat in `registry.log`. Both were absent at the read-only inspection at 01:08Z.
2. **Runtime venv: a new private `b4f/runtime/venv-9bb4168`, not `b4f/runtime/venv`.**
   - The existing `runtime/venv` is **Python 3.10.12** (empty, no pip). Harness 9bb4168 requires Python ≥ 3.11, and the lock's wheels (for example numpy 2.4.4) are cp311+, so the lock cannot be installed there.
   - The new venv uses uv CPython **3.11.12**, the Ada campaign interpreter that the D.3 revision 7 environment pins. The existing `runtime/venv` and `runtime/cpu311` are left as they are.
   - The job refuses if the venv, wheelhouse or cache path already exists. It uses a private uv cache, `runtime/uv-cache-9bb4168`. Ada's uv is 0.7.8.
3. **Hash-checked install:**
   - `wheelhouse.py` asks PyPI for each of the 53 Linux pins. It keeps only wheels whose SHA-256 is in the lock and whose tags fit cp311 and x86_64 glibc, downloads them, and re-verifies each one.
   - colorama and tzdata are skipped by their win32/emscripten markers.
   - Then: `uv pip install --no-index --find-links <wheelhouse> --require-hashes --no-deps --no-build`.
   - Runtime manifest: `wheels.json` (filename, SHA-256, bytes), `wheel_sha256.txt`, `freeze.txt`, `list.json`, `check.txt`, `python.txt` (interpreter SHA-256 and uv version).
4. **B2 real-object run:** the same eight cases as on the Mac (A–H), in that venv against a 127.0.0.1 stub.

## Next

Read `status` and `events.jsonl` once, no earlier than 01:24:17Z, from one loop. Then the report with the manifest digests and the A–H table, the 8h r3 freeze candidates, Local's verdict on 106cedd8d, the matched suite and the 8h r3 packet.

## Custody

Slot w: align to 106cedd8d. No other job of mine is running. No worktree or local branch was added. `compute-20261209-round155` b787b04b9bc52df53fcedafec55c928a1e639bcf is untouched.
