# Paper C digits E2 paired forks — inert preflight on deepthought2 (PASS)

**Task.** `compute/20261206-01` — Paper C paired forks: Paper B-safe window + inert
preflight (`R1-PAPERC-E2-FORK-A`). No attempt root, manager call, candidate worker
run, charge or collection was created.

**Base.** `origin/main` `22371c71eec81079f8d19a908e4147d5712bc4b6`; queue
`origin/coord/coordinator` `7b38fd329`; published main at the run
`22371c71eec81079f8d19a908e4147d5712bc4b6`. The bound executable is the clean
detached paper checkout at `d5892031942b29b5b36e84011f6f3b2b29152466`; the spec
bytes are the external copy of
`docs/r1/proposals/PAPERC_DIGITS_E2_FORK_SPEC_20261205.json`, SHA-256
`ec2fb159a5ce877e6c3c83be0636d6d65520b3ecb6e88eb2b15177826fe95026`. The harness
checkout is `a3fedbbd44309b3fdf99d853ad841b9ec2c299e2`, clean in `src`,
`nodes/digits_mlp` and `configs/nodes`.

## Verdict and binding lines

The runner's `--preflight` mode returned `dispatch: false`, exit `0`, with one
ready admission read from
`/ceph/dwong/paperc_digits_e2_fork/dispatch-20261205T0000Z-fork01/admission.json`.

```text
Verdict: ACCEPTED
Code-Commit: d5892031942b29b5b36e84011f6f3b2b29152466
Spec-SHA256: ec2fb159a5ce877e6c3c83be0636d6d65520b3ecb6e88eb2b15177826fe95026
Attempt-ID: 20261205T0000Z-fork01
Manager-Bound: 9600
CPU-Bound: 4344
Dispatch: false
Paper-B-Window: ACCEPTED
```

## 1. What the inert preflight checked

The command was exactly the reviewed operator route:

```bash
cd "$PAPER"
taskset -c 0-62 env \
  PATH="$VENV/bin:/usr/local/bin:/usr/bin:/bin" \
  OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
  LLAMACPP_BASE_URL=http://127.0.0.1:18095/v1 \
  LLAMACPP_CACHE_PROMPT=false \
  AR_HARNESS_ROOT="$HARNESS" \
  PYTHONPATH="$PAPER:$PAPER/paperC/src" \
  PYTHONDONTWRITEBYTECODE=1 \
  "$VENV/bin/python3" -B -m paperc.e2_fork_run \
    --preflight "$SPEC"
```

`PAPER` is the clean detached checkout at `d5892031`, `SPEC` is the external copy
of the reviewed package bytes, `HARNESS` is `a3fedbbd`, and `VENV` is
`/ceph/dwong/r1_prepare_20261025/venv`.

Before the window was opened, `--render` reproduced the spec byte for byte from
the clean checkout (`rendered_spec.json` = `fork_spec_ec2fb159.json`: both
`ec2fb159…95026`). The preflight then takes the clean-checkout and module-origin
check, the `deepthought2` host check, the clean reviewed harness, the `digits_mlp`
`val_score`/maximize node and starting-config digest
`213559b90437efe6307b898091cb9b8d0c9efd93a02a45334014ce3588916d0c`, the canonical
parents and unused attempt paths, the pinned worker-interpreter probe (NumPy 2.4.4,
pandas 3.0.3, scikit-learn 1.8.0, scipy 1.17.1, package-list digest
`a089bbf1…16d3`), and **one** `runtime_guard` / watcher admission read. It returns
`dispatch: false`; it takes no roster lock, creates no directory, writes no
journal and makes no manager or candidate-worker call. The only execution under
the worker interpreter is its own interpreter/package probe.

## 2. Placement and resource receipt

| Item | Value |
|---|---|
| Host / account | `deepthought2` / `dwong`, 128 logical CPUs, 1,006 GiB RAM |
| GPU | card 0, `GPU-201a1f72-1bae-43dc-5e34-2b35cdc9daaa`, L40S, 46,068 MiB |
| Card state | empty at start (0 MiB); 21,569 MiB at ready, all ours; 0 MiB after stop |
| Foreign occupancy | only card 1, pid `847292`, 13,598 MiB; never touched |
| Lease | `/ceph/dwong/paperc_a03_20261202/r1_locks/gpu0.lock`, held by our server; `LEASE_FREE` after |
| Affinity | driver, server and watcher `0-62` (63 CPUs); `Cpus_allowed_list: 0-62` |
| Load | 1-minute 7.95 at ready (ceiling 64) |
| Storage | `/ceph` 329 T free, `/tmp` 596 G free at check |
| Paper B demand | none on deepthought2; no Paper B process in the host scan, and the only `dwong` HTCondor job is the held Paper A probe `760193.0` (not touched) |
| Server window | `2026-12-06T00:15:43Z` → `00:15:53Z` (10 s total; server ready in 5 s, preflight 2 s) |
| GPU time | about 10 GPU-seconds (≈0.003 GPU-h), far below any reporting threshold |

