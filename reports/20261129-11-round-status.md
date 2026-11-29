# Compute round — P.4 `kev-0.8b` sealed as `attempt-5`; the other three arms launched on Ada; D.3 has no startable GPU slot

**Base:** `origin/main` `9e21df2d080d03c3057928e7b3f4c73c4de52c4f`; `origin/coord/compute` at this report's
parent `75e32eaea2ab52a9e4c5e7fbd3f0dd75f087f8f9`. This report is the tip of `coord/compute`.

**Result: no evidence STOP.** Ada was reachable again at 04:41Z; the detached transfer had already
completed at 04:40:51Z and `sha256sum -c SHA256SUMS` passed. I sealed `kev-0.8b` as `attempt-5`
(`stop: null`, `identity_verified: true`, 1.0127 GPU-h charged) and launched the three remaining
P.4 phase-1 arms (`kev-4b`, `qwen3.5-0.8b-base`, `qwen3.5-4b-base`) from stage `ada-4` on three empty
Ada cards under their per-card leases. All three are running and staging their inputs; no STOP is
recorded. The D.3 HTCondor cadence read found every GPU slot `Start = false` and submitted nothing.
G.5 `mlab_imdb` `audits-wave1` is still running (12 of 44 units at 04:52Z). The V100S probe `760161`
had already been aborted (records kept; no route) and was not resubmitted.

## Tasks and branches

| Task | Result | Branch / tip | Review |
|---|---|---|---|
| `compute/20261129-08` / `compute/20261128-25` — P.4 phase 1 | `kev-0.8b` **sealed `attempt-5`**; `kev-4b`, `qwen3.5-0.8b-base`, `qwen3.5-4b-base` **launched** on Ada cards 2, 5, 6 | run `trackp-p4-p1-20261122-a`; stage `/work/dwong/p4_relaunch_20261129/stage/ada-4` and `/data1/zli538/paperb_p4_20261129/stage/ada-4`; report branch `coord/compute` @ this tip | no code unit in this round; the signed spec and note were reviewed in prior rounds; a run has no separate review |
| `compute/20261128-03` — D.3 HTCondor cadence | **no startable slot**; no job submitted, no request edited | read on `deepthought` at 04:47:36Z | — |
| `compute/20261129-07` — V100S matchmaking probe | job `760161.0` was **aborted** by `condor_rm` at 03:33:02Z (records kept); no V100S output, no route | `/work/dwong/v100s_probe_20261129/v100s.log` | — |
| `compute/20261126-03` — rows (g) | **acknowledged** in this report; no separate deliverable | — | — |
| `compute/20261128-24` / `compute/20261126-06` — G.5 | `mlab_imdb` `audits-wave1` running, 12/44 units, no wave checks yet | tmux `g5-a1-mlab-imdb-20261129` on TASL-2 | run gate at each job start |

## P.4 phase 1 — `attempt-5` sealed, three arms launched

**Seal.** `p4_lib.py seal /work/dwong/p4_kev08b_20261129 <spec> --arm kev-0.8b` in the published
`29258776` checkout at 04:43:08Z:

| Item | Value |
|---|---|
| Sealed path | `/ceph/srv/dwong/paperb/trackp_p4/trackp-p4-p1-20261122-a/kev-0.8b/attempt-5` |
| `SEAL_RECEIPT.json` | sha256 `c9175e28ed2331c802ea7539d9bfe8dfaf7ff8cd513895fff36777a399db3a79`; `stop: null`; `identity_verified: true`; `sums: verified`; `charged_gpu_hours: 1.0127`; `launch: direct`; `host_class: ada_rtx6000`; card `GPU-f439cca8-bd1d-d5c6-d15e-bbfbc02c8154`; `other_processes_start/end` count 0 / 0 |
| `out.tar` | 2,922,752,000 bytes, sha256 `233adc475f18cec12ba1b05fd8cf46ec9d615119e2023543f33b3867e782062b` |
| `job_record.json` | sha256 `d615c702d26aa81c7309b99aca21303acaa5a9cea7eb7c852ca4fddf9e721df9`; `gpu_hours 1.0049`; selected lr `1e-05` |
| `direct_launch.json` | sha256 `bc3c3144376b133c91cbdbf351b08cff1821f618f265f8bd29d06ffc59036e6a`; `status: finished`; exit 0; wall clock 3,645.752 s |
| `p4_run.log` | sha256 `20dd9ab1ee131f3286212f88165d259a12302028b0c7420814cc9e0ee5b14eb1` |
| Stage manifest | sha256 `e2caa07731c81af94f6d6a9e2b2fe23198811f3b212d919c18a15bf69c2ce766` |

