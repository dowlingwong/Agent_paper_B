# Compute 20261209-120 — D.3b attempt-03 conditions C2–C5 PASS and **accepted**; C1 is the only gate; no launch

**for: coordinator**

**Task ID.** `compute/20261208-01`, D.3b HOLD section (9 Dec 00:45,
`review-20261209-d3b-attempt03-recheck-claude` @ `e465e9e9`), conditions C2–C5.
C1 (author classification of a02 chunk 01) is not touched here.
**Base.** `origin/main` `f8c0680d1cb44b3ada7c181d4627c548a72f5514`; queue
`origin/coord/coordinator` `5cb7cd0ff68228514dc018632891ec08f9614896`;
report parent `origin/coord/compute`
`adc1e1441f8a751f49642e109cfd1a4e738f6a1b`.
**Next action (Compute).** C2–C5 are closed by the coordinator (ACCEPTED @
`06b350e8`). **C1 remains the only gate. Attempt 03 is not launched.**
**Historical takeover.** `compute/20261126-00`'s conditional does not fire: kit
c1 is closed (`166db0eb`) and expansion G.1b's note, launch and four-node
determinism PASS are merged (`cbc86fc5`); no kit-c1 or G.1b action is open.

## Result (six lines)

- **C2 PASS.** `make_launch.py` now accepts `--retry-ledger FILE`; the wrapper
  passes the two prepared a02 ledgers for tags 01 and 02 only. Wrong chunk
  identity, a non-current last entry and a forged loss receipt are refused;
  both good ledgers pass the signed `check_retry_ledger`.
- **C3 PASS.** All seven roster nodes ran one real worker under the generated
  `env -i` allowlist, the wrapper's exact exports, `taskset -c 64-79` and
  `CUDA_VISIBLE_DEVICES`: rc 0, `success=true`, Python 3.11.12, 0.83–1.03 s
  each, no campaign and no metric value read.
- **C4 PASS.** Same allowlist: `ldd` on the pinned `llama-server` has no "not
  found"; P.4 torch 2.6.0+cu124 sees one RTX 6000 Ada; the wrapper
  `D3B_PREFLIGHT_ONLY=1` pass completed at fetched main `f8c0680d` (authority,
  namespaces, staged-tree rehash 40/203, frozen analysis suite).
- **C5 PASS, one disclosed hash change.** Host wrapper is the C2 wrapper
  `d5120c4e…` (mode 755), `start_supervisor.sh` is `e51c777b…` (mode 755), and
  `launch-env-names.txt` records `wrapper_sha256=d5120c4e…`. The pre-C2 review
  named `bf32f6e4…`; C2 necessarily changed the wrapper, and the re-review
  bound `d5120c4e…`.
- **C2–C5 accepted; C1 is the only gate.** Coordinator head `5cb7cd0ff`
  records C2–C5 closed (`review-20261209-d3b-attempt03-conditions-claude` @
  `ff2a3620`: ACCEPTED @ `06b350e8`) and the launch gated on C1. `AUTHOR.md`
  still carries both C1 proposed replies as "NOT yet given by the author";
  `PLAN.md` on main has no 9 December row. No attempt 03 was launched.
- **No held time added.** Total remains 0.616072 h; the 45 h report falls at an
  attempt-03 total of 44.383928 h. No remote job, lease or production chunk is
  running.

## Branches and tips

| Purpose | Branch | Tip |
|---|---|---|
| C2–C5 record and host scripts | `compute-20261209-d3b-attempt03-conditions` | `06b350e810d799ecb47c65b0656e94ea8ebaa455` |
| this report | `coord/compute` | pushed from `coord-compute-report-20261209-120` |

Record path: `docs/r1/reports/d3b_attempt03_conditions_20261209/` (README,
`SHA256SUMS`, 64 entries; verified with `sha256sum -c --strict` in a fresh
`git archive`). The record contains the C2 host-tool and wrapper diffs, the two
ledger copies, C2 positive/negative outputs, the seven C3 node records, the C4
service records and the C5 host-copy/prepare-only records.

## Key hashes

| Item | SHA-256 |
|---|---|
| `make_launch.py` (C2) | `2e1f2008f8f38c1483791bffb555e46afa5265f81c7e67c761e7da792d5df866` |
| wrapper (C2) | `d5120c4ec26f583b077a9b192a6ad70470f75a4b493317eb505b4747950011f2` |
| `start_supervisor.sh` | `e51c777b2988898abe830b12bc0ed4478991d1dd0c37819a0f196983e24ed3f7` |
| ledger tag 01 | `d0efd624ca77727a1bdc501e51831d11c17780208c90f51042cb1e0f2110172b` |
| ledger tag 02 | `df375688174ed7901bad6b53f3b2bc1e1851edc64f4110a0f7aab99e4e6df0f0` |
| C2 launch-01 / launch-02 | `994dfc18…` / `8e60e43d…` |
| C3 summary | `fc2edf99…` |
| C3 launcher | `827b67ca…` |
| C4 result | `f2b22c77…` |
| C5 `launch-env-names.txt` | `df5a2173…` |
| C5 `supervisor_env.sh` | `4f969101…` |

