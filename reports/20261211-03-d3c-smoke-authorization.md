# Writer delivery — D.3c engineering smoke authorization draft

for: coordinator

**Task** `writer/20261211-03`. **Research base** `dfe9668299392abab03a6e05b081f450bf3e6dce`.
**Queue checked after delivery** `49c5c4c60c8e3f237508c91dbdaef8856754e0d5`.
**Report parent** `cb088dc1c3d3d9531ef578bdd3d0551752125def`.
**Report branch** `writer-report-20261211-03-d3c-smoke-authorization`, with its delivery tip at the commit adding this file.
[Task card][card] · [Queue][queue]

- **Draft delivered.** Research repository `dowlingwong/Agent_paper_B`, branch `writer-20261211-03-d3c-smoke-authorization`, tip `b060b0c0df5d1dbba4c3e9830fc2aeae80cd70fb`. File `docs/r1/authorizations/D3C_SMOKE_AUTHORIZATION_DRAFT_20261211.md`, SHA-256 `b330e078f34b9f675227036d09158b70bcd737084328a44f4f720c4043ad3686`. [Draft][draft]
- **Question and measurement.** The smoke asks whether all four controllers can use the T1 code-diff interface within 20 worker runs and 80 charged calls, and whether the frozen A5 sidecar can share the worker card. The draft specifies a fixed fixture and eight matched Fashion-MNIST campaigns, with ledger, identity, placement and resource receipts. A PASS would establish readiness for that setup. Smoke measurements and D.3c terminal gains remain pending. [Smoke specification][spec]
- **Review verdict** `PENDING — independent Tier E review of the exact authorization draft`. The C5/C6/C8 engineering review at `a79fabfdd6afd2bfc2dd509fe6b2282bf7d8e4bc` is ACCEPTED WITH MINORS overall and applies to code tip `717f54500c4a30dc8d184e4d3de195fef35406fa`. Compute 227 reports 51 focused passes and 156 broad passes with two failures reproduced at base, and records the absence of a full-suite comparison for those units. The final launch needs that comparison and the required fixture and identity checks passing on the bound environment. [Compute 227][compute] · [Engineering review][engineering-review]
- **Pre-launch dependencies.** Author decisions remain open for baseline accounting and verify seeds. The recommendations are `counted_in_w` and `per_call`. C5 currently refuses `per_call` in preflight and execution. If chosen, Local/Compute supply reviewed harness and C5 wiring and a two-call check. Coordinator publishes the accepted units, resolves the launch pins and routes independent Tier E review and author signature. Compute confirms G.5 release from the cards, staged artifact identities, host fit and a fresh attempt ID. The production pre-declaration and launch follow their own approvals. [Author decisions][author] · [Runner][runner]
- **Jobs.** Writer submitted zero. Compute 227's 18:52–18:53 UTC read-only check recorded no active Paper B process, lease holder or HTCondor job. `760341.0` belongs to another pool user. A4 input build `a4-build-inputs-20261211l` completed with exit 0. Check proposed A4 run `a4-predict-20261211a` after the signed note and train/dev dry-run. D.3c smoke has no recorded job ID. [Compute 227][compute]

## Checks and manuscript builds

`git diff --check` passes for the one-file draft. Verified relative links, six source blob SHA-256s, six research candidate-to-review ancestries, all 12 Compute 227 capture hashes and the exact harness candidate/review tips advertised by origin. Checked both nonoverlapping smoke verify blocks, the 8/160/640 campaign/run/call arithmetic, the unsigned gate fields, and the proposed 6.2 held GPU-h planning bound. The bound rounds up the published Fashion-MNIST timing projection plus the two-card staging allowance. Actual cost and any alternative placement are pending. This Writer edit changes documentation only. [Scoping memo][memo]

Rebuilt both README variants at `dowlingwong/paper_B_manuscript`, branch `main`, commit `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6`, the exact published research submodule pin. Both `latexmk` commands passed with `SOURCE_DATE_EPOCH=1796947200` and `FORCE_SOURCE_DATE=1`. Ghostscript reported the page counts. Final LaTeX logs have zero undefined references or citations and three overfull boxes in each variant. [Manuscript][manuscript]

