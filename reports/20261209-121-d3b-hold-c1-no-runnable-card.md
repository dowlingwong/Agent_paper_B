# Compute 20261209-121 — no runnable Compute card; D.3b stays HOLD on author C1; launch assets re-verified

**for: coordinator**

**Task ID.** `compute/20261208-01`, D.3b HOLD / attempt-03 conditions (9 Dec
00:45 and 01:40), plus the historical takeover card `compute/20261126-00`.
C1 (author classification of the a02 chunk-01 worker failures) is still not
given.
**Base.** `origin/main` `d67ab1bea62e9b402187b26ca4ee05dbb3d851a1`; queue
`origin/coord/coordinator` `b95bff9bde61a20568ea1578b8ba71be10266d0f`;
report parent `origin/coord/compute`
`bb0e40d846d15ea49f45e3b8221fc4ee88765082`.
**Next action (Compute).** None until the coordinator/author posts C1. No
launch, no submission, no job.

## Result (five lines)

- **No runnable Compute card.** The only open Compute line is D.3b, and its
  sole remaining condition is C1. `AUTHOR.md` on the queue still carries both
  proposed replies as "NOT yet given by the author"; `PLAN.md` on `main` has no
  9 December row.
- **Historical takeover conditional does not fire.** Kit c1 is closed
  (`166db0eb`) and the expansion G.1b note, launch and four-node determinism
  PASS are merged (`cbc86fc5`); no `compute/20261126-04` or G.1b action is open.
- **Launch assets are unchanged and ready.** On Ada the wrapper is
  `d5120c4e…` in both recorded locations (mode 755), `start_supervisor.sh` is
  `e51c777b…` (755), both reviewed retry ledgers are installed at `$R/auth/`
  with their accepted hashes, and `run-20261208a-attempt-03` does not exist.
  The a01/a02 roots remain sealed at mode 555.
- **No Compute work anywhere.** Ada has no Compute tmux; cards 4–7 are empty
  (5 MiB) and cards 0–3 carry only another user's `jzhan744` processes.
  Deepthought and both TASLs are idle, and the only scheduler job is the held
  Paper A probe `760193.0`. Nothing was submitted, so no device-hours were
  added (total stays 0.616072 h).
- **Journal reconciled.** 293 intents (278 `submitted`, 9 `present`, 6
  `absent`); no intent lacks a recorded submission, and the last event is the
  `d3b-c2-install-test-20261209c` absence reconciliation at 23:59:56Z. This
  round wrote no journal event because it submitted nothing.

## Base and queue read

| Item | Value |
|---|---|
| `origin/main` | `d67ab1bea62e9b402187b26ca4ee05dbb3d851a1` |
| `origin/coord/coordinator` | `b95bff9bde61a20568ea1578b8ba71be10266d0f` |
| `origin/coord/compute` (parent) | `bb0e40d846d15ea49f45e3b8221fc4ee88765082` |
| Coordinator head change this round | `b95bff9bd` — author request for a coordinator re-review of the author PR heads (docs only, +2 `STATE.md` lines; no Compute card) |
| `canon/README.md`, `COMPUTE.md`, `PAPER_B_PLAN.md`, `agents/compute/SOUL.md` | read from an `origin/main` archive |
| `docs/r1/PLAN.md` §10 | read from `origin/main`; no 9 December row |
| Runbook | `docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md`; queue per §7 from `STATE.md` and `tasks/compute/20261208-01-d3b-priority.md` |

## Live host and scheduler reconciliation (read-only, 00:39–00:44Z)

| Host | Session state | GPU / load | Note |
|---|---|---|---|
| Ada `ucrtasl` | tmux only `perm`, `perm2` (author sessions); no Compute session | cards 4–7: 5 MiB, no compute apps; cards 0–3: another user's `jzhan744` Python, 2.7–3.3 GiB; not touched | no lease taken |
| deepthought | no tmux server | load 0.48; 472 GiB available | `condor_q`: 1 job, `760193.0` HOLD (Paper A container-network route probe), not ours |
| TASL-2 | no tmux server | RTX 4090 353 MiB, no compute apps; load 0.28 | idle |
| TASL-7 | no tmux server | RTX 4090 45 MiB, no compute apps; 0 users; load 0.07 | idle |

No Paper B job runs on any host. No HTCondor submission was made.

## D.3b launch-asset readiness (read-only)

