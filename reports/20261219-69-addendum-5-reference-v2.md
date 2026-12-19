# compute/20261219-69 addendum 5 — reference v2 for the C reproduction stage (tier 1, Mac CPU)

- **Task ID.** `compute/20261219-69` addendum 5 (P1, tier 1, Mac CPU only; Paper C reference
  outputs), card on `origin/coord/coordinator` `d721094c31b99fad7f70acfb9cc35d3db7898d44`.
  SPEC v2 `reports/20261219-c-repro-stage/SPEC.md` (sha256
  `6dc80eef6ce2c537eb604a9592037b0667c590b2695f585fa8bb686022b9d04f`, coordinator commit
  `cac98899edf63a49b98a8b6c242907a9b1b4d5d7`). Inputs from `origin/main`
  `66f9a4c13ce53e0a57d1a4552a00bd1eab09eb91` only; released pins re-hashed against
  `pins_sha256.txt`. Addendum 6 (02:08 CET) was obeyed: the last local process finished
  cleanly (exit 0), no further rerun loop, and this status is committed before going to
  `-75` submit and `-76` in parallel.
- **Result.** Reference v2 is **DONE** and complete for SPEC v2 §7.3; **no previously
  published value changed**. `reference_outputs_v2.json` (schema `paperc_repro_v1`, 730,871
  bytes) sha256
  **`d272ce3d4469125264d8b04e6bfd638965f478b0fbddb77b7d5cd1a77ab75868`**; script
  `make_reference_v2.py` sha256
  **`56149d46cb7c3ff04ef60b5c5ee22de3813b96d75e4f4abd670a3b0900e81830`**; run log
  `run_log.txt` sha256 `15da1fe207c3853ede67f49da1a2542342b046c17287241a8bd9954aa8ed1451`;
  verification `v2_verification.json` sha256
  `96a6e956b09988c0eebc8463b1adde166be2f000561626aa7a1f3309aa943247`; file hashes in
  `SHA256SUMS`.
- **What was completed (missing SPEC v2 §7.3 fields).** For every level
  (`none`, `weak`, `current`, `strong`, `disclosure`), rule (`full`, `observable`,
  `fitted`) and group (`all`, `single`, `opposing`, `null`): immediate (`m=0`) and terminal
  (`q_t=0`) tie counts/masses and `C_t=0` cancellation-cell breakdowns (counts, masses,
  switches, gains, identities; 40 cancellation profile-budget cells). For every level and
  group: fitted per-seed (32) `G, B, H, M` and integer counts (B, H, M, neutral,
  other_agree, agree, switch, raw, immediate_ties, terminal_ties), the 32-seed means and the
  derived interval for the fitted mean of G (`mean ± t_{0.975,31}·sd/√32`, sd divisor 31,
  t = `2.03951344639641` to 15 significant digits, reported to 12 significant digits).
  `missing_spec_fields` is now empty. Structure is v1 plus the new fields; exact rationals
  are `p/q` strings; ratios `"undefined"` where denominator ≤ 0.
- **Previously published values unchanged (required).** Recomputed all v1 group stats and
  re-checked all 2,612 values against reference v1/results: **0 mismatches**. Recursive
  preservation check over `reference_outputs_v1.json` (sha256 `4f41ebd41b2bbe94b9aab12f2f0434e6d247ba294c52e6e149b1116f7707a04d`,
  commit `10d9b4a3f`): **4,259 leaf values preserved, 0 changed** (only the explicitly
  completed null `ties`/`cancellations` placeholders and metadata are new). Identities
  `G = B − H` and `G_full − G = H + M` and `mass_sum_check` are exactly 0 at every
  level/rule/group; 128 fit digests verified; 272,000 recommendations match
  `predictions.jsonl` with 0 mismatches; cells per level 314,500; total mass 1; group masses
  12/37, 24/37, 1/37; H3 toy average of world-wise maxima 7/60 and pooled maximum 0.
