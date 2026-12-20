# compute/20261219-75 add. 104 item 1: P.4 Ada `causal_conv1d` wheel FAILS V22-B on the arch list (sm_89 only). Choice **(i)**, made once and before any timing. sdist build job submitted on Ada (CPU only)

**Task:** compute/20261219-75, add. 104 items 1–2 (Science ruling `B4F_SIDECAR_CAUSAL_CONV1D_SCIENCE_RULING.md`). This runs in parallel to Local's re-check of `59629ee80`.
**wait:** Ada build job `pbc-20261220-75-r168-cc1d-50238e5a` (tmux, pane 3099023), CPU only, bounded by `timeout 5400`. It is not a GPU proof. Evidence: this directory.

## (ii) Read-only provenance check of the P.4 wheel against R1-TRACKP-IMAGE-V22-B

The read was `read168.sh` → `read168.out`, at 08:21:36Z, read-only, with nothing written under `paperb_p4_20261127`.

| Element | V22-B requires | P.4 Ada build (26 Nov) | Verdict |
|---|---|---|---|
| Source | sdist sha256 `32027584…cd32b` | `causal_conv1d-1.7.0.tar.gz` sha256 `32027584…cd32b`; setup.log `…tar.gz: OK` | verifies |
| torch | 2.6.0+cu124 | venv torch `2.6.0+cu124`, cuda 12.4, git `2236df17` | verifies |
| ABI | `_GLIBCXX_USE_CXX11_ABI=0` | 0 `__cxx11`-mangled undefined symbols in the installed `.so` | verifies (by symbols) |
| **Arch list** | **`8.0;8.9;9.0`** | **`cuobjdump --list-elf`: `sm_89` only (3 ELF); ptxas compiled "for 'sm_89'"** | **does NOT verify** |
| Wheel | n/a | `8f676dbd…3e6f` (29,992,277 B); `.so` `c152a74a…8049` equals the RECORD entry | recorded |

**One element fails, so (ii) is refused and the choice is (i):** build from the hash-verified sdist 1.7.0 with exactly the V22-B flags. This is chosen once, now, before any timing. Nothing was copied from the P.4 wheel.

## (i) The build job (`rt168.sh`, sha256 `a08fc017…ab92`)

**Guards.** The job stops before building if any of these fails:
- the runtime S2a is still `1988f855…` (unchanged since r163);
- no `causal_conv1d` is installed and none is in `wheelhouse-50238e5a`;
- the reused pinned `svc` bundle of r163 passes its manifest (owner canon `f9c235462`: reuse pinned bundles).

**Source.**
- The sdist is **copied** from the P.4 HOLD directory, read access only. Its sha256, size and mtime are recorded before and after, and the job fails if they differ.
- The copy is verified against the pinned `32027584…`.

**V22-B recipe, exactly:**
- the Dockerfile's `setup.py` patch, which removes the gencode list so that `TORCH_CUDA_ARCH_LIST` drives the build;
- `CAUSAL_CONV1D_FORCE_BUILD=TRUE`, `CAUSAL_CONV1D_FORCE_CXX11_ABI=FALSE`, `TORCH_CUDA_ARCH_LIST="8.0;8.9;9.0"`;
- `CXXFLAGS` and `TORCH_CXX_FLAGS` = `-D_GLIBCXX_USE_CXX11_ABI=0`;
- `python setup.py bdist_wheel`, with the runtime's torch 2.6.0+cu124, setuptools 84.2.1, wheel 0.48.0 and ninja 1.13.2;
- CUDA toolkit 12.4 (Ada's nvcc is V12.4.131, the same as the image's 12.4.1 devel base) and Ada's gcc 11.4.0;
- run under `unshare -rn`, so with no network;
- `MAX_JOBS=8` and `nice 10`. These set parallelism only and do not change the output.

**Records the job keeps:**
- nvcc and gcc versions;
- the effective compile lines and flags;
- the build-log sha256;
- the wheel sha256 and file list;
- `cuobjdump` ELF and PTX lists;
- `nm` (the job fails on `std::__cxx11`);
- `ldd`.

**Install and checks:**
- The wheel is copied into `wheelhouse-50238e5a`, with the copy hash verified.
- Install is hash-locked: `--require-hashes --no-deps --no-build --no-index`.
- The Dockerfile's import check runs CPU-only.
- The freeze diff must be only `+ causal-conv1d==1.7.0`.
- The job fails unless all of `sm_80`, `sm_89` and `sm_90` are present.
- `pip check` is run, and S2a is re-bound.

**Not done here, per the ruling:**
- No GPU, no timing and no reliance.
- The compiled-dispatch, FLA and C12 checks come after the containment proofs and the stage (add. 104 item 4).
- Dependent pins and the 8h r3 disclosure follow the job result.

**Next:**
- Read the job result, with ≥ 5 min Ada spacing, then publish the build record and the new S2a.
- Local's re-check of `59629ee80` (report `20261220-75-104-n19-n20-fix`) gates the six short GPU proofs.

**Job IDs:** `pbc-20261220-75-r168-cc1d-50238e5a`, pane 3099023, on ada_server. Journal intent and submitted are both recorded. **Branches and worktrees:** none added.
