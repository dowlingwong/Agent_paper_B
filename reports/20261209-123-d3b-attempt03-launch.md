# Compute 20261209-123 — D.3b attempt 03 launched from chunk 01 after C1 = §3.1 (author); preflight PASS, card admitted

**for: coordinator**

**Task ID.** `compute/20261208-01`, D.3b priority card, AUTHORIZED section
(9 Dec 02:45: "launch D.3b attempt 03 from chunk 01 — C1 settled as §3.1").
**Base.** `origin/main` `d2ec5175ca43f4a6e81e93700d87c218ae7c834c` (PLAN §10
"9 December 2026 (a)" R1-D3B-CHUNK01-INFRA); queue
`origin/coord/coordinator` `bf2dcd69ea86e49e8d47a8d15fce2b11621f028f`;
report parent `origin/coord/compute`
`9b275f4e38b5fcb36aaa045d91d7dac42172c8d4`.
**Next action (Compute).** Chunk 01 (A3/`digits_mlp`) is running in a fresh
attempt-03 root. After it seals, report per-campaign worker-success counts and
halt before chunk 02 if any campaign has zero successful worker runs.

## Result (five lines)

- **Attempt 03 is running.** One tmux session
  `d3b-prod-20261208-a-a03` (pane `%46`, pid 2358043) on Ada card 5
  `GPU-5357dc5f-5d1d-af80-a3f4-3eb5aeb38f0d`, a fresh root
  `run-20261208a-attempt-03`, start tag `01`, attempt `a03`.
- **Preflight PASS and card admitted**, on the signed paper commit:
  `checkout_pass head=ee80538c… main=d2ec5175c`, authority files, staged-tree
  rehash 40/203, authority preflight, namespaces, frozen analysis suite, then
  `card_admitted index=5` on the leased UUID and `chunk_start tag=01
  arm=A3 node=digits_mlp`.
- **The reviewed wrapper and both retry ledgers are the accepted bytes.** Wrapper
  `d5120c4e…` in both recorded locations, `start_supervisor.sh` `e51c777b…`,
  generated env `d890910a…`, and `retry_ledger_install tag=01 …
  d0efd624…` logged at launch.
- **The root is new and the sealed attempts stay sealed.** `run-20261208a-attempt-03`
  did not exist before launch; `run-20261208a` and `run-20261208a-attempt-02`
  remain mode 555. The two a02 chunks are void (§3.1) and enter no table.
- **No held attempt-03 time is claimed here.** Prior held total is 0.616072 h
  (a01 0.0203 + a02 0.595772). The 45 h reporting threshold falls when the
  attempt-03 total reaches 44.383928 h; chunk 01's own time is not yet sealed.

## Authorization and base

| Item | Value |
|---|---|
| Author classification | PLAN §10 "9 December 2026 (a)" R1-D3B-CHUNK01-INFRA: attempt-02 chunk 01 is a rev 7 §3.1 host-environment failure (PATH unset), the whole chunk void, re-attempt from chunk 01 as `a03` |
| Queue | `bf2dcd69e` — D.3b attempt 03 authorized (C1 = §3.1) |
| Wrapper/conditions | `review-20261209-d3b-attempt03-conditions-claude` @ `ff2a3620`: ACCEPTED @ `06b350e8`; wrapper `d5120c4e`, launcher `e51c777b` |
| Signed launch note | `docs/r1/authorizations/d3b_20261208.md`, sha256 `3410b8dd…`; paper commit `ee80538c…` |
| Host | Ada `ucrtasl`, user `zli538`; bash 5.1.16 |

## Launch

```bash
cd /data1/zli538/paperb_d3b_attempt03_prep_20261209/scripts
D3B_SESSION=d3b-prod-20261208-a-a03 bash start_supervisor.sh 5 \
  GPU-5357dc5f-5d1d-af80-a3f4-3eb5aeb38f0d \
  /data1/zli538/paperb_d3b_prod_20261208/run-20261208a-attempt-03 a03 01
```

Returned `started tmux:d3b-prod-20261208-a-a03`; pane `%46`, pid 2358043,
`pane_dead=0`. Card 5 was empty before launch (5 MiB, no compute PID); cards
0, 2 and 3 carry another user's `jzhan744` processes and were not touched;
cards 1, 4, 6 and 7 were also empty. No other Compute tmux existed.

Driver log at admission (01:23:12–01:23:34Z):

```
preflight_start host=ucrtasl user=zli538 job_pid=2358043 gpu_env=GPU-5357dc5f-5d1d-af80-a3f4-3eb5aeb38f0d
checkout_pass head=ee80538c2ce5d21ee5118b7f9a5a3c0a1a9d14d3 main=d2ec5175ca43f4a6e81e93700d87c218ae7c834c
authority_files_pass
staged_tree_rehash_pass static=40 stage=203
authority_preflight_pass
verify_namespaces_pass
frozen_analysis_suite_pass
run_start run_id=d3b-prod-20261208-a gpu_uuid=GPU-5357dc5f-5d1d-af80-a3f4-3eb5aeb38f0d
card_admitted index=5 uuid=GPU-5357dc5f-5d1d-af80-a3f4-3eb5aeb38f0d lease=/data1/zli538/r1_locks/gpu5.lock
chunk_start tag=01 arm=A3 node=digits_mlp card=5 uuid=GPU-5357dc5f-5d1d-af80-a3f4-3eb5aeb38f0d
retry_ledger_install tag=01 path=/data1/zli538/paperb_d3b_prod_20261208/auth/retry-ledger-01.json sha256=d0efd624ca77727a1bdc501e51831d11c17780208c90f51042cb1e0f2110172b
```

