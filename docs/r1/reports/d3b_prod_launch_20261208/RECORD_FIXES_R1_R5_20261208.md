# D.3b production record — attempt-01 review fixes R1–R5

**Record.** `docs/r1/reports/d3b_prod_launch_20261208/` on
`compute-20261208-d3b-prod-launch`.
**Review.** `review-20260808-d3b-attempt01-claude` @ `f9176098`,
`docs/r1/reviews/D3B_PROD_ATTEMPT01_STOP_REVIEW_20261208.md`, ACCEPTED
WITH REQUIRED RECORD FIXES @ `33bf1015`.
**Scope.** Record and reporting only. No attempt-02 process, signed file,
pin or code was changed. Attempt 02 has since stopped at chunk 02; that
separate event is in `captures/attempt-02/CHUNK-02-STOP_20261208.md`.

## R1 — missing logs committed; manifest self-consistent

The four files the review found missing are now committed with the final
host bytes, together with the attempt-01 proposer/probe/launch/props logs
and the observed JSON:

| File | SHA-256 |
|---|---|
| `captures/attempt-01/driver.log` | `d0be9e353cd655a41a9b740973efa28bac2e99494b5530f01b7506c0a6b1320e` |
| `captures/attempt-01/chunk-01.log` | `82a0be76e552a0ee8d38fcb2e72887747e9320b69576a5b697f53b2e017f2395` |
| `captures/attempt-01/logs/01-launch.txt` | `a77bc214f92e563c3e163ede615c208ef700fb85ff5153bf0deea5f7a0b51104` |
| `captures/attempt-01/logs/01-probe.txt` | `7dff6cca9ed236dcd7753a0988108d7f54427f7bf9378357300301c4aec3b56a` |
| `captures/attempt-01/logs/01-proposer.log` | `fe0b7894dd9b05a47d7bfb7a1430533e05c13871d8dac22aefacc87b2ed7229e` |
| `captures/attempt-01/logs/01-props.json` | `1081c32d3d8a2441698d623f25c986f1b2d48349112184c88e5bf1de9e5965e8` |
| `captures/attempt-01/status/01-A3-digits_mlp-observed.json` | `bb7bd019de00604a78d5e27a2f9b3d84c3baf13895ec4f2901b7aad7741a097f` |
| `captures/attempt-02/driver.log` | `534360ac85fadc98f305b4a3413369ba62dcc52410369c70c0721f37ba8725b3` |
| `captures/attempt-02/logs/01-A3-digits_mlp.log` | `f7e14207184311a945ed34f58f4883d2976bae276801bdb0e832db6ea8635f86` |

The previous commit had staged only 21:38/21:41 snapshots of the two
attempt-02 files (hashes `68bad0c5…` and `6a111dd9…`). They are replaced by
the final sealed bytes; the original 19-entry manifest is preserved as
`SHA256SUMS.launch-117` so the snapshot hashes remain auditable. The
complete new `SHA256SUMS` covers every committed file in this directory.

**Seal delta for `driver.log`.** The host `seal_dir` hashed `driver.log`
before appending its final `sealed <root> sha256=…` line. The committed
full logs therefore differ from the seal by exactly that last line:

| Root | seal entry (pre-line) | committed full file |
|---|---|---|
| attempt 01 | `59ab0638…` (21 lines) | `d0be9e35…` (22 lines) |
| attempt 02 | `34735b5c…` (29 lines) | `534360ac…` (30 lines) |

`head -n -1 driver.log | sha256sum` reproduces the seal entry in both
cases. This is a launcher sealing-order defect, not altered evidence; the
attempt-03 wrapper fix is separate and does not rewrite either root.

## R2 — attempt-01 driver bytes recovered, with diff

Both attempt-01 tool files survived under distinct names on Ada:

| File | SHA-256 |
|---|---|
| `captures/attempt-01/scripts/run_d3b_prod_20261208a.sh.attempt-01` | `fb9c380fbd3a53471df5b14270bc5e966c162b68ecad852092bd85a2ea20be5e` |
| `captures/attempt-01/scripts/make_launch.py.attempt-01` | `d9cc73ad9a5994926f0d952ee29607de1c01ceb7b7ea482a58f55feebd35c296` |

`captures/attempt-01/attempt-01-vs-attempt-02.diff` is a zero-context
diff against attempt 02 (`e48015ed…`); the two scripts themselves are
committed byte-exact, so the diff can be regenerated from them. Behaviour changes, all host-side:

1. `CUDA_VISIBLE_DEVICES` is read from the exec environment
   (`GPU_ENV`) and required before any work; `acquire_card` selects only
   that UUID and no longer exports it late. The reviewed `/proc` check now
   sees it.
2. The preflight UUID/lease is derived from `GPU_ENV` instead of hard-coded
   card 5.
3. `D3B_RUN_ROOT`/`D3B_ATTEMPT`/`D3B_SESSION` overrides; `RUN_ID` and
   `SESSION` files.
4. Held time starts at card admission (`CHUNK_START_NS` before
   `make_launch`), not at the `systemd-run` call; `usage.json` and
   `THRESHOLD_45` are written.
5. `status` JSON gains `wall_seconds`, `chunk_start_utc` and
   `chunk_end_utc`.
6. `TOTAL_HELD` accumulates across chunks; the card is released at
   `run_done`; the chunk log is sealed before teardown.

