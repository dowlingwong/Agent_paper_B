# compute/20261218-63 — §4A confirmation: install, first start, stop, and read-only HTCondor GPU survey (tier 3)

for: coordinator

## Task, base and stated next action

- **Task ID.** `compute/20261218-63` (P0, tier 3), card
  `tasks/compute/20261218-63-a4-confirmation-run.md` from initially fetched
  `origin/coord/coordinator` `67fd8695d9ecda1e549794709ee27ae330299fad` (released 16:56 CET)
  and re-fetched `origin/coord/coordinator`
  `c7ba0365c1768e8537be933583a7fb936bc482b6` (addendum 1, 17:24 CET, side item 6 details).
  Authority: PLAN row `R1-B-4A-CONFIRMATION` on `origin/main`
  **`36bf9ed9e7091449a436b42dcdff83ed3a423636`** (Science ACCEPT v3 case
  `20261218-b-4a-confirmation-v3`, request `1efcefb8…`; records and rulings at
  `f8a4762cb49566fc84534a60a4c3e6efdc379771`; author budget decision of 18 Dec).
  Code `e968cc0e555d6523a2ddc6740758e28b41d6cbe7`; roots A
  `/var/tmp/pbc-20261218-59-a4c` (deepthought2) and B
  `/work/dwong/pbc-20261218-59-a4c/campaign-copy` (deepthought). Base report branch
  `origin/coord/compute` `7e8d70f7730f0af8d0a172b3daa54928dde54f04`.
- **Pause and holder.** Checked first and again before delivery:
  `/Users/wongdowling/Documents/agent_paper_B/.work-edits/paperbc-flow/PAUSED` absent;
  `ENABLED` = `76a2b79d-65d0-4c04-a0d3-d6927049c233`; fetched
  `origin/coord/coordinator:COORDINATOR` names the same Claude Code session; `STATE.md`
  RUNNING under the 16 Dec owner restart. No pause or holder blocker. D.3c stays P2 and
  untouched; all STOPs, pins, attempts, limits and remote jobs preserved.
- **Authority and changed inputs read.** `canon/README.md`, `LOCAL_BRANCHES.md`,
  `WORKTREES.md`, `PAPER_B_PLAN.md`, `PAPER_C_PLAN.md`, `COMPUTE.md`,
  `SCIENTIFIC_AUTHORITY.md`, `agents/compute/SOUL.md`; runbooks
  `AUTOML_AS_DAC_NEXT_PHASE_20261126.md` and `BATCH_EXECUTION.md`; ICML evidence handoff;
  PLAN §10 row `R1-B-4A-CONFIRMATION`; stage records v1/v2/v3 and Science ruling v3; card
  `-63` with addendum 1; `STATE.md` queue. Changed inputs: card addendum 1 (side item 6
  details) and the `-63` release.
- **Active jobs checked before each submission.** No tmux session and 0
  `condor_q -submitter dwong` jobs on deepthought2 and deepthought; no existing
  `pbc-20261218-63-*` key, work directory, service record, lease record or report. Journal
  IDs read; every submission recorded as `intent` before launch and `submitted`
  immediately after.
- **Next action stated before the work.** Complete step 0 on both roots (install
  `pins-full.json` and `pins-first-pair.json`, patched `a4_job.py`, verify `src` clean at
  `e968cc0e5`, deployed digest list, boot id, dry-run manifest list digests of v3, start
  checks); if all match, open anchor `pbc-a4c-anchor`, start services, start relay, then
  `start_first_pair.sh pbc-20261218-63-first-start`; after the first start verify the
  outcome-blind technical check, stop services, relay and anchor, and report; run the
  read-only HTCondor GPU survey while the first start runs; do not start the continuation.
  Done through first start and STOP.

## Result (five lines)

- **Step 0 PASS on both roots; nothing differed.** Installed `pins-full.json`
  `199b9e76077426ed766962d5e3007d2cc55efe4d2ce32eb12a552fec2defb4e6`,
  `pins-first-pair.json`
  `28c0a90ba59289f02ece14638e3d5b08575ec3ee65646a8f201126b80015e582`, and patched
  `a4_job.py`
  `5aaeaeaf63919de57893d3bd35061b1e6478fead992f2048f3f07bc321977f32` (registered release
  patch `49663e61…`); `src` clean at `e968cc0e5`; all deployed files match the released
  digest list (after the one `a4_job.py` replacement: 24 entries on A, 23 on B); boot ids
  A `35895e6e-a3e6-4cb7-bebd-b40151f32704`, B
  `bdf7c14b-d26f-4fbb-ac7c-70d9154826cd`; dry-run manifest list digests equal v3 exactly
  (A full `cbc46ea5…`, first `23adf92f…`; B full `b33d0911…`, first `c4f5725d…`); start
  checks and wrapper verification PASS on both.
