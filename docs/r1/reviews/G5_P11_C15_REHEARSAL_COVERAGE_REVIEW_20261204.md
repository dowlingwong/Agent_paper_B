# Independent tier-E coverage review — G.5 P11 C15 rehearsal execution

**Reviewed deliverable:** `docs/r1/reports/g5_p11_c15_rehearsal_20261204/` at
`4b0994d6da5129e97bdeb6b055e84572fad48003` (branch `compute-20261204-01-c15-rehearsal`; parent
`055d2601e0945ed3bc337d32212c4d6821045825`).
**Publication commit:** `055d2601e0945ed3bc337d32212c4d6821045825` (`origin/main`).
**Executed specification:** `docs/r1/proposals/g5_p11_c15_20261203/SPEC.md` at `055d2601`, sha256
`b18c552b9b239ecacc7614440e01fc4f63848d247b40699ef93ba05d593f81fe`.
**Review scope:** SPEC.md `## Tier-E reviewer checklist` item 4 (coverage review before first use).
This review is not a production-release authorization, does not change the Forest Cover disposition, and
grants no label, test-label or evaluation access.

**Verdict: ACCEPTED WITH MINORS.** The execution is substantively complete and consistent with the
accepted specification. Both lanes are present, the record verifies in a fresh archive, the reported
counts and artifact digests match the preserved scratch artifacts and the pinned published metadata,
and the boundary claims are not contradicted by the lane logs or the scratch outputs. Three
documentation-only minors are listed below; none changes a count, digest, path, refusal or boundary
result.

## 1. Source base, provenance and digests

I resolved the refs and recomputed the bindings from Git rather than from the execution record:

- `git rev-parse HEAD` = `4b0994d6da5129e97bdeb6b055e84572fad48003`; `git rev-parse origin/main` =
  `055d2601e0945ed3bc337d32212c4d6821045825`; the deliverable diff `055d2601..4b0994d6` adds only the
  19 record files, so the package and candidate code under review are the published `055d2601` tree.
- `git merge-base --is-ancestor 247a59b7... 055d2601` rc 0 (candidate base ancestor);
  `git merge-base --is-ancestor fa155bef... 055d2601` rc 0 (accepted tip ancestor).
  `git diff --exit-code fa155bef..055d2601 -- docs/r1/proposals/g5_p11_c15_20261203` rc 0 (package
  diff empty).
- `git diff --exit-code 247a59b7..055d2601 -- r1/c3 sweep2/t1_tasl sweep2/g1b sweep2/g4
  sweep2/s2_c2_lib.py r1/tests/test_c3_release.py r1/tests/test_t1_g5_seal.py
  r1/tests/test_gate_input_builder.py r1/tests/g5_spec_fixtures.py` rc 0 (the seven candidate-code
  paths and their tests are unchanged).
- Re-ran the SPEC's exact author-row check against the published PLAN: one
  `R1-G5-P11-C15-REHEARSAL` cell, containing the package `SPEC.md` path, its sha256
  `b18c552b...81fe` and `fa155bef...`; no `R1-T1-LABELS-UNSEAL` or `R1-T1-LABELS-TEST-RELEASE` row
  is present.
- `require_forest_exclusion` accepts the unique published `R1-G5-FORESTCOVER-EXCLUDED` cell (reproduced
  in the metadata-lane rerun below).

Exact digests verified (all recomputed from the published tree or the record/scratch artifacts):

