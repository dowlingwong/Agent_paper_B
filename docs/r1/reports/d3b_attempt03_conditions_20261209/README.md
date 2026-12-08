# D.3b attempt-03 pre-launch conditions C2–C5 (Compute record)

**Task.** `compute/20261208-01`, HOLD section (9 Dec 00:45) and the
attempt-03 recheck `review-20261209-d3b-attempt03-recheck-claude` @ `e465e9e9`
(`D3B_PROD_ATTEMPT03_WRAPPER_RECHECK_20261209.md`).
**Base.** record branch from `compute-20261208-d3b-attempt03-prep` @
`a2531afbda07abb9dfcfcd9f1b086a1b43c21db8`; published `origin/main`
`f8c0680d1cb44b3ada7c181d4627c548a72f5514` at the C4 preflight.
**Scope.** Conditions C2–C5 only. **C1 is the author/coordinator decision on
a02 chunk 01 and is still pending.** No attempt 03 was launched; no production
chunk, campaign, GPU lease, sealed-root write, label or test read occurred.

## Result (five lines)

- **C2 PASS.** The host `make_launch.py` now accepts `--retry-ledger FILE`,
  refuses a wrong chunk identity and a non-current last entry, and the wrapper
  installs the two prepared a02 ledgers for tags 01 and 02 only. Both ledgers
  pass the signed `evidence_accounting.check_retry_ledger`; a forged loss
  receipt is refused.
- **C3 PASS.** One real worker per roster node (all seven) ran under the
  generated `env -i` allowlist, the wrapper's exact exports, `taskset -c 64-79`
  and `CUDA_VISIBLE_DEVICES=GPU-5357dc5f…`: rc 0, `success=true`, Python
  3.11.12, 0.83–1.03 s each, no campaign and no metric value read.
- **C4 PASS.** Under the same allowlist: `ldd` on the pinned `llama-server` has
  no "not found"; the P.4 interpreter (torch 2.6.0+cu124) sees one RTX 6000
  Ada on card 5; the wrapper's `D3B_PREFLIGHT_ONLY=1` pass completed at
  `git fetch` main `f8c0680d`, authority, namespaces and the frozen analysis
  suite.
- **C5 PASS, with one disclosed hash change.** Host copies are the reviewed
  `start_supervisor.sh` `e51c777b…` and the C2 wrapper `d5120c4e…`, both mode
  755; `launch-env-names.txt` records `wrapper_sha256=d5120c4e…`. The pre-C2
  review named `bf32f6e4…`; C2 necessarily changes the wrapper, so the
  re-review must bind `d5120c4e…` (the only wrapper change is the tag-01/02
  ledger argument).
- **No held time added.** Total remains 0.616072 h; the 45 h report falls at an
  attempt-03 total of 44.383928 h. No remote job remains.

## Key hashes

| Item | SHA-256 |
|---|---|
| host `make_launch.py` (C2) | `2e1f2008f8f38c1483791bffb555e46afa5265f81c7e67c761e7da792d5df866` |
| wrapper (C2) | `d5120c4ec26f583b077a9b192a6ad70470f75a4b493317eb505b4747950011f2` |
| `start_supervisor.sh` | `e51c777b2988898abe830b12bc0ed4478991d1dd0c37819a0f196983e24ed3f7` |
| ledger tag 01 (A3/digits_mlp) | `d0efd624ca77727a1bdc501e51831d11c17780208c90f51042cb1e0f2110172b` |
| ledger tag 02 (A5/digits_mlp) | `df375688174ed7901bad6b53f3b2bc1e1851edc64f4110a0f7aab99e4e6df0f0` |
| C2 launch-01 (A3) | `994dfc187a7eac539cd0823a8d2c41280a76c5cd3d8904ce730d6f336901832e` |
| C2 launch-02 (A5) | `8e60e43dd8cec52421ca9a099242b6ff2f442af98069875ffef72397794a132c` |
| C3 summary | `fc2edf99549731e97aa582b24f372c6502b1d1187dab4eb4ce62015e5e8a5bd9` |
| C3 generated launcher | `827b67cac37b89d25db2f33df4c72968386183666055e0d27418823bc5dac497` |
| C4 result | `f2b22c77958805be970b8b54f96c0afcba309dbceb96e3b2921051eb7c739cf6` |
| C5 `launch-env-names.txt` | `df5a2173b52449e17b2cec10970160433afb398ba90c7ac69a99df2d12399841` |
| C5 generated `supervisor_env.sh` | `4f969101589e8522e05cfe13e6b3cf3e574863c283135b60a3e907fa84406f02` |

