# Compute round — P.4 phase 1 relaunched on Ada; D.3a Ada P7 running; V100S probe finds no route

**Result: P.4 phase 1 `kev-0.8b` relaunched from the published re-pinned note at `29258776` after the
failed `uv`-`PATH` attempt was sealed as `attempt-4`; it is running on Ada card 2. The D.3a Ada
environment record is updated and pushed (card 7 because P.4 has first call); P7 attempt 2 is running
after attempt 1 stopped on a missing `langchain-openai`. The V100S matchmaking probe cannot reach the
TOpAS schedd (authentication denied), so no V100S job was matched. G.5 `mlab_imdb` wave 1 continues.**

- Round base: `origin/main` `3eae683e8f27132ad965dc2c21ef04dd729a4392`; `origin/coord/compute`
  `1b1e14f7b3728dc2480361a7813da36c7daffc8c`.
- Task IDs this round: `compute/20261128-25` (P.4 phase-1 relaunch, running);
  `compute/20261129-06` (D.3a Ada environment + P7, running);
  `compute/20261129-07` (V100S matchmaking probe, no route); `compute/20261129-04` (E-INT
  staging, still blocked); `compute/20261128-24` / `compute/20261126-06` (G.5, running).
- No evidence STOP. No existing remote job was duplicated: the four P.4 keys before this round were
  reconciled, and the new key is a new attempt after a sealed infrastructure failure.

## P.4 phase 1 — `kev-0.8b` relaunched (`compute/20261128-25`)

The coordinator published the amended note and signed re-pinned spec at `main` `29258776` (note
sha256 `06df87721bc1470d50240fdd25f87ee443079368869805465dcef29c885e34d9`; spec sha256
`459f799b3d1265f1c5867d58e5eb12999f9e728ed9f25d0a17ea2985fff8d8fa`; `code_commit`
`67292ac46a7d21a0bcd5a9434b344c5d27ea2531`; harness `897d83c8efa364ec2fdd37288241cc42e01d7274`).

| Item | Value |
|---|---|
| New stage | `ada-3` on Ada and deepthought; stage manifest sha256 `e2caa07731c81af94f6d6a9e2b2fe23198811f3b212d919c18a15bf69c2ce766` (same canonical stage as `ada-2`) |
| Official checks | `p4_switch.py check` PASS: note `06df8772…`, spec `459f799b…`, direct `ada_rtx6000`, projection 20.57 GPU-h |
| Submission | deepthought ledger entry `2026-11-29T02:22:06Z`; stage copied to Ada; submit marker `P4_SUBMIT_STARTED_kev-0.8b.json` sha256 `5f5181889c75dbb8692e60276e9635063352ce092766a4074181bc31f5598a49` |
| Launch | `2026-11-29T02:23:12Z`, tmux `p4-p1-kev08b-20261129-b`, `p4_direct.py` pid `699270`, `p4_lib.py job` pid `699290` |
| Job directory | `/data1/zli538/paperb_p4_20261127/jobs/trackp-p4-p1-20261122-a/kev-0.8b/20261129T022312Z-699270-a13cfd` |
| Card | 2, `GPU-f439cca8-bd1d-d5c6-d15e-bbfbc02c8154`, 48,427 MiB free, zero compute processes at start |
| Launcher log | `/data1/zli538/paperb_p4_20261129/logs/p4-p1-kev08b-20261129-b.log` |

`p4_direct.py` inherits the launching shell's `PATH` for the native venv route. The previous attempt
(report `20261128-45`) failed because `uv` at `/home/zli538/.local/bin/uv` was not on that `PATH`.
This launch was started with `PATH=/home/zli538/.local/bin:$PATH`, so the env-freeze step can run.
No signed value, request, seed, image, spec byte or assertion changed.

