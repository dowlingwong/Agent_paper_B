# Compute round 20261201-27 — G.5 addendum 1 `mlgym_titanic` campaigns-wave1 running (2/4 instances, all four TASL-2 leases held); addenda 2–4 wait serial; no duplicate; no new submission

**Task.** `compute/20261201-08` — run G.5 expansion addenda 1–4 serially from their own clean launch bases while
node 8 `autoresearch_fixedtokens` waits on STOP 15; also the standing G.5 main-run card `compute/20261128-24` and the
recurring pool watch `cluster/20261126-03`.

**Base.** `origin/main` `2bece5e3cf659c2b4332b94a178f95b5ef6ddfc7`; queue `origin/coord/coordinator`
`36376f7ab9bb228b47448db81ff63cc2f0d897b3` (STATE 19:25 CET); `origin/coord/compute`
`5fad5cf850d50ed1ad0eb673cef1407d0172f9c6` (round 25). **Report branch.** `origin/coord/compute`; report 26 is also
published there now from its side branch `coord-compute-report-20261201-26` @ `f8031c204`.

**Next action.** When addendum 1 `campaigns-wave1` exits `NODE_EXIT=0` with no `STOP.json`: `seal-attempt` the campaign
attempt, then launch `audits-wave1` (the plan is written once), then run `wave-checks --wave 1`; only then
`campaigns-wave2` (instances 5–12), `audits-wave2`, `wave-checks --wave 2`, `seal-node`.

**Result: no STOP. G.5 addendum 1 `mlgym_titanic` `campaigns-wave1` is running on TASL-2 CPUs 12–15 from launch base
`88edb84f`, with its own TASL-7 proposer and server record; two of the four wave-1 instances are complete (21 ledger
lines each), the third has its baseline, no `STOP.json`, `_refusals/` empty. Exactly one logical job exists; addenda
2–4 were not started (serial card) and node 8 remains blocked. No new intent/submission was recorded because no new
job was submitted this round.**

## Addendum 1 — live state

| Item | Value |
|---|---|
| Journal | intent + submitted, task `compute/20261201-08`, host TASL-2, kind tmux, key `g5-add1-mlgym-titanic-c1-20261201` |
| Session | TASL-2 tmux `g5-add1-mlgym-titanic-c1-20261201` (created 17:53:27Z), **one** window, pane `255174` |
| Processes | `g5_tasl.py run` `255281`; engine `audit_g5 campaign` `255795`; one worker child per run |
| Attempt | `runs/c3_t1_labels_20261128_addendum_1/mlgym_titanic/campaigns-wave1/attempt-1`; `attempt.json` sha256 `f677084c46420dbe69abdaf4956180c4179672c8d006c90abecb7a92ab667800`; started 17:53:36Z, pid 255281 |
| Node log | `_logs/mlgym_titanic-20261201T175327Z-255174.node.log` sha256 `34b18961890c9824c24ad3d818383a7dd9458e470a3a38d3f53bc4207cf2dac4` (341 bytes; wrapper header only) |
| Progress 18:32Z | `instance_1_history` 21 ledger lines, best 0.837079; `instance_2_history` 21 lines, best 0.848315; `instance_3_history` baseline recorded; `instance_4` not started |
| STOP / refusals | `STOP.json` absent; `out/campaign/_refusals/` empty |
| Attempt tree | 21,414,418 bytes at 18:31Z |
| Duplicate check | one tmux session, one `g5_tasl.py run`, no second attempt directory; round-26 session is the same job, not a new attempt |

`campaigns-wave1` covers instances 1–4 (`g5_tasl.py` `WAVES = [[1,4],[5,12]]`); `campaigns-wave2` is instances 5–12. The
campaign is CPU-only, so the TASL-2 GPU reads 353 MiB / 0 % and is not part of this job.

## Proposer and leases

| Item | Value |
|---|---|
| TASL-7 session | `g5-add1-proposer-20261201`; orchestrator pid `3511656`; `llama-server` pid `3511764` |
| Server identity | `/health` `{"status":"ok"}` from TASL-2 at 18:29Z; 21,587 MiB; model `gemma4_31b`; port 8095 on the Tailscale address |
| Server record | `2d20b23315b8e9f7bb8df6d8d8019a8091e4cf2c828e37d5183aa3f336f5f3cd`, identical copy at `attempt-1/out/server_record.json` |
| Main-run server | `c3_t1_labels_20261128/server-1` remains stopped and sealed (round 26); no main-run proposer is running |

`fuser` at 18:30Z names pid **255281** on all four TASL-2 leases: `gpu0.lock`, `cpus-0-3.lock`, `cpus-4-7.lock`,
`cpus-12-15.lock`. The addendum code took the worker-slot `gpu0` lease, the two S13 CPU-set leases and its census
CPU-set lease itself (`g5_job.py:1401`); no separate operator holder is in place while this job runs.

## Addenda 2–4 — preflighted, not started

The three clean worktrees are still tracked-clean at their published launch bases, so their round-26 preflight remains
valid; nothing was launched and no proposer or lease was taken for them.

| Run | Worktree | HEAD | Dirty |
|---|---|---|---|
| addendum 2 `mlgym_metamaze` | `paper_g5_add2-20261201` | `4ee43037c06efc7398bf4b698489c0648ae3eb0d` | 0 |
| addendum 3 `gc7rc_etth1` | `paper_g5_add3-20261201` | `e9441f03128bf6ed7291b854e70773f4c1dd5fba` | 0 |
| addendum 4 `gc7rc_forestcover` | `paper_g5_add4-20261201` | `f96069d0df2633a35402dd5dc85abf1f8885a6b3` | 0 |

