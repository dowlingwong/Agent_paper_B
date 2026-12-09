# D.3b attempt 05 — attempt-04 ended between chunks, attempt 05 launched at tag 09

**Task.** `compute/20261208-01`, section "Attempt 05 cleared after H1–H4 (9 Dec 16:30)" on
`origin/coord/coordinator` (`tasks/compute/20261208-01-d3b-priority.md`). Authority:
PLAN §10 "9 December 2026 (b)" R1-D3B-SHARED-ADMISSION (main `8349f87e`) and the signed
`R1-D3B-LAUNCH` note (sha256 `3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4`).
The signed campaign code is `ee80538c`; only the host-side wrapper and launcher changed.

**Base.** `origin/main` `8349f87e8cad8acfbb2b5eb644d367b313f62160`; task branch base
`origin/compute-20261209-d3b-shared-admission` `8886aed11523cd86e3c2fce87a30d85d194cb86b`
(the accepted attempt-05 preparation, whose files are not yet on `main`). Review
`review-20261209-d3b-attempt05-claude` @ `6f65b0822`: **ACCEPTED WITH CONDITIONS H1–H4**.
Task branch `compute-20261209-d3b-attempt05-launch`.

**Result.** Attempt 04 was ended exactly while its last driver event was `card_wait` before
tag 09; it had no chunk-09 directory, its supervisor and tmux session are gone, the CPU lease
is free and its root is sealed and write-protected. Attempt 05 was launched at 13:06Z on the
first empty RTX 6000 Ada (card 6), resumed at tag 09 against the allowlisted seals, admitted
as `mode=empty` with zero co-tenants, and started chunk 09 (A3/`openml_ionosphere`) at
13:06:21Z. Total held device time starts at `8.719179 h`; the 45 h reporting threshold now
falls after **36.280821 h** more.

## H1 — attempt 04 ended cleanly between chunks

The reviewed block was run in one shell; it failed closed at each check.

| Check | Observation |
|---|---|
| Last `driver.log` line | `2026-12-09T13:04:44Z card_wait index=0 uuid=GPU-9be33fd1… used=3371 pids=1404791 sleep=60s` |
| `chunks/09-*` before the kill | absent |
| PID identity | `1278561`; `/proc/1278561/environ` has `D3B_ATTEMPT=a04`; cmdline is `run_d3b_prod_20261208a.sh` |
| Signal and wait | `SIGTERM`, gone within the 90 s wait; `supervisor_gone` |
| `chunks/09-*` after the kill | absent (no admitted operator-kill loss) |
| tmux | `d3b-prod-20261208-a-a04` gone |
| CPU lease | `/data1/zli538/r1_locks/cpus-64-79.lock` free |
| Operator-end record | `OPERATOR_END.json` written at `2026-12-09T13:05:44Z` (`held_device_hours_total: 8.719179`) |
| Attempt-04 root | sealed; `SHA256SUMS` sha256 `07176f0028580476d4a20dfa6f73d43e019398d00a06d7772c6c0a749c53eb3c`; `chmod -R a-w` |
| Chunk-08 seal | `sha256sum -c --strict SHA256SUMS` rc 0 in the chunk dir; seal sha256 `0a435dfac47f360565549277f95b29b41999d32dc1628b5da36cf97cfcf1c31b` |

No sealed chunk was touched, no service was running at the cut, and no chunk-09 directory
exists.

## H2 — 45 h arithmetic erratum

Line 109 of the accepted attempt-05 preparation README says "37.280821 h more". That is an
arithmetic slip. **The correct remaining budget is 36.280821 h** (`45 − 8.719179`). The
preparation record is left byte-identical at its reviewed tip `8886aed1` so its
`SHA256SUMS` still verifies; this section is the correction of record.

## H3 — budget_hit/OOM against co-tenants, and tag-only re-attempt

For every sealed chunk of attempt 05 the report will state:

1. the `budget_hit` (600 s) and OOM counts from the chunk accounting;
2. `other_processes_start` and `other_processes_end` (count and MiB only);
3. whether any `budget_hit`/OOM coincides with a co-tenant count above zero.

If such a failure coincides with a co-tenant, the chunk is a §3.1 infrastructure loss: it is
sealed, excluded from the evidence, and re-attempted whole with an
`infrastructure_lost` ledger entry. The re-attempt must run **only that tag** through a
reviewed "run only these tags" extension that skips every other tag against the
accepted-seal allowlist. It must never restart at that tag, because that would duplicate the
valid later chunks. A proposer/server loss caused by a co-tenant remains the existing
`server_lost`/`SidecarLost` path: the chunk exits non-zero, the wrapper STOPs (90), preserves
the chunk, and the next attempt re-attempts that tag whole.

## H4 — host copies and launch directory

| Item | Value |
|---|---|
| Wrapper | `c486f28483d9978ec9236a33e33e7c56fc7c654c14d32973bee12da838589cfa`, mode 755 |
| Launcher | `384f14ca20963c11fb548241fb440b3a2a2f0e245916d250f5de92a8c5308839`, mode 755 |
| Expected-seal allowlist | `a065e22f494d9498c4dfde7724a1528d551785193700066d16f1fb6593fa5b3c` (tags 01–08), next to the wrapper |
| Launch directory | `/data1/zli538/paperb_d3b_attempt05_prep_20261209/scripts` |
| Preflight main / code | `8349f87e…` / `ee80538c…` (`checkout_pass` line) |
| Generated env | `supervisor_env.sh` sha256 `42dfcb82943ea97964a93034a8099994a312cb10212a378bbf7005fe5025ec57` |

