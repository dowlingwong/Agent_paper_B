# Paper C digits E2 A/A preflight on deepthought2 — PASS (attempt 2, empty card 0)

**Task.** `compute/20261204-02` — Paper C A/A: Paper B-safe window check + inert
preflight (`R1-PAPERC-AA-REFERENCE-A`). No attempt root, manager call, candidate
worker run, charge or collection was created.

**Base.** `origin/main` `a8cda1942f612de26a797c0ccefbf10276d7413f` (merge of
`local-20261204-02-paperc-aa-bindings`), queue `origin/coord/coordinator`
`26e571dbb53dc4f521ad85725601fe5816a8e2b7`. The bound executable is the clean
detached paper checkout at `075af61f0e2732e4773144df5d065dcfc0a4177f`; the spec
bytes are the external copy of
`docs/r1/proposals/PAPERC_DIGITS_E2_AA_SPEC_DRAFT_20261204.json` from
`7840e31c04afe31b303316618bff585fef008558`, SHA-256
`b6985e0db0810c2d53983956ebd48c4feebcd8665a351cdd483d23437b6dd687`. The harness
checkout is `a3fedbbd44309b3fdf99d853ad841b9ec2c299e2`, fully clean in `src`,
`nodes/digits_mlp` and `configs/nodes`.

**Result.** **PASS** on attempt `20261204T0000Z-aa01`, run as evidence attempt 2:
the runner's `--preflight` mode returned `dispatch: false`, exit `0`, with the
`Admission` receipt read once from
`/ceph/dwong/paperc_digits_e2_aa/dispatch-20261204T0000Z-aa01/admission.json`.
The empty L40S card 0 (`GPU-201a1f72-1bae-43dc-5e34-2b35cdc9daaa`, 0 MiB used,
46,068 MiB total) was taken first and held under our own `gpu0.lock` flock lease.
The pinned Gemma 4 31B Q4 GGUF and `llama-server` served the declared loopback
endpoint, and the reviewed watcher admitted the window (`route_state: ready`,
`paper_b_clear: true`, generation 0). The preflight process, the server and the
watcher all ran under affinity `0-62` (63 CPUs). The card was released, the port
closed and the lease freed. No A/A output, scratch or sealed directory exists.

## 1. What the inert preflight checked

The command was exactly the reviewed operator route:

```bash
taskset -c 0-62 env \
  PATH="$VENV/bin:/usr/local/bin:/usr/bin:/bin" \
  OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
  LLAMACPP_BASE_URL=http://127.0.0.1:18095/v1 LLAMACPP_CACHE_PROMPT=false \
  AR_HARNESS_ROOT="$HARNESS" PYTHONPATH="$PAPER:$PAPER/paperC/src" \
  PYTHONDONTWRITEBYTECODE=1 "$VENV/bin/python3" -B -m paperc.e2_aa_run \
    --paper "$PAPER" --preflight "$SPEC"
```

`PAPER` is the clean detached checkout at `075af61f`, `SPEC` is the external copy
of the `7840e31c` bytes, and `VENV` is the pinned worker environment. Before the
window was opened, `--check-spec` returned `paper_commit`
`075af61f…177f` and `manifest_sha256`
`1a1ba7d4002fbbd78a1c34b5a099c1b620e1167b61350e219a2a7278a883ba69`.

The preflight takes `bind()` (clean checkout, module origins, exact spec bytes),
the `deepthought2` host check, the clean reviewed harness, the `digits_mlp`
`val_score`/maximize node, the pinned worker-interpreter probe (NumPy 2.4.4,
pandas 3.0.3, scikit-learn 1.8.0, scipy 1.17.1, package-list digest
`a089bbf1…16d3`), the starting-config digest
`213559b90437efe6307b898091cb9b8d0c9efd93a02a45334014ce3588916d0c`, canonical
parents and unused attempt paths, and **one** `runtime_guard` / watcher admission
read. It returns `dispatch: false`; it takes no roster lock, creates no directory,
writes no journal and makes no manager or candidate-worker call. The only
execution under the worker interpreter is its own interpreter/package probe.

## 2. Placement

| Item | Value |
|---|---|
| Host / account | `deepthought2` / `dwong`, 128 logical CPUs, 1,006 GiB RAM |
| GPU | card 0, `GPU-201a1f72-1bae-43dc-5e34-2b35cdc9daaa`, L40S 46,068 MiB |
| Card state | empty at start (0 MiB); 21,569 MiB at ready, all ours; 0 MiB after stop |
| Foreign occupancy | only card 1, pid `847292`, 13,598 MiB; never touched |
| Lease | `/ceph/dwong/paperc_a03_20261202/r1_locks/gpu0.lock`, held by our server; `LEASE_FREE` after |
| Affinity | preflight `0-62`; server `0-62`; watcher `0-62` (`server_cpus_allowed.txt`, `watcher_affinity.txt`) |
| Load | 1-minute 7.85 at ready, ceiling 64 |
| Paper B demand | none on deepthought2; the T1 release is still unsigned, so no Paper B job could be delayed |
| Server window | 10 s in attempt 2 (20:06:21–20:06:31Z); engineering preflight only, below any GPU-hour reporting threshold |

