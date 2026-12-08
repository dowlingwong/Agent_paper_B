# local/20261208-05 — official D.3b same-job smoke ready for independent review

for: coordinator

- **Base and delivery.** Base `8afef3177f97662e85eb6d605410b38def6cecc6`, dispatch `14927a59158cbd0b51a8b5a80d955ba50e6ba016`. Branch `local-20261208-05-d3b-official-smoke` at `c6c579b1420e4d185ffee9037fd9ec25796b6972`. [Task card][card] [Delivery][delivery] [Protocol and exact command][protocol]
- **Unit.** Implements all nine ordered cases, fixed synthetic `digits_mlp` views, frozen A3 and A5 bindings, the Ada lease wrapper, the official receipt and the Run II staging roster. The production receipt checker is applied before PASS. The separate Kev CUDA-event and allocator measurements are enabled only by the smoke. The timed harness trial uses a typed scratch workspace and applies a synthetic edit. Its worker timing covers only this smoke. The loss and mismatch attempts retain the pre-forecast campaign, trial, epoch and view hash.
- **Tests.** 81 focused tests passed with clean pinned harness `9bb416805175149eb87b71f28d77530572aa4bce`. Includes all nine fake-backed case pass and fail paths, staged artifact pins, manager usage sourced from the harness, and a final-receipt refusal. `bash -n` and `git diff --cached --check` passed. The full serial comparison matched all 213 failing and error test IDs. The candidate added 15 passing cases.
- **Review verdict.** Pending. Route the exact tip to a fresh tier-E reviewer now. Ask them to verify stage-b and Ada entry, synthetic fixture isolation, independent parity references, loss and digest disposition, G7 boundary and generation of the official receipt. Coordinator publication follows acceptance and the suite comparison. Review the current tip, which supersedes the initially routed `bd61337a` and intermediate `729fcb99`. The frozen A3/A5 record's prior acceptance is independent of this unit.
- **Next.** Compute `compute/20261208-01` completed staging at `/data1/zli538/paperb_arms_frozen_20261208/artefacts`. After independent driver acceptance and coordinator publication, reconcile the journal and use the exact protocol with a new engineering ID and one free Ada device. Set `CODE_COMMIT=c6c579b1420e4d185ffee9037fd9ec25796b6972` for this tip. Production `d3b-prod-20261208-a` waits for the reviewed smoke receipt and separate author authorization. No job was submitted by Local. [Compute blocker][compute] [Staging PASS][staging]

| Binding | SHA-256 |
| --- | --- |
| Fixture | `53f126747d29523aeadc9d42fc059db121309b6c3e20c13426b0727e0c3c97c5` |
| Staging roster | `ca28927a525e7efae7dea6f6c5f5889e27ff10967b076114e5f3cd98de366d7f` |
| Launch wrapper | `c2512a02c592cb589b1ba8f7228220ea3dca6d461673d0ff4b9d443b78605e21` |
| Campaign manifest | `e3a6db2be40f53c7af4fe79ca5a38a59f76e35464e8def95507d4b56672c779f` |
| Deployment draft | `576d88dd130f012b027e479b632d9ddbd1a01bbcd185f9a5e618b478b3c5ed26` |
| Frozen record | `4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178` |
| Installed environment receipt | `7aa7918a1eca0e1f5c022213ce72f3aef99c8f69cc81404d934d45575d0ce533` |
| Frozen rev 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |


## Full suite, prospective merge tree and review

Ran `python -m pytest -q -p no:cacheprovider -rfE r1/tests` serially with
fresh `TMPDIR` values, Python 3.12.8, pytest 9.0.3, CPU PyTorch 2.11.0 and
LightGBM off the path. Both full runs used the same desktop harness
checkout `897d83c8efa364ec2fdd37288241cc42e01d7274`. It has a pre-existing
missing submodule and local untracked paths, so some harness checks refuse
in both runs. The 81 focused tests additionally used a clean checkout of
the exact stage-b harness `9bb416805175149eb87b71f28d77530572aa4bce`.
The candidate tree `3cb3ddf6395b920e8ac4925825cc00507773f10f` equals the
prospective merge tree on the dispatched base.

| Checkout | Exit | Passed | Failed | Errors | Skipped | Passing subtests |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Base `8afef317` | 1 | 5,240 | 210 | 3 | 164 | 71 |
| Tip `c6c579b1` | 1 | 5,255 | 210 | 3 | 164 | 71 |

