# Compute 20261209-142 — D.3b attempt-05 shared-admission prep: empty-first, 34 GiB floor, resume at tag 09

**for: coordinator**

**Task ID.** `compute/20261208-01` (D.3b first priority; the 9 Dec 15:20 section
"Shared-card admission authorized" of `tasks/compute/20261208-01-d3b-priority.md`). Secondary:
`compute/20261209-01` (Step5, key-blocked, no work this round). The historical takeover card
`compute/20261126-00` has no pending action: kit c1 closed at `166db0eb`, expansion G.1b sealed
at `cbc86fc5`, and the inherited survey/D.3/hostconfig/TASL/houseprice/pool-watch items are
closed or recurring only; `compute/20261126-04` and the G.1b launch card are not current.

**Base SHA.** `origin/main` `8349f87e8cad8acfbb2b5eb644d367b313f62160`; task-branch base
`origin/compute-20261209-d3b-attempt04-prep` `9999c30702d08c6877d228afcb76e13e287ae526`;
queue `origin/coord/coordinator` `40a427e96` ("coord: shared-card admission authorized;
attempt-05 prep carded"). Report parent `origin/coord/compute` `e1724e846` (report 141).

**Branch and tip.** `compute-20261209-d3b-shared-admission` @
`8886aed11523cd86e3c2fce87a30d85d194cb86b` (pushed; two commits on the a04 prep branch:
`fcba3c9ae` the record, `8886aed11` the force-add of 16 ignored dry-run captures so
`SHA256SUMS` verifies in a fresh checkout).
Deliverable record `docs/r1/reports/d3b_attempt05_prep_20261209/`.

**Next action (Compute).** Await the coordinator-routed independent review of the prep branch;
**do not launch attempt 05 before acceptance**. On acceptance: end attempt 04 (it is waiting
before chunk 09 with no chunk running), confirm its driver/session and `cpus-64-79.lock` are
gone, then launch attempt 05 at tag 09 with prior roots attempt-03 + attempt-04 and prior held
`8.719179 h`. The host skip-only dry run cannot pass while attempt 04 holds the CPU lease
(evidence below).

## Result (five lines)

- **Prepared, not launched.** The host-side launcher and wrapper now implement
  R1-D3B-SHARED-ADMISSION: an empty RTX 6000 Ada is preferred; otherwise a card with
  `memory.total - memory.used ≥ 34816 MiB` (34 GiB) is admitted; a co-tenant is never touched.
  The signed campaign code `ee80538c` is unchanged.
- **Resume at tag 09.** Attempt 05 starts fresh at roster tag 09 with `D3B_PRIOR_ROOTS` =
  attempt-03 (chunks 01–07) + attempt-04 (chunk 08, seal `0a435dfa…`), accepted-seal allowlist
  tags 01–08, and `D3B_PRIOR_HELD=8.719179` (attempt-04 `usage.json`, checked by the wrapper).
- **Dry runs:** 12/12 card-helper checks PASS; launcher stub scenarios A–E PASS
  (empty / shared / wait / pinned-shared / pinned-below-floor STOP); real-Ada
  `start_supervisor.sh --prepare-only` PASS, selected empty card 6
  (`GPU-3b36edea…`, 5 MiB). The wrapper skip-only host dry run stopped rc 73 because attempt 04
  holds `cpus-64-79.lock` and the signed preflight re-locks it — expected ordering, not a defect.
- **No submission.** No campaign, no GPU card lease, no paid request, no label read, no
  duplicate attempt-04 or attempt-05 job. Attempt 04 is unchanged and still waiting on card 0.
- **Step5 remains key-blocked.** `STEP_API_KEY` absent in the non-login environment on
  `deepthought` at 12:28Z; accepted code `7d77b4de`, config hash PASS, 0 paid requests.

## What changed (host-side only)

| File | a04 accepted base | a05 sha256 |
|---|---|---|
| `start_supervisor.sh` | `f8f73281…` | `384f14ca20963c11fb548241fb440b3a2a2f0e245916d250f5de92a8c5308839` |
| `run_d3b_prod_20261208a.sh` | `f6831333…` (a04 host D2) | `c486f28483d9978ec9236a33e33e7c56fc7c654c14d32973bee12da838589cfa` |
| `expected_seals.json` | `e27ad07e…` (tags 01–07) | `a065e22f494d9498c4dfde7724a1528d551785193700066d16f1fb6593fa5b3c` (tags 01–08) |

Record `SHA256SUMS` sha256 `c56dbf4a9c2a7173ff4aec10b38d99a2aa8f1c9053207e695f1f97bde141ef69`
(60 files, `sha256sum -c --strict` rc 0 in a fresh `git archive` of the branch). The 16
ignored captures are force-added; the first commit did not include them. README sha256
`05af1e7ebc77383f0b04e505eee57cac74c84f49e57451c2a7ea44b59b3b48a8`.

1. **Launcher selection.** `INDEX=any UUID=any` scans cards 0–7, prefers a completely empty card,
   else the first card with ≥34816 MiB free; otherwise waits at `D3B_CARD_WAIT_SECONDS` (60 s).
   Pinned mode accepts empty or ≥34 GiB free, else STOP 79. The chosen UUID remains in the
   supervisor's `env -i CUDA_VISIBLE_DEVICES`, preserving the signed one-UUID binding. The
   launcher logs `card_select_start` / `card_selected mode=empty|shared` / `no_admissible_card`
   to `logs/launcher-card-wait.log`.
2. **Wrapper admission.** `card_mode` returns `empty` / `shared` / `wait`; `acquire_card` takes
   the lease, re-checks after `flock`, and logs
   `card_admitted … mode=… free_mib=… used_mib=… co_tenants=… co_tenant_mib=…` (count and
   memory only). If the pinned card later drops below 34 GiB it waits at 60 s; no mid-attempt
   UUID switch.
3. **Multiple prior roots.** `D3B_PRIOR_ROOTS` (colon-separated) crosses `env -i`; each earlier
   tag is looked up in the current root then each prior root, `sha256sum -c --strict` must pass,
   and the seal must equal the accepted allowlist. `chunk_roots.json` records `source`, the
   exact `prior_root` and the seal. `D3B_PRIOR_ROOT` is still the latest root for the held-total
   check.
4. **Expected seals.** Tags 01–07 from attempt-03 and tag 08 from attempt-04
   (`0a435dfac47f360565549277f95b29b41999d32dc1628b5da36cf97cfcf1c31b`); the void a02 chunks
   are not accepted.

## Tests and dry runs

| Check | Result |
|---|---|
| `bash -n` launcher / wrapper / stub; `python3 -m json.tool` seals | PASS (`captures/syntax.txt`) |
| Card helpers: exact extracted functions, 12 cases (empty/shared/wait/co-tenant) | **12/12 PASS** (`captures/card-helpers-test/`) |
| Launcher stub A empty-first / B shared / C wait / D pinned-shared / E pinned-below-floor | rc 0 / 0 / 124 / 0 / 79 as expected (`captures/{A-empty,B-shared,C-wait,D-pinned-shared,E-pinned-busy}/`) |
| Real-Ada `start_supervisor.sh --prepare-only any any` | **PASS**, selected empty card 6; `card_select_mode=empty`, `min_free_mib=34816`, `prior_roots=…attempt-03:…attempt-04`, `prior_held=8.719179` (`captures/host-dryrun-c/`) |
| Host wrapper skip-only (test wrapper: host CPU flock non-fatal) | **BLOCKED rc 73**: `job_gpu.check_cpu_binding` re-locks `cpus-64-79.lock`, held by attempt-04 PID 1278561; no prior-root verification. Expected; must end a04 first. `captures/test-wrapper.diff` is a test-only copy, not the production wrapper. |
| `git diff --check` | clean |

The test wrapper changed only the host `flock` line; the signed `preflight_authority.py` still
takes the lease itself, which is why the dry run could not pass. This is recorded rather than
worked around. The production wrapper is unchanged by the test.

## Live state at 12:28Z (read-only)

- **Ada:** attempt-04 driver PID 1278561, tmux `d3b-prod-20261208-a-a04`, still
  `card_wait index=0 … used=3371 pids=1404791`; only chunk 08 exists; `usage.json`
  `chunks_done=8, held 8.719179`. It holds `cpus-64-79.lock`. Card 0 (3,371 MiB) and cards 1–2
  (~3,169 MiB) are shared-eligible (~45 GiB free); cards 3–5 are at 22.1–22.7 GiB used
  (~26 GiB free, below 34 GiB); cards 6–7 are empty (5 MiB). Foreign co-tenants are
  `jzhan744` on 0–2 and three `vla-reasoning` jobs on 3–5; none touched.
- **deepthought:** load ~0.94; Step5 key absent; no Paper B job running.
- **TASL-2/TASL-7:** idle.
- No attempt-05 root, tmux session, campaign or chunk exists.

## Review verdict

**Awaiting the coordinator-routed independent review** of
`compute-20261209-d3b-shared-admission` @ `8886aed11`. No self-acceptance is claimed; no
production launch was made. The prior a04 prep review was tier E and accepted with conditions;
this unit changes only the host-side wrapper/launcher, the expected-seal list and the resume
protocol, but it does change a signed admission condition (empty → ≥34 GiB free), so it needs
the same independent tier-E treatment before launch.

## Decided alone

Implemented the host-side change only; chose the conservative one-UUID-per-attempt reading
(no mid-attempt card switch) because the signed protocol checks the exec environment; used
stub-card and real-Ada prepare-only dry runs; did **not** stop attempt 04, submit attempt 05,
touch a co-tenant, or start Step5.

## What happens next

1. Coordinator routes the independent review of the prep branch.
2. On acceptance: end attempt 04 between chunks, confirm the CPU lease is free, launch attempt
   05 at tag 09, and report chunk 09 onward (per-campaign successes, §10 classes, pooled rate,
   A5 prior counts, co-tenants).
3. Chunks 09–14 then follow one at a time; after all 14 seals build the §10 admission receipt,
   review it, then run the terminal audit at `052aa576` on `deepthought`.
4. Step5 once `STEP_API_KEY` is present; never take the Ada/deepthought capacity the audit needs.

## Idle, running elsewhere, blocked

- **Running here:** attempt-04 driver (PID 1278561, tmux `d3b-prod-20261208-a-a04`) waiting for
  card 0; holds `cpus-64-79.lock`. Do not duplicate.
- **Running elsewhere:** foreign `jzhan744` on Ada cards 0–2 and `vla-reasoning` on cards 3–5;
  never touched. No Paper B HTCondor job.
- **Idle:** deepthought (audit checkout pre-staged), TASL-2, TASL-7.
- **Blocked:** attempt 05 on the review; host wrapper dry run on ending attempt 04; chunks 10–14
  on the preceding seal; terminal audit on all 14 seals + reviewed admission receipt; Step5 on
  `STEP_API_KEY`.
- **Next round should check:** (a) review verdict / merge of
  `compute-20261209-d3b-shared-admission`; (b) whether attempt 04 is still waiting (card 0) or
  has started chunk 09 — if it starts, attempt 05 would resume at tag 10, not 09; (c) the
  `STEP_API_KEY` boolean; (d) do not resubmit a04 or create a second a05.

## Capture

`reports/20261209-142-capture.txt` (git tips, file hashes, dry-run results, host checks, card
and co-tenant state, Step5 key, attempt-04 process/session/lease evidence).
