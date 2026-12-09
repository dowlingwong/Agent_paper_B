# D.3b attempt 05 preparation — shared-card admission and resume at tag 09

**Task.** `compute/20261208-01`, section "Shared-card admission authorized (9 Dec 15:20) —
PLAN §10 '9 December 2026 (b)' R1-D3B-SHARED-ADMISSION (main 8349f87e)" on
`origin/coord/coordinator` (`tasks/compute/20261208-01-d3b-priority.md`). **Prepared, not
launched.** No campaign, no GPU card lease, no paid call, no label read. The coordinator routes
the review; attempt 05 starts only after it is accepted.

**Base.** `origin/main` `8349f87e8cad8acfbb2b5eb644d367b313f62160`; task branch base
`origin/compute-20261209-d3b-attempt04-prep` `9999c30702d08c6877d228afcb76e13e287ae526`
(the accepted attempt-04 preparation, whose files are not yet on `main`). Report parent
`origin/coord/compute` `e1724e846` (report 141). Task branch
`compute-20261209-d3b-shared-admission`.

## Why

The author allows D.3b chunks to be admitted on a shared RTX 6000 Ada card
(R1-D3B-SHARED-ADMISSION): take an empty card first; otherwise admit when at least **34 GiB**
(34816 MiB) is free, never touching the co-tenant. The signed campaign code `ee80538c` is
unchanged (it records co-tenants and does not refuse them); only the host-side wrapper and
launcher change. Attempt 04 is still waiting for its pinned card 0 and holds the CPU lease
64–79; it has no chunk-09 directory. Attempt 05 therefore starts fresh at roster tag 09 with
prior roots attempt-03 (chunks 01–07) and attempt-04 (chunk 08, seal `0a435dfa…`), prior held
`8.719179 h`.

## Accepted bases and changed files

| File | Accepted base sha256 | Attempt-05 sha256 |
|---|---|---|
| `start_supervisor.sh` | `f8f732811f013898a3c5347dc6bf93471fcb669bdfa1b26fc38b715e8a1ec0a8` (a04) | `384f14ca20963c11fb548241fb440b3a2a2f0e245916d250f5de92a8c5308839` |
| `run_d3b_prod_20261208a.sh` | `f683133323e208363bb3aac635c09ba156a23edc6ab7099f9b6484205bbbb3ff` (a04 host D2) | `c486f28483d9978ec9236a33e33e7c56fc7c654c14d32973bee12da838589cfa` |
| `expected_seals.json` | `e27ad07ef7a75419b5e8dd0d892938de98155ebcd64f5594a842bae63b98611c` (a04, tags 01–07) | `a065e22f494d9498c4dfde7724a1528d551785193700066d16f1fb6593fa5b3c` (tags 01–08) |

Diffs: `captures/start_supervisor.diff`, `captures/wrapper.diff`,
`captures/expected_seals.diff`. Syntax: `captures/syntax.txt`. The accepted a03 wrapper
`d5120c4e` and a03 launcher `e51c777b` are the earlier ancestors; the a04 D2 removal of the
tag-08 retry-ledger case is included.

## Changes

1. **Launcher selection (empty first, then shared).** `start_supervisor.sh` keeps
   `GPU_INDEX=any GPU_UUID=any`. It scans the eight RTX 6000 Ada cards, prefers a completely
   empty card (no compute PIDs, `memory.used ≤ 256 MiB`), otherwise selects the first card with
   `memory.total - memory.used ≥ 34816 MiB`, and otherwise waits and re-checks every
   `D3B_CARD_WAIT_SECONDS` (default 60). It logs every check and the selected mode to
   `logs/launcher-card-wait.log`. A pinned `INDEX UUID` is accepted when it is empty or has the
   same free-memory floor; otherwise it stops with rc 79. The chosen UUID is still written into
   the supervisor's `env -i` `CUDA_VISIBLE_DEVICES`, preserving the signed one-UUID binding.
2. **Wrapper chunk admission.** `acquire_card` now uses `card_mode`: `empty`, `shared` (free ≥
   34816 MiB) or `wait`. It takes the card lease, re-checks the mode after `flock`, and logs
   `card_admitted … mode=empty|shared free_mib=… used_mib=… co_tenants=… co_tenant_mib=…`.
   Count and memory only; no user or process names. If the pinned card later drops below
   34 GiB, the wrapper waits at 60 s; it never switches UUID mid-attempt (the signed protocol
   checks `/proc/<pid>/environ` for every job PID).
3. **Multiple prior roots.** `D3B_PRIOR_ROOTS` is a colon-separated search list
   (`attempt-03:attempt-04`); it crosses `env -i` explicitly. For `START_TAG > 01`, each earlier
   chunk is searched in the current root and then each prior root in order, its
   `sha256sum -c --strict SHA256SUMS` must pass, and its seal must equal the accepted allowlist.
   `chunk_roots.json` records `source`, the exact prior root and the seal. `D3B_PRIOR_ROOT`
   remains the latest root and is validated against that root's `usage.json` for
   `D3B_PRIOR_HELD`.
4. **Expected seals.** `expected_seals.json` is schema `r1_d3b_expected_seals/v2` with
   `accepted_attempts` = attempt-03 and attempt-04 and tags 01–08. Tag 08 is the attempt-04
   chunk-08 seal `0a435dfac47f360565549277f95b29b41999d32dc1628b5da36cf97cfcf1c31b`
   (the attempt-03 void a02 chunk is not accepted).

