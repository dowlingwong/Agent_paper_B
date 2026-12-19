# compute/20261219-75 addendum 23 r4 — one §4F A100 qualification attempt submitted (HTCondor 760398.0)

- **Task ID / base.** `compute/20261219-75` addendum 23 (r4; tier 2 engineering qualification).
  Fetched `origin/coord/coordinator` `ea1f814168cd1941aa0039dd2500f7c2088efa93`;
  `origin/main` `d0316a5dd1cbead975cd552d2329b797bb1bf91a`; base `origin/coord/compute`
  `0df6a99e87a1f27d70ec7b9124cb01616ca93fa8` (addendum 23 rehearsal report).
  **Pause/holder checked first:** local `PAUSED` absent; `ENABLED` =
  `76a2b79d-65d0-4c04-a0d3-d6927049c233`; fetched `COORDINATOR` names the same holder; tmux
  pane `%40` live (`claude`); queue RUNNING. **-63 untouched and healthy:** watcher iteration
  69 at `03:56:12Z` (194 complete attempts/195 dirs, 64 pair checks pass, 0 nonpass, 0 retried,
  0 stopped, `pair_hours_used=11.639105404151811` of 243.313125, services alive 2,
  `return_code=null`); Mac relay `03:58:56Z SHARED_VERIFIED files=89 attempt=1` campaign
  `openml_breast_w__s11100065`. No §4A/§4F/D.3c file, pair, root, service, charge, lease or
  protected read touched.

## Submission (once; journalled first)

- **Journal:** `intent` `2026-12-19T04:06:39Z`; `submitted` `2026-12-19T04:06:48Z`, key
  `pbc-20261219-75-a100-qual-r4`, host `c03-001-175.gridka.de`, kind `htcondor`, remote_id
  `htcondor:760398.0;host=c03-001-175.gridka.de;key=pbc-20261219-75-a100-qual-r4;log=/tmp/pbc-75-check-WePzKD/eng-qual-r4/pbc-20261219-75-a100-qual-r4.log`.
- **Job:** **760398.0** submitted once from deepthought `04:06:45Z` (`condor_submit replay75.jdl`,
  rc 0); verified `JobStatus=1`, `RemoteHost=undefined`, `NumJobStarts=0`, `ProbeName=
  pbc-20261219-75-a100-qual-r4`, `RequestCpus=2`, `RequestGPUs=1`, container image
  `docker://ghcr.io/dowlingwong/r1-htc-gpu@sha256:49dd9900e0bbb004fe1f45573583cf0cffeb9fe3d98f0ef6d3aa16fb4fe75949`.
  Staging dir `/tmp/pbc-75-check-WePzKD/eng-qual-r4`; output `receipt/`; `max_retries=0`;
  periodic hold on restart/attempt/budget; one attempt only.
- **Pre-submit live checks (04:05–04:06Z).** Own `condor_q -submitter dwong` empty before
  submit; other users untouched. Raw slot `slot1@c03-001-175.gridka.de`: `State=Unclaimed`,
  `Activity=Idle`, `Cpus=4`, `GPUs=2`, `GPUs_DeviceName="NVIDIA A100-PCIE-40GB"`,
  `Memory=529456`, `Disk=2731720260`, `Arch=X86_64`, `OpSys=LINUX`,
  `HasContainer/HasDockerURL/HasFileTransfer=true`; Start expression with RequestCPUs=2,
  RequestGPUs=1, RequestMemory=65536, +RemoteJob=true evaluates true. `condor_submit -dry-run`
  rc 0 gives Cmd `/tmp/pbc-75-check-WePzKD/eng-qual-r4/replay75.sh`, UserLog/ProbeName r4,
  requirement conjunction identical to r3.
- **Hashes verified on submit host.** `replay75.py` `d0aa7e6ce067cce1fba8c0cfef7200cdd1f1d7d3dcc73e23e39f7478f5961f79`;
  `sidecar_qual.py` `fb5d73675cc1dabe60bc95335e6b832392558e0d75110f237d2ec0dd20d6aa39`;
  `replay_fixture.json` `0048b8843eb88589407cbd6b066b289943eac87c0215ab0c7646e280a99e2cc4`;
  `replay75.sh` `8a9a77073da481795b12288d8c2355435da758677ec569554949e10d36a6462b`;
  `replay75.jdl` `9e0d11388f32650c8d6d8dcc8cf50d7a1dc54fb9bc5e80b5daae80607223aab4`;
  `support.tar` (bundle v3) `39369bf03a4c28254bb5204f7194bdfbdddb73d2a0a9e20b317647b6ef20f159`
  (3,871 members, `tar -tf | wc -l` = 3871); `checks.sha256`/`files.sha256` verify; model
  inputs present with pinned sizes (Gemma 19,598,489,952 B; Qwen shards 5,329,398,712 B +
  3,990,429,344 B; in-job hash verification remains binding).
- **Probe fix and rehearsal basis.** Addendum 23 report
  `reports/20261219-75-addendum-23-rehearsal.md` (commit `0df6a99e8`): probe socket now sets
  `SO_REUSEADDR`; full-sequence CPU rehearsal of this exact `replay75.py` PASS (phases,
  fixed-port stop/restart, matching, 16/16 decision/ledger checks, timing calculation); separate
  injected non-200 run FAILed correctly with fallback counted and no retry. Evidence dir has 55
  files, `SHA256SUMS` sha256 `4057f9e013f0e111dbfca8073f1e4165f7639e6261036df747ed18699300daa2`.

## Budget and next

- §4F engineering: spent 2,411 s = 0.6697222 GPU-h of 2.0; remaining **4,789 s =
  1.3302778 GPU-h**. Job reserves ≤2,400 s = 0.6667 GPU-h (leaves ≥2,389 s); actual charge
  booked in full after terminal. A FAIL is not retried.
- **Next:** monitor `760398.0` to terminal (≤60 s polling when active), collect `receipt/` and
  every log (result.json, STOP/exit, placements, service logs, monitor, HTCondor user log),
  verify slot/GPU release and charge, publish PASS/FAIL with hashes and c/N from the real
  measurement. This ID is the only active -75 job; do not duplicate.
- **Slot / branches / inherited name.** Report slot
  `/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-report-round-close-z-20261215T204536Z`
  detached at `0df6a99e8`; zero new worktrees and zero local branches created; pushed
  `HEAD:refs/heads/coord/compute` without force. Inherited worker-home local name
  `compute-20261209-round155` = `b787b04b9bc52df53fcedafec55c928a1e639bcf` unchanged (pre-existing
  staged/WIP preserved; dependencies: live `-63` and that state; Coordinator collection after
  acceptance). Submission evidence at `reports/20261219-75-addendum-23-r4-submitted/` (`SHA256SUMS`
  sha256 `60f4ce4c1da5f7721c1a9849f4f233bea3533d0e4407b6f77ab28aae9cee5eba`).
