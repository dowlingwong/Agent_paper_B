# Compute round — G.5 `mlab_imdb` node sealed; `mlab_ogbn_arxiv campaigns-wave1` running

**Tasks:** `compute/20261126-06` (G.5 main run on the TASL pair) with `compute/20261128-24`
(launch order and clean bases) and `compute/20261128-21` (HTCondor pool cadence).
**Base:** `origin/main` `93591d0c8311aeae9bc02fd80106920097850a7b`; the G.5 main-run base is
`2178bc6e1d6ae9e2c58fbe57ca42b955dc09dd8a` (the note's launch commit).
**Report branch:** `coord-compute-report-20261129-28`. **Deliverable branch:** none; the G.5 run
itself is the evidence.

**Result: PASS for `mlab_imdb` wave 2 and its node seal; `mlab_ogbn_arxiv campaigns-wave1` is
running. No evidence STOP.** `mlab_imdb` `audits-wave2` finished `exit 0`, `stop: null`,
`engine_rc 0`, 4.9971 GPU-h, and its wave-2 checks are `stops: []`, `warnings: []`. I sealed the
four attempts and the node. The first `mlab_ogbn_arxiv` launch was refused by the published-main
guard because the launch checkout's local `origin/main` was stale (`e624ef31` vs published
`93591d0c`); no job started. I fetched `origin` in the same clean checkout (HEAD unchanged at
`2178bc6e`), re-ran the strict checks, and launched under a new stable key/name `-b`. The campaign
is running on TASL-2 with the TASL-7 proposer. Nothing was submitted to HTCondor (no startable GPU).

## `mlab_imdb` `audits-wave2` — complete and clean

| Item | Value |
|---|---|
| tmux / pids | `g5-a2-mlab-imdb-20261129` on TASL-2; pane `2278142`; `g5_tasl.py` `2278154`; `audit_g5` `2278478` |
| Attempt | `/home/dowling/r1_tracks/t1_tasl/runs/c3_t1_labels_20261128/mlab_imdb/audits-wave2/chunk-0/attempt-1` |
| Start / end | `2026-11-29T11:31:26Z` / `2026-11-29T16:31:15Z`; `gpu_seconds 17989.5` (**4.9971 GPU-h**) |
| Result | `stop: null`, `stop_class: null`, `engine_rc 0`; 320 of 320 rows |
| `wave_checks_wave2.json` | `stops: []`, `warnings: []`, `utc 2026-11-29T16:31:15Z` |
| `out.tar` sha256 | `fb3bb43aa9addf11f51ecaef323aebd5b45cb5dff11f66418a51afe2779cd6ed` |
| `job_record.json` sha256 | `5827e90822256d28d4f39ca49a099c0c2604693ea1dbf078c04eadd7a32732c9` |
| Node log | `_logs/mlab_imdb-20261129T113124Z-2278142.node.log` |

The preceding wave-1 checks had passed at `2026-11-29T09:56:56Z` (`stops: []`, `warnings: []`).

### Seals (procedural; `g5_tasl.py seal-attempt` then `seal-node`)

| Object | Sealed path / receipt sha256 |
|---|---|
| `campaigns-wave1` attempt | `…/sealed_g5/c3_t1_labels_20261128/mlab_imdb/campaigns-wave1/attempt-1`; receipt `6298e7df1eee02eedce02ef8b612afd2486bfb4cae80ebd5f74010e906e20626` |
| `audits-wave1` chunk 0 | `…/audits-wave1/chunk-0/attempt-1`; receipt `39006bc62b2de7a7a723a8dc3e7722118530500a9f830bd948805d500320a19f` |
| `campaigns-wave2` attempt | already sealed by the prior round; included in the node seal |
| `audits-wave2` chunk 0 | `…/audits-wave2/chunk-0/attempt-1`; receipt `56eca0adad958ecc849e8746856d00c9f9cf6021659dadb681eb0807fd57f8f8` |
| `mlab_imdb` node | `…/mlab_imdb/_node`; receipt `ad1026a7f78a101182c8c109a8e262bed8ba10f53df8273caec949ba06ad53fb`; `ended: wave 2 checked` |

Node-seal file hashes: `wave1_plan.tar` `3ea14a1a…`, `wave1_plan_index.json` `05c192de…`,
`wave_checks_wave1.json` `3a14f10d…`, `wave2_plan.tar` `65b81efd…`, `wave2_plan_index.json`
`311d5bdb…`, `wave_checks_wave2.json` `6fc6877e…`.

### GPU-hours (worker card, `g5_tasl_job_record/1` records so far)

Eight completed job records sum to **18.679 GPU-h**: `mlab_cifar10` 4.4292, `mlab_imdb`
14.2497 (`campaigns-wave1` 1.0117, `audits-wave1` 6.7731, `campaigns-wave2` 1.4678,
`audits-wave2` 4.9971). The proposer's held span is counted by the note's GPU-hour rule; the table
cap is 425 and is not near.

## `mlab_ogbn_arxiv campaigns-wave1` — started after one infrastructure refusal

