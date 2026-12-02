# compute/20261202-08 — E2 a03 same-host preflight on deepthought2 (R1-PAPERC-E2-A03-DEEPTHOUGHT2; supersedes `compute/20261202-07`)

With synthetic inputs only: verify an available, **exclusively leased L40S** on deepthought2; the Gemma 4 31B Q4 GGUF digest and the same inference
settings (thinking off, `cache_prompt=false`, context, cache types, seed behaviour); the server build and libraries; a **real local model reply** on
`127.0.0.1:18095`; watcher admission and revocation; the original CPU affinity and load requirements **while both components run**. Record PASS or STOP
with captures; review; report on `coord/compute`. **Yield to Paper B** (G.5 first each round; short rounds; metadata-only reports). No pilot job.
