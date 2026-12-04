# G.5 P11 C15 assembly and release rehearsal — execution record

**Task.** `compute/20261204-01` (card `tasks/compute/20261204-01-p11-c15-rehearsal.md` on
`origin/coord/coordinator` `9ba7dd8546ec5637ffbbb32803c85be900113648`).

**Authority.** `R1-G5-P11-C15-REHEARSAL` and `R1-G5-FORESTCOVER-EXCLUDED`, both published on `main`
`055d2601e0945ed3bc337d32212c4d6821045825` (author, 4 Dec 2026). The executed specification is
`docs/r1/proposals/g5_p11_c15_20261203/SPEC.md` at that commit, sha256
`b18c552b9b239ecacc7614440e01fc4f63848d247b40699ef93ba05d593f81fe`, accepted at
`fa155bef77802204772a9bb3f8831d93eba9a6eb` (independent tier-E acceptance `495cd7ad`, merged `cdeb0bcb`).

**Verdict.** **PASS — no STOP.** Both lanes completed: the synthetic assembly/release rehearsal (`rc=0`) and the
label-free metadata/roster lane (`rc=0`). No real label, test label, evaluation value, live sealed payload or
evidence submission was read or created. The production metadata lane read only the published Git projection and
refused the generated canary before its first approved open.

## 1. Publication and preflight

| Item | Value |
|---|---|
| `PUBLISHED` / task base | `055d2601e0945ed3bc337d32212c4d6821045825` |
| `origin/main` at preflight and at the metadata lane | `055d2601e0945ed3bc337d32212c4d6821045825` (unchanged) |
| `ACCEPTED_TIP` | `fa155bef77802204772a9bb3f8831d93eba9a6eb` |
| Candidate code base `base` | `247a59b728a681a89a6d8f4361f7a922ec0b818c` |
| Checkout | clean worktree, detached from `PUBLISHED`; `HEAD == origin/main == PUBLISHED`; clean `git status --porcelain --untracked-files=all` |
| Ancestry | `base` and `ACCEPTED_TIP` are both ancestors of `PUBLISHED` |
| Package diff `ACCEPTED_TIP..PUBLISHED` | empty (`git diff --exit-code`) |
| Candidate diff `base..PUBLISHED` over the named code and test paths | empty (`git diff --exit-code`) |
| Exact author-row check | one `R1-G5-P11-C15-REHEARSAL` cell; contains the SPEC path, its sha256 and `ACCEPTED_TIP`; no `R1-T1-LABELS-UNSEAL` / `R1-T1-LABELS-TEST-RELEASE` row present |
| Forest Cover row | unique `R1-G5-FORESTCOVER-EXCLUDED` cell, affirmative exclusion wording accepted by `roster.require_forest_exclusion` |
| Production storage | none mounted; local CPU only on the Mac |

Package digests (`package.sha256`):

```
b18c552b9b239ecacc7614440e01fc4f63848d247b40699ef93ba05d593f81fe  docs/r1/proposals/g5_p11_c15_20261203/SPEC.md
7788438268cc984dbd56c796e61ee49c4d1a980db4053eb6bc68eaf97b6c9881  docs/r1/proposals/g5_p11_c15_20261203/synthetic.py
19476b89ee5e8bd286a516163aa167865b343ffb951cea16ff23ccaf779c0e24  docs/r1/proposals/g5_p11_c15_20261203/roster.py
68bbbfdd5a6d886aabd9bd68064d397567d13fce37474693eeb784486787bf0e  docs/r1/proposals/g5_p11_c15_20261203/METADATA_SHA256SUMS
```

Candidate code digests (`candidate-code.sha256`):

```
feb26ce9d1b014875abb518d11ff1a84ca3cd0df49117902e4791a214326dbc7  sweep2/t1_tasl/g5_tasl.py
fca6b80d4f8f2b24a57fde0f06ebe45b5534ccc78c9811d11f21f0d989cfa4f3  sweep2/t1_tasl/g5_assemble.py
7442505babce4d7e651db6a78f4259e746d3382d9eca0579c96d217a41ca4f03  sweep2/t1_tasl/g5_seal.py
3f788352af2cf03aa78e5d2f4b8e2d90f0239c15d7c6d203bc922e751e3582ed  sweep2/t1_tasl/g5_addendum.py
fd3e436af4729b3588bb3ae4a9b249f74b7eec734293cf2f7b578241b0be2207  r1/c3/p3_split.py
5b5f6d4f397765bfc997c3ef39ef2b56c698f5e5130acf7d413968cc0672b993  r1/c3/release.py
d5be90a304093413a53ac7c38da173f362f8ed9b8c11de28a5454efadcd6301b  r1/c3/release_checks.py
```

## 2. Environment