**Sealed failed attempt.** The `2026-11-29T02:04:38Z` launch from stage `ada-2` was an
infrastructure STOP at the `uv` env-freeze (`STOP: unexpected FileNotFoundError: … 'uv'`), with
no training and no label read. It is now sealed on `/ceph` as `kev-0.8b/attempt-4`: `stop_class:
infrastructure`, `charged_gpu_hours: 0.0163`, `SEAL_RECEIPT.json` sha256
`4b0ecd9f9e19f8e488e279ed77575d99f5fcb9cfc2007bd5e135d4ad1955c9a7`, `job_record.json`
`2a80590d3edc368c0bd1450db70830e9bdbfd9c1c95e2ccb8bc1f1c59a66bd24`, `direct_launch.json`
`e75cffbbddcc62e067586526996a64b68b3b98f110d911f8d60251cd2e594a5a`. The earlier three 28 Nov
attempts (0.1405 GPU-h) and this one make 0.1568 GPU-h charged; the probe charge is 3.10 GPU-h.

At this report the launcher is still in the fresh clone/staging phase (no training yet). The job is
detached; the next round must check the job directory and `p4_run.log` before submitting anything
else. If the attempt seals STOP-free, it becomes `attempt-5` and the other three arms may be
submitted with `--first-record`; A5 SFT follows the note.

## D.3a on Ada — environment record updated; P7 running (`compute/20261129-06`)

- Branch `compute-d3a-ada-20261129` @ `630defb73df97c684084084091dc9cd097b00df9` (added on the
  reviewed `28448a80`). Deliverable record:
  `docs/r1/reports/d3a_ada_20261129/ENVIRONMENT.md` sha256
  `d548625cfef0e76949703bdd907805055136a4fb8d579527df73931f06a83aa7`.
- The record now names card 7, `GPU-3719bd35-06de-4674-7c7a-e56136fed589`, lease
  `gpu7.lock`, because P.4 has first call on Ada (R1-D3A-ADA (4)) and held card 2. The setup
  measurement on card 2 is kept; the route's model, driver, CPU set, scope and shim are unchanged.
- `langchain-openai` 1.7.3 is recorded as the proposer client dependency. P7 attempt 1
  (`d3a-p7-ada-20261129-a`, `02:07:19Z`) stopped at the first proposer call with
  `ImportError: langchain-openai is required`; its outputs are under
  `p7_20261129/attempt-1-env-failure/`. No worker run or training happened.
- P7 attempt 2 (`d3a-p7-ada-20261129-b`) started `02:08:35Z`; server ready `02:08:41Z`; seed 6301
  completed rc 0 at `02:25:33Z` with all seven arms `complete` (20 worker runs, 20 LLM calls for
  A0/A0R/A1/A2/LADDER; FIXR3 and EGATE ran their declared replicate forms). Seed 6302 is running.
  The worker gate (`worker_gate.py`, limit 18.53 %) is written by the run script when seed 6302
  completes; it is not available at this report.
- P7 assets: `run_p7_ada.sh` sha256 `8d3343afa5a5a828f6a070b656606d6f23c427b13dde7799f9726f8d0cee9a1d`,
  `make_manifest.py` `695bf3a37e5d3435ec0c5fe33cee869ade4b3f3fd0c14122b0d08e3ed3f55f01`,
  `worker_gate.py` `a154c7744804d54604ddbb8ae8dd9bc4cfb5815a275b5a5e957f71e9393dd1df`,
  manifest `e7ddc274b5353fc38ce1dfc413da8ef7f542dadfb3ff3fb221530d5cd77a09dd` (all run copies on
  Ada match the branch except the generated manifest).
- Checks run: `bash -n` on the P7 script and `py_compile` on the three Python assets (PASS). No
  `r1/` code changed, so no full suite applies. The environment/P7 deliverable has not yet had its
  independent review; it waits on the seed-6302 gate result.

The Ada production-record part of the card (engineering-ID manifest, launch exemplar, 49 chunk
records, endpoint guard, CPU affinity and fail-closed environment hashes) is not started. It needs
the P7 result and the next round's engineering run; it is the next D.3a unit after review.

## V100S matchmaking probe — no route from this account (`compute/20261129-07`)

