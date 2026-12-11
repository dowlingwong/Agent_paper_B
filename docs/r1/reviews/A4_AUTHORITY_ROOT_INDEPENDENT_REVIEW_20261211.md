# Independent tier-E review — A4 authority/execution root separation

## Target and scope

- Task: `local/20261210-01` — coordinator/Compute 221 authority-root blocker.
- Candidate branch: `origin/local-20261211-a4-authority-root`.
- Exact reviewed tip: `265d16162c1e1738d5677dcf0b1894fb7d18cb64`.
- Base: `8ca9f302cff69940f9906e5aaa5addea28f0a00b`.
- Review branch: `review-20261211-a4-authority-root`.
- Scope: the complete one-commit, two-file delta in `r1/c3/a4_run.py` and `r1/tests/test_c3_a4_run.py`.

The reviewer did not write or edit candidate code, did not touch the assigned dirty parent worktree, and did not push or modify the candidate branch or main. No credential, sealed-data, label, or evaluation-value file was opened. Review used read-only diff/source inspection, exact-scope and hash checks, AST parsing, the coordinator-supplied matched-suite evidence, and one post-completion focused run of the assigned test file. Test fixtures exercised by the focused run are synthetic.

## Findings and disposition

1. **Blocker: none. Major: none.**
2. **Authority and execution roots are separated correctly.** `_execution_root()` derives the checkout containing the executing `a4_run` module. `_verify_code_commits` now calls `F.verify_code_review_commits(root, code_commit, code_review_commit)` without `head` at the authority root, then independently reads `HEAD` with `git -C <execution_root> rev-parse --verify HEAD` and requires exact equality with `code_commit`. A mismatch raises `ProtocolStop`; missing Git, subprocess, OS, and decoding failures are also converted to fail-closed `ProtocolStop`.
3. **Authority reads remain rooted at `repo_root`.** `load_authorized_inputs` passes `repo_root` to `_check_authorization` and as `root` to `load_signed_manifest`. The authorization checker therefore reads the signed note, PLAN row, amendment, primary record, and published-main comparisons from the authority checkout. `F.verify_code_review_commits` still requires both commits to be published ancestors of `origin/main`, the review to descend from code, the review delta to contain only `docs/r1/reviews/*.md`, and exactly one accepted binding to the exact code commit.
4. **Release-guard plumbing uses the authority root.** The CLI constructs every build/predict/replay/score guard as `lambda: F.test_release_rows(Path(args.repo_root))`. `F.test_release_rows` passes that root to `release._committed`, whose Git and working-file checks are explicitly rooted. No CLI path falls back to the executing checkout or ambient `release.REPO` for the release guard.
5. **The build-inputs execution binding is preserved.** `build_inputs` still defaults `repo_root` to the executing checkout and, when it loads the primary record itself, calls `_verify_code_commits(repo_root, ..., execution_root=repo_root)`. Thus the build path retains its original same-root execution HEAD check rather than inheriting the new runtime authority-root separation. The new unit test asserts the exact `(root, execution_root) == ("execution-root", "execution-root")` call.
6. **The synthetic end-to-end test covers the reported ordering failure.** It creates a real separate Git checkout detached at the execution code commit before the authorization/note is published, verifies that the authorization is absent from that execution checkout, publishes the later authority state, and points `_execution_root` at the separate checkout. It then runs `load_authorized_inputs -> predict -> replay -> score` with authority-root authorization and release guards. A negative assertion confirms that using the later authority HEAD as the execution root fails with `running HEAD differs`. The test finishes by publishing PRE-SELECT and running `F.check_record(..., root=p.root, artefact_root=root)` from the authority checkout.
7. **Fail-closed behavior is retained.** The signed manifest digest is checked before feature/receipt loading; authorization is checked before manifest loading; malformed or unpublished review commits remain refused by the unchanged freeze verifier; execution HEAD mismatch or unavailable Git is a protocol STOP; and the pre-existing test-only `primary` injection hook is unchanged and is not used by the production CLI.
8. **Frozen and signed scope is unchanged.** The candidate changes only the runner and its test file. `release.py`, `a4_freeze.py`, `a4_contract.py`, `arms_freeze.py`, the signed A4 amendment, authorization draft, confirmed primary record, and PLAN are byte-identical to base. No signed file or release implementation was modified.
9. **Handoff documentation is semantically complete.** The module docstring now states that runtime authority reads and release guards use the separate published-main `--repo-root`, execution HEAD comes from the detached code checkout, and post-run `a4_freeze.check_record` must run from the authority checkout. A duplicated heading underline is cosmetic only and has no semantic effect.

