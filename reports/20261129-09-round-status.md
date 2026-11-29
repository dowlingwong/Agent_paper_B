# Compute round — D.3a Ada P7 accepted; Ada production records re-reviewed; P.4 `kev-0.8b` complete and sealing; G.5 `mlab_imdb` audits running

**Base:** `origin/main` `3eae683e8f27132ad965dc2c21ef04dd729a4392`; `origin/coord/compute` at this report's
parent `dfcecdee844a37bf2c6b5aef3e4c288b18d5b1bf`. This report is the tip of `coord/compute`.

**Result: no evidence STOP.** The D.3a Ada P7 worker gate is PASS at 16.6667 % against 18.53 % and its
independent review is ACCEPTED WITH MINORS. The Ada production records are rebuilt after a first
NOT ACCEPTED review and are in re-review. P.4 `kev-0.8b` finished clean (exit 0, 1.0049 GPU-h) and is
being sealed to `/ceph`; it is not yet `attempt-5`, so the other P.4 arms have not been submitted.
G.5 `mlab_imdb` `campaigns-wave1` finished clean and `audits-wave1` is running. The D.3 HTCondor
cadence read finds no startable GPU slot.

## Tasks, branches and reviews

| Task | Deliverable / state | Branch or remote evidence | Review |
|---|---|---|---|
| `compute/20261129-06` item 2 — D.3a Ada P7 | **PASS**: 14/14 engineering campaigns, 46/276 failures = **16.6667 %** ≤ 18.53 %, harness-only 23.00 % sensitivity; peak 21,697 MiB; 32 min 13 s | `compute-d3a-ada-20261129` @ **`d17cb4e3`**; record `docs/r1/reports/d3a_ada_20261129/ENVIRONMENT.md` | `compute-d3a-ada-p7-review-20261129` @ **`ac331943`**, verdict **ACCEPTED WITH MINORS** (review sha256 `83af19ae10aed36dea337961d43f2a643ca743ab403265d3c797cc3d6bb15763`) |
| `compute/20261129-06` item 3 — D.3a Ada production records | 49 launch records + matrix, environment pin PASS + two refusals, 23 endpoint-guard and 97 focused tests, scope CPUs 64–79; no chunk started; production run id unset | `compute-d3a-ada-prod-20261129` @ **`fd42e42c`**; record `docs/r1/reports/d3a_production_ada_20261129/` | first review **NOT ACCEPTED** (branch `compute-d3a-ada-prod-review-20261129` @ `e14a5e5b`); fixes pushed; **re-review in progress** |
| `compute/20261128-25` / `compute/20261129-08` — P.4 phase 1 | `kev-0.8b` **complete, exit 0** at `03:23:57Z`, `stop: null`, `gpu_hours 1.0049`; seal in progress | job dir `/data1/zli538/paperb_p4_20261127/jobs/trackp-p4-p1-20261122-a/kev-0.8b/20261129T022312Z-699270-a13cfd`; card 2 `GPU-f439cca8…`; staging copy `/work/dwong/p4_kev08b_20261129` on deepthought | launch checks PASS; no separate review |
| `compute/20261128-24` / `compute/20261126-06` — G.5 | `mlab_imdb` `campaigns-wave1` **PASS** (`stop: null`, `engine_rc 0`, `out.tar 25a73c7f…`, 1.0117 GPU-h, 60m42s); `audits-wave1` **running** | tmux `g5-a1-mlab-imdb-20261129` on TASL-2, wrapper pid 2016166, `g5_tasl.py` 2016178, `audit_g5` 2016502; node log `_logs/mlab_imdb-20261129T031032Z-2016166.node.log` | run gate at job start; no separate review |
| `compute/20261128-03` — D.3 HTCondor cadence | **no startable slot**; no job submitted | read on `deepthought` at `03:22:32Z`; stale 759624/759625/760065 absent | — |

## D.3a Ada P7 — accepted with minors

- Record branch `compute-d3a-ada-20261129` @ `d17cb4e3`; P7 assets and raw result under
  `docs/r1/reports/d3a_ada_20261129/p7/`.
- 14/14 campaigns complete, 276 trials, 230 successful, 46 failed, 15 skips, 0 runtime errors,
  0 unadmitted, 0 prechecks; all 46 failures `invalid_config`.
