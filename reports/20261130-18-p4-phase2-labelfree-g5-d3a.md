# Compute round 20261130-18 — P.4 phase-2 early label-free preflight **PASS** on Ada card 2; G.5 `mlgym_fmnist` audits-wave 2 and D.3a continuing

**Task:** `compute/20261130-16` (P.4 phase-2 early label-free Ada preflight, spec in the merged
`local/20261130-17` unit) — **finished, independent review ACCEPTED**.
**Standing this round:** G.5 main run `compute/20261128-24` / `compute-20261126-06`
(`mlgym_fmnist` audits-wave 2) and D.3a monitoring `compute/20261129-22`.
**Base:** `origin/main` `957f4fe73a71710386f59f3eb747e0ffaad870b1` at dispatch; `main` advanced to
`bcc787b3ef33115c20dcdb4aeedb5552a661471a` during the round (`local/20261130-20`, the P.4 phase-2
test skip; the two commits touch only `r1/tests/test_trackp_p4_phase2.py` and a review document, so
no protected authority path moved).
**Queue:** `origin/coord/coordinator` `ea9fab85a` (14:00) then `aab6c657a` (14:25); no new compute
card.
**Report branch:** `coord-compute-report-20261130-18`, based on `origin/coord/compute`
`079a688e5`.
**Result: no STOP.** The early phase-2 preflight passed 14/14 guard cases with a 70/70 seal on
leased Ada card 2. G.5 and D.3a continue without a stop.

## `compute/20261130-16` — P.4 phase-2 early label-free Ada preflight: **PASS**

**Deliverable:** `compute-20261130-16-p4-p2-labelfree` @
**`0a122eb9d2a0e5ecf45f3febba79d38e831b3a12`** (record, driver, captures).
**Independent review:** `compute-20261130-16-p4-p2-labelfree-review-r2` @
`1899852086dd352c0f52ff30c063334ef88c305d` (one commit on top of the reviewed tip, only
`REVIEW.md`), **`FINAL VERDICT: ACCEPTED @ 0a122eb9d2a0e5ecf45f3febba79d38e831b3a12`**.
The earlier review of the pre-fix record was `ACCEPTED WITH MINORS @ 7df0caf2` (review branch
`compute-20261130-16-p4-p2-labelfree-review` @ `c111356a`); its minors are applied in `0a122eb9`
and the re-check has no new blocking or minor finding.

| Field | Value |
|---|---|
| Host / account | Ada `ucrtasl`, uid 1008, `zli538`; 96 CPUs; load `13.10 14.14 13.34` at start |
| GPU / lease | card 2, `GPU-f439cca8-bd1d-d5c6-d15e-bbfbc02c8154`, RTX 6000 Ada; 5 MiB used, 0 compute processes at start and end; `flock /data1/zli538/r1_locks/gpu2.lock` (fd 3) |
| Run | `2026-11-30T13:24:27Z`–`13:25:38Z`, **72.7 s**, tmux `p4-p2-labelfree-20261130-d` (pane 309260) |
| CODE / published | `957f4fe73` / `bcc787b3e` (published ancestry verified on the call) |
| Runtime | `/data1/zli538/paperb_p4_20261127/venv/bin/python` 3.12.10, numpy 2.4.4, torch 2.6.0+cu124, transformers 5.19.0; freeze sha256 `50238e5a…`; harness `897d83c8…` clean |
| Cases | 14/14: 3 rc 0 (`published_origin`, `plan_append`, `synthetic_receipts`), 11 rc 2, each with the runbook's refusal reason |
| Labels | `opened_label_files: 0`; synthetic probe roots carry no partition body; the tree-entry fixture points at a synthetic blob and does not read the raw block |
| Seal | 70/70 `sha256sum -c`, exit 0 |

**Required hashes:** `captures/preflight_record.json` `0888e1de50bccd70c84f8d65fc1fd3c444c8eacf530da3c794bbc6b18710120a`;
`SHA256SUMS.txt` `3d004f2fb64015e3f01a71cca45db0934f72fdc743e216710f1c617457e4f2b5`; real-origin
receipt `0f7cb8713153f7248f527593edf4809af43af2111e2b66240341ba1e23d71010`; empty spec
`fc40aca7eeb65451ec9205bddd2159e321f9b47973a0ce127a71a53f36e364d3`; host receipt
`ac93b0cedfcbfcbe02e0e539951e344169917dcfcbf19be5879aab5c24a8e5e2`; launch script
`2c13e23f4e4cc3e06f962b855915db349ea37bc50f28ff30a6f4601bf8872ccd`; driver
`0b84bf9d98eb0e5606e1dc43e1534d464b62a6fa615ccf292947cc018efeff21`.

