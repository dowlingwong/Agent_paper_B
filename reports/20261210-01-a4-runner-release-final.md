# local/20261210-01 — A4 runner and held release-binding split (CODE ACCEPTED; Compute dry-run pending)

for: coordinator; compute after coordinator admission and signed authorization

**Task ID.** `local/20261210-01` (`tasks/local/20261210-01-a4-gate-release-path.md`).

**Base.** `origin/main` `136976010589d2005829c740a9dbfc9149bbd21e`.

**Deliverable branches.**
- Runner: `local-20261210-01-a4-runner-final` @ `c33271d9aa2427ee7c9da63a1f93387adae398bd`.
- Runner review: `review-20261210-01-a4-runner-final` @ `4cf29c112ad7c32c3988d90ba416b067decc7352`.
- Held release binding: `local-20261210-01-a4-release-on-runner` @ `e2575bb277600efef8889fb06495bf4962a3f6d2`.
- Release review: `review-20261210-01-a4-release-final` @ `3400436a1096fc4b744298f35f542082eec8bcf6`.

The combined `local-20261210-01-a4-gate-release-path-v2` / `-r2` branches are superseded for delivery and preserved.

## Result (five lines)

- The runner split carries the A4 batch runner, development PRE-SELECT/isotonic scorer, supplementary-record assembler/checker, full model/host/port argv binding, pre-load Ada admission, no-op-only inertness, full PRE-DUP dev scoring, transitive artifact-pin verification and the code-then-review-only commit contract.
- The held release split adds the two-record/omission grammar, secondary reader, prerequisite checker, exact historical proof schemas, execution-head pin binding, C1 failed-campaign semantics and the signed legacy release-pin exception.
- Independent tier-E review accepted both exact tips. The review branches are review-only descendants with one structured accepted binding each.
- Focused suites: runner **80 passed, 7 skipped**; release **173 passed**. Full-suite comparisons are recorded below.
- No test/evaluation label, real proposal, credential, SSH session or host job was accessed. The production train/dev dry-run remains pending Compute and is not claimed complete.

## Tests

- Base `136976010`: **134 failed, 3807 passed, 196 skipped, 185 errors**; 319 failure/error IDs.
- Runner `c33271d9`: **134 failed, 3887 passed, 203 skipped, 185 errors**; 319 IDs, **0 new, 0 missing**.
- Release `e2575bb2`: **133 failed, 3924 passed, 196 skipped, 185 errors**; 318 IDs, **0 new, 1 missing baseline flake** (`test_author_rows_find_what_the_analysis_guard_finds_on_the_real_plan`).
- Commands used fresh `TMPDIR`, `PYTHONDONTWRITEBYTECODE=1`, one-thread BLAS/OpenMP limits, no cacheprovider and `--continue-on-collection-errors`; suites ran serially. LightGBM is absent on this Mac, matching the base environment.

## Independent review

- Runner: `docs/r1/reviews/A4_RUNNER_FINAL_INDEPENDENT_REVIEW_20261210.md`, **FINAL VERDICT: ACCEPTED** @ `c33271d9a`; review SHA-256 `a9dad229a0383c75d7b21f1eb61932851cfacd50e2914843f40b18db9a147679`.
- Release: `docs/r1/reviews/A4_RELEASE_FINAL_INDEPENDENT_REVIEW_20261210.md`, **FINAL VERDICT: ACCEPTED** @ `e2575bb2`; review SHA-256 `538b2393d798b48a20eef48a5759ca0b5de4c6ef52f90fd6acb2eda07dfff54c`.

## Required hashes

| Item | SHA-256 |
|---|---|
| Runner `a4_contract.py` | `8eebc6e83e28f28b9748796e79ea419fa0e3a183ec67077b5961e5c7a4070287` |
| Runner `a4_freeze.py` | `9187fdb7e4f3e3ca6da39d28a82dfa2bf1fa01ee45b9975d53d37b49bd3606f6` |
| Runner `a4_run.py` | `f543e8af8d143c3c11f77fc85e5cb0da1b2ac1d6dbf5ecd12a789e29d3ddd74f` |
| Runner `release.py` (original signed pin) | `5b5f6d4f397765bfc997c3ef39ef2b56c698f5e5130acf7d413968cc0672b993` |
| Held release `release.py` | `80172249a543b7d6634ab86a0ebf5c99bd677aff6f50326ed5f33a6fcfc929ee` |
| Held `release_prerequisites.py` | `48860f5871592b75e2d213c0e707bb458780958384f76f29fb36fd1bac40d908` |
| Unsigned A4 authorization draft | `3e27a91f8b760cd300a96f3def702f1b3f9a36e02ef56ea18dcf9f8478de396a` |
| Signed A4 amendment (unchanged) | `139339a65afb5b760ee32e4f8bfaf8ede5a5a79fa101d7123cd7ef47839617f9` |
| Base full-suite log | `12ba5b45ab3f3b6d6351945e703466b08b3acd2820a79e4d585bff2a19cb9bed` |
| Runner full-suite log | `021927f9fa6a88f63bb68b8fcb2305973fb7340d11ae8d812df1feac90218cb9` |
| Runner ID comparison | `ea984d1f769d3b4bec9e30a8ca931f42210673a96729922d94bf56cbfcf44d49` |
| Release full-suite log | `9463a0963ebceafa156f11b93f0b096bced0c9304250d4a81941e08528083201` |
| Release ID comparison | `16a86b700d0f9bfd74049716432e70cccba90ddd992a2a74677e4a4cf38d2685` |
| Final runner focused log | `b1c5d7d7a6e8ce6483c8ad65b2524fc55a107527c8026a6a2c8b9beb2f25c453` |
| Final release focused log | `cd1e4575c0ed98b90f8ec6ea8d5fb8246e2142f500a4644c30273c9ee3188df9` |

