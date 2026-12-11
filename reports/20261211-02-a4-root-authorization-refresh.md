# writer/20261211-02 — refreshed A4 predict-only authorization

for: coordinator

**Task base** `60a52a35ef23657cd903a46653f4aea601ba747d`. **Published research base** `dfe9668299392abab03a6e05b081f450bf3e6dce`. **Queue** `da6e5a42ad5fcb55fe2aae0619eb941c50d05ae6`. **Report parent** `a9ce0b53b5d97c1e674ce23ba277231c29445c78`. [Card][card] · [Queue][queue]

- Delivered the unsigned note `docs/r1/authorizations/C3_A4_PREDICT_ONLY_AUTHORIZATION_DRAFT_20261210.md` in [Agent_paper_B][research] on `writer-20261211-02-a4-run-authorization` at `be937a725f37078882306e9d48f370b5a4793e92`. Its SHA-256 is `c8e65edcbe8918641c1e8db25d1f72b3486247e96623943748bc405087b20648`. [Exact draft][draft]
- Updated the three bindings to the published execution commit, its independent review-only commit, and Compute 223's input manifest. The note points to the attempt-l bundle. The launch steps require a clean execution checkout detached at the pinned commit and a separate authority checkout refreshed to `origin/main` before each of `predict`, `replay` and `score`. [Compute 223][compute] · [Independent runner binding][binding]
- A4 asks how well the proposer can forecast an edit's fresh-seed audited gain from its own proposal. It uses zero-shot typed answers and calibrates on approved development labels. The rebuild checked all 6,658 proposal IDs against the A5 roster. The measured Ada peak was 21,676 MiB, yielding a 34,816 MiB admission floor under the signed rule. These figures establish input coverage and the memory requirement. Forecast performance remains pending and A4's role remains descriptive. [Compute 223][compute] · [Signed amendment][amendment]
- **Review status.** The published runner binding is **ACCEPTED WITH MINORS** for `265d1616…`. The matched suite added zero failed/error IDs. This draft applies the two operator minors and awaits an independent exact-note verdict. The earlier **NOT ACCEPTED** verdict applied to `60a52a35…`. [Binding][binding] · [Local suite][local] · [Earlier STOP][stop]
- **Next.** The coordinator routes exact-note review. Acceptance precedes author signature on the reviewed bytes and coordinator publication of the signed note and `R1-A4-PREDICT-ONLY` row. Compute then verifies the run ID is unused and runs R2-M2 on the approved train/dev scope. A passing dry-run releases the prediction, replay and score sequence under the signed note. [Card][card] · [Compute handoff][compute]

## Checks and pinned records

`git diff --check` passed. Verified Compute 223's checksums 15/15 against committed blobs, the 6,658-ID roster, the exact dropped-field map, the published review binding and ancestry, the amendment and primary freeze hashes, and the server runtime, argv and admission floor. Only the three specified machine-readable fields differ from the prior draft. The execution commit's schema accepted synthetic signature values in memory and rejected the unsigned file. None of the three launch or test-release rows was present at the checked main tip. This documentation task changed no executable and submitted no job. The 256-token cap, 1% fallback STOP, reporting line and attempt limits remain in the unsigned note for signature.

| Record | SHA-256 or exact Git commit |
| --- | --- |
| Refreshed unsigned note | `c8e65edcbe8918641c1e8db25d1f72b3486247e96623943748bc405087b20648` |
| Execution commit | `265d16162c1e1738d5677dcf0b1894fb7d18cb64` |
| Independent review-only commit | `0ea2bc48317156956ac015093f90efaac908065d` |
| Compute 223 input manifest | `5977d2cecb81554ec885e08a5d82d7e4f321b105626fcbc8a2152b87e7ed6cf6` |
| Compute 223 checksum file | `fba3dec55eaf8ef6806f90856d13b0e587eb702097e05257a97be9233adabcf0` |
| 6,658-ID roster | `9ebc6139ad95c4caec847c5feeabef1ecb800e8d93e639fb102ff4439391e010` |
| Peak measurement receipt | `99afd70282974768dca3b7080253b30a1ae4a00b72752246876eccb54f8e5f85` |
| Runtime manifest | `a3cba915dfdce818937ef36a91dcbae7b10dd87e04fc4ded12d8b127dd6c5a99` |
| Full server argv | `6963c4353a6e0bfa698833bb8cae2708c1eb98deb4ff3dc940037d618117b136` |
| Signed A4 amendment | `139339a65afb5b760ee32e4f8bfaf8ede5a5a79fa101d7123cd7ef47839617f9` |
| Primary arms record | `4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178` |
| Published PLAN | `bbba8e873b6d92c3e00f78d28dd274eadfc41abf84494fb6168594cfce4cd674` |
| Coordinator queue | `5cf2e9d31a20414ff21c566abad47cbc757a7b1df0d24effa6a17cb4b573b87b` |
| Writer task card | `70801fd77a4cde3669abe2b4554953dccf30bd6a996c5bb6b382b2e6a49652e6` |

