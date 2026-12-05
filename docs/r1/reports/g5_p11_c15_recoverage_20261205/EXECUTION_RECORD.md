# G.5 P11 C15 synthetic re-coverage — execution record

**Task.** `compute/20261205-03` (card `tasks/compute/20261205-03-c15-recoverage-run.md` on
`origin/coord/coordinator` `efa3403a7`), step 1 only: run the synthetic re-coverage and deliver its coverage
record. Step 2 (the T1 train/dev release rerun) waits for a separate coordinator card after this record's
independent review is accepted and published.

**Authority.** `R1-G5-P11-C15-RECOVERAGE` published on `main`
`5306bb45f13fb8db46c8c27bf199944164a4192f` (author, 5 Dec 2026). The executed specification is
`docs/r1/proposals/g5_p11_c15_recoverage_20261205/SPEC.md`, sha256
`a2eb62cb23753e44a7c341b2e8d02ab22550de805c9211cec2034813a768cacf`, with companion files at the
independently accepted commit `0ab623f36ad80586429875f8c0cbd5869e3a8e82`. The unmodified
`authority.py` accepted the published PLAN with `ACCEPTED_TIP=0ab623f3…`, `FIX_BASE=a481d13c…` and
candidate manifest `ba44d787…`, and returned the author-cell digest
`5b00a49ac1a7f777a26ab7d3f2dc58ae3681f69dc7b9cdb847955b1f71328c7d`.

**Verdict.** **PASS — no STOP.** The synthetic assembly/release re-coverage ran exactly as the SPEC's
"Compute procedure after publication" block (`rc=0`): both raw-digest controls raised their exact
node-specific `node_spec_sha256` STOP before any sealed-open, access-log or assembly-output attempt, and both
positive cases built and released the eight-node primary roster with the two Student-t bindings and the
Gaussian Forest Cover sibling. No real label, test label, evaluation value, live sealed payload or
production storage was read or created; no scheduler job and no remote session was submitted.

## 1. Publication and preflight

| Item | Value |
|---|---|
| `PUBLISHED` / task base | `5306bb45f13fb8db46c8c27bf199944164a4192f` |
| `origin/main` at preflight, at the run, and at the final check | `5306bb45f13fb8db46c8c27bf199944164a4192f` (unchanged) |
| `ACCEPTED_TIP` | `0ab623f36ad80586429875f8c0cbd5869e3a8e82` |
| `FIX_BASE` | `a481d13c239b778ece63e638fc24a8195c9aaca2` |
| C15 candidate-code manifest sha256 | `ba44d7875adacc69ece1b02eb21d4a9115ad6fa8cfa0dc685209f3561193c344` |
| Checkout | clean linked worktree, detached from `PUBLISHED`; `HEAD == origin/main == PUBLISHED`; empty `git status --porcelain --untracked-files=all` |
| Ancestry | `ACCEPTED_TIP`, `FIX_BASE` and the original-package tip `fa155bef…` are ancestors of `PUBLISHED` |
| Package diff `ACCEPTED_TIP..PUBLISHED` | empty (`git diff --exit-code`), so the reviewed companion bytes at the accepted tip are the executed bytes |
| Original package diff `fa155bef..PUBLISHED` | empty (the `g5_p11_c15_20261203` provenance bytes are unchanged) |
| Candidate diff `FIX_BASE..PUBLISHED` over the named code and test paths | empty (`git diff --exit-code`) |
| Exact author-row check | the unmodified `authority.py` accepted the single `R1-G5-P11-C15-RECOVERAGE` cell and all four bindings; it also refused nothing and reported no T1 test-release or duplicate train/dev row |
| Review tip recorded before execution | `ACCEPTED_TIP=0ab623f3…` recorded at `2026-12-05T21:40:39Z` in `preflight-evidence.txt`; the SPEC block started at `21:40:47Z` |

Package digests (`package.sha256`):

