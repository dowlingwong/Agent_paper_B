# local/20261130-13 — Paper C (a) and (b): complete both authorization notes for one joint signature (supersedes the scope of local/20261130-09; author 30 Nov, PLAN row R1-PAPERC-30NOV-DECISIONS once published)

Author decision (30 Nov): "(b) 按 gemma4_31b、thinking off 绑定，资源给 Paper B 让位。两份授权稿补齐并审阅后一起发我签".
(a) Fill the operator values from `compute/20261130-03` (on `main`): `runtime_sha256 fdf2fbf33f68af9ddb8eda3af01bf62154168e2c7cf42f6a1ba4de3a4f0e624f`,
`workers 16` on deepthought — and state that (a) yields to Paper B on deepthought (it does not start while a Paper B job needs those CPUs; name the check).
(b) Bind the run spec and fill `spec_sha256`: proposer `gemma4_31b`, thinking off, the 12-root roster, 20-run / 80-call caps per root, seeds checked
against every reserved namespace, outputs. Host route that **does not displace Paper B** (G.5, D.3a/D.3b, P.4, arms): name it and the yield rule (e.g. an
Ada card or GridKa A100 only while no Paper B job is queued for it; never preempting). Fill everything except `signed_by`; render both notes at one
`paper_commit`; tier-E review of both together; `approved: false`. Report on `coord/local`; the coordinator sends both to the author together.
Priority: after `local/20261130-12` (D.3b A5 wiring, critical path); before `-02`-style desk work.