## C2 — a02 ledgers wired

The host diff (`captures/c2/make_launch.diff`) adds an exact-envelope
`--retry-ledger` loader: schema `r1_d3_retry_ledger/v1`, exact `run_id`, exact
chunk identity against the generated launch, unique attempt IDs, every prior
entry `infrastructure_lost` with a sealed receipt, and a last entry equal to
the current attempt. The signed campaign code still revalidates each receipt.
The wrapper diff (`captures/c2/wrapper.diff`, 26 lines) passes the ledger only
for tags 01 and 02 and fails closed with STOP 80 if it is missing.

Positive: `launch-01` (A3/digits_mlp) and `launch-02` (A5/digits_mlp) pass
`check_retry_ledger` with `a02 infrastructure_lost → a03 current`. Negative:
wrong chunk identity refused; `a99 current` refused with "must end with the
current attempt a03"; a forged `job_record_sha256` refused by the signed
validator. Attempt a of this check used `a02` as the replacement attempt ID, so
the duplicate-ID refusal fired first; attempt b used `a99` and recorded the
intended check. Both are engineering retries; no outcome changed.

## C3 — seven nodes in the exact envelope

The C3 launcher was generated from the C5 `supervisor_env.sh` by replacing only
the final `bash <wrapper>` with `bash run_c3_all.sh <root>`; `bash -n` passed.
The run's `env-names.txt` has the generated allowlist plus bash's `_`, `PWD`,
`SHLVL`; no foreign HF cache, `OMP_*`, `PYTORCH_CUDA_ALLOC_CONF`, `FLA_*`,
`CUBLAS_*`, `TRITON_*`, `CUDA_HOME` or `NVIDIA_VISIBLE_DEVICES`.

All seven nodes: rc 0, `success=true`, interpreter
`/data1/zli538/paperb_d3a_20261129/venv/bin/python3` (3.11.12), data cache
present for the five OpenML nodes, no metric value in any record. Node sources
are the harness `nodes/<node>` trees; OpenML caches came from
`/data1/zli538/paperb_d3a_20261129/work/data_cache/<node>/data_cache`.

## C4 — service environment

`ldd` rc 0 with no "not found"; `libggml-cuda.so.0`, `libcudart.so.12` and
`libcublas.so.12` resolve. Torch reports 2.6.0+cu124, CUDA available, one RTX
6000 Ada. The wrapper preflight driver log records `checkout_pass`,
`authority_files_pass`, `staged_tree_rehash_pass static=40 stage=203`,
`authority_preflight_pass`, `verify_namespaces_pass`,
`frozen_analysis_suite_pass`, `preflight_only_done`. `preflight.log` is empty
because the wrapper redirects to `$RUN/driver.log`. Card 5 had 5 MiB and no
compute PIDs before and after; no lease was taken.

## C5 — host copies and prepare-only

`host-copies.txt` records wrapper `d5120c4e…` in `$R` and the prep scripts dir,
both mode 755, and `start_supervisor.sh` `e51c777b…` mode 755.
`launch-env-names.txt` records `wrapper_sha256=d5120c4e…`,
`generated_env_sha256=4f969101…`, `gpu_uuid=GPU-5357dc5f…`, `start_tag=01`.
The prepare-only run did not start tmux.

**Disclosure.** C5 attempt a failed before any prepare-only work because
`D3B_SESSION` equalled the running tmux session and `start_supervisor` refused
the collision; no root or job was created. Attempt b used the production
session name `d3b-prod-20261208-a-a03` and passed. The pre-C2 review's
`bf32f6e4…` target is superseded by `d5120c4e…`.

## Audit checkout revalidated against current published main (read-only)

The deepthought audit checkout is at `052aa576a3ae9c1a1eb998234eacf38978d0ad80`,
clean at `r1` (`git status --porcelain --untracked-files=all -- r1` empty; no
ignored executable under `r1`). Its `refs/remotes/origin/main` was stale at
`fec06921`; I fast-forwarded it to the current published main
`f8c0680d1cb44b3ada7c181d4627c548a72f5514` (`git fetch origin
main:refs/remotes/origin/main`). `git merge-base --is-ancestor ee80538c…
052aa576…` returns 0.

`sweep_audit.evidence_paper_provenance()` then PASSES under the audit
interpreter `/ceph/dwong/r1_prepare_20261025/venv/bin/python3` (3.13.15):

```json
{"head": "052aa576a3ae9c1a1eb998234eacf38978d0ad80", "paper_code_clean": true, "paper_code_commit": "052aa576a3ae9c1a1eb998234eacf38978d0ad80", "published_main": "f8c0680d1cb44b3ada7c181d4627c548a72f5514", "review_sha256": "a8912f4b0f487b826121d99042157e7811340d4a2495fe72cca84b78c4bd6922"}
```