```
a2eb62cb23753e44a7c341b2e8d02ab22550de805c9211cec2034813a768cacf  docs/r1/proposals/g5_p11_c15_recoverage_20261205/SPEC.md
d8f9e50f557e43fc66b4810b7802279ffc6664c5eadc25751f9bdbad6e9dc37c  docs/r1/proposals/g5_p11_c15_recoverage_20261205/authority.py
1e4bbde156a3d9e53ee3820f9f34b8e6fa3125f243f12852c932ff43964a2bf7  docs/r1/proposals/g5_p11_c15_recoverage_20261205/synthetic.py
19476b89ee5e8bd286a516163aa167865b343ffb951cea16ff23ccaf779c0e24  docs/r1/proposals/g5_p11_c15_20261203/roster.py
```

The `SPEC.md` digest equals the sha256 named in the published author row. The candidate-code manifest digest
equals the manifest sha256 confirmed in the row and in the task card.

Candidate code digests (`candidate-code.sha256`, all seven at `PUBLISHED`):

```
feb26ce9d1b014875abb518d11ff1a84ca3cd0df49117902e4791a214326dbc7  sweep2/t1_tasl/g5_tasl.py
79fc97d48ea8e67cd77052a94e0a64cd0a51a1d79f6cb70489a798b23d0f3ff7  sweep2/t1_tasl/g5_assemble.py
7442505babce4d7e651db6a78f4259e746d3382d9eca0579c96d217a41ca4f03  sweep2/t1_tasl/g5_seal.py
3f788352af2cf03aa78e5d2f4b8e2d90f0239c15d7c6d203bc922e751e3582ed  sweep2/t1_tasl/g5_addendum.py
fd3e436af4729b3588bb3ae4a9b249f74b7eec734293cf2f7b578241b0be2207  r1/c3/p3_split.py
5b5f6d4f397765bfc997c3ef39ef2b56c698f5e5130acf7d413968cc0672b993  r1/c3/release.py
d5be90a304093413a53ac7c38da173f362f8ed9b8c11de28a5454efadcd6301b  r1/c3/release_checks.py
```

`g5_assemble.py` is the corrected assembly (`79fc97d4…`, the canonical-digest fix); the other six candidate
files are byte-identical to the original C15 rehearsal's candidate code.

## 2. Environment

| Item | Value |
|---|---|
| Host | the worker Mac (macOS 27.2.1, build 26B131; arm64; local CPU only) |
| Interpreter `PY` | `/Users/wongdowling/Documents/agent_paper_B-workers/compute/.venv/bin/python` |
| Python | `Python 3.12.8 (main, Dec  3 2024, 18:42:41) [Clang 16.0.0 (clang-1600.0.26.4)]` (`python.txt`) |
| Dependencies | `python -m pip freeze --all \| sha256sum` = `901b1379838a4ae9b4235c3c0873d2d334f30734894b37fc1eb827551dbe35bc` (`dependencies.sha256`) |
| Harness source checkout | `/Users/wongdowling/Documents/autoresearch_harness` at `897d83c8efa364ec2fdd37288241cc42e01d7274` (`harness.commit`) |
| Git-local environment overrides | none (the fixture process sets `GIT_CONFIG_NOSYSTEM=1` and `GIT_CONFIG_GLOBAL=/dev/null` itself and refuses any inherited Git-local override) |
| Thread pins | `OMP/OPENBLAS/MKL/NUMEXPR = 1`, `CUDA_VISIBLE_DEVICES=` empty, `PYTHONDONTWRITEBYTECODE=1` |
| Execution | `run-synthetic.sh` is the exact SPEC "Compute procedure after publication" block, run from the clean checkout with `PUBLISHED`, `ACCEPTED_TIP`, `FIX_BASE`, `PY`, `OUT` and `AR_HARNESS_ROOT` set as above; `OUT` was a new private `0700` directory outside the checkout |
| Runtime | `2026-12-05T21:40:47Z` → `2026-12-05T21:46:13Z` (5 m 26 s), `rc=0` (`synthetic-lane.log`) |

The synthetic scratch under `OUT/synthetic` is generated fixture data (including generated label blocks and
seals) and is **not** in this record or the evidence tree.

