# Paper C measurements (a) and (b): joint signing sheet

**Coordinator**, 30 Nov 2026, 05:35 CET, published `main` `e42e2c2c`. Tier D; decides nothing. Under R1-PAPERC-30NOV-DECISIONS (4) both notes come together.

| | (a) incumbent audits | (b) guarded first-accept |
|---|---|---|
| Note (unsigned) | `docs/r1/authorizations/PAPERC_MEASURE_A_AUTHORIZATION_DRAFT_20261130.md` sha256 `77fd3a6d…` | `…_B_AUTHORIZATION_DRAFT_20261130.md` sha256 `2f931a64…`; spec `docs/r1/proposals/PAPERC_MEASURE_B_RUN_SPEC_DRAFT_20261130.json` sha256 `695f6275…` |
| Code pin | `9f8edcc1` (common) | `9f8edcc1` (common) |
| What | Replays sweep-1 memory-mode incumbents: 144 roots, 452 retained edges, 496 unique jobs, 4,960 fresh audit seeds | 12 new guarded-first roots, 20 worker runs and 80 calls per root; proposer `gemma4_31b`, thinking off |
| Where | deepthought CPUs, 16 workers (receipt: CPUs free, ~23 idle after allocation) | workers on deepthought CPUs; proposer on spare Ada card 2 (`GPU-f439cca8…`), output `/ceph` |
| Cost | CPU only | ~4 worker-slot hours for ≤2,520 evaluations + Ada card-2 proposer time |
| Paper B priority | yields if a Paper B job needs deepthought CPUs | yields if G.5, D.3a/D.3b, P.4 or arms need the CPUs or card 2; never preempts |
| Review | joint tier E ACCEPTED (`docs/r1/reviews/PAPERC_MEASURE_JOINT_BINDING_REVIEW_20261130.md`, `7acd61c2…`) | same |

## The open item: (b)'s loopback route from deepthought to the Ada proposer

Receipts on `main`: deepthought→Ada SSH refused (publickey); Ada→deepthought also refused (`compute/20261130-08`); the only working route is a
two-hop forward held by the Compute worker on your Mac (Mac `-L` to Ada + Mac `-R` to deepthought), tested once with the proposer digest.

| Option | What | Assessment |
|---|---|---|
| **R1 (recommended)** | Accept the Mac two-hop for this development run. Compute keeps the Mac awake for the run (`caffeinate`), rechecks both listeners, owner, lease and digest at dispatch and after any reconnect; a lost forward is an infrastructure re-attempt of the root (no evidence lost, nothing counted) | No new credential; (b) is development evidence; the run is short (hours) |
| R2 | Authorize a restricted credential: a dedicated key used only for a port-forward from deepthought to Ada `127.0.0.1:18095` (forced no-pty, `permitopen`), installed by you | More robust; adds a credential on the Ada account — your call, and you would install it yourself |
| R3 | Sign (a) now, defer (b) | (a) is CPU only and needs no route |

## After the signature (Level 1, coordinator + Compute)

Publish `paperc_measure_a_20261127.md` / `paperc_measure_b_20261127.md` with `approved: true`, the seed-registry extension and the launch rows
R1-PAPERC-MEASURE-A-LAUNCH / -B-LAUNCH; Compute launches (a) when deepthought CPUs are free of Paper B demand, and (b) when card 2 and CPUs are free.

## The reply that signs

> 签 Paper C (a)(b)，(b) 线路 R1（Mac 两跳，本次开发运行）

Other choices: "(b) 线路 R2" or "只签 (a)，(b) 暂缓".
