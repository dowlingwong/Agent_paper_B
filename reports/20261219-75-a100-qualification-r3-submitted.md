# compute/20261219-75 addendum 22 r3 — one §4F A100 qualification job submitted (HTCondor 760395.0)

- **Task ID / base.** `compute/20261219-75` addendum 22 (tier 2 engineering qualification, r3).
  Fetched `origin/coord/coordinator` `794f42947aeea3d2d773736b5b4e34266cd282e0`;
  `origin/main` `d0316a5dd1cbead975cd552d2329b797bb1bf91a`; base `origin/coord/compute`
  `5c97b5636a21897cedf8ac5cfa4532001833a8fe`; pre-spec commit
  `0d68c4891023cd8bf73df812c99e429b90108e52`. **Pause/holder checked first:** local `PAUSED`
  absent; `ENABLED` = `76a2b79d-65d0-4c04-a0d3-d6927049c233`; fetched `COORDINATOR` names the
  same holder; tmux pane `%40` live (`claude`); queue RUNNING. **-63 first and untouched:** Mac
  continuation relay alive; latest `SHARED_VERIFIED` 03:31:59Z files=87 for
  `openml_breast_w__s11100063`; no §4A/§4F/D.3c file, pair, root, service, lease or charge
  touched. Other users' deepthought HTCondor jobs 760393/760394 (Paper A `pa49` dev runs) were
  inspected read-only and left alone; `condor_q -submitter dwong` had no own job before submit.
- **Pre-specification and CPU checks (before GPU submission).** Published `0d68c4891`:
  `reports/20261219-75-a100-qualification-r3-prespec.md` and directory
  `reports/20261219-75-a100-qualification-r3/` (SHA256SUMS). Frozen production-builder fixture
  `replay_fixture.json` sha256
  `0048b8843eb88589407cbd6b066b289943eac87c0215ab0c7646e280a99e2cc4` (8 rows seeded
  `20261219`, 2/node; production `serialize_view` states 188–450 tokens, max 450 ≤ 1,024,
  `history_dropped=0`; manager prompts separate).
  CPU preflight `preflight.json` sha256
  `21e508736bfad9beb4f81591a223d6b36c9de8c2b902fac9dbfa22815b42e5e4`: **PASS** (all 8
  production states rebuilt exactly, tokenizer file digests match, input digests match, all
  ≤1,024). CPU client/serving stub `cpu_stub_test.out` sha256
  `977bca214d627db0f3ddfe057be2b15130dbac16795eed6bd6cde39797da4974`: **PASS** (8 sequential
  + 2 concurrent, placement profiler main-thread/closed before serve, non-200 NonContextOverflow
  and ContextOverflow fallback cases recorded with status/body/exception chain, A1 fallback,
  no retry; 1/8 > 1 % STOP explicit).
- **Job submitted once, journalled first.** Journal `intent` `2026-12-19T03:35:07Z` then
  `submitted` `2026-12-19T03:35:15Z` with **job `760395.0`** (cluster 760395, submitted from
  deepthought `03:35:13Z`), key `pbc-20261219-75-a100-qual-r3`, host
  `c03-001-175.gridka.de`, kind `htcondor`; remote_id
  `htcondor:760395.0;host=c03-001-175.gridka.de;key=pbc-20261219-75-a100-qual-r3;log=/tmp/pbc-75-check-WePzKD/eng-qual-r3/pbc-20261219-75-a100-qual-r3.log`.
  Verified job ad: `JobStatus=1`, `RemoteHost=undefined`, `ProbeName=pbc-20261219-75-a100-qual-r3`,
  `RequestCpus=2`, `RequestGPUs=1`, `NumJobStarts=0`, image digest
  `ghcr.io/dowlingwong/r1-htc-gpu@sha256:49dd9900e0bbb004fe1f45573583cf0cffeb9fe3d98f0ef6d3aa16fb4fe75949`.
  Submit dir `/tmp/pbc-75-check-WePzKD/eng-qual-r3`; output `receipt/`; one attempt,
  `max_retries=0`, periodic hold on restart/attempt/budget.
