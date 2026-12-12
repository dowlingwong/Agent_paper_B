# D.3c pre-declaration R2 — independent tier-E review (2026-12-12)

**FINAL VERDICT: ACCEPTED AS A DRAFT.** P1–P5 are satisfied for draft review.
There are no blocking, major or minor findings. One non-blocking P5 wording
note is recorded below. This verdict is not a signature, smoke authorization,
launch authorization or permission to read a label, test or evaluation value.

## Exact target and references

| Item | Value |
|---|---|
| Candidate worktree | `/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/d3c-b3-rebind-20261212` |
| Candidate commit | `d1891958269b4f6493bfe0a7b2f8b525b8006a07` |
| Candidate tree | `ae3f1d0f5855677bb1b3a0097ac23fb6e9da4e1d` |
| Base commit | `33e4625f6af8b04a4745f08508b0440cef783d47` |
| Base tree | `73439d284dfa7384b3e43322c71eac469c5aadd8` |
| Reviewed file | `docs/r1/authorizations/D3C_PREDECLARATION_DRAFT_20261212_R2.md` |
| Reviewed-file SHA-256 | `b9c727544f9f74425b1e929120073b18d3af673acc775939096204f443a78f0e` |
| Governing review | `docs/r1/reviews/D3C_DRAFTS_CLAUDE_REVIEW_20261212.md` at base, SHA-256 `871e440492374d91a261c97f38fc90a0b0e1804b3e6bdb0332c40a435de8ea41` |
| Writer smoke-fix reference | `d9adc780192d0b75357ab302331e9f592ec4a2d1`, `D3C_SMOKE_AUTHORIZATION_DRAFT_20261211.md` SHA-256 `42927511a001016d4acd7fcebe3aac3fbd6908cb7a6560f856e1d88960255cc5` |
| Signed D.3b reference | `docs/r1/authorizations/d3b_20261208.md` at `b7de127af082c7852323fd0884fbff24c2d019e8`, SHA-256 `3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4` |
| Independent review worktree | `/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/d3c-predecl-review-20261212` |
| Independent review branch | `review-20261212-d3c-predecl-r2` |

The candidate commit has exactly one parent, the stated base. The complete
`base..target` diff adds only the reviewed R2 file. The candidate worktree was
clean before and after these checks.

## Method and limits

I created a separate worktree at the exact target commit and reviewed the file
and its referenced code, records and Git objects independently. Harness objects
were checked in a temporary bare clone of
`dowlingwong/autoresearch_harness`; the pre-existing local harness checkout was
not modified.

I ran no pytest, test suite or other suite. The only executable checks were the
allowed C9 namespace checker and fixture checksum verification, plus read-only
Git, hashing and JSON/roster checks. I did not edit candidate files, start a
host, lease, server or job, or read a sealed label, test partition or evaluation
value. The Writer smoke draft is used here only to cross-check S2/S3 and the
S5/S6 wording; this review does not accept that separate draft or any unbuilt
smoke unit.

## P1–P5 and S2/S3 disposition

| Item | Result | Evidence |
|---|---|---|
| P1 — rebind to published main/tree | **PASS** | Remote `origin/main` is `33e4625f6af8b04a4745f08508b0440cef783d47`; its tree is `73439d284dfa7384b3e43322c71eac469c5aadd8`. The R2 `base`, `paper_code_candidate` and `paper_code_tree` fields match. The per-call stack entered main through first-parent merge `8d7b1a3ebfb9b378a9dc4f162754dc1f9419c9e4`; its second parent contains `53f38821fbb979b679e72de750d8e7b655ad605b`. Every change from `8d7b1a3e` to `33e4625f6` is under `docs/`, so the 29 Paper B file pins are unchanged. |
| P2 — publication evidence | **PASS** | R2 cites the per-call review instead of saying the gate remains before main. The review file hashes to `4b155c9f4286331698d577ae1dfd71f2cb62cdf87ea99efe3c9b1a2aadf8d95a` at both `377c27b1` and base. It records Paper B 89 = 89 FAILED/ERROR IDs, harness 45 = 45 IDs, and zero new IDs in both matched lanes. R2 explicitly does not claim a new full-suite run. |
| P3 — exact C6 cost wording | **PASS** | R2 states that when start equals final C6 runs the ten start-tree audits once and reuses them as final audits: “10 runs, not 20; D.3 runs none”, with `Y = 0` enforced. `r1/c3/d3c_audit.py:287-303` performs one ten-seed `audit_tree` and aliases `start_runs = final_runs`; `r1/c3/d3c_outcome.py:657-658,716-717` refuses nonzero Y for identical start/final configurations. |
| P4 — A5 fallback, card ownership and sigma | **PASS** | The fallback/failure text matches signed D.3b and `d3_sidecar_failures/v2`; the card-ownership and admission text matches Writer's S5/S6 fixes and C8; the two sigma quantities are correctly distinguished. Details below. |
| P5 — pending fields and preconditions | **PASS, with informational wording note** | `smoke_receipt_sha256`, `launch_paper_commit` and `signed_by` remain explicit pending fields. §8 adds the S2 live-driver pin, the S3 final-fixture receipt on harness `100dd560`, independent acceptance, “a SKIP of any required test is a failure”, no automatic Q6(d), and publication of the signed smoke note and launch-binding addendum with no placeholder pins. The measured placement/projection remain gated on the smoke. |
| S2 — live smoke driver | **PASS as a precondition; unit remains pending** | R2 does not claim a driver exists. §8 requires its pin and independent acceptance before signature or launch, consistent with Writer's pending driver row and signed-note hash/`approved: true` refusal requirement. |
| S3 — final fixture receipt on launch harness | **PASS as a precondition; unit remains pending** | R2 requires the final-fixture receipt on `100dd560`, independent acceptance, and treats any required SKIP as failure. It does not misstate the current two fixture skips as a PASS. |