## S3 and publication

The runner branch is the A4 execution candidate: its `release.py` is byte-identical to the signed original pin. The release-binding branch is **held**: its `release.py` differs and no signed G.5 code-pin supersession row exists yet. It must not be used for A4 prediction, calibration or train/dev reads. The coordinator publishes reviewed units and any signed supersession; this worker did not push `main`.

## Jobs and next

- No local suite or evidence-run job remains active after the recorded runs. No host job was submitted.
- Last remote record inspected: Compute 191, HPO-REF `tmux:hpo-ref-prod-20261210b`, launcher `449136`, stage `stage-20261210g`, 204/252 audits at `2026-12-10T18:35:10Z`; the next round must re-check the recorded session rather than launch a duplicate.
- **for: compute:** after the coordinator merges the accepted runner/review and admits the handoff, run the values-free Ada preflight and production train/dev dry-run with `a4_run build-inputs`, `admit`, `preflight`, `predict`, `replay`, and `score` under the separately signed authorization. Return the values-free completion/host-check package for independent review. No command is runnable until the signed note, manifest, lease and reviewed execution/review commits exist.
- Coordinator: merge the runner and its review; keep the release branch held until the signed G.5 code-pin supersession is published. The A4 run authorization and supplementary-freeze confirmation remain separate author decisions.

**Decided alone:** preserved and resumed the existing split branches; fixed review findings in place; kept the release branch held; used serial matched suites and fresh review-only descendants. Publication to `main` remains with the coordinator.

## n1 addendum — measurement step accepted (runner tip superseded)

The coordinator's runner re-review required n1 before merge. The runner branch is now
`local-20261210-01-a4-runner-final` @ **`0c945b3a2d73e02381900cda3b90648885104472`**, with review branch
`review-20261210-01-a4-runner-final-n1` @ **`df5a67d544184540bfa23b717b2d3dd7b50428a5`**. This supersedes
runner tip `c33271d9a`; the held release branch remains at `e2575bb2` and is not for merge.

- `a4_run measure` samples the server PID's used memory on the leased RTX 6000 Ada over model load and three fixed synthetic prompts at the signed completion cap. It verifies full argv, model/server/template digests, `/props`, `/v1/models`, Ada identity, server `CUDA_VISIBLE_DEVICES`, exactly one all-card PID row on the leased UUID, and listener PID. It emits `r1_c3_a4_preflight_measurement/v1` with the measured `max(34 GiB, peak + 4 GiB)` admission floor.
- Focused suite at `0c945b3a2`: **81 passed, 7 skipped**.
- Full suite at `0c945b3a2`: **134 failed, 3888 passed, 203 skipped, 185 errors**; **319 IDs, 0 new, 0 missing** against base `136976010`.
- Independent re-review: `docs/r1/reviews/A4_RUNNER_N1_INDEPENDENT_REVIEW_20261210.md`, **FINAL VERDICT: ACCEPTED** @ `0c945b3a2`; SHA-256 `5160ff9f8c0463a8ee439b41cffc79d8e9be789a232111d273fe2c2b48787ee6`. One non-blocking minor is disclosed there: a dead `ps` branch in `FakeCommands` references the removed `rss_kib` attribute; no current test path reaches it.
- `a4_run.py` SHA-256 `009ae26e4d73e93230d7301daf1549a794a9c926a6014d8d4d2363d8e3a37dc1`; authorization draft SHA-256 `4fd48f994f28ca6cb2d7c369a257d4214cde850052e7a5f1e432207ac60dd91b`.
- n1 full-suite log SHA-256 `20d645b510fb0e92a06e6722cf896a2bb10ede942648e9efbe909d29fe837332`; ID comparison `316d8ab2d38fb0c1e2a4cd08f242ceb459c83f34c2b9826b9842c6c59a7b32c4`; focused log `05b07b281f424482b16327f0169b19d4bcdac4ff477ec76865edd67461123439`.

**Next:** coordinator re-checks/merges the n1 runner and review. Compute then runs the values-free Ada `measure` → `admit` → preflight → roster digest → train/dev dry-run sequence under the separately signed authorization. No host job was submitted by Local.

**Evidence:** `/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/a4-final-evidence.VuHbcw/` with `SHA256SUMS` (60 entries, verified). The session sandbox permits writes only under the assigned worktree and repository `.git`, so Local could not copy non-git evidence to `~/PaperB_evidence`; it is retained in the role scratch directory for coordinator backup.