- **First start COMPLETE, rc 0; three campaigns COMPLETE on first attempts.** Anchor
  `pbc-a4c-anchor` opened on deepthought2 16:09:13Z; services started 16:09:28Z (4 start
  records, proposer and sidecar health ok, sidecar digest `a27ed3f1…` matched pin);
  relay `pbc-20261218-63-relay` started 16:11:17Z (interval 120 s, no finalise); first
  start `pbc-20261218-63-first-start` launched 16:11:24Z and exited **rc 0** at
  16:21:20Z. `batch_result.status = COMPLETE`, campaigns 3/3, attempts 3 (all
  `attempt-01`, zero retries), F 204 s / L 181 s / X 187 s; public pair check
  `digits_mlp__s11100001` status **pass** with arms F, X, L (all three pairwise
  comparisons pass).
- **Outcome-blind technical check PASS on source and copy.** Charges F 20 runs/21
  requests, L 20/20, X 20/20 = **60 charged runs, 61 manager requests**, both reconciled,
  all within W=20 / llm_cap=80 and below the first-attempt limits; fallback check
  **0 fallbacks / 20 forecasts** (F 20, L and X 0 by design; stop false); terminal digest
  fields present; source and copy pair receipt `verified` with the three arms, list sha
  `0ac51fb0790bbf7da269de897552fef975e07de10338fa47023bb8e42b1be711`, 225 files,
  inventory sha `f06019e047f3e579327872289de24085d5b9eb11d8f04c6c7769ec93fff3fc2a`;
  relay `VERIFIED campaign=digits_mlp__s11100001 files=225` at 16:22:09Z and
  `SHARED_VERIFIED files=12` at 16:22:34Z; public-file scan found **no metric keys** in
  any public file. Pair-hours used: batch first attempt **0.19758558941539378 h** (retry
  0); `a4_job._used_pair_hours()` after stopping services **0.26361111111111113 h** of
  243.313125.
- **Services stopped first; relay and anchor closed; scene clean.** `stop_services.sh`
  16:25:16–16:25:17Z: sidecar 2306381, proposer 2306386, backstop 2306366, watchdog
  2306351 all `signalled: true`, `forced_kill: false`, errors `[]`; 4 start / 4 stop
  records, 0 open; `observed.json` lease false; no process or `pbc-a4-*` scope of ours;
  no tmux session on deepthought2/deepthought; anchor and relay closed; 0 own HTCondor
  jobs. No STOP; continuation **not started**; report awaits Coordinator acceptance.
- **Read-only HTCondor GPU survey complete (addendum 1), no submission, reservation or
  test job.** No second pair of L40S cards exists in either reachable pool: the only L40S
  cards are the two already used on deepthought2 (HTCondor advertises one GPU in its
  partitionable slot, State Owner/Idle); ETP `deepthought` has only 4× TITAN X 12 GB;
  TOpAS has V100S 32 GB (7 unclaimed slots on `c03-001-159`) and A100 40 GB (all claimed
  on `c03-001-167/175/179`; A100 would need an equivalence check). Detail in "Side item"
  below.

## Installation, checks and first start

### Step 0 (both roots)