## 3. Evidence

The authoritative attempt is `attempt-2/`. `attempt-1/` is preserved as a
superseded engineering run: it also returned PASS and created no root, but its
`taskset -pc` capture raced the child's exec and recorded `0-127` although the
watcher's own `affinity_size=63` attestation and the preflight admission passed.
Attempt 2 repeats the run and captures `/proc/<pid>/status` after the window is
ready; both the watcher and the server read `Cpus_allowed_list: 0-62`.

| Evidence | SHA-256 |
| --- | --- |
| [Attempt-2 manifest](attempt-2/SHA256SUMS) (32 files) | `c67ee8bdb2aeeb9badab17f5e56363fc674ead0fd995ecf1ec2f464e00a50300` |
| [Attempt-2 result](attempt-2/captures/RESULT.json) | `06ca5033eb042f2a8ce4220f0207167f2cef9739b16e14f95f845ee82c1bdcf6` |
| [Ready admission receipt](attempt-2/captures/admission_ready.json) | `ee6a09beed92346808e01f93566e8708be191bfec0da5ebb47a3ece337fa9a13` |
| [Preflight stdout](attempt-2/captures/preflight.out) | `5a244fe6cf7a03cd31bff39f355794939a4866358eb4937065c28b2ed24123cc` |
| [Bound identity](attempt-2/receipts/identity.json) | `1da2b11e507104e9d449778d355470a1fda706ff3fd42ee146f604e9a3443c30` |
| [Driver log](attempt-2/logs/preflight.log) | `d200df44e6be55054b6e5989a0f08b2e501ce5736d29dadaf30d4484dc954507` |
| [Watcher affinity capture](attempt-2/captures/watcher_affinity.txt) | `2ec092b8bb47606e080617eef8f61aa1f8dbfeec00400a6983ef3157215d6c18` |
| [Server affinity capture](attempt-2/captures/server_cpus_allowed.txt) | `b4389131bbf4feaab28d6bb343cb9c0ebaff9197f8b82c6aab994962e3996c5b` |
| [Post-run root check](attempt-2/captures/attempt_roots_after.txt) | `9a05d047d7bc5b90af7f9f4ec959b0f9f0c467c200c2b23cdfd66c0fdeea999b` |
| [Post-run port check](attempt-2/captures/port_after.txt) | `dddd6ed1afba4163a18a780e045ec0231aa5d39eeaa60999647043a72d938e3e` |
| [Superseded attempt-1 admission](attempt-1/admission_ready.json) | `7d0606e945ef51102e7c746ac413d0375654e5aa4cf85195db39ff1d8d0e7876` |
| [Exact external spec bytes](aa_spec_7840e31c.json) | `b6985e0db0810c2d53983956ebd48c4feebcd8665a351cdd483d23437b6dd687` |
| [Driver script](run_aa_preflight2.sh) | `5cb7b4f2e93f735d99c2f82d799d952a0f8f937c588e555c1b18575d478cd358` |

The attempt-1 and attempt-2 SHA-256 manifests verify from their own directories
(`(cd attempt-2 && shasum -a 256 -c SHA256SUMS)`: 32/32 OK; attempt 1: 24/24 OK).

## 4. No attempt roots after the preflight

`attempt-2/captures/attempt_roots_after.txt` (checked `2026-12-04T20:07:11Z`):

```
ABSENT /ceph/dwong/paperc_digits_e2_aa/20261204T0000Z-aa01
ABSENT /tmp/paperc_digits_e2_aa_20261204T0000Z-aa01
ABSENT /ceph/srv/dwong/paperb/paperc_digits_e2_aa/20261204T0000Z-aa01
```

`port_after.txt` records `PORT_CLOSED`; `tmux_after.txt` records
`SESSION_ABSENT`; `lease_after.txt` records `LEASE_FREE`; `gpu_after.txt`
records card 0 back at 0 MiB. The dispatch admission receipt is the only file
the window wrote; it is a preflight receipt, not an attempt root, and is
preserved in the capture. The reserved launch attempt is unconsumed.

## 5. Review and next

An independent tier-E review of this record and its captures is requested from
the coordinator. Local renders the exact launch note only after that review; the
launch then needs the author's signature, the published `R1-PAPERC-AA-RESTORE-LAUNCH`
row and a fresh production admission window. This preflight does not authorise
collection and does not touch the reserved attempt.

**Decided alone:** to run the preflight in a second evidence attempt after the
first attempt's immediate `taskset -pc` sample raced the child's `exec` and
recorded the wrong mask; to keep card 0 (the empty card) and never touch the
foreign process on card 1; and to use the documented SSH alias `deepthought2`
because the canonical host alias is not resolvable in this environment. No
assertion was relaxed, no request edited, no lock retained, no job submitted to
a scheduler, no protected payload read, no process killed.