| Item | Value |
|---|---|
| Launch base / HEAD | `2178bc6e1d6ae9e2c58fbe57ca42b955dc09dd8a`; checkout tracked-clean, no untracked code |
| Note / spec | `docs/r1/authorizations/c3_t1_labels_20261128.md` sha256 `4000c1dbe0ff4930dde80ef1c5e822dc37be5b8dc9692a8784560b40203b4f59`; spec sha256 `7dcc581573f84044495006865ff3e6966dab3b0e49ad53afff873b7e41dfaa4e` |
| Server record | `…/proposer_g5/c3_t1_labels_20261128/server-1/server_record.json` sha256 `8069cc5588e9e02246f98d370eb34c4fd0923a9014adcad4f6841019f13e7721` |
| Preflight | `g5_tasl.py validate … --launch` → rc 0; `check-note … --note …` → `{ok: true, K: 10, mode: strict}` |
| First attempt | tmux `g5-w1-mlab-ogbn-arxiv-20261129`, `2026-11-29T16:32:36Z–16:32:37Z`, rc 2; node log `_logs/mlab_ogbn_arxiv-20261129T163236Z-2429562.node.log` records `STOP: fetch published main before launch; local origin/main differs`; **no run directory, no GPU use** |
| Repair | `git fetch origin` in the launch checkout: `origin/main` `e624ef31` → `93591d0c`, equal to `git ls-remote origin refs/heads/main`; HEAD still `2178bc6e` |
| Running job | tmux `g5-w1-mlab-ogbn-arxiv-20261129-b`; pane `2430675`; wrapper `2430677`; `g5_tasl.py` `2430689`; start `2026-11-29T16:33:44Z` |
| Attempt dir | `…/mlab_ogbn_arxiv/campaigns-wave1/attempt-1`; card 0 `GPU-4d623e76-7587-ee15-a633-46f60d220d94`; node log `_logs/mlab_ogbn_arxiv-20261129T163342Z-2430677.node.log` |
| Liveness check | TASL-7 proposer `llama-server` pid `3096456` at 98 % GPU; TASL-2 `out/campaign/instance_1_history` created; tmux alive |

**Why `campaigns-wave1`, not `audits-wave1`.** The signed note's `job_layout` fixes *per node in
sequence, wave 1 (instances 1–4) campaigns then audits, wave 2 (instances 5–12) campaigns then
audits*; `g5_job.check_order` also refuses an audit before its campaign wave. The prior round's
"next `audits-wave1`" line was wrong; this report records the correction. `campaigns-wave2` is
similarly gated on the wave-1 audits and their checks.

## Scheduler / journal

- HTCondor read at `15:55Z` from deepthought: 0 `dwong` jobs; **0 GPU slots** (every slot's
  `CUDADeviceName` undefined). No change since the `13:40Z` read; no request was edited and none
  was submitted. Next read is due no earlier than `18:55Z` under `compute/20261128-21`.
- Journal: `g5-w1-mlab-ogbn-arxiv-20261129` is `submitted` with the 16:32Z refusal recorded;
  `g5-w1-mlab-ogbn-arxiv-20261129-b` is `submitted` with pane/wrapper/python pids, the run
  directory, card, server record and base. No intent is pending.
- Queue: `origin/coord/coordinator` remains at `7b0d3e1f`; the latest compute card is
  `compute/20261129-17`, already delivered and merged. No new card this round.
- Ada: no tmux session and no `p4_*`/`d3_*`/`eint` process; cards 2/5/6/7 empty. TASL-7 holds only
  the G.5 proposer. No other remote work of ours is running.

## Blocked / waiting

| Item | Blocker / dependency | Owner |
|---|---|---|
| G.5 `mlab_ogbn_arxiv` wave-1 audits and later waves | `campaigns-wave1` running (`g5-w1-mlab-ogbn-arxiv-20261129-b`) | compute |
| G.5 addenda 1–4, TASL-7 audit chunks for later nodes, P11 TASL-2, houseprice CPU-set | main run holds TASL-2 CPUs 0–7 and the TASL-7 proposer card | G.5 main end |
| P.4 phase 2 / A5 SFT | own authorisation and stage approval; phase 1 is complete | author / coordinator |
| D.3a (`compute/20261129-06`) | rev-7 publication and author P9; production run ID unused | author / coordinator |
| E-INT next stage | author's design check | author |
| D.3 HTCondor preflight (`compute/20261128-03`) | no startable GPU slot | compute cadence |

## Exact next-round sequence

1. Poll `g5-w1-mlab-ogbn-arxiv-20261129-b` (pane `2430675`, `g5_tasl.py` `2430689`). On
   `NODE_EXIT=0`, read `…/mlab_ogbn_arxiv/campaigns-wave1/attempt-1/job_record.json`.
2. Then start `mlab_ogbn_arxiv audits-wave1` from the same `2178bc6e` checkout and server record
   (the job writes the wave plan and its chunk 0 on TASL-2; later chunks are claimed on TASL-2 and
   run on TASL-7 with `g5t7` under R1-G5-AUDIT-TWO-CARDS). The node's xc3-short PASS is on main.
3. After `audits-wave1`, run `wave-checks --node mlab_ogbn_arxiv --wave 1`; only `stops: []`
   starts `campaigns-wave2`, then `audits-wave2`, then `seal-node`.
4. HTCondor read ≥`18:55Z`; submit the D.3 single-card preflight only on a startable a100/l40s slot.
5. D.3a stays blocked on P9; E-INT waits on the author/coordinator; P.4 phase 2 needs its own
   authorisation.

**Tests and review.** No `r1/` code changed and no new launcher code was written; the signed note's
strict `check-note` and launch `validate` are the acceptance checks for the run, and the wave-2
checks are the run's own acceptance. The G.5 code/note reviews and signature stand from the earlier
published rounds. The seal is procedural per the note.

**Decided alone:** to seal the three then-unsealed `mlab_imdb` attempts and the node before starting
the next node (so the node is complete in the sealed tree); to repair the stale `origin/main` of the
unchanged `2178bc6e` launch checkout with `git fetch` and retry under a new stable key/name `-b`
(infrastructure refusal, no signed value changed, no attempt directory existed); and to start
`campaigns-wave1` rather than the prior report's `audits-wave1`, following the note's `job_layout`
and `g5_job.check_order`.

**Rows (g) acknowledged:** no request edited to get a slot; no sealed/test/evaluation value read;
no other user's process or file touched; no `main` push; no deletion.
