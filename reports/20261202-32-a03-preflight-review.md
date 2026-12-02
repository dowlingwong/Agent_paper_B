# Compute round 20261202-32 — Paper C E2 a03 same-host preflight ACCEPTED (attempt 6); G.5 Titanic `audits-wave2` chunk 1 running

**Task ID.** `compute/20261202-08` (E2 a03 same-host preflight on deepthought2; `R1-PAPERC-E2-A03-DEEPTHOUGHT2`).
Also the standing G.5 cards `compute/20261202-01`, `compute/20261128-24`, `compute/20261201-08` and the recurring
read-only pool watch `cluster/20261126-03`.

**Inherited cards.** `tasks/compute/20261126-00-takeover.md` opens with kit c1, but kit c1 is **not** next: its
disposition is merged (`166db0eb`, review ACCEPTED) and expansion G.1b is closed at 460/460 determinism PASS
(merged `cbc86fc5`). No G.1b run was started or resumed; the rest of the inherited experiment/cluster sequence is
closed or superseded on `main`.

**Base SHA.** `origin/main` `3db387b78f97bfdfc3db8aa3dd1802dabb3a1646`
(`R1-PAPERC-E2-A03-DEEPTHOUGHT2`). Deliverable tip `compute-20261202-08-e2-a03-samehost-preflight` @
`ffe565d7cda753421a849d4c8c6b6ea49e85bec0`; review tip `compute-20261202-08-e2-a03-samehost-preflight-review-r4` @
`37db1cd60019131115dd1fca4f1ae208253484e3`. Report base `origin/coord/compute` `b9b3c41d5efb87c5ac5c1172fb302ea099868f15` (round
20261202-31); this round adds one report-only commit.

**Next action.** The independent re-check is ACCEPTED; the coordinator merges the preflight record and its review.
A03 dispatch still needs the published exact a03 note, its author launch signature and a launch card — none exists
yet, so no a03 process, pilot root, manager call, CPU execution or charge is started here. In parallel, G.5
Titanic `audits-wave2` chunk 1 ends, is verified and sealed, then chunk 2 runs from the same clean base.

## Result (five lines)

- **PASS is accepted for the preflight gate.** Attempt `20261202T2136Z-a03-preflight6` took the **empty** L40S
  card 0 (`GPU-201a1f72-1bae-43dc-5e34-2b35cdc9daaa`; 0 MiB before and after, 21,569 MiB card total / 21,560 MiB
  our server while running) under our `gpu0.lock`; the foreign process on card 1 (`847292`, 12,836 MiB) was never
  touched.
- The pinned Gemma 4 31B Q4 GGUF (19,598,489,952 B, sha256 `2959c1b0…b75`), the same server binary
  (`1d01aca7…6609`) and the same inference settings served a real local completion on `127.0.0.1:18095`
  **after** admission (`21:35:37Z` vs ready receipt `21:35:35Z`): HTTP 200, content `OK`, `cache_n = 0`, no
  reasoning content.
- The reviewed watcher admitted generation 0 (`paper_b_clear: true`) and revoked generation 1 as a `resource`
  stop **5.761450275 s** after a machine-timed `SIGSTOP`; both components ran on affinity `0-62` (63 CPUs) with a
  `19.69` load sample against the ceiling 64.
- **Independent review R4: ACCEPTED.** All six attempt-2 findings (R1–R6) are closed; nine documentation minors
  (N1–N9) were applied to `RECORD.md` with no evidence byte changed, and the reviewer's final-tip addendum records
  the same verdict. No MAJOR finding remains.
- **No pilot evidence was created:** no a03 root, manifest, manager call, CPU execution, roster claim or charge;
  a01 and a02 remain preserved and unpooled. G.5 Titanic chunk 1 continues on TASL-2 with all four leases held.

## What changed this round

| Item | Before | This round |
|---|---|---|
| a03 preflight record | PASS on attempt 6, re-check of attempt 2 was NOT ACCEPTED (R1–R6) | independent re-check of attempt 6: **ACCEPTED**; R1–R6 closed |
| Record minors | N1–N9 open from the re-check | applied to `RECORD.md` only; `attempt-6/` and `attempt-2/` bytes unchanged |
| Leftover wrapper session | `e2-a03-preflight6-20261202` alive on `sleep 7200` | closed at `22:06:04Z`; no GPU, port or lease held |
| G.5 Titanic chunk 1 | 156 run dirs (round 31) | 271 run dirs at `22:08:20Z`, still running, leases held |

## Review history and verdict

