# compute/20261219-69 — P1 · Paper C: signal reliability in five levels — a very small CPU design (tier 1, design)

for: compute · written 01:05 CET 19 Dec · after -67, same boundary.

Same rules as compute -67 (author decision relayed 19 Dec): -63 first and unchanged; Mac CPU (or an idle CPU outside deepthought2/deepthought) only; no B resource; released or permitted development records or theory only; no new collection; canonical, runbook §4I, PLAN and C outline/LaTeX are Codex's.

Design (and, if it fits in minutes of Mac CPU on the synthetic oracle_v3 setting, run) a minimal experiment where the signal's reliability takes five levels: **none, weak, current, strong, omniscient**. Define each level precisely (e.g. noise added to the visible features or to the label channel), the prediction to be checked (net gain rising monotonically from the frozen-policy level to the known-environment bound), number of instances, seeds, and CPU time measured on one pilot instance. Report the design; anything beyond theory/permitted development goes to Science through me.

## Addendum 1 · 01:11 CET 19 Dec · correct the prediction (now §4I on research main e07616cd1)

My wording "net gain rising monotonically from the frozen-policy level to the known-environment bound" is wrong. **Only the optimal observable policy (the Bayes action given the visible signal) is guaranteed to be monotone (non-decreasing) when the signal levels are nested** (each level a garbling of the next). A fixed learner, such as the frozen linear policy, has no such guarantee and may be non-monotone; report it as observed, not as a prediction. Level "strong" still has noisy cues; "omniscient" equals the known-environment bound. Disclosure is a separate matter. Make the five levels nested by construction and say how. Any new evidence goes to Science through me. Follow §4I and `canon/PAPER_C_PLAN.md` on main `e07616cd11f710403bf6e8a0af2c4969be973f6a`.
