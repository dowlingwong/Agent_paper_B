# compute/20261219-75 addenda 18/19 — §4F A100 qualification and c: pre-specification before measurement

- **Task ID / base.** `compute/20261219-75` addenda 18–19 (tier 2 engineering; no submission yet in
  this pre-spec step). Fetched `origin/coord/coordinator` `e7961fe1a`; `origin/main`
  `d4f06c705067cbaa4ac9065ef2af6444ad79fc75`; base `origin/coord/compute`
  `1911ca870c44419b01b322a00a95fdc62bcb9366`. Pause/holder checked first: `PAUSED` absent;
  holder `76a2b79d-65d0-4c04-a0d3-d6927049c233` pane `%40` live; queue RUNNING. **-63 untouched**;
  no D.3c work; no submission, lease, GPU work or protected read by this pre-spec deliverable.
- **Pre-specification delivered before any measurement** under
  `reports/20261219-75-a100-qualification/prespec.md`
  (sha256 `c7a2fdab17cc4530c8e3121d8889d2f1a85068ae836444c37651a20b6315ca0c`) with fixed cleared
  replay fixture `reports/20261219-75-a100-qualification/replay_fixture.json`
  (sha256 `4c6a0eb4dd24fa5cc23c8e7ae844dd1c69a8a89f548b45688f51e23643bdb3a0`) and
  `SHA256SUMS`.
- **Fixed configuration and budget.** TOpAS `c03-001-175`, `A100-PCIE-40GB`, image
  `ghcr.io/dowlingwong/r1-htc-gpu@sha256:49dd9900e0bbb004fe1f45573583cf0cffeb9fe3d98f0ef6d3aa16fb4fe75949`,
  multiarch llama.cpp `620d2225c`, bundle v3 `39369bf0…`, Gemma GGUF `2959c1b0…`, A5 composite
  `a27ed3f1…`; **1.6925 GPU-h (6,093 s) remaining** of the 2 GPU-h §4F engineering cap after
  attempts a+b+c (1,107 s = 0.3075 GPU-h); no H200/A100 mixing.
- **Workloads/weights/overheads/tolerances/rules fixed.** 8 cleared T0 manager prompts from
  `sweep2/s2_c3_inputs/prompts.jsonl` (sha `70872a77…`; sorted-length quantile selection 0,7,14,
  21,28,35,42,49; 2,301–3,765 chars, uncached, real `manager_proposal/v1`, temperature 0.2,
  thinking off, max_tokens 4096, cleared seed law); real sidecar `/forecast` calls with cleared
  `DecisionPrompt` state/proposal; representative T0 campaign = 20 manager calls, 20 worker runs,
  32.27698792645242 s cleared worker time (D3 smoke A0 summary), 6 sidecar forecasts per K/P
  campaign (rounded from D3c smoke 47/8) and 0 for L/X; arm weights K/P/L/X = 0.25 each; chargeable
  overheads = (staging + proposer startup + sidecar startup)/4 per campaign; c formula fixed in
  prespec. Tolerances fixed: exact proposer token counts + content digest; sidecar probabilities
  max abs diff ≤1e-5, L1 ≤1e-4, same argmax, same pinned digest/version, no fallback; per-arm
  isolated vs co-resident discrete decisions and ledger SHA-256 bit-identical; service teardown,
  GPU baseline return and accounting checks. Sidecar module/kernel device placement recorded via
  device checks + `torch.profiler`, not only log warnings; no tuning or build switch. Both orders
  K,P,L,X and reverse; isolated (single service) vs co-resident (both services, both service start
  orders) plus one concurrent request pair.
- **Next action.** Implement the replay job on the fixed configuration, run local/dry-run checks,
  journal `intent` with a stable key, submit one bounded attempt within the 1.6925 GPU-h balance,
  and report job ID/slot/image/input hashes/argv immediately. No job ID yet for addendum 18.