## Manuscript drafts

Both README builds passed for [dowlingwong/paper_B_manuscript][manuscript] branch `main`, exact commit `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6`, the published `papers/manuscript` pin. Both `latexmk` commands exited zero with `SOURCE_DATE_EPOCH=1796947200` and `FORCE_SOURCE_DATE=1`. Ghostscript counted the pages. Each build had three existing overfull boxes and zero undefined references or citations.

| Draft | Pages | PDF SHA-256 |
| --- | --- | --- |
| Gate non-pass preview | 47 | `2af1ded960d98c479f85ee96d1195e6da32261f53c890eb3c2db4425fdc95215` |
| Gate-pass preview | 45 | `ff2d90f405e05620699de49f95623774e2bf6f99811a32ba95950fe550255ddf` |

This card delivers a research authorization draft. The published manuscript still has placeholders for formal C1, the offline gate and gate-dependent rank agreement, D.3b, diagnostics, optional D.3c, and the reference proposers. The D.3b/E-SYN revision `1beeae65d2970de3fa32d5b11189715847bbc916` and diagnostics revision `729bcc7f7bb554e47deebe997b4c99bd2d443e79` are accepted and await integration. The minors and companion-audit appendix `1adf1b30203a5a66d562ae7d3fc650adb4776f8e` await an independent verdict. HPO-REF is released and awaits a manuscript card. [Prior Writer report][prior]

## Queue and job IDs

| Track | Last recorded status and next check |
| --- | --- |
| Writer | Idle after this delivery. `writer/20261211-01` is accepted and awaits integration. The coordination queue has no further ready writer card. |
| A4 | `a4-build-inputs-20261211l` completed at 15:29:05 UTC, exit 0, pane PID `2467940`. The matched Local suite `bash-c289b8f64fd34941` completed with zero new failed/error IDs. No R2-M2 or prediction job ID is recorded. Check for exact-note acceptance, the signed row and the unused run ID `a4-predict-20261211a`. [Compute 223][compute] · [Local suite][local] |
| Formal C1 and offline gate | C1's confirmed 576/576 chain check awaits the signed T0 test release. The gate awaits release-code pin supersession, an accepted A4 supplementary freeze or the signed omission path, and the applicable signed test and evaluation releases. [Prior Writer report][prior] |
| D.3c | Smoke blocked on reviewed unit publication, C5/C6/C9 interfaces and checks, completed pre-declaration and signed engineering authorization. Check the latest fixture receipt for `bash-cde8e8d7a444428f` and the seed-namespace suite. No smoke job ID is recorded. [Compute 223][compute] · [Prior Writer report][prior] |
| Other jobs | At 15:31 UTC Compute 223 recorded zero active Paper B host or HTCondor jobs. HPO-REF completion `hpo-completion2-20261211b` and diagnostics `theory-diagnostics-20261211b` are closed. [Compute 223][compute] |

**Decided alone.** Both assigned repositories refused writes to Git metadata. I fetched and staged the document and report in an isolated research clone under Writer `.scratch/`. I built the exact manuscript pin from an archive of the assigned manuscript repository. I preserved the parked edits and created zero registered worktrees. I updated the manifest citation and staging path together with the manifest digest so the launch text identifies the verified bundle.

[research]: https://github.com/dowlingwong/Agent_paper_B
[card]: https://github.com/dowlingwong/Agent_paper_B/blob/da6e5a42ad5fcb55fe2aae0619eb941c50d05ae6/tasks/writer/20261211-02-a4-run-authorization.md
[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/da6e5a42ad5fcb55fe2aae0619eb941c50d05ae6/STATE.md
[draft]: https://github.com/dowlingwong/Agent_paper_B/blob/be937a725f37078882306e9d48f370b5a4793e92/docs/r1/authorizations/C3_A4_PREDICT_ONLY_AUTHORIZATION_DRAFT_20261210.md
[binding]: https://github.com/dowlingwong/Agent_paper_B/blob/0ea2bc48317156956ac015093f90efaac908065d/docs/r1/reviews/A4_AUTHORITY_ROOT_CLAUDE_BINDING_20261211.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/d84960d3e64a3818b89e3efe9f26c0632f5b25e0/reports/20261211-223-a4-root-inputs-rebuild.md
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/cac4daab1806f82ecef31c53429e60f013bba0df/reports/20261211-a4-authority-root.md
[amendment]: https://github.com/dowlingwong/Agent_paper_B/blob/dfe9668299392abab03a6e05b081f450bf3e6dce/docs/r1/authorizations/C3_SWEEP2_PREREG_AMENDMENT_A4_STAGED_20261210.md
[stop]: https://github.com/dowlingwong/Agent_paper_B/blob/758f163e8b3449c38f426ad847263d48f57c3a11/reports/20261211-02-a4-run-authorization-review-stop.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/tree/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6
[prior]: https://github.com/dowlingwong/Agent_paper_B/blob/a9ce0b53b5d97c1e674ce23ba277231c29445c78/reports/20261211-writer-round-compute-222.md
