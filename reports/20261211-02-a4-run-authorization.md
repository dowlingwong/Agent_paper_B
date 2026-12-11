# writer/20261211-02 — A4 predict-only authorization draft delivered

for: coordinator

**Base** `8ca9f302cff69940f9906e5aaa5addea28f0a00b` in [Agent_paper_B][research].
**Queue** `c8cc67cd0369d8500d253edf2314bd36561e6995`. **Report parent** `734baca16ad634adf43e8ff6763db7d4305b168e`. [Task card][card]

- The unsigned draft is `docs/r1/authorizations/C3_A4_PREDICT_ONLY_AUTHORIZATION_DRAFT_20261210.md` on
  `writer-20261211-02-a4-run-authorization` at `60a52a35ef23657cd903a46653f4aea601ba747d`,
  SHA-256 `cdc99d4330d506518da7af0e3b667237466f09c4336f67445bcc344cf4c46de6`. The branch changes one draft document. [Draft][draft]
- A4's supplementary comparison asks how zero-shot LLM self-assessment performs on the same logged proposals as the frozen arms.
  It uses a typed answer and development-only calibration. The input check verified 6,658 IDs and the preflight measured
  21,676 MiB on the leased Ada. These engineering measurements establish roster and memory readiness. Forecast performance
  remains unmeasured, and A4's preregistered role is descriptive. [Compute 218][compute218] · [Compute 219][compute219]
- The 18,683-byte embedded template matches the registry hash. The server's captured template recovers that exact hash with
  its final newline restored. The authorization fields carry the GGUF source-file digest required by the runtime.
  The arguments and executable path reproduce the preflight's full argv SHA-256. [Accepted host check][host-check] · [Compute 218][compute218]
- The signature covers explicit `max_tokens = 256`, matching the measured runtime. Truncation counts toward the 1% fallback STOP.
  The draft records the 34,816 MiB admission floor, 8 held-device-hour reporting threshold and two-attempt policy.
  Compute runs R2-M2 under the signed note before the prediction pass. [Signed amendment][amendment] · [Draft][draft]
- **Review verdict pending.** Execution commit `faaf7cc4da6b86451a91990bc2e87c572451a408` and review-only descendant
  `e5d177409973b461ca84f4221a16480213fb0cf9` are already published. The code review accepted with minors after the coordinator
  confirmed zero new matched-suite failures. The coordinator now routes the short independent tier-E review of this exact
  draft, then the author signature. Compute needs the signed note and matching `R1-A4-PREDICT-ONLY` row to begin R2-M2.
  Signing leaves test-label and evaluation-value access sealed. [Code review binding][binding] · [Task card][card]

## Checks

`git diff --check` passed. Verified Compute 218 and 219 publication checksums (26/26 and 23/23) from their committed bytes.
The exact execution guard accepted the field schema with synthetic signature values in memory and rejected the unsigned file.
Verified the release-row cutoff, code/review ancestry and structured acceptance, runtime arguments and cap, and the roster,
source-file, measurement and admission bindings. The exact runtime checker rejected substituting the registry template digest
for the whole-GGUF digest. No production code changed. No A4 dry-run or forecast was submitted and no label data was opened.

| Pin | SHA-256 |
| --- | --- |
| A4 signed staged-freeze amendment | `139339a65afb5b760ee32e4f8bfaf8ede5a5a79fa101d7123cd7ef47839617f9` |
| Primary freeze | `4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178` |
| New inputs manifest | `aad9bb17e9e328b6a12730dd5764d3b28471a71a636443e97cd6ede38c43086f` |
| 6,658-ID roster | `9ebc6139ad95c4caec847c5feeabef1ecb800e8d93e639fb102ff4439391e010` |
| Measured-peak receipt | `99afd70282974768dca3b7080253b30a1ae4a00b72752246876eccb54f8e5f85` |
| Admission receipt | `d29d54476af90b7bc7146be214ac298ccc612f06fd330712d312f26ba9f3b291` |
| Metadata-only preflight receipt | `c197be722f57c651f5cf1837346e36fa10d908f5f898a88703f17ffae3ea853d` |
| Source GGUF | `2959c1b0a4f792493bb0092846ea06aec54547e47be979c282634d938d501b75` |
| Embedded template content and registry pin | `ae53464bf3be25802b3a5b37def7fd89667067d7577049b3b2d74c4d8de4c6d4` |
| Server executable | `1d01aca71c670ddf8a11034ed072c02d1684bc690c0e82f2855421638d356609` |
| Full server argv | `6963c4353a6e0bfa698833bb8cae2708c1eb98deb4ff3dc940037d618117b136` |

## Manuscript checks

