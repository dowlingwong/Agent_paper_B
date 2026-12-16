# local/20261216-04 — P0 · §4A live policies F, M, X, L: implementation on synthetic fixtures (tier 2)

Source: reports/20261216-4a-design-ruling.md on coord/coordinator, §2–§5 and §8. Start after local/20261216-01's support counts are out; reuse the released D.3 runner, A5 sidecar path, G2 LADDER and the batch runner where possible.
Build: (a) donor-bank lookup: parent drawn uniformly, then row within parent, seeded stream by start and request, no outcome in its interface, no same-parent donor, fail closed on an empty cell; (b) context model X (v1.1 §2 plus minors at 7da6b322),
trained on the 757 rows only, full vs reduced chosen by availability, edit-invariance test; (c) F/M/X sharing one A5 rule layer so that only the supplied vector differs (prove by a planted-vector test); (d) append-only forecast/donor
ledger sealed before each action, invisible to policy and proposer; (e) the analysis code: task-equal mean, Welch–Satterthwaite interval, within-task start bootstrap, synthetic tests with known truth.
Not allowed: real campaign, model service, real audits, tuning on D.3 outcomes, editing the 11 pinned files. One matched full suite at the final candidate only. First delivery: a half-page reuse/gap list with files, so Compute can plan the environment.
Reuse the Local task slot; no new worktree or branch.
