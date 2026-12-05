# G.5 P11 C15 synthetic re-coverage: independent tier-E coverage review

**Candidate.** Branch `compute-20261205-03-c15-recoverage`, tip `d1d8073ec2b810f726c5e57826f3ea93f0d2ac59`. Its one
commit over published `main` `5306bb45f13fb8db46c8c27bf199944164a4192f` adds 16 files, all under
`docs/r1/reports/g5_p11_c15_recoverage_20261205/`.

**Governing spec.** `docs/r1/proposals/g5_p11_c15_recoverage_20261205/SPEC.md`, sha256
`a2eb62cb23753e44a7c341b2e8d02ab22550de805c9211cec2034813a768cacf`, with companions accepted at
`0ab623f36ad80586429875f8c0cbd5869e3a8e82`. The companion acceptance is
`docs/r1/reviews/G5_P11_C15_RECOVERAGE_SPEC_REVIEW_20261205.md`, `FINAL VERDICT: ACCEPTED @ 0ab623f3…`. This review
covers the spec's "Tier-E reviewer checklist" item 4.

**Authority.** PLAN §10 row `R1-G5-P11-C15-RECOVERAGE`, in the table "5 December 2026 (b)" on `main` `5306bb45`. The
row binds FIX_BASE `a481d13c239b778ece63e638fc24a8195c9aaca2` and candidate-code manifest
`ba44d7875adacc69ece1b02eb21d4a9115ad6fa8cfa0dc685209f3561193c344`.

**Method.** I worked in a fresh scratch clone of `origin`. I checked the committed bytes and re-ran the whole SPEC
"Compute procedure after publication" block myself. Only generated fixtures and local CPU were involved. I opened no
real sealed payload, credential or production storage.

## Verdict summary

The execution record matches the spec and the committed bytes. In my independent rerun of the exact SPEC block
(`rc=0`), both raw-digest controls STOP and both positive cases pass. Every verdict, roster, count, refusal and
content-addressed artifact digest in my rerun equals the committed `synthetic.json`. The only digests that differ are
for files that embed absolute scratch paths, scratch Git commits or a UTC time (see §4). I found no BLOCKING and no
MAJOR issue. There is one MINOR issue: a record file is cited and listed in the manifest but was not committed.

## 1. Procedure, publication and bindings (checklist item 1)

| Check | Result |
|---|---|
| `run-synthetic.sh` vs the SPEC bash block | **byte-identical** (`diff` of the extracted fenced block, SPEC.md:24–68, vs `run-synthetic.sh`, empty) |
| `origin/main` | `5306bb45f13fb8db46c8c27bf199944164a4192f` = `PUBLISHED` (in my clone too); `preflight-evidence.txt` records `HEAD`/`origin_main` equal and an empty porcelain status |
| Ancestry | `a481d13c`, `0ab623f3` and `fa155bef` are all ancestors of `5306bb45` (re-checked with `git merge-base --is-ancestor`) |
| `git diff --exit-code 0ab623f3 5306bb45 -- <package>` | empty |
| `git diff --exit-code fa155bef 5306bb45 -- <original>` | empty |
| `git diff --exit-code a481d13c 5306bb45 -- r1/c3 sweep2/t1_tasl sweep2/g1b sweep2/g4 sweep2/s2_c2_lib.py <4 test paths>` | empty |
| `authority.py` on the published PLAN with the three pins (my run, Python 3.11.5) | prints `5b00a49ac1a7f777a26ab7d3f2dc58ae3681f69dc7b9cdb847955b1f71328c7d`, rc 0, equal to the committed `author-decision.sha256` |
| PLAN row text | PLAN.md:1882 on `5306bb45` carries the SPEC sha, the accepted tip, FIX_BASE and the manifest sha exactly |
| `published-PLAN.md` | byte-identical to `git show 5306bb45:docs/r1/PLAN.md` (sha256 `b1077f2b…06b9e2`) |
| Candidate-code manifest (recomputed at `5306bb45`) | **`ba44d7875adacc69ece1b02eb21d4a9115ad6fa8cfa0dc685209f3561193c344`**: equals the author row; the per-file list is byte-identical to the committed `candidate-code.sha256` |
| Candidate delta vs original C15 | only `g5_assemble.py` differs from `g5_p11_c15_rehearsal_20261204/candidate-code.sha256` (`fca6b80d…` → `79fc97d4…`), which supports EXECUTION_RECORD.md:65–66 |
| `package.sha256` (recomputed) | byte-identical; file digest `fd3a48b72bed881a82f7da40a6b572e4df0c3a9423e67e49fcfb80407f62eb5b` |
| Interpreter / deps / harness | `python.txt` = CPython 3.12.8; `dependencies.sha256` = `901b1379…35bc`; `harness.commit` = `897d83c8…7274`. These attest Compute's environment. They are not reproducible from Git, and the spec requires none of them to match a pin |
| `result.sha256` | `shasum -c` passes for all 10 entries; file digest **`9d34a6500cb3fb8b6e91a9800b81669005621b2236afa04153f80d0c16c9abf8`**, equal to EXECUTION_RECORD.md:165 and MANIFEST.sha256:11 |
| Task card | `tasks/compute/20261205-03-c15-recoverage-run.md` at `efa3403a7` exists and scopes step 1 exactly as the record says |