`launch-env-names.txt` (copied verbatim) shows `prior_roots=…a03:…a04`,
`prior_held=8.719179`, `start_tag=09`, and the wrapper sha; it contains **names only**, not
values. The allowlist sha is recorded in this report and in `captures/a05-launch-env-names.txt`
by file hash.

## Launch confirmation

`start_supervisor.sh any any /data1/zli538/paperb_d3b_prod_20261208/run-20261208a-attempt-05 a05 09`
selected card 6 (`GPU-3b36edea…`) as `card_select_mode=empty`. The production session is
`d3b-prod-20261208-a-a05` (pane pid `2612872`). The full `driver.log` is copied; the required
lines are:

```
preflight_start host=ucrtasl user=zli538 job_pid=2612872 gpu_env=GPU-3b36edea-…
checkout_pass head=ee80538c2ce5d21ee5118b7f9a5a3c0a1a9d14d3 main=8349f87e…
authority_files_pass
staged_tree_rehash_pass static=40 stage=203
authority_preflight_pass
verify_namespaces_pass
frozen_analysis_suite_pass
run_start run_id=d3b-prod-20261208-a gpu_uuid=GPU-3b36edea-…
resume_provenance prior_roots=…a03:…a04 prior_root=…a04 prior_held=8.719179 start_tag=09
chunk_skip_sealed tag=01 … source=prior_root … seal=fc41de33…
chunk_skip_sealed tag=02 … seal=f0767987…
chunk_skip_sealed tag=03 … seal=18fd9a78…
chunk_skip_sealed tag=04 … seal=5addb46c…
chunk_skip_sealed tag=05 … seal=5153ea54…
chunk_skip_sealed tag=06 … seal=f83b111f…
chunk_skip_sealed tag=07 … seal=febd39fb…
chunk_skip_sealed tag=08 … root=…attempt-04/… seal=0a435dfa…
card_admitted index=6 uuid=GPU-3b36edea-… mode=empty free_mib=49135 used_mib=5 co_tenants=0 co_tenant_mib=0
chunk_start tag=09 arm=A3 node=openml_ionosphere card=6 … admit_mode=empty
proposer_ready tag=09 pid=2614044
```

Eight `chunk_skip_sealed` lines appeared, tags 01–07 from attempt-03 and tag 08 from
attempt-04, each with the allowlisted seal. There is **no** `retry_ledger_install` line. The
preflight passed on the signed code and published main. Chunk 09 was running at the time of
this record (`A3`/`openml_ionosphere`, seeds 6201–6218).

## Tests and checks

| Check | Result |
|---|---|
| Attempt-04 root manifest | `sha256sum -c --strict SHA256SUMS` rc 0 before protection; chunk-08 manifest rc 0; seal `0a435dfa…` |
| Host copies (H4) | three sha256 values match the accepted preparation record |
| `bash -n` on the generated `supervisor_env.sh` | OK (launcher ran it before start) |
| `git diff --check` | clean |
| `r1/tests` | not run: this unit changes no `r1/` code; the signed code is `ee80538c` and the host-side files are unchanged from the reviewed `8886aed1` |

## Review verdict

`review-20261209-d3b-attempt05-claude` @ `6f65b0822`: **ACCEPTED WITH CONDITIONS H1–H4** @
`8886aed1`. H1–H4 are applied as written. No independent review is claimed for this
operational launch record; the coordinator's review tier for the campaigns is the §10
stage-admission receipt after chunk 14 and the terminal audit (m2–m5). The preparation record
is unchanged at the reviewed tip; this branch adds only the launch record.

## Decided alone

Ended attempt 04 at the reviewed `card_wait` point (no chunk running) rather than waiting for
card 0; let the launcher take the first empty card (6) as R1-D3B-SHARED-ADMISSION prefers;
kept the signed one-UUID-per-attempt reading (card 6 for the whole attempt, shared admission
only if it later drops below 34 GiB free). Did not touch the foreign co-tenants, did not
start Step5, and did not resubmit attempt 04.

## What happens next

1. Report chunk 09 on its seal: per-campaign successes, §10 class counts, pooled rate,
   A5 `prior_unavailable` counts, co-tenant counts and any budget_hit/OOM.
2. Chunks 10–14 follow one at a time under the same halt rules; the 45 h figure is reported
   after 36.280821 h more.
3. After all 14 seals: §10 stage-admission receipt, independent review, then the terminal
   audit at `052aa576` on `deepthought` (M2 `FINAL_OUT` before `finish`; m3 D.3a-only
   reproduction; m4 start-config comparison; m5 completion receipt).
4. Step5 remains key-blocked: `STEP_API_KEY` is absent on `deepthought`; 0 paid requests.

## Captures

`captures/a04-OPERATOR_END.json`, `captures/a05-driver.log`,
`captures/a05-launch-env-names.txt`, `captures/a05-supervisor_env.sh` (names/values are the
allowlisted environment only), `captures/a05-preflight-launch.json`,
`captures/a05-preflight-authority.json`, `captures/a05-chunk_roots.json`,
`captures/a05-launcher-card-wait.log`, `captures/host-capture-20261209T1307Z.txt`.
