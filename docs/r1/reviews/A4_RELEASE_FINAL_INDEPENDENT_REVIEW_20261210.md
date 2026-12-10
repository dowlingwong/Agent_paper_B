# Independent tier-E review — final A4 release-binding split

## Target and scope

- Candidate branch: `local-20261210-01-a4-release-on-runner`
- Exact reviewed tip: `e2575bb277600efef8889fb06495bf4962a3f6d2`
- Base: `origin/main` `136976010589d2005829c740a9dbfc9149bbd21e`
- Review branch: `review-20261210-01-a4-release-final`
- Scope: the held two-record/omission release grammar, secondary reader, prerequisite proofs, C1 chain-check semantics, historical ordering, execution-head pin binding, and signed legacy release-pin exception.

The reviewer read the current task card, canon rules, next-phase runbook, relevant PLAN §10 rows, the signed amendment and supersession draft, and the complete candidate diff. No pytest or other test suite was run by the reviewer. Root supplied focused regressions separately; the matched full-suite result is reported on `coord/local`.

## Findings and disposition

- **No blocking findings.** Exact nested proof schemas are enforced: omission reasons are non-empty strings, and supplementary-proof `preselect` is an exact `{path, sha256}` pin equal to the record's pin.
- **Execution-head binding — closed.** Every effective G.5/A4/release-prerequisite pin must be byte-identical at the historical test-row commit and the actual receipt execution head, including when unit 5 is omitted.
- **Historical A4 state — closed.** A staged-freeze row at the historical authority commit requires an A4 disposition; pre-staged receipts remain valid; cross-tier disposition tuples must agree when both rows exist.
- **Legacy C1 exception — closed.** A chain receipt may use the original `release.py` pin only when its evidence predates the signed supersession file and the receipt commit itself carries the original bytes.
- **Ordering — closed.** Unit CONFIRM/A§13 code, A4 authority rows, chain rows and all evidence files are strictly ordered before the test row; the full evidence-commit map is recomputed.
- **Review contract — closed.** Supersession implementation/review commits use the same published, review-only descendant contract as the A4 runner.
- **C1 semantics — preserved.** Internally consistent failed campaigns are counted evidence, not a release STOP. The free-text chain report is bound by hash and never decoded.
- **S3 — preserved and held.** This tip has no signed G.5 code-pin supersession row, and its `release.py` differs from the original signed pin. This acceptance authorizes no A4 prediction/train-dev read and no test/evaluation release. No signed file changed; the authorization draft remains `approved: false`.

```json
{
  "schema": "r1_c3_independent_review_binding/v1",
  "verdict": "ACCEPTED",
  "code_commit": "e2575bb277600efef8889fb06495bf4962a3f6d2",
  "code_sha256": "48860f5871592b75e2d213c0e707bb458780958384f76f29fb36fd1bac40d908"
}
```

FINAL VERDICT: ACCEPTED @ e2575bb277600efef8889fb06495bf4962a3f6d2