## 2. Raw-digest negative controls (checklist item 2)

Evidence in the committed `synthetic.py` (accepted at `0ab623f3`, unchanged at `PUBLISHED`):

- **One raw digest per control.** synthetic.py:148 gives the raw blob digest only to `raw_node` and gives every other
  fixture its canonical digest. synthetic.py:136 requires canonical ≠ raw for every fixture. The canonical hash at
  synthetic.py:40–44 is computed independently of `g5_assemble.canonical_node_spec_sha256`. The node YAMLs are
  committed to a private scratch Git repository, and every family's `harness_dir`/`g5_commit` points there
  (synthetic.py:128–155). Preflight therefore reads real fixture blobs through the unmodified `git show` path
  (`g5_assemble._node_spec_blob`).
- **Exact STOP.** `pytest.raises(S.Stop, match=^…$)` holds the full node-specific message (synthetic.py:238–241). That
  message comes from `g5_assemble.node_metric` (g5_assemble.py:209–210) through `node_spec_preflight`. The whole-roster
  preflight runs in `_derive_runs` before the first `SE.SealedTree(...)` argument is evaluated and before `derive`, so
  before `sealed_run_checks`. It covers the seven main nodes first and then each addendum.
- **Tripwires are effective.** `g5_assemble` calls `sealed_run_checks` as a module global and the reader as
  `SE.SealedTree`, so the monkeypatches at synthetic.py:236–237 replace the objects the assembly actually calls. A
  tripwire hit raises `AssertionError`, which the `S.Stop` expectation would not absorb, and the run would fail.
- **Zero opens.** `P.recording()` is the `sys.addaudithook` "open" recorder in r1/tests/test_c3_release.py:32–46. It
  sees every Python-level `open`/`os.open` during `assemble`. synthetic.py:242–247 resolves every recorded path and
  requires none to lie under `synthetic-seals`, `synthetic-proposer-seals` or `runs`. It also requires no
  `SE.ACCESS_LOG` anywhere in the world and no `table`/`evidence` directory. The JSON zeros are emitted only after that
  `require` passes. (`assembly_outputs: 0` is a literal guarded by that `require`; see NIT-3.)
- **Addendum control reaches the preflight with valid main digests.** With `raw_node = mlgym_titanic`, all seven main
  entries are canonical. The main-roster preflight runs first, so the Titanic-specific STOP shows that every main
  check passed.

Committed `synthetic.json` and my rerun agree. `mlab_cifar10` and `mlgym_titanic` each STOP with
`STOP: <node>'s node spec at the G.5 commit is missing or differs from node_spec_sha256`, and each has
`sealed_opens = access_logs = assembly_outputs = 0`.

## 3. Positive cases (checklist item 3)

Both cases (`primary`, `with_sibling`) pass in the committed JSON and in my rerun. The checks below are enforced as
hard `require`s in synthetic.py:252–328, so a passing run implies them.

- Roster: `build.json` nodes = the eight-node PRIMARY (line 279), and the excluded nodes are refused by the row check
  (lines 256–260). The unauthorized addenda, and Forest Cover in the primary-only case, are refused at assembly
  (lines 266–273).
