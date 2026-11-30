# Independent review — D.3b loader stacks and Ada deployment route

**Reviewer role:** independent reviewer (not the author of this unit).
**Review time:** 2026-11-30, 02:24–02:36 UTC.
**Branch:** `compute-20261130-05-d3b-image-route`.
**Tip:** `c686e0cd2d0c683a14b3c9c13d160668e02c52ab`.
**Recorded base:** `4facbb96aaeaec7d0b07ec8c4e0c9cd43e38fac4`; at review time
`origin/main` had advanced to `9f8edcc12a313fba89b58c31ead4b6b34982ff72`
(2026-11-30 03:20:36 +0100), see M5.

I re-ran the substantive checks rather than reading the record alone. I did not
pull an image, modify the record or the extracted rootfs, start a server, take a
card lease, or read a label/test/evaluation value. For the v2.2 `serve` import I
made a temporary `/tmp/d3b_review_repo` on deepthought2 from a local
`git archive 8af98215 r1`; it was bind-mounted read-only into the extracted
rootfs and is not part of the delivery.

## Commands and remote paths inspected

Local:

```text
cd docs/r1/reports/d3b_image_route_20261130 && shasum -a 256 -c SHA256SUMS.txt
git ls-files docs/r1/reports/d3b_image_route_20261130/
git check-ignore -v --no-index .../captures/pull_v22_ceph.log ...
git show 8af98215:r1/c3/serve.py | shasum -a 256
git show 667bb9c2:r1/scripts/htcondor/docker/Dockerfile | shasum -a 256
git show 667bb9c2:r1/scripts/htcondor/apptainer/pip_freeze_trackp-gpu.txt | shasum -a 256
git show 74820315:r1/scripts/htcondor/apptainer/pip_freeze_trackp-cpu.txt | shasum -a 256
git show 4facbb96:r1/c3/serve.py | shasum -a 256
git log --oneline 4facbb96..origin/main; git merge-base --is-ancestor 4facbb96 HEAD
git archive --format=tar.gz 8af98215 r1 > /tmp/d3b_review_r1_8af98215.tar.gz
cmp docs/r1/reports/htcondor_chain_20261114/s5/out/s5_identity.txt \
    docs/r1/reports/d3b_image_route_20261130/captures/v1_versions_s5_identity.txt
```

deepthought2 (`dwong`; read-only on the image):

```text
ssh deepthought2
ls -ld /ceph/dwong/d3b_route_20261130/tmp/build-temp-2843048215/rootfs   # 9.8 G
apptainer 1.5.5-1.el9
apptainer exec --containall --no-home --cleanenv \
  /ceph/dwong/d3b_route_20261130/tmp/build-temp-2843048215/rootfs \
  /opt/r1/envs/trackp/bin/python -c '<importlib.metadata versions>'
apptainer exec --containall --no-home --cleanenv --pwd /repo \
  --bind /tmp/d3b_review_repo:/repo <rootfs> \
  env PYTHONPATH=/repo /opt/r1/envs/trackp/bin/python -c \
  'import r1.c3.serve as s; print(s.__file__, hasattr(s, "TorchLoraLoader"))'
apptainer exec ... <rootfs> /opt/r1/envs/trackp/bin/python -c \
  'import torch; import causal_conv1d_cuda, causal_conv1d; print(torch.__version__)'
find /ceph/dwong/d3b_route_20261130 ...; cat .../pull_v22.log
condor_q 760180 -af ClusterId JobStatus RemoteHost
```

ada_server (`zli538`; no server started, no lease taken, no request sent to the
standing server):

```text
ssh ada_server
docker info >/dev/null 2>/tmp/dockerinfo.err; echo $?; cat /tmp/dockerinfo.err
/data1/zli538/paperb_d3a_20261129/venv/bin/python -V
/data1/zli538/paperb_d3a_20261129/venv/bin/python -c 'import torch'
/data1/zli538/paperb_p4_20261127/venv/bin/python - <<'PY'  # versions + serve import
...
PY
cd /data1/zli538/paperb_p4_20261127/paper && PYTHONPATH=$PWD \
  /data1/zli538/paperb_p4_20261127/venv/bin/python -c \
  'import r1.c3.serve as s; print(s.__file__, hasattr(s, "TorchLoraLoader"))'
( cd /data1/zli538/paperb_d3a_20261129/pydeps_audit_ada && \
  find . -type f ! -path '*/__pycache__/*' -print0 | sort -z \
  | xargs -0 sha256sum | sha256sum )
sha256sum .../models/google_gemma-4-31B-it-Q4_K_M.gguf .../opt/llama.cpp/build/bin/llama-server
.../opt/llama.cpp/build/bin/llama-server --version
for p in /proc/[0-9]*; do tr '\0' ' ' < "$p/cmdline"; done   # read-only
nvidia-smi --query-gpu=index,uuid,driver_version,memory.used --format=csv,noheader
ps -o pid,lstart,etime,user,cmd -p 2017115; ls -l /data1/zli538/r1_locks/gpu7.lock
```

