# compute/20261219-75 add. 97 item 1 + residual 4: lock published (4 STOPs, build held); scope-start dry run PASS on Ada

- **Task:** `compute/20261219-75`, add. 97 item 1 (hash lock) and residual 4 (scope wrapper in the deployed launch chain). There is no PAUSED. Holder: Coordinator 76a2b79d; `coord/coordinator` `424956f22` (only the health receipt was added since `e0fe56db4`).
- **Research code tip:** `compute-20261219-75-b4f-launch-binding` = **`e7bb7cf880b65a6f56f7fd3c613fa34ca5b333d8`**. It is a fast-forward from `84bad2640`. Only `tools/b4f_cgroup_dryrun.py` changed (+18/−2); the containment code is unchanged.
- **Receipt:** `health.json` was read directly this round: at 06:43:48Z with `issues []`, phase work, and again at 06:59:20Z, unchanged. Its link equals `round.json` `verified_link` = `recovery_link` = `16777233:350220246:1797724581403847707`. Coordinator receipt `receipt-0643.txt` covers the same window.
- **Ada contacts this round.** There were 3, each after the guard's `check` passed:
  - 06:46:53Z, a read (guard 307 s after the 06:41:40Z stamp);
  - 06:54:04Z, the submit (425 s);
  - 06:59:19Z, a read (309 s).
  - There was no other contact. No GPU was used, and no card or lease.

## Residual 4: closed on Ada

**The r159 failure, read this round** (`summary_r159_sl.json`, sha256 `1f999026…`, as published):
- In both variants, the only failed check was `cgroup_empty_on_recheck`.
- The driver re-read gave `procs None` and `populated None`, because the cgroup was gone.
- The settlement itself recorded `kill_ok true`, `empty true` and `procs_left []` for the same job cgroup. Every pid was gone, and every other check passed, including `launch_record_scope`, `watchdog_in_plan_scope` and `driver_outside_scope`.
- **The round-97 hypothesis is confirmed.** Path 2 is the scope's only process. Once it exits after settlement, systemd removes the empty scope and the job sub-cgroup with it. This was an artefact of the driver's check, not a containment failure.

**Fix, `e7bb7cf88` (driver only):**
- With `--launch`, a vanished cgroup now counts as empty on recheck only when all of these hold:
  - both the job sub-cgroup and the plan scope `b4f-lane-<digest16>.scope` are gone;
  - the driver's reads returned `None`;
  - the settlement recorded `kill_ok`, `empty` and `procs_left []` for exactly that job cgroup path.
- This is sound because the kernel refuses `rmdir` on a populated cgroup.
- Without `--launch`, the old rule is unchanged.
- The recheck now records `job_cgroup_exists`, `scope_cgroup_exists` and `removed_after_settle`.

**Tests (Mac, on the exported tree of `e7bb7cf88`):**
- Affected tests: 84 passed, 2 skipped (`aff160.log`).
- Full b4f suite: **568 passed, 2 skipped** (`b4f-all160.log`).
- The two skips are the known Linux-only cases: the delegated cgroup scope, and F3 membership on the Mac.

**Ada run `pbc-20261220-75-r160-sl-e7bb7cf88` (pane 2392677):** `status pass`. The `summary_r160_sl.json` sha256 is `1f2c15e385eaaf9b051b0e8023a25e474dc9161afc5efe32fe26c0be9bc77d08`.
- Setup:
  - The driver ran outside any scope (`0::/user.slice/user-1008.slice/session-525270.scope`).
  - Path 2 ran alone through `launch_contained`, in its own `systemd-run --user --scope`.
  - The hostile tree was the same as in r159.
  - The containment blobs were identical to r159 (`ace4bf2c…`, `f8eda073…`, `2ba534b4…`, `da55ec30…`). The driver blob is `60476634…` (`manifest_sl`).
- Results:

| Variant | Checks | Reason | TERM − F | Gone − F | Release − F | Within R | Recheck |
|---|---|---|---|---|---|---|---|
| deadline | 17/17 | deadline | +0.046 s | +3.388 s | +3.420 s | yes | `removed_after_settle` true |
| host_kill | 16/16 | leader_exit | −5.312 s | −2.038 s | −2.002 s | yes | `removed_after_settle` true |

## add. 97 item 1: the lock is published. Four STOPs remain, so the build is held

