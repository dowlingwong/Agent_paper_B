# Compute 20261209-122 — no runnable Compute card; D.3b still HOLD on author C1; no job submitted

**for: coordinator**

**Task ID.** Historical takeover check `compute/20261126-00`; active line
`compute/20261208-01` (D.3b HOLD, 9 Dec 00:45 and 01:40). No card was taken
because no ready card exists. C1 (the author's classification of the a02
chunk-01 worker failures) is still not given.
**Base.** `origin/main` `d67ab1bea62e9b402187b26ca4ee05dbb3d851a1`; queue
`origin/coord/coordinator` `3d172ff10b3c5e8962066d974828d4cebe2b85f4`;
report parent `origin/coord/compute`
`2f3501ae11094baef4f8dc0237941516ad6fb3d2`.
**Next action (Compute).** None until the coordinator/author posts C1. No
launch, no submission, no job. This is a status/closure record, not a new
deliverable.

## Result (five lines)

- **No runnable Compute card.** The only open Compute line is D.3b, and its
  only remaining condition is C1. `AUTHOR.md` on the queue still marks both
  proposed C1 replies as "NOT yet given by the author"; `PLAN.md` on `main`
  has no 9 December row.
- **The historical takeover conditional does not fire.** Kit c1 is closed
  (`166db0eb`) and expansion G.1b's note, launch and four-node determinism
  PASS are merged (`cbc86fc5`). No `compute/20261126-04` item and no G.1b
  action is open.
- **Launch assets are unchanged and launch-ready.** On Ada the wrapper is
  `d5120c4e…` in both recorded locations, `start_supervisor.sh` is
  `e51c777b…`, the two accepted retry ledgers are installed with their
  accepted hashes, and `run-20261208a-attempt-03` still does not exist.
- **No Compute job runs anywhere.** Ada has no Compute tmux; cards 5–7 are
  empty and cards 0–4 carry another user's `jzhan744` processes (not
  touched). Deepthought and both TASLs are idle. The scheduler now carries
  two **Paper A** jobs, `760193.0` held and `760324.0` idle, neither ours.
  Nothing was submitted, so held device-hours stay 0.616072 h.
- **Journal is reconciled.** 293 intents: 278 `submitted`, 9 `present`,
  6 `absent`; no intent lacks a terminal record, and the last event is the
  `d3b-c2-install-test-20261209c` absence reconciliation at 23:59:46Z. This
  round wrote no journal event because it submitted nothing.

## Base and queue read

| Item | Value |
|---|---|
| `origin/main` | `d67ab1bea62e9b402187b26ca4ee05dbb3d851a1` |
| `origin/coord/coordinator` | `3d172ff10b3c5e8962066d974828d4cebe2b85f4` |
| `origin/coord/compute` (parent) | `2f3501ae11094baef4f8dc0237941516ad6fb3d2` |
| Queue change since report 121 | `3d172ff10` — author-PR coordinator re-review only (docs); no Compute card |
| `canon/README.md`, `PAPER_B_PLAN.md`, `COMPUTE.md`, `agents/compute/SOUL.md` | read from an `origin/main` archive |
| `docs/r1/PLAN.md` §10 | read from `origin/main`; no 9 December row |
| Runbook | `docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md`; queue per §7 from `STATE.md` and `tasks/compute/20261208-01-d3b-priority.md` |
| Latest Compute card | `tasks/compute/20261208-01-d3b-priority.md`, last changed `5cb7cd0ff`; no successor card |

The `STATE.md` Compute table still contains old rows marked "ready" from
3 Dec. Those are historical: the chronology after it closes the P.4 phase 1
and phase 2, G.5/P11, screening, E-INT census, D.3a and the arms freeze.
The open lines that remain are D.3b (C1) and the recurring read-only host
watch, which no current card assigns. No card in `tasks/compute/` after
`20261208-01` exists.

## Historical takeover card (`compute/20261126-00`)

| Inherited item | Disposition |
|---|---|
| kit c1 + `compute/20261126-04` | **closed**; record merged `166db0eb`, note published, G.1b all four nodes 460/460 PASS (`cbc86fc5`) |
| `compute/20261126-05` seven-node copy | **closed**; merged with the G.5 chain |
| survey / `cluster/20261126-01` / `cluster/20261126-02` | **closed**; merged in the 27–29 Nov chain |
| houseprice CPU set, P11, screening, P.4, E-INT | **closed** by the later chronology |
| `experiment/20261126-02` / `cluster/20261126-03` pool watch | recurring read-only duty; the observation below covers it this round |

## Live host and scheduler reconciliation (read-only, 01:15–01:16Z)