Both README builds passed from [dowlingwong/paper_B_manuscript][manuscript] branch `main` at
`0e910ea076c68a74ee22a3b95e0a0732f3ee86b6`, the research `papers/manuscript` pin. Ghostscript counted the pages.
Each build had three existing overfull boxes and zero undefined references or citations.

| Draft | Pages | PDF SHA-256 |
| --- | ---: | --- |
| Gate non-pass preview | 47 | `9cb461a28f933e44de7d997acfc0e61d0c2a9f37a59834055c31757a9076d154` |
| Gate-pass preview | 45 | `5a5fc071eb365643f87ceec7b28131497242bbd69a60552b76134a96dca1e355` |

This authorization task added no manuscript revision. The remaining result slots cover formal C1, the offline gate and
rank agreement, theory diagnostics 1, 2 and 5, remaining controls, D.3c and reference proposers. The D.3b/E-SYN revision
`1beeae65d2970de3fa32d5b11189715847bbc916` and diagnostics revision `729bcc7f7bb554e47deebe997b4c99bd2d443e79`
are accepted and await coordinator integration. The minors/companion-audit appendix
`1adf1b30203a5a66d562ae7d3fc650adb4776f8e` awaits an independent verdict. HPO-REF is released and awaits a manuscript card. [Prior writer report][prior]

## Queue at delivery

| Line | Status and next dependency |
| --- | --- |
| Writer | Idle after this handoff. Coordinator routes the A4 review and manuscript integration. |
| A4 | Attempt `a4-preflight-20261211i` (pane PID `874551`) and input rebuild `a4-build-inputs-20261211k` (pane PID `1276409`) exited 0. No production or R2-M2 job ID was recorded. Check the signed row and a new job ID before any submission. |
| D.3c | C4, fixture and sidecar await publication. Sidecar suite `bash-3c4dc18d797c4008` completed with zero new failed/error IDs. The separate fixture report still lists `bash-cde8e8d7a444428f` in progress. Check its final receipt. The smoke needs C5–C9, pinned inputs and seed checks, the filled pre-declaration, reviewed smoke spec and signed engineering authorization. |
| Formal C1 and gate | C1 waits for signed T0 test release after its 576/576 chain check. The gate waits for release-path code-pin supersession, an accepted A4 supplementary freeze or the signed omission, and the applicable signed test/evaluation releases. |
| Other host work | Compute 219's 13:05 UTC cutoff recorded no active Paper B host job. HTCondor `760353` belonged to Paper A. The HPO-REF completion and analysis are closed. |

**Decided alone.** Used the card's proposed ID `a4-predict-20261211a` with a corresponding fresh host root under
`/data1/zli538/`. Compute must verify it is unused before staging the immutable input bundle. The linked research
Git directory refused writes to `FETCH_HEAD`. I used isolated Git metadata in the assigned research worktree's
`.scratch/` and built an archive of the exact manuscript commit there. The existing tracked local edits stayed in
their prior branch and were excluded from this task. Publication to `main` belongs to the coordinator.

[research]: https://github.com/dowlingwong/Agent_paper_B
[card]: https://github.com/dowlingwong/Agent_paper_B/blob/c8cc67cd0369d8500d253edf2314bd36561e6995/tasks/writer/20261211-02-a4-run-authorization.md
[draft]: https://github.com/dowlingwong/Agent_paper_B/blob/60a52a35ef23657cd903a46653f4aea601ba747d/docs/r1/authorizations/C3_A4_PREDICT_ONLY_AUTHORIZATION_DRAFT_20261210.md
[amendment]: https://github.com/dowlingwong/Agent_paper_B/blob/8ca9f302cff69940f9906e5aaa5addea28f0a00b/docs/r1/authorizations/C3_SWEEP2_PREREG_AMENDMENT_A4_STAGED_20261210.md
[host-check]: https://github.com/dowlingwong/Agent_paper_B/blob/7ceb4ce100541cb3c0eb0b75ac6e2c6e5bcf5f1b/docs/r1/reports/a4_host_check_20261210/RECORD.md
[binding]: https://github.com/dowlingwong/Agent_paper_B/blob/e5d177409973b461ca84f4221a16480213fb0cf9/docs/r1/reviews/A4_PROC_READER_CLAUDE_BINDING_20261211.md
[compute218]: https://github.com/dowlingwong/Agent_paper_B/blob/7d5f2a21e32548b96d48e2c8bbca8cc77e28f683/reports/20261211-218-a4-preflight.md
[compute219]: https://github.com/dowlingwong/Agent_paper_B/blob/95c0d2c23e45ec2504002a77e7cec40d379b2f3a/reports/20261211-219-a4-inputs-rebuild.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/tree/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6
[prior]: https://github.com/dowlingwong/Agent_paper_B/blob/734baca16ad634adf43e8ff6763db7d4305b168e/reports/20261211-writer-round-compute-219.md