| Item | Root A (deepthought2) | Copy root B (deepthought) |
|---|---|---|
| Root path | `/var/tmp/pbc-20261218-59-a4c` | `/work/dwong/pbc-20261218-59-a4c/campaign-copy` (alias `/var/tmp/pbc-20261218-59-a4c`) |
| `src` HEAD / cleanliness | `e968cc0e5`, clean | `e968cc0e5`, clean |
| Boot id | `35895e6e-a3e6-4cb7-bebd-b40151f32704` | `bdf7c14b-d26f-4fbb-ac7c-70d9154826cd` |
| `pins-full.json` sha256 | `199b9e76…` | `199b9e76…` |
| `pins-first-pair.json` sha256 | `28c0a90b…` | `28c0a90b…` |
| `a4_job.py` sha256 | `5aaeaeaf…` (from `de3cc563…`) | `5aaeaeaf…` (from `de3cc563…`) |
| Deployed digest list | `a/expected_deployed_after.sha256` sha256 `9b2e8216…`, all OK | `b/expected_deployed_after.sha256` sha256 `121b2fe9…`, all OK |
| Dry-run full manifest list digest | `cbc46ea5595c1e868db889672de8b6da0c3a76a2f5d147b9d85acb7549316b31` (987 = 329 F + 329 L + 329 X, matches v3) | `b33d0911ee70577526ba9f9aaf43ec9a1f6d759d2537ce02faf7f4ba4c5de2b6` (matches v3) |
| Dry-run first manifest list digest | `23adf92fde843707528de1dc9db1de749f20360c6fe9f8790845ef5e1a280c26` (3: digits_mlp__s11100001 F, L, X; matches v3) | `c4f5725dd4c63b78da025b4908741765f766b105413ac48999940c61e365b5d3` (matches v3) |
| Start checks (full / first) | PASS: free 591,620,112,384 B & 491,083,029 entries / 591,620,063,232 B & 491,083,026 entries | PASS: free 15,884,877,824 B & 31,023,831 entries (both) |
| Wrapper verify | ok true | ok true on read-only retry (57.8 s) |

- **First-start manifest hashes (unchanged):** A F `abcecbf3…`, L `56633408…`, X
  `bb856071…`; B F `863c7337…`, L `b9da85d5…`, X `4c99489e…`.
- **Transient read-only wrapper check note on B:** the first `launch_wrapper.py verify`
  during the install script hit its own 60 s timeout on a slow `/ceph` NFS read of the
  worker interpreter (`subprocess.TimeoutExpired`, rc 1); it started no service or
  campaign and changed nothing. `/ceph` answered normally immediately afterwards and the
  read-only retry passed in 57.8 s with `ok: true`; the timed-out attempt is kept in
  `b/wrapper_verify2.err` context (the work dir also preserves the first
  `wrapper_verify.err`). No pin, check or timeout was relaxed.
- **Install job IDs:** `pbc-20261218-63-install-a` (deepthought2 tmux, pane 2205514, rc 0)
  and `pbc-20261218-63-install-b` (deepthought tmux, pane 3176490, rc 1 from the timeout
  above; subsequent read-only completion checks PASS).

### Step 1–2: anchor, services, relay, first start, stop

| Key | Host / kind | Remote ID and logs | Final state |
|---|---|---|---|
| `pbc-20261218-63-install-a` | deepthought2 / tmux | pane 2205514; `/var/tmp/pbc-20261218-63-work-a/run_install_a.{out,err,rc}`; script sha `329864f5…` | rc 0 |
| `pbc-20261218-63-install-b` | deepthought / tmux | pane 3176490; `/var/tmp/pbc-20261218-63-work-b/run_install_b.{out,err,rc}`; script sha `c2543daf…` | rc 1 (wrapper 60 s timeout); checks completed; retry PASS |
| `pbc-a4c-anchor` | deepthought2 / tmux | pane 2302426 (`sleep infinity`) | closed after services stopped |
| `pbc-20261218-63-services` | deepthought2 / tmux | pane 2306269; `/var/tmp/pbc-20261218-63-work-a/logs/services.{stdout,stderr,rc}`; script sha `034c25c0…` | rc 0 at 16:10:58Z; 4 start records; both health ok; sidecar digest `a27ed3f1…`; scope `pbc-a4-start_services-20261218T160928Z-2306272.scope` |
| `pbc-20261218-63-relay` | Mac / tmux | pane 65007; `work-rbc-63/logs/relay.log`; interval 120 s, no finalise | verified pair 16:22:09Z, shared 16:22:34Z; closed |
| `pbc-20261218-63-first-pair` | deepthought2 / tmux | pane 2335319; `/var/tmp/pbc-20261218-63-work-a/logs/first_pair.{stdout,stderr,rc}`; job id `pbc-20261218-63-first-start`; script sha `231b7781…` | **rc 0 at 16:21:20Z**; scope `pbc-a4-start_first_pair-20261218T161124Z-2335323.scope` |