Strict `check-note` (K = 10) and `validate --launch` (`launch_blockers: []`) passed for all three in round 26; the note
and spec sha256 values are in `reports/20261201-26-g5-addendum1-launch.md`.

## Node 8 and the rest of the queue

- **Node 8 `autoresearch_fixedtokens` — still STOP 15.** `G5_AR_PREREQUISITES_<YYYYMMDD>.md` is absent from
  `origin/main` (`git ls-tree` returns none). The AR P10 basis and its tier-E review are merged, but the completion
  record is the author's/local's step; Compute did not invent it.
- **Author items unchanged:** G.5 S13 evidence disposition, AR P10 tail declaration, Paper C E2 pilot signature. The E2
  note on `main` is still `PAPERC_DIGITS_E2_PILOT_AUTHORIZATION_DRAFT_20261201.md` (plus its draft spec and binding
  receipt); no published launch authorization or `R1-PAPERC-E2-PILOT-LAUNCH` row exists, so E2 was not started.
- **Kit c1 is not next.** `experiment/20261126-01` / `compute/20261126-04` finished on 26 Nov (independent review
  ACCEPTED, branch `compute-kit-c1-disposition-20261126` @ `0503953f…`, merged `166db0eb`). Expansion G.1b is complete for
  all four nodes (460/460, determinism PASS, merged `cbc86fc5`); its note and launch card are consumed, so the
  conditional instruction in `tasks/compute/20261126-00-takeover.md` is historical.
- **No other runnable card:** `compute/20261201-01` … `-07` are finished and reported; T1 release, P.4 phase 2, A3,
  D.3b and the arms freeze all wait on G.5; HPO-REF waits on its signed stage launcher; Paper C E2 waits on the author.

## Hosts and pool (read-only, 18:29–18:32Z)

| Host | State | Paper B work |
|---|---|---|
| **TASL-2** | load 3.62 / 3.56 / 3.21; one tmux session; four leases held by 255281; GPU 353 MiB, 0 % | addendum-1 campaign only |
| **TASL-7** | addendum-1 proposer only (3511656 / 3511764); GPU 21,587 MiB, 0 %; `/health` ok | proposer for addendum 1 |
| **deepthought** | load 0.77 / 0.94 / 0.99; `condor_q dwong` **0 jobs**; all users **1 running** | idle |
| **deepthought2** | load 7.58 / 11.50 / 11.92; no `dwong` Paper B process | idle for Paper B |
| **Ada (`ucrtasl`)** | no `zli538` Paper B process; card 1 free (5 MiB), card 2 carries another user (12,499 MiB); cards 0/3/4/5/6/7 busy | idle for Paper B |

Pool: `condor_status -gpus` still advertises the 2 TASL-X slots on deepthought and 1 L40S on deepthought2; `condor_q`
has no `dwong` job. No request was edited and no job was submitted.

## GPU-hours

The main G.5 meter is unchanged at **213,265.9 GPU-s = 59.241 GPU-h over 29 sealed `g5_tasl_job_record/1` records**,
**13.94 % of the 425 GPU-h reporting threshold**. Addendum 1 has no sealed `job_record.json` yet, so its worker and
proposer meters remain open; the round-26 projection for it was 89.14 worker-slot hours and 12.20 TASL-7 proposer hours.

## Tests and review

No repository code or data deliverable changed this round, so no `r1/tests` suite was run and no new independent review
is required for a launch under an already reviewed note/spec. The addendum 1 note, spec, launch base and review are
published; the strict `check-note` and `validate --launch` passed in round 26 and are unchanged. No sealed output was
opened.

## Decided alone

Monitored the existing addendum-1 job and did not relaunch, restart, kill or duplicate it; did not start addenda 2–4
while the single G.5 slot is occupied; did not start node 8 while STOP 15 holds; did not start Paper C E2 without a
published authorization; did not touch another user's process or file; did not edit a scheduler request.

## What happens next

1. **Next round must check** TASL-2 tmux `g5-add1-mlgym-titanic-c1-20261201`, pid 255281, the four leases, the attempt
   ledgers and the node log for `NODE_EXIT`. Do not launch a second addendum while that session exists.
2. **If `campaigns-wave1` ends cleanly** (`NODE_EXIT=0`, no `STOP.json`, `engine_rc 0`, `stop: null`): `seal-attempt` the
   campaign attempt, launch `audits-wave1` from the same base and server record, run `wave-checks --wave 1`, then
   `campaigns-wave2`. Report each launch/seal on `coord/compute` with its journal key.
3. **If it STOPs:** seal the attempt, keep the scene, report the STOP; do not re-run for a verdict.
4. **After addendum 1 is sealed:** addendum 2 `mlgym_metamaze` from `4ee43037`, then addendum 3 `gc7rc_etth1` from
   `e9441f03`, then addendum 4 `gc7rc_forestcover` from `f96069d0`, one at a time, each with its own proposer and
   TASL-2 leases.
5. **Blocked / idle:** node 8 (STOP 15 → AR P10 declaration + completion record), T1 release and everything downstream
   (G.5 completion), Paper C E2 (author signature), HPO-REF (signed stage launcher). No other compute card is runnable.
