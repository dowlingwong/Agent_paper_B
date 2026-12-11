# local/20261210-05 — D.3c pre-declaration pins (policy-independent unit)

for: coordinator

**Task ID.** `local/20261210-05`, ordered unit (5): fill the D.3c
pre-declaration pins that do not depend on the two open author policies.

**Base.** Published `origin/main`
`dfe9668299392abab03a6e05b081f450bf3e6dce`; coordinator queue
`49c5c4c60c8e3f237508c91dbdaef8856754e0d5`; Compute report tip
`e501a89c616f87683aa540466950edb470985921`; Local report parent
`58c9e46decfc2ffeff9a87d4b42027941e4ad29e`.

**Deliverable branch.** `local-20261211-d3c-predeclaration-pins` @
`6424341a36a68a3b8d8dc1b165cb9739b42b4bad`, pushed. It adds
`docs/r1/authorizations/D3C_PREDECLARATION_DRAFT_20261211.md` and leaves the
older reviewed draft unchanged.

**Review branch.** `review-20261211-d3c-predeclaration-pins` @
`4950c36e860277aa2c68e5ed0e9a1ff4546d7990`; review file
`docs/r1/reviews/D3C_PREDECLARATION_PINS_INDEPENDENT_REVIEW_20261211.md`,
SHA-256 `e092f9803713eac52b046cc11209284101cfb934bbe82e477aeed9f4a935fb6b`;
**FINAL VERDICT: ACCEPTED** for the exact docs-only candidate, with no
blocking, major or minor findings and no required changes.

## Result (six lines)

- **Pinned draft delivered.** The new dated draft fills Q1–Q8, harness and
  paper-code candidates, module/artifact hashes, sigma source, release and
  cross-host receipts, the 36-instance roster, audit/verify seed laws and the
  C7 analysis binding.
- **No policy was chosen.** `baseline_policy`, `verify_seed_policy` and the
  policy-dependent fixed verify call index remain explicit author-decision
  slots. A design-only follow-up scopes the harness unit required if
  `per_call` is selected.
- **Prior review bytes preserved.** The 30 Nov draft and its accepted review
  stay unchanged; the new file supersedes them only for the next review.
- **Pin validation passed.** All 34 distinct SHA-256 values and 22 full commit
  pins resolve to the named sources; review ancestry and integrated interface
  byte identity were checked.
- **No run or job.** No host, lease, server, scheduler job, model call, label,
  test/evaluation value or signed file was touched. D.3c smoke remains
  unauthorized.
- **Publication gates remain.** Coordinator publication/full-suite comparison,
  the two author policies, the selected policy's implementation, the separately
  reviewed/signed smoke authorization and the smoke receipt are still required.

## Tests and validation

This is a documentation-only tier-E unit; no executable changed and no full
`r1/tests` suite was run or re-claimed.

| Check | Result |
|---|---|
| `git diff --check` | PASS |
| Distinct SHA-256 pins in draft | 34 found, 34 matched named file/artifact sources |
| Full commit pins in draft | 22 found, 22 resolve in Paper B or the harness clone |
| Paper B review ancestry | all six review tips descend from their exact candidates |
| Harness ancestry | C1/C2/C3 are ancestors of integration `0af0a49c` |
| Integrated C4/fixture/sidecar/C9/C7 bytes | match accepted individual tips |
| C9 deterministic rerun at `717f54500` | byte-identical to committed PASS record |
| Fixture `sha256sum -c SHA256SUMS` | 12/12 files OK |

The C9 rerun used the existing Python 3.12.8 environment with SciPy 1.18.1 and
produced SHA-256
`ca8bdb13b8d7d3efb4099bbdf7bfd8a206911f5574e760bebc30291c10e0c4c0`, identical
to `docs/r1/reports/d3c_seed_namespaces_20261211.json`.

## Independent review

Fresh reviewer `d3c-predeclaration-reviewer` did not write or edit the candidate.
The review branch is a direct child of `6424341a` and records **FINAL VERDICT:
ACCEPTED** with no blocking, major or minor findings. The reviewer accounted for
all 22 full commit/tree pins and 34 SHA-256 values with 264 read-only assertions,
reran the C9 checker to a byte-identical PASS record, verified all 12 fixture
hashes, and confirmed the unresolved policy slots and outstanding full-suite
publication gate. The review confers no smoke, evidence or publication
authorization.

## Required hashes and commits