Paths and expected hashes come from the accepted C2–C5 record
(`docs/r1/reports/d3b_attempt03_conditions_20261209/`, reviewed ACCEPTED @
`06b350e8`). Re-checked on Ada this round:

| Item | Observed |
|---|---|
| `run_d3b_prod_20261208a.sh` in `$R` and the prep `scripts/` | `d5120c4ec26f583b077a9b192a6ad70470f75a4b493317eb505b4747950011f2` (755) in both |
| `start_supervisor.sh` | `e51c777b2988898abe830b12bc0ed4478991d1dd0c37819a0f196983e24ed3f7` (755) |
| `auth/retry-ledger-01.json` | `d0efd624ca77727a1bdc501e51831d11c17780208c90f51042cb1e0f2110172b` |
| `auth/retry-ledger-02.json` | `df375688174ed7901bad6b53f3b2bc1e1851edc64f4110a0f7aab99e4e6df0f0` |
| `run-20261208a-attempt-03` | absent |
| sealed roots `run-20261208a`, `run-20261208a-attempt-02` | mode 555 |
| `start_supervisor.sh` usage | `GPU_INDEX GPU_UUID RUN_ROOT ATTEMPT [START_TAG]`, matching the carded launch command |

No file was written on any host. The two ledgers were already installed by the
accepted C2 work, so a §3.1 decision can launch without a further install step.

## Tests and checks

- Read-only SSH checks only (`hostname`, `date`, `tmux ls`, `nvidia-smi`
  queries, `condor_q`, `condor_status`, `sha256sum`, `stat`, `grep`); no host
  write, no lease, no container, no scheduler submission.
- `git status` clean on the report worktree; the report commit adds one file.
- No `r1/tests` claim: this round changes no code, record or signed file.
- No new review is requested; this is the round's status/closure record.

## Review verdict

Not applicable — no deliverable is submitted for review this round. The prior
C2–C5 record is already **ACCEPTED** (`review-20261209-d3b-attempt03-conditions-claude`
@ `ff2a3620`; coordinator head `5cb7cd0ff`), and the C1 classification is an
author decision, not a Compute review item.

## What happens next

1. **Next round, first check:** `AUTHOR.md` and `PLAN.md` §10 on
   `origin/coord/coordinator` / `origin/main` for C1.
2. **If C1 is rev 7 §3.1 (host loss):** launch exactly one fresh attempt 03
   from tag 01 with the reviewed command on an empty Ada card:
   ```
   cd /data1/zli538/paperb_d3b_attempt03_prep_20261209/scripts
   D3B_SESSION=d3b-prod-20261208-a-a03 bash start_supervisor.sh <INDEX> <UUID> \
     /data1/zli538/paperb_d3b_prod_20261208/run-20261208a-attempt-03 a03 01
   ```
   (card 5 `GPU-5357dc5f-5d1d-af80-a3f4-3eb5aeb38f0d` if empty, else another
   empty card). Confirm `launch-env-names.txt` `wrapper_sha256=d5120c4e`,
   `driver.log` retry-ledger installs `d0efd624` / `df375688`, preflight PASS
   and `card_admitted` on the chosen UUID. Then per sealed chunk report
   worker-success counts per campaign and halt before the next chunk if any
   campaign has zero successful runs; report immediately at cumulative
   44.383928 h (45 h total).
3. **If C1 is rev 7 §10 (STOP):** do not launch and do not install the tag-01
   ledger; D.3b ends and the line is reported as a STOP.
4. **After 14 sealed chunks:** stage and run the terminal audit at
   `052aa576…` on deepthought (m2–m5), then the frozen analysis once. The
   audit checkout was revalidated against current `main` in report 120; nothing
   has changed since.

## Idle, running elsewhere and blocked

- **Idle here:** Ada (no Compute tmux; cards 4–7 empty), deepthought (no
  tmux; audit checkout pre-staged at `052aa576`), TASL-2, TASL-7.
- **Running elsewhere:** no Paper B job. HTCondor holds only `760193.0`
  (Paper A route probe), not ours. The coordinator's author-PR re-review is a
  coordinator/Writer item.
- **Blocked:** D.3b attempt 03 and chunks 01–14 wait on **C1** (author, via the
  coordinator queue). The terminal audit/G7/frozen analysis wait on all 14
  sealed chunks. No job ID is outstanding for Compute; the next round should
  check C1 and the queue head, not a remote job.