## Independent checks

### Pins, ancestry and accepted bytes

- Recomputed all **33 path pins**: 29 Paper B files at `33e4625f6` and four
  harness files at `100dd560a3819853aebe2d366eca581e0bd3014a`. All match.
- Accounted for all **37 distinct SHA-256 values** in R2: the 33 path hashes plus
  the superseded draft, per-call review, A1 fallback constants and A5 composite
  deployment digest. All match their named sources.
- Resolved all **26 distinct 40-hex commit/tree IDs** across the Paper B and
  harness repositories. All ten candidate-to-independent-review ancestry
  relations named in R2 pass.
- Harness tree `43d9078b2fa514efc3c1a982073d196cffd855aa` and integration tree
  `2f978b934612cbd09ca9999ab9db901b86b918d0` match. `0af0a49c..100dd560`
  changes only `campaign_v2_diff.py` and the new provider test;
  `cbf7a003..100dd560` changes only D.3c harness files/tests. C1, C2, C3,
  `0af0a49c` and `cbf7a003` are ancestors of `100dd560`.
- Published C4, fixture, sidecar, C9, C7, C6, C8 and per-call runner bytes match
  their accepted candidate bytes. The fixed-fixture tree matches `b8081b6a`;
  `d3c_runner.py` matches `53f38821`; `g5_features.py` matches the published
  `8d7b1a3e` B1/B2 bytes.

### P4 detail

- **Fallback/failure contract.** R2 uses `d3_sidecar_failures/v2`, the fixed
  Fashion-MNIST A1 table prior from
  `docs/r1/reports/arms_t1_20261206/a1_a2_constants.json` (SHA-256
  `6cb2199b2aee3ce6491cafcd1785269ca1e4e07b797381b00ee8cb2f6536965c`),
  `prior_unavailable` logging, a STOP only when strictly more than 1% of fresh
  A5 forecasts on admitted attempts use fallback, counting E1 and fresh E2 but
  not E2 reuse, digest mismatch as protocol STOP, and transport loss as sealed
  infrastructure loss with a fresh-path retry on the same GPU model. This
  matches the signed D.3b note and `r1/c3/d3_sidecar.py`.
- **Card ownership/admission.** R2 defines “a card to itself” as zero foreign
  compute processes under C8, treats the campaign worker and its own idle A5
  sidecar as own PIDs, makes an A5 budget hit with only that idle sidecar a
  proposal failure, requires per-campaign residence and own/foreign counts, and
  states the Q6(a) inequality
  `free MiB >= worker reserve + sidecar peak + headroom` with
  `max_foreign_processes = 0`. This matches Writer's S5/S6 text and
  `r1/c3/d3c_placement.py`; a busy card waits and no foreign process is touched.
- **Sigma contract.** The frozen controller constant for Fashion-MNIST is
  `sigma_node = 0.004375999475774913`; the bound G.1b summary value used for C7
  outcome normalization is `sigma_joint = 0.0040357128669948296`. R2 explicitly
  forbids interchanging them and returns any difference from signed D.3b
  treatment to the author. The values match the pinned constants and summary.

### C9 and fixture

- Reran `PYTHONDONTWRITEBYTECODE=1 python3.11 -B -m r1.c3.d3c_namespaces` in
  the exact-target worktree. The target adds only documentation, so the code is
  byte-identical to base. Output is byte-identical to
  `docs/r1/reports/d3c_seed_namespaces_20261211.json`, SHA-256
  `ca8bdb13b8d7d3efb4099bbdf7bfd8a206911f5574e760bebc30291c10e0c4c0`.
  The record reports PASS, 81 registry ranges, 36 production instance seeds,
  360 audit seeds, 5,760 verify seeds, and the separate smoke blocks.
- Independently checked all 36 roster rows against the seed formulas; all
  match.
- `shasum -a 256 -c SHA256SUMS` in `r1/tests/fixtures/d3c_fixed_smoke` passed
  **12/12** files.

### Authority and blast radius

- `base..target` adds only the R2 Markdown file. No code, fixture, signed note,
  PLAN row, arms-frozen record or launch binding changes.
- R2 reads `approved: false` and `frozen: false`, describes itself as a review
  candidate rather than an authorization, and introduces no runnable entry
  point.
- No Python code under `r1/` references either D.3c draft path. The document
  therefore adds no machine-enforced or procedural run authority by itself.

## Findings

- **Blocking:** none.
- **Major:** none.
- **Minor:** none.
- **Informational — P5 literal placeholders:** `sidecar_placement` and
  `reporting_threshold_gpu_hours` remain conditional rule expressions rather
  than literal `<pending>` values. They do not assert a measured route or
  projection, and §8 prevents signature until the smoke measures placement and
  replaces 150 GPU-h if higher. At signature fill, the reviewed measured route
  and projection should be written explicitly (or bound in the reviewed launch
  addendum) so conditional text cannot be mistaken for a final measurement.
  This is non-blocking for draft acceptance.

The S2 driver, S3 final-fixture receipt, engineering smoke receipt, protected
A5 artifact staging/rehash, launch-binding addendum, separate launch note and
author signature remain future gates. This review does not discharge them.

FINAL VERDICT: ACCEPTED AS A DRAFT @ `d1891958269b4f6493bfe0a7b2f8b525b8006a07` (tree `ae3f1d0f5855677bb1b3a0097ac23fb6e9da4e1d`), base `33e4625f6af8b04a4745f08508b0440cef783d47`.
