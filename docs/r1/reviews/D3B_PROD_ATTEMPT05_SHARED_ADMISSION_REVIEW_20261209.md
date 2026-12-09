# D.3b attempt 05: shared-card admission and resume at tag 09 (independent tier-E review)

**Reviewed.** `compute-20261209-d3b-shared-admission` @
`8886aed11523cd86e3c2fce87a30d85d194cb86b`
(`docs/r1/reports/d3b_attempt05_prep_20261209/`).
**Authority.** PLAN §10 "9 December 2026 (b)" R1-D3B-SHARED-ADMISSION, merged at main
`8349f87e`. In summary:
- prefer an empty card; otherwise admit on an RTX 6000 Ada with at least 34 GiB free;
- never touch another user's process;
- record co-tenants at chunk start and end;
- a `budget_hit` or OOM with a co-tenant is a §3.1 loss.

The signed code is `ee80538c`.
**Accepted bases.** Wrapper `f6831333…` (the attempt-04 D2 version). I reconstructed it
exactly from `294f0e7b` by removing the 9-line `08)` case, and the result hashes to
`f6831333…`. Launcher `f8f73281…`.
**Method.** Fresh clone, committed bytes only; nothing ran on a host. Checks:
- `SHA256SUMS`: 60/60 OK, covering every tracked file except itself;
- both diffs regenerated from the bases;
- the signed `job_gpu`, `endpoint_guard`, `probe`, `launch.observed_record`,
  `campaign_chunk` and `accounting.classify_worker_failure` read at `ee80538c`;
- reports 139–142 on `coord/compute`.

No metric, label or sealed payload was read.

## (1) Admission logic

- **Launcher, `any any`.** In one scan of the eight cards it remembers the first
  **empty** card (no compute PIDs and at most 256 MiB used) and the first **shared** card
  (`memory.total − memory.used ≥ 34816 MiB`, i.e. 34 GiB). It takes the empty card if
  there is one, otherwise the shared card. Otherwise it logs `no_admissible_card` and
  re-checks every 60 s, with no STOP. A pinned `INDEX UUID` is accepted if it is empty or
  meets the floor, and otherwise exits 79. The chosen UUID goes into `env -i`
  `CUDA_VISIBLE_DEVICES`.
- **Wrapper, each chunk admission.** `card_mode` returns `empty`, `shared` (free ≥ 34816)
  or `wait`. The wrapper flocks `gpu<N>.lock` and **re-computes the mode after the
  lock**. It admits only if the mode is still not `wait`, and otherwise releases the lock
  and sleeps 60 s, again with no STOP. It logs `card_admitted … mode= free_mib= used_mib=
  co_tenants= co_tenant_mib=` (counts and MiB only) and `chunk_start … admit_mode=`.
  Held time still starts after admission.
- **"Prefer empty" at later chunks.** Within an attempt the UUID is fixed (single-UUID
  binding, accepted at attempt 04). So at chunk admission the preference applies only on
  the pinned card: the wrapper admits it as `empty` or `shared` and does not move to
  another card that is empty. I accept this as the row's preference applied under the
  signed one-UUID-per-job binding. Across attempts, the launcher always prefers an empty
  card.
- **Floor and footprint.** 34816 MiB matches the row. D.3b's joint footprint in the smoke
  was 31,768 MiB, so 34 GiB free leaves a margin of about 3 GiB.

## (2) Isolation checks: unchanged, and none refuses a foreign PID

- **`job_gpu.check_gpu_processes`** (signed) builds its device map only from **our job
  tree's PIDs**. Foreign PIDs on the card are ignored, so a co-tenant cannot make it
  refuse. It still refuses if one of **our** PIDs computes on any UUID other than the
  lease (`stray`), and if a required service has no context on the lease.
  `check_process_environments` still requires `CUDA_VISIBLE_DEVICES=<uuid>` in every job
  PID's environment, and the UUID is still set at exec by `env -i`.