One tiny container probe was prepared at `/work/dwong/v100s_probe_20261129` (1 CPU, 1 GPU,
`universe = container`, image `docker://cverstege/alma9-gridjob`, `probe.sh` prints `hostname`,
`nvidia-smi -L`, the GPU identity, `apptainer`/`docker` presence and the mounts). It requested
`TARGET.Machine == "c03-001-159.gridka.de" && TARGET.GPUs >= 1`.

| Step | Result |
|---|---|
| Local schedd submit | cluster `760161.0`, Idle, no `RemoteHost` |
| `condor_q -better-analyze` | 0 of 29 local slots match; the deepthought schedd's pool has no `c03-001-159` |
| TOpAS schedd | `ScheddIpAddr` found at `157.180.230.228:9618`; `condor_q -name c03-001-140.gridka.de` fails `AUTHENTICATE:1003:Failed to authenticate with any method` |
| Cleanup | `condor_rm 760161.0`; `condor_q` empty for `dwong` |

No Paper B workload ran and no request was edited to get a slot. The V100S capacity is visible
read-only through the TOpAS collector, but our account has no authenticated submit route to that
schedd. This is the result for the card: **no match, no route**; a coordinator/author decision on
TOpAS credentials is needed before any retry.

## G.5 main run — `mlab_imdb` wave 1 running

`mlab_cifar10` `audits-wave2` finished clean at `2026-11-29T01:50:44Z` (`NODE_EXIT=0`,
`wave_checks_wave2.json` stops/warnings empty) and its node is sealed (`sealed_g5/…/mlab_cifar10/_node`).
`mlab_imdb` `campaigns-wave1` is running: tmux `g5-w1-mlab-imdb-20261129`, wrapper pid `1974046`,
`g5_tasl.py` pid `1974060`, node log
`_logs/mlab_imdb-20261129T015413Z-1974047.node.log`, start `2026-11-29T01:54:13Z`, TASL-2 CPUs 0–7.
The TASL-7 proposer holds its card. Next: finish wave 1, run `audits-wave1`, `wave-checks`, `seal-node`.

## Blocked / not due / idle

| Item | State | Dependency or next owner |
|---|---|---|
| `compute/20261129-04` E-INT Ada staging | **blocked** | `/home/dowling/r1_trackg_20261117/data/autoresearch_fixedtokens` unreadable as `zli538`; needs an authorized readable copy |
| P.4 other arms | blocked | `kev-0.8b` sealed STOP-free record |
| D.3a production records | not started | P7 gate, review, then the engineering-ID run |
| G.5 addenda 1–4 / TASL-7 audit chunks / P11 TASL-2 | blocked | main run holds TASL-2 CPUs 0–7; proposer holds TASL-7's card |
| D.3 HTCondor preflight | no startable route | A100/L40S `Start=false`; V100S has no authenticated schedd |
| Ada cards 3, 4, 5, 6 | idle | no ready Paper B card fits; P.4 uses card 2, D.3a P7 uses card 7 |
| TASL-2 CPUs 16–31 | idle | no ready card |

**Journal:** `p4-p1-kev08b-20261129-b` is `submitted` with the job directory above;
`v100s-matchmaking-20261129` is `submitted` with `760161.0`, now removed; no intent is pending.

**Next round, in order:** (1) check the P.4 job and seal it; if STOP-free, submit the other arms
with `--first-record`; (2) check the D.3a P7 gate, write its record and get the independent review;
(3) check `mlab_imdb` and seal its node; (4) take the D.3a production records or E-INT if a readable
copy appears; (5) the V100S route needs a credential decision, not a retry.

**Decided alone:** to seal the 02:04Z attempt before the retry; to repeat the launch from a new
stage with the account's documented `uv` on `PATH`, changing no signed value; to move the D.3a P7
asset record to card 7 under P.4's first call; to record the `langchain-openai` dependency; and to
submit and remove the one V100S probe as an information-only matchmaking test. **Rows (g):** no
request edited for a slot; no wall-clock limit decided anything; no sealed, test or label value
read; no other user's process touched.