## 3. Raw-digest controls (`raw_digest_controls`)

Two separate scratch worlds were built with canonical digests everywhere except the named node. Each raised the
exact node-specific STOP from `g5_assemble` before any sealed-tree check, run check, access log or assembly
output. `sealed_opens`, `access_logs` and `assembly_outputs` are all zero, and the assembly output directories
were never created.

| Control | Injected node | Exact STOP | sealed_opens | access_logs | assembly_outputs |
|---|---|---|---|---|---|
| Main roster, raw digest | `mlab_cifar10` | `STOP: mlab_cifar10's node spec at the G.5 commit is missing or differs from node_spec_sha256` | 0 | 0 | 0 |
| Addendum roster, canonical main, raw digest | `mlgym_titanic` | `STOP: mlgym_titanic's node spec at the G.5 commit is missing or differs from node_spec_sha256` | 0 | 0 | 0 |

The addendum control reaches the preflight with every main-roster digest valid and fails only on the
late addendum-side metadata, so an addendum metadata failure precedes reads even for valid main nodes. The
fixture generator independently recomputed each fixture's canonical digest, required canonical ≠ raw for every
fixture, and committed the node specs into a private scratch Git repository used through the unmodified Git
path; the raw controls inject the raw blob digest instead.

## 4. Positive cases (`cases[0]` = primary, `cases[1]` = with_sibling)

Both cases completed the unchanged train/dev assembly, integrity replay and release. Both have
`sibling = false/true` respectively, the same eight-node primary roster, and both refused the three published
excluded nodes (`autoresearch_fixedtokens`, `gc7rc_etth1`, `mlgym_metamaze`) through the release-row parser;
unauthorized addenda were refused at assembly, and the Forest Cover spec was refused in the primary-only case.
In both cases `test_assembly_refused = true` and `test_release_refused = true`, before a synthetic label,
evaluation block or archive open. `evidence/label_block.jsonl`, `table/proposals.jsonl` and the released
`label_block.traindev.jsonl` are identical across the two cases, as expected.

| Check | Both cases |
|---|---|
| Primary build | exactly `{mlab_cifar10, mlab_imdb, mlab_ogbn_arxiv, mlgym_breakout_minatar, mlgym_cifar10, mlgym_fmnist, mlgym_houseprice, mlgym_titanic}` |
| Tail laws | `mlab_ogbn_arxiv` and `mlgym_breakout_minatar` are `student_t, nu=5, sd_matched`; the other six carry no tail fields |
| Route | Titanic is the MLGym addendum; Forest Cover appears only in the `with_sibling` case as a `g5_extra_task`, Gaussian, descriptive sibling with no gate suite |
| Label rows | `train 544 / dev 272 / test 816` |
| Label kinds | train `352 audit + 192 rule_noop`; dev `176 + 96`; test `528 + 288` |
| Released label rows | `816` (= train + dev) |
| Evaluation rows | `0` |
| Release output | only `RECEIPT.json` and `label_block.traindev.jsonl`; integrity replay passed |
| Test/evaluation | test slots and test-assigned fixture labels exist in the source and are all withheld; test assembly and test release refused |

Named artifact digests (`synthetic.json`):