- **Timeline (UTC):** anchor 16:09:13; services 16:09:28 → rc 0 16:10:58; relay
  16:11:17; first start 16:11:24 → rc 0 16:21:20; relay verified pair 16:22:09; shared
  verified 16:22:34; services stopped 16:25:16–16:25:17; relay and anchor closed;
  read-only GPU survey 16:12–16:28.
- **Service start records:** sidecar 2306381, proposer 2306386, backstop 2306366,
  watchdog 2306351 (4 start, 4 stop, 0 open). `allocation_end_epoch`
  1798486095.5000691; watchdog `used_before_hours = 0.0`, allowed pair-hours
  243.313125. No STOP, no retry, no extra attempt was started.
- **Outcome blindness:** no campaign metric, increment, kept/final value, ledger row,
  worker log or forecast value was opened or printed. Only metadata, counts, statuses,
  schema/keys and hashes were read.

## Technical check summary (outcome-blind)

- **Terminals:** F, L, X all `COMPLETE`, all `attempt-01`, zero retries; wall times
  204.0 / 181.0 / 187.0 s; all three pair comparisons pass (public check
  `digits_mlp__s11100001` arms F, X, L, status `pass`; batch `pair_checks` matches).
- **Charges and limits:** F 20 runs / 21 requests, L 20/20, X 20/20; totals 60 / 61;
  batch usage first 60 / 61, retry 0 / 0; all reconciled; within W=20 / llm_cap=80;
  limits first 19,740 runs / 78,960 requests, hard 21,714 / 86,856 untouched; pair-hours
  first 0.19758558941539378, retry 0.0; `_used_pair_hours()` after stop
  0.26361111111111113 of 243.313125.
- **Fallback:** pinned `r1.c3.d3_sidecar.fallback_stop` over all three event streams:
  F 0/20, L 0/0, X 0/0; overall `fallbacks: 0`, `forecasts: 20`, share 0.0, threshold
  0.01, `stop: false`.
- **Digests:** terminal digest fields present for all three arms. Forecast/ledger
  digests: F `eb7139c83c119f9396b154695a4dec02414244caf8dd3b76f97c96ddd4a5a0e9`,
  L `ee626daea91fff56849be8f092b88c4af71bfbe3b1df5e7f6f563a2282a7892b`,
  X `a372475e865695b9b2842a181a6f8f52072d76c71a391b1526308c163838d322`;
  terminal metadata sha256 F `f83ea9e42f33c860…`, L `1966436e65d8bcbe…`,
  X `072ef3eb4de524de…`; batch result sha256 `f3519013…`; public pair-check file
  sha256 `c6f1dc6f…`.
- **Durable copy both hosts:** pair receipt sha256
  `f71eedbb2e4e6819a5f81cab8de68f2eff5e2d9086c7d253f64fb83e9ce07bf7`, status
  `verified`, arms F/L/X COMPLETE, 225 files, list sha `0ac51fb0…`, inventory sha
  `f06019e0…`; `verify-list` ok on A and B; `list-finished` ok on B; relay line matches
  both receipts. Copy verified 16:22:03–16:22:34Z.
- **No metric in any public file:** scanned `batch_result.json`, the public pair-check
  JSON and the pair receipt JSON (a/b copies) for metric-like keys; **0 hits**;
  forbidden-key scan recorded in `tech_source.json` (`public_metric_scan`).
- **Combined check:** `tech_combined.json` `ok: true`, failures `[]` (checks:
  source checks ok, copy checks ok, copy verified both sides with matching receipts,
  lists and inventory).

## Side item · read-only HTCondor GPU survey (addendum 1)

Read-only queries 2026-12-18 16:12–16:28Z from the `deepthought` submit host (default pool
`etprain.etp.kit.edu`, same GPU ads as `f03-001-140-e.gridka.de`) and TOpAS collector
`c03-001-140.gridka.de`. No `condor_submit`, no reservation, no test job; no change to
the running stage (the first start was already stopped by the time the addendum arrived;
the survey began while it ran). `condor_status` summary at 16:27Z: ETP pool 1,243 slots
(1,204 claimed, 30 unclaimed, 9 owner); TOpAS 214 slots (190 claimed, 15 unclaimed, 3
owner, 6 preempting).

