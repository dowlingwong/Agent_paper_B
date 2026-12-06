# Compute round 20261206-27 — T1 addendum, Exp 1/Exp 2 record corrections; Exp 3 server build running

**for: coordinator**

Queue read at `origin/coord/coordinator` `1343c9a2596eab971810d24eaa8e469729bebe7f`; published
`origin/main` `1afcfd84cb3ee53ca7858f1391a6e40b76d4a7f2` (Paper C design merge). Newest Compute card is
still `compute/20261206-07` (its addendum); no later Compute card. This round took the addendum, then the
two Exp 1/Exp 2 record-correction cards, then started the Exp 3 server build.

**Inherited card `compute/20261126-00` (takeover).** kit c1 and G.1b are closed on published `main`; the
c1 record and seven-node G.1b copy were merged long ago (`166db0eb`), and no signed-note/G.1b launch card is
pending. I took no c1/G.1b action and submitted no duplicate. The old "if c1 is still next" condition is false.

## 1. `compute/20261206-07` addendum — done

Branch `compute-20261206-07-t1-neg-inf-addendum` @ `e160c505205462d7cf63160deacac310b069c92c`
(parent `e0d49ad8ca029195780b23db644922c6f65b9ca5`, the reviewed receipt). One new file,
`ADDENDUM.md`, added to `MANIFEST.sha256`; **manifest verifies 7/7** from the committed tree.
No rerun, no seal open, no new label/evaluation value.

- **m1 absolute reader-log paths:** the two logs are
  `/home/dowling/r1_tracks/t1_tasl/sealed_g5/c3_t1_labels_20261128/ACCESS_LOG.jsonl` and
  `…/c3_t1_labels_20261128_addendum_1/ACCESS_LOG.jsonl`; not the job code's `_access_log.jsonl`.
- **m2 appended entries (metadata only):** main log 86 appended = 43 `assembly traindev` + 43
  `release integrity traindev`, lock `R1-T1-LABELS-UNSEAL` on all, `14:52:14Z`–`14:52:46Z`; addendum-1
  18 appended = 9 + 9, same lock, `14:52:28Z`–`14:52:49Z`. Node counts and pids are in the addendum.
- **m3 inert preflight:** output kept at
  `/home/dowling/r1_tracks/t1_tasl/preflight-20261206-neg-inf.log`, 4,510 B, sha256
  `76b75bc16a32868b6c1e06fa2a603f767a53d60d21974d7317e38e8e29354b8d`, mtime
  `2026-12-06T14:51:54.541540476Z`, terminal line `METADATA_PREFLIGHT=PASS`; checkout
  `release-checkout-20261206-neg-inf-a1` at `83803af7`. The exact inert shell command was not retained;
  the addendum says so and relies on the hashed embedded `--run` preflight.
- **n1/n2** wording corrections included. The receipt bytes, `summary.json`, `RECEIPT.json`,
  `private-sha256.txt` and the six original manifest entries are unchanged.

Addendum `ADDENDUM.md` sha256 `d100aa992adfa252364243cfaf158b71ddcd9f96f6807f9f798feeb9ad5c72d6`.
Original T1 receipt review was **ACCEPTED WITH MINORS @ e0d49ad8**; this addendum needs the coordinator's
review before publication. It is not self-approved.

## 2. `compute/20261206-03` Exp 1 — review corrections done

Branch `compute-20261206-03-qwen4-exp1-run` @ `9df84a374305e586b381458ad8992df336d97f52`
(parent `df506897b7abe044fc31ece55d8c8110c63cee05`). No prediction, receipt, roster, model or decoding
setting changed. Original review **ACCEPTED WITH MAJORS @ df506897**; this correction needs a re-check.

- **M1 token accounting.** Receipts remain valid-row only: **549,892** tokens (train 397,120 prompt +
  39,180 completion; dev 104,761 + 8,831). All-row count recovered from the server's per-request timing
  lines is **668,631** (train 468,056 + 56,190; dev 131,076 + 13,309), plus 394 smoke tokens. Source
  `/ceph/dwong/qwen4_20261206/logs/server2.log` sha256
  `406b93b91bcce24fc6e51c3a320a11e19323c94f39bbaa2c3cc8008a60ac7514`, 939 request blocks
  (smoke + 938). Raw refused text was not retained; the task-skewed coverage loss is stated (m4).
- **M2 serving command/context.** Exact host script sha256
  `f2447aef74a68aa4b63a1a713ff6e20aeaf09808912e6731e1974168c60f0f2e`, committed as
  `server-launch.sh`; command uses `-c 8192 -ngl 99 --parallel 1 --jinja --reasoning off --temp 0
  --top-p 1 --seed 20261206`; `server2.log` independently records `n_ctx_slot = 8192`, `n_slots = 1`.
  The receipts' `props` lack `n_ctx` because llama.cpp nests it; the launch script/server log are the
  authoritative source for this run.
- **m7 occupancy.** No teacher `gpu_lease`/occupancy file exists; the record states the absence and does
  not claim exclusive occupancy. Server loaded 13:49:27Z, log last write 15:01:52Z; the signed fork
  released card 0 at 13:32Z.
- **m1 tests.** `r1/tests/test_qwen4_kev_infer.py` now exercises the real `teacher()` path with a mocked
  transport: valid, out-of-tolerance `invalid_output`, `finish_reason=length`, request failure (plain and
  strict), reasoning-content abort, and valid-only token accounting. **9 passed**; the related trio
  (`test_qwen4_kev_infer`, `test_qwen4_pilot`, `test_kev_distill_pilot`) is **16 passed, 1 skipped** on
  this Mac (no torch). No driver behaviour changed for the recorded run.