| Artifact | SHA-256 |
|---|---|
| `SPEC.md` | `b18c552b9b239ecacc7614440e01fc4f63848d247b40699ef93ba05d593f81fe` |
| `synthetic.py` | `7788438268cc984dbd56c796e61ee49c4d1a980db4053eb6bc68eaf97b6c9881` |
| `roster.py` | `19476b89ee5e8bd286a516163aa167865b343ffb951cea16ff23ccaf779c0e24` |
| `METADATA_SHA256SUMS` | `68bbbfdd5a6d886aabd9bd68064d397567d13fce37474693eeb784486787bf0e` |
| candidate `g5_tasl.py` | `feb26ce9d1b014875abb518d11ff1a84ca3cd0df49117902e4791a214326dbc7` |
| candidate `g5_assemble.py` | `fca6b80d4f8f2b24a57fde0f06ebe45b5534ccc78c9811d11f21f0d989cfa4f3` |
| candidate `g5_seal.py` | `7442505babce4d7e651db6a78f4259e746d3382d9eca0579c96d217a41ca4f03` |
| candidate `g5_addendum.py` | `3f788352af2cf03aa78e5d2f4b8e2d90f0239c15d7c6d203bc922e751e3582ed` |
| candidate `p3_split.py` | `fd3e436af4729b3588bb3ae4a9b249f74b7eec734293cf2f7b578241b0be2207` |
| candidate `release.py` | `5b5f6d4f397765bfc997c3ef39ef2b56c698f5e5130acf7d413968cc0672b993` |
| candidate `release_checks.py` | `d5be90a304093413a53ac7c38da173f362f8ed9b8c11de28a5454efadcd6301b` |
| `harness.commit` | `897d83c8efa364ec2fdd37288241cc42e01d7274` |
| `dependencies.sha256` | `901b1379838a4ae9b4235c3c0873d2d334f30734894b37fc1eb827551dbe35bc` |
| `synthetic.json` | `ba31d514f1a79c4f4a8d9d4fed1b770700e020bf9eff909833b9e99740b96d51` |
| `roster.json` | `f4c982979195412c6ede95dd958d95bfb2cf6a805ea49ecf547460052abd67cb` |
| published `PLAN.md` at `055d2601` | `77fa441f2f337bd0b04dab9a544f269ba77263e6747a1d6ffef412ef97a78c63` |
| `EXECUTION_RECORD.md` | `887d14e4f2ae50fe1c03a2e75ac1ceb6f5bcd9a0d85dda208a69b2ce03aa87b4` |
| `MANIFEST.sha256` | `a6d694d11dcefa7fbb617a229018f0a042f064611c3a93aebb4adf134b2cd886` |
| `result.sha256` | `2e4dbafd33f4547691eac775d50ba22a7879f63f8ee75b3372bb0036072b5406` |
| `result.out.sha256` | `6b53c24fcef235c19fdbe63cc87da0f0719dde7a6fc78c3210cdca9668418d6a` |
| `package.sha256` | `631afd180501d73852d739cfa23a0d31a14b3ae66e02ceb8a7e5d1226150b631` |
| `candidate-code.sha256` | `8f36c16d19cc6ab59f1b31c5e2c3911577dc5adddae6baec706c8a20341849f6` |
| authority row `R1-G5-P11-C15-REHEARSAL` | `062ad0dc5c9815d91f4954fa31c1d0fb6f190b82531e03ee6c0a660fb39d1215` |
| Forest Cover row `R1-G5-FORESTCOVER-EXCLUDED` | `6ed5c389183b1f244def441203a6b9a1b8980e1a482a377aad5e7246e5456e27` |

The two PLAN-row digests are the sha256 of the exact published row lines (without a trailing newline);
both match reports 36/37 and `roster.json`.

The interpreter and environment are plausible and as recorded: the venv at
`/Users/wongdowling/Documents/agent_paper_B-workers/compute/.venv/bin/python` is Python 3.12.8 (same
banner as `python.txt`), `pip freeze --all | sha256sum` recomputes
`901b1379838a4ae9b4235c3c0873d2d334f30734894b37fc1eb827551dbe35bc`, and the harness checkout
`/Users/wongdowling/Documents/autoresearch_harness` is at
`897d83c8efa364ec2fdd37288241cc42e01d7274`. The host is macOS 27.2.1 as recorded.

## 2. Record integrity

In a fresh `git archive 4b0994d6 docs/r1/reports/g5_p11_c15_rehearsal_20261204` extracted to a
temporary directory:

- the tree contains exactly 19 files;
- `shasum -a 256 -c MANIFEST.sha256` exits 0 (18 listed files, including
  `metadata-lane.log` and `synthetic-lane.log`);
- `shasum -a 256 -c result.sha256` exits 0 (17 listed files; `result.out.sha256` is included);
- `git diff --check 055d2601..4b0994d6` exits 0;
- `git diff --name-status 42d8a93e..4b0994d6` shows only the two manifest-listed lane logs added by
  the corrective commit, so the fix did not change any other record byte.

`result.out.sha256` is byte-identical to the preserved `$OUT/result.sha256`
(`cmp` rc 0; sha256 `6b53c24f...`), and names the three principal artifacts with the digests shown in
the record.

## 3. Synthetic lane (`synthetic.json` + `$OUT/synthetic`)

The preserved scratch tree at
`/Users/wongdowling/Documents/agent_paper_B-workers/compute/.c15-rehearsal-20261204/out/synthetic`
was present and was used for the comparison. I recomputed every named artifact digest and the label
counts directly; all match `synthetic.json`:

| Artifact | SHA-256 |
|---|---|
| primary `table/build.json` | `f2890118eabd24623ce99912ec44f8784ae8e184e84131e91d0bc68814aa6fc6` |
| primary `table/proposals.jsonl` | `aab1641949b06a37d96f16694f38ee17f235da62929ed26d4999c2dba8f3fc75` |
| primary `evidence/evidence_completion.json` | `34c3a482a0d5d363215c216405a7295a83a8cf1d80b836b04047a3e2af79b52a` |
| primary `evidence/label_block.jsonl` | `739dca71d1bf394de6f484673fa4bbe6da098fdc4df6648c746783e0fb81feca` |
| primary `release/g5/traindev/RECEIPT.json` | `bad87ff45ba7df5db578d295cfbb57a081d6c6a573dc87b072d37efba4b022e8` |
| primary `release/g5/traindev/label_block.traindev.jsonl` | `3bc81313af66fe54ba4c6eda29a15fe0ed6e1e8b6b488eed17d81f499837aa42` |
| `with_sibling` `table/build.json` | `23f32752a7e028f5116189878df4b8d3282daae35e9483786e470ceb0479b073` |
| `with_sibling` sibling `table/extra_tasks/gc7rc_forestcover/build.json` | `248a2080e97a56fcefb2911dd0176c096ce829476dc60328d66e2a7b5a04e035` |
| `with_sibling` `evidence/evidence_completion.json` | `8f76c15441f2ae27f6c21be06575d5351f7ccc3adf54d8254b129553e78abf9d` |
| `with_sibling` sibling `evidence/extra_tasks/gc7rc_forestcover/evidence_completion.json` | `bceb3c6970929be2e5ba3bd6052f7253aa2a0f78d6c4cf9960d3e71bb34c1304` |
| `with_sibling` `release/g5/traindev/RECEIPT.json` | `4c319f3cab27c483bcce244470890875bf9f904adc8c7af6afd03982263f1820` |

The `with_sibling` `table/proposals.jsonl` (`aab16419...`), `evidence/label_block.jsonl`
(`739dca71...`) and released `label_block.traindev.jsonl` (`3bc81313...`) are identical to the
primary case, as the record says. The release receipt's internal bindings also match the scratch
bytes: `integrity.completion.build_sha256`, `inputs.proposals_sha256`,
`inputs.label_block_sha256`, `integrity.completion_sha256` and `outputs.label_block.traindev.jsonl`
all equal the corresponding scratch file digests.

Synthetic facts checked against the scratch `build.json`/receipts and the producer assertions:

- both cases ran; `synthetic.json` has exactly `primary` (`sibling: false`) and `with_sibling`
  (`sibling: true`), with the same eight-node primary set
  `{mlab_cifar10, mlab_imdb, mlab_ogbn_arxiv, mlgym_breakout_minatar, mlgym_cifar10,
  mlgym_fmnist, mlgym_houseprice, mlgym_titanic}`;
- the two Student-t nodes `mlab_ogbn_arxiv` and `mlgym_breakout_minatar` carry
  `tails=student_t`, `nu=5.0`, `t_scale=sd_matched`; the other six primary nodes carry none of those
  fields; `mlgym_titanic` has `suite=mlgym` and `gate_suite=MLGym`; the released audit-label rows
  carry the same law per node;
- the three individual excluded nodes `autoresearch_fixedtokens`, `mlgym_metamaze`, `gc7rc_etth1`
  appear in `synthetic.json` `refused_nodes`; `synthetic.py` refuses each through the roster guard
  and exercises the unauthorized MetaMaze/ETTh1 addendum refusals plus the primary-only Forest Cover
  spec refusal (`pytest.raises(S.Stop, match="unauthorized G.5 addendum")`);
- the Forest Cover sibling is present only under
  `table/extra_tasks/gc7rc_forestcover` in the `with_sibling` case, has `source=g5_extra_task`, only
  that node, `gate_suite: null` and no tail fields (Gaussian); the primary case has no
  `extra_tasks` directory;
- the release directory contains exactly `RECEIPT.json` and `label_block.traindev.jsonl` in each case;
- the source label block has 1632 rows; independently mapping each `proposal_id` through the pinned
  split v2 gives `train 544 / dev 272 / test 816`, with kinds `train 352 audit + 192 rule_noop`,
  `dev 176 + 96`, `test 528 + 288`; the released block has 816 rows, all in train/dev (544 + 272),
  and zero evaluation rows; the 816 test-assigned source rows exist and are withheld;
- `assemble(test)` and `release(test)` refuse (`synthetic.json` sets both refusal flags true); the
  test-assembly negative control leaves no table/evidence directory, and the producer's recording
  hook asserts the test release opens no `label_block.jsonl`, `evaluation_block.jsonl` or `out.tar`;
  no evaluation file exists in the scratch tree;