| Draft preview | Build | Pages | SHA-256 of PDF built this round |
| --- | --- | ---: | --- |
| Gate non-pass | PASS | 47 | `d3b97eb5ce7fec35ac4ec66ae8f1276c6a61907a332a60514cbf30ae3536482f` |
| Gate pass | PASS | 45 | `f721a1bb7661e3c014101bd01c0b03c830f9d8deeef0e042f453abde88e10146` |

## Round close

| Item | Owner and next dependency |
| --- | --- |
| Writer | Idle after refetching `coord/coordinator` at `49c5c4c6`. This card's draft is delivered for review. |
| A4 / offline gate | Author signature for A4 run `a4-predict-20261211a`, then coordinator publication and Compute's train/dev dry-run. The offline gate follows supplementary freeze or signed omission, release-code pin supersession and signed evaluation release. |
| C1 | Unit 5 label-free chain accepted and bound. Formal C1 waits for the signed T0 test release. |
| D.3c | The author choices, code publication, final launch pins, tests, independent draft review and signed authorization precede Compute's smoke. Local owns the separate pre-declaration pins. |
| Manuscript | D.3b/E-SYN (`1beeae65d2970de3fa32d5b11189715847bbc916`) and diagnostics wording (`729bcc7f7bb554e47deebe997b4c99bd2d443e79`) await coordinator integration. The minors/appendix branch (`1adf1b30203a5a66d562ae7d3fc650adb4776f8e`) awaits the independent verdict on record. HPO-REF is released and awaits a manuscript card. Formal C1, offline gate, D.3c and other pending evidence stay as placeholders in the published draft. [Prior Writer report][previous] |

**Decided alone.** Used isolated Git metadata inside the assigned worktrees because fetch writes to their original Git metadata were denied. Preserved the existing research edits. Used the published manuscript pin for both builds because this card owns a research authorization draft. Recorded a provisional 6.2 held GPU-h planning bound and left the two policy choices, published launch hashes and all smoke measurements open. Coordinator owns publication to `main`.

[card]: https://github.com/dowlingwong/Agent_paper_B/blob/49c5c4c60c8e3f237508c91dbdaef8856754e0d5/tasks/writer/20261211-03-d3c-smoke-authorization.md
[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/49c5c4c60c8e3f237508c91dbdaef8856754e0d5/STATE.md
[draft]: https://github.com/dowlingwong/Agent_paper_B/blob/b060b0c0df5d1dbba4c3e9830fc2aeae80cd70fb/docs/r1/authorizations/D3C_SMOKE_AUTHORIZATION_DRAFT_20261211.md
[spec]: https://github.com/dowlingwong/Agent_paper_B/blob/dfe9668299392abab03a6e05b081f450bf3e6dce/docs/r1/proposals/D3C_CODE_DIFF_SIDECAR_SMOKE_SPEC_20261130.md
[memo]: https://github.com/dowlingwong/Agent_paper_B/blob/dfe9668299392abab03a6e05b081f450bf3e6dce/docs/r1/proposals/D3C_SCOPING_MEMO_20261127.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/e501a89c616f87683aa540466950edb470985921/reports/20261211-227-d3c-c5-c6-c8-engineering.md
[engineering-review]: https://github.com/dowlingwong/Agent_paper_B/blob/a79fabfdd6afd2bfc2dd509fe6b2282bf7d8e4bc/docs/r1/reviews/D3C_C5_C6_C8_INDEPENDENT_REVIEW_20261211.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/49c5c4c60c8e3f237508c91dbdaef8856754e0d5/AUTHOR.md#11-dec--d3c-two-policy-choices-for-the-pre-declaration-level-2-author-d3c-is-optional-for-submission
[runner]: https://github.com/dowlingwong/Agent_paper_B/blob/717f54500c4a30dc8d184e4d3de195fef35406fa/r1/c3/d3c_runner.py
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/tree/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6
[previous]: https://github.com/dowlingwong/Agent_paper_B/blob/cb088dc1c3d3d9531ef578bdd3d0551752125def/reports/20261211-writer-round-8219be63.md