| Item | Value |
|---|---|
| Host | the worker Mac (macOS 27.2.1; local CPU only) |
| Interpreter `PY` | `/Users/wongdowling/Documents/agent_paper_B-workers/compute/.venv/bin/python` |
| Python | `Python 3.12.8 (main, Dec  3 2024, 18:42:41) [Clang 16.0.0 (clang-1600.0.26.4)]` (`python.txt`) |
| Dependencies | `python -m pip freeze --all | sha256sum` = `901b1379838a4ae9b4235c3c0873d2d334f30734894b37fc1eb827551dbe35bc` (`dependencies.sha256`) |
| Harness source checkout | `/Users/wongdowling/Documents/autoresearch_harness` at `897d83c8efa364ec2fdd37288241cc42e01d7274` (`harness.commit`) |
| Git-local environment overrides | none (the fixture process additionally sets `GIT_CONFIG_NOSYSTEM=1`, `GIT_CONFIG_GLOBAL=/dev/null` itself) |
| Thread pins | `OMP/OPENBLAS/MKL/NUMEXPR = 1`, `CUDA_VISIBLE_DEVICES=` empty, `PYTHONDONTWRITEBYTECODE=1` |

Commands: `run-synthetic.sh` is the exact first SPEC.md block; `run-metadata.sh` is the second SPEC.md block with
`set -euo pipefail` added as its first line (functionally equivalent, safer for a fresh shell). `PUBLISHED`,
`ACCEPTED_TIP`, `OUT`, `FOREST_ROW`, `PY`, `AR_HARNESS_ROOT` are set as above. `OUT` was a new private directory
outside the checkout (`0700`); the synthetic scratch under `OUT/synthetic` is generated fixture data and is **not**
in this record or the evidence tree.

## 3. Synthetic lane (`synthetic.json`, `rc=0`, 2026-12-04T01:39:01Z → 01:44:08Z, 5 m 7 s)

Two cases ran: `primary` (no Forest Cover sibling) and `with_sibling` (Gaussian Forest Cover addendum under
`extra_tasks/gc7rc_forestcover`). Both cases:

- **Assembly:** the eight-node primary build is exactly `{mlab_cifar10, mlab_imdb, mlab_ogbn_arxiv,
  mlgym_breakout_minatar, mlgym_cifar10, mlgym_fmnist, mlgym_houseprice, mlgym_titanic}`. The two Student-t nodes
  carry `tails=student_t`, `nu=5`, `t_scale=sd_matched`; the others carry no tail fields. Titanic is MLGym.
- **Roster guard:** the three separately published excluded nodes (`autoresearch_fixedtokens`, `mlgym_metamaze`,
  `gc7rc_etth1`) are each refused through the release-row parser. The unauthorized addendum specs are refused at
  assembly; in the primary-only fixture the Forest Cover spec is refused too. Node 8's refusal is enforced at the
  base-run roster boundary. No refusal created a table or opened a production payload.
- **Release:** the train/dev release is written after the registered `release_checks.g5_integrity` runs. Only
  `RECEIPT.json` and `label_block.traindev.jsonl` are written; zero released evaluation rows; `assemble(test)` and
  `release(test)` refuse the absent test row before a synthetic label, evaluation block or archive open.
- **Counts (both cases):** source label rows `train 544 / dev 272 / test 816`; label kinds
  `train 352 audit + 192 rule_noop`, `dev 176 + 96`, `test 528 + 288`; `released_label_rows = 816`
  (= train + dev); `evaluation_rows = 0`. Test-assigned fixture labels exist in the source and are all withheld.
- **Sibling:** the Forest Cover `build.json` appears only in the `with_sibling` case, has
  `source=g5_extra_task`, Gaussian tail law, no gate suite, and contains only that node.

Named artifact digests (`synthetic.json`):

| Case | Artifact | sha256 |
|---|---|---|
| primary | `table/build.json` | `f2890118eabd24623ce99912ec44f8784ae8e184e84131e91d0bc68814aa6fc6` |
| primary | `table/proposals.jsonl` | `aab1641949b06a37d96f16694f38ee17f235da62929ed26d4999c2dba8f3fc75` |
| primary | `evidence/evidence_completion.json` | `34c3a482a0d5d363215c216405a7295a83a8cf1d80b836b04047a3e2af79b52a` |
| primary | `evidence/label_block.jsonl` | `739dca71d1bf394de6f484673fa4bbe6da098fdc4df6648c746783e0fb81feca` |
| primary | `release/g5/traindev/RECEIPT.json` | `bad87ff45ba7df5db578d295cfbb57a081d6c6a573dc87b072d37efba4b022e8` |
| primary | `release/g5/traindev/label_block.traindev.jsonl` | `3bc81313af66fe54ba4c6eda29a15fe0ed6e1e8b6b488eed17d81f499837aa42` |
| with_sibling | `table/build.json` | `23f32752a7e028f5116189878df4b8d3282daae35e9483786e470ceb0479b073` |
| with_sibling | `table/extra_tasks/gc7rc_forestcover/build.json` | `248a2080e97a56fcefb2911dd0176c096ce829476dc60328d66e2a7b5a04e035` |
| with_sibling | `evidence/evidence_completion.json` | `8f76c15441f2ae27f6c21be06575d5351f7ccc3adf54d8254b129553e78abf9d` |
| with_sibling | `evidence/extra_tasks/gc7rc_forestcover/evidence_completion.json` | `bceb3c6970929be2e5ba3bd6052f7253aa2a0f78d6c4cf9960d3e71bb34c1304` |
| with_sibling | `release/g5/traindev/RECEIPT.json` | `4c319f3cab27c483bcce244470890875bf9f904adc8c7af6afd03982263f1820` |