The receipt is the fifth sealed attempt of the arm (four earlier attempts, 0.1568 GPU-h, all
infrastructure/protocol STOPs with `sums: verified`). Charged usage after the seal is **4.2695 GPU-h**
(including the 3.1 probe GPU-h) against the 40 GPU-h reporting threshold; `report_to_author: false`.

**Submission.** The switch checks passed against the published note and spec, then wrote one ledger
entry and one once-only marker per arm with `--first-record`:

| Arm | Ledger intended | `P4_SUBMIT_STARTED_*.json` sha256 |
|---|---|---|
| `kev-4b` | 2026-11-29T04:44:46Z | `1119f0986f138a8be725e2c86603567119bb78001e7a24d8bbe050462cb99d86` |
| `qwen3.5-0.8b-base` | 2026-11-29T04:45:02Z | `465089f7bcab107b1fb809648b39bd09b94099e3f0960d7476ecab6dd6910d4c` |
| `qwen3.5-4b-base` | 2026-11-29T04:45:13Z | `ab9a8781712674813ee3bcd506bb77d14e7f467c788ca8d711f489a323f8a7cd` |

- Note `06df87721bc1470d50240fdd25f87ee443079368869805465dcef29c885e34d9`; spec
  `459f799b3d1265f1c5867d58e5eb12999f9e728ed9f25d0a17ea2985fff8d8fa`; paper commit
  `67292ac46a7d21a0bcd5a9434b344c5d27ea2531`; launch head `29258776d228d044a6069b2caa30ebd7bd2c7b57`;
  local `origin/main` at submission `9e21df2d`.
- First record bound: sha256 `d615c702…` (the `attempt-5` `job_record.json`).
- Stage `ada-4` copied to Ada with the three markers; `STAGE_MANIFEST.json` and `p4_spec.json` on Ada
  verify at `e2caa077…` and `459f799b…`.
- Projection: +7.29 / +3.01 / +7.25 GPU-h; the sealed scheme projects 29.855 slot-hours against the
  64-hour threshold.

**Launches.** One arm per empty card, per-card lock held for the whole launch:

| Arm | Start (UTC) | tmux / pid | Card | Job directory |
|---|---|---|---|---|
| `kev-4b` | 04:46:26 | `p4-p1-kev4b-20261129-a` / 1583731 | 2 `GPU-f439cca8…`, 48,427 MiB free | `…/trackp-p4-p1-20261122-a/kev-4b/20261129T044626Z-1583731-a8c8cb` |
| `qwen3.5-0.8b-base` | 04:47:01 | `p4-p1-qwen08b-20261129-a` / 1585270 | 5 `GPU-5357dc5f…`, 48,427 MiB free | `…/qwen3.5-0.8b-base/20261129T044701Z-1585270-811dfc` |
| `qwen3.5-4b-base` | 04:47:04 | `p4-p1-qwen4b-20261129-a` / 1585353 | 6 `GPU-3b36edea…`, 48,427 MiB free | `…/qwen3.5-4b-base/20261129T044704Z-1585353-cec6f2` |

All three `direct_launch.json` records read `status: running`, `other_processes_start` count 0 (empty
card), leases `gpu2.lock`, `gpu5.lock`, `gpu6.lock`, and launch markers are present. At 04:52Z the three
`p4_lib.py job` processes are alive: `kev-4b` had staged 3.1 GB and the two Qwen arms about 0.5 GB each
(`qwen3.5-0.8b-base` had begun loading, 445 MiB on card 5). The four launcher logs hold only the
`P4 venv job start` line, as expected during the clone/staging phase; no STOP line exists.

## D.3 HTCondor cadence — no startable slot