- **Observable rule (§3).** Unchanged from `design_69_add3.py`: posterior over all 37
  worlds with cue-likelihood weights, no hidden profile/group input, strict `> 0` (discard
  on zero); disclosure gives the oracle the profile (`observable = full`) while the learner
  retains the strong (ρ=1) noisy cues.
- **`-63` preserved (P0 first).** No stop and no wake; nothing restarted or touched.
  Rechecked at `2026-12-19T01:12Z`: watcher line `2026-12-19T01:05:57Z` iteration 52:
  `complete_attempts=150`, `attempt_dirs=151`, `pair_checks_pass=50`,
  `pair_checks_nonpass=0`, `retried_arms=0`, `stopped_terminals=0`,
  `last_verified_campaign=openml_breast_w__s11100050`, `pair_hours_used=8.801640475061205`
  of `243.313125`, `return_code=null`, `services_alive=2`; continuation rc file absent;
  deepthought2 tmux `pbc-20261218-63c-continuation` (PID 2646823),
  `pbc-20261218-63c-watch-2` (PID 2664232), `pbc-a4c-anchor-2` (PID 2633041); Mac relay
  `pbc-20261218-63c-relay` (PID 77734), latest line `2026-12-19T01:06:12Z SHARED_VERIFIED
  files=74 list_sha256=e5fdbe89bd7030630ba02a795e9df10f00e78abad53649eb6e5bf02096c9b6b4
  attempt=1`. Live handoff `reports/20261218-63-a4-confirmation-handoff.md` updated to this
  state in the same commit; no audit started; no outcome value opened.
- **Running the reference.** Final local run job `bash-dafd78d4d3cb4675` completed exit 0;
  command `python3 -B make_reference_v2.py`; Python 3.14.5 on the Mac CPU; 192.4 CPU-s
  process time (195.9 s wall). Earlier local script-development invocations failed before
  producing any accepted output (dict-key bug, B/H/M mass double-count caught by the v1
  reconciliation, two metadata/serialization preservation-check bugs, and a Path JSON-log
  bug after the JSON was written); none was published and no remote job or other data source
  was used. No B GPU or B host CPU used; no new data collection.
- **Slots, branches and inherited temporary name.** Reused released report slot
  `/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-report-round-close-z-20261215T204536Z`,
  clean detached at fetched `origin/coord/compute` tip
  `a74b41e45e7533803fd17663460246b639e7a440`; `tools/worktree_budget.py --check-reuse`
  passed immediately before reuse; pushed from detached HEAD to
  `HEAD:refs/heads/coord/compute` without force. **Zero new worktrees, zero new local
  branches.** Shared counts unchanged: worktrees **321/32** (inherited excess, additions
  frozen, reserve from 24), local branches **24/20** (inherited over-limit; Compute created
  none). No prune/delete/detach of another worker. **Inherited temporary local name (not
  released):** worker home `/Users/wongdowling/Documents/agent_paper_B-workers/compute`
  remains on inherited local branch `compute-20261209-round155` at full SHA
  `b787b04b9bc52df53fcedafec55c928a1e639bcf` with pre-existing staged/WIP changes preserved;
  remaining dependencies for Coordinator collection after acceptance: live `-63` and the
  pre-existing worker-home staged/WIP state; no code branch delivered by this task.
- **Tests / tier / next.** Tier 1 development reference (Mac CPU). Verification built into
  the script and `v2_verification.json`: 2,612 v1 values recomputed equal, 4,259 v1 leaf
  values unchanged, all required fields present for 5 levels × 3 rules × 4 groups, 32
  per-seed values per group, integer per-seed counts, t interval to SPEC v2 §4. No science
  review, technical acceptance or author signature requested for this tier 1 reference and
  no full suite (no repository code changed). Per addendum 6, **next: submit `-75` (H200
  single-card dual-service test) first and report its submit ID, and start `-76` (D.3c Linux
  repair/qualification + TASL-2 check, Codex branch `e5f6413b9`, avoiding TASL-7 GPU 0 and
  CPUs 4–7 held by Codex `-77`)**; `-69` addendum 5 resumes only after `-75` is submitted
  and `-76` is running. `-68` remains parked/blocked.