This is the contemporaneous admission receipt for the preparation-stage window.
The planning projection in the reviewed draft is unchanged: at 7 s per manager
call and 30 s per CPU execution, 9,600 calls and 4,344 executions are about
18.7 serial proposer-hours and 36.2 CPU-core-hours before overhead. The preflight
does not reserve or consume that budget.

## 3. Attempts

`attempt-2` is authoritative. `attempt-1` is preserved as a superseded
engineering run:

- **attempt-1** (`2026-12-06T00:13:20Z`–`00:14:45Z`) ran the same inert preflight.
  The runner returned `PREFLIGHT_RC=0` and `dispatch:false`, but the driver's
  post-run validator read the runner's `{"result": …}` envelope at the wrong level
  and exited `rc=1`; the cleanup then stopped the server and watcher. No attempt
  root, manager call or worker run was created.
- **attempt-2** (`2026-12-06T00:15:43Z`–`00:15:53Z`) reran the full inert check
  with the corrected validator and exited `rc=0`. Both attempts used the same
  bound checkout, spec and harness; the retry is an engineering-only repeat, not
  an evidence attempt.

## 4. No attempt roots or dispatch

`attempt-2/captures/attempt_roots_after.txt`:

```text
ABSENT /ceph/dwong/paperc_digits_e2_fork/20261205T0000Z-fork01
ABSENT /tmp/paperc_digits_e2_fork_20261205T0000Z-fork01
ABSENT /ceph/srv/dwong/paperb/paperc_digits_e2_fork/20261205T0000Z-fork01
```

`port_after.txt` records `PORT_CLOSED`; `tmux_after.txt` records
`SESSION_ABSENT`; `lease_after.txt` records `LEASE_FREE`; `gpu_after.txt`
records card 0 back at 0 MiB. The dispatch admission receipt is the only file the
window wrote; it is a preflight receipt, not an attempt root, and is preserved in
`attempt-2/captures/admission_ready.json`. The reserved launch attempt remains
unconsumed.

## 5. Evidence

| Evidence | SHA-256 |
| --- | --- |
| [`attempt-2/captures/RESULT.json`](attempt-2/captures/RESULT.json) | `34341320ae96de31ad90eac0b561d192d36048ab808bcc6a3904629356c68f9b` |
| [`attempt-2/captures/admission_ready.json`](attempt-2/captures/admission_ready.json) | `47ff68769ed1903ae8b861eb5ae1c9df3720c10a26ced4ef682d9d44b4cd8c01` |
| [`attempt-2/captures/preflight.out`](attempt-2/captures/preflight.out) | `0ba8fdd4be23b36e0eddeb95562f15f698047a1009c6b70d8b8cedbe6a29696b` |
| [`attempt-2/receipts/identity.json`](attempt-2/receipts/identity.json) | `db7d1543515896e04c3795a990c38be664fc9061c83ed00ef5f9ccb928e9d802` |
| [`run_fork_preflight.sh`](run_fork_preflight.sh) | `66a7980f7ee8d97781025d7e77acede6f0f2a3de61c1f1b74093fddf23cbc8de` |
| Exact external spec [`fork_spec_ec2fb159.json`](fork_spec_ec2fb159.json) | `ec2fb159a5ce877e6c3c83be0636d6d65520b3ecb6e88eb2b15177826fe95026` |
| Rendered spec [`rendered_spec.json`](rendered_spec.json) | `ec2fb159a5ce877e6c3c83be0636d6d65520b3ecb6e88eb2b15177826fe95026` |
| Superseded [`attempt-1/captures/preflight.out`](attempt-1/captures/preflight.out) | `dee1f2a2c72637be76068101f0c91ed4875a444a3ee5f5545fdd8f9c99f90b10` |
| Superseded [`attempt-1/captures/admission_ready.json`](attempt-1/captures/admission_ready.json) | `e9ee2262b8f94049019844076b7f38187f53a0534dd60ad6c24c5dd4eee11045` |

`SHA256SUMS` verifies every committed evidence file in place.

## 6. Review and next

This record requests the coordinator-routed independent review. No self-acceptance
is claimed. The exact launch note remains Local's to render after that review; the
launch needs the author's signature, the published `R1-PAPERC-E2-FORK-LAUNCH` row
and a fresh production admission window. This preflight does not authorise
collection and does not touch the reserved attempt.

**Decided alone:** to repeat the inert preflight in a second engineering attempt
after the first driver's post-run validator bug (the runner itself passed), to use
card 0 and leave the foreign process on card 1 untouched, and to use the documented
SSH alias `deepthought2`. No assertion was relaxed, no request edited, no lock
retained, no scheduler job submitted, no protected payload read and no process
killed outside our own server/watcher.
