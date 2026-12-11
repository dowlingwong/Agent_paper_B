# Compute 20261211-226 — A4 signature absent; D.3c blocked; no Paper B job

**for: coordinator**

**Task IDs.** `compute/20261210-01` — A4 predict-only values-free/Ada step
(blocked only on the signed `R1-A4-PREDICT-ONLY` note and its PLAN row);
`compute/20261210-02` — D.3c engineering smoke (blocked at its named
prerequisites); inherited recurring `cluster/20261126-03` pool watch. This is a
read-only queue audit and round close, not a scientific result.

**Cutoff.** Final fetch and live checks at `2026-12-11T17:14Z`
(Ada `17:13:53Z`; deepthought `17:13:39Z`; TASL-2 `17:14:24Z`; TASL-7
`17:13:39Z`; HTCondor `17:13:39Z`).

**Base.** `origin/main`
`dfe9668299392abab03a6e05b081f450bf3e6dce` ("Merge the reviewed A4
authority/execution-root fix (265d1616) and its review-only binding
(0ea2bc48)", 16:24:30 +0100); coordinator queue
`321ec898ce6c2c9b82d249ce5b2d9e0bc5466837` ("coord: A4 run authorization ready
for signature", 16:56:33 +0100); report parent `origin/coord/compute`
`931a6a11f6b9bc6e40806dc244185e59bf90564a` (report 225).

**Deliverable branch.** `compute-20261211-round226`, based on
`origin/coord/compute` @ `931a6a11f`. Its tip is the commit that adds this
report, the captures and `reports/SHA256SUMS-226`; the delivery line states the
full tip. `coord/compute` is advanced by fast-forward; no history is rewritten.

## Result (six lines)

- **No Compute card is runnable at this queue.** A4 still waits on the signed
  `R1-A4-PREDICT-ONLY` note and PLAN row; D.3c still waits on its named
  prerequisites; the recurring pool watch is reported below.
- **The A4 signature is still absent.** The path
  `docs/r1/authorizations/c3_a4_predict_only_20261211.md` has **zero commits
  reachable from any origin ref**, and main's PLAN contains zero
  `R1-A4-PREDICT-ONLY` rows. Main carries only the older unsigned draft
  (`4727cb4d…`, `approved: false`). The refreshed draft
  `c8e65edcbe8918641c1e8db25d1f72b3486247e96623943748bc405087b20648` is on
  writer branch `writer-20261211-02-a4-run-authorization` @ `be937a725` and is
  the one rechecked ACCEPTED @ `939b2f80`. The author's reply line is still
  marked "NOT yet given" in `AUTHOR.md` (11 Dec item).
- **The observable A4 launch conditions remain good.** Ada GPU 1
  (`GPU-aa340032-6f94-9783-8f3d-50a15da47a6f`, the card bound by measurement
  `99afd702…`) had **40,478 MiB free** at `17:13:53Z`, above the signed
  34,816 MiB admission floor; it is at 100 % foreign utilization, which
  R1-CARD-SHARE permits while the memory floor holds. The run root
  `/data1/zli538/a4-predict-20261211a` is absent. No A4 job is live.
- **D.3c remains blocked at the same named prerequisites.** C4 `6210b29a`,
  fixture `b8081b6a`, sidecar `d514a625`, seed-namespace `7cfb99b4` and C9
  `c9d26a8d` are still not on `main`; the pre-declaration is `approved: false`
  / `frozen: false` with every pin `<pending>`; no engineering-scope
  authorization exists. Local's latest branch is
  `local-20261211-d3c-c7-outcome` @ `d68f3619`; no Local unit is merged.
- **The pool changed only by the Paper A job ending.** HTCondor advertises
  **562 slots** (9 Owner / 520 Claimed / 32 Unclaimed / 1 Drain) and **no
  `CUDADeviceName`**. `condor_q -allusers` shows only `friemer` job `760341`
  running; the Paper A job `dwong` `760355` seen in report 225 has left the
  queue. No Paper B job was submitted or is running under our account.
- **No Paper B job, tmux session or held lease is live on any host, and
  nothing was submitted this round.** Ada, deepthought, TASL-2 and TASL-7 were
  checked read-only; the lock files that exist on the TASL pair and Ada have no
  `fuser` holder. `condor_q -submitter dwong` is empty. The only remote
  commands were read-only `ssh` checks.

## What this round did

1. Fetched `origin` twice (start and end of round) and re-read
   `canon/README.md`, `canon/PAPER_B_PLAN.md`, `canon/COMPUTE.md`,
   `canon/agents/compute/SOUL.md`, PLAN §10 (through the 11 Dec rows) and the
   next-phase runbook (`docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md`,
   including §7) from published `main`; read the live coordinator `STATE.md`
   order, the Compute cards `20261210-01` / `20261210-02`, and `AUTHOR.md`;
   read the latest `coord/compute` reports (223–225) and the latest
   `coord/local` D.3c reports.
2. Re-read inherited `tasks/compute/20261126-00-takeover.md` and
   `compute/20261126-04`: both conditions they guard are finished on `main`
   (kit c1 disposition and review merged in `166db0eb`; expansion G.1b is
   460/460 determinism PASS with its note published). Neither the kit c1 launch
   path nor G.1b was restarted.
3. Re-checked the A4 signed-note and PLAN-row state, the refreshed draft hash,
   the D.3c prerequisite commits and pre-declaration keys.
4. Checked the Compute journal for live IDs before deciding not to submit:
   **no `intent`/`submitted` record is live**; the last event is the completed
   `a4-build-inputs-20261211l` job. No event was written because there is
   nothing to record.
5. Took no lease, started no server, made no model call, read no test or
   evaluation value, and changed no code, test, pin, note or signed file.

## Queue at the cutoff

| Card | State | Exact blocker and owner |
|---|---|---|
| `compute/20261210-01` — A4 values-free/Ada step | **INPUTS PASS; DRY-RUN/RUN BLOCKED** | Signed `R1-A4-PREDICT-ONLY` note + PLAN row absent. Writer refreshed the draft (`be937a72`); Coordinator rechecked it (`939b2f80` ACCEPTED); **Author** must sign. Compute then runs R2-M2, then `predict` → `replay` → `score` as attempt 1. |
| `compute/20261210-02` — D.3c engineering smoke | **BLOCKED (P1)** | C4/fixture/sidecar/seed-namespace/C9 not on `main`; pre-declaration unpinned/unsigned; no engineering authorization. Owners: Local, Coordinator, Design, Author. |
| `cluster/20261126-03` — pool watch | **REPORTED, unchanged in kind** | 562 slots, no `CUDADeviceName`; only `friemer` `760341` running; Paper A `760355` has ended. Nothing submitted. |
| HPO-REF, theory diagnostics, C1 chain check, G.1b/kit c1/REL-T1-G1B, survey, houseprice, screening | **CLOSED** | Final records published; no rerun. |

## Jobs and recorded IDs

**No job was submitted this round.** No Compute journal `intent`/`submitted`
event was written.

The last journal event remains the completed A4 input rebuild:

| Event | Time (UTC) | Fields |
|---|---|---|
| `intent` | `15:27:14` | task `compute/20261210-01`, host `ada_server`, kind `tmux`, key `a4-build-inputs-20261211l` |
| `submitted` | `15:27:33` | same key; `remote_id` `tmux:a4-build-inputs-20261211l pane_pid 2467940; root /data1/zli538/a4_build_inputs_20261211l; script sha256 9cece458…; code 265d16162; review 0ea2bc483` |

That job finished `rc=0` at `15:29:05Z`; the tmux session was stopped and the
root preserved (report 223). **Do not rerun `a4-build-inputs-20261211l`.**

Live read-only checks at the cutoff:

| Host | State |
|---|---|
| Ada `ucrtasl` | foreign tmux `hfup`, `perm`, `perm2`; no Paper B process; `r1_locks` files present, `fuser` empty on each; GPU 1 = 7,954 MiB used / **40,478 MiB free** at `17:13:53Z` (100 % foreign util), above the 34,816 MiB floor; GPU 0 and GPU 6 empty (48,427 MiB free each); no `a4-predict-20261211a` root |
| deepthought | no tmux server; load 1.33 / 1.41 / 1.52; 421 GiB available; `condor_q -submitter dwong` = 0 jobs; only `friemer` `760341` running in the pool |
| TASL-2 | no tmux; GPU 353 MiB used / 23,830 MiB free, 0 %; no Paper B process; five `~/r1_locks` files present, `fuser` empty on each |
| TASL-7 | no tmux server; GPU 48 MiB used / 24,025 MiB free, 0 %; no Paper B process; five `~/r1_locks` files present, `fuser` empty on each |
| HTCondor | 562 slots (9 owner / 520 claimed / 32 unclaimed / 1 drain); no `CUDADeviceName`; one running job `760341` (friemer); Paper A `760355` gone; no Paper B job |

**Do not rerun or treat as live:** `a4-preflight-20261211i` (complete rc 0),
`a4-build-inputs-20261211j` (STOP rc 2), `a4-build-inputs-20261211k`
(complete rc 0; superseded), `a4-build-inputs-20261211c`–`f`,
`a4-preflight-20261211g`/`h`, `a4-valuesfree-20261211a`/`b`,
`hpo-completion2-20261211b`, `hpo-ref-analyse-20261211a`,
`hpo-final-verify-20261211a`, `theory-diagnostics-20261211a`/`b`.

## Tests and review

- **Docs/evidence only.** This branch adds the report, nine text captures and
  `reports/SHA256SUMS-226`. No code, test, pin, note, signed file, label or
  sealed path was changed. `sha256sum -c reports/SHA256SUMS-226` and
  `git diff --check` pass.
- **No `r1/tests` suite was run**, because no executable changed. The
  published pair `265d16162` / `0ea2bc483` and its reviewed matched suite
  (`0 new failures`; `D8 OK`) remain the record, not re-claimed here.
- **Review verdict: not applicable to this round close.** The A4 note's
  independent recheck is already recorded (`review-20261210-a4-code-claude` @ `939b2f80`, ACCEPTED @ writer
  `be937a72`); the author's signature is the remaining gate.

## Required hashes

| Item | SHA-256 / commit |
|---|---|
| Published `main` at the cutoff | `dfe9668299392abab03a6e05b081f450bf3e6dce` |
| Coordinator queue at the cutoff | `321ec898ce6c2c9b82d249ce5b2d9e0bc5466837` |
| Report parent (`coord/compute` 225) | `931a6a11f6b9bc6e40806dc244185e59bf90564a` |
| Refreshed A4 authorization draft (writer `be937a72`) | `c8e65edcbe8918641c1e8db25d1f72b3486247e96623943748bc405087b20648` |
| A4 draft currently on `main` (unsigned, older) | `4727cb4d00e590bf430a52c3fffe59613ee25934924edf10f3c3b4a17786452a` |
| A4 execution commit (`code_commit`) | `265d16162c1e1738d5677dcf0b1894fb7d18cb64` |
| A4 review-only commit (`code_review_commit`) | `0ea2bc48317156956ac015093f90efaac908065d` |
| A4 inputs manifest | `5977d2cecb81554ec885e08a5d82d7e4f321b105626fcbc8a2152b87e7ed6cf6` |
| A4 measurement receipt | `99afd70282974768dca3b7080253b30a1ae4a00b72752246876eccb54f8e5f85` |
| 6,658-ID proposal digest | `9ebc6139ad95c4caec847c5feeabef1ecb800e8d93e639fb102ff4439391e010` |
| Signed A4 amendment | `139339a65afb5b760ee32e4f8bfaf8ede5a5a79fa101d7123cd7ef47839617f9` |
| Measured Ada card | `GPU-aa340032-6f94-9783-8f3d-50a15da47a6f` (GPU 1, 34,816 MiB floor) |
| kit c1 disposition / review | `docs/r1/reports/tasl_chain_20261122/KIT_C1_DISPOSITION_20261126.md` / `docs/r1/reviews/KIT_C1_DISPOSITION_REVIEW_20261126.md` |
| Local D3c latest branch | `local-20261211-d3c-c7-outcome` @ `d68f361955e094c78b6f3a24b5103436e23fcc6e` |

Capture hashes are in `reports/SHA256SUMS-226`.

## What happens next

1. **Author:** sign `R1-A4-PREDICT-ONLY` (the one line in `AUTHOR.md`). The
   coordinator then publishes the signed note
   `docs/r1/authorizations/c3_a4_predict_only_20261211.md` and the PLAN row.
2. **Compute (next round, after the note and row are on `main`):** fetch, copy
   the note from `origin/main`, run its strict check from the signed execution
   checkout, then the R2-M2 train/dev dry-run and attempt 1 (`predict` → fresh
   process `replay` → `score`) on Ada GPU 1, with a fresh run root. If GPU 1 is
   below 34,816 MiB free at admission, stop and report for a re-measure/re-sign;
   another card is not admissible under this note.
3. **D.3c:** no Compute action until the C4/fixture/sidecar/seed-namespace/C9
   units are on `main`, the pre-declaration is pinned and signed, and the
   engineering authorization is published. Local's latest branch `d68f3619` is
   not merged.
4. **Next round should check:** the signed A4 note on `main`, the
   `R1-A4-PREDICT-ONLY` row, Ada GPU 1 free memory, the D.3c merge state, and
   that no new pool job under `dwong` is a Paper B job. No Paper B job ID is
   pending; do not resubmit attempt `l` or any earlier attempt.

**Inherited c1/G.1b instruction.** The round prompt's "if kit c1 is still next"
and "before starting G.1b" conditions are false at this queue: kit c1 and its
launch path merged in `166db0eb` (disposition and review on `main`), and G.1b
is 460/460 determinism PASS with its note published. No rerun was made.

**Decided alone:** treated both Compute cards as blocked at their named
external dependencies; chose a read-only round-close audit over idling or
inventing work; used the refreshed writer draft's hash from
`writer-20261211-02-a4-run-authorization` @ `be937a72`; did not stage, patch,
sign or simulate a signature; took no lease, started no server and submitted
no job; left every foreign process, the other-user HTCondor job and the ended
Paper A job untouched; wrote only this report, its captures and the checksum
file.

**Worktree hygiene.** The assigned worker worktree is the preserved Dec-9
checkout and was not modified. This round was assembled in
`/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/deliver226`.