- Route: Titanic `gate_suite == "MLGym"` (line 280). Forest Cover appears only with `include_forest`, as a
  `g5_extra_task` with `gate_suite None` and no tails (lines 287–293).
- Tail laws: `mlab_ogbn_arxiv` and `mlgym_breakout_minatar` build as `("student_t", 5, "sd_matched")` and the others
  carry no tail fields (lines 281–286). Released audit labels carry `(student_t, 5)` for exactly those two nodes and
  no tail law for the other six (lines 316–320).
- Partition: train 544 + dev 272 = released 816. Every released row's instance is train/dev under split v2
  (lines 309–313). Test source rows (816) exist (line 306). `evaluation_rows = 0` and there is no evaluation block
  (lines 304–306). Release output is exactly `{RECEIPT.json, label_block.traindev.jsonl}` and integrity passes
  (lines 303, 308).
- Test refusals: test assembly raises the absent-row `ReleaseStop` and writes nothing (lines 274–276). Test release
  raises before any `label_block.jsonl`, `evaluation_block.jsonl` or `out.tar` open and writes nothing (lines 294–299).

The label-kind splits in the JSON add up: train 352+192, dev 176+96, test 528+288.

## 4. JSON, hashes and tree hygiene (checklist item 4)

**My rerun.** I ran the exact SPEC block from a clean clone at `5306bb45` with `OUT` outside the checkout:
`/Users/wongdowling/anaconda3/bin/python3.11` (CPython 3.11.5), `AR_HARNESS_ROOT` = a read-only harness checkout at
`9bb416805175149eb87b71f28d77530572aa4bce`, from 21:57:07Z to 22:02:30Z, **`rc=0`**, with empty `synthetic.stderr`.

- Byte-identical to the committed files: `candidate-code.sha256`, `package.sha256`, `published-PLAN.md`,
  `source-commits.txt` and `author-decision.sha256`.
- `synthetic.json` (my run sha256 `63195067…e1b516`; committed `45cf2765…edfe9`) agrees in every verdict, STOP string,
  roster, refusal list, count, refusal flag and in these content-addressed digests in both cases:
  `table/proposals.jsonl` `aab16419…3fc75`, `evidence/label_block.jsonl` `739dca71…1feca` and
  `release/g5/traindev/label_block.traindev.jsonl` `3bc81313…37aa42`.
- These digests differ between runs: `table/build.json` (and the Forest Cover sibling `build.json`),
  `evidence_completion.json` and `RECEIPT.json`. That is expected and environment-bound. My primary `build.json`
  contains 34 absolute scratch paths (sealed-run and attempt paths). `evidence_completion.json` embeds `build_sha256`
  and the decision digest of the scratch paper Git commit. `RECEIPT.json` carries `utc`, `head` and `release_commit`.
  The original C15 rehearsal had the same property. My `result.sha256` digest (`e99a8763…1417`) differs for the same
  reason, plus the interpreter, dependency and harness captures.
- Committed record internal consistency: `shasum -c result.sha256` is OK (10/10). `shasum -c MANIFEST.sha256` is OK for
  15/16 entries; `synthetic-lane.log` is missing (MINOR-1). The digests in EXECUTION_RECORD.md:125–170 equal the
  committed files and `synthetic.json`. The counts table (EXECUTION_RECORD.md:113–123) matches the JSON.
- Tree hygiene: the commit touches only the 16 record files. `synthetic.json` holds only verdicts, counts and digests.
  `published-PLAN.md` is the published PLAN. No generated seal, label block, fixture repository or scratch path entered
  the tree.
- Overclaim check: the boundary statements (EXECUTION_RECORD.md:20–22, 146–154) are attestations consistent with a
  synthetic-only lane. The record explicitly withholds release authority pending this review. I found no overclaim
  apart from the wording nit below.

## Findings

### BLOCKING
None.

### MAJOR
None.