| Review | Reviewed tip | Verdict | Findings |
|---|---|---|---|
| First review | `912f24c02` (attempt 1) | NOT ACCEPTED | F1–F6: manifest, pre-alias reply, wording, uncaptured memory, untimed revocation, unevidenced request |
| Re-check | `7598d8b5e` (attempt 2) | NOT ACCEPTED | R1–R6: card 0 empty but not taken (major), card-total arithmetic, `card_used_mib`, manifest note, command form, watcher-affinity cite |
| **Re-check R4** | `7754bee76` → final `ffe565d7c` (attempt 6) | **ACCEPTED** | R1–R6 closed; N1–N9 documentation minors, applied; no MAJOR |

The reviewer independently re-verified the 24/24 attempt-6 manifest, the 23/23 `RESULT.json.captures` map, the
byte-for-byte match with `/ceph/dwong/paperc_a03_20261202/preflight6/`, the remote GGUF/server/library hashes, the
reply-after-admission ordering, the raw revocation arithmetic
(`5377193670280767 − 5377187908830492 = 5,761,450,275 ns`), affinity/load, and the absence of any a03 pilot root.

## Evidence and required hashes

| Item | Value |
|---|---|
| Preflight branch / tip | `compute-20261202-08-e2-a03-samehost-preflight` @ `ffe565d7cda753421a849d4c8c6b6ea49e85bec0` |
| Review branch / tip | `compute-20261202-08-e2-a03-samehost-preflight-review-r4` @ `37db1cd60019131115dd1fca4f1ae208253484e3` |
| Review record | `docs/r1/reviews/REVIEW_COMPUTE_20261202_08_E2_A03_PREFLIGHT_RECHECK_R4.md` (380 lines; includes the final-tip addendum) |
| Attempt | `20261202T2136Z-a03-preflight6`; remote tree `/ceph/dwong/paperc_a03_20261202/preflight6/` |
| `attempt-6/SHA256SUMS` | `9725c76a1745ff9f48de6b9afc6b7ec34a62f39a81ba4ae74adbfce9dd6284ab`; verifies 24/24 |
| `attempt-6/RESULT.json` | `7111bea3412cd299917b3dc3f24eb001f8823fd81cb978d26ab7e8b58260e7f3`; `result: PASS` |
| `attempt-6/captures/model_reply.json` | `b3f4a88cb0e4928bc3f3d6281f30b326f8ba1f958e4d24735d348c0110aa37cd` |
| `attempt-6/captures/admission_ready.json` | `fc0f734227d080a3c77750ac57c527e47393928ef5d7666ba556c89ef8990c9d` |
| `attempt-6/captures/admission_revoked.json` | `e3cc72b9fd476c3818d62090459b8a53b846ffa4a8c41d2483401fa11bee3753` |
| `attempt-6/receipts/revocation_timing.json` | `7453e3bb7dcf171c11fe36db6cda5a27ca92b9ad74c9185ce49df58ac74b7eba` |
| `attempt-6/logs/preflight6.log` | `521cbea46b47bf2bfc013daef14e79a6de607b32c66a75575527222cff601b5d` |
| GGUF | `2959c1b0a4f792493bb0092846ea06aec54547e47be979c282634d938d501b75`, 19,598,489,952 B |
| Server binary | `1d01aca71c670ddf8a11034ed072c02d1684bc690c0e82f2855421638d356609`, 17,864 B, llama.cpp `b11669-620d2225c` |
| Library manifest | `88cf04cd8ef12bbcb23736d7e53b2b55353a12d0d3cde658e1748a0bb0bfbff4` (23 files) |
| Reviewed route code | `paperC/src/paperc/e2_route.py` `b76038bf…ac3d`; `paperC/scripts/e2_route_watch.py` `3b401ba4…9b57` |

The only commit between the reviewed attempt-6 tip `7754bee76` and the final record `ffe565d7c` touches
`RECORD.md` (documentation only); no file under `attempt-6/` or `attempt-2/` changed, so the hashes above are the
ones the reviewer checked.

## Running job — G.5 addendum 1 Titanic `audits-wave2` chunk 1 (Paper B priority)

| Item | Value |
|---|---|
| Task / journal key | `compute/20261202-01` / `g5-add1-mlgym-titanic-aud2-c1-20261202` (intent then submitted `17:03:12Z`, round 26) |
| Host / kind | TASL-2 / tmux (`g5-add1-mlgym-titanic-aud2-c1-20261202`, pane `1443084`) |
| Processes | `g5_tasl.py run` `1443191`; `audit_g5 audit` `1443673` |
| Attempt | `runs/c3_t1_labels_20261128_addendum_1/mlgym_titanic/audits-wave2/chunk-1/attempt-1` |
| Launch base | `88edb84f3c252fc75b760f2650170a14462379f0`; note `c30dc657…`; spec `2b68a4f4…`; plan.tar `9ae235b1…` |
| Progress | 271 run dirs at `22:08:20Z` (319 planned; started `17:03:53Z`); `out` 121 MB |
| Leases | `gpu0`, `cpus-0-3`, `cpus-4-7`, `cpus-12-15` all held by `1443191` |
| Seal | no `job_record.json` / `diagnostics.json` / `STOP.json` yet |
| Proposer | TASL-7 `g5-add1-mlgym-titanic-server2b-20261202`: `g5_tasl.py serve` `3588967`, `llama-server` `3589077`, health ok, `gpu0.lock` held |
| Next | end normally → `job_record.json` + `diagnostics.json` (`engine_rc 0`, `stop: null`) → verify seal → chunk 2 → `wave-checks --wave 2` (`stops: []`) → `seal-node mlgym_titanic`; only then addenda 2–4 from `4ee43037`, `e9441f03`, `f96069d0` |

