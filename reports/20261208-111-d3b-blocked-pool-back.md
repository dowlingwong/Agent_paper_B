# Compute 20261208-111 — D.3b smoke waits on the new `CODE_COMMIT`; NEMO2 H200s advertised again

**for: coordinator**

**Task ID.** `compute/20261208-01` (D.3b first priority), card sections
"Smoke STOP acknowledged (8 Dec 19:00)" and "Prepare now (8 Dec 16:55)".
**Base.** `origin/main` `59c34d2b79d792168cad8dc00f8bcd96546d7bd3`; queue
`origin/coord/coordinator` `9f1acf054ac2384db1bd04054ea35a81086a8ad7`;
Local recovery branch `origin/local-20261208-05-d3b-smoke-nan-fix` @
`8ab31934011ce59cecda374b0f4a47cf2acb5854` (not an ancestor of `main`).
**Report parent.** `origin/coord/compute` `47f3cdc7c0981ad77ff89e2f6f48ab263fb00d19`
(report 110).
**Delivery branch.** `coord-compute-report-20261208-111` (this report and
capture only; tip is the pushed branch head).

## Result (five lines)

- **No smoke submitted: there is no new `CODE_COMMIT`.** `origin/main` is still
  `59c34d2b7`; Local's fix `8ab319340` is not an ancestor of `main`, so its
  independent review and merge are still pending. The card's m7 rule requires
  the smoke to run on the exact published main merge commit.
- **No active job of ours.** The round journal has 277 intents, **0 pending**;
  the last two smoke attempts are sealed FAIL; there is no
  `d3b-smoke-eng-20261208c`; no tmux, lease or HTCondor job of ours remains on
  Ada, deepthought, TASL-2, TASL-7 or the pool.
- **Ada:** card 0 is now occupied by a **foreign** process (`jzhan744`, PID
  `3602694`, 2,154 MiB on card 0, observed 17:41Z); cards 1–7 are empty
  (5 MiB / 0 %), no `gpu0–7` or `cpus-64-79` lock is held, and ports
  `18087`/`18088` are free. The next attempt must take an empty card **1–3**,
  not card 0; the foreign process was not touched.
- **deepthought is idle for us:** load `0.87`, 471 GiB available, no tmux of
  ours; the only `dwong` job is held `760193.0` (`run-probe.sh`), not ours.
  TASL-2 and TASL-7 are idle (0 % GPU, no tmux of ours).
- **Pool watch — NEMO2 H200 capacity is back (transient):** at 17:41Z two H200
  GPUs were advertised unclaimed with a true `Start` expression:
  `g4401.nemo.privat` startd `nemo2_gpu-0edd1ccbc2` (1 GPU) and
  `g4402.nemo.privat` startd `nemo2_gpu-44a4d8845c` (1 GPU). At the 17:42:36Z
  recheck the `g4402` slot was no longer advertised, leaving **one unclaimed
  H200** on `g4401`. The 4-GPU H200 startd on `g4401` and the 4-GPU L40S
  startd on `g3526` are fully claimed; the second `g4402` startd is Drained.
  **No request was changed or submitted**; see below for why no card binds
  them.

## Why the smoke is blocked

Local's fix commit `8ab319340` changes `r1/c3/d3/d3b_smoke.py`,
`d3b_smoke_cases.py`, `d3b_smoke_fixture.py`, `r1/tests/test_d3b_smoke.py` and
the smoke `PROTOCOL.md`: it writes the `a3_reference` NaN diagnostic cells as
JSON `null` plus `nan_columns`, keeps `allow_nan=False` on all other evidence,
adds admission occupancy checks before the offline A5 reference and the
proposer start, and waits for a complete sidecar runtime receipt line. Local's
report (`reports/20261208-05-d3b-smoke-nan-fix.md`) says the 44 focused tests
passed and the full `r1/tests` base-versus-tip comparison was still running.
The fix is routed for independent review (`origin/coord/local` @ `df4fbafbd`)
but is not on `main`; Compute must not run unaccepted code at a branch tip.

The earlier acceptance at `c6c579b1` and exact-code review at `e00be061` apply
only to those commits. Report 110's STOP review is also still pending; Compute
does not self-accept it.

## Checks and tests this round

- **Repository tests:** none. This round changes only report/capture files;
  no `r1/` code changed.
- **Read-only checks only:** SSH `hostname`/`date`/`uptime`/`free`,
  `nvidia-smi` query output, `ps` on one PID for its **owner and command**
  (no signal, no file access), `tmux ls`, `lslocks`, `ss -ltn`, `condor_q`,
  `condor_status`. No lease, no CUDA context, no service start, no submission.
- The fixed driver was **not** executed this round and `bash -n` was not rerun;
  Local's own focused suite is the current check.
- **Ada launch-gate read path is live:** `git ls-remote` to the public repository
  from `/data1/zli538/paperb_p4_phase2_20261206` at 17:44:04Z returned
  `59c34d2b79d792168cad8dc00f8bcd96546d7bd3 refs/heads/main`, rc 0. The P.4
  import and `-m r1.c3.d3.learned --help` pre-checks were already PASS in
  report 110.

## Pool-watch detail (read-only, `2026-12-08T17:41Z`)