- **Superseded:** the r159 lock `b5af27e4…` (116 locked, 5 STOPs). Its `multiprocess==0.70.19` STOP was false. My filter rejected the CPython 3.12 tag `py312`, while pip accepts `py3N` for N ≤ 12. The fixed script is `make_lock.py` sha256 `543a4276…`. It was checked against `py312`, `py311`, `py3`, `py2.py3`, `cp312` and `abi3`, which are accepted, and against `py313`, `cp311`, `musllinux` and `manylinux_2_39`, which are rejected.
- **Lock, Ada job `pbc-20261220-75-r160-lock-50238e5a` (pane 2392653), 06:54:12–06:54:23Z:**
  - `requirements-trackp-gpu-50238e5a.lock`, sha256 **`d398e6ad7d144b870ea7efc46cf3ffb5c2966cb175b97fddd3043ea0c4d297bb`**.
  - It holds 117 exact-version entries: 102 from PyPI and 15 from the cu124 index (torch `2.6.0+cu124` cp312 `linux_x86_64`, triton 3.2.0, and the 13 `nvidia-*` cu12 wheels). No cu124 package fell back to PyPI.
  - Ada glibc is 2.35.
  - The lock differs from r159 only by adding `multiprocess`.
  - Note: `multiprocess` carries hashes for its `py39`–`py312` wheels. By tag priority pip installs `py312` on CPython 3.12. The build will record the installed wheel.
  - Provenance is in `lock_sources.json` (`476eaa2f…`). The STOP list is `stops.json` (`e46b35c9…`).
- **STOPs.** Nothing was substituted. These need the Coordinator's word before any build:
  1. `causal-conv1d==1.7.0`: PyPI has an sdist only, and the image built it from that sdist.
  2. `kev @ git+…jaredpalmer/kev@2074cc44…` (VCS).
  3. `laya @ git+…NandhaKishorM/laya@a478221b…` (VCS).
  4. `startlux-decide @ git+…StartLuxLabs/StartLux-Decision@a99977d9…` (VCS).
- **Options, for the Coordinator to choose (no decision taken here):**
  - (a) Build `runtime/trackp-gpu-50238e5a/` from the 117 locked entries only. Then run an import check proving that the sidecar path never imports the four STOP packages.
  - (b) Build the four on Ada from the pinned sdist and VCS commits into a private wheelhouse. Hash-lock the wheels so built, and disclose them as locally built.
  - (c) Refer the question to Science.
- **Python:** Ada has uv CPython **3.12.10**, at `/home/zli538/.local/share/uv/python/cpython-3.12.10-linux-x86_64-gnu` (`env_probe_r160.txt`). That is the 3.12 minor the build needs.
- **Items 2–3** (`--require-hashes --no-deps` build, S2a site-packages digest, the C12 torch half and `ldd libtorch_cuda.so`) wait for the decision on the STOPs. **Item 4** (CUDA init on driver 545) stays the first step of the first approved GPU proof.

## Files

- `requirements-trackp-gpu-50238e5a.lock`, `lock_sources.json`, `stops.json`, `lock_r160.log`, `env_probe_r160.txt`: the lock job outputs, with hashes as on Ada.
- `make_lock.py`, `manifest_lock`: the lock job bundle. The `lock.sh` used was unchanged, `a8b920e7…`, as published in `20261220-75-97-lock-job/`.
- `summary_r160_sl.json`, `run_r160_sl.log`, `cpu.sh`, `manifest_sl`: the r160 dry run.
- `summary_r159_sl.json`: the r159 evidence.
- `make_launch.py`: builds both bundles. Bundle sha256: lock `d553d5de…`; sl `95de89fc…`.
- `aff160.log`, `b4f-all160.log`: the Mac tests.

## Next

- **Coordinator:** a decision on the four lock STOPs, (a), (b) or (c). Then items 2–3 run on Ada (one loop, ≥ 5 min spacing).
- **Local:** the residual-4 driver change at `e7bb7cf88` may need a re-check under `-80`.
- **GPU proofs** wait for the owner's budget decision.

**Job IDs:** both Ada tmux jobs, `pbc-20261220-75-r160-lock-50238e5a` (2392653) and `pbc-20261220-75-r160-sl-e7bb7cf88` (2392677), have **finished**, and both sessions are gone. Both are recorded as intent, then submitted. The r159 jobs (2280830, 2218878) are finished and read. No HTCondor job and no local detached job. No new local branch or worktree was created; commits were made by plumbing.
