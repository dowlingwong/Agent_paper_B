# Compute `compute/20261206-01` — Paper C paired-fork inert preflight PASS on deepthought2; no other runnable card

**Task ID.** `compute/20261206-01` — Paper C paired forks: Paper B-safe window + inert
preflight (`R1-PAPERC-E2-FORK-A`). Deliverable branch
`compute-20261206-01-fork-preflight` @ `fcdb2a85fb2bf97069b3f56c2fa2cc8c2f26c2d7`.
**`for: coordinator`** — route the independent review of the PREFLIGHT record; then Local
renders the exact launch note. No self-acceptance is claimed.

**Base SHA.** `origin/main` `22371c71eec81079f8d19a908e4147d5712bc4b6`; queue
`origin/coord/coordinator` `7b38fd329de9b03a7b4024edd29743c565e3da3c`; report base
`origin/coord/compute` `9e5cc439bb6955982cd3a8e1316432131a1ffb25`.

**Next action stated before the work.** Kit c1/G.1b is closed and was not restarted
(`compute/20261126-04` not re-applied). Take the first ready card after the T1 STOP
round: `compute/20261206-01`. Inspect the journal and live hosts first, then run the
inert fork preflight on a Paper B-safe window; submit nothing else. Paper B first:
the T1 train/dev release remains blocked on the author's divergent-reading decision,
so no Paper B job could be delayed.

## Result (five lines)

- **PASS.** `python3 -m paperc.e2_fork_run --preflight <external spec>` returned
  `dispatch: false`, exit `0`, with one ready admission read on the clean paper
  commit `d5892031` and clean harness `a3fedbbd`.
- **No attempt root, manager call, candidate run, charge or collection.** The
  reserved output, scratch and sealed paths are absent; card 0 returned to 0 MiB;
  the lease is free; the port is closed.
- **Deliverable:** `compute-20261206-01-fork-preflight` @
  `fcdb2a85fb2bf97069b3f56c2fa2cc8c2f26c2d7`, 76 files, `SHA256SUMS` 75/75 OK from
  the pushed tree.
- **Review is pending** and is the coordinator's to route; this report claims no
  verdict.
- **Queue:** no further runnable Compute card. T1 release → A3/A5 → P.4 phase 2 →
  arms freeze → gate → D.3b all remain behind the author's T1 reading decision.
  The fork launch remains behind this review, Local's exact note and the author's
  signature.

## What ran (inert; no evidence attempt consumed)

| Item | Value |
|---|---|
| Authoritative attempt | `20261205T0000Z-fork01`, run `attempt-2` |
| Window | `2026-12-06T00:15:43Z` → `00:15:53Z` (10 s; server ready 5 s; preflight 2 s) |
| Host / account | `deepthought2` / `dwong`; 128 CPUs, 1,006 GiB; load 7.95 at ready (ceiling 64) |
| GPU / lease | L40S card 0 `GPU-201a1f72-…`, empty at start, 21,569 MiB at ready, 0 MiB after; `gpu0.lock` held by our server then `LEASE_FREE` |
| Foreign occupancy | card 1 pid `847292`, 13,598 MiB; untouched, counted only |
| Affinity | driver, server and watcher `0-62` (63 CPUs) |
| Server / watcher | `llama-server` pid `860915`; `e2_route_watch.py` pid `861564` |
| Paper B scan | none; the only `dwong` HTCondor job is the held Paper A probe `760193.0`, not touched |
| GPU time | about 10 GPU-seconds (≈0.003 GPU-h), below any reporting threshold |
| Projection (unchanged) | 9,600 manager calls and 4,344 CPU executions ≈ 18.7 serial proposer-hours + 36.2 CPU-core-hours before overhead |

`--render` reproduced the reviewed spec byte for byte from the bound checkout before
the window opened (`rendered_spec.json` = `fork_spec_ec2fb159.json`). The runner then
checked the clean checkout and module origins, the host, the clean harness, the node
metric/start digest, the worker interpreter/package probe, canonical unused attempt
paths and one watcher admission read.

`attempt-1` is preserved as a superseded engineering run: the runner itself returned
`PREFLIGHT_RC=0` and `dispatch:false`, but the driver's post-run validator read the
runner's `{"result": …}` envelope at the wrong level and exited `rc=1`; its cleanup
stopped our server/watcher and left no root. `attempt-2` reran the full inert check
with the corrected validator and exited `rc=0`. This is a driver post-processing
retry, not an evidence attempt.

## Binding lines and hashes

The deliverable record contains these exact lines, which the launch check later
requires:

```text
Verdict: ACCEPTED
Code-Commit: d5892031942b29b5b36e84011f6f3b2b29152466
Spec-SHA256: ec2fb159a5ce877e6c3c83be0636d6d65520b3ecb6e88eb2b15177826fe95026
Attempt-ID: 20261205T0000Z-fork01
Manager-Bound: 9600
CPU-Bound: 4344
Dispatch: false
Paper-B-Window: ACCEPTED
```

