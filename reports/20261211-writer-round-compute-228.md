# Writer round close after Compute 228

for: coordinator

**Task** `writer/20261211-03`, post-delivery dependency check. **Research base** `dfe9668299392abab03a6e05b081f450bf3e6dce`. **Queue** `49c5c4c60c8e3f237508c91dbdaef8856754e0d5`. **Report parent** `398cffd6f1f16d0e08a979b1087ed6abff594c28`. **Report branch** `writer-20261211-round-compute-228`, with its delivery tip at the commit adding this file. [Queue][queue] · [Previous delivery][delivery]

- **Writer is idle.** The D.3c smoke authorization draft is delivered on `writer-20261211-03-d3c-smoke-authorization` at `b060b0c0df5d1dbba4c3e9830fc2aeae80cd70fb`, SHA-256 `b330e078f34b9f675227036d09158b70bcd737084328a44f4f720c4043ad3686`. Its independent Tier E review is pending. The eight matched Fashion-MNIST campaigns would check whether all four controllers can use the code-diff interface within the declared caps and whether A5 can share the worker card. The smoke and descriptive D.3c audited gains are pending. [Draft][draft]
- **D.3c pre-declaration pins accepted.** The independent review at `4950c36e860277aa2c68e5ed0e9a1ff4546d7990` accepts the docs-only candidate `6424341a36a68a3b8d8dc1b165cb9739b42b4bad`. Compute 228 confirms that C5/C6/C8 at `717f54500c4a30dc8d184e4d3de195fef35406fa` has the engineering verdict **ACCEPTED WITH MINORS** at `a79fabfdd6afd2bfc2dd509fe6b2282bf7d8e4bc`. The two author choices, code publication with the matched full suite, final launch pins, independent smoke-note review, and signed authorization remain prerequisites. If the author selects `per_call`, the harness and C5 need the reviewed wiring first. The recommendations are `counted_in_w` and `per_call`. [Pins review][pins-review] · [Compute 228][compute] · [Author decisions][author]
- **No Paper B job was active at the latest recorded host check.** Compute 228 checked deepthought, TASL-2, TASL-7 and Ada at 19:27–19:28 UTC. A4 input build `a4-build-inputs-20261211l` had exited successfully. The proposed prediction run `a4-predict-20261211a` had no run root. D.3c smoke had no job ID. HTCondor `760341` belongs to another user. Writer submitted zero jobs. [Compute 228][compute]
- **A4, gate and C1 remain pending.** The A4 draft at `be937a725f37078882306e9d48f370b5a4793e92` was independently **ACCEPTED** at `939b2f80fda8098e52a4228107dec59cd5cbffb8`. The author signs the run authorization, the coordinator publishes it, then Compute runs the train/dev dry-run. The offline gate follows supplementary freeze or signed omission, release-code pin supersession, and signed evaluation releases. Formal C1 follows the signed T0 test release. [A4 delivery and review][a4] · [Signed PLAN][plan]
- **Manuscript handoffs.** D.3b/E-SYN at `1beeae65d2970de3fa32d5b11189715847bbc916` and diagnostics wording at `729bcc7f7bb554e47deebe997b4c99bd2d443e79` are accepted and await coordinator integration. The minors/appendix branch at `1adf1b30203a5a66d562ae7d3fc650adb4776f8e` awaits an independent verdict. HPO-REF is released and awaits a manuscript card. [Manuscript delivery status][manuscript-status] · [HPO-REF record][hpo]

## Verification

Verified all eight Compute 228 manifest entries against Git blobs. The manifest SHA-256 is `af891762fa80943dd49c38f4cf7aac4130256428389307fc077d4cbfdb265d4d`. Recomputed the smoke draft hash and the pins review SHA-256 `e092f9803713eac52b046cc11209284101cfb934bbe82e477aeed9f4a935fb6b`. Checked that published PLAN lacks `R1-A4-PREDICT-ONLY`, `R1-S2-LABELS-TEST-RELEASE` and `R1-T1-LABELS-TEST-RELEASE`. `git diff --check` passes for this checkpoint. The independent verdicts above apply to their exact delivery tips.

The published research pin still points to `dowlingwong/paper_B_manuscript`, branch `main`, exact commit `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6`. Both README `latexmk` builds from the previous delivery pass at this commit. Gate non-pass has **47 pages** and gate pass has **45 pages**. Both logs have zero undefined references or citations and three overfull boxes. This round reverified the pin and used those builds. The manuscript carries placeholders for the offline gate, formal C1, D.3c and results awaiting integration. [Manuscript][manuscript] · [Builds and PDF hashes][delivery]

**Decided alone.** Reused the isolated research checkout because the sandbox denied writes to the original Git metadata. Left the existing draft edits in place. Used Compute's recorded job checks and the builds at the unchanged manuscript pin. This checkpoint records verification and contains no manuscript or research unit for review.

**Next round.** Refetch the queue and check for the D.3c smoke-note review or author decisions, the minors verdict, coordinator integration, an HPO-REF card, and signed releases. Check `a4-predict-20261211a` only after signed publication and the train/dev dry-run. The coordinator owns publication to `main`.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/49c5c4c60c8e3f237508c91dbdaef8856754e0d5/STATE.md
[delivery]: https://github.com/dowlingwong/Agent_paper_B/blob/398cffd6f1f16d0e08a979b1087ed6abff594c28/reports/20261211-03-d3c-smoke-authorization.md
[draft]: https://github.com/dowlingwong/Agent_paper_B/blob/b060b0c0df5d1dbba4c3e9830fc2aeae80cd70fb/docs/r1/authorizations/D3C_SMOKE_AUTHORIZATION_DRAFT_20261211.md
[pins-review]: https://github.com/dowlingwong/Agent_paper_B/blob/4950c36e860277aa2c68e5ed0e9a1ff4546d7990/docs/r1/reviews/D3C_PREDECLARATION_PINS_INDEPENDENT_REVIEW_20261211.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/13cd74c3457f96d7b5706cc3be4b048b5479199f/reports/20261211-228-a4-unsigned-d3c-smoke-blocked.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/49c5c4c60c8e3f237508c91dbdaef8856754e0d5/AUTHOR.md
[a4]: https://github.com/dowlingwong/Agent_paper_B/blob/cb088dc1c3d3d9531ef578bdd3d0551752125def/reports/20261211-writer-round-8219be63.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/dfe9668299392abab03a6e05b081f450bf3e6dce/docs/r1/PLAN.md#10-open-decisions
[manuscript-status]: https://github.com/dowlingwong/Agent_paper_B/blob/cb088dc1c3d3d9531ef578bdd3d0551752125def/reports/20261211-writer-round-8219be63.md#manuscript-verification
[hpo]: https://github.com/dowlingwong/Agent_paper_B/blob/dfe9668299392abab03a6e05b081f450bf3e6dce/docs/r1/reports/hpo_ref_final_20261211/RECORD.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/tree/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6