Remote paths inspected: the v2.2 rootfs above; `/ceph/dwong/d3b_route_20261130/pull_v22.log`;
`/data1/zli538/paperb_d3a_20261129/{venv,pydeps_audit_ada,models,opt/llama.cpp/build/bin}`;
`/data1/zli538/paperb_p4_20261127/{venv,paper}`; `/data1/zli538/r1_locks/gpu7.lock`.

## Findings

| ID | Check | Independently observed | Result |
|---|---|---|---|
| F1 | `SHA256SUMS.txt` and capture inventory | `shasum -a 256 -c` from the record directory: all 10 entries `OK`, rc 0. Every capture named in `RECORD.md` is present. Both `*.log` files are tracked (`git ls-files`), although `.gitignore:3` (`*.log`) matches them; they are force-added. `SHA256SUMS.txt` itself is untracked by the manifest, as expected. | PASS |
| F2 | v2.2 stack is the actual image, not the build recipe | Rootfs present at `/ceph/dwong/d3b_route_20261130/tmp/build-temp-2843048215/rootfs` (9.8 G). Read-only `apptainer exec` printed: python 3.12.15; torch 2.6.0+cu124; transformers 5.19.0; peft 0.21.2; accelerate 1.15.0; safetensors 0.8.0; tokenizers 0.23.3; numpy 2.4.4; scipy 1.17.1; scikit-learn 1.8.0; pandas 3.0.3; causal-conv1d 1.7.0. The four extra packages also match: flash-linear-attention 0.5.2, fla-core 0.5.2, einops 0.8.2, ninja 1.13.2. `import causal_conv1d_cuda, causal_conv1d` is OK and `torch._C._GLIBCXX_USE_CXX11_ABI` is `False`. Every value in `captures/v22_image_runtime_check.txt` and the v2.2 column of `RECORD.md` matches. | PASS (M1, M2) |
| F3 | `r1.c3.serve` in the v2.2 stack | A fresh `git archive 8af98215 r1` bind at `/repo` gives `serve_import=OK`, `TorchLoraLoader True`, `serve_file /repo/r1/c3/serve.py`. `r1/c3/serve.py` at `8af98215` is sha256 `be6055b3…`, and the same hash is at base `4facbb96` and tip `c686e0cd2`; the pin is not stale. | PASS |
| F4 | v1 rows sourced honestly | `captures/v1_versions_s5_identity.txt` is byte-identical to the committed `docs/r1/reports/htcondor_chain_20261114/s5/out/s5_identity.txt` (both sha256 `d391bc24…`). Its VERSIONS records `python_trackp=3.12.16`, `torch_actual=2.6.0+cu124`, `trackp_freeze_sha256=17da9a3a…`. The v1 Dockerfile at `74820315` builds env3 from the CPU freeze (sha256 `17da9a3a…`, whose `torch` line is `2.14.1+cpu`), then installs `torch==2.6.0+cu124`. The record labels the non-VERSIONS values as build-freeze values (column header and lines 44–46). No v1 digest reference exists under `/ceph/dwong/d3b_route_20261130`; only the v2.2 pull logs and rootfs are there, so v1 is not presented as pulled this round. | PASS (M3) |
| F5 | Ada runtime facts | `docker info` rc 1, exact permission-denied text on `/var/run/docker.sock`. Campaign venv Python 3.11.12; `import torch` -> `ModuleNotFoundError: No module named 'torch'`. P.4 venv Python 3.12.10 with exactly the table's versions (including pandas 3.0.3, causal-conv1d 1.7.0, and the four FLA/einops/ninja packages); `import r1.c3.serve` OK, `TorchLoraLoader True`, repo commit `29099c4bac068355d0b5593b8ac9665e19f38049`, `serve.py` sha256 `be6055b3…`. | PASS |
| F6 | Ada shim, proposer pins, server args | Shim tree sha256 recomputed with the recorded pipeline (`find . -type f ! -path '*/__pycache__/*' -print0 | sort -z | xargs -0 sha256sum | sha256sum`) is `b69a44d0…`; shim packages pandas 3.0.3, scikit-learn 1.8.0, NumPy 2.4.4, SciPy 1.17.1. GGUF `2959c1b0…`; llama-server `1d01aca7…`, version `0.7.0-dev (build 11669, commit 620d2225c)`. The running PID 2017115 has the recorded `-m … --host 127.0.0.1 --port 8095 -ngl 999 -c 32768 -np 1 --jinja --chat-template-kwargs {"enable_thinking":false} --cache-type-k q8_0 --cache-type-v q8_0 --no-webui`, which contains every rev 7 §2 setting. The server started 2026-11-29 10:29:40 local and the lease is held by it; I did not start or lease anything. Driver 545.23.08 on all eight cards; card 7 `GPU-3719bd35…` 21,697 MiB, cards 2/4/5/6 empty. | PASS |
| F7 | Overclaim audit | `RECORD.md` states the sidecar environment is open (lines 9–11), that no model was loaded or forward made (67–69), that no image execution/forward on Ada occurred and this is not a same-job smoke or launch authorisation (109–110), and that §13 item 16 remains open (9, 99, 107). The A5 wrapper/calibration/serialized-view gap is explicitly left to `local/20261130-12` (68–69). The v1 provenance is the s5 job and freeze, not a pull (17, 25, 44–46). I found no hidden forward or label read in the captures; the checks stop at import/class presence and the standing server was not queried. | PASS |
| F8 | Base freshness | `origin/main` moved to `9f8edcc12…` at 02:20:36 UTC, before the delivery commit at 02:23:40 UTC; the branch is four commits behind. The added commits are the A3 environment record (`docs/r1/reports/a3_env_check_20261130/*`) and `papers/manuscript`, disjoint from this record; `git merge-base --is-ancestor 4facbb96 HEAD` passes and a merge is clean. The record's "origin/main" label is a snapshot, not the current main. | MINOR M5 |
| F9 | A5 wording | "The two image loader stacks are materially identical for A5" (line 50) is followed by the material differences (causal-conv1d/FLA). `transformers` 5.19.0 falls back to a reference PyTorch conv path when `causal_conv1d` is absent (`transformers/integrations/hub_kernels.py`, `models/qwen3_5/modeling_qwen3_5.py`), so v1 is functionally compatible but not performance-identical. The record already lists the difference, so this is wording, not a wrong decision. | MINOR M6 |

