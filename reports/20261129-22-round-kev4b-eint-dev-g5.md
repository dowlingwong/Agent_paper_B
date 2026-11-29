# Compute round — `qwen3.5-4b-base` sealed; `kev-4b` relaunch and G.5 wave 2 running; E-INT development census recorded

**Tasks:** `compute/20261129-14` (relaunch `kev-4b`, seal `qwen3.5-4b-base`, E-INT development census),
`compute/20261128-24` / `compute/20261126-06` (G.5 main run), `compute/20261128-21` (pool cadence).
**Base:** `origin/main` `8757d8e11a74f8afdc06ce4f0b9bba84504a4377` (the card's freeze base; G.5 main run
base `2178bc6e`). **Deliverable branch:** `compute-eint-dev-census-20261129`; report branch
`coord-compute-report-20261129-22`.

**Result: no evidence STOP.** `qwen3.5-4b-base` is sealed `attempt-2` with `stop: null` (2.3726 GPU-h),
the E-INT development census is complete 12/12 on a fresh Ada run, `kev-4b` is relaunched as a new
attempt from `8757d8e1` and is running, and G.5 `mlab_imdb` `campaigns-wave2` is running on TASL-2.
The main freeze stays in force while the relaunched `kev-4b` runs. No additional scheduler submission was made
beyond the IDs already recorded in `round.json`.

## P.4 phase 1

| Arm | Attempt | State | Charge | Receipt |
|---|---|---|---|---|
| `kev-0.8b` | 5 | sealed, STOP-free | 1.0127 GPU-h | reported earlier |
| `qwen3.5-0.8b-base` | 2 | sealed, STOP-free | 0.7404 GPU-h | `c2d4f6e1…` |
| `qwen3.5-4b-base` | 2 | **sealed, `stop: null`, `identity_verified: true`, `sums: verified`** | **2.3726 GPU-h** | `afae9e92f371945986aa86e6ab15280ca1b0d3726d1856f3fad255fe0c928d0c` |
| `kev-4b` | 1 | sealed protocol STOP (reported `20261129-18`) | 2.4004 GPU-h | `5b934949…` |
| `kev-4b` | 2 (relaunch) | **running**, tmux `p4-p1-kev4b-20261129-d` | — | — |

`qwen3.5-4b-base` finished at `2026-11-29T09:18:00Z` (exit 0, wall 8,541.5 s), transferred
8,340,090,880 B through the Mac relay (verified `sha256sum -c`, `out.tar: OK`), and was sealed on
deepthought at `10:30:57Z`. The seal receipt binds `job_record.json`
`9ad55673604f1931e3fd0ff2e73c1a3026b572c0c83eaa191497ba857452ee48`, `direct_launch.json`
`64d728e658ee857cdd27c70c104a6bbfb67dfd66b393f0cc7c199207717b4f68` and the reviewed launcher stage
`e2caa077…`. Card 6 (`GPU-3b36edea…`) had 0 other processes at start and end. Total charged after
this seal: **21.8304 GPU-h** against the 40 GPU-h reporting figure (not reached).

**`kev-4b` relaunch.** Card `compute/20261129-14` named the freeze base `8757d8e1`. Stage `ada-6b`
was built for that base and the submit log records `main: 8757d8e1…`
(`submit-kev4b-20261129-d.json` sha256 `bc9ef55f…`); the first launch `p4-p1-kev4b-20261129-c`
died after 49 s with `FileNotFoundError: 'uv'` (infrastructure, no training, record kept), and the retry
`p4-p1-kev4b-20261129-d` started at `09:45:24Z` on Ada card 2. It is the only P.4 arm running, so
the freeze continues; `P.4 no arm running` is **not** claimed.

## E-INT development census (`compute/20261129-14` item 2)