This verdict accepts this code delta only. It does not authorize an A4 run, a supplementary freeze, or any test/evaluation release.

## Test evidence

### Focused test

Run once after the coordinator reported matched-suite job `bash-c289b8f64fd34941` complete:

```text
TMPDIR=/tmp/a4-root-review-focused.yvPgve PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python -m pytest -q -p no:cacheprovider -rfE r1/tests/test_c3_a4_run.py
```

Result: **94 passed, 1 skipped in 42.82s**, exit code **0**. Log: `/tmp/a4-root-review-focused.yvPgve/focused.log`; SHA-256 `1abbb4841c40116826723177c2d4ab8359a2c94dca3660e1b1e4c3ad7678c275`.

### Matched full suite

The coordinator supplied the following matched base/tip evidence under `/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/a4-rootfix-evidence-20261211/`; the reviewer did not rerun the full suite.

| Run | Exact commit | Result | FAILED/ERROR IDs | Log SHA-256 |
| --- | --- | --- | --- | --- |
| Base | `8ca9f302cff69940f9906e5aaa5addea28f0a00b` | 145 failed, 5355 passed, 184 skipped, 2 warnings, 27 errors in 723.73s | 172 | `dea614c6d6f27685433f89a806ac88ff82bde95c1de759e402f0609069edaf2b` |
| Tip | `265d16162c1e1738d5677dcf0b1894fb7d18cb64` | 145 failed, 5356 passed, 184 skipped, 2 warnings, 27 errors in 738.09s | 172 | `aa6aafed55477035c4f4fc5632a858ceac37088cffe088d520e13071f4baeb3e` |

The base and tip FAILED/ERROR ID files are byte-identical (172 IDs each, SHA-256 `c90202bddebef2db20bed55eb5aefdeee0efa28b6d5524177d52a137e6c4a6ef`), with **0 new** and **0 missing** IDs. The single additional tip pass is the new focused regression test. `suite-summary.json` SHA-256: `3a0c6f6d60081034ecb1313eb8aa4121b0ec0eb8d2073e9701bb940c2ee011e1`.

`git diff --check 8ca9f302cff69940f9906e5aaa5addea28f0a00b..265d16162c1e1738d5677dcf0b1894fb7d18cb64` passed, and both changed Python files parsed successfully.

## Required hashes