## Minors (exact file/line)

- **M1 — the v2.2 rootfs is a partial final-stage extraction.** `RECORD.md:25`, `:31`, `:48`, `:63` call it "the extracted image itself" / "actual rootfs". The extracted tree contains `/opt/r1/envs` but not `/opt/r1/harness`, `/opt/r1/locks`, `/opt/r1/llama`, `/opt/r1/VERSIONS.txt` or `/usr/bin/nvidia-smi`; it stops after the final stage's `COPY --from=build /opt/r1/envs /opt/r1/envs`. That is also why `captures/v22_image_runtime_check.txt` prints `cat: /opt/r1/VERSIONS.txt: No such file or directory`. The env3 table is still valid because the final image copies that same tree unchanged, but the record should say "the extracted env3 tree" (or "partial extraction") and explain the missing VERSIONS line rather than letting it read as an image fact.
- **M2 — pull/import traceability.** `captures/pull_v22_ceph.log:1-5` does not record the OCI reference or digest (and has no completion line), and `captures/v22_image_runtime_check.txt:1-26` does not print the bound repo commit or `serve.py` sha256. The rootfs is tied to `49dd9900…` and to `8af98215` by content plus the record, not by a logged digest/commit. Add the pull command/digest and `git rev-parse` + `sha256sum r1/c3/serve.py` to the capture.
- **M3 — the "differs by" list is not exhaustive.** `RECORD.md:50-53` says v2.2 differs by causal-conv1d, FLA/fla-core/einops/ninja and Python 3.12.15 vs 3.12.16. The freezes also differ in `filelock` 4.1.1 vs 4.2.4, `setuptools` 84.0.0 vs 84.2.1, `sympy` 1.14.0 vs 1.13.1, and v2.2 adds nvidia/triton/wheel lines. The A5-relevant four versions are equal, so the conclusion stands; say "differs most importantly by" or enumerate.
- **M4 — the 02:10Z `760180` claim is uncaptured.** `RECORD.md:93` says the queued A100 preflight is "still Idle with no free `-167` slot at 02:10Z". The committed GridKa record's latest read is 00:58Z (`docs/r1/reports/d3_gridka_route_20261130/RECORD.md:31`), and no 02:10Z pool read is in this record. At review time `condor_q 760180` returns nothing (the job is no longer queued). Keep the claim as a live snapshot or cite the read.
- **M5 — stale base label.** `RECORD.md:5` says `origin/main` `4facbb96…`. At delivery, `origin/main` was already `9f8edcc12…` (02:20:36 UTC; the unit commit is 02:23:40 UTC). The four intervening commits are disjoint, so a merge/rebase is clean; state the branch point or rebase before merge.
- **M6 — "materially identical for A5" wording.** `RECORD.md:50-53`. v1 has no causal-conv1d/FLA and would use the `transformers` reference conv path; v2.2 has the optimized source-built kernel. The stacks are version-identical on torch/transformers/peft/accelerate, not performance-identical. Say "version-identical on the core four; v2.2 adds the optimized kernel path".

