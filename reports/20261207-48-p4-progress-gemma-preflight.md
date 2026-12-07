# Compute 20261207-48 — P.4 grid progress; seven retries sealed but still unratified; Gemma static preflight staged

**Task IDs.** `compute/20261207-04` (P.4 phase-2 grid hold and monitoring) and
`compute/20261207-03` (Gemma context pilot — static preflight only).
**Base SHA.** `origin/main` `19c40f6b4683b1025297370fbf7783cb3eb5621a`; queue
`origin/coord/coordinator` `3454fb747f8e6dea02893289fd7c65be973c4d7f`; report parent
`origin/coord/compute` `056abc3137ef6b3a7238ed960d8a738b20c159f8`.
**Delivery branch / tip.** `compute-20261207-03-gemma-static-preflight` @
`38c13b1d1e266f0d1113752a14e798b8da129e30` (pushed). Record
`docs/r1/reports/gemma_context_static_preflight_20261207/` (`RECORD.md`, 5-file
`MANIFEST.sha256` verified).

## Result (five lines)

- **P.4 grid continues, hold intact.** All eight Ada cards are running the grid; **18 cells are
  sealed** and **8 are running** (plus the seven preserved STOP-era `attempt-01` dirs). The
  driver parent `2772800` is still `T+` (`SIGSTOP`); no `select`/`calibrate` output exists.
- **All seven unratified `attempt-02` retries are now sealed** (7/7), on GPUs 0–6, each with its
  own lease receipt and zero foreign processes at start and end; **they remain unratified** and
  are still barred from `select`/`calibrate`. The author has not given the retry disposition.
- **No new failure or STOP.** `fit-failures.txt` still has only the seven pre-relaunch
  `23:42:26Z` lines and the `00:29:51Z` aggregate; no `GLOBAL_STOP`, no
  `LEARNING_GLOBAL_STOP`, no `attempt-03`.
- **Gemma static preflight PASS; launch still blocked.** `check-pair` returns 729 distinct seeds;
  both specs, both harness patches, the GGUF, the pinned `llama-server` and the harness base
  verify; two clean `cbf7a003` checkouts were patched and every resulting file hash equals the
  specs' `patched_files`. No GPU was reserved and no server or campaign was started — the grid
  owns all eight cards.
- **No value read.** Only counts, pids, process states, paths, timestamps, hashes and device
  metadata left the hosts.

## P.4 grid state (03:36:34Z)

| Item | Value |
|---|---|
| Host / run | Ada `ucrtasl` user `zli538`; `trackp-p4-p2-a5-20261206-a` |
| Start | `2026-12-07T02:21:10Z`; 394 pending at launch |
| tmux / key / pids | `p4p2-grid-retry-20261207`; pane `2772796`; driver `2772800` (`T+`), eight worker subshells `S+` |
| Sealed | 18 cells; 7 of them are the unratified `attempt-02` retries |
| Running | 8 cells, one per card, `attempt-01` |
| Preserved STOP-era | 7 `attempt-01` directories from the first grid (receipt, no `complete.json`) |
| `attempt-02` sealed | `full/pooled/kev-4b-{1e-05-s1,1e-05-s2,3e-05-s0,3e-05-s1,3e-05-s2,0.0001-s0,0.0001-s1}` |
| New failures / STOP | none; the 8 failure lines are unchanged |
| `select` / `calibrate` | none; `selection.json` absent |
| Held device-h so far | 7.808 completed + 3.129 running = **10.937**; the 7 retries account for 4.287 |
| Review | the hold correction (report 20261207-47) still has no independent review; the coordinator routes it |

The hold is reversible and only on the parent: `kill -CONT 2772800` resumes the same driver.
The top-level `run-p4p2-all.sh` `2772796` waits on it, so `run-learning.sh` cannot start either.

## Gemma static preflight (no GPU)

Record `docs/r1/reports/gemma_context_static_preflight_20261207/RECORD.md` (tip above).

