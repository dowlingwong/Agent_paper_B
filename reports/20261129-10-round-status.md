# Compute round — P.4 `kev-0.8b` finished, seal paused by Ada network loss; D.3a Ada records accepted and merged; G.5 audits running

**Base:** `origin/main` `5fecf08a30a3b8b7cd05471192e479f379673db5` (the merge of the D.3a Ada
production record and its review); `origin/coord/compute` at this report's parent
`cbc19dcf8138902f8f86ba6b97a8ccb39196ad4e`. This report is the tip of `coord/compute`.

**Result: no evidence STOP.** The first P.4 phase-1 arm, `kev-0.8b`, finished cleanly (exit 0,
1.0049 GPU-h) at 03:23:57Z and its output `out.tar` is intact on Ada. The seal and the other
three arms are **blocked** because Ada (`ucrtasl`, `100.79.185.61`) stopped answering at about
04:04Z: the Mac's Tailscale loses the peer (`no matching peer`), and TASL-2's status still lists
it as `active` but `nc`/`ping` to 100.79.185.61 fail from TASL-2 too. A resumable transfer is
detached in tmux `p4xfer` at 1,591,854,592 of 2,922,752,000 bytes; it resumes by itself when
Ada returns. The D.3a Ada production records are **ACCEPTED WITH MINORS** at `fd42e42c` and merged
into `main` `5fecf08a`. G.5 `mlab_imdb` `audits-wave1` is running (7 of 44 units at 04:09Z). The
HTCondor cadence read finds no startable GPU slot.

## Tasks and branches

| Task | Result | Branch / tip | Review |
|---|---|---|---|
| `compute/20261128-25` / `compute/20261129-08` — P.4 phase 1 | `kev-0.8b` complete, seal pending on Ada transfer; other three arms not submitted | job dir `/data1/zli538/paperb_p4_20261127/jobs/trackp-p4-p1-20261122-a/kev-0.8b/20261129T022312Z-699270-a13cfd`; stage `ada-4` built on deepthought; transfer tmux `p4xfer` | launch checks passed; no separate review for a run |
| `compute/20261129-06` item 3 — D.3a Ada production records | **ACCEPTED WITH MINORS**; merged `5fecf08a` | record `compute-d3a-ada-prod-20261129` @ **`fd42e42c`**; review `compute-d3a-ada-prod-review-20261129` @ **`03c6502a`** | review sha256 `f91ba0a93b08dca23d5feebec39be08e0cdd926015f68047fed3e75feea1682b`; residuals M4/M5, non-blocking |
| `compute/20261129-06` item 2 — D.3a Ada P7 | PASS, already accepted | `compute-d3a-ada-20261129` @ `d17cb4e3`; review `ac331943` | ACCEPTED WITH MINORS |
| `compute/20261128-24` / `compute/20261126-06` — G.5 | running | tmux `g5-a1-mlab-imdb-20261129` on TASL-2; `audits-wave1` chunk 0 | run gate at each job start |
| `compute/20261128-03` — D.3 HTCondor cadence | no startable slot; no submission | deepthought read at 04:09Z | — |

## P.4 phase 1 — `kev-0.8b` complete; seal paused

| Item | Value |
|---|---|
| Launcher / card | `p4_direct.py` pid `699270`; Ada card 2 `GPU-f439cca8-bd1d-d5c6-d15e-bbfbc02c8154` |
| Start / end | `2026-11-29T02:23:12Z` / `2026-11-29T03:23:57Z`; wall clock 3645.752 s |
| Outcome | `direct_launch.json` status `finished`, exit 0; `job_record.json` `stop: null`, `gpu_hours 1.0049`, selected lr `1e-05` |
| `out.tar` | 2,922,752,000 bytes; sha256 `233adc475f18cec12ba1b05fd8cf46ec9d615119e2023543f33b3867e782062b` |
| `job_record.json` | sha256 `d615c702d26aa81c7309b99aca21303acaa5a9cea7eb7c852ca4fddf9e721df9` |
| Spec / note | spec sha256 `459f799b3d1265f1c5867d58e5eb12999f9e728ed9f25d0a17ea2985fff8d8fa`; note sha256 `06df87721bc1470d50240fdd25f87ee443079368869805465dcef29c885e34d9` |
| Stage `ada-4` | built on deepthought from `29258776` against the `ada-3` table/partition; `STAGE_MANIFEST.json` sha256 `e2caa07731c81af94f6d6a9e2b2fe23198811f3b212d919c18a15bf69c2ce766` (same canonical stage as `ada-3`); `p4_switch.py check` PASS |
| Sealed attempts 1–4 | `0.0104` (infrastructure), `0.0605` (protocol), `0.0696` (protocol), `0.0163` (infrastructure) GPU-h = `0.1568`; all with `sums: verified` |

**Block.** Ada stopped answering at about 04:04Z. On the Mac `tailscale ping 100.79.185.61`
returns `no matching peer`, and `nc -z 100.79.185.61 22` fails; TASL-2 also cannot reach it
(`nc` rc 1, 100 % ping loss), although its Tailscale status still shows the stale `active` entry.
The job directory, `out.tar` and `SHA256SUMS` remain on Ada and are untouched. The other three
arms were **not** submitted: the note requires the first arm's sealed STOP-free record first
(`p4_switch.py submit --first-record`). Stage `ada-4` is ready on deepthought but not yet copied
to Ada.