**Attempt history (engineering, not outcomes).** `a`: the driver resolved the venv `python`
symlink, so `numpy` was not importable; rc 1 before any case, empty cap preserved. `b`: 14/14 logic
PASS but rc 1 while sealing (walked the cloned repositories and hit an unreadable fixture file);
`preflight_record.json` PASS 68.6 s, no seal, cap preserved. `c`: PASS 66.6 s, sealed 70/70;
superseded because its tree-entry fixture flipped the committed raw block. `d`: this record,
clean rc 0, 72.7 s, sealed 70/70. Nothing was deleted; `a`, `b` and `c` remain on the host.

**What this does not do.** This is the early pass: it does not set
`phase2_second_guard_preflight_sha256`, does not prove the post-release bound-spec path, and does
not open T1. The final pass reruns the same entry point at the post-train/dev-release launch
commit with the bound data spec and receipt metadata, requires `t1_release_published` and
`t1_release_committed` true, and records the exact final-pass JSON SHA-256. The phase-2 signature
still waits for G.5, the release, the reviewed implementation and that final pass.

## Standing Paper B

| Item | State at `13:28Z` |
|---|---|
| D.3a `a02` | **34/49** chunks; `FIXR3__openml_ionosphere__r0` running; no STOP. Central 49/49 projection remains late evening; the terminal audit is launched only after chunk 49 and after re-checking 16 workers / ≥10 free CPUs |
| G.5 `mlgym_fmnist` `audits-wave2` | **294/880** rows at `13:30Z`: 284 `ok`, 10 `divergent` (the declared D4b label kind, no node stop); tmux `g5-a2-mlgym-fmnist-audits2-20261130` (pane 3112052); next on `NODE_EXIT=0`: `wave-checks --wave 2`, `seal-node`, then `mlgym_breakout_minatar`, `mlgym_houseprice`, `autoresearch_fixedtokens`, addenda 1–4 |
| deepthought | back after transient SSH stalls (13:05–13:15Z): load `0.32`, 456 GiB available at `13:27Z`; the D.3a audit window keeps its reservation |
| Paper C (b) | STOP at the worker-runtime preflight; the author's reissue approval is still open, so no compute launch |
| v2.2 SIF pull | open infrastructure item (`d3b-v22-image-pull-20261130-c` ended without a SIF); not on the D.3b blocked path (sidecar route is Ada direct) |

## Tests and checks

No repository code changed (the diff is the report record, driver and captures only), so no
`r1/tests` suite applies to the deliverable. Checks: the driver compiles; the 14-case matrix with
reason assertions; `sha256sum -c SHA256SUMS.txt` 70/70; independent re-derivation of all RECORD
hashes, the protected-file digests, the source-label tree entry and the synthetic probes; live-host
re-check of the `d` cap, card 2, the lease, the venv/freeze and the harness; and confirmation that
attempts `a`/`b`/`c` are preserved and no preflight tmux session is left.

## Decided alone

Used empty Ada card 2 with CPUs 0-7 (D.3a holds the 64–79 set); used fresh attempt directories
`b`, `c` and `d` after the three engineering iterations and preserved `a`, `b` and `c`; kept the
venv shim path rather than its resolved interpreter; sealed only capture files so the seal covers
the evidence artifacts, not the cloned repositories.

## What the next round checks

- **Running elsewhere:** G.5 `mlgym_fmnist audits-wave2` (TASL-2, tmux
  `g5-a2-mlgym-fmnist-audits2-20261130`); D.3a chunk 35 on Ada card 7 (tmux
  `d3a-prod-ada-20261129-a02`). Neither needs a new submission.
- **Next for this task:** the **final** phase-2 preflight only after the T1 train/dev release and
  the post-release launch commit; the early receipt stays held for the authorization.
- **Merge:** `compute-20261130-16-p4-p2-labelfree` @ `0a122eb9` with review r2 @ `18998520`.
- **D.3a:** watch chunks 35 → 49; at chunk 49, re-check the CPU reserve and co-tenancy, then launch
  the terminal audit under the signed note.
- **G.5:** on `NODE_EXIT=0` run the wave-2 checks and seal, then the remaining nodes and addenda.
- **Blocked / idle:** Paper C (b) waits on the author's reissue approval; P.4 phase-2 final pass
  waits on the release; Ada cards 2/5/6 and deepthought CPU are otherwise free; TASL-7 is the G.5
  proposer. The open v2.2 SIF pull is an infrastructure item with no card.
