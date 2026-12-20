# compute/20261219-75 add. 79 · Ada CPU job PASS: lock-exact §4F runtime venv, registry directories, B2 real-object check identical to the Mac run; 8h r3 freeze candidates

Compute worker, Claude Opus 5.5. Follows `reports/20261220-75-79-ada-runtime-job.md` (0325f677d). Task tip unchanged: **106cedd8d2f0796eed16a0aefa9d738518ef0fbe**.

## Job ended: PASS

- **tmux `pbc-20261220-75-r79-runtime-lock`**, pane PID 3935739, ada_server, CPU only.
  - Started 01:19:17Z, ended 01:19:38Z; `status` is PASS.
  - At the one status read (01:24:43Z, 5 min 26 s after submission) the session was absent and the PID was gone.
- Run dir: `/data1/zli538/paperbc_ada_20261219/b4f/pbc-20261220-75-r79-runtime-lock/`. Every output's SHA-256 is in `outputs.sha256` there.
- Ada contacts this round: read-only inspections at 01:08:32Z and 01:13:52Z; the submit at 01:19:17Z; the status read at 01:24:43Z. All came from one loop, at least 5 min apart.

### 1. Registry and lane run root (add. 79 item 2)

`b4f/leases` and `b4f/lanes` were **created** at 01:19:19Z: mode 700, owner zli538, 0 entries. `registry.log` SHA-256 is `90fb6400…`. The journal holds the job's intent and submitted records; the creation itself is in the run dir's `events.jsonl` and `registry.log`.

### 2. Runtime client stack (add. 79 item 1): `b4f/runtime/venv-9bb4168`

- **Interpreter:** uv CPython 3.11.12, binary SHA-256 `89b2f516…`; uv 0.7.8. The venv has `include-system-site-packages = false` and nothing shared.
- **Why not `runtime/venv`:** it is Python 3.10.12, and harness 9bb4168 requires ≥ 3.11 (cp311 wheels). It is left untouched, as is `runtime/cpu311`.
- **Lock source:** harness 9bb4168 `uv.lock` (git blob 98d6e655…, SHA-256 `dd42d018…`). `uv export --frozen --no-dev --no-emit-project` gives `req-lock.txt` `551ebc29…`, with 55 pins: 53 for Linux, plus colorama and tzdata, which are win32/emscripten only.
- **Wheels:**
  - 53 wheels were downloaded from PyPI. Each wheel's SHA-256 is one of the lock's hashes for that pin, and each was re-verified after download.
  - Tags were chosen for cp311, x86_64 and glibc 2.35.
  - `wheels.json` is `4eb50578…` (filename, SHA-256, bytes); `wheel_sha256.txt` is `6296ea45…`.
  - Key wheels: httpx-0.28.1-py3-none-any `d909fccc…`, openai-2.36.0-py3-none-any `143f6194…`, langchain_openai-1.2.1-py3-none-any `a8073218…`, langchain_core-1.3.3 `18aae850…`, httpcore-1.0.9 `2d400746…`, pydantic_core-2.46.4 cp311 manylinux2014 `f9fa8686…`.
- **Install:** `uv pip install --no-index --find-links <private wheelhouse> --require-hashes --no-deps --no-build`. The private uv cache is `runtime/uv-cache-9bb4168`.
- **Manifest:**
  - `freeze.txt` `92f6eae1…`, `list.json` `efe69c5a…`, `python.txt` `1d4f5ee9…`.
  - **`uv pip check`: all 53 compatible** (`check.txt` `ccffb978…`).
  - **The installed set equals the 53 Linux lock pins exactly, with 0 differences.**
- **For 8h r3:** this venv path, the interpreter digest, `req-lock.txt` `551ebc29…` and `wheels.json` `4eb50578…`.
- **httpx 0.29.0 reached no verdict.** Both real-object runs used httpx 0.28.1.

### 3. B2 real-object check in that venv (add. 79 item 1)

`realobj_check.py` `ae8ad890…` with `b4f_proposals.py` at 106cedd8d (`7fb7dfe3…`) and the harness 9bb4168 `src` (`git archive`). It ran against a 127.0.0.1 stub on Ada. `realobj.json` is `9a0c67cb…`.