**Execute nodes.** `deepthought` and `deepthought2` are HTCondor execute nodes (running
`condor_startd`; ads present). `ada` (`ucrtasl`), `tasl2` (`TASL-2`) and `tasl7`
(`TASL-7`) are **not** HTCondor execute nodes: no condor config, daemons or
`condor_status` on the hosts, and no matching ads in either pool.

**GPU machines.**

| Machine / pool | Card model, memory | Cards advertised / detected; one job two cards? | Slot model | Policy (preempt/retire/vacate) | Filesystem / containers / weights | Current claims |
|---|---|---|---|---|---|---|
| `deepthought2.etp.kit.edu` (ETP, L40S) | 2× **NVIDIA L40S**, `GPUs_GlobalMemoryMb` **45,468** each (nvidia-smi 46,068 MiB total/card; driver 570.211.01) | `TotalGPUs = 2`, `DetectedGPUs` two L40S UUIDs, but the single pslot advertises **`GPUs = 1`**. **No**: one job cannot claim two cards on this machine from current ads (only 1 GPU in the only slot). | 1 partitionable pslot (`PartitionableSlot=true`, `TotalSlots=1`, `NumDynamicSlots=0`; 32 CPUs, 514,535 MB RAM). | `MaxJobRetirementTime = 86400 s` if `RequestWalltime` undefined else `RequestWalltime*3` (`1.5*2`); `MachineMaxVacateTime = 600 s`. Submit config `PREEMPT`: runtime > `4×RequestWalltime` (`2*2`) if defined else > 24 h; `PREEMPTION_REQUIREMENTS=False`; `CLAIM_WORKLIFE=1200`; `PERIODIC_EXPR_INTERVAL=60`. | ETP shared `/work`, `/ceph` visible on both ETP hosts; `FileSystemDomain=deepthought2.etp.kit.edu`, `UidDomain=etp.kit.edu`, `HasFileTransfer=true`; `HasSingularity=true` (Apptainer 1.5.4), `HasDockerURL=true` with `/ceph` and `/work` volumes (no docker group for `dwong`, bare venv used). Pilot paths on `/ceph`: worker venv `/ceph/dwong/r1_prepare_20261025/venv`, harness `/ceph/dwong/pbc-20261216-16-a4/harness`, pydeps `/ceph/dwong/pbc-20261216-16-a4/pydeps`, artefacts `/ceph/dwong/paperb_arms_frozen_20261208/artefacts`, proposer model/server `/ceph/dwong/paperc_a03_20261202/...`. **Sidecar base model** `/var/tmp/pbc-20261218-59-a4c/models/qwen3.5-4b-base` is node-local on deepthought2, not on `/ceph`. | HTCondor: **0 claims**, State `Owner` / Activity `Idle`, RemoteUser undefined. Physical local: 2 non-HTCondor processes, 13,234 MiB and 14,148 MiB on cards 0/1 (not touched). |
| `deepthought.etp.kit.edu` (ETP, TITAN X) | 4× **NVIDIA GeForce GTX TITAN X**, **12,207 MB** each (nvidia-smi 4 cards, 0 MiB used, 0 processes) | `TotalGPUs = 4`, detected 4 TITAN X UUIDs; pslot advertises **`GPUs = 2`**. **Yes**, a job can claim 2 cards on this machine, but TITAN X 12 GB is not L40S-class. | 1 partitionable pslot (`TotalSlots=1`, `NumDynamicSlots=0`; 10 CPUs, 256,652 MB RAM). | Same ETP ad policy: retirement 86,400 s (or 3× RequestWalltime), vacate 600 s; same submit config PREEMPT/PREEMPTION_REQUIREMENTS values. | Same ETP shared `/work`, `/ceph`, `/ceph` paths and Apptainer/Docker URL attrs as deepthought2; sidecar base model node-local on deepthought2 not on `/ceph`. | 0 HTCondor claims, `Owner` / `Idle`; 0 local GPU processes. |
| `c03-001-159.gridka.de` (TOpAS, V100S) | **Tesla V100S-PCIE-32GB**, **32,494 MB** per GPU ad (driver 580.173.02) | 7 partitionable slots, each advertises `GPUs=8`, machine `TotalGPUs=56`; `DetectedGPUs` lists **7 distinct UUIDs each repeated 8×** (advertised 8 GPUs/slot vs 7 unique device UUIDs — physical count to confirm at site). Per ads one job could request ≥2 GPUs on one slot; **not L40S-class**. | 7 partitionable slots (`slot1..slot7`), each `PartitionableSlot=true`, `NumDynamicSlots=0`, 27 CPUs, 147,334 MB RAM, `TotalSlots=7` (static pslots on this node). | `MaxJobRetirementTime = 600 s`, `MachineMaxVacateTime = 600 s` (10 min; shorter retirement than ETP). | `HasDocker=true` (Docker 29.6.1), `HasSingularity=true` (Apptainer 1.6.0), `HasFileTransfer=true`; `FileSystemDomain=c03-001-159.gridka.de`, `UidDomain=gridka.de`. ETP `/work` and `/ceph` are not mounted on TOpAS workers (COMPUTE.md); pilot venv/weights on `/ceph` and node-local sidecar model are not visible; inputs/container would need staging. Network reach to deepthought not verified (no test job permitted). | All 7 slots **Unclaimed / Idle**, no claims (RemoteUser undefined). |
| `c03-001-167.gridka.de` (TOpAS, A100) | **NVIDIA A100-PCIE-40GB**, **40,464 MB** each (8 GPUs) | 8 GPUs on machine; partitionable/dynamic slots; dynamic GPU slots each `GPUs=1` (machine `TotalGPUs=8`); pslot `TotalSlots=42`, `NumDynamicSlots=41` (15 CPUs/397,230 MB remaining). Multi-GPU requests are structurally possible; a 2-GPU single job is directly observed on `c03-001-179` (`GPUs=2` dynamic slot). A100 is **not** assumed — needs equivalence check. | Partitionable pslot + dynamic slots (`DynamicSlot=true` on job slots). | `MaxJobRetirementTime = 600 s`, `MachineMaxVacateTime = 600 s`. | Same TOpAS container/FS attrs (Docker + Apptainer, `FileSystemDomain=c03-001-167.gridka.de`, `UidDomain=gridka.de`, `HasFileTransfer=true`); no ETP `/work`/`/ceph`; staging needed; network reach unverified (no test job). | 8 of 8 GPU slots Claimed / Busy by other users (`tmohr@etp.kit.edu` 6, `jkleck@etp.kit.edu` 1, `tardis@gridka.de` 1; job IDs e.g. 760387.x, 1873811.0, 142509.0). |
| `c03-001-175.gridka.de` (TOpAS, A100) | **NVIDIA A100-PCIE-40GB**, **40,464 MB** each (8 GPUs) | 8 GPUs; partitionable/dynamic slots (machine `TotalGPUs=8`). Two-GPU claim possible in principle; join evidence on `-179`. | Partitionable pslot + dynamic slots. | Same TOpAS policy (600 s retirement, 600 s vacate). | Same TOpAS attrs; `FileSystemDomain=c03-001-175.gridka.de`; no ETP mounts; staging needed; reach unverified. | 8 of 8 GPU slots Claimed / Busy (7× `tmohr@etp.kit.edu`, 1× `jkleck@etp.kit.edu`; job IDs e.g. 760387.x, 1873810.0). |
| `c03-001-179.gridka.de` (TOpAS, A100) | **NVIDIA A100-PCIE-40GB**, **40,464 MB** each (8 GPUs) | 8 GPUs; partitionable/dynamic slots. **Yes**: one dynamic slot advertises and is claimed with `GPUs=2` (`slot1_1`, `jkleck@etp.kit.edu`), showing one job can claim two A100 cards on the same machine. | Partitionable pslot + dynamic slots. | Same TOpAS policy (600 s retirement, 600 s vacate). | Same TOpAS attrs; `FileSystemDomain=c03-001-179.gridka.de`; no ETP mounts; staging needed; reach unverified. | Snapshot 16:27Z: 6 Busy (5× `GPUs=1` + 1× `GPUs=2`) + 1 Suspended (`GPUs=1`) = 8 GPUs claimed; users `jkleck@etp.kit.edu`, `tardis@gridka.de`, `cjo@etp.kit.edu`, `tmohr@etp.kit.edu` (job IDs e.g. 1872383.0, 142505.x, 5199553.0, 760387.x). Pool state is dynamic (one earlier snapshot had one unclaimed A100 slot). |