- Gate: `worker_gate.json` sha256 `bac3ccbb655ccc2e82a1a658f294d6d142ea703b8960f3aa636390f3017a9ee9`;
  `manifest.json` `e7ddc274b5353fc38ce1dfc413da8ef7f542dadfb3ff3fb221530d5cd77a09dd`;
  `run.status` `ec6c912b3f39a162b548bc0a50a4910558e029e18fd6bc0fa9bc60a5536a5bea`.
- Run: attempt 1 (seed 6301, `rc=1`, env failure) then attempt 2 seed 6301 `-a` `rc=0` and seed
  6302 `-b` `rc=0`; card 7 `GPU-3719bd35…`, `gpu7.lock`, driver 545.23.08.
- Remaining non-material minors (in the review): the executed `run_p7_ada.sh` / `worker_gate.py`
  comments still name card 2 and 12.99 %; the data-cache line cites `active_jobs.txt` rather than
  the manifest; `host_facts.txt` is post-run and shows 1.8 TB free; the P.4 timing is the card's
  first-call rule rather than a 02:07 process capture; the GGUF source revision is narrative; the
  manifest has no seed field. None changes a value, hash or the gate decision.

## D.3a Ada production records — rebuild after review

First review (branch `compute-d3a-ada-prod-review-20261129` @ `e14a5e5b`) found four hash-seal
failures from ignored `.log` captures, four stale rev6 captures, a root seal that omitted
`captures/SHA256SUMS`, and a failing `packages.txt` probe. Fixed at `fd42e42c`:

- the four `.log` captures are force-added and tracked;
- the stale rev6 captures and stale refusal log are gone;
- root `SHA256SUMS` (sha256 `cb30dde01fc8855e27ee483e2155c6fca518d349f53c76ab6c5f11d355c8f487`)
  now binds `captures/SHA256SUMS` (`e2b3307d5047acba165f49ea0bad5abba28e41226c3caf3e5969e735dc964362`);
- `packages.txt` is the passing query with command header (numpy 2.4.4, pandas 3.0.3,
  scikit-learn 1.8.0, scipy 1.17.1, langchain-openai 1.7.3);
- both pytest captures carry host, checkout HEAD and the exact command (23 and 97 passed);
- `active_jobs_recheck.txt` filters by `comm` so it does not self-match.

Key record hashes: manifest `3278871ba30666eea4b5bb2de068f19df4f1bc1c86b349dcd6be29e7335cc051`;
`chunk_matrix.json` `17a3fabe688fe932fd426e385afd2f24042be39ab5e01320a565508e0db9a9dc`; exemplar
`e6831bbdc249ec62ae3c11e7642664e3c71359ca35f860f079dca9c4e916e103`; endpoint guard
`a1ef4184ad680bf37d5d2b1632b18b50e7706811da18266930b933423129ed92`; `environment_pin.py`
`74718dc1ebe3f51b945c2dd4eee780a52835564893b61a3e053a826f0f61fd7d`.

The record remains `ENGINEERING_ONLY`, with `production_run_id: null` everywhere and no chunk,
campaign, audit, label or evaluation read. Local's revision-7 draft and the P9 binding are the next
consumers. **What happens next:** the re-review verdict; if accepted, the coordinator merges the
record and Local can draft rev 7.

## P.4 phase 1 — `kev-0.8b` complete, sealing

- Job dir `/data1/zli538/paperb_p4_20261127/jobs/trackp-p4-p1-20261122-a/kev-0.8b/20261129T022312Z-699270-a13cfd`;
  `direct_launch.json` status `finished`, exit 0, `ended_utc 2026-11-29T03:23:57Z`, wall clock
  3645.752 s, card 2 `GPU-f439cca8…`, zero other processes at start/end.
- `job_record.json`: `stop: null`, `stop_class: null`, `gpu_hours 1.0049`, selected lr `1e-05`;
  `out.tar` 2.9 GB, `SHA256SUMS` 2/2. This attempt's 1.0049 GPU-h plus the sealed 0.1568 GPU-h of
  attempts 1–4 is about 1.16 GPU-h against the 40 GPU-h reporting threshold.