The attempt-01 and attempt-02 preflight outputs remain byte-identical
(`preflight-authority.json` `fcb7d6ba…`).

## R3 — sealed roots read-only; fresh-path guard; attempt-02 command

At 2026-12-08T22:44Z both sealed roots were made read-only
(`chmod -R a-w`); `stat` now reports `555` for each directory and `444/400`
for the files. The attempt-01 root remains
`/data1/zli538/paperb_d3b_prod_20261208/run-20261208a`; attempt 02 remains
`/data1/zli538/paperb_d3b_prod_20261208/run-20261208a-attempt-02`.

The attempt-03 candidate wrapper
(`captures/scripts/run_d3b_prod_20261208a.sh`, `5a88a670…`) now requires
`D3B_RUN_ROOT` and `D3B_ATTEMPT` explicitly and refuses a root that
already contains `STOP.json`, `SHA256SUMS`, `DONE` or
`PREFLIGHT_ONLY_DONE`.

**Attempt-02 launch command.** The literal shell line was not preserved
(no shell history or tmux scrollback). It is reconstructed from
`attempt-02/SESSION`, `RUN_ID`, `driver.log` and the journal entry, with
the exact assignments that produced the logged run:

```bash
CUDA_VISIBLE_DEVICES=GPU-3719bd35-06de-4674-7c7a-e56136fed589 \
D3B_RUN_ROOT=/data1/zli538/paperb_d3b_prod_20261208/run-20261208a-attempt-02 \
D3B_ATTEMPT=a02 D3B_SESSION=d3b-prod-20261208-a-a02 \
tmux new-session -d -s d3b-prod-20261208-a-a02 \
  'bash /data1/zli538/paperb_d3b_prod_20261208/run_d3b_prod_20261208a.sh'
```

The driver log's first line is `21:37:26Z preflight_start … job_pid=946998
gpu_env=GPU-3719bd35-…`; `SESSION` says `tmux:d3b-prod-20261208-a-a02`.
The reconstruction is marked as such so no later reader treats it as a
captured byte string.

## R4 — held-device-hour accounting

| Attempt | Held | Source |
|---|---|---|
| attempt 01 | 0.0203 h | `card_admitted` 21:31:08Z to STOP 21:32:21Z in `captures/attempt-01/driver.log` |
| attempt 02 | 0.595772 h | `captures/attempt-02/usage.json` (chunk 01 0.556770 + chunk 02 0.039002) |
| **total before attempt 03** | **0.616072 h** | sum |

Reports give this sum. The signed 45-hour threshold is reported when the
attempt-03 total reaches 44.383928 h (45.000000 − 0.616072). On a STOP with
code 79–83 and no `usage.json`, held time is taken from the last
`card_admitted` line in `driver.log`, as the review requires.

## R5 — preflight STOPs disclosed; classification; binding table

The attempt-01 root holds three preflight STOP records, not two. All are
pre-campaign: no card was admitted, no campaign, proposal, manager call or
worker run exists, and no outcome information was produced.

| UTC | Code | Detail | Seal | Surviving record |
|---|---|---|---|---|
| 21:12:45 | 73 | authority/environment preflight failed | `9a8ec36a…` | `driver.log` only; authority logs not preserved |
| 21:13:23 | 75 | frozen synthetic analysis suite failed | `413905ab…` | `logs/preflight-attempt-1/STOP.json` `b1b70d6a…` |
| 21:13:56 | 75 | frozen synthetic analysis suite failed | `016c634c…` | `logs/preflight-attempt-2/STOP.json` `bad62155…` |

The two code-75 stops came from the frozen synthetic suite invocation
before the wrapper was corrected at ~21:14Z; the failing test output was
overwritten by the passing run (its hash `212f3270…` is in the
preflight-attempt-2 seal; the passing output is `c9431a6c…`, 53 passed,
18 subtests). The code-73 stop's specific log was overwritten by the next
preflight; only the `driver.log` line survives. A separate shell error at
21:30Z (`taskset: failed to execute run_d3b_prod_20261208a.sh: No such file
or directory`) was corrected by invoking the script by absolute path; the
next preflight passed at 21:30:38Z.

**Classification.** The preflight stops are pre-campaign tooling failures,
not protocol STOPs and not chunk attempts. Attempt 01 then reached
admission and stopped at the reviewed job-CUDA check; the coordinator
recorded that as a §3.1 infrastructure/admission failure. It never admitted
chunk 01, so `infra_attempts = 1` (attempt 02) is correct.

**Binding table addition.** `preflight_authority.py`
(`4e407b08f291e550f32359dd51f41cb2db4ad036f2d39439848217333e1c83c0`) is
a review binding of this record; it is listed in the README table.

## New event after the review

Attempt 02 stopped at chunk 02 (`A5`/`digits_mlp`) at 22:14:32Z, rc 2,
before any campaign. Cause: the wrapper did not set `HF_HOME`, so the
campaign process inherited Ada's `HF_HOME=/data1/zhixu/.cache/huggingface`,
which lacks the six tokenizer snapshots. The full analysis and the prepared
attempt-03 fix are in `captures/attempt-02/CHUNK-02-STOP_20261208.md`.
That event needs the coordinator's classification and an independent
review of the wrapper diff before attempt 03.