| Check | Result |
|---|---|
| `check-pair` | rc 0, 729 distinct seeds, no collision with the earlier CIFAR-10 pilot |
| `SPEC_ORIGINAL.json` / `SPEC_CORRECTED.json` | `b354fd3419ea…` / `5c7b057960fe…` |
| validation / context patches | `a3bbecfe63f1…` / `86c9fb508295…` |
| Gemma GGUF / `llama-server` | `2959c1b0a4f7…` / `4abcf3205804…` (exact pinned paths on Ada) |
| harness base | `cbf7a0030d73…` both checkouts |
| patched-file comparison | 11/11 files equal the two specs' `patched_files`; both interfaces PASS |
| staging root | `/data1/zli538/paperb_gemma_context_20261207/{harness-original,harness-corrected,paper-specs}` |
| TMUX / journal | no Gemma tmux session; no `gemma-context-cifar10-20261207` key; new seed ranges absent from the journal |

Still required before the pilot: two free same-class Ada cards, a fresh paper checkout at the
published launch commit, fresh endpoint and isolated-worker smokes on fresh checkouts, fresh
per-shot journal intents, and independent review of the readout.

## Active-job reconciliation

| Host | State |
|---|---|
| Ada | only `p4p2-grid-retry-20261207` (pane `2772796`, driver `2772800`, 8 fits) |
| deepthought | no tmux; HTCondor `760193.0` and `760299.0` are Paper A route smokes, not ours |
| TASL-2 | idle; no tmux, no Paper B process |
| TASL-7 | idle; GPU blocked by the host-owner NVML kernel-module mismatch |
| HTCondor | no Paper B job |

No new intent or `submitted` event was recorded: the P.4 job is the existing, already-journalled
`p4p2-grid-retry-20261207`; the Gemma staging is not a submission.

## Tests and hashes

- Gemma record `MANIFEST.sha256`: 5/5 files OK.
- `check-pair`: rc 0.
- Patched-file comparison: 11/11 OK.
- P.4 hold: live `ps` shows parent `T+`; live `find` shows `attempt-02/complete.json` 7/7,
  `attempt-03` 0, `selection.json` absent.
- No code changed; no repo test suite was needed for the monitoring or the static staging.

## Review verdict

- P.4 hold correction: **no independent review yet** (report 20261207-47); this round adds
  monitoring only and changes nothing.
- Gemma static preflight: **engineering readiness, not an evidence result**; no review is
  requested for the staging artefact. The launch record and the paired readout will require
  independent review before publication.

## What happens next

1. **Author** ratifies or declines the seven `attempt-02` retries (AUTHOR.md still carries the
   coordinator's *proposed* reply, not an author decision).
2. If ratified: `kill -CONT 2772800`; the grid proceeds to `select`/`calibrate`/`learning`
   unchanged. If declined: keep the hold, preserve the seven `attempt-02` trees, and take the
   reviewed exclusion path before `select`/`calibrate`.
3. Compute monitors `run/fit-done.txt`, `run/fit-failures.txt`, `run/GLOBAL_STOP`, the hold, and
   reports at least daily and immediately when held device-h passes 255.
4. Only after the grid releases two cards may `compute/20261207-03` start its full fresh
   preflight and smokes.
5. Coordinator: review the P.4 hold record; no new Compute card exists after `20261207-04` at
   `3454fb74`.

## Queue recheck — idle, running elsewhere, blocked

- **Running:** P.4 grid above; look up key `p4p2-grid-retry-20261207`, pane `2772796`, driver
  `2772800`. Do not resubmit.
- **Idle:** deepthought, TASL-2; TASL-7 blocked by the host-owner NVML mismatch.
- **Blocked:** `compute/20261207-03` on two free Ada cards; `compute/20261207-04`'s
  `select`/`calibrate` on the author's retry disposition. No runnable deliverable this round;
  monitoring only.

## Decided alone

Staged two clean CPU-only Gemma harness checkouts and ran the static `check-pair` while the
cards are busy; kept the P.4 hold exactly as the coordinator left it; reused the recorded P.4
job identity; submitted nothing new and read no private value. No signed condition, cap, budget,
note, spec, launcher or cell changed.