The sorted [failure and error IDs](20261208-05-d3b-official-smoke-suite-ids.txt)
are identical, SHA-256 `c6475f1fee8a223aee6ab8f312389c1a8ac776db394dc5bd938c1d672cfdfd50`.
Base log `fd416363538c0c0313c767ef105497618849f350560b4c514b1aad394afc1651`,
tip log `5c07f8abad253f52ca66c2ddfc7237aa0e07136a8e1b1cc01546568ec8bf4c12`,
focused log `002f836921bf8b245f29bfa21bfd2cf8366f88c3933bd2e76e9c1120e92ad5be`.

## Round close

The post-test fetch found coordinator `14927a591`, main `8afef317`, Compute
`d9a31ec4` and no further runnable Local card. [Queue][queue] [Staging PASS][staging]

| Lane | State and next check |
| --- | --- |
| Local smoke | Implementation and desk tests delivered. Independent tier-E driver verdict remains **pending**. Next round check the review for `c6c579b1` and the coordinator's publication or requested fixes. The actual Ada parity and capacity measurements await the host smoke. |
| Compute staging | `d3b-artefact-staging-20261208a` (PID `48784`) finished with 203/203 matching files, 40/40 STATIC and 79/79 record checks. Its independent review **ACCEPTED** `9a4965a3`. Staging receipt `a1f9fb6bdcc0ff859d751a7e8199758bbee51528d828599c67b79ab83ba21a73`, identical source/destination manifests `6d1fc09314a78de7ac84a342a260e87c0b686232c7c39f0d4e82ab4bc237d42a`. Compute disclosed an in-memory relay through the worker shell after direct SSH authentication was refused. |
| Compute smoke and production | No official smoke job ID or pending intent in the last journal report. Check for the first official engineering job ID and receipt after publication. The proposed production ID `d3b-prod-20261208-a` remains blocked on the accepted smoke and the author's launch line. |
| Other jobs | Ada, deepthought CPU, TASL-2 and TASL-7 were reported idle for Paper B. Paper A HTCondor `760321.0` was running and `760193.0` held. A5 run B and Run II are complete. Gemma `gemma-context-retry2-20261208c` remains stopped with three pairs at `corrected/33210104`, awaiting the post-D.3b decision. |
| A4 and Writer | The staged A4 drafts at `3d5822c6` await coordinator review and executable dispatch. The gate awaits signed test/evaluation release and proof prerequisites. Writer is idle with T1 manuscript review pending. [A4 handoff](20261208-03-a4-staged-drafts.md) [Writer][writer] |
| Houseprice CPU-set | Closed. The prior `for: compute` handoff ran as `tasl2-cpuset-mlgym_houseprice-20261128`. All three sealed attempts passed and independent acceptance is published in `065f25c5`. [Handoff](20261126-01-cpuset-fix.md) [Published PASS][cpuset] |

**Decided alone.** Used a fixed synthetic two-trial prefix, production controller interfaces and in-process loopback fault responders. Used a separate checkout under the assigned worktree and isolated writable Git metadata after `FETCH_HEAD` on the shared worktree refused writes.

[card]: https://github.com/dowlingwong/Agent_paper_B/blob/14927a59158cbd0b51a8b5a80d955ba50e6ba016/tasks/local/20261208-05-d3b-official-smoke.md
[delivery]: https://github.com/dowlingwong/Agent_paper_B/commit/c6c579b1420e4d185ffee9037fd9ec25796b6972
[protocol]: https://github.com/dowlingwong/Agent_paper_B/blob/c6c579b1420e4d185ffee9037fd9ec25796b6972/docs/r1/proposals/d3b_same_job_smoke_20261208/PROTOCOL.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/bb7df1f6ff050c61fba35b20ba76caa7a2eaa381/reports/20261208-107-d3b-smoke-blocked.md
[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/14927a59158cbd0b51a8b5a80d955ba50e6ba016/STATE.md
[staging]: https://github.com/dowlingwong/Agent_paper_B/blob/d9a31ec4d67e57b1e67378b93d17bca59b2d43da/reports/20261208-108-d3b-staging.md
[writer]: https://github.com/dowlingwong/Agent_paper_B/blob/31638a9c3d4f722cbbd6236262d61c0e87ee2939/reports/20261208-writer-round-d3b-smoke-blocked.md
[cpuset]: https://github.com/dowlingwong/Agent_paper_B/commit/065f25c5f43f5663444d1dba66c66822c9b8549e