- **`endpoint_guard`** checks only that the server PID computes on the manifest UUID and
  that the lease names that UUID.
- **`probe`** records `other_processes` (count and memory) and applies
  `memory_fit(22000, free)`. Under the 34 GiB floor that passes, because the probe runs
  before our services start.
- **Unchanged in the wrapper:** CPU 64–79 lease and affinity, fd 8/9 leases, the 20 GiB
  scope, the code pin, the preflight, the PATH/HF exports, the guarded proposer and
  sidecar exec, and the `campaign_chunk` invocation.

## (3) Co-tenant recording and the §3.1 path

- **Recording.**
  - Signed: `chunk.json` carries `other_processes_start` (from the probe at chunk start)
    and `other_processes_end` (the end sampler, excluding our services). Report 140 shows
    them for chunk 08: (0) at start and (1, 3,256 MiB) at end.
  - Wrapper (new): it adds the count and memory at admission. No user or process names
    are recorded.
- **Classification.** The signed `classify_worker_failure` treats `budget_hit`/`oom` as
  `infrastructure` when either co-tenant count is above zero. It is not called inside the
  production chunk. Compute applies it at each sealed chunk, as report 140 did for
  chunk 08: zero `budget_hit`/OOM, maximum run wall 8 s, so no case arose.
  - **Proposer or sidecar loss** (for example a GPU OOM caused by a co-tenant) shows up as
    `server_lost`/`SidecarLost`. The chunk exits non-zero, the wrapper STOPs (code 90) and
    preserves the chunk, and the next attempt re-attempts that tag whole. The existing
    mechanism covers this.
  - **Worker `budget_hit`/`oom` with a co-tenant** in a chunk that otherwise exits rc 0:
    the driver continues to the next chunk. The chunk is then excluded and must be
    re-attempted whole later, with an `infrastructure_lost` ledger entry (it was an
    admitted chunk). The current start-tag mechanism re-runs every tag from the start
    tag on, which would duplicate valid later chunks, so it **must not be used for this**.
    The re-attempt needs a small reviewed "run only these tags" extension, which skips
    every other tag against the accepted-seal allowlist.

  This is not needed before launch. Budget hits are essentially absent (maximum 8 s
  against 600 s). But the path must be written down now (H3).
- **Privacy.** Report 139 names the co-tenant's user account. Reports should record only
  count and memory, as the wrapper does.

## (4) Resume at tag 09

- **Allowlist.** `expected_seals.json` v2 (`a065e22f…`) has tags 01–07 identical to the
  attempt-03 seals accepted at attempt 04, and tag 08 = `0a435dfac47f360565549277f95b29b41999d32dc1628b5da36cf97cfcf1c31b`,
  which matches reports 140–142. It lists `accepted_attempts` attempt-03 and attempt-04.
  The void a02 seals are absent. The equality check is unchanged, so a02 or any other
  root is still refused.
- **Prior roots.** `D3B_PRIOR_ROOTS=a03:a04` crosses `env -i`. The launcher requires each
  entry to be an absolute, existing directory. The wrapper searches the current root and
  then each prior root in order. `chunk_roots.json` now records the **actual** prior root
  per tag, which fixes cosmetic minor 8 from attempt 04. `PRIOR_ROOT` is the last entry
  (attempt 04), and its `usage.json` must equal `D3B_PRIOR_HELD`.
- **Held time.** 7.368906 + 1.350273 = **8.719179 h**, matching report 140. The 45 h
  report therefore falls after **36.280821 h** more. The README says "37.280821 h", an
  arithmetic slip (H2). The wrapper compares the cumulative total and is correct.
- **Ledgers.** There is no tag-09 ledger case, and none should exist: attempt 04 never
  admitted tag 09. Tags 01/02 are skipped, so their cases never fire.
