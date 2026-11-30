# local/20261130-17 — P.4 phase 2: the formal data path, per-suite evidence logging and the label-free preflight spec (work that does not wait for G.5)

**Priority: first for Local** (author, 30 Nov: Local prioritizes Paper B's P.4 phase-2 formal data path and label-free preflight preparation).
Basis: `docs/r1/authorizations/TRACKP_P4_PHASE2_A5_AUTHORIZATION_DRAFT_20261130.md` (`main` `0b5b4b04`), steps 1, 4 and "Ada capacity and second guard".
Do now, without any T1 label: (1) **formal data path** — the reviewed caller that builds phase-2 SFT bytes from the released T1 train/dev and the two T0
sources (pooled T0 incl. sweep 1; sweep-2-only T0), with `trackp_prompt_t1/1` and the bounded diff excerpt, PRE-SPLIT assignment, memory/duplicate-weight
semantics, PRE-DUP dev eligibility, sd-matched T1 targets; it must refuse until R1-T1-LABELS-UNSEAL's receipt exists and bind its digest; test with synthetic
T1-shaped fixtures and the published T0 sources; uses the second guard (fix 2: each `sft-data` call fetches published `main`). (2) **P4 per-suite prerequisite
(step 4)** — the evidence caller emits per suite and aggregate: train/dev counts, RPS skill, NLL, ECE (all-bins, top-1), PIT, interval-width ratio,
missingness, selection/calibration provenance, with fold/node/source/tier/variant/arm/LR/seed; synthetic positive and refusal fixtures. (3) **Label-free
preflight spec** for `phase2_second_guard_preflight_sha256`: the exact production-path command on a leased Ada card, what it reads (no label), what it
proves, its receipt fields — so Compute can run it as soon as the code is merged. (4) the planning roster and `P4_gpu_hours` estimate.
Code: full suite base vs merge, tier-E review. Report per item on `coord/local`.