**Queue / recent wait.** ETP schedd (`deepthought.etp.kit.edu`) had 15 running GPU jobs
(`RequestGPUs>=1`, all `JobStatus=2`) all belonging to `tmohr@etp.kit.edu`, QDate
2026-12-18T10:47:36Z; their QDate→JobStartDate waits were **27.4 min to 259.9 min**
(median 175.1 min); 0 idle GPU jobs in that query. `dwong` has 0 jobs. TOpAS schedd
could not be queried directly (`Collector has no record of schedd/submitter`); TOpAS
submitters snapshot shows idle jobs (e.g. `tardis.tardis@gridka.de` 6 idle / 114
running, `compute4punch` 1 idle) and all A100 GPUs claimed, while `c03-001-159` V100S
slots are all unclaimed/idle. No historical queue wait for TOpAS was observable without
a remote schedd query/test job.

**Answer to the author's question.** No second pair of L40S-class cards exists in the
pool: ETP has only the two L40S already on deepthought2 (and HTCondor advertises just one
GPU in its pslot, Owner/Idle; the physical cards also carry two local foreign
processes), plus TITAN X 12 GB on deepthought; TOpAS has V100S 32 GB (`c03-001-159`,
currently unclaimed) and A100 40 GB (`c03-001-167/175/179`, currently all claimed; an
A100 comparison would need an equivalence check and is not assumed). Running the
confirmation on a second host/pair would also need the stage's hardware/pins amendment
from Science; this survey grants nothing.

