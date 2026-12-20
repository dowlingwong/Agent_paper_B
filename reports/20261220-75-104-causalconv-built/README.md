# compute/20261219-75 add. 104 items 1–2: causal_conv1d 1.7.0 built (i) from the verified sdist with the exact V22-B recipe: PASS. sm_80/89/90, ABI=0, installed hash-locked; runtime S2a re-bound `1988f855…` → `53354e84…`

**Task:** compute/20261219-75 add. 104 items 1–2, choice (i). That choice was published before the build, at `cb088b0cb`.
**Job:** `pbc-20261220-75-r168-cc1d-50238e5a` (tmux, pane 3099023) on ada_server. It ran 08:26:54–08:30:46Z, **status pass**, and the session has ended. CPU only: no GPU, lease, model or §4A path.
**wait:** none. The job has ended. The status read (`read168b.sh` → `read168b.out`) was a single contact at 08:37:12Z, ≥ 5 min after the previous one.

## Build record (add. 104 item 2)

| Item | Value |
|---|---|
| Source | Copied read-only from the P.4 HOLD. Its sha256, size and mtime are identical before and after (`3202758494…cd32b`, 30,328 B), and the copy checks `OK` against the pinned hash |
| setup.py patch | The Dockerfile's exact patch: the gencode block was replaced by `cc_flag = []` (orig `0447ac5c…` → patched `ab3d9cd4…`; diff in `read168b.out`) |
| Effective flags | `-D_GLIBCXX_USE_CXX11_ABI=0`; `-gencode=arch=compute_80,code=sm_80`, `…89…sm_89`, `…90…sm_90` (each of the 3 CUDA units); `-std=c++17 -O3 --use_fast_math`; full first compile line recorded |
| Env | `CAUSAL_CONV1D_FORCE_BUILD=TRUE`, `CAUSAL_CONV1D_FORCE_CXX11_ABI=FALSE`, `TORCH_CUDA_ARCH_LIST="8.0;8.9;9.0"`, `CXXFLAGS`/`TORCH_CXX_FLAGS` = ABI 0, under `unshare -rn` (no network) |
| Toolchain | nvcc 12.4 V12.4.131; gcc/g++ 11.4.0 (Ubuntu 22.04); python 3.12.10; torch 2.6.0+cu124 (`cxx11abi False`); setuptools 84.2.1; wheel 0.48.0; ninja 1.13.2 |
| Build log | sha256 `3695913a…43bc` (1.94 MB, kept on Ada in the job dir) |
| Wheel | `causal_conv1d-1.7.0-cp312-cp312-linux_x86_64.whl`, sha256 **`deec31254a7430182f248ae1faf51122c73c45232800151436e4f1c1aff39c78`**. The copy in `wheelhouse-50238e5a` has the same hash |
| Extension | `causal_conv1d_cuda…so` sha256 `78e5262a09c87bd57f96f59bb1c6bc5b234997dec7eca786c67294185d038f9c` (137,630,712 B). It equals the RECORD entry |
| Arch (cuobjdump) | fwd, bwd and update each have `sm_80`, `sm_89` and `sm_90` cubins (9 ELF). There is no PTX, as with `code=sm_XX` |
| ABI (nm) | no `std::__cxx11` symbol |
| ldd | `libcudart.so.12` resolves from `/usr/local/cuda`. `libc10`, `libtorch_*` and `libc10_cuda` are resolved by torch at import, not by ldd. The C12 linkage check on the GPU sidecar is item 4 |
| Install | Hash-locked (`--require-hashes --no-deps --no-build --no-index`, lock `causal-conv1d==1.7.0 --hash=sha256:deec3125…`). The freeze diff is only `+ causal-conv1d==1.7.0` |
| Import | The Dockerfile's check, CPU only: `causal_conv1d import ok 1.7.0` |
| pip check | Only the two inherited kev declared conflicts (numpy, sklearn) recorded at add. 100; nothing new |
| **S2a** | Re-bound from `1988f8558f51…f21f` to **`53354e84b613821a57a361841adcff4e5d0aaa7845e66d9eb5fa3bf7e2cdc0da`**. It was computed with the manifest-verified r163 `svc` bundle, the same tree function |

**For the 8h r3 disclosure:**
- `causal_conv1d` 1.7.0 was **compiled locally on Ada from the pinned sdist with the V22-B recipe**, so there is **no binary identity** with the image's build.
- The toolchain differs from the image's. Ada uses Ubuntu gcc 11.4.0 and nvcc 12.4.131, against the image's Rocky 9 CUDA 12.4.1 devel base. Python is 3.12.10, against the image's 3.12.15; that difference is inherited from the runtime.
- The P.4 wheel was refused for (ii): it is sm_89 only.

**Dependent pins:**
- S2a is referenced only in the reports and in the stage record, and no code pin carries it (checked on the code branch).
- The new S2a and the wheel hash enter 8h r3 with the fixed offline settings.
- The tolerances (add. 104 item 5) are written into 8h r3 before any check runs.

**Not done, per the ruling:**
- no GPU use, timing or reliance;
- no compiled-dispatch, FLA or C12 check on the GPU sidecar. That is add. 104 item 4, after the containment proofs and the stage.

## Next

1. **Local's re-check of `59629ee80`** (report `20261220-75-104-n19-n20-fix`). This is gate step 1 for the six short GPU containment proofs.
2. Then the Coordinator's per-proof receipt, then the proofs. The first step of the first proof is CUDA initialisation on driver 545.
3. 8h r3 revision: S2a `53354e84`, the causal_conv1d record and disclosure, and the tolerances.

**Job IDs:** `pbc-20261220-75-r168-cc1d-50238e5a` (ended, pass). **Branches and worktrees:** none added.