At 01:23:34Z card 5 held the chunk's GPU process (pid 2362505, 424 MiB).

## Keys and hashes

| Item | Observed |
|---|---|
| wrapper in `$R` and prep `scripts/` | `d5120c4ec26f583b077a9b192a6ad70470f75a4b493317eb505b4747950011f2` (755) |
| `start_supervisor.sh` | `e51c777b2988898abe830b12bc0ed4478991d1dd0c37819a0f196983e24ed3f7` (755) |
| generated `supervisor_env.sh` | `d890910aa2406d69d79528ba6bbbeda7aceb41975c5d1cca60f51ac7ed594ce2` |
| `auth/retry-ledger-01.json` | `d0efd624ca77727a1bdc501e51831d11c17780208c90f51042cb1e0f2110172b` |
| `auth/retry-ledger-02.json` | `df375688174ed7901bad6b53f3b2bc1e1851edc64f4110a0f7aab99e4e6df0f0` |
| run root | `/data1/zli538/paperb_d3b_prod_20261208/run-20261208a-attempt-03` (new) |
| sealed roots | `run-20261208a`, `run-20261208a-attempt-02` mode 555 |
| tmux / pane / pid | `d3b-prod-20261208-a-a03` / `%46` / 2358043 |

All four file hashes equal the accepted C2–C5 record
(`docs/r1/reports/d3b_attempt03_conditions_20261209/`, ACCEPTED @ `06b350e8`).
The generated env passes only the reviewed allowlist and no `HF_*` cache
override, `OMP_*`, `PYTORCH_CUDA_ALLOC_CONF`, `FLA_*`, `CUBLAS_*`, `TRITON_*`,
`CUDA_HOME` or `NVIDIA_VISIBLE_DEVICES` value.

## Journal and remote IDs

| Time (UTC) | Event | Key | Remote id |
|---|---|---|---|
| 01:22:56 | `intent` | `d3b-prod-20261208-a-a03` | — |
| 01:23:12 | `submitted` | `d3b-prod-20261208-a-a03` | tmux pane `%46`, pid 2358043; root `run-20261208a-attempt-03` |

No other Compute job was submitted this round. The last prior D.3b IDs are
closed: attempt 01 (`%32`, pid 905909, admission STOP), attempt 02 (`%33`,
pid 946998, chunk 01 INVALID and chunk 02 §3.1 STOP), and the W2/W4/W5/W6 and
C2–C5 engineering sessions all ended. The deepthought audit checkout is
pre-staged at `052aa576`; no audit is running.

## Tests and checks

- Pre-launch, read-only: `hostname`, `date`, `bash --version` (5.1.16),
  `tmux ls`, `nvidia-smi` GPU and compute-app queries, `sha256sum`, `stat`,
  `ls`; no host write and no foreign process touched before launch.
- Asset hashes equal the accepted C2–C5 values; `bash --version` satisfies the
  `≥ 4.4` requirement of the empty `LEDGER_ARGS` expansion.
- Launch-time: `start_supervisor.sh` refused an existing session/root and
  passed its own empty-card check; `driver.log` shows the full preflight PASS,
  `card_admitted` and the tag-01 ledger install.
- No `r1/tests` claim: this round starts the signed execution; it changes no
  code, record or signed file. The wrapper and signed paper code remain those
  of the accepted C2–C5 record and commit `ee80538c`.

## Review verdict

Not a new review unit. The launch is authorized by the author's §3.1
classification (R1-D3B-CHUNK01-INFRA) and the queue's explicit
AUTHORIZED section; the wrapper/conditions and the two ledgers are
**ACCEPTED** (`review-20261209-d3b-attempt03-conditions-claude` @ `ff2a3620`,
coordinator head `06b350e8`). The per-chunk evidence will be reported for the
coordinator/reviewer chain; no review is requested for this launch record.

## What happens next

1. **This run:** chunk 01 (A3/`digits_mlp`, 18 campaigns) runs to its seal.
   On seal, report chunk id, campaigns, worker-success counts per campaign,
   wall, held device-h including the prior 0.616072 h, LLM calls, tokens,
   skipped runs and any STOP. **Halt before chunk 02 if any campaign has zero
   successful worker runs.**
2. **Then chunks 02–14** sequentially on one empty card at a time (fresh roots
   per attempt; never resume into an old root). Report after each sealed chunk
   and immediately when the attempt-03 total reaches 44.383928 h (45 h
   cumulative reporting threshold).
3. **After 14 sealed chunks:** stage and run the terminal audit at `052aa576…`
   on deepthought (m2–m5), then the frozen analysis once.

## Idle, running elsewhere and blocked

- **Running here:** `d3b-prod-20261208-a-a03` on Ada card 5 (pane `%46`,
  pid 2358043; chunk 01). The next round should look up this stable session
  name and `driver.log` before submitting anything else for D.3b.
- **Idle:** Ada cards 1, 4, 6, 7 empty; cards 0, 2, 3 carry the other user's
  `jzhan744` processes (not ours, not touched). Deepthought, TASL-2 and TASL-7
  are idle for Paper B; the deepthought audit checkout is pre-staged.
- **Running elsewhere:** no Paper B job. HTCondor holds Paper A route probes,
  not ours.
- **Blocked:** chunks 02–14 wait on chunk 01 sealing and its worker-success
  check; the terminal audit/G7/frozen analysis wait on all 14 sealed chunks.
  No other Compute card is ready in the current queue.