| Item | SHA-256 / commit |
|---|---|
| Published main base | `dfe9668299392abab03a6e05b081f450bf3e6dce` |
| Coordinator queue | `49c5c4c60c8e3f237508c91dbdaef8856754e0d5` |
| Compute report tip | `e501a89c616f87683aa540466950edb470985921` |
| Local report parent | `58c9e46decfc2ffeff9a87d4b42027941e4ad29e` |
| Deliverable tip | `6424341a36a68a3b8d8dc1b165cb9739b42b4bad` |
| New pre-declaration draft | `fb663aa94a698e13ecb9b05e4dfa9a2ce55444f5ab74df9ac9128b8d9de31c01` |
| Superseded 30 Nov draft | `588c7d6e19e2fd0e2e1e659a9d41851c1c4858b9a83751a8bd57cd8993d22b4a` |
| D.3c integrated code candidate | `717f54500c4a30dc8d184e4d3de195fef35406fa` |
| D.3c integrated code tree | `276e6d92e833852700bdc4dca0022bc924943e15` |
| Harness integration | `0af0a49c4bee598231ab6f2193d3e25a93838a9b` |
| Harness tree | `2f978b934612cbd09ca9999ab9db901b86b918d0` |
| C7 analysis module | `da298be13b8a38a8339dfa1c3de67484da7a4031cd2d58cc36e65faa717466ca` |
| C9 PASS record | `ca8bdb13b8d7d3efb4099bbdf7bfd8a206911f5574e760bebc30291c10e0c4c0` |
| G.1b sigma summary | `945abc0a7ced28a7ffa27905c3282b7ad4b25ed6f9c49de01ca7c595491e7a67` |
| G.1b sigma runs | `1f56c0681d3a6cbd8005b3ee45da4ef2680d9354c869a0d16433b72afc971385` |
| Arms-frozen record | `4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178` |
| A5 deployment manifest | `8f507a54d4b79459236667b65a15db96ba12bbf49705177c508960143f21ffcd` |
| A5 composite digest | `a27ed3f1cd136a8aaef6104f84d40c39defa7ecee3138b7b3a75a00c14caea0e` |
| T1 train/dev release summary | `8062f16a433bde9b6ebfd6e01e7ed800d992661c365004137feebb19bcdfad28` |
| Smoke specification | `7db7efe3bbdbdd5c3a068d4231d96257e2aa16ee021142df795cacf4c089d4d9` |
| Fixture manifest | `bcc3a2409e174540b5564594c288ab292288b34cf6b1c2d4b1c9ee9570f1afb9` |
| Review branch tip | `4950c36e860277aa2c68e5ed0e9a1ff4546d7990` |
| Review file SHA-256 | `e092f9803713eac52b046cc11209284101cfb934bbe82e477aeed9f4a935fb6b` |

## Jobs and recorded IDs

- Local Harness background jobs: **none active** at delivery.
- Compute 227: **no D.3c smoke, production, lease, server or scheduler job**;
  no job ID exists. Do not infer one from the code delivery.
- Last completed A4 input job: `a4-build-inputs-20261211l`, remote tmux pane
  PID `2467940`, root `/data1/zli538/a4_build_inputs_20261211l`, `rc=0` at
  `15:29:05Z`. **Do not rerun it.** A4 still awaits the author's run signature.
- Houseprice `local/20261126-01` / `local/20261127-27` is closed and published;
  it is not the next task and must not be rerun.

## Queue and ownership after this delivery

| Item | Status and next action |
|---|---|
| D.3c pre-declaration pins | Delivered on `6424341a`; coordinator review/merge. No signature yet. |
| D.3c C1–C9 code | Accepted candidates exist; coordinator publishes in dependency order and runs the required full-suite base/tip gate, especially for C5/C6/C8. |
| Baseline policy | **AUTHOR DECISION.** `counted_in_w` or `separate_shared_setup`. |
| Verify-seed policy | **AUTHOR DECISION.** `per_call` or `fixed_pair`; if fixed, bind the call index. |
| `per_call` harness unit | **LOCAL/COMPUTE FOLLOW-UP IF SELECTED.** Design scope is in §7 of the new draft; no implementation started. |
| D.3c smoke authorization | Writer draft `writer-20261211-03-d3c-smoke-authorization` @ `b060b0c0d` is delivered; independent tier-E review and author signature pending. |
| D.3c smoke | **BLOCKED.** No job ID. Compute runs only after code publication, policies, final pins, signed engineering authorization and host/artifact checks. |
| A4 `local/20261210-01` | Code/inputs complete; **Author** signs the run authorization, Coordinator publishes, then Compute dry-runs and attempts once. No Local action now. |
| C1 `local/20261210-02` | Unit 5/chain check complete; full analysis waits for signed T0 test/evaluation release. |
| Paper C Q2 / theory diagnostics / houseprice | No Local runnable action; closed, design-only or dependency-blocked. |

## Worktree WIP inspection

The assigned worktree remains on `mac-screen-arff-content-20261127` at
`cb684870f939eec3a32b499a11a6bcce44d4dd57`. Its five modified tracked G.5 files
and eleven untracked historical G.5 files are unchanged. Tracked-diff SHA-256:
`dfd9e9e41b08eca8f40edeb0b37b126d989386fc69abeccf0bae51d885fc1506`.
No reset, branch switch, cleanup or commit was performed there.

## What happens next

1. Coordinator reviews/merges the accepted D.3c code stack and this draft in
   dependency order, records the final published launch commit, and completes
   the full-suite publication gate.
2. Author decides the baseline and verify-seed policies (and fixed call index
   if applicable). If `per_call` or `separate_shared_setup` is selected, Local
   implements the scoped follow-up with independent review and matched suites.
3. Writer's smoke authorization receives independent tier-E review and author
   signature; Compute then runs the separately authorized engineering smoke,
   stages/rehashes A5 artefacts and records any job ID.
4. Local fills the smoke receipt/final launch pins only after those prerequisites
   exist. No D.3c evidence campaign is authorized by this unit.

**Decided alone:** created a new dated draft rather than editing the reviewed
30 Nov bytes; bound bootstrap seed `20261211` for the accepted 10,000-draw C7
analysis; used isolated task/report worktrees; preserved the dirty assigned
worktree; made no remote job submission and left publication to `main` with the
coordinator.