- the sibling is re-derived during integrity by the candidate `g5_assemble.verify_evidence` path
  (`_derive_runs(..., addendum_paths=...)` then byte comparison of the extra-task tables), not copied
  from the release output.

I also re-ran the producer in a fresh scratch outside the checkout: it exited 0 and reproduced the
same two-case structure, the same eight-node primary sets, the same three refused nodes, both
test-refusal flags, and the same label counts (`train 544 / dev 272 / test 816`, released 816,
evaluation 0). The data artifacts (`table/proposals.jsonl`, `evidence/label_block.jsonl`,
`release/g5/traindev/label_block.traindev.jsonl`) matched the record's digests exactly; the
commit-bound artifacts (`table/build.json`, `evidence/evidence_completion.json`,
`release/g5/traindev/RECEIPT.json` and the sibling pair) differ only because a fresh fixture Git
repository gets fresh commit ids/timestamps. The record's exact digests were therefore verified
against the preserved scratch (the correct object for the executed run), and the rerun independently
confirms the counts, structure and refusal behaviour.

## 4. Label-free metadata lane (`roster.json` + §4)

I rebuilt the projection independently from `base` `247a59b7` for the 19 pinned files, copied the
published `PLAN.md` from `055d2601`, generated the canary, and ran the package `roster.py` with
`R1-G5-FORESTCOVER-EXCLUDED`. The output was byte-identical to the committed `roster.json`
(sha256 `f4c98297...`). The run therefore independently confirms:

- exactly 20 files opened: the 19 pinned projection files plus `docs/r1/PLAN.md`; all are in the
  allowlist; `protected_canary_denied_before_open = true`; the canary is not in `opened`;
- `projection-check.txt` has 19 `OK` lines; I also recomputed all 19 `git show base:<path>` blobs and
  `sha256sum -c METADATA_SHA256SUMS` exits 0; the PLAN digest is `77fa441f...`;
- `primary` has the eight nodes; `excluded` has the four nodes
  `autoresearch_fixedtokens`, `mlgym_metamaze`, `gc7rc_etth1`, `gc7rc_forestcover`; `descriptive` is
  empty;
- `split_slots` is `train 32 / dev 16 / test 48`; split v2 equals v1 on all 96 original T1
  assignments (eight nodes × 12) and T0 is unchanged; `original_main_assignments_preserved = 96`;
- `laws` are Student-t `nu=5` for `mlab_ogbn_arxiv` and `mlgym_breakout_minatar` and Gaussian
  `nu=None` for the other six primary nodes;
- `routing` marks Titanic `g5_addendum_mlgym` / `MLGym` / `arms_and_gate_after_g5_addendum`,
  ETTh1 and Forest Cover `g5_addendum_extra_task` / `null` / `never`, and node 8 `g5_note`;
- the receipts include seven main node-receipt hashes and 29 verified main attempts (K=10), four
  addendum node/run receipts (K=10, no remote claims, no partial run seal); addendum 2 (MetaMaze)
  and addendum 4 (Forest Cover) end `STOP on record:`, addendum 3 (ETTh1) ends `wave 2 checked`, and
  the checklist carries the `G5-DIV A node STOP` string;
- `authority_row_sha256` and `forest_disposition_row_sha256` are `062ad0dc...` and `6ed5c389...`,
  matching the exact published PLAN rows (verified with `git show 055d2601:docs/r1/PLAN.md`).

The record does not claim a general zero-read guarantee that the lane did not establish: §3's
`released_label_rows = 816` / `evaluation_rows = 0` is a partition assertion, and §4/§6 state what this
run read or did not read. The SPEC's warning that zero released rows does not establish zero reads by a
later evidence assembler is not contradicted.

## 5. Boundary

No artifact or lane log contradicts the stated boundary:

- the synthetic outputs are all under the private `$OUT/synthetic` scratch directory, with absolute
  paths pointing only at that scratch; no synthetic fixture is in the record tree or the evidence
  tree;
- the metadata lane's audit hook allowed only the 19 pinned published blobs, the published PLAN and
  the canary attempt; the canary was denied before the first approved open; no label or evaluation
  payload path is in the projection;
- no live seal was rehashed and no `verify_sealed` run against a real directory appears in the
  record or scratch;
- the record and lane logs show local CPU only, no scheduler submission, no remote session and no
  GPU-hour; I found no remote job id, scheduler log or remote path in the record or scratch. This is
  a corroboration of the recorded claim, not a proof of a negative beyond the artifacts available in
  this review.

## 6. Card output