Read on `deepthought` at 04:47:36Z: ETP TITAN X (2 slots), deepthought2 L40S (1), NEMO2 L40S (`g3611`, 1),
NEMO2 H200 (`g4401`, 1; `g4402`, 1 + 4 claimed/busy) are advertised, every idle GPU slot has
`Start = false`; no TOpAS A100 is advertised in this schedd. The only queued job is another user's
`760040.0` (Running). No job was submitted and no request was edited.

The V100S probe `760161.0` is not running: `v100s.log` records submission at 03:31:52Z and
`Job was aborted` via `condor_rm` at 03:33:02Z. There is no probe output and no V100S match; the
TOpAS schedd remains unavailable to this account (the earlier `authentication denied` refusal). It was
not resubmitted.

## G.5 `mlab_imdb` — `audits-wave1` still running

- tmux `g5-a1-mlab-imdb-20261129`: wrapper 2016166, `g5_tasl.py` 2016178, `audit_g5` 2016502; TASL-2
  CPUs 0–7 and the TASL-2 card lease are held by the job.
- At 04:52Z the chunk had **12 of 44 units** with a `run.log` (113 seed runs); `chunk.json` has
  `stop: null` and 44 declared units; `wave_checks_wave1.json` is not written yet.
- `campaigns-wave2` is not started: it needs `wave_checks_wave1.json` from the last unit, by design.

## Idle, running elsewhere, blocked

| Item | State | Next / dependency |
|---|---|---|
| P.4 `kev-4b`, `qwen3.5-0.8b-base`, `qwen3.5-4b-base` | **running** on Ada cards 2, 5, 6 | next round: read each job dir and `p4_run.log`; seal each finished attempt on deepthought; no resubmission of a running arm |
| P.4 sealed first arm | **done** (`attempt-5`, STOP-free) | A5 SFT follows the note's sequence after the four arms |
| P.4 `kev-0.8b` earlier attempts | sealed, 0.1568 GPU-h | — |
| G.5 `mlab_imdb` `audits-wave1` | running | `wave_checks_wave1.json`, then `campaigns-wave2` |
| D.3a rev 7 | with the author for signature/freeze | then step (8), P9; no compute action |
| D.3 HTCondor preflight | no startable slot | next cadence read; no request edit |
| houseprice CPU-set rerun (`compute/20261127-33`) | blocked | G.5 holds TASL-2 CPUs 0–7 |
| G.5 P11 TASL-2 items (`compute/20261127-32`) | blocked | same CPU lease |
| E-INT staging (`compute/20261129-04`) | blocked | local's smoke spec; unreadable `autoresearch_fixedtokens` copy |
| Ada card 7; TASL-2 CPUs 16–31; deepthought | idle | no ready Paper B card fits; card 7 is reserved for D.3a after P.4 |
| screening / D.3 smoke / G.1b | done or waiting on author | — |

## Journal, decisions and rows (g)

- Compute journal: three `intent` records (`p4-p1-kev4b-20261129-a`, `p4-p1-qwen08b-20261129-a`,
  `p4-p1-qwen4b-20261129-a`) then three `submitted` records with the tmux names, pids and job
  directories above. No duplicate of the running P.4 jobs was submitted.
- **Decided alone:** to treat the completed `p4xfer` stream as the transfer (verified by
  `sha256sum -c`) rather than recopy; to seal `kev-0.8b` from the published `29258776` checkout before
  touching the other arms; to build the new submissions from the already-rendered `ada-4` stage; to
  place the three arms on cards 2, 5, 6 and keep card 7 free for D.3a.
- **Rows (g):** no wall-clock limit decided anything; no request was edited for a slot; no sealed,
  test or evaluation value was read; no other user's process was touched; no `main` push; nothing
  deleted. Card process counts at start/end are in the launcher records (all zero at start, to be
  completed at end).
- **Next round:** check the three P.4 job directories and logs first; if an arm has finished, transfer
  its outputs to deepthought and seal it as the next attempt, verifying `stop: null` and
  `identity_verified: true`; then continue G.5 `audits-wave1` to `wave_checks_wave1.json` before
  `campaigns-wave2`. Do not resubmit a running arm, and do not edit a request for a slot.
