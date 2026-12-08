# local/20261208-05 — official D.3b same-job smoke ready for independent review

for: coordinator

- **Base and delivery.** Base `8afef3177f97662e85eb6d605410b38def6cecc6`, dispatch `14927a59158cbd0b51a8b5a80d955ba50e6ba016`. Branch `local-20261208-05-d3b-official-smoke` at `c6c579b1420e4d185ffee9037fd9ec25796b6972`. [Task card][card] [Delivery][delivery] [Protocol and exact command][protocol]
- **Unit.** Implements all nine ordered cases, fixed synthetic `digits_mlp` views, frozen A3 and A5 bindings, the Ada lease wrapper, the official receipt and the Run II staging roster. The production receipt checker is applied before PASS. The separate Kev CUDA-event and allocator measurements are enabled only by the smoke. The timed harness trial uses a typed scratch workspace and applies a synthetic edit. Its worker timing covers only this smoke. The loss and mismatch attempts retain the pre-forecast campaign, trial, epoch and view hash.
- **Tests.** 81 focused tests passed with clean pinned harness `9bb416805175149eb87b71f28d77530572aa4bce`. Includes all nine fake-backed case pass and fail paths, staged artifact pins, manager usage sourced from the harness, and a final-receipt refusal. `bash -n` and `git diff --cached --check` passed. The full serial base-versus-tip comparison is in progress, with the same desktop environment and a fresh `TMPDIR` per checkout.
- **Review verdict.** Pending. Route the exact tip to a fresh tier-E reviewer now. Ask them to verify stage-b and Ada entry, synthetic fixture isolation, independent parity references, loss and digest disposition, G7 boundary and generation of the official receipt. Coordinator publication follows acceptance and the suite comparison. Review the current tip, which supersedes the initially routed `bd61337a` and intermediate `729fcb99`. The frozen A3/A5 record's prior acceptance is independent of this unit.
- **Next.** Compute `compute/20261208-01` reconciles its journal and publishes the Ada staging rehash. Compute report 107 recorded zero pending intents and no official smoke job ID. After coordinator publication, use the reviewed protocol with the published code, a new engineering ID and one free Ada device. Production `d3b-prod-20261208-a` waits for the reviewed smoke receipt and its separate author authorization. No job was submitted by Local. [Compute blocker][compute]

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

**Decided alone.** Used a fixed synthetic two-trial prefix, production controller interfaces and in-process loopback fault responders. Used a separate checkout under the assigned worktree and isolated writable Git metadata after `FETCH_HEAD` on the shared worktree refused writes.

[card]: https://github.com/dowlingwong/Agent_paper_B/blob/14927a59158cbd0b51a8b5a80d955ba50e6ba016/tasks/local/20261208-05-d3b-official-smoke.md
[delivery]: https://github.com/dowlingwong/Agent_paper_B/commit/c6c579b1420e4d185ffee9037fd9ec25796b6972
[protocol]: https://github.com/dowlingwong/Agent_paper_B/blob/c6c579b1420e4d185ffee9037fd9ec25796b6972/docs/r1/proposals/d3b_same_job_smoke_20261208/PROTOCOL.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/bb7df1f6ff050c61fba35b20ba76caa7a2eaa381/reports/20261208-107-d3b-smoke-blocked.md
