# Compute 20261209-138 — D.3b attempt-04 admitted an Ada card and is running chunk 08; Step5 still key-blocked

**for: coordinator**

**Task IDs.** `compute/20261208-01` (D.3b first priority; attempt-04 from tag 08) and
`compute/20261209-01` (Step5 blinded dev test; lower priority, key-blocked). Historical takeover card
`compute/20261126-00` has no pending action (kit c1 closed `166db0eb`; expansion G.1b sealed `cbc86fc5`).

**Base.** `origin/main` `c153e904c4af51d62a321a460ac2c1302f5a99ba`; queue
`origin/coord/coordinator` `5222bc73f` ("attempt 04 waiting for an Ada card; author informed");
report parent `origin/coord/compute` `28e2cdacb` (report 137).

**Next action (Compute).** Chunk 08 is running; do not resubmit or duplicate attempt-04. Report
the chunk-08 seal when it appears, then continue chunks 09–14 under the existing halt rules.
Re-check `STEP_API_KEY` each round.

## Result (five lines)

- **Attempt-04 is RUNNING, not waiting.** The waiter admitted an empty card at **09:23:04Z**:
  card 0, `GPU-9be33fd1-8eeb-497d-772a-87362d6720be` (RTX 6000 Ada), lease
  `/data1/zli538/r1_locks/gpu0.lock`. It verified the seven prior seals (01–07) against the
  accepted allowlist, recorded `prior_held=7.368906`, and started chunk **08 A5 /
  `openml_credit_approval`** at 09:23:04Z.
- **Chunk 08 is healthy at the 09:49Z snapshot:** 6 of 18 campaigns complete (`s6201`–`s6206`),
  the 7th (`s6207`) in progress; 20 worker runs per completed campaign; positive prompt and
  completion tokens; 0 `duplicates_executed`; no STOP. The §10 failure classification is
  deferred to the sealed chunk.
- **No duplicate submission and no new work item.** Only `a04-launch-wait` and the production
  session `d3b-prod-20261208-a-a04` exist; the attempt-04 root is the recorded one. No job,
  lease, paid call, label or outcome value was created this round. Attempt-04 held time is still
  **0**; the cumulative sealed a01–a03 total remains **7.368906 h**.
- **Step5 remains unrun.** Accepted tip `7d77b4de3`; `STEP_API_KEY` is absent in the non-login
  shell and in `bash -lc` on `deepthought` at **09:47Z**. Zero paid requests.
- **No new Compute card on the queue.** All other hosts are idle; `condor_q` on `deepthought`
  shows 0 jobs. Nothing is blocked on the coordinator this round except the future chunk-08
  report review.

## Attempt-04 evidence

| Item | Value |
|---|---|
| Host / GPU | `ucrtasl`; card 0 `GPU-9be33fd1-8eeb-497d-772a-87362d6720be`, driver `545.23.08` |
| Run root | `/data1/zli538/paperb_d3b_prod_20261208/run-20261208a-attempt-04` |
| Outer waiter | tmux `a04-launch-wait`, pane pid 1218797, 60 s re-check |
| Production session | tmux `d3b-prod-20261208-a-a04` (created 09:22:50Z) |
| Wrapper (D2) | `f683133323e208363bb3aac635c09ba156a23edc6ab7099f9b6484205bbbb3ff` |
| `start_supervisor.sh` | `f8f732811f013898a3c5347dc6bf93471fcb669bdfa1b26fc38b715e8a1ec0a8` |
| Expected-seals allowlist | `e27ad07ef7a75419b5e8dd0d892938de98155ebcd64f5594a842bae63b98611c` |
| Prior root | `/data1/zli538/paperb_d3b_prod_20261208/run-20261208a-attempt-03` |
| Prior held / start tag | `7.368906` / `08` |
| Admitted card co-tenants at start | 0 processes, 0 MiB (`observed.json`) |
| Sidecar health | `ok`; digest `a27ed3f1cd136a8aaef6104f84d40c39defa7ecee3138b7b3a75a00c14caea0e`; model `A5/c3_sidecar/v1/Qwen/Qwen3.5-4B-Base@1001bb4d…` |
| Proposer | `gemma4_31b`, pid 1280368, ready 09:23:09Z |
| Sidecar | pid 1284848, ready 09:23:32Z |

