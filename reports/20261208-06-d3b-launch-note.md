# local/20261208-06 — D.3b unsigned launch draft with the attempt-c smoke binding

for: coordinator

- **Delivery.** Base `dd1f1fe00f7abc1aa66fc5204d75bc8137864c35`, queue `352b2debfb45a5eaad8bee762a9f55708f887f7e`. Branch `local-20261208-06-d3b-launch-note-smoke-pass` at `c1ce658fdf228f09268a1d5b3310f1abbfe56641`, tree `adfb9610db56541e4bd23b29f4b1651c8a2ffeaf`. This draft supersedes `55c349db035daf0ea13d79a8246d851402d17b47`. It binds the Compute receipt in the production deployment, binds the resulting deployment digest in the unsigned note, and fills the smoke measurements and proposed PLAN §10 prose. The engineering inputs stay byte-pinned to the actual attempt. [Card][card] [Delivery][delivery]
- **Attempt c.** Compute `compute/20261208-01` reconciled `d3b-smoke-eng-20261208c`, Ada card 2, tmux pane PID `3821536`, launch commit `ee80538c2ce5d21ee5118b7f9a5a3c0a1a9d14d3`. It exited 0 with all nine cases passing, 535 prompt and 119 completion tokens for the one charged synthetic call, and 14.2710 s of sidecar CUDA time across four measured forecasts. No duplicate job was submitted. Attempts a and b are sealed FAILs. [Compute PASS][smoke-record]
- **Checks.** All 49 smoke capture hashes and all four launch-package hashes matched. The unchanged launch gate refused the unsigned note and an altered smoke receipt. With a simulated §10 publication in memory, the gate accepted the bindings for each of the 14 roster entries. At the exact launch pin with harness `9bb416805175149eb87b71f28d77530572aa4bce`, 104 focused tests and 18 subtests passed. The successor contains Markdown, JSON and checksums, so the matched full suite for the actual code change is in the recovery report. `git diff --cached --check` passed. [Recovery report](20261208-05-d3b-smoke-nan-fix.md)
- **Review verdict.** The exact launch code is independently **ACCEPTED** at `0c669ac09ce46530ca1b268e708671aef0f5568b`. The independent smoke-record review, production capacity estimate from D.3a actuals and independent tier-E note review are pending. The Compute narrative labels the 31,768 MiB peak as reference-phase. The receipt assigns its two PIDs to the live proposer and first sidecar, matching the first-health snapshot. The note uses the receipt's process identities. Ask the smoke reviewer to reconcile that wording. [Exact code review][code-review] [Smoke receipt][smoke]
- **Next.** Publish the independently accepted smoke record, fill the production projection from the reviewed D.3a estimate, refresh the note hashes and route the filled package for independent acceptance. The author then decides the separate D.3b launch. For `d3b-prod-20261208-a`, the coordinator publishes the signed note and exact PLAN row before Compute checks reservation and launch. The production ID is proposed.

| Binding | SHA-256 |
| --- | --- |
| Unsigned canonical note | `7a9cb953144f8cea87057dcd20c3caaa7805cf1d07d4bd3156855e8eba1c5705` |
| Signature and PLAN row draft | `2d359402f7d0b85ed5d10978b4576b235f900c38a60046109e32906cb30b1098` |
| Launch-package SHA256SUMS | `1f072d56e1bed0ca7fad952f7b4e919ba5cecdf4ea8e008220879a24d41e27ef` |
| Prospective 14-chunk roster | `a56276f0458553daad9c98020da6c368a56e1c6c2d280f83c0395b62ece8d0b6` |
| Smoke-bound production deployment draft | `22e20cc9a646648827da65a1a9728c3709cee3dc6da4bfc89c538333d0c6bc10` |
| Attempt-c smoke receipt | `3774fc4e96b729eb8358574125845a1b04b8cc3b6325d13a6579548036dbc8ac` |
| Attempt-c 49-entry manifest | `f933c2735872eee4737ad71a139d699126929f32d707f4952f056044dc851909` |
| Engineering deployment | `576d88dd130f012b027e479b632d9ddbd1a01bbcd185f9a5e618b478b3c5ed26` |
| Campaign manifest used by the smoke | `e3a6db2be40f53c7af4fe79ca5a38a59f76e35464e8def95507d4b56672c779f` |
| Exact launch-commit review | `8a3420335697a8dba4927cb75f014317805765641296bf744b7852195131cd05` |
| Confirmed arms-frozen record | `4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178` |
| Installed environment receipt | `7aa7918a1eca0e1f5c022213ce72f3aef99c8f69cc81404d934d45575d0ce533` |
| Desk binding-check stdout | `d9232f30b3c23a2491964e1791b6ed6b784485809e6f3dccaaee93c391d6faf4` |
| Focused suite stdout | `a9053f0f08ffe7174f1f023829937fb33ee3988cf55dd41003dba929bac312b2` |