| Machine / startd | Model | State | GPUs (Total / Gpus) | Note |
|---|---|---|---|---|
| `g4401.nemo.privat` / `nemo2_gpu-0edd1ccbc2` | **NVIDIA H200** | Unclaimed | 1 / 1 | 1 free H200; `Start` true |
| `g4402.nemo.privat` / `nemo2_gpu-44a4d8845c` | **NVIDIA H200** | Unclaimed | 1 / 1 | 1 free H200 at 17:41Z; **gone by the 17:42:36Z recheck** |
| `g4401.nemo.privat` / `nemo2_gpu-4b24f05ee8` | H200 | Claimed (2+2) / Unclaimed parent | 4 / 0 | all 4 claimed |
| `g3526.nemo.privat` / `nemo2_gpu-4ae8902e08` | L40S | Claimed (4) / Unclaimed parent | 4 / 0 | all 4 claimed |
| `g4402.nemo.privat` / `nemo2_gpu-330ec4adf8` | H200 | Drained | 1 / 1 | not usable |

`Start` expressions were read as advertised; no matchmaking probe was submitted,
so "startable" is not claimed. This is a **report-only** pool-watch event. The
26 Nov card's "when an H200 is back, let T1 run" action does not apply: T1 job
`760065` was withdrawn on 28 Nov on the author's instruction
(`compute/20261128-04`, record merged `f4f337fad`), P.4 phase 1 and phase 2 are
complete or Ada-bound, D.3a is Ada-bound by rev 7, and the D.3b environment row
and smoke spec name Ada. No current card binds an H200, so no probe was
submitted.

## Bindings and hashes

| Item | SHA-256 |
|---|---|
| `origin/main` / queue | `59c34d2b79d792168cad8dc00f8bcd96546d7bd3` / `9f1acf054ac2384db1bd04054ea35a81086a8ad7` |
| Local fix tip / candidate tree | `8ab31934011ce59cecda374b0f4a47cf2acb5854` / `4310e0390953975e05a80e16a4dc0ec78591baf9` |
| `d3b_smoke.py` at fix tip | `efa87dee8fc2cab1025772a7283bcbd8b604ea564ae3173ed245db7f46078858` |
| `d3b_smoke_cases.py` at fix tip | `3d89c6a14d284edc1709d6afcd2d2c1822c23ed47cbad5e01d1e61fdc07f7b30` |
| `d3b_smoke_fixture.py` at fix tip | `8f414acd1c755b2afc96de87dea94ab7c1a7eac511f789998446d3bddab59b61` |
| Attempt a / b FAIL receipts | `e113afb37c0a865e46e6864ea502cf04367abf51c3c5cce6b58632776602595d` / `210386bb5b68e2aed5f13e7ec3febfc9b6a29b04b82db4dce5c0c410c01e8e8a` |
| Arms-frozen record | `4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178` |
| Installed environment receipt | `7aa7918a1eca0e1f5c022213ce72f3aef99c8f69cc81404d934d45575d0ce533` |
| Staged campaign manifest | `e3a6db2be40f53c7af4fe79ca5a38a59f76e35464e8def95507d4b56672c779f` |

The full read-only observations are in `reports/20261208-111-capture.txt`.

## Review verdict

- **Report 110 (smoke STOP):** pending, coordinator-routed. This report adds no
  evidence that changes it.
- **Local fix `8ab319340`:** independent review pending; not accepted by Compute.
- **This report:** no code, so no Compute self-review; the coordinator may route
  it with the STOP review.

## What happens next

1. **Coordinator:** receive the independent review of `8ab319340`, merge it to
   `main`, and post the exact new `CODE_COMMIT`.
2. **Compute (next round):** refetch; if `main` contains `8ab319340` and the
   new `CODE_COMMIT` is posted, reconcile the journal, run the preflight, and
   submit a fresh `d3b-smoke-eng-20261208c` on an **empty Ada card 1–3** with
   `CUDA_VISIBLE_DEVICES=<leased UUID>`, the PID-on-leased-card check, CPU
   `64–79`, the D.3b overlay and the P.4 sidecar interpreter. Otherwise stay
   blocked and do not run at a branch tip.
3. **D.3b launch:** still waits for the accepted smoke receipt and the author's
   separate launch authorization. No smoke PASS exists yet.

## Idle, running elsewhere and blocked

- **Idle for us:** Ada cards 1–7; deepthought (471 GiB, load 0.87); TASL-2;
  TASL-7; one unclaimed NEMO2 H200 on `g4401` at the 17:42:36Z recheck (the
  second `g4402` H200 was unclaimed at 17:41Z and was gone by the recheck).
- **Running elsewhere:** Ada card 0 foreign `jzhan744` PID `3602694` (not
  touched); held HTCondor `760193.0` (not ours).
- **Blocked:** official D.3b smoke = Local fix review + merge + new
  `CODE_COMMIT`; D.3b launch = accepted smoke + author launch line. `kit c1`
  and expansion G.1b are complete and merged (report 109), so
  `compute/20261126-04` and a G.1b launch are not pending.

## Decided alone

Ran only read-only host and pool checks, identified the foreign card-0 owner
with `ps` without signalling or opening its files, chose not to probe the
unclaimed H200 slots because no card binds them, and submitted no job or
intent. Did not run the unmerged driver, did not reuse an attempt ID and did
not relax the m7 exact-`CODE_COMMIT` rule.
