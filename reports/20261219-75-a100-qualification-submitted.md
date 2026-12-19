# compute/20261219-75 addenda 18/19 — §4F A100 qualification job submitted (760391.0); pre-specification published before measurement

- **Task ID / base.** `compute/20261219-75` addenda 18–19 (tier 2 engineering qualification).
  Fetched `origin/coord/coordinator` `e7961fe1a`; `origin/main`
  `d4f06c705067cbaa4ac9065ef2af6444ad79fc75`; base `origin/coord/compute`
  `01d8680c8445b2625fb81ddf13818e5f0bf7c28a`. Pause/holder checked first: `PAUSED` absent;
  holder `76a2b79d-65d0-4c04-a0d3-d6927049c233` pane `%40` live; queue RUNNING. **-63 untouched**;
  no D.3c work; no §4A/§4F file, pair, root, service or charge touched.
- **Pre-specification (before any measurement):** published `01d8680c8`
  `reports/20261219-75-a100-qualification/prespec.md` sha256
  `c7a2fdab17cc4530c8e3121d8889d2f1a85068ae836444c37651a20b6315ca0c` and fixed cleared fixture
  `replay_fixture.json` sha256
  `4c6a0eb4dd24fa5cc23c8e7ae844dd1c69a8a89f548b45688f51e23643bdb3a0`; its SHA256SUMS verifies.
- **Job submitted once, journalled first.** Journal `intent`
  (`2026-12-19T02:14:20Z`, task `compute/20261219-75`, host `c03-001-175.gridka.de`, kind
  `htcondor`, key `pbc-20261219-75-a100-qual`) then `submitted` (`2026-12-19T02:14:30Z`) with
  **job `760391.0`** (HTCondor cluster 760391, submitted from deepthought; job ad status Idle at
  inspection). Stable key in job ad `+ProbeName="pbc-20261219-75-a100-qual"`; submit dir
  `/tmp/pbc-75-check-WePzKD/eng-qual`; log
  `pbc-20261219-75-a100-qual.log`; output `receipt/`. One attempt; `max_retries=0`;
  `periodic_hold` fails closed on restart/attempt/budget; target requirement
  `TARGET.Machine=="c03-001-175.gridka.de"`, `GPUs_DeviceName=="NVIDIA A100-PCIE-40GB"`, 1 GPU,
  2 CPUs, 65,536 MB, 90,000,000 KB disk, wall 2,400 s. Free slot was verified `slot1@c03-001-175`
  Unclaimed A100-PCIE-40GB (4 CPUs, 529,456 MB, 2,731,720,260 KB) immediately before submission;
  dry-run (`condor_submit -dry-run`) passed and `condor_q` showed no real job before this submit.
- **Fixed configuration/inputs.** Same A100 image
  `ghcr.io/dowlingwong/r1-htc-gpu@sha256:49dd9900e0bbb004fe1f45573583cf0cffeb9fe3d98f0ef6d3aa16fb4fe75949`,
  llama.cpp multiarch `620d2225c`, bundle v3 `39369bf0…` (`support.tar` sha256
  `39369bf03a4c28254bb5204f7194bdfbdddb73d2a0a9e20b317647b6ef20f159`), Gemma GGUF
  `2959c1b0…`, A5 composite `a27ed3f1…`. Transferred job files: `replay75.py` sha256 `22bd1eb2b188db062b85900478ba074209e4791960555cf17fe2021984a8cc92` (see `files.sha256`), `sidecar_qual.py` sha256 `edd8216019b00b5f5623c4904fe4133da800f42e1e0a9ecd2875ee6219eb2623`, `replay_fixture.json` sha256 `4c6a0eb4dd24fa5cc23c8e7ae844dd1c69a8a89f548b45688f51e23643bdb3a0`, `checks.sha256`,
  `replay75.sh`, model files; `checks.sha256` verified on submit host.
- **What the job does.** Runs the pre-specified cleared replay: isolated proposer-only, isolated
  sidecar-only, co-resident proposer→sidecar and sidecar→proposer orders, 8 cleared uncached T0
  prompts each, sidecar requests with cleared DecisionPrompt state/proposal, one concurrent
  request pair, instrumented sidecar module/kernel placement + torch profiler, proposer response
  matching, forecast tolerances `max_abs≤1e-5`/`L1≤1e-4`, both arm orders K,P,L,X and X,L,P,K with
  bit-identical decision/ledger check, clean termination/GPU return/accounting. No fallback, no
  paid calls, no task outcome read.
- **Budget.** §4F engineering spent before this job 1,107 s = 0.3075 GPU-h of 2.0; remaining
  1.6925 GPU-h (6,093 s). This job reserves at most 2,400 s = 0.6667 GPU-h (fits within remaining,
  leaving ≥1.0258 GPU-h); actual charge will be reported from HTCondor history after terminal.
  No automatic retry; if it FAILs the record is preserved and no resubmission without decision.
- **Active `-63` preserved:** untouched; no audit, no outcome read. TASL-2 still unreachable
  (TCP timeout at 02:15Z); TASL-7 reachable; **-76 addendum 8** corrected stage record delivered
  earlier at `1911ca870` and accepted in Coordinator STATE at 03:06.
- **Next.** Monitor `760391.0` to terminal, collect `receipt/` and `result.json`, verify PASS/FAIL,
  sidecar placement/profiler, proposer/forecast/ledger checks, actual charge, compute `c` and
  `N = 7 × min(52, floor(260/(30.8c)))`, publish evidence and hashes. If long-running, this ID is
  the only active qualification job; do not duplicate it.