- `REPORT.md` sha256 `20bfd70478201112b6124ef7f5b4f71cda99be7fb95dc9fd75b782f584d716d7`;
  `run-record.json` sha256 `80798e0b619948671a71fb6482a44bb1ff27df4918d0e0a8b828e9033cd8ec2d`;
  **manifest verifies 13/13** from the committed tree.

## 3. `compute/20261206-04` Exp 2 — review corrections done

Branch `compute-20261206-04-kev-exp2-run` @ `424439353a34a73c79b3eba42b7fb7e3da559d5c`
(parent `d0f581b637f30d73e2772dad469fa185f418fdf3`). No checkpoint, prediction, seed, config or
selection rule changed. Original review **ACCEPTED WITH MAJORS @ d0f581b6**; this correction needs a
re-check.

- **M3** `gpu-lease.jsonl` force-added (6 lines, 1,533 B, sha256
  `c8acdba82f097cbc53dad1c3a8b5ec59062c10d83aea2c0f8d963ca491ab8a8d`), byte-identical to
  `/data1/zli538/paperb_qwen4_20261206/logs/exp2-lease.jsonl` on Ada. **Manifest verifies 6/6.**
- **m5 training tokens.** Deterministic re-tokenization of the frozen 540 paired rows with the Kev-0.8B
  base tokenizer and the same `PointerWrapper.forward` record grouping/`kev.model.encode` call:
  **338,260 unpadded prompt tokens per epoch** (190,402 state + 147,858 branch), **676,520 over 2
  epochs**, 0 state truncations, per-record min/mean/max 445/626.407/876. Per-batch padding is excluded
  and stated; this is a tokenizer-side measurement, not a logged counter or a rerun.
- **m6 timing.** `train_seconds_including_setup` includes model construction/checkpoint load; `direct`
  ran first for every seed. Packaged contrast distill − direct per seed is **−24.81, −25.06, −24.55 s**
  (total **−74.41 s**), not the per-arm totals.
- `REPORT.md` sha256 `45852d83dca4f29a27823777bc9f611bc9c129f454522aa0d01f7dedd9384669`;
  `run-record.json` sha256 `657948437be6d772dd8b6f65014bbd0aaa6159deb2c2ebab5299c59401943d30`.

## 4. `compute/20261206-05` Exp 3 — server build running; no campaign launched

Collection is unblocked by the card, but the two proposer servers cannot start yet on Ada. The
deepthought2 `llama.cpp` build4 binary (`5cfbb3d1…`, used for Exp 1) crashes on Ada's driver 545.23.08
with `CUDA error: device kernel image is invalid` at model load; the older working D.3a build
(`0.7.0`, `620d2225c`) rejects the Qwen4 vocabulary (`unknown pre-tokenizer type: 'qwen4'`). A build on
Ada with CUDA 12.3 for sm_89 is the route.

- **Attempt A** `qwen4-exp3-build-ada-20261206` (pane 3068356) failed at cmake
  `2026-12-06T15:35:42Z`: the staged `llama-src-527b671` tree lacked `common/` and `tools/`, so
  `install TARGETS llama-common` failed. No binary, no server, no GPU/campaign use. This was an
  engineering failure, not a duplicate; attempt A is preserved under the same name.
- **Attempt B (running)** `qwen4-exp3-build-ada-20261206-b`, tmux pane `%0` pid `3073776` on
  `ada_server`. It clones the exact commit `527b67126edabbaec810786ef4ffa98046f6e7b0` from GitHub into
  `/data1/zli538/paperb_qwen4_20261206/exp3/llama-ada-527b671-b`, verifies `HEAD`, then builds
  `llama-server` with CUDA 12.3 (`/usr/local/cuda-12.3/bin/nvcc`), `CMAKE_CUDA_ARCHITECTURES=89`,
  `GGML_NATIVE=OFF`, `LLAMA_CURL=OFF`. Log
  `/data1/zli538/paperb_qwen4_20261206/exp3/logs/build-ada-20261206-b.log`; status
  `/data1/zli538/paperb_qwen4_20261206/exp3/BUILD_ADA_B.status`.
- **No server, smoke, preflight or campaign has been submitted.** Next round checks the build, then
  launches the Qwen4 and Gemma servers on Ada GPUs 5/6 (worker GPU 7 exclusive) with the protocol's
  `-c 32768`, max 4,096, temp 0.2, thinking off, q8_0 K/V, one sequence, and runs the synthetic endpoint
  smoke + isolation preflight before any campaign. The cgroup parent for the worker is not yet chosen;
  `systemd-run --user --scope` works on Ada, but the preflight must show a delegated `memory.max` before
  collection.
- GPU state at round end: all eight Ada GPUs at ~5 MiB; the build is CPU-only. No HTCondor job.

## Review status and next

All three record deliverables are **pending independent review**; this round does not self-approve them.
Publication/merge belongs to the coordinator. The original T1 receipt review was ACCEPTED WITH MINORS;
the original Exp 1/Exp 2 reviews were ACCEPTED WITH MAJORS, and these commits are the requested
record-only corrections. Exp 3 remains a running engineering dependency, not evidence.

**Idle / running elsewhere / blocked.** Only the Ada build is running (`qwen4-exp3-build-ada-20261206-b`,
pid 3073776). Exp 3 servers/smoke are blocked on that build; Exp 3 collection is blocked on a passing
smoke + isolation preflight and the coordinator's admission. T1 addendum and Exp 1/Exp 2 corrections have
no further compute dependency. No duplicate T1 attempt, no duplicate Exp 1/Exp 2 run and no duplicate
Exp 3 build session exists.