## C2 — install the a02 ledgers

`captures/c2/make_launch.diff` is the host-tool diff; `captures/c2/wrapper.diff`
is the wrapper diff against `bf32f6e4…` (26 lines). The wrapper passes
`--retry-ledger "$R/auth/retry-ledger-<tag>.json"` only for `TAG` 01 and 02,
fails closed with STOP 80 if the file is missing, and leaves the other twelve
tags on the generated single-current ledger. `make_launch.py` checks the exact
ledger envelope, `run_id`, chunk identity, unique attempt IDs, prior
`infrastructure_lost` entries and the last `{"attempt_id": "a03", "state":
"current"}`; the signed campaign code revalidates every loss receipt inside the
chunk.

The two ledgers are byte copies of the W4 preparation
(`d3b_attempt03_prep_20261209/captures/w4/`). Both positive launch records pass
`check_retry_ledger` with `[('a02','infrastructure_lost'), ('a03','current')]`.
Negative checks: wrong chunk identity refused; last entry `a99 current` refused;
a forged `job_record_sha256` refused by the signed validator. Attempt a used
`a02` as the replacement attempt ID, so the duplicate-ID check fired first; it
was rerun as attempt b with `a99` and the intended last-current check.

## C3 — all seven roster nodes in the exact envelope

The launcher `captures/c3/run-env-20261209a.sh` was made from the C5-generated
`supervisor_env.sh` by replacing only the final `bash <wrapper>` with
`bash run_c3_all.sh <root>`; `bash -n` passed. The run's `env-names.txt` shows
the generated allowlist plus the three names bash adds (`_`, `PWD`, `SHLVL`);
no `HF_HUB_CACHE`, `HUGGINGFACE_HUB_CACHE`, `TRANSFORMERS_CACHE`, `OMP_*`,
`PYTORCH_CUDA_ALLOC_CONF`, `FLA_*`, `CUBLAS_*`, `TRITON_*`, `CUDA_HOME` or
`NVIDIA_VISIBLE_DEVICES`.

| Node | rc | success | interpreter | wall (s) | data_cache |
|---|---|---|---|---|---|
| digits_mlp | 0 | true | 3.11.12 | 0.945 | n/a |
| openml_breast_w | 0 | true | 3.11.12 | 1.025 | yes |
| openml_climate | 0 | true | 3.11.12 | 0.864 | yes |
| openml_credit_approval | 0 | true | 3.11.12 | 0.890 | yes |
| openml_ionosphere | 0 | true | 3.11.12 | 0.833 | yes |
| openml_sonar | 0 | true | 3.11.12 | 0.844 | yes |
| tabular_mlp | 0 | true | 3.11.12 | 0.855 | n/a |

Node sources are the harness `nodes/<node>` trees; OpenML `data_cache` came from
`/data1/zli538/paperb_d3a_20261129/work/data_cache/<node>/data_cache`. Worker
stdout/stderr stay on Ada under the scratch root; only SHA-256 and byte counts
are in `c3-result.json`, and the success test was `val_score:` or
`STATUS=success` in stdout. The check read no metric value.

## C4 — service environment

`captures/c4/run-20261209a/`:

- `ldd.txt`: rc 0, 22 resolved libraries, no "not found"; `libggml-cuda.so.0`
  and `libcudart.so.12`/`libcublas.so.12` resolve from the pinned build and
  `/usr/local/cuda`.
- `torch.json`: `torch 2.6.0+cu124`, `cuda_available true`, `device_count 1`,
  `NVIDIA RTX 6000 Ada Generation`.