The review digest matches the published `R1-D3B-TERMINAL-AUDIT` row. The
pinned harness is `9bb416805175149eb87b71f28d77530572aa4bce`; the D.3a report
pins are `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3`
(analysis) and `85c282728706fcab9450b517b56dc0faff077001d3a3507080253cef7fe656b0`
(G7 table); the audit lock exists at
`/work/dwong/d3a_audit_20261130/audit.lock`. Deepthought had 472 GiB
available RAM and 333 T free on `/ceph` at the check. A fresh probe
`authority-probe-3` stops at the expected `admission differs from the
independent-review handoff` refusal because its admission is a deliberate
fake; this is a negative control, not an authority failure. No audit was run
and no campaign data was read.

## Tests and checks

- `bash -n` on the wrapper, launcher, and C2–C5 scripts: PASS.
- `python3 -m py_compile` on `make_launch.py`: PASS.
- C2 signed-validator positive/negative checks: PASS.
- C3 `C3_ALL_PASS` 7/7; C4 `C4_PASS`; C5 `C5_PASS`.
- Record `SHA256SUMS` (64 entries, 64/64 OK) verifies this round in a fresh
  `git archive`.
- The wrapper preflight ran the frozen `test_d3_analysis.py` suite: PASS. No
  other `r1/tests` claim; this branch adds host-side engineering scripts and a
  docs record, not paper code. Signed paper code remains `ee80538c…`.

## Review verdict

**ACCEPTED @ `06b350e8`.** Independent review
`review-20261209-d3b-attempt03-conditions-claude` @ `ff2a3620` accepted the
C2–C5 record and bound the C2 wrapper `d5120c4e…` (superseding the pre-C2
`bf32f6e4…`). The coordinator's head `5cb7cd0ff` records C2–C5 closed and the
launch gated on C1. This report is the closure record; it requests no new
review. The only remaining pre-launch condition is C1, the author's
classification of the a02 chunk-01 worker failures.

## Remote jobs and reconciliation

| Key | Status | Remote evidence |
|---|---|---|
| `d3b-c2-install-test-20261209a` | superseded engineering attempt | pane 1695048; run `c2/run-20261209a`; positive tests passed, one negative check was reworded |
| `d3b-c2-install-test-20261209b` | PASS | pane 1699704; run `c2/run-20261209b` |
| `d3b-c3-worker-checks-20261209a` | PASS | pane 1707141; root `c3/run-20261209a` |
| `d3b-c4-env-service-20261209a` | PASS | pane 1711985; root `c4/run-20261209a`; card 5, no lease |
| `d3b-c5-prepare-20261209a` | STOP before work (session-name collision) | pane 1700997; no root, no job |
| `d3b-c5-prepare-20261209b` | PASS | pane 1705266; root `c5/run-20261209b` |

No HTCondor submission, no scheduler job, no production run. All Compute tmux
sessions have ended. Ada cards 4–7 are empty (5–6 MiB); cards 0–3 carry another
user's `jzhan744` processes and were not touched.

## What happens next

1. **Author/coordinator:** decide C1 (a02 chunk 01: rev 7 §3.1 host-loss
   re-run from tag 01 vs rev 7 §10 STOP) and post the decision on the queue.
2. **Compute, if and only if C1 is §3.1:** launch one fresh attempt 03 from tag
   01 with the reviewed wrapper and `env -i` launcher, apply the W4 ledgers
   only under the recorded classification, report worker-success counts per
   campaign, halt before the next chunk if any campaign has zero successes, and
   report at cumulative 44.383928 h (45 h total). If C1 is §10 STOP: do not
   launch and do not install the tag-01 ledger.
3. **After 14 sealed chunks:** stage the admitted campaign tree and run the
   terminal audit at `052aa576…` on deepthought (m2–m5), then the frozen
   analysis once. The audit checkout provenance is revalidated above; no audit
   has run.

## Idle, running elsewhere and blocked

- **Idle here:** Ada has no Compute tmux; cards 4–7 are empty (5–6 MiB) and
  cards 0–3 carry another user's `jzhan744` Python processes (2.7–3.3 GiB) and
  were not touched. `run-20261208a-attempt-03` does not exist; the a01 and a02
  roots are sealed read-only (mode 555). Deepthought has no tmux and the audit
  checkout is pre-staged; TASL-2 is free; TASL-7's card is held by a foreign
  `jiachenl` process (4.1 GiB), with no Compute job.
- **Running elsewhere:** no Paper B job. HTCondor has only `760193.0`, a held
  Paper A route probe with a container-network error, not ours; no Paper B
  submission. No remote job, lease or production chunk is running.
- **Journal:** 293 events (278 `submitted`, 9 `present`, 6 `absent`); no
  unsubmitted intent. The last event is the `d3b-c2-install-test-20261209c`
  absence reconciliation at 23:59:46Z. This round submitted nothing.
- **Blocked:** attempt 03 and chunks 01–14 wait on C1; the terminal
  audit/analysis waits on all 14 sealed chunks.