**All eight cases A–H are identical to the Mac run** (`reports/20261220-75-79-real-object-length-stop.md`), apart from the port and timings. Even the ingress bytes are identical: case A `a6f2aaec…`, 2,084 bytes.
- Every sent body passes `ingress_guard`. `max_tokens` 1024 is the only cap field; `cache_prompt` is false; `response_format` is present.
- Sealed wire = ingress bytes, and sealed raw = sent bytes, for every attempt.
- **B:** a length stop is an invalid call (`parse_failed`), with no exception.
- **C/D:** 503 then 200, and dropped then 200, each seal 2 attempts.
- **E:** the final 503 raises `InternalServerError`, class `server_5xx`.
- **F:** 1,500 claimed tokens is refused.
- **G:** guard refusal; 0 bytes reached the stub.
- **H:** length, then a valid revision; `call_summary` gives length 1, invalid 1, generated 1,064.

## 8h r3 freeze candidates (from the tip's git objects; `freeze_candidates.json` in the work dir)

| item | value |
|---|---|
| task tip | 106cedd8d2f0796eed16a0aefa9d738518ef0fbe |
| harness | 9bb416805175149eb87b71f28d77530572aa4bce, tree `c520138e36ae46d6fb27715ff3a37748d5324ad8`; client `307352c9…`, manager `a71b7a52…`, campaign `c00b884e…` |
| bytecode rule | `refuse_pycache` (launch with `-B` / `PYTHONDONTWRITEBYTECODE=1`; any `__pycache__`/`.pyc` in the root refuses) |
| data-cache map | empty, unless production keeps a data cache inside the harness root (then each file by SHA-256 in `harness_data_cache_sha256`) |
| executor pin (`PINNED_EXECUTOR_MODULE_SHA256`) | `199c0fc865f01ba0f363ffbba331707d63bc78d00c65efa2488fff6723e17789` (unchanged by 106cedd8d) |
| B3 revision (`b4f_proposals.py`) | `7fb7dfe39b2ce405c5d043531c1eb0f6bab0f8a12a883ce46d16cfd2e02f9a9e` |
| busy probe (`b4f_busy_probe.sh`) | `3085c2790927e63e8b98ba68a7c43bdf2e82c29921f344cf4278400ae32f0aab`; parser `b4f_busy.py` `8e265fe1…`; binder `b4f_lane.py` `d80e9709…` |
| `FROZEN_INVENTORY` (order 5, 6, 7, 4) | 5 `GPU-5357dc5f-5d1d-af80-a3f4-3eb5aeb38f0d` A1:00.0; 6 `GPU-3b36edea-1a09-a37e-aa42-8277c7319e77` C1:00.0; 7 `GPU-3719bd35-06de-4674-7c7a-e56136fed589` E1:00.0; 4 `GPU-379470db-a02e-893a-57a0-71b119173890` 81:00.0 |
| `IDLE_MEMORY_MIB` | 5. Cards 4 and 5 have no idle reading yet, so the binder treats any reading above 5 MiB as busy |
| registry | `/data1/zli538/paperbc_ada_20261219/b4f/leases` (exists, empty); entry rule `<listed uuid>.<suffix>`; anything else holds |
| lane run root | `/data1/zli538/paperbc_ada_20261219/b4f/lanes/<lane_id>` (parent exists, empty); binder `state_dir` = the lane run root |
| `MAX_PROBE_AGE_S` / `MAX_PROBE_DURATION_S` | 60 / 30 |
| runtime venv | `/data1/zli538/paperbc_ada_20261219/b4f/runtime/venv-9bb4168`; CPython 3.11.12 `89b2f516…`; `req-lock.txt` `551ebc29…`; `wheels.json` `4eb50578…` |
| option (b) limit | 1,024 for study proposals and 128 for conformance; the wire field is `max_tokens` only |

## Next

1. **Local:** the -80 verdict on `106cedd8d`. The delta from `1b52e4a7d` is `OptionBChat.invoke` plus three helpers.
2. Then the matched full suite on the final tip, against its base, in a git checkout.
3. Then the 8h r3 packet, with cleared extracts ≤ 60 KB each, built from the table above.

I am holding the suite until Local's verdict, so it runs only once, on final code.

## Custody

- **Remote:** the job has ended; no job of mine is running on any host. No GPU use, no lease, no acquisition.
- **Ada writes this round, all under `paperbc_ada_20261219/b4f`:** the run dir, `leases/`, `lanes/`, `runtime/venv-9bb4168`, `runtime/wheelhouse-9bb4168` and `runtime/uv-cache-9bb4168`. §4A, D.3c and other users are untouched; D.3c stays deferred.
- **Slot w:** align to **106cedd8d2f0796eed16a0aefa9d738518ef0fbe**. Its working files equal that tip for all changed paths.
- No worktree or local branch was added. The inherited `compute-20261209-round155` b787b04b9bc52df53fcedafec55c928a1e639bcf and its staged index are untouched.