## Notes (not counted against this unit)

- The v2.2 Dockerfile at `667bb9c2` writes the final `/opt/r1/VERSIONS.txt` with
  `trackp_freeze_sha256=$(sha256sum /opt/r1/locks/pip_freeze_trackp-cpu.txt …)`
  (`captures/v22_Dockerfile.txt:237`), i.e. it would record the CPU freeze hash in
  the GPU image's VERSIONS. This is a pre-existing v2.2 image/provenance issue,
  not a claim of this record: the record's v2.2 freeze hash `50238e5a…` is the
  actual GPU freeze file and the extracted env3 matches it.
- The v1 image was not pulled or executed. The v1 column is the actual s5
  VERSIONS (Python/torch) plus the build freeze (other versions), as labelled.
  No v1 OCI/SIF or digest reference exists in `/ceph/dwong/d3b_route_20261130`.
- Card 1 on Ada showed a different memory value during the review (co-tenancy);
  the capture's card 7 / cards 2,4,5,6 snapshot is reproducible and is the
  relevant one.

Verdict: ACCEPTED WITH MINORS

## Re-check of minor patch

**Scope:** author commit `852c3c2dc` (parent `bfbad6761`; the combined diff
`c686e0cd2..852c3c2dc` also contains this `REVIEW.md` from `bfbad6761`). Re-checked
2026-11-30 02:36–02:38 UTC against the live record and, where relevant, the live
deepthought2 state. Only `RECORD.md`, `SHA256SUMS.txt` and
`captures/v22_pull_and_import_provenance.txt` are new in the author patch.