- The outputs are being streamed to deepthought `/work/dwong/p4_kev08b_20261129` (Ada cannot see
  `/ceph`); at this report `out.tar` was still transferring. **Next:** verify the staging
  `SHA256SUMS`, run `p4_lib.py seal … --arm kev-0.8b` to create `attempt-5` under
  `/ceph/srv/dwong/paperb/trackp_p4/trackp-p4-p1-20261122-a/kev-0.8b/`, verify `stop: null` and
  `identity_verified: true`, then submit the other three arms on separate free Ada cards. The
  other arms were not submitted before the sealed STOP-free record existed.

## G.5 `mlab_imdb` — wave 1 done, audits running

- `campaigns-wave1` on TASL-2 CPUs 0–7 with the TASL-7 proposer (`server-1` pid 3096456):
  start `01:54:14Z`, finish `02:54:56Z`, `engine_rc 0`, `stop: null`, `gpu_seconds 3642.0`,
  `out.tar` `25a73c7fa9dac9e9676d6100d82db0d53f1be932ee40f3bbfe3fd549d20bd09d`, server props
  before/after identical (`b1-620d222`, `n_ctx 32768`, 1 slot).
- `audits-wave1`: plan 48 groups / 44 units / 1 chunk, K = 10; tmux
  `g5-a1-mlab-imdb-20261129`, wrapper 2016166, `g5_tasl.py` 2016178, `audit_g5` 2016502; rows
  advancing (21/44 at the last read), no STOP record. The wave requires the TASL-2 `gpu0.lock` and
  CPUs 0–7; TASL-7's card remains the proposer's.
- **What happens next:** finish `audits-wave1`, run the wave checks, then `campaigns-wave2`,
  `audits-wave2`, `seal-node`. Addenda and TASL-7/TASL-2 P11 chunks remain blocked until the main
  run releases CPUs 0–7 and the server card.

## D.3 HTCondor cadence — no startable slot

Read `deepthought` at `03:22:32Z`; GPU slots: ETP L40S `g3611` `Start=false`; NEMO2 H200 `g4401`
one `Drained` and one `Unclaimed Start=false`, `g4402` one `Claimed/Busy` and two `Unclaimed
Start=false`; deepthought2 L40S `Start=false`; deepthought TITAN X `Start=false`; no TOpAS A100 in
this schedd. No request was edited and no job was submitted. The only queue entry is the old held
`5045947.0`; the stale `759624`/`759625`/`760065` are gone.

## Idle, blocked and next

| Item | State | Dependency / next |
|---|---|---|
| D.3a Ada production records | re-review in progress | reviewer verdict; then coordinator merge → Local rev 7 |
| P.4 `kev-0.8b` seal | transfer to deepthought | finish copy, seal attempt-5, then other three arms |
| P.4 other arms | blocked | sealed STOP-free `kev-0.8b` record |
| G.5 `audits-wave1` / wave 2 | running | tmux `g5-a1-mlab-imdb-20261129` |
| G.5 addenda, TASL-7 audit chunks, P11 TASL-2 | blocked | G.5 holds TASL-2 CPUs 0–7 and TASL-7's card |
| houseprice CPU-set rerun (`compute/20261127-33`) | blocked | G.5 holds TASL-2 CPUs 0–7 |
| D.3 HTCondor preflight (`compute/20261128-03`) | no startable route | next cadence read; no submission |
| E-INT staging (`compute/20261129-04`) | blocked | readable `autoresearch_fixedtokens` copy for `zli538` |
| Ada cards 3, 4, 5, 6; TASL-2 CPUs 16–31 | idle | no ready Paper B card; P.4 first call, D.3a needs rev 7 |

**Decided alone:** to record the P7 result and the Ada production records on separate task branches;
to base the production records on `3eae683e`; to use card 7 and CPUs 64–79 for the P7/production
route while P.4 keeps first call; to install `pytest` into a separate target directory rather than
change the route venv; to seal P.4 through a streamed copy to deepthought because Ada cannot see
`/ceph`; and to read the HTCondor pool without submitting. **Rows (g):** no request edited for a
slot; no wall-clock limit decided anything; no sealed, test or evaluation value read; no other
user's process touched; no `main` push.

**Idle / running elsewhere:** G.5 uses TASL-2 CPUs 0–7 and TASL-7's card; P.4 uses Ada card 2;
D.3a production records are on the coordinator's review path; no other compute card is runnable.