- **Ending attempt 04.** Attempt 04 is waiting in `acquire_card` before tag 09. It holds
  the CPU lease but no card lease and no chunk-09 directory. Ending it with SIGTERM runs
  the existing `teardown` trap; there are no services to tear down. That is clean between
  chunks and touches no sealed chunk. The wrapper does not seal its root on SIGTERM, so
  the operator seals and protects it (commands below). The host dry run of the wrapper's
  skip path could not run while attempt 04 held `cpus-64-79.lock`. That is expected, and
  it means the multi-root skip path is first exercised at the attempt-05 launch. It fails
  closed (STOP 84) before any card admission.

## (5) Diffs, entry and manifest

- **Wrapper diff** (`f6831333` → `c486f284`). It contains only:
  - the header comment;
  - `MIN_FREE_MIB` and the prior-roots parsing;
  - `CARD_ADMIT_MODE`;
  - the card helpers (`card_memory`/`card_pids`/`card_free`/`card_mode`/`card_co_tenants`);
  - the shared-mode `acquire_card` with the re-check after the lock;
  - `release_card` clearing the mode;
  - the prior-held check reading `PRIOR_ROOT`;
  - the multi-root skip search with the actual-root provenance;
  - `admit_mode` in `chunk_start`.
- **Launcher diff** (`f8f73281` → `384f14ca`). It contains only `MIN_FREE_MIB`, the
  `D3B_PRIOR_ROOTS` validation and emission, empty-then-shared auto selection, the pinned
  floor check, and the extra `launch-env-names.txt` fields.
- Nothing else changed. No `r1/` code is touched, and the host checkout is still pinned to
  `ee80538c`.
- Evidence: the stub tests (A–E) and the helper test (12/12) pass. The host prepare-only
  run selected empty card 6 and recorded `card_select_mode=empty`, `min_free_mib=34816`,
  `prior_roots=a03:a04`, `prior_held=8.719179` and wrapper `c486f284`.

## Conditions

- **H1. End attempt 04 cleanly** (commands below), only while its last log line is
  `card_wait` before tag 09.
  - Afterwards confirm: no `chunks/09-*`, the process gone, the session gone, and
    `cpus-64-79.lock` free.
  - Write an operator-end record and seal and protect the attempt-04 root.
  - If a `chunks/09-*` directory exists after the kill, do **not** launch. That chunk
    would be an admitted §3.1 operator-kill loss needing an `infrastructure_lost` ledger
    entry.
- **H2.** Correct the 45 h arithmetic: 36.280821 h more after 8.719179 h. This is a
  documentation fix only.
- **H3.** Record the §3.1 procedure in the run record. For each sealed chunk:
  - report `budget_hit`/`oom` counts against `other_processes_start`/`end` (counts only);
  - if any such failure coincides with a co-tenant count above zero, mark the chunk as a
    §3.1 loss;
  - re-attempt that tag only, via a reviewed only-these-tags extension, never by
    restarting at that tag.
- **H4. Host copies in the launch directory:** wrapper `c486f284…` (755), launcher
  `384f14ca…` (755), and `expected_seals.json` `a065e22f…` next to the wrapper.
  `launch-env-names.txt` must show the wrapper sha and `prior_roots=…a03:…a04`,
  `prior_held=8.719179`, `start_tag=09`. Record the allowlist sha in the launch report.

## Stop attempt 04 (H1)

