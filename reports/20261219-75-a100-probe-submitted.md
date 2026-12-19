# compute/20261219-75 — A100 probe submitted: HTCondor job 760388.0 on TOpAS c03-001-175

- **Task ID / base.** `compute/20261219-75` (P0 tier 2 engineering), card on fetched
  `origin/coord/coordinator` `07bdc78c5b6f8db4c8e402ce256a00905c941b25` (addenda 0–7), authority
  R1-BC-PARALLEL-DEC19; base `origin/coord/compute`
  `dd49db75f8f021d5c522d6766b2b6c5c3dcb2c08`. **-63 untouched**; no §4A file, pair, root,
  service or charge touched; no -76 campaign/GPU work started.
- **Submit ID (reported at once).** **HTCondor cluster `760388`, job `760388.0`**, submitted
  `2026-12-19T01:34:13Z` from deepthought ETP schedd to **TOpAS `slot1@c03-001-175.gridka.de`**
  (NVIDIA A100-PCIE-40GB, 40,464 MiB; live raw ad at 01:33:38Z: Unclaimed/Idle, Cpus 12 free,
  GPUs 3 free). Journal: `intent` recorded under key **`pbc-20261219-75-a100-probe`** before
  submit; `submitted` recorded immediately after with
  remote_id `htcondor:760388.0;host=c03-001-175.gridka.de;key=pbc-20261219-75-a100-probe;log=/tmp/pbc-20261219-75-a100/pbc-20261219-75-a100-probe.log`.
  At 01:34:13Z job status Idle (file transfer/awaiting match); log
  `/tmp/pbc-20261219-75-a100/pbc-20261219-75-a100-probe.log`. **No H200 submit**:
  `g4401` vanished from both ETP collectors (02:12:49–02:13:01 per addendum 3; rechecked
  01:15–01:19Z: no H200 ad); fallback is the approved single A100 target configuration.
- **Pre-submit checks (corrected per addenda 4–5).** Live ad `Start` is evaluated against
  TARGET: reverse analysis of the genuine `condor_submit -dry-run` job ad against the live raw
  slot ad returned **100.00 % match both slot and job requirements** (1 job, 1 slot). Job
  requested 1 × NVIDIA A100-PCIE-40GB, **RequestCPUs = 2** (the slot's Start requires remaining
  CPUs ≥ remaining GPUs; at 3 free GPUs on the 4-CPU/12-CPU slot, 2 CPUs matched), RequestMemory
  65,536 MB, request_disk 90,000,000 KB, `+RequestWalltime = 2400`, `+RemoteJob = True`,
  `periodic_hold = (NumJobStarts > 1)` (no automatic restart), container universe, requirements
  pin `TARGET.Machine = "c03-001-175.gridka.de"` and `GPUs_DeviceName = "NVIDIA A100-PCIE-40GB"`.
  Pre-launch fit estimate from the pilot's L40S usage (proposer ≈22.2 GiB, sidecar ≈9.8 GiB,
  total ≈32 GiB) is below the 40,464 MiB A100; the job measures actual peak.
- **Image/weights/inputs.** Approved §4F engineering image **ghcr.io/dowlingwong/r1-htc-gpu@sha256:49dd9900e0bbb004fe1f45573583cf0cffeb9fe3d98f0ef6d3aa16fb4fe75949**
  (Track P v2.2 multiarch, llama.cpp 620d2225c; pilot's sm_89-only build is not used on A100
  per addendum 6). Staged by sandbox transfer from deepthought (not via `/work` copy):
  Gemma GGUF `google_gemma-4-31B-it-Q4_K_M.gguf` 19,598,489,952 bytes, expected sha256
  `2959c1b0a4f792493bb0092846ea06aec54547e47be979c282634d938d501b75`; Qwen3.5-4B-Base 13
  files from `/work/dwong/paperb/work/trackp-p4-cluster-20261125/T4_stage_kev-4b/models/qwen3.5-4b-base`
  (shards 5,329,398,712 and 3,990,429,344 bytes) against the pinned 13-file hash map in
  `DEPLOYMENT_PINS.json`; `support.tar` 260 MiB sha256
  `60ccabd6b1bf61ede58de59903fa928997f599830117e7815221f70751200ed5` carrying `src` at
  `e968cc0e5` (r1 package + arms-frozen record + deployment pins + host config), harness
  `51c4a169`, pydeps from confirmation root, minimal frozen A5 artefacts (checkpoint stage_s/best
  125 MiB, temperature, p4 arm pin), and `pins-full.json` sha256 `199b9e76…`. The job runs the
  same sidecar binding (`bind_d3c_a5`, record sha `4818c70b…`, composite digest
  `a27ed3f1…`, sidecar port 18088 from `pins-full.json`), verifies size/SHA-256 of every
  transferred model/input inside the sandbox, records the sandbox rebinding, and uses the
  approved image's sklearn-style Python 3.12 env with `pydeps` first as the pilot did.
- **Probe measurements (pending job run; `probe75.py`).** One isolated job, synthetic requests
  only, no task data/campaign: startup time of proposer (`llama-server`, exact argv recorded;
  `--threads 2` matching the 2 granted CPUs) and sidecar (`bind_d3c_a5` + `C.serve`, exact
  argv/env recorded); baseline and peak GPU memory on the assigned card with both services
  loaded and during requests; peak CPU% and RSS of both process trees via `/proc` sampling;
  sequential synthetic chat-completions (3, concurrency 1) and `/forecast` (3, synthetic row)
  latency/throughput plus one concurrent cross-service pair; clean termination of both
  process groups and verification that no own compute apps remain; server executable SHA-256,
  llama CUDA library SHA-256s, image digest, `/opt/r1/VERSIONS.txt`, and input hashes in
  `result.json`/`hashes.json`. Cap: 2 GPU-h actual; job walltime cap 2,400 s (≤0.67 GPU-h);
  GPU-hours used so far 0 until it starts. No retry: if the job is preempted/fails, preserve as
  one attempt and report STOP/barrier; no silent resubmission.
- **Active jobs / other lines.** `-63` healthy and untouched (watcher iteration 54 at
  `01:25:59Z`: 155 complete attempts, 151? attempt_dirs=156, 51 pairs pass, 0 nonpass, 0
  retries, 0 stopped terminals, 9.1354 pair-hours of 243.3131, services alive 2, rc absent).
  `-76`: Codex attempt c base suite finished 01:28:54Z (`67 failed, 6515 passed, 147 skipped`,
  matching prior base); tip suite running; TASL-2 unreachable (SSH timeout from Mac and TASL-7);
  144-campaign stage packet with pins/roster/budget prepared, exact budget conflict flagged
  for Science/Coordinator (144 campaign central 86.15–111.54 GPU-h > 80 GPU-h cap). Full -76
  report follows when attempt c is terminal.
- **Slots/branches.** Report slot reused (`--check-reuse` passed), detached at fetched
  `origin/coord/compute` tip, pushed without force. Zero new worktrees, zero new local
  branches; inherited worker-home local name `compute-20261209-round155` =
  `b787b04b9bc52df53fcedafec55c928a1e639bcf` unchanged (dependencies: live `-63` and
  pre-existing staged/WIP state). Files: `probe75.jdl`, `probe75.py`, `probe75.sh`,
  `submit_evidence.txt`, `SHA256SUMS`.