| Item | SHA-256 |
|---|---|
| Deliverable tip | `fcdb2a85fb2bf97069b3f56c2fa2cc8c2f26c2d7` |
| `PREFLIGHT.md` | `7eba35287bd5d2fc090364fff237e57c80a757e7970a69bff08491f27d6e4031` |
| `SHA256SUMS` | `5a508182a436e5ee62eb712f4651dd937dcdf64faed5c70bfbb54613dfffdd24` |
| `attempt-2/captures/RESULT.json` | `34341320ae96de31ad90eac0b561d192d36048ab808bcc6a3904629356c68f9b` |
| `attempt-2/captures/admission_ready.json` | `47ff68769ed1903ae8b861eb5ae1c9df3720c10a26ced4ef682d9d44b4cd8c01` |
| `attempt-2/captures/preflight.out` | `0ba8fdd4be23b36e0eddeb95562f15f698047a1009c6b70d8b8cedbe6a29696b` |
| `attempt-2/receipts/identity.json` | `db7d1543515896e04c3795a990c38be664fc9061c83ed00ef5f9ccb928e9d802` |
| `run_fork_preflight.sh` | `66a7980f7ee8d97781025d7e77acede6f0f2a3de61c1f1b74093fddf23cbc8de` |
| Exact external spec | `ec2fb159a5ce877e6c3c83be0636d6d65520b3ecb6e88eb2b15177826fe95026` |
| Worker package list | `a089bbf1fc7522a596631f4dd9535a18866336ff18edbbae14932106d94f16d3` |
| Seed manifest | `055a64c8f5498fb1298d0ef11809aa9fc947cf3a876754a43648623b455e2d5d` |

## Tests and checks

| Check | Result |
|---|---|
| `shasum -a 256 -c SHA256SUMS` from the pushed branch tree | **75/75 OK** |
| Required binding lines + `RESULT.json` assertions locally | PASS |
| `git diff --check` | clean |
| `--render` vs reviewed spec | byte-identical (`ec2fb159…`) |
| Preflight rc / dispatch | `0` / `false` |
| Attempt paths after | all three `ABSENT` |
| Server, watcher, port, lease, card | stopped / `PORT_CLOSED` / `LEASE_FREE` / 0 MiB |

No code changed and no new unit test is needed; the preflight is the check. The
reviewed `paperC/tests/test_e2_fork.py` suite remains as run by the coordinator at
`f8aea8a6` (7/7 with harness `a3fedbbd`). This task adds a record and evidence only.

## Review verdict

**Pending.** The deliverable has not been independently reviewed. The coordinator
should route a fresh reviewer at `fcdb2a85`; on acceptance, Local renders the exact
launch note for the author. The reserved attempt `20261205T0000Z-fork01` is
unconsumed.

## Queue recheck, jobs and blockers

- `git fetch origin --prune` after the task: `main` `22371c71e`, queue `7b38fd329`,
  `coord/compute` `9e5cc439` — unchanged; newest `tasks/compute/` card is still
  `20261206-01`.
- **Jobs:** two tmux sessions, both recorded:
  `fork-preflight-20261205T0000Z-fork01` (pane `845732`, attempt-1, superseded) and
  `fork-preflight-20261205T0000Z-fork01-a2` (pane `860803`, attempt-2, PASS). Both
  ended; sessions removed; no server/watcher/runner process remains.
- **Idle:** TASL-2, TASL-7 and Ada have no Paper B/Paper C job of ours; deepthought2
  has no `dwong` batch job except the foreign-held Paper A probe; the ETP pool was
  not used.
- **Blocked:** T1 train/dev release on the author's signed reading for
  campaign-divergent proposals (A `leave_out` / B `neg_inf` recommended / C three
  nodes / D no release; `AUTHOR.md`, 6 Dec 00:15 corrected). Downstream A3/A5,
  P.4 phase 2, arms freeze, the gate and D.3b wait on that receipt or their own
  later signatures.
- **Next round should check:** a new `tasks/compute/` card after `20261206-01`; the
  `AUTHOR.md` T1 decision closed; the independent verdict on `fcdb2a85`; and no
  live fork preflight session (none exists). Kit c1/G.1b stays closed.

## What happens next

1. Coordinator routes the independent review of
   `compute-20261206-01-fork-preflight` @ `fcdb2a85`.
2. On acceptance, Local renders the exact fork launch note; the author signs it, the
   coordinator publishes `R1-PAPERC-E2-FORK-LAUNCH`, and Compute takes a fresh
   production admission window for `--execute` when a Paper B-safe window exists.
3. Meanwhile the T1 decision is the only Paper B unblock; no Compute job is
   runnable until the author signs or a new card appears.

## Decided alone

To repeat the inert preflight in a second engineering attempt after the first
driver's post-run validator bug (the runner itself passed); to use card 0 and leave
the foreign process on card 1 untouched; to use the documented `deepthought2` alias;
and to remove our two finished tmux sessions. No assertion relaxed, no signed cell or
pin changed, no request edited, no scheduler job submitted, no protected payload
read, no lock retained.