All required items are present: `synthetic.json` and `roster.json`; the accepted path list in
`roster.json` `opened` plus the 19 `OK` lines in `projection-check.txt`; the canary refusal in
`canary.txt` and `roster.json`; the counts and digests in the two JSON reports and the package/
candidate manifests; and the synthetic scratch outside the evidence tree. The card's "both JSON
reports, accepted path lists, canary refusal, counts and digests" requirement is satisfied.

## 7. Minors

- **m1 (presentation).** `EXECUTION_RECORD.md` §5 presents the `result.out.sha256` block as
  "verbatim" but shows relative artifact names and a `(not copied; on main at PUBLISHED)` annotation;
  the actual `result.out.sha256` contains absolute `$OUT` paths and is byte-identical to
  `$OUT/result.sha256` (`cmp` rc 0; sha256 `6b53c24f...`). No digest or evidence difference.
- **m2 (script text).** `run-metadata.sh` is not byte-exact to the second SPEC bash block: it adds
  `set -euo pipefail` as its first line. This is functionally equivalent (and safer for a fresh
  shell); the record's "exact blocks" wording is slightly overstated. `run-synthetic.sh` is
  byte-exact.
- **m3 (narrative completeness).** `EXECUTION_RECORD.md` §4's dispositions sentence names
  `R1-G5-S13-DISPOSITION`, `R1-G5-NODE8-EXCLUDED` and the Forest Cover exclusion, but does not
  restate the MetaMaze timing STOP or the ETTh1 G5-DIV A STOP. The lane itself checks both
  (addendum-2/addendum-4 `STOP on record:` and the checklist `G5-DIV A node STOP` string), and the
  pinned metadata shows them, so this is a summary omission only.

## 8. Final-tip re-check — `09574f9e3`

The executing side applied minors m1–m3 and pushed
`09574f9e3205d7a8982626407ca78c50e6b51817` on `compute-20261204-01-c15-rehearsal` (parent
`4b0994d6`; publication `055d2601` unchanged). I re-checked the new tip independently:

- `git diff --name-status 4b0994d6..09574f9e3` lists exactly three files: `EXECUTION_RECORD.md`,
  `MANIFEST.sha256` and `result.sha256`. A digest comparison of all 19 archived record files shows the
  other 16 files are byte-identical to `4b0994d6`; no JSON, lane log, package, candidate-code, canary,
  path list, count, partition assertion or boundary statement changed.
- In a fresh `git archive 09574f9e3` the tree has 19 files, `shasum -a 256 -c MANIFEST.sha256` exits 0
  and `shasum -a 256 -c result.sha256` exits 0; `git diff --check 4b0994d6..09574f9e3` exits 0.
- New record hashes: `MANIFEST.sha256`
  `0e8e67b6b45735ba2d00208965d2ed22473de8ba74047e074d2cfe63705b2ed2`; `result.sha256`
  `f48fc6354bce8fea86fed35760e42a9cdff907b74cc39df67d3c4b0c6fa9957d`; `EXECUTION_RECORD.md`
  `c48f84343ba5d34117d52aba0ca57eecbace30e04bc915e84ef0ce39ff6dc4a4`.
  `synthetic.json` (`ba31d514...`), `roster.json` (`f4c98297...`), `result.out.sha256`
  (`6b53c24f...`), `package.sha256` (`631afd18...`) and `candidate-code.sha256` (`8f36c16d...`) are
  unchanged.
- m1 close: §5 now states that the file is byte-identical to `$OUT/result.sha256`, gives its own
  sha256 `6b53c24f...`, and says the actual file contains the absolute `$OUT` paths while the
  displayed block uses relative names.
- m2 close: §2 now says `run-synthetic.sh` is the exact first SPEC block and `run-metadata.sh` is the
  second block with `set -euo pipefail` added as its first line.
- m3 close: §4 now names the MetaMaze timing STOP (addendum 2) and the ETTh1 `G5-DIV A node STOP`
  (addendum 3). Precision note: the ETTh1 STOP is anchored in the published checklist/PLAN row, while
  the addendum-3 receipt itself reads `wave 2 checked`; the record's "pinned addendum metadata"
  wording is broad, but the STOP is named and remains an input. No count, digest or boundary result
  changes.

## 9. Final verdict

The earlier `ACCEPTED WITH MINORS` verdict stands for the new tip. The accepted coverage is bound to
`09574f9e3` and the publication `055d2601`; it does not authorize production assembly or release and
does not change the Forest Cover disposition.

FINAL VERDICT: ACCEPTED WITH MINORS @ 09574f9e3205d7a8982626407ca78c50e6b51817
