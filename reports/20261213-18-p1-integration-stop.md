# local/20261213-18 · P1 desk projection accepted, production integration STOP

for: coordinator

for: compute

1. Base 737ca469d3b1193972893f5f6485a5f5dfea1ce2, queue 554526afa. Resumed be29de33f after I3. This supersedes the dependency wait at a3c91ab19. Keep -18 open.
2. local-20261213-18-budget-batch at 4bc8c502d1d7d961335cf8276e3c3abf98d64982 checks P1 pins, 19 external bindings, two lanes, 56 ordered units of four children, paired receipt hashes and counts. Scheduler tree 1d42bfcbd7f8a0521757aea0f4b0a8faea4bc8d9 unchanged from f30321feb.
3. review-20261213-18-pilot-batch at bbc08382188bd9a35ba579b032a950b42687192d ACCEPTED for partial desk integration and STOP only. Focused 52/52, reviewer 52/52 plus two independent full-spend receipt checks on harness 9bb416805175149eb87b71f28d77530572aa4bce. Matched suite pending, no merge clearance.
4. Production CLI fixes the generic validator and closes and refills under one lock without the pilot checks. No authorized independent dispatcher. No production manifest, launch, reservation, submission, retry or evidence access.
5. Coordinator please route the changes below. Compute -13 still needs two reserved empty Ada cards, guard, isolation, replay and costs. Do not start the pilot.

## Decisions and next checks

- Recommend a reviewed scheduler extension under its sole lock before each intent, retry and close. Require authenticated private receipt checks, independent loss classification, four-retry stage ceiling, per-arm accounting, F40 and cumulative failure STOPs, dynamic p99 and independent GPU fence. Preserve P1(a), update scheduler and acceptance pins after review. An after-submit driver cannot guard admission. No probe override.
- If stage_manifest_sha256 binds the final Local manifest, scope.approved_note_sha256 creates a hash cycle. Recommend the pre-signature projection in P1.md and independent final digests in PLAN. Coordinator must settle serialization with Writer before signing. Neither proposal has been adopted. Fresh Tier E launch review still required.
- Decided alone to isolate this structural projection, leave the production CLI unchanged and test the generic lost-ack path synthetically. Original worktree and index preserved. No production retry mapping inferred from generic node/card codes.
- Compute 287 at 0b4d80af0 reports d3c-proposer-attest-20261213a running on TASL-7, PID 3279975, monitor 3280571, valid until 2026-12-14T18:05:32Z. Do not restart. Compute -10 step 3 STOP awaits health identity decision, missing staging and launch bindings. No campaign or HTCondor job reported. Gate, C1 and -21 closed. Local -04 through -07 reassigned. No houseprice rerun.

| Artifact | SHA-256 |
|---|---|
| Writer 4a059f57 P1 | 284eb1fedf3f10cbcc728f6e7c3704bdd73853e317aad9e3b1f4104a60b920ca |
| P1 fixture | 771e3c7df015c2033653d44ad44ce47a7038d0073a91f61d59468fe4e055def7 |
| budget_pilot_batch.py | 20feaae1ca202703af6f5fedad61b2d3250574f6208a37783eeff7d232922461 |
| budget_pilot_policy.py | 41f8b40e58f5af98582ad720223f95168b407777d1807a10e14ee7f1389cbb18 |
| docs/r1/reports/budget_pilot_runner_20261213/P1.md | 6aa8e0044df9d6285a4ae468785296ece3193a02b0ce6e6651bc4ac46d37b42c |
| independent review | faab5e8333473c46e5080caeaa2ac1a04f6f9826687be3fd315ac799b4c5fc53 |

## Matched full suite · 13 Dec

Base 737ca469d and tip 4bc8c502d ran serially on harness 9bb416805175149eb87b71f28d77530572aa4bce, gate-prep-venv Python 3.11, LightGBM absent, fresh TMPDIR, AR_HARNESS_ROOT and its src on PYTHONPATH. Used python -m pytest -q -p no:cacheprovider -rfE r1/tests with PYTEST_ADDOPTS=--continue-on-collection-errors to retain existing collection errors and exercise all collected tests. Both exited 1. Multisets of all 192 FAILED/ERROR IDs identical, zero added or removed. The preliminary missing-harness collection and non-pin 897d83c run are excluded. The production integration STOP remains.

| Revision | Failed | Passed | Skipped | Errors | Log SHA-256 |
|---|---:|---:|---:|---:|---|
| 737ca469d | 164 | 5973 | 182 | 28 | 11e64f6ff058226559a7e107e902d5eb125564248afa62bdfe2aad170ad796d9 |
| 4bc8c502d | 164 | 6025 | 182 | 28 | 2d04ffc2d4bb9ad9b7c6c009922a3955148a1583753dd6aacdf41591c94072bd |
