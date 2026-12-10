# Independent tier-E review — final A4 runner split

## Target and scope

- Candidate branch: `local-20261210-01-a4-runner-final`
- Exact reviewed tip: `c33271d9aa2427ee7c9da63a1f93387adae398bd`
- Base: `origin/main` `136976010589d2005829c740a9dbfc9149bbd21e`
- Review branch: `review-20261210-01-a4-runner-final`
- Scope: the complete A4 runner/checker split, including the coordinator's B1–B5/m1–m5 fixes, full server-argv binding, transitive artifact-pin verification, and the code-then-review-only commit contract.

The reviewer read the current task card, canon rules, next-phase runbook, relevant PLAN §10 rows, the signed A4 amendment, the authorization draft, and the complete candidate diff. No pytest or other test suite was run by the reviewer. Root supplied the focused result at this exact tip: **80 passed, 7 skipped**; the matched full-suite result is reported separately on `coord/local`.

## Findings and disposition

1. **Full server argv — closed.** `a4_contract.validate_runtime` requires exactly one `-m/--model` equal to the runtime model path, loopback host `127.0.0.1`, and one valid port. `a4_run.preflight` binds the endpoint port to that signed argv. The authorization draft specifies the complete model/host/port command and keeps `approved: false`.
2. **Artifact-pin integrity — closed.** Replay verifies every consumed prediction artifact pin before use. Score verifies the replay-to-prediction receipt binding and all prediction/replay pins. The freeze checker rehashes the complete pinned transitive set, including raw replies, uncalibrated predictions, call journals, runtime, preflight and pre-seal evidence.
3. **Supersession review contract — closed.** The signed supersession implementation and review commits must be distinct, published, ordered code-then-review, and differ only by review records with one accepted structured binding to the exact code commit.
4. **Coordinator B1–B5/m1–m5 — closed.** Pre-load Ada admission precedes attempt creation; the memory floor is admission-only; real `/props` is stored verbatim; inertness is no-op-only; PRE-SELECT uses the full builder-derived PRE-DUP primary-dev population including labelled inert rows; q8_0 K/V, measured peak, template, co-tenant evidence and realistic fixtures are bound.
5. **S3 and signatures — preserved.** Runner `r1/c3/release.py` remains byte-identical to `5b5f6d4f397765bfc997c3ef39ef2b56c698f5e5130acf7d413968cc0672b993`. The signed amendment remains unchanged at `139339a65afb5b760ee32e4f8bfaf8ede5a5a79fa101d7123cd7ef47839617f9`.

No remaining blocking or major findings. This accepts the runner/checker code only; it does not authorize the A4 run, a supplementary freeze, or any test/evaluation release.

```json
{
 "schema": "r1_c3_independent_review_binding/v1",
 "verdict": "ACCEPTED",
 "code_commit": "c33271d9aa2427ee7c9da63a1f93387adae398bd",
 "code_sha256": "9187fdb7e4f3e3ca6da39d28a82dfa2bf1fa01ee45b9975d53d37b49bd3606f6"
}
```

FINAL VERDICT: ACCEPTED @ c33271d9aa2427ee7c9da63a1f93387adae398bd
