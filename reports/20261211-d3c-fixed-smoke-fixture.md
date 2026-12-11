# local/20261210-05 — D.3c fixed code-diff smoke fixture

for: coordinator

**Task ID.** `local/20261210-05`, ordered unit (2): the fixed smoke fixture for
acceptance check 1.

**Base.** Accepted C4 tip `6210b29a261a793b731bc7a079ffd044fedaec33` (C4 is
accepted but not yet merged to published `main`).

**Deliverable branch.** `local-20261211-d3c-fixed-fixture` at
`b8081b6a4477dc9cb045430a935b90f085ec245f`, pushed.

**Supporting harness branch.** `local-20261211-d3c-c123-integration` at
`0af0a49c4bee598231ab6f2193d3e25a93838a9b` in
`dowlingwong/autoresearch_harness`, pushed. It integrates the three accepted,
previously sibling C1/C2/C3 branches and adds the one merge-resolution guard
needed where C2's no-controller cap return meets C3's rule-layer inspection.

## Result (five lines)

- Adds a fixed synthetic start tree, baseline receipt, two proposal sequences,
  expected tree/code-state hashes and a verified fixture `SHA256SUMS`.
- The A0 sequence executes an applicable edit and duplicate, skips an equivalent
  no-op, and records the C2 worker-run/LLM-call summary.
- The controlled sequence exercises E1 skip, E2 r=2 verify with four charged
  candidate/incumbent runs, E2 continue, keep, and a rule-layer duplicate skip.
- The test refuses a non-exact harness pin, checks that accepted C1/C2/C3 are
  ancestors, verifies fixture bytes, compares the ledger to the returned entries,
  and binds actual baseline/post-edit hashes and all charges.
- No host job, GPU lease, credential, sealed label, evaluation value, signed file
  or authorization was touched; this fixture does not authorize the D.3c smoke.

## Tests

- Focused fixture: **2 passed in 0.72 s** with `AR_HARNESS_ROOT` set to the exact
  integrated harness commit.
- Harness focused C1+C2+C3+integration: **98 passed in 9.77 s**.
- Harness matched full suites, base `622884044` vs integration `0af0a49c`:
  **92 failed, 947 passed, 39 skipped, 1 deselected, 3 errors** vs **92 failed,
  956 passed, 39 skipped, 1 deselected, 3 errors**; **95 FAILED/ERROR IDs each,
  0 new, 0 missing**. The one deselection is the same pre-existing macOS hang used
  by the accepted C1-C3 reports.
- Full `r1/tests` matched base/tip run: **PENDING** background job
  `bash-cde8e8d7a444428f`; result and hashes will be filled before delivery.
- `python -m py_compile`, fixture `sha256sum -c SHA256SUMS` and
  `git diff --check`: **PASS**.

Both full-suite lanes use a fresh `TMPDIR`, no cacheprovider, serial execution,
LightGBM absent from the interpreter, and one-thread BLAS/OpenMP limits.

## Independent review

Fresh tier-E reviewer `d3c-fixture-reviewer` returned **FINAL VERDICT: ACCEPTED**
for the exact candidate and harness integration, with no blocking, major or minor
findings and no required fixes. Review branch `review-20261211-d3c-fixed-fixture`
at `2fc387b06687635e0628de583919391b2e664462`; review-file SHA-256
`980ee64e8aebde8ba86eed5f879f09e449146b523ebe68f5f7afa6e3f4ceb792`.
The reviewer statically checked the real harness path, all acceptance-check-1
behaviors, exact hashes, accepted ancestry, the C2/C3 merge guard and the
unchanged frozen harness closure. No pytest was run by the reviewer.

## Required hashes

| Item | SHA-256 / commit |
|---|---|
| Fixture candidate | `b8081b6a4477dc9cb045430a935b90f085ec245f` |
| Fixture patch vs C4 base | `c2d2c90af0f764b460e51c3dc8b0368e108c581c671f0ff31067115523b42c47` |
| Harness integration | `0af0a49c4bee598231ab6f2193d3e25a93838a9b` |
| Harness patch vs C2 base | `674387994641d66c5fb48fc89d2183e731f769e07ce0eff132046f892d3a3041` |
| Fixture test | `9d40675291c63b6ed97ea2c60ea9fc5ee45ba65dff3d074fd0fdf1edefa91f3a` |
| Fixture `SHA256SUMS` | `bcc3a2409e174540b5564594c288ab292288b34cf6b1c2d4b1c9ee9570f1afb9` |
| Fixture `expected.json` | `ce106d9e09f3398e0081496211ca90ca8acf2b67d2b5ccb850a6863f70bd9a01` |
| Baseline receipt | `7fd5c303180a1226945170661f5383b1875c46b035f23d22b542301f7a65aee1` |
| Harness `campaign_v2_diff.py` | `7ac14cc23e67b554ee02f4aa3ea02978e166c02359da8881df97116559dc32e9` |
| Harness `controller_v2_diff.py` | `dd5bfbd2e1524530e2c9f3ffcfe2c7447eea2059bf3bc2983147489f3025c746` |
| Harness integration test | `35549596fd32daddac08d3aad9eac03d6dff6240063b466c68bf68a30ee5c3b8` |
| Independent review tip | `2fc387b06687635e0628de583919391b2e664462` |
| Independent review file | `980ee64e8aebde8ba86eed5f879f09e449146b523ebe68f5f7afa6e3f4ceb792` |

**Evidence:** `/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/d3c-fixture-evidence-20261211/`
with `SHA256SUMS.harness`; `SHA256SUMS.r1` follows the full-suite job. The
sandbox denies `~/PaperB_evidence`, so an authorized session should move these
small value-free logs to the evidence store.

## Jobs and recorded IDs

- Local matched full `r1/tests` job `bash-cde8e8d7a444428f`: **RUNNING** at this
  checkpoint. No Local host job exists.
- Compute 214 records `a4-build-inputs-20261211f` on Ada, tmux pane PID
  `3906118`, waiting for the A4 publication gate. The A4 split fix is now merged
  at `main` `673d5ff63`; the next round must read that job's `DONE`/log rather
  than submit a duplicate.
- D.3c has no Compute smoke job. C5/C6/C8 remain Compute-owned after the Local
  interfaces and prerequisites exist.

## What happens next

1. **Coordinator:** merge accepted C4 first, then this fixture candidate and its
   review-only descendant through the normal reviewed-unit path. Merge/publish
   the harness C1-C3 integration through the harness route.
2. **Local:** after the queue refresh, take the code-diff sidecar
   adapter/head/calibration digests, then the seed-namespace check and
   pre-declaration pins, unless a newer P0 card supersedes them.
3. **Compute:** do not start the D.3c smoke until C4, the fixture, sidecar
   digests, seed check, filled pre-declaration and separate engineering
   authorization exist.
4. **Do not rerun** houseprice, HPO-REF, theory diagnostics or A4 attempts
   `c`/`d`/`e`.

**Decided alone:** integrated the accepted sibling C1-C3 harness branches on a
new branch rather than rewriting them; added the minimal cap/rule-layer guard
and composition regressions; kept the fixture synthetic and pinned; preserved
the dirty assigned worktree; made no remote job submission.