### MINOR
- **MINOR-1: cited log not committed.** `docs/r1/reports/g5_p11_c15_recoverage_20261205/EXECUTION_RECORD.md:80` cites
  `synthetic-lane.log` as the source for runtime and `rc=0`, and `MANIFEST.sha256:14` lists it
  (`f6ca6429…bb16`). The file is not in the commit, so `shasum -c MANIFEST.sha256` fails on that line. The original
  rehearsal record did commit its `synthetic-lane.log`. The substance is unaffected: under `set -euo pipefail` the
  final `result.sha256` exists only if every earlier step succeeded, and my rerun reproduced `rc=0`. Fix: commit the
  log, or drop it from the manifest and the citation.

### NIT
- **NIT-1** `EXECUTION_RECORD.md:38`: "it also refused nothing and reported no T1 test-release or duplicate train/dev
  row". `authority.py` prints only the cell digest. Those absences follow from its rc 0
  (authority.py:24–27), not from anything it reports.
- **NIT-2** `result.out.sha256:1–4`: this file is outside the SPEC block. It uses `out/` paths that do not match the
  committed layout, so it cannot be checked with `shasum -c` in place. `EXECUTION_RECORD.md:79` also omits the literal
  `OUT` path. The spec asks for the "exact command"; the omission is harmless on a PASS.
- **NIT-3** synthetic.py:242–249 (accepted package, not the record): "zero opens" means zero Python audit-hook `open`
  events under the three seal/run roots. Directory stats or listings and `git` subprocess reads are not recorded, and
  `assembly_outputs` is a literal guarded by the `require`. Together with the `SealedTree`/`sealed_run_checks`
  tripwires and the access-log scan, this supports the spec's "zero opens" for both controls. No change is needed
  for this execution.

## Recomputed hashes

| Item | sha256 |
|---|---|
| SPEC.md | `a2eb62cb23753e44a7c341b2e8d02ab22550de805c9211cec2034813a768cacf` |
| authority.py | `d8f9e50f557e43fc66b4810b7802279ffc6664c5eadc25751f9bdbad6e9dc37c` |
| synthetic.py | `1e4bbde156a3d9e53ee3820f9f34b8e6fa3125f243f12852c932ff43964a2bf7` |
| original roster.py | `19476b89ee5e8bd286a516163aa167865b343ffb951cea16ff23ccaf779c0e24` |
| candidate-code manifest | `ba44d7875adacc69ece1b02eb21d4a9115ad6fa8cfa0dc685209f3561193c344` |
| package.sha256 | `fd3a48b72bed881a82f7da40a6b572e4df0c3a9423e67e49fcfb80407f62eb5b` |
| author-cell digest (authority.py output) | `5b00a49ac1a7f777a26ab7d3f2dc58ae3681f69dc7b9cdb847955b1f71328c7d` |
| author-decision.sha256 (file) | `20cf86ac390815a6f7700e00acaea44a0cb4f4d1172315ef40e721d22b06834a` |
| published-PLAN.md | `b1077f2b63d8e1a6fde09ec221256ade3189d2981eda1d1ff02654fc0306b9e2` |
| committed synthetic.json | `45cf2765afb41c5ab903d69d66a43f92b9d7c8057384fff568f033052a3edfe9` |
| committed result.sha256 (file) | `9d34a6500cb3fb8b6e91a9800b81669005621b2236afa04153f80d0c16c9abf8` |
| committed MANIFEST.sha256 (file) | `df03be46312369329ff25a63ced686a8c4bab83124aec3a1fd7c391bc58aa5ae` |
| reviewer rerun synthetic.json | `63195067c6f61ecfa7b5063c78d11c9f0581fde9218985354d4702695fe1b516` |
| reviewer rerun result.sha256 (file) | `e99a8763f41c48923a55c16d52c5546e6707123afccb03f230693b09c1c21417` |

## Conclusion

The record ran exactly the spec's procedure at the published commit. All four bindings hold, and the candidate
manifest recomputes to `ba44d787…`. Both raw-digest controls STOP node-specifically before any seal API call, any
seal or run-root open, any access log or any output. Both positive cases pass. An independent rerun reproduces every
verdict and every content-addressed digest. The release-package rebind and the T1 train/dev rerun still need their
own coordinator card, as the record states. MINOR-1 should be fixed in the record but does not affect acceptance.

FINAL VERDICT: ACCEPTED WITH MINORS @ d1d8073ec2b810f726c5e57826f3ea93f0d2ac59