`evidence/label_block.jsonl`, `table/proposals.jsonl` and the released `label_block.traindev.jsonl` are identical
across the two cases, as expected.

## 4. Label-free metadata lane (`roster.json`, `rc=0`, 2026-12-04T01:44:18Z → 01:44:20Z, 2 s)

- **Projection:** 19 pinned committed files were reproduced from `base` and verified against
  `METADATA_SHA256SUMS` (`projection-check.txt`, all `OK`), plus the published `PLAN.md` from `PUBLISHED`
  (byte-compared to the preflight copy). Exactly 20 files were opened.
- **Canary:** `protected-label-canary.jsonl` contains the synthetic canary string. The audit hook denied it before
  any approved open: `protected_canary_denied_before_open = true`, `denied == [canary]`, `opened` contains only the
  20 allowlisted paths (`canary.txt`).
- **Roster:** primary = the eight nodes; descriptive = none; excluded = `autoresearch_fixedtokens`,
  `mlgym_metamaze`, `gc7rc_etth1`, `gc7rc_forestcover`.
- **Split:** `train 32 / dev 16 / test 48` primary slots; split v2 preserves all 96 original T1 assignments
  (`original_main_assignments_preserved = 96`) and the T0 assignments; node 8 and the excluded addenda are
  accounted for, not admitted.
- **Laws:** `mlab_ogbn_arxiv` and `mlgym_breakout_minatar` are `student_t, nu=5`; the other six primary nodes are
  Gaussian, `nu=None`.
- **Receipts:** seven main node-receipt hashes and 29 verified main attempts; four addendum node/run receipts with
  `K=10`, no remote claims, no partial run seal; Titanic is the MLGym addendum with `arms_and_gate_after_g5_addendum`;
  ETTh1 and Forest Cover are `g5_addendum_extra_task` / `never`; node 8 is `g5_note`.
- **Dispositions:** `R1-G5-S13-DISPOSITION` and `R1-G5-NODE8-EXCLUDED` are recorded as inputs; the published
  Forest Cover exclusion cell is checked with `require_forest_exclusion`. The pinned addendum metadata also records
  the MetaMaze timing STOP (addendum 2) and the ETTh1 `G5-DIV A node STOP` (addendum 3); both remain inputs to the
  eventual release record. The two Student-t nodes, both waves, Titanic, the addendum K/remote metadata and the
  test-assigned source rows are all present.
- **Published rows:** authority-cell sha256 `062ad0dc5c9815d91f4954fa31c1d0fb6f190b82531e03ee6c0a660fb39d1215`;
  Forest Cover cell sha256 `6ed5c389183b1f244def441203a6b9a1b8980e1a482a377aad5e7246e5456e27`.
- **Boundary:** only published, individually pinned Git blobs, the published PLAN and the generated canary were
  read. No seal archive was rehashed, no live directory was opened with `verify_sealed`, and no label or
  evaluation value was read.

## 5. Result digests and files

`result.sha256` is the relative manifest of every file in this record except itself and `MANIFEST.sha256`;
`MANIFEST.sha256` covers the whole directory. `result.out.sha256` is byte-identical to the `$OUT/result.sha256`
produced by SPEC.md (its own sha256 is `6b53c24fcef235c19fdbe63cc87da0f0719dde7a6fc78c3210cdca9668418d6a`); the
actual file contains the absolute `$OUT` paths. The three principal artifacts are, in relative names:

```
ba31d514f1a79c4f4a8d9d4fed1b770700e020bf9eff909833b9e99740b96d51  synthetic.json
f4c982979195412c6ede95dd958d95bfb2cf6a805ea49ecf547460052abd67cb  roster.json
77fa441f2f337bd0b04dab9a544f269ba77263e6747a1d6ffef412ef97a78c63  published-PLAN.md (not copied; on main at PUBLISHED)
```

`published-PLAN.md` is not duplicated here because it is the published `docs/r1/PLAN.md` at `PUBLISHED`; its digest
is in `result.out.sha256`.

## 6. Boundary and what happens next

- **Decided alone:** the clean worktree location at `PUBLISHED`, the private `OUT` path, and the use of the worker
  venv plus the local harness checkout as `PY`/`AR_HARNESS_ROOT`. No assertion, input, request or scope was
  relaxed; no package file was edited.
- **Not read:** real labels, test labels, evaluation values, live sealed payloads. The fixture process wrote
  production-format `EVIDENCE` fields only inside private scratch, which is excluded from this record and the
  evidence tree.
- **Next:** independent tier-E coverage review of this execution against SPEC.md checklist item 4, then the
  coordinator's acceptance/publication. This rehearsal is a coverage check only: production assembly, the T1
  train/dev release and the Forest Cover STOP disclosure keep their own signed rows and exact-package review.
- **GPU-hours:** 0 (local CPU only). No scheduler job and no remote session was submitted.
