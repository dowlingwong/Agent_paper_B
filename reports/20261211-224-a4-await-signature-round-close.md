# Compute 20261211-224 — round close: A4 waits on the author's signature; D.3c still blocked; no job

**for: coordinator**

**Task ID.** `compute/20261210-01` — A4 predict-only values-free/Ada step (the
next run step waits on the signed note); `compute/20261210-02` — D.3c
engineering smoke (blocked at named prerequisites); inherited recurring
`cluster/20261126-03` pool watch. This is a round-close and queue audit, not a
scientific result and not an independent tier-E review.

**Cutoff.** Final fetch and live checks at `2026-12-11T16:07Z`
(Ada `16:06:37Z`; deepthought `16:06:28Z`; TASL-2 `16:07:15Z`; TASL-7
`16:06:33Z`; HTCondor `16:06:47Z`).

**Base.** `origin/main`
`dfe9668299392abab03a6e05b081f450bf3e6dce` ("Merge the reviewed A4
authority/execution-root fix (265d1616) and its review-only binding
(0ea2bc48)", 16:24:30 +0100); coordinator queue
`321ec898ce6c2c9b82d249ce5b2d9e0bc5466837` ("coord: A4 run authorization ready
for signature", 16:56:33 +0100); report parent `origin/coord/compute`
`d84960d3e64a3818b89e3efe9f26c0632f5b25e0` (report 223).

**Deliverable branch.** `compute-20261211-round224`, based on
`origin/coord/compute` @ `d84960d3e`. Its tip is the commit that adds this
report, the captures and `reports/SHA256SUMS-224`; the exact tip is stated in
the round delivery line. `coord/compute` is advanced by fast-forward; no
history is rewritten.

## Result (six lines)

- **No Compute card is runnable at this queue.** A4's next step is blocked only
  on the signed `R1-A4-PREDICT-ONLY` note and its PLAN row; D.3c is blocked on
  every named prerequisite; the recurring pool watch is unchanged.
- **A4 is signature-ready and nothing else.** The refreshed draft is
  `c8e65edcbe8918641c1e8db25d1f72b3486247e96623943748bc405087b20648`
  (`approved: false`, `signed_by: <pending>`); no
  `docs/r1/authorizations/c3_a4_predict_only_20261211.md` exists on any origin
  ref, and `R1-A4-PREDICT-ONLY` occurs zero times in `main`'s PLAN.
- **The launch conditions that are observable are still good.** Ada GPU 1
  (`GPU-aa340032-6f94-9783-8f3d-50a15da47a6f`, the card bound by measurement
  `99afd702…`) had **39,362 MiB free** at `16:06:37Z`, above the signed
  34,816 MiB admission floor; the run root
  `/data1/zli538/a4-predict-20261211a` is absent. The card is at 100 %
  foreign utilization, which R1-CARD-SHARE permits while the memory floor
  holds.
- **No Paper B job, tmux session or lease is live on any host, and nothing was
  submitted this round.** HTCondor has `condor_q -submitter dwong` = 0 and 590
  slots with `CUDADeviceName` undefined on every slot — no batch GPU.
- **D.3c remains blocked at the same named prerequisites.** C4 `6210b29a`,
  fixture `b8081b6a`, C8 sidecar `d514a625` and seed-namespace `7cfb99b4` are
  still not on `main`; C9 is not fetched/absent; the pre-declaration is
  `approved: false` / `frozen: false` with every pin `<pending>`; no
  engineering-scope authorization exists.
- **The inherited kit c1 / G.1b instructions are historical and closed.**
  The kit c1 disposition record and its independent review are on `main`
  (merged `166db0eb`), and the expansion G.1b note is published; no rerun was
  made.

## What this round did

1. Fetched `origin` and read `canon/README.md`, `canon/PAPER_B_PLAN.md`,
   `canon/COMPUTE.md`, `canon/agents/compute/SOUL.md`, PLAN §10 and the
   next-phase runbook from published `main`; read the live coordinator
   `STATE.md` order and the relevant Compute/Local/Writer cards; read the
   latest `coord/compute` reports (219–223) and the `AUTHOR.md` signature item.
2. Re-read the inherited takeover card and `compute/20261126-04`: both
   conditions it guards are finished, so neither the kit c1 launch path nor
   G.1b was restarted.
3. Audited the two Compute cards and the recurring pool watch (below), and
   checked the Compute journal for live IDs before deciding not to submit.
4. Took no lease, started no server, made no model call, read no test or
   evaluation value, and changed no code, test, pin, note or signed file.

## Queue at the cutoff

| Card | State | Exact blocker and owner |
|---|---|---|
| `compute/20261210-01` — A4 values-free/Ada step | **INPUTS PASS; DRY-RUN/RUN BLOCKED** | Signed `R1-A4-PREDICT-ONLY` note + PLAN row absent. Writer refreshed the draft; Coordinator rechecked it (`939b2f80` ACCEPTED @ writer `be937a72`); **Author** must sign. Compute then runs R2-M2, then `predict` → `replay` → `score` as attempt 1. |
| `compute/20261210-02` — D.3c engineering smoke | **BLOCKED (P1)** | C4/fixture/sidecar/seed-namespace not on `main`; C5/C6/C9 absent; pre-declaration unpinned/unsigned; no engineering authorization. Owners: Local, Coordinator, Design, Author. |
| `cluster/20261126-03` — pool watch | **REPORTED, unchanged** | 590 slots, no `CUDADeviceName` advertised, `condor_q -submitter dwong` = 0. Nothing submitted. |
| HPO-REF, theory diagnostics, C1 chain check, G.1b/kit c1/REL-T1-G1B, survey, houseprice, screening | **CLOSED** | Final records published; no rerun. |

## Jobs and recorded IDs

**No job was submitted this round.** No Compute journal `intent`/`submitted`
event was written because there is nothing to record. The only remote commands
were read-only `ssh` (`hostname`, `date`, `tmux ls`, `pgrep`, `nvidia-smi`,
`condor_q`, `condor_status`, `ls` of the absent run root).

The last journal events remain the completed A4 input rebuild:

| Event | Time (UTC) | Fields |
|---|---|---|
| `intent` | `15:27:14` | task `compute/20261210-01`, host `ada_server`, kind `tmux`, key `a4-build-inputs-20261211l` |
| `submitted` | `15:27:33` | same key; `remote_id` `tmux:a4-build-inputs-20261211l pane_pid 2467940; root /data1/zli538/a4_build_inputs_20261211l; script sha256 9cece458…; code 265d16162; review 0ea2bc483` |

That job finished `rc=0` at `15:29:05Z`; the tmux session was stopped and the
root preserved (report 223). **Do not rerun `a4-build-inputs-20261211l`.**
Live read-only checks at the cutoff:

| Host | State |
|---|---|
| Ada `ucrtasl` | foreign tmux `hfup`, `perm`, `perm2`; no Paper B process; GPU 1 = 9,070 MiB used / 39,362 MiB free (100 % foreign util), above the 34,816 MiB floor; GPU 6 empty; no `a4-predict-20261211a` root |
| deepthought | no tmux server; load 1.4–1.8; `condor_q -submitter dwong` = 0 |
| TASL-2 | no tmux; GPU 353 MiB used, 0 %; no Paper B process |
| TASL-7 | no tmux server; GPU 48 MiB used, 0 %; no Paper B process |
| HTCondor | 590 slots (9 owner / 547 claimed / 33 unclaimed); no `CUDADeviceName`; one other-user job running; no Paper B job |

**Do not rerun or treat as live:** `a4-preflight-20261211i` (complete rc 0),
`a4-build-inputs-20261211j` (STOP rc 2), `a4-build-inputs-20261211k`
(complete rc 0; superseded), `a4-build-inputs-20261211c`–`f`,
`a4-preflight-20261211g`/`h`, `a4-valuesfree-20261211a`/`b`,
`hpo-completion2-20261211b`, `hpo-ref-analyse-20261211a`,
`hpo-final-verify-20261211a`, `theory-diagnostics-20261211a`/`b`.

## Tests and review

- **Docs/evidence only.** This branch adds the report, five text captures and
  `reports/SHA256SUMS-224`. No code, test, pin, note, signed file, label or
  sealed path was changed. `sha256sum -c` passes on the checksum file.
- **No `r1/tests` suite was run**, because no executable changed. The
  published pair `265d16162` / `0ea2bc483` and its reviewed matched suite
  (`0 new failures`; `D8 OK`) remain the record, not re-claimed here.
- **Review verdict: not applicable to this round close.** The A4 note's
  independent recheck is already recorded (`review-20261210-a4-code-claude` @
  `939b2f80`, ACCEPTED @ writer `be937a72`); the author's signature is the
  remaining gate.

## Required hashes

| Item | SHA-256 / commit |
|---|---|
| Published `main` at the cutoff | `dfe9668299392abab03a6e05b081f450bf3e6dce` |
| Coordinator queue at the cutoff | `321ec898ce6c2c9b82d249ce5b2d9e0bc5466837` |
| Report parent (`coord/compute` 223) | `d84960d3e64a3818b89e3efe9f26c0632f5b25e0` |
| Refreshed A4 authorization draft | `c8e65edcbe8918641c1e8db25d1f72b3486247e96623943748bc405087b20648` |
| A4 execution commit (`code_commit`) | `265d16162c1e1738d5677dcf0b1894fb7d18cb64` |
| A4 review-only commit (`code_review_commit`) | `0ea2bc48317156956ac015093f90efaac908065d` |
| A4 inputs manifest | `5977d2cecb81554ec885e08a5d82d7e4f321b105626fcbc8a2152b87e7ed6cf6` |
| A4 measurement receipt | `99afd70282974768dca3b7080253b30a1ae4a00b72752246876eccb54f8e5f85` |
| 6,658-ID proposal digest | `9ebc6139ad95c4caec847c5feeabef1ecb800e8d93e639fb102ff4439391e010` |
| Signed A4 amendment | `139339a65afb5b760ee32e4f8bfaf8ede5a5a79fa101d7123cd7ef47839617f9` |
| Measured Ada card | `GPU-aa340032-6f94-9783-8f3d-50a15da47a6f` (GPU 1, 34,816 MiB floor) |
| kit c1 disposition / review | `docs/r1/reports/tasl_chain_20261122/KIT_C1_DISPOSITION_20261126.md` / `docs/r1/reviews/KIT_C1_DISPOSITION_REVIEW_20261126.md` |

Capture hashes are in `reports/SHA256SUMS-224`.

## What happens next

1. **Author:** sign `R1-A4-PREDICT-ONLY` (the one line in `AUTHOR.md`). The
   coordinator then publishes the signed note
   `docs/r1/authorizations/c3_a4_predict_only_20261211.md` and the PLAN row.
2. **Compute (next round, after the note and row are on `main`):** fetch, copy
   the note from `origin/main`, run its strict check from the signed execution
   checkout, then R2-M2 train/dev dry-run and attempt 1
   (`predict` → fresh-process `replay` → `score`) on Ada GPU 1, with a fresh
   run root. If GPU 1 is below 34,816 MiB free at admission, stop and report
   for a re-measure/re-sign; another card is not admissible under this note.
3. **D.3c:** no Compute action until C4/fixture/sidecar/seed-namespace are on
   `main`, C5/C6/C9 exist, the pre-declaration is pinned and signed, and the
   engineering authorization is published.
4. **Next round should check:** the signed A4 note on `main`, the
   `R1-A4-PREDICT-ONLY` row, Ada GPU 1 free memory, and the D.3c merge state.
   No job ID is pending; do not resubmit attempt `l` or any earlier attempt.

**Inherited c1/G.1b instruction.** The round prompt's "if kit c1 is still next"
and "before starting G.1b" conditions are false at this queue: kit c1 and its
launch path merged in `166db0eb` (disposition and review on `main`), and G.1b
is 460/460 determinism PASS with its note published. No rerun was made.

**Decided alone:** treated both Compute cards as blocked at their named
external dependencies; chose a read-only round-close audit over idling or
inventing work; used the refreshed writer draft's hash from
`writer-20261211-02-a4-run-authorization` @ `be937a72`; did not stage, patch,
sign or simulate a signature; took no lease, started no server and submitted
no job; left every foreign process and the other-user HTCondor job untouched;
wrote only this report, its captures and the checksum file.

**Worktree hygiene.** The assigned worker worktree is the preserved Dec-9
checkout and was not modified. This round was assembled in
`/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/deliver224`.