- **Pre-submit match (03:34Z).** Unclaimed slot `slot1@c03-001-175.gridka.de`: 4 CPUs, 2
  `NVIDIA A100-PCIE-40GB`, 529,456 MB memory, 2,731,720,260 KB disk, X86_64/LINUX,
  HasContainer/HasDockerURL/HasFileTransfer true; `condor_submit -dry-run dry.ad - <
  replay75.jdl` rc=0 (`Requirements` includes machine/A100/Arch/OpSys/container/disk/memory/
  cpus/file-transfer); `condor_q -submitter dwong` empty; fresh directory had no `receipt/`.
- **Frozen job inputs (sha256 verified on submit host).** `replay75.py`
  `41682f96c1e4d90a6d205237889f796568c8d5901208bea3a56d87df9c79a84c`; `sidecar_qual.py`
  `fb5d73675cc1dabe60bc95335e6b832392558e0d75110f237d2ec0dd20d6aa39`; `replay_fixture.json`
  `0048b8843eb88589407cbd6b066b289943eac87c0215ab0c7646e280a99e2cc4`; `replay75.sh`
  `8a9a77073da481795b12288d8c2355435da758677ec569554949e10d36a6462b`; `replay75.jdl`
  `b3a315e9fbd2af297a754d814efce898ad2fc4d8ea8feec2ed16ed158ca2353e`; `checks.sha256`
  and `files.sha256` verify; `support.tar` (bundle v3)
  `39369bf03a4c28254bb5204f7194bdfbdddb73d2a0a9e20b317647b6ef20f159` (3,871 members).
  Model inputs present with pinned sizes: Gemma GGUF 19,598,489,952 B; Qwen shards
  5,329,398,712 B + 3,990,429,344 B; in-job hash verification remains binding.
- **Budget.** §4F engineering spent 1,989 s = 0.5525 GPU-h of 2.0; remaining **5,211 s =
  1.4475 GPU-h**. This job reserves ≤2,400 s = 0.6667 GPU-h, leaving ≥2,811 s; actual charge
  will be booked from HTCondor history after terminal. No automatic retry; a FAIL is recorded
  and not retried.
- **What the job does.** Full addendum 18–19/22 scope: isolated proposer, isolated sidecar,
  co-resident proposer→sidecar and sidecar→proposer orders, 8 uncached cleared manager prompts
  + 8 production-state/proposal sidecar calls each, one concurrent request pair, sidecar
  placement check (module/parameter devices + main-thread closed profiler), proposer response
  matching, sidecar forecast tolerances, both arm orders K,P,L,X and X,L,P,K bit-identical
  decision/ledger check, fallback accounting (non-200 production A1 fallback, >1 % FAILS),
  clean termination/GPU return, representative timing and startup; staging_s added from the
  HTCondor transfer log in the terminal report to compute `c` and `N`.
- **What decided alone.** Host/card/slot choice within the fixed configuration; one submission
  under addendum 22; no other work touched.
- **Next action.** Monitor `760395.0` to terminal (≤60 s polling), collect `receipt/` and
  evidence (HTTP status/body/exception chains, placement, proposer/forecast/ledger checks,
  fallback summary, timing, charge), verify slot/GPU release, publish PASS/FAIL with hashes,
  compute `c` and `N = 7×min(52, floor(260/(30.8c)))`. This ID is the only active -75 job; do
  not duplicate or resubmit. `-76` waits for Local -79 re-check; `-77` pilot waits for Local
  -78 delivery, Science ACCEPT and PLAN; `-68` parked; `-69` add. 7 delivered; old STOPs kept.
- **Slot / branches / inherited name.** Report slot
  `/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-report-round-close-z-20261215T204536Z`
  reused clean/detached at `0d68c4891` after `worktree_budget.py --check-reuse`; zero new
  worktrees and zero local branches created; pushed `HEAD:refs/heads/coord/compute` without
  force. Inherited worker-home local name `compute-20261209-round155` =
  `b787b04b9bc52df53fcedafec55c928a1e639bcf` unchanged (pre-existing staged/WIP preserved;
  dependencies: live `-63` and that state; Coordinator collection after acceptance).
