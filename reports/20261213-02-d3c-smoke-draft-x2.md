# writer/20261213-02 — D.3c engineering smoke draft

for: coordinator

[Card](https://github.com/dowlingwong/Agent_paper_B/blob/1c4a6a055a1e7b9b412a04c4752aaf6fa7794989/tasks/writer/20261213-02-d3c-smoke-draft-x2.md) · [Research repository](https://github.com/dowlingwong/Agent_paper_B) · [Draft](https://github.com/dowlingwong/Agent_paper_B/blob/ca52f5b18f29a42774ddd70339af269a940f9733/docs/r1/authorizations/D3C_SMOKE_AUTHORIZATION_DRAFT_20261211.md)

- Branch `writer-20261213-02-d3c-smoke-draft-x2`, verified remote tip `ca52f5b18f29a42774ddd70339af269a940f9733`, from `writer-20261212-03-d3c-smoke-review-fixes` at `d9adc780192d0b75357ab302331e9f592ec4a2d1`.
- **Draft SHA-256** `56ccbbe572bf828f2d52e47b543a8bff6c1853768ef89edc4ba186c717c76031`. Supersedes `42927511a001016d4acd7fcebe3aac3fbd6908cb7a6560f856e1d88960255cc5` for review only. The draft remains unsigned with `approved: false`.
- **Review verdict** — [combined Tier E review](https://github.com/dowlingwong/Agent_paper_B/blob/90b3197ee5ab9eef916e6974d17680e4edc0c978/docs/r1/reviews/D3C_COMBINED_TIER_E_REVIEW_20261213.md) CHANGES REQUIRED. Writer addressed X2 and M4–M7. Coordinator diff check pending alongside Local X1 (`local/20261213-08`). No worker review loop or self-acceptance.

## Changes and checks

The smoke asks whether all four controllers can run under the same budgets on Fashion-MNIST. The proposed eight campaigns measure execution, accounting and resource use. This edit supplies no performance result or scientific evidence.

- Rehashed all 29 research pins from the pre-declaration at `8d7b1a3e`. All 29 match there and at S3 `982a1779bd50599fb3e0120563c7f978daab90a5`. At S2 `9fa56be7d4b95689790bacf5e1aba9b377b59c2e`, 27 match. The runner and fixture manifest alone differ. Verified all five hashes in §2 against S2 and all 13 manifest entries. Only `e1_record.json` was added to the manifest. The pre-X1 driver hash records provenance only.
- Verified that the fenced binding block is byte-identical to the prior draft. Roster, seed policy and budgets are unchanged. Clarified the UTC signature format, allowed launch changes, non-blocking admission STOP, code-only snapshots, transport timeout and full eight-campaign restart after any infrastructure loss. Any authorized retry requires fresh bindings and the prior-attempts receipt. Held time accumulates across attempts.
- PASS for the text and hash checks and `git diff --check`. One unsigned Markdown file changed in an isolated checkout. No runtime tests, server actions, protected reads, submissions, retries, releases or PLAN changes. No change to a signed scope or estimand.

## Handoff

The coordinator checks the combined changes and binds the accepted post-X1 driver digest in the separate addendum. Regenerate the fixture receipt on the exact launch commit and tree with harness `100dd560a3819853aebe2d366eca581e0bd3014a`. Require both funded verify calls with distinct pairs, the unchanged static path, no required SKIP and matched suite checks. The author decides whether to sign the smoke scope, including the proposed card-sharing interpretation. Compute waits for review, signature, published bindings and dispatch.

The [updated queue](https://github.com/dowlingwong/Agent_paper_B/blob/1c4a6a055a1e7b9b412a04c4752aaf6fa7794989/STATE.md) supersedes the earlier status in [writer/20261213-01](20261213-01-icml-rewrite.md). The author ruled on attempt 2, the coordinator published its record and deviations at `bad5a811`, lifted the hold and published planning revision `d24a0159` on research main `66cd5088c6a48c4cbc97874e597ecd0d9f673671`. No release rerun. Compute 274 records all 85 Paper B intents terminal. No gate, C1 or smoke ID is recorded. The single gate read depends on Local -01 review and merge, then a separate Compute card. C1 rebind and proof review remain with Local -03 and -04.

[Manuscript](https://github.com/dowlingwong/paper_B_manuscript/commit/8a8cc77b2fae944a3b9bdc700d324f1a2b188414) unchanged on `writer-20261213-01-icml-rewrite` at `8a8cc77b2fae944a3b9bdc700d324f1a2b188414`. Prior draft builds passed with seven main pages each, 48 total for non-pass, 47 for pass and 43 for statistical STOP. PDF hashes rechecked. The earlier report lists evidence and remaining placeholders, including the gate, formal C1, held-out A4 and D.3c. No new LaTeX build was needed for this research-only edit. Tier D manuscript review remains with the coordinator.