```bash
R4=/data1/zli538/paperb_d3b_prod_20261208/run-20261208a-attempt-04
tail -n 1 "$R4/driver.log"                          # must be: card_wait index=0 ... (before tag 09)
ls -d "$R4"/chunks/09-* 2>/dev/null && { echo "STOP: chunk 09 exists"; exit 1; }
PID=$(grep -o 'job_pid=[0-9]*' "$R4/driver.log" | tail -1 | cut -d= -f2)
tr '\0' '\n' < /proc/$PID/environ | grep -qx 'D3B_ATTEMPT=a04' \
  && tr '\0' ' ' < /proc/$PID/cmdline | grep -q run_d3b_prod_20261208a.sh || { echo "STOP: wrong PID"; exit 1; }
kill -TERM "$PID"                                   # our supervisor only; the trap runs teardown (no services)
for i in $(seq 1 90); do kill -0 "$PID" 2>/dev/null || break; sleep 1; done
kill -0 "$PID" 2>/dev/null && { echo "STOP: supervisor still alive"; exit 1; }
ls -d "$R4"/chunks/09-* 2>/dev/null && { echo "STOP: chunk 09 appeared; do not launch"; exit 1; }
tmux has-session -t d3b-prod-20261208-a-a04 2>/dev/null && echo "note: session still present"
flock -n /data1/zli538/r1_locks/cpus-64-79.lock true && echo "cpu lease free"
printf '{"schema":"r1_d3b_operator_end/v1","utc":"%s","run_id":"d3b-prod-20261208-a","attempt":"a04","reason":"ended between chunks while waiting before tag 09, for R1-D3B-SHARED-ADMISSION; no chunk-09 directory","held_device_hours_total":8.719179}\n' \
  "$(date -u +%FT%TZ)" > "$R4/OPERATOR_END.json"
( cd "$R4" && find . -type f ! -name SHA256SUMS -print0 | sort -z | xargs -0 sha256sum > SHA256SUMS ) \
  && sha256sum "$R4/SHA256SUMS" && chmod -R a-w "$R4"
( cd "$R4/chunks/08-A5-openml_credit_approval" && sha256sum -c --strict SHA256SUMS >/dev/null ) \
  && sha256sum "$R4/chunks/08-A5-openml_credit_approval/SHA256SUMS"   # must be 0a435dfa…
```

## Launch attempt 05 (after H1, H4)

```bash
cd /data1/zli538/paperb_d3b_attempt05_prep_20261209/scripts   # wrapper c486f284, launcher 384f14ca, expected_seals.json a065e22f
D3B_SESSION=d3b-prod-20261208-a-a05 \
D3B_PRIOR_ROOTS=/data1/zli538/paperb_d3b_prod_20261208/run-20261208a-attempt-03:/data1/zli538/paperb_d3b_prod_20261208/run-20261208a-attempt-04 \
D3B_PRIOR_HELD=8.719179 \
bash start_supervisor.sh any any \
  /data1/zli538/paperb_d3b_prod_20261208/run-20261208a-attempt-05 a05 09
```

After launch, confirm in `driver.log`:
- the preflight passes;
- `resume_provenance prior_roots=…a03:…a04 prior_root=…a04 prior_held=8.719179 start_tag=09`;
- eight `chunk_skip_sealed` lines: 01–07 from attempt 03 and 08 from attempt 04, with the
  allowlisted seals;
- `card_admitted … mode=empty|shared … co_tenants=…` and
  `chunk_start tag=09 … admit_mode=…`;
- no `retry_ledger_install`.

A STOP 84 before card admission means the skip path refused and nothing ran. Report it;
do not retry with changed inputs.

FINAL VERDICT: ACCEPTED WITH CONDITIONS H1–H4 (admission exactly as R1-D3B-SHARED-ADMISSION: empty first, else ≥ 34816 MiB free re-checked after the GPU lock, else 60 s wait; signed isolation checks unchanged and ignore foreign PIDs while still refusing our PIDs off-lease; co-tenants recorded by ee80538c plus admission counts; resume at tag 09 with a03 01–07 and a04 08 (0a435dfa…) allowlisted, prior held 8.719179 h, no tag-09 ledger; H1 end a04 between chunks and seal its root; H2 threshold is 36.280821 h more; H3 record the budget_hit/oom co-tenant procedure and tag-only re-attempt; H4 host copies) @ 8886aed11523cd86e3c2fce87a30d85d194cb86b