| Item | SHA-256 / commit |
| --- | --- |
| Base commit | `8ca9f302cff69940f9906e5aaa5addea28f0a00b` |
| Base tree | `bf25a9665d709c51b3ab6f1dee54e82368fb1253` |
| Exact reviewed tip | `265d16162c1e1738d5677dcf0b1894fb7d18cb64` |
| Reviewed tip tree | `84a7f64dcfb4f53fe8d6c395d8a565c91e93aa68` |
| `r1/c3/a4_run.py` at tip | `8e9345fe252f9a2ee0cf3ac919eccc89776cce38abb7b91021029ac4855f4332` |
| `r1/c3/a4_freeze.py` at tip | `c9bee210fc101a47ab00a8af769a690d7d3a1255599b81271ccb8e7b087cadc8` |
| `r1/c3/a4_contract.py` at tip | `8eebc6e83e28f28b9748796e79ea419fa0e3a183ec67077b5961e5c7a4070287` |
| `r1/c3/release.py` at tip | `5b5f6d4f397765bfc997c3ef39ef2b56c698f5e5130acf7d413968cc0672b993` |
| `r1/c3/arms_freeze.py` at tip | `2676cff80a52f727d9a30576124956010d22836e08663ef76cadeb1b12c18ecd` |
| `r1/tests/test_c3_a4_run.py` at tip | `9c4f36800afeef8405d8974a0d7c4769416eb7e78e70ece93132339e5f756d2d` |
| Signed A4 amendment | `139339a65afb5b760ee32e4f8bfaf8ede5a5a79fa101d7123cd7ef47839617f9` |
| A4 authorization draft | `4727cb4d00e590bf430a52c3fffe59613ee25934924edf10f3c3b4a17786452a` |
| Confirmed primary arms record | `4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178` |
| `docs/r1/PLAN.md` at tip | `bbba8e873b6d92c3e00f78d28dd274eadfc41abf84494fb6168594cfce4cd674` |
| Focused test log | `1abbb4841c40116826723177c2d4ab8359a2c94dca3660e1b1e4c3ad7678c275` |
| Base full-suite log | `dea614c6d6f27685433f89a806ac88ff82bde95c1de759e402f0609069edaf2b` |
| Tip full-suite log | `aa6aafed55477035c4f4fc5632a858ceac37088cffe088d520e13071f4baeb3e` |
| Base FAILED/ERROR IDs | `c90202bddebef2db20bed55eb5aefdeee0efa28b6d5524177d52a137e6c4a6ef` |
| Tip FAILED/ERROR IDs | `c90202bddebef2db20bed55eb5aefdeee0efa28b6d5524177d52a137e6c4a6ef` |
| Matched-suite summary JSON | `3a0c6f6d60081034ecb1313eb8aa4121b0ec0eb8d2073e9701bb940c2ee011e1` |

## Structured binding

```json
{
  "schema": "r1_c3_independent_review_binding/v1",
  "verdict": "ACCEPTED",
  "task": "local/20261210-01",
  "code_commit": "265d16162c1e1738d5677dcf0b1894fb7d18cb64",
  "base_commit": "8ca9f302cff69940f9906e5aaa5addea28f0a00b",
  "candidate_branch": "origin/local-20261211-a4-authority-root",
  "a4_run_sha256": "8e9345fe252f9a2ee0cf3ac919eccc89776cce38abb7b91021029ac4855f4332",
  "a4_freeze_sha256": "c9bee210fc101a47ab00a8af769a690d7d3a1255599b81271ccb8e7b087cadc8",
  "release_sha256": "5b5f6d4f397765bfc997c3ef39ef2b56c698f5e5130acf7d413968cc0672b993",
  "test_sha256": "9c4f36800afeef8405d8974a0d7c4769416eb7e78e70ece93132339e5f756d2d",
  "test_evidence": {
    "focused": {
      "summary": "94 passed, 1 skipped in 42.82s",
      "exit_code": 0,
      "log": "/tmp/a4-root-review-focused.yvPgve/focused.log",
      "sha256": "1abbb4841c40116826723177c2d4ab8359a2c94dca3660e1b1e4c3ad7678c275"
    },
    "full_suite": {
      "base": {
        "summary": "145 failed, 5355 passed, 184 skipped, 2 warnings, 27 errors in 723.73s",
        "failure_error_ids": 172,
        "log": "base.log",
        "sha256": "dea614c6d6f27685433f89a806ac88ff82bde95c1de759e402f0609069edaf2b"
      },
      "tip": {
        "summary": "145 failed, 5356 passed, 184 skipped, 2 warnings, 27 errors in 738.09s",
        "failure_error_ids": 172,
        "log": "tip.log",
        "sha256": "aa6aafed55477035c4f4fc5632a858ceac37088cffe088d520e13071f4baeb3e"
      },
      "new_failure_error_ids": 0,
      "missing_failure_error_ids": 0,
      "comparison_log": "suite-summary.json",
      "comparison_sha256": "3a0c6f6d60081034ecb1313eb8aa4121b0ec0eb8d2073e9701bb940c2ee011e1"
    }
  }
}
```

FINAL VERDICT: ACCEPTED @ 265d16162c1e1738d5677dcf0b1894fb7d18cb64