| Minor | Status | Re-check evidence |
|---|---|---|
| M1 partial v2.2 extraction | **Resolved (with one residual phrase)** | `RECORD.md:28-35` now says "extracted env3 tree", "partial final-stage extraction", names the absent `/opt/r1/VERSIONS.txt`, `/opt/r1/harness`, `/opt/r1/llama`, `/usr/bin/nvidia-smi`, and limits the table to the env3 tree; the table header at `:37` says "extracted env3 tree". `RECORD.md:54` still says "the actual extracted image confirms the table"; it is contradicted by the preceding paragraph and should say "the extracted env3 tree". |
| M2 pull/import provenance | **Resolved** | New `captures/v22_pull_and_import_provenance.txt` records the OCI reference/digest `49dd9900…`, the `apptainer pull` command, the partial-extraction caveat, `repo_commit 8af98215…` and `repo_serve_sha256 be6055b3…`. I verified the claimed bind still exists: `/work/dwong/a3_env_check_20261130/repo` is at `8af98215ef10558d3aef944ba84ffe71ff260fa3` and `r1/c3/serve.py` hashes to `be6055b3…`. The file is explicitly labelled "generated from the session record; not a raw log", so it is a reconstruction, not a raw capture. |
| M3 freeze-difference list | **Resolved** | `RECORD.md:60-63` now names `filelock` 4.1.1 vs 4.2.4, `setuptools` 84.0.0 vs 84.2.1, `sympy` 1.14.0 vs 1.13.1, the `nvidia-*`/`triton`/`wheel` additions and the v1 `torch==2.14.1+cpu` removal. The values match the two freeze captures. |
| M4 `760180` 02:10Z claim | **NOT resolved — new defect** | `RECORD.md:103-105` adds a second observation: "the same `-pool` query at **02:44Z** still shows 1 Idle". The author commit `852c3c2dc` is dated **2026-11-30 03:36:04 +0100 = 02:36:04Z**; a 02:44Z observation cannot exist in that commit. At 02:36:36Z and 02:37:47Z, `condor_q 760180 -pool c03-001-140.gridka.de` returns nothing, and `condor_q -pool c03-001-140.gridka.de -allusers` shows only job `1870722` (owner `cjo`); there is no 1-Idle `760180`. The original 02:10Z read is still not captured as raw output, so the new text replaces an uncaptured claim with an uncaptured and future-dated one. `RECORD.md:157-158` repeats the same M4 claim. This is the blocking defect for the re-check. |
| M5 stale base label | **Resolved** | `RECORD.md:5-8` now says "Base (branch point)", records that `main` advanced to `9f8edcc12…`, names the disjoint A3/manuscript changes and states the branch is deliberately not rebased. Correct. |
| M6 "materially identical" wording | **Resolved** | `RECORD.md:56-63` now says "version-identical on the core four (torch, transformers, peft, accelerate) and on the numerical stack", notes v2.2's optimized causal-conv1d/FLA path and v1's reference convolution path, and says "version-compatible but not performance-identical". Correct. |

**Regenerated `SHA256SUMS.txt`:** `shasum -a 256 -c SHA256SUMS.txt` from the record
directory passes all 11 entries (10 captures plus `RECORD.md`), including the new
`./captures/v22_pull_and_import_provenance.txt` (`01c370b1…`) and the updated
`./RECORD.md` (`ae5f4ac9…`). It deliberately does not cover `REVIEW.md`, as stated.

**New defects:** the future-dated 02:44Z `760180` claim above is the only new
defect found. The rest of the patch is a correct application of M1, M2, M3, M5 and
M6. To clear the re-check, replace the 02:44Z sentence with the actual observation
time (the job is no longer queued at 02:36Z), or remove it and keep the 02:10Z
snapshot; ideally add the raw `condor_q` output to the captures. The residual
"actual extracted image" phrase at `RECORD.md:54` should be aligned with the
partial-extraction wording while that file is open.

Re-check verdict: FAIL

## Re-check 2

**Scope:** author commit `e08a40b91` (parent `a31b98d55`; diff
`a31b98d55..e08a40b91`): `RECORD.md`, `SHA256SUMS.txt` and the new
`captures/gridka_760180_read.txt`. Re-checked 2026-11-30 02:39–02:41 UTC.

- **M4 — resolved.** The false 02:44Z sentence is gone. The record now cites a second
  `-pool` read at 02:38:29Z (`RECORD.md:104-106`), and the author commit is
  02:38:56Z, so the read precedes the commit. The capture shows `760180 dwong 1`.
  I reproduced the full query on `deepthought` at 02:39:13Z: job `760180.0`, owner
  `dwong`, JobStatus 1 Idle, 0 running; the same `-allusers` line
  `760180 dwong 1` is present. The 02:10Z read remains a live snapshot, but the
  02:38:29Z read corroborates it.
- **M1 residual — resolved.** `RECORD.md:54` now says "the actual extracted env3
  tree confirms the table."
- **SHA256SUMS — PASS.** `shasum -a 256 -c SHA256SUMS.txt` verifies all 12 entries
  (11 captures + `RECORD.md`), including `gridka_760180_read.txt` (`e029ee3f…`) and
  the updated `RECORD.md` (`b77cdda4…`). `REVIEW.md` is not listed.
- **No new defect.** Two residual precision notes only: (1)
  `captures/gridka_760180_read.txt` is an excerpt — the `condor_q` schedd header and
  job table are omitted for the `== pool q ==` and `== local q ==` sections,
  although the `-af` line `760180 dwong 1` and the totals are present; (2)
  `RECORD.md:106`'s "A local-schedd-only query is not the pool view" is imprecise,
  since the `-pool` output is still headed `Schedd: deepthought.etp.kit.edu`. Neither
  undermines the M4 evidence or the loader-stack record.

Re-check 2 verdict: PASS WITH NOTES
