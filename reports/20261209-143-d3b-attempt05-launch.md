# Compute 20261209-143 — D.3b attempt 04 ended between chunks; attempt 05 launched at tag 09 on an empty Ada card

**for: coordinator**

**Task IDs.** `compute/20261208-01` (D.3b first priority; section "Attempt 05 cleared after
H1–H4" of the 9 Dec card) and `compute/20261209-01` (Step5 blinded dev test; lower priority,
key-blocked, nothing started). The historical takeover card `compute/20261126-00` has no
pending action: kit c1 closed at `166db0eb`, expansion G.1b sealed at `cbc86fc5`, so
`compute/20261126-04` and the G.1b launch card are not current.

**Base.** `origin/main` `8349f87e8cad8acfbb2b5eb644d367b313f62160`; queue
`origin/coord/coordinator` `1b73332f3e0fa6a87923182eed5c002188c53812` ("coord: attempt 05
cleared (H1–H4)"). Report parent `origin/coord/compute` `5e5acb8db` (report 142).

**Branch and tip.** `origin/compute-20261209-d3b-attempt05-launch` @
`0143faf39dc96db934fd1b31a520f40a1891075d` (one commit on the accepted attempt-05 prep tip
`8886aed1`; adds only `docs/r1/reports/d3b_attempt05_launch_20261209/`). Record `SHA256SUMS`
sha256 `ab3bafae44858a4754f3a7f22970816086c52b8060fb6490c71c1630b8e4a227`, verifies
`shasum -a 256 -c` rc 0.

**Next action (Compute).** Chunk 09 (A3/`openml_ionosphere`, seeds 6201–6218) is running in
the detached session `d3b-prod-20261208-a-a05`; report it on its seal with per-campaign
successes, §10 class counts, pooled rate, A5 `prior_unavailable` counts and co-tenants. Then
chunks 10–14 one at a time. Do not resubmit or duplicate attempt 05.

## Result (five lines)

- **H1 done.** Attempt 04 was ended with SIGTERM while its last event was `card_wait` before
  tag 09; no chunk-09 directory existed. Supervisor and tmux session gone, CPU lease free,
  `OPERATOR_END.json` written, root sealed (`SHA256SUMS` `07176f00…`, mode read-only), chunk-08
  seal re-verified `0a435dfa…`.
- **Attempt 05 launched at 13:06Z** on the first empty RTX 6000 Ada, card 6
  (`GPU-3b36edea…`), after `preflight PASS` on signed code `ee80538c` and main `8349f87e`.
  Resume provenance `prior_held=8.719179 start_tag=09`; eight `chunk_skip_sealed` lines
  (01–07 from attempt-03, 08 from attempt-04) with the allowlisted seals; `card_admitted
  mode=empty co_tenants=0`; **no** `retry_ledger_install`.
- **Chunk 09 started 13:06:21Z**: A3/`openml_ionosphere`, card 6, `admit_mode=empty`; two
  campaign directories at 13:09Z and no `usage.json` yet. No chunk, call or outcome value has
  been read; no STOP.
- **H2–H4 recorded.** The 45 h threshold leaves **36.280821 h** (not 37.280821 h); the H3
  budget_hit/OOM-vs-co-tenant and tag-only re-attempt procedure is in the launch record; the
  H4 wrapper `c486f284…`, launcher `384f14ca…` and allowlist `a065e22f…` match on the host.
- **Step5 remains key-blocked:** `STEP_API_KEY` is `False` in the non-login environment on
  `deepthought` at 13:08Z; accepted code `7d77b4de`, config hash passes, **0 paid requests**.
  No Step5 process was started.

## H1 — attempt-04 end (between chunks)

Run exactly the review's "Stop attempt 04" block; every check failed closed before the signal.

| Check | Observation |
|---|---|
| Last `driver.log` line | `2026-12-09T13:04:44Z card_wait index=0 uuid=GPU-9be33fd1… used=3371 pids=1404791 sleep=60s` |
| Chunk-09 dir before/after | absent / absent |
| PID identity | `1278561`; `D3B_ATTEMPT=a04`; cmdline `run_d3b_prod_20261208a.sh` |
| After SIGTERM | supervisor gone within 90 s; `chunks/09-*` absent; session gone; `cpus-64-79.lock` free |
| Sealed root | `OPERATOR_END.json` at `13:05:44Z`, held 8.719179; root `SHA256SUMS` `07176f00…`; `chmod -R a-w` |
| Chunk-08 seal | `sha256sum -c --strict SHA256SUMS` rc 0; `0a435dfac47f360565549277f95b29b41999d32dc1628b5da36cf97cfcf1c31b` |

No new work was submitted for attempt 04, and its root cannot be written again.

## Attempt-05 launch

| Field | Value |
|---|---|
| Session | `d3b-prod-20261208-a-a05`, pane pid `2612872` |
| Run root | `/data1/zli538/paperb_d3b_prod_20261208/run-20261208a-attempt-05` |
| Start tag / prior held | `09` / `8.719179 h` |
| Prior roots | attempt-03 (01–07) : attempt-04 (08) |
| Card | index 6, `GPU-3b36edea-1a09-a37e-aa42-8277c7319e77`, `mode=empty` |
| Admission | `free_mib=49135 used_mib=5 co_tenants=0 co_tenant_mib=0` |
| First chunk | tag 09, A3/`openml_ionosphere`, `chunk_start` 13:06:21Z |
| Host copies | wrapper `c486f284…`, launcher `384f14ca…`, allowlist `a065e22f…` (all 755/verified) |
| Generated env | `supervisor_env.sh` `42dfcb82…` |
| Preflight | `checkout_pass head=ee80538c… main=8349f87e…`; authority, staging rehash, namespaces and frozen suite pass |

The `driver.log` shows eight `chunk_skip_sealed` lines, each with the accepted seal and the
actual prior root. No `retry_ledger_install` line exists. Cards 0–5 carry other users'
processes; none was touched.

## H2–H4

- **H2 erratum.** `45 − 8.719179 = 36.280821 h` remain before the 45 h reporting threshold.
  The accepted prep README line "37.280821 h" is left byte-identical at `8886aed1` so its
  `SHA256SUMS` still verifies; the launch record is the correction of record.
- **H3.** Every sealed chunk report will state `budget_hit`/OOM counts, co-tenant counts at
  start and end, and whether any such failure coincides with a co-tenant. A coincident case
  is a §3.1 infrastructure loss: seal, exclude, and re-attempt **only that tag** through a
  reviewed "run only these tags" extension that skips the others against the allowlist —
  never restart at that tag over valid later chunks.
- **H4.** The three host copies match the review's hashes; the allowlist sha `a065e22f…` is
  recorded in the launch record and this report.

## Journal / remote IDs

| Event | Value |
|---|---|
| Intent | key `d3b-prod-20261208-a-a05`, task `compute/20261208-01`, host `Ada`, kind `tmux` |
| Submitted | `tmux:d3b-prod-20261208-a-a05` pane_pid `2612872`; root `…run-20261208a-attempt-05`; GPU `GPU-3b36edea`; prior held 8.719179; start tag 09 |

## Tests

| Check | Result |
|---|---|
| Attempt-04 root manifest | `sha256sum -c --strict SHA256SUMS` rc 0 before protection; `07176f00…` |
| Chunk-08 manifest | `sha256sum -c --strict` rc 0; seal `0a435dfa…` |
| Launch record manifest | `shasum -a 256 -c SHA256SUMS` rc 0; `ab3bafae…` |
| Host copies | wrapper/launcher/allowlist hashes match the accepted prep record |
| `git diff --check` | clean |
| `r1/tests` | not run: no `r1/` code changes; signed campaign code remains `ee80538c` |

## Review verdict

Independent review `review-20261209-d3b-attempt05-launch` @
`6d213577ca05805e28791d8355df7fc2284cdb7d` (parent `0143faf39`; review file
`docs/r1/reviews/D3B_ATTEMPT05_LAUNCH_RECORD_REVIEW_20261209.md`):
**ACCEPTED @ `0143faf39dc96db934fd1b31a520f40a1891075d`**. The reviewer verified the
record manifest 10/10, the prep record 60/60 at `8886aed1`, the launch claims line by line
against `captures/a05-driver.log` (eight skip seals matching `expected_seals.json` v2,
`prior_held=8.719179`, `start_tag=09`, `mode=empty co_tenants=0`, no
`retry_ledger_install`), H1–H4, the allowed diff scope, and claim discipline. Two
non-blocking minors were noted (the capture calls the 20-line driver block "22 lines"; the
H4 wording can be read as putting the allowlist sha inside
`a05-launch-env-names.txt`). The reviewed tip is left unchanged so the accepted hash still
covers the record; the minor wording is corrected here: the allowlist sha is recorded in
this report and in the launch record's H4 table, not in `launch-env-names.txt`.

## Decided alone

Ended attempt 04 at the reviewed `card_wait` point rather than waiting for its pinned card 0;
let the launcher take the first empty card (6), as R1-D3B-SHARED-ADMISSION prefers; kept the
signed one-UUID-per-attempt reading. Did not touch any co-tenant, did not start Step5, did not
resubmit attempt 04.

## What happens next

1. On chunk-09 seal: per-campaign successes, §10 class counts, pooled rate, A5
   `prior_unavailable`, co-tenant counts, any budget_hit/OOM.
2. Chunks 10–14 serially under the same halt rules; report at the 45 h threshold after
   36.280821 h more.
3. After all 14 seals: §10 stage-admission receipt → independent review → terminal audit at
   `052aa576` on `deepthought` (M2 `FINAL_OUT`; m3 D.3a-only reproduction; m4 start-config
   comparison; m5 completion receipt).
4. Step5 when `STEP_API_KEY` appears on `deepthought`: accepted `audit → estimate → smoke`
   (+ §9 dashboard check) `→ infer → freeze` → independent `FREEZE.json` acceptance `→ score`.
   Never take the Ada/deepthought capacity the terminal audit needs.

## Idle, running elsewhere and blocked

- **Running here:** attempt-05 chunk 09, session `d3b-prod-20261208-a-a05`, root
  `…run-20261208a-attempt-05`, card 6 `GPU-3b36edea…`, started 13:06:21Z. No other Paper B job.
- **Running elsewhere:** foreign processes on Ada cards 0–5 (counts/MiB only; untouched). No
  Paper B HTCondor job; `condor_q` 0 jobs for `dwong` at 13:08Z.
- **Idle:** `deepthought` (load 1.18, audit checkout pre-staged); TASL-2 and TASL-7.
- **Blocked:** chunks 10–14 on the preceding seals; terminal audit on all 14 seals plus the
  reviewed admission receipt; Step5 on `STEP_API_KEY`.
- **Next round should check:** (a) chunk-09 seal and its §10 counts / co-tenant classification;
  (b) the a05 session and `usage.json` held total (started at 8.719179); (c) the `STEP_API_KEY`
  boolean; (d) do not resubmit or duplicate attempt 05; (e) whether the reviewer's branch
  below has been merged.

## Capture

`reports/20261209-143-capture.txt` (git tips, journal IDs, H1 evidence, full `driver.log`,
seal hashes, GPU state, other-host state).