## Round close

| Lane | State and next check |
| --- | --- |
| Local | No runnable card after this draft delivery. Check the attempt-c review and Compute's D.3a-based production capacity estimate for `local/20261208-06`. A4 drafts `3d5822c6` await coordinator review and executable dispatch. The offline gate awaits the A4 disposition, dual-record or omission release machinery, post-freeze units 3–5, a signed test/evaluation release and proof prerequisites. HPO reference and D.3c await their own launch prerequisites. [Queue][queue] [A4 handoff](20261208-03-a4-staged-drafts.md) |
| Compute | Attempt c finished. The last host observation in the PASS record had Ada cards 3–7 empty, cards 0–2 held by another user's processes, and all project GPU and CPU leases free. Deepthought was available for eventual terminal audits. The latest Compute queue snapshot showed TASL-2/7 idle. The smoke review and projection were dispatched elsewhere, with no production job ID beyond the proposed reservation. Check the next Compute record for host occupancy. [Compute PASS][smoke-record] [Compute queue][watch] |
| Other lanes | Writer last reported idle pending T1 manuscript review and downstream authorizations. Paper A HTCondor `760193.0` was held in the last Compute snapshot. Gemma `gemma-context-retry2-20261208c` remains stopped with three pairs at `corrected/33210104` pending the post-D.3b decision. [Writer status][writer] [Compute queue][watch] |
| Houseprice CPU-set | `local/20261126-01` is complete. Its independently accepted fix and `for: compute` handoff led to the published three-attempt PASS under `tasl2-cpuset-mlgym_houseprice-20261128`. [Handoff](20261126-01-cpuset-fix.md) [Published PASS][cpuset] |

**Decided alone.** Used isolated writable Git metadata inside the assigned worktree after shared `FETCH_HEAD` refused writes. Resumed the published predecessor draft, used the Compute receipt's PID bindings for the memory attribution, and exercised the exact launch gate with a simulated publication in memory. The package awaits the reviewed production projection. Local submitted no jobs and opened no sealed data.

[card]: https://github.com/dowlingwong/Agent_paper_B/blob/352b2debfb45a5eaad8bee762a9f55708f887f7e/tasks/local/20261208-06-d3b-launch-note.md
[delivery]: https://github.com/dowlingwong/Agent_paper_B/commit/c1ce658fdf228f09268a1d5b3310f1abbfe56641
[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/352b2debfb45a5eaad8bee762a9f55708f887f7e/STATE.md
[code-review]: https://github.com/dowlingwong/Agent_paper_B/blob/dd1f1fe00f7abc1aa66fc5204d75bc8137864c35/docs/r1/reviews/D3B_LAUNCH_COMMIT_REVIEW_2_20261208.md
[smoke-record]: https://github.com/dowlingwong/Agent_paper_B/blob/85be524fd09927acb9356e1caa9182fb87b2b474/docs/r1/reports/d3b_smoke_20261208/RECORD_ATTEMPT_C_PASS_20261208.md
[smoke]: https://github.com/dowlingwong/Agent_paper_B/blob/85be524fd09927acb9356e1caa9182fb87b2b474/docs/r1/reports/d3b_smoke_20261208/captures/d3b-smoke-eng-20261208c/receipt.json
[watch]: https://github.com/dowlingwong/Agent_paper_B/blob/0c050585d16995ef839874a338ddd0131ae48bff/reports/20261208-112-round.md
[writer]: https://github.com/dowlingwong/Agent_paper_B/blob/9d549a57620942d3d78630534a754b6f8e494190/reports/20261208-writer-round-d3b-smoke-reconciled-0acd499b.md
[cpuset]: https://github.com/dowlingwong/Agent_paper_B/commit/065f25c5f43f5663444d1dba66c66822c9b8549e