**Branch:** `compute-eint-dev-census-20261129` @ `bf520e8326a5cd82f63830fb87e5b6bd5ecf2892`
(record `b959da35`, a force-add fix `076ff00f` for the `*.jsonl` ignore, review fixes `e90b268a`,
then the review minor `bf520e83`). **Review branch:** `compute-eint-dev-census-review-20261129`
@ `28f6f52ac722963e4e2a85d7c51df52c2c8b4bb8`: the first review **did not accept** `076ff00f`
(false per-seed systems claim and a missing `-a`/`-b` infrastructure-loss charge); `e90b268a`
applied the required record/accounting fixes; the re-review **ACCEPTED WITH MINORS** on `e90b268a`,
and its one named minor (the `-a` failure-dir cause wording) is applied at `bf520e83`. That minor is
wording only: no cell, charge or interaction value changed and no census cell was rerun.

**Result: 12/12 planned attempts complete, no OOM, no failure, no missing cell.** The twelve cells
(`baseline`, `A`, `B`, `A+B` at seeds 61005/61006/61007) ran in one lease session on card 7
(`GPU-3719bd35…`, driver 545.23.08) under the 18 GiB allocator cap. The quality interaction
`Y(A+B) − Y(A) − Y(B) + Y(baseline)` with `Y` = negative held-out cross-entropy is
**`+4.271666e-07` mean, sample SE `2.504748e-04`, n = 3** — indistinguishable from zero and
descriptive only. Largest peak reserved memory is `3,296,722,944` B (17.1% of the cap), so `B` and
`A+B` are feasible at every seed and `A` does not make `B` infeasible. The twelve `-c` cells held
the gpu7 lease 559 s (0.1553 GPU-h) and used 491.55 s wall; the all-attempt charge including the
`-a`/`-b` losses is 691 s lease (0.1919 GPU-h) and 623.554 s wall.

| Item | Value |
|---|---|
| Note | `paperc_eint_census_dev_20261129.md`, sha256 `c558dfd7d5f6017683c2cc10bd09aa01043f953b1f0786483d781a576d5ca34d` |
| Spec | `eint_ada_development_rebound_20261129.json`, sha256 `7f334422e1c2664caa602003116337c14059fd1b6d129ee03c2336b98f58f871` |
| Code | `18cd410597822759d8e029eb9eec6be353d35549` (clean) |
| Staging receipt | `8979a730636a5b638e24fa576eac9917c382b94b06a1f06da48112fd0197f6dc` (fresh `stage-20261129-c`, byte-identical to the published receipt) |
| Record checksums | top-level `SHA256SUMS`, 318 files, `shasum -a 256 -c` 318/318 OK from a clean `git archive` |

The earlier `development-20261129-a` directory and the refused `-b` launch are kept out of the cell
table as infrastructure losses and are now charged in the record: `-a` used gpu4 for 131 s, completed
the four seed-61005 cells (results reproduce `-c` exactly), then had eight exit-1 attempts at seeds
61006/61007 with no receipt; `-b` took gpu6 at 09:57:30Z and was refused on pid 3349036 (13,750 MiB).
All-attempt charge is 691 s lease (0.1919 GPU-h) and 623.554 s wall; the `-c` cells are 559 s / 491.554 s.
No sealed, test or evaluation value was read.

## Running elsewhere (do not duplicate)