## Slots, branches and inherited temporary name

- **Report slot reused:**
  `/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-report-round-close-z-20261215T204536Z`,
  clean detached at fetched `origin/coord/compute` tip
  `7e8d70f7730f0af8d0a172b3daa54928dde54f04`; `tools/worktree_budget.py --check-reuse`
  passed before reuse (no switch needed). Report and evidence pushed from detached HEAD
  to `HEAD:refs/heads/coord/compute` without force.
- **Zero new worktrees, zero new local branches.** No worktree added, removed, pruned or
  detached; shared counts unchanged **321/32** worktrees (inherited excess, additions
  frozen, reserve from 24) and **24/20** local branches (inherited over-limit; Compute
  created none).
- **Inherited temporary local name (not released):** worker home
  `/Users/wongdowling/Documents/agent_paper_B-workers/compute` remains on inherited local
  branch `compute-20261209-round155` at full SHA
  `b787b04b9bc52df53fcedafec55c928a1e639bcf` (pre-existing staged/WIP changes preserved
  untouched). Remaining dependencies for Coordinator collection after acceptance: card
  `-63` acceptance/continuation and the pre-existing worker-home staged/WIP state; no
  code branch was delivered by this task and no live remote job remains.

## Review verdict, tests and next

- **Tier 3 authority.** Science ACCEPT v3 and PLAN row `R1-B-4A-CONFIRMATION` cover this
  bounded stage; no new Science decision or author signature is requested for this first
  start and report. Coordinator technical acceptance of the first start is pending
  **before the continuation** (card step 2).
- **Checks run.** Step 0 install, pin validation, deployed digest lists, dry-run manifest
  list digests (exact v3 match), storage start checks, wrapper verification on both roots;
  first-start metadata checks: 3 COMPLETE, 3 pairwise comparisons pass, charges/limits,
  fallback 0/20, terminal digests, durable-copy verification both hosts, public-file
  metric scan. No repository code changed, so no new full suite was run; exact existing
  receipts for code `e968cc0e5` remain in force. Raw evidence in
  `reports/20261218-63-a4-confirmation-first-start/` (`SHA256SUMS` sha256
  `f31f8c5e99b414cb70cfa51e664fa7c26185ef8e715cef150eb5e86fdf65dcd5`, covering 56
  evidence files).
- **Changed blockers / next.** No STOP and no new blocker. Coordinator should read this
  report and accept the first start (or name a STOP); on acceptance the next step is
  `start_continuation.sh pbc-20261218-63-continuation` on root A (with a fresh services
  start, watcher as in the pilot, and the card's monitoring/report cadence). The
  continuation, audit, forecast publication or any use of the HTCondor survey was not
  started; D.3c stays P2; all STOPs, pins, attempts, limits and remote records are
  preserved.