- `preflight/driver.log`: `checkout_pass head=ee80538c… main=f8c0680d…`,
  `authority_files_pass`, `staged_tree_rehash_pass static=40 stage=203`,
  `authority_preflight_pass`, `verify_namespaces_pass`,
  `frozen_analysis_suite_pass`, `preflight_only_done`. `preflight.log` is empty
  because the wrapper redirects its output to `$RUN/driver.log`.

Card 5 (`GPU-5357dc5f…`) had 5 MiB and no compute PIDs before and after; no
lease was taken. The torch query created a transient context only.

## C5 — host copies and launcher prepare-only

`captures/c5/run-20261209b/host-copies.txt` records both wrapper copies
(`$R/run_d3b_prod_20261208a.sh`, `…/paperb_d3b_attempt03_prep_20261209/scripts/`)
at `d5120c4e…` mode 755, and `start_supervisor.sh` at `e51c777b…` mode 755.
The prepare-only run chose card 5, fresh root
`…/c5/run-20261209b/root`, attempt `a03`, start tag `01`; it did not start tmux.
`launch-env-names.txt` records `wrapper_sha256=d5120c4e…`,
`generated_env_sha256=4f969101…`, `gpu_uuid=GPU-5357dc5f…`, `start_tag=01`.

**Disclosure.** C5 attempt a failed before any prepare-only work because
`D3B_SESSION` equalled the tmux session running the job and `start_supervisor`
refused the collision (`STOP: tmux session already exists`); no root or job was
created. Attempt b used the production session name
`d3b-prod-20261208-a-a03` and passed. The earlier review's `bf32f6e4…` target
is superseded by `d5120c4e…` because C2 changed the wrapper.

## Tests and checks

- `bash -n` on the wrapper, `start_supervisor.sh`, `c2_install_test.sh`,
  `c3_worker_check.sh`, `run_c3_all.sh`, `c4_env_service.sh`, `c5_prepare.sh`:
  PASS.
- `python3 -m py_compile` on `make_launch.py`: PASS.
- C2 signed-validator positive/negative checks: PASS (see above).
- C3: `C3_ALL_PASS`, 7/7 nodes; C4: `C4_PASS`; C5: `C5_PASS`.
- No `r1/tests` claim beyond the frozen `test_d3_analysis.py` suite that the
  wrapper preflight ran (PASS); this branch adds host-side engineering scripts
  and a docs record, not paper code. Signed paper code remains `ee80538c…`.

## Review verdict

**Not reviewed yet.** This record requests independent review of:

1. the C2 host-tool diff `captures/c2/make_launch.diff` and wrapper diff
   `captures/c2/wrapper.diff` (including the new wrapper hash `d5120c4e…`,
   superseding `bf32f6e4…` in the C5 condition);
2. the C3 per-node evidence and its exact-envelope claim;
3. the C4 service evidence and the C5 host-copy/prepare-only evidence.

C1 remains the author/coordinator decision; attempt 03 is **not** launched.

## What happens next

1. Coordinator/author: decide C1 (a02 chunk 01: §3.1 host loss re-run from tag
   01 vs rev 7 §10 STOP) and route this record for independent review.
2. Reviewer: bind the reviewed wrapper hash `d5120c4e…` (or require a change).
3. Compute after acceptance and C1: launch one fresh attempt 03 from tag 01 with
   the reviewed wrapper and `env -i` launcher; apply the W4 ledgers only under
   the recorded classification; report worker-success counts per campaign and
   halt before the next chunk if any campaign has zero successes; report at
   cumulative 44.383928 h (45 h total).
4. After 14 sealed chunks: stage and run the terminal audit at `052aa576…` on
   deepthought (m2–m5), then the frozen analysis once.

## Idle, running elsewhere and blocked

- **Idle here:** Ada cards 5, 6, 7 empty (5 MiB each); cards 0–4 carry other
  users' processes and were not touched. No Compute tmux session remains.
- **Deepthought:** idle; audit checkout pre-staged at `052aa576`; no audit.
- **TASL-2 / TASL-7:** idle.
- **Blocked:** attempt 03 and chunks 01–14 wait on C1 and the independent
  review; the terminal audit/analysis wait on all 14 sealed chunks.