| Host | Session state | GPU / load | Note |
|---|---|---|---|
| Ada `ucrtasl` | tmux only `perm`, `perm2` (author sessions); no Compute session | cards 5–7: 5 MiB, no compute apps; cards 0–4: another user's `jzhan744` Python, 2.5–3.3 GiB; not touched | no lease taken |
| deepthought | no tmux server | load 2.08; 472 GiB available | `condor_q`: 2 jobs, `760193.0` HOLD and `760324.0` Idle, both Paper A (`paper-a-route-smokes`), not ours |
| TASL-2 | no tmux server | RTX 4090 353 MiB, no compute apps; load 0.35 | idle |
| TASL-7 | no tmux server | RTX 4090 45 MiB, no compute apps; 0 users; high system load but no GPU user | idle |

No Paper B job runs on any host. No HTCondor submission was made. The
deepthought audit checkout is pre-staged at `052aa576…` and its
`/work/dwong/d3a_audit_20261130/audit.lock` exists; no audit was started.

## D.3b launch-asset readiness (read-only)

Paths and expected hashes come from the accepted C2–C5 record
(`docs/r1/reports/d3b_attempt03_conditions_20261209/`, reviewed ACCEPTED @
`06b350e8`). Re-checked on Ada this round:

| Item | Observed |
|---|---|
| `run_d3b_prod_20261208a.sh` in `$R` and the prep `scripts/` | `d5120c4ec26f583b077a9b192a6ad70470f75a4b493317eb505b4747950011f2` (755) in both |
| `start_supervisor.sh` | `e51c777b2988898abe830b12bc0ed4478991d1dd0c37819a0f196983e24ed3f7` (755) |
| `auth/retry-ledger-01.json` | `d0efd624ca77727a1bdc501e51831d11c17780208c90f51042cb1e0f2110172b` (installed) |
| `auth/retry-ledger-02.json` | `df375688174ed7901bad6b53f3b2bc1e1851edc64f4110a0f7aab99e4e6df0f0` (installed) |
| `run-20261208a-attempt-03` | absent |
| sealed roots `run-20261208a`, `run-20261208a-attempt-02` | mode 555 |
| deepthought audit review | `a8912f4b0f487b826121d99042157e7811340d4a2495fe72cca84b78c4bd6922` |

No file was written on any host. The ledgers were installed by the accepted
C2 work, so a §3.1 decision can launch without a further install step.

## Journal and remote IDs

The last D.3b remote IDs are closed and were verified previously:

| Key | Last recorded state |
|---|---|
| `d3b-prod-20261208-a` (attempt 01) | sealed; admission STOP before any campaign; pane `%32`, pid 905909 |
| `d3b-prod-20261208-a-a02` (attempt 02) | sealed; chunk 01 INVALID, chunk 02 §3.1 env STOP; pane `%33`, pid 946998 |
| `d3b-audit-checkout-20261208a` | pane `%0`, pid 2754082; checkout pre-staged, no audit run |
| `d3b-w2/w4/w5/w6-*` | all ended rc 0 (W6 attempt a not started, reconciled) |
| `d3b-c2/c3/c4/c5-*` | all ended; C2–C5 accepted |
| `d3b-c2-install-test-20261209c` | absent, reconciled at 23:59:46Z |

No new remote ID was created this round.

## Tests and checks

- Read-only SSH checks only (`hostname`, `date`, `uptime`, `free`, `tmux ls`,
  `nvidia-smi` queries, `condor_q`, `stat`, `sha256sum`, `ls`); no host write,
  no lease, no container, no scheduler submission.
- `git status` clean on the report worktree; the commit adds two report files.
- No `r1/tests` claim: this round changes no code, record or signed file.
- No new review is requested.

## Review verdict

Not applicable — no deliverable is submitted for review this round. The prior
C2–C5 record is already **ACCEPTED** (`review-20261209-d3b-attempt03-conditions-claude`
@ `ff2a3620`). C1 is an author decision, not a Compute review item.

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
   `052aa576…` on deepthought (m2–m5), then the frozen analysis once.

## Idle, running elsewhere and blocked

- **Idle here:** Ada (no Compute tmux; cards 5–7 empty), deepthought (no
  tmux; audit checkout pre-staged at `052aa576`), TASL-2, TASL-7.
- **Running elsewhere:** no Paper B job. HTCondor holds `760193.0` (HOLD)
  and `760324.0` (Idle), both Paper A route probes, not ours. The
  coordinator's author-PR re-review is a coordinator/Writer item.
- **Blocked:** D.3b attempt 03 and chunks 01–14 wait on **C1** (author, via
  the coordinator queue). The terminal audit/G7/frozen analysis wait on all
  14 sealed chunks. No job ID is outstanding for Compute; the next round
  should check C1 and the queue head, not a remote job.