| Item | Stable ID / evidence | State at 10:35Z | Next check |
|---|---|---|---|
| P.4 `kev-4b` attempt 2 | tmux `p4-p1-kev4b-20261129-d` on Ada; launcher pid 3297221; job dir `/data1/zli538/paperb_p4_20261127/jobs/trackp-p4-p1-20261122-a/kev-4b/20261129T094524Z-3297221-e59853`; card 2 `GPU-f439cca8…`; stage `ada-6b` | **running**, `direct_launch.json` status `running` | on end: transfer `out.tar` to deepthought, verify `SHA256SUMS`, seal as `attempt-2` from the `29258776` checkout; report `P.4 no arm running` only if no other arm runs |
| G.5 `mlab_imdb` `campaigns-wave2` | tmux `g5-w2-mlab-imdb-20261129` on TASL-2; pane 2231122; node log `mlab_imdb-20261129T100223Z-2231124.node.log`; launch base `2178bc6e`, server record `8069cc55…` | **running**, wave 2 covers instances 5–12, at instance 7 (third of eight) at 10:33Z; `wave_checks_wave2.json` not yet written | on `NODE_EXIT=0`: seal the wave-2 attempts, run `wave-checks --wave 2`; if `stops: []`, start the next node `mlab_ogbn_arxiv` from the same base |
| G.5 completed | `mlab_cifar10` wave 1 + 2, `wave_checks_wave1/2.json` `stops: []` | done | — |
| D.3a on Ada | — | waits for the rev-7 freeze + P9 | author / coordinator |
| HTCondor | queue/pool read at 10:38Z | ETP `deepthought`, `deepthought2` and `g4402.nemo.privat` are `Unclaimed`/`Idle` with `Start=false`; the TOpAS collector query returned nothing from this submit host; no startable GPU and nothing submitted | 3-hourly cadence (next ~13:20Z) |

## Blocked / waiting

| Item | Blocker / dependency | Owner |
|---|---|---|
| `kev-4b` end / freeze lift | the running attempt | compute |
| G.5 P11 TASL-2 (`compute/20261127-32`), houseprice (`compute/20261127-15`), addenda (`compute/20261128-20`) | G.5 main run holds the TASL pair and CPU set 0–7 | G.5 main end |
| D.3a (`compute/20261129-06`) | rev-7 freeze + P9; no production run ID yet | author / coordinator |
| E-INT record publication | fresh review verdict, then coordinator publishes | reviewer / coordinator |

## Tests, review and journal

- E-INT: all 12 attempt `SHA256SUMS` verified, and the committed branch verifies 318/318 from a fresh
  `git archive`; no repository code changed, so no `r1/tests` run applies. The independent review
  returned **NOT ACCEPTED** on `076ff00f` with two record-content majors; `e90b268a` fixed both and
  the re-review **ACCEPTED WITH MINORS** (`28f6f52a`). Its one named minor is applied at `bf520e83`.
  No cell was rerun and no data changed.
- G.5 and P.4: no code change this round; the running jobs are the reviewed launchers at their
  signed bases. The qwen4b seal used `p4_lib.py seal` from `29258776` and re-verified `SHA256SUMS`.
- `round.json` IDs were reused: no duplicate `kev-4b` or E-INT submission was made. The qwen4b
  transfer/seal watcher is not a scheduler submission.
- No sealed/test/evaluation value was read; no other user's process was touched; no `main` push; no
  deletion.

**Decided alone:** to seal `qwen3.5-4b-base` from the detached watcher as soon as its transfer
verified, and to record it as `attempt-2`; to treat the failed kev-4b launch `c` as infrastructure and
relaunch once on `ada-6b` rather than re-edit the request; to keep `-a`/`-b` out of the E-INT cell table; not
to submit anything to HTCondor without a startable slot.

## Exact next-round sequence

1. Read the `kev-4b` attempt-2 `direct_launch.json`; when it leaves `running`, transfer `out.tar` to
   deepthought, verify, and seal as `attempt-2`. Report its end and, only if no other arm runs,
   `P.4 no arm running` so the coordinator can lift the freeze.
2. Read G.5 `campaigns-wave2`; on `NODE_EXIT=0`, seal the wave-2 attempts, run
   `wave-checks --wave 2`, and if `stops: []` start `mlab_ogbn_arxiv` from the same base and server
   record. Report the new tmux ID.
3. Fetch `coord/coordinator`; read the E-INT review branch and include its verdict here or in the next
   report. Take the next ready card; D.3a and the TASL-2 P11/houseprice items stay blocked as above.
4. Read the pool at the 3-hour cadence; submit only when a slot is `Start=true`.