| Case | Artifact | sha256 |
|---|---|---|
| primary | `table/build.json` | `55093d5f6d2f91303baeeaf72f2392a0466553e708e8e0cf0391572fd0bc476b` |
| primary | `table/proposals.jsonl` | `aab1641949b06a37d96f16694f38ee17f235da62929ed26d4999c2dba8f3fc75` |
| primary | `evidence/evidence_completion.json` | `f12902e8b6309a49c18eeef020939722fb64be8fbbe54c9739c61f9b32303afb` |
| primary | `evidence/label_block.jsonl` | `739dca71d1bf394de6f484673fa4bbe6da098fdc4df6648c746783e0fb81feca` |
| primary | `release/g5/traindev/RECEIPT.json` | `fdf06f786e6b72c360f74eae1a1ff64f299f65e237dead9f1fa32a0eb78c1367` |
| primary | `release/g5/traindev/label_block.traindev.jsonl` | `3bc81313af66fe54ba4c6eda29a15fe0ed6e1e8b6b488eed17d81f499837aa42` |
| with_sibling | `table/build.json` | `1fd3e4a781aa7600c3d538fe08e07527e4fce12b3659d9f3cca24167b5cb8445` |
| with_sibling | `table/extra_tasks/gc7rc_forestcover/build.json` | `eda3b9887712211a3392e7dbb4c710d82aeab7ed8c7e5702f3b292bfee65834d` |
| with_sibling | `table/proposals.jsonl` | `aab1641949b06a37d96f16694f38ee17f235da62929ed26d4999c2dba8f3fc75` |
| with_sibling | `evidence/evidence_completion.json` | `67861bc0c54e794f5e245fa1858d32ec27658d5cd6da786fb7476e063e0be7f5` |
| with_sibling | `evidence/extra_tasks/gc7rc_forestcover/evidence_completion.json` | `df4b8800832b3bdb66fc1c5e15e0d9f7730e241eb3017f71ec812c80940f9f24` |
| with_sibling | `evidence/label_block.jsonl` | `739dca71d1bf394de6f484673fa4bbe6da098fdc4df6648c746783e0fb81feca` |
| with_sibling | `release/g5/traindev/RECEIPT.json` | `0f074c5d94a79f0642f8db78d1f2433c6c105f08e598f3d85de5861bbda02ef6` |
| with_sibling | `release/g5/traindev/label_block.traindev.jsonl` | `3bc81313af66fe54ba4c6eda29a15fe0ed6e1e8b6b488eed17d81f499837aa42` |

## 5. Boundary and carry-forward

- Local CPU only on the worker Mac; no production seal or release storage was mounted or opened, no scheduler
  request or remote session was created, and no GPU-hours were charged.
- No real label, test label, evaluation value or archive was read. The read set was generated fixtures and the
  published Git projection.
- The accepted label-free metadata coverage at `09574f9e` is carried forward unchanged; this task re-runs only
  the synthetic lane, as the revised SPEC requires.
- **Next:** independent tier-E coverage review of this execution (SPEC checklist item 4), then the coordinator
  rebinds the exact release-package delta and cards the T1 train/dev release rerun (step 2). This record does
  not authorise a release attempt by itself.

## 6. Record digests

| Artifact | sha256 |
|---|---|
| `synthetic.json` | `45cf2765afb41c5ab903d69d66a43f92b9d7c8057384fff568f033052a3edfe9` |
| `published-PLAN.md` at `PUBLISHED` | `b1077f2b63d8e1a6fde09ec221256ade3189d2981eda1d1ff02654fc0306b9e2` |
| `author-decision.sha256` | `20cf86ac390815a6f7700e00acaea44a0cb4f4d1172315ef40e721d22b06834a` |
| `candidate-code.sha256` (manifest digest) | `ba44d7875adacc69ece1b02eb21d4a9115ad6fa8cfa0dc685209f3561193c344` |
| `package.sha256` | `fd3a48b72bed881a82f7da40a6b572e4df0c3a9423e67e49fcfb80407f62eb5b` |
| `result.sha256` (digest of the SPEC result manifest) | `9d34a6500cb3fb8b6e91a9800b81669005621b2236afa04153f80d0c16c9abf8` |
| `dependencies.sha256` | `dddd23afca9dfe255a5c0ba18caafe2c3497368a583c2f8a9a72f518ee74fc0d` |
| `harness.commit` | `4af3e9c36fcc7fa8092c5b6f0dc10d58cf9e194e8ca6c0216f012f34d7bd7321` |
| `python.txt` | `e50ba9bad32630d13abaf0281f6c885648cc4df5b7bb9d90b8aaae3a4977bc6e` |
| `source-commits.txt` | `7ccd40462218185648163a215e98226672fba336f981b6d6cb42ab66247806fa` |
| `synthetic.stderr` (empty) | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