## Dry runs (all no campaign, no GPU lease, no paid call, no label read)

- **Launcher, stub cards — PASS.** `captures/dryrun_launcher.sh` plus `captures/stub-nvidia-smi.sh`
  exercise: empty card preferred (A), no empty but 45 GiB free → shared (B), no card with 34 GiB
  free → wait until timeout (C), pinned shared (D), pinned below floor → STOP 79 (E). See
  `captures/A-empty/`, `B-shared/`, `C-wait/`, `D-pinned-shared/`, `E-pinned-busy/`.
- **Card decision helpers — PASS.** `captures/card_helpers_test.sh` extracts the exact
  `card_memory`, `card_pids`, `card_free`, `card_mode` and `card_co_tenants` functions from the
  delivered wrapper (extracted sha256 in `captures/card-helpers-test/hashes.txt`) and checks the
  empty/shared/wait and co-tenant cases: 12/12 PASS.
- **Launcher on Ada — PASS (prepare-only).** Detached tmux
  `d3b-a05-prep-dryrun-20261209-b` / `-c` ran `start_supervisor.sh --prepare-only any any`
  against the real host. `launch_rc=0`; it selected empty card 6
  (`GPU-3b36edea…`, used 5 MiB) and wrote `card_select_mode=empty`, `min_free_mib=34816`,
  `prior_roots=attempt-03:attempt-04`, `prior_held=8.719179` into
  `captures/host-dryrun-c/launch-env-names.txt`. No tmux supervisor was started.
- **Wrapper skip-only on Ada — BLOCKED by the live attempt-04 CPU lease.** The signed preflight
  (`job_gpu.check_cpu_binding`) re-locks `cpus-64-79.lock`; attempt-04 has held that lease since
  its launch while it waits for card 0. The test wrapper made only the host `flock` non-fatal
  (`captures/test-wrapper.diff`), but the signed code's own lock still returned `EAGAIN`, so the
  skip-only dry run stopped at rc 73 with no prior-root verification. **This is expected and is
  why attempt 04 must be ended (releasing the CPU lease) before attempt 05's preflight.** The
  test wrapper is not the production wrapper and is never used for a live chunk. Captures:
  `captures/host-dryrun-b/`, `captures/host-dryrun-c/`, `captures/test-wrapper.diff`.

## Launch command (only after the coordinator's review accepts this branch)

```bash
# 1) end attempt 04 between chunks (it is waiting before chunk 09; no chunk running),
#    confirm its driver/session is gone and cpus-64-79.lock is free;
# 2) then:
cd /data1/zli538/paperb_d3b_attempt05_prep_20261209/scripts
D3B_SESSION=d3b-prod-20261208-a-a05 \
D3B_PRIOR_ROOTS=/data1/zli538/paperb_d3b_prod_20261208/run-20261208a-attempt-03:/data1/zli538/paperb_d3b_prod_20261208/run-20261208a-attempt-04 \
D3B_PRIOR_HELD=8.719179 \
bash start_supervisor.sh any any /data1/zli538/paperb_d3b_prod_20261208/run-20261208a-attempt-05 a05 09
```

Confirm in `driver.log`: preflight PASS; `resume_provenance … prior_roots=… prior_held=8.719179
start_tag=09`; eight `chunk_skip_sealed` lines (tags 01–08, the first seven `source=prior_root`
attempt-03, tag 08 `source=prior_root` attempt-04); `card_admitted … mode=empty|shared`;
`chunk_start tag=09`; no tag-09 ledger install. Per-chunk reports and the zero-success halt rule
are unchanged. 45 h reporting threshold: held total starts at 8.719179 h (37.280821 h more).

## Review asks

- Confirm the 34 GiB floor is applied as the signed decision states (34816 MiB, `total-used`, at
  launch and after every `flock`), that an empty card is preferred, and that a co-tenant is never
  touched.
- Confirm the multiple-prior-root search and the tag-08 seal allowlist are exactly the accepted
  evidence (`0a435dfa…`), and that no a02/attempt-03 chunk is accepted.
- Confirm the CPU-lease ordering: attempt 04 must be ended first; the host skip-only dry run
  cannot pass while it holds `cpus-64-79.lock`.
- Confirm the wrapper still refuses a dirty/alternate checkout, keeps the one-UUID binding,
  records co-tenant count and memory only, and leaves the signed campaign code unchanged.

## What happens next

1. Coordinator review of this branch (tier E as for the a04 preparation).
2. On acceptance: end attempt 04, launch attempt 05 at tag 09, and report chunk 09 onward.
3. Terminal audit remains blocked on all 14 seals plus the reviewed §10 admission receipt;
   Step5 remains key-blocked (`STEP_API_KEY` absent on `deepthought` at 12:19Z).

## Capture index

`captures/hashes.txt` (all deliverable hashes), `captures/start_supervisor.diff`,
`captures/wrapper.diff`, `captures/expected_seals.diff`, `captures/syntax.txt`,
`captures/dryrun_launcher.sh`, `captures/stub-nvidia-smi.sh`, `captures/bin/nvidia-smi`,
`captures/card_helpers_test.sh`, `captures/card-helpers-test/`, `captures/A-empty/`,
`captures/B-shared/`, `captures/C-wait/`, `captures/D-pinned-shared/`,
`captures/E-pinned-busy/`, `captures/host-dryrun-b/`, `captures/host-dryrun-c/`,
`captures/test-wrapper.diff`.
