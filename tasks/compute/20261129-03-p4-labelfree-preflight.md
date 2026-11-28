# compute/20261129-03 — P.4 label-free preflight on the production path (after local's guard fix is reviewed)

PLAN **R1-P4-GUARD-FIX** (3). When `local/20261129-02` reports the fix reviewed (tier E, full suite), run on Ada (empty card, per-card lease, `zli538`
route) the P.4 phase-1 launch path from a checkout of the fixed code **up to, not including, any label read**: identity, clone, `uv` freeze, staging
(harness, table, release, weights), and the published-authority check with the current `main` (it must pass for PLAN.md and still refuse a mutated label
authority file in a scratch copy). No SFT step, no label read, no GPU training. Record + review. Do not resubmit P.4 under the old spec (`0b465954`).
Then local re-pins the spec to the fixed code commit, you sign it with the project key (`~/.config/r1-signing/`, R1-P4-SIGNING-KEY), local amends the
note's pin, and the coordinator publishes both once.