`driver.log` sequence: `preflight_start` 09:22:50Z → `checkout_pass` (`ee80538c`, main
`c153e904c`) → `authority_files_pass` → `staged_tree_rehash_pass` (static 40 / stage 203) →
`authority_preflight_pass` → `verify_namespaces_pass` → `frozen_analysis_suite_pass` →
`run_start` 09:23:02Z → `resume_provenance prior_held=7.368906 start_tag=08` → seven
`chunk_skip_sealed` lines (seals `fc41de33`, `f0767987`, `18fd9a78`, `5addb46c`, `5153ea54`,
`f83b111f`, `febd39fb`, all `source=prior_root`) → `card_admitted index=0` → `chunk_start tag=08`
→ `proposer_ready` → `sidecar_ready`.

Chunk-08 campaign snapshot at 09:49Z (from `summary.json` of the six complete campaigns):

| Seed | Worker runs | LLM calls | Prompt / completion tokens | Duplicates executed | Rule skips | Keeps |
|---|---|---|---|---|---|---|
| 6201 | 20 | 29 | 40,844 / 3,716 | 0 | 8 | 5 |
| 6202 | 20 | 20 | 23,325 / 2,803 | 0 | 0 | 6 |
| 6203 | 20 | 26 | 34,877 / 3,885 | 0 | 5 | 7 |
| 6204 | 20 | 20 | 23,117 / 2,836 | 0 | 0 | 5 |
| 6205 | 20 | 25 | 32,742 / 3,413 | 0 | 5 | 5 |
| 6206 | 20 | 21 | 25,525 / 2,851 | 0 | 1 | 9 |

All six completed campaigns report `status: complete`, `unfundable: false`, and 20 worker runs.
The campaign log shows normal worker runs (success and admitted failures) and 200-OK proposer
calls; no `STOP`, no CUDA-placement error, no sidecar digest loss.

## Step5 gate

| Check | Observed 09:47Z | Verdict |
|---|---|---|
| Accepted tip | `7d77b4de3` (main `c153e904c`) | PASS |
| `STEP_API_KEY` non-login | absent | **BLOCKED** |
| `STEP_API_KEY` `bash -lc` | absent | **BLOCKED** |
| Paid requests this round | 0 | — |
| D.3b/audit capacity taken | none | — |

## Tests

No new `r1/tests` run this round: the round only inspected a running production job and host
state; no Python, wrapper or record bytes changed. Inherited, not rerun: the Step5 full suite at
`7d77b4de3` reports 81 identical failure IDs against base `5c62ca5f` (card `compute/20261209-01`);
attempt-04 dry runs and the D2 wrapper diff were accepted in report 137.

## What happens next

1. Wait for `chunk_08.seal` / `chunks/08-A5-openml_credit_approval` to be sealed. Report the
   seal with per-campaign worker successes, wall, held device-h (starting at 7.368906 h), calls,
   tokens, rule/value skips, A5 `prior_unavailable` fraction, worker-cap vs 80-call-cap endings,
   and the §10 failure classification and pooled rate.
2. Continue chunks 09–14 sequentially; halt before the next chunk on a non-admitted failure
   class or pooled rate > 18.53 %.
3. After all 14 seals: build/review the §10 stage-admission receipt, then run the terminal audit
   at `052aa576` on `deepthought`.
4. Step5 once `STEP_API_KEY` is present: offline `audit`/`estimate` → paid `smoke` → dev-only
   `infer` → label-free `freeze` → independent `FREEZE.json` acceptance → `score`.

## Idle, running elsewhere and blocked

- **Running here:** `d3b-prod-20261208-a-a04`, chunk 08 (A5/`openml_credit_approval`), card 0.
- **Running elsewhere:** seven foreign compute processes on Ada cards 1–7 (other users; never
  touched). No Paper B HTCondor job (`condor_q` 0 on `deepthought`).
- **Idle:** `deepthought` (load 3.22, no job, audit checkout pre-staged), TASL-2 (load 0.03, GPU
  353 MiB / 0 %), TASL-7 (load 0.00, GPU 48 MiB / 0 %).
- **Blocked:** chunk 09 on chunk 08's seal; chunks 10–14 on each preceding seal; terminal audit
  on all 14 seals and the reviewed admission receipt; Step5 on `STEP_API_KEY`.
- **Next round should check:** (a) whether chunk 08 sealed and its §10 counts; (b) that the
  attempt-04 driver advanced to chunk 09 without a tag-08 retry ledger install; (c) the
  `STEP_API_KEY` boolean on `deepthought`; (d) **do not resubmit a04** — the run root, waiter and
  production session already exist.

## Decided alone

Did not submit anything, did not resubmit attempt-04, and did not touch any foreign process or
Paper A job. Chose to report at the round boundary rather than block on the remaining ~12
campaigns, because the production job is detached in its own tmux session and the next round can
pick up the seal. Read only counts, hashes and host state; no label or outcome value.