**Detached transfer.** tmux session `p4xfer` (started 04:06:09Z) runs
`/Users/wongdowling/Documents/agent_paper_B-workers/compute/.p4_transfer.sh`, which resumes from
the destination size, retries the Ada connection every ~160 s, then copies the four small files,
runs `sha256sum -c SHA256SUMS` and writes `.p4_transfer.log.done`. Current state in
`.p4_transfer.status`; destination `/work/dwong/p4_kev08b_20261129/out.tar` at
1,591,854,592 / 2,922,752,000 bytes. **Next:** when Ada returns, let `p4xfer` finish, run
`p4_lib.py seal /work/dwong/p4_kev08b_20261129 <spec> --arm kev-0.8b` in the `29258776`
checkout to create `attempt-5`, verify `stop: null` and `identity_verified: true`, copy `ada-4`
to Ada, then `p4_switch.py submit --arm <each> --first-record <attempt-5>/job_record.json` and
launch one arm per free Ada card (2, 4, 5, 6, 7 were eligible at the last read).

## D.3a Ada production records — review closed, merged

The first-pass review (`e14a5e5b`, **NOT ACCEPTED**) was completed by a fresh reviewer as
**ACCEPTED WITH MINORS** at `fd42e42c`. It re-verified both `SHA256SUMS` seals (82 root / 22
capture lines, exit 0), the four force-added driver logs, the removal of the four stale rev6
captures, the manifest `3278871ba30666eea4b5bb2de068f19df4f1bc1c86b349dcd6be29e7335cc051`, the
matrix `17a3fabe688fe932fd426e385afd2f24042be39ab5e01320a565508e0db9a9dc`, the exemplar
`e6831bbdc249ec62ae3c11e7642664e3c71359ca35f860f079dca9c4e916e103` and the endpoint guard
`a1ef4184ad680bf37d5d2b1632b18b50e7706811da18266930b933423129ed92`. The record is still
`ENGINEERING_ONLY`, `production_run_id: null`, with no chunk, campaign or label read. The two
non-blocking residuals are M4 (header-only `active_jobs_recheck.txt`) and M5 (driver header
comment). Local's revision-7 draft and the P9 binding are the next consumers.

## G.5 `mlab_imdb` — `audits-wave1` running

- `campaigns-wave1` finished cleanly at `02:54:56Z` (`stop: null`, `engine_rc 0`, `out.tar`
  `25a73c7fa9dac9e9676d6100d82db0d53f1be932ee40f3bbfe3fd549d20bd09d`, 1.0117 GPU-h).
- `audits-wave1` chunk 0 is running in tmux `g5-a1-mlab-imdb-20261129`: wrapper `2016166`,
  `g5_tasl.py` `2016178`, `audit_g5` `2016502`; TASL-2 CPUs 0–7 and the TASL-2 card lease are
  held. At 04:09Z the plan's 44 units had 7 units / 61 rows complete, `outcome` and `stop` not
  reported as failing; no STOP record. The run computes `wave_checks_wave1.json` itself when the
  last unit completes (`g5_job.run_job`).
- The next wave (`campaigns-wave2`) needs that completion; it was not started early.

## D.3 HTCondor cadence — no startable slot

Read on `deepthought` at 04:09Z: `deepthought` TITAN X 2 GPUs `Start=false`; `deepthought2` L40S
`Start=false`; `g4401` H200 `Unclaimed Start=false`; `g4402` H200 `Unclaimed Start=false`, two
`Drained`, one `Claimed Start=false`; no TOpAS A100 in this schedd; `condor_q` empty. No request
was edited and no job was submitted.

## Idle, running elsewhere and blocked

| Item | State | Next / dependency |
|---|---|---|
| P.4 seal + other three arms | **blocked** | Ada network; resume tmux `p4xfer`, then seal `attempt-5` |
| D.3a Ada records | **done**, merged `5fecf08a` | Local rev 7 draft; author signature/freeze |
| G.5 `mlab_imdb` `audits-wave1` | running | tmux `g5-a1-mlab-imdb-20261129`; then `campaigns-wave2` |
| G.5 addenda / TASL-7 audit chunks / P11 TASL-2 | blocked | G.5 holds TASL-2 CPUs 0–7 and TASL-7's card |
| houseprice CPU-set rerun (`compute/20261127-33`) | blocked | G.5 holds TASL-2 CPUs 0–7 |
| E-INT staging (`compute/20261129-04`) | blocked | unreadable `autoresearch_fixedtokens` copy; Ada also down |
| D.3 HTCondor preflight (`compute/20261128-03`) | no startable route | next cadence read |
| Ada work | idle if the host is up, unreachable now | watch `p4xfer` |
| TASL-2 CPUs 16–31; deepthought | idle | no ready Paper B card fits |

## Journal, decisions and rows (g)

- No remote submission was made this round, so the Compute journal has no new `intent` or
  `submitted` entry. The detached transfer is a file copy, not a scheduler job. When the three
  P.4 arms are submitted, each gets a stable key (`p4-p1-<arm>-20261129`) and the normal
  intent → submitted records.
- **Decided alone:** to resume the interrupted transfer by a resumable `tail -c` stream and to
  move it into a detached tmux session (`p4xfer`) after the Mac's Tailscale lost the Ada peer; to
  build a fresh stage `ada-4` rather than reuse `ada-3`; to hold the other P.4 arms until the
  first arm's sealed record exists; to use the 29258776 checkout's `p4_lib.py` for the seal.
- **Rows (g):** no wall-clock limit decided anything; no request edited for a slot; no sealed,
  test or evaluation value read; no other user's process touched; no `main` push; nothing
  deleted.
- **Next round:** check `p4xfer` state/log and Ada reachability first; if the transfer is done,
  verify `sha256sum -c`, seal `attempt-5`, copy `ada-4`, submit and launch the three arms. Then
  check G.5 `audits-wave1` completion and `wave_checks_wave1.json` before `campaigns-wave2`.