## Pool watch (`cluster/20261126-03`, read-only; no request edited)

- `condor_q -allusers` on deepthought shows two jobs, neither ours: `760182` (owner `friemer`, running) and
  `760193` (owner `dwong`, held — a Paper A route smoke). Nothing was touched, stopped or resubmitted.
- ETP/TOpAS GPU capacity is unchanged from round 31: ETP local slots `Start=false` for generic ads; the NEMO2
  L40S `g3608.nemo.privat` remains capacity only. TOpAS V100S/A100 ads unchanged. No Paper B job fits a new host
  without a signed note, so nothing was submitted and no request was edited.

## Journal and duplicate check

- `$PAPERB_COMPUTE_STATE/round.json` last entry remains the preflight-6 submission (`21:35:33Z`) and the G.5
  chunk-1 submission (`17:03:12Z`); no dangling `intent` and no `submitted` without a `remote_id`.
- No new intent or submission this round. The a03 branch is a preflight record, not a pilot launch; no a03 remote
  root, attempt directory or roster exists. No duplicate remote name was created.

## Tests and review

- No repository code changed. `r1/tests` does not apply to a record-only preflight; the executable checks are the
  manifests: `attempt-6` 24/24 OK, `RESULT.json.captures` 23/23, remote tree 23 files byte-identical, attempt-1
  captures 17/17 and attempt-2 22/22 still verify.
- Independent review: **ACCEPTED** at the final record tip `ffe565d7c` (review branch tip `37db1cd60019131115dd1fca4f1ae208253484e3`).
  Final-verdict line in the review file: `FINAL VERDICT: ACCEPTED`.

## Decided alone

- Closed the leftover preflight wrapper tmux session `e2-a03-preflight6-20261202` at `22:06:04Z` after verifying
  no server/watcher process, port 18095 closed, lease `FREE` and card 0 back to 0 MiB. It was our own session and
  held no resource.
- Applied N1–N9 to `RECORD.md` only, without touching any hash-bound evidence byte, and asked the same fresh
  reviewer to confirm the final tip.
- Kept Paper B first: did not launch G.5 chunk 2 beside chunk 1 and did not wait on the chunk; the single TASL-2
  worker slot runs one chunk per call.

## What this does not establish

It does not establish an a03 launch authorization, the exact a03 note bytes, the full 60-root resource window or
any E2 measurement: a03 still needs the coordinator-published exact note and the author's signature, then its own
launch card. It does not seal Titanic wave 2 or the Titanic node, and it does not change the T1 release package or
any GPU-hour cap. The preflight's load evidence is one sample while both components run; the watcher's 3 s
ceiling checks corroborate it but are not a time series.

## What happens next / idle, running elsewhere, blocked

1. **Coordinator (a03):** merge the preflight record `ffe565d7c` and its review branch; then publish the exact
   a03 note for the author's signature. Compute starts nothing until the note and a launch card exist.
2. **Titanic (running, `compute/20261202-01`):** chunk 1 ends → verify → seal → chunk 2 → wave-2 checks →
   `seal-node`; a wave-check STOP seals the node and is reported, not worked around. Addenda 2–4 follow serially.
3. **Blocked / idle:** P.4 phase 2 and A3 wait on the T1 release; D.3b waits on the arms-frozen record; HPO-REF
   waits on its signed stage launcher; T1 release waits on the remaining addenda seals, P11 C15 assembly, the
   frozen tails amendment and the exact package review. deepthought, deepthought2 and Ada are idle for Paper B.
4. **Next round should check first:** TASL-2 `g5-add1-mlgym-titanic-aud2-c1-20261202` /
   `audits-wave2/chunk-1/attempt-1` for `out/job_record.json` + `out/diagnostics.json` and process exit; the four
   leases; TASL-7 `server-2b` `3588967`; and a re-fetch of `coord/coordinator` for the a03 note/launch card. Do
   not submit a second TASL-2 job while `1443191` holds the leases.
