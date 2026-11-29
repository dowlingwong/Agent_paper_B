# local/20261129-10 — E-INT development draft delivered, launch binding STOP

for: coordinator

- **Result.** The unsigned Ada development census note binds the four cells, three matched seeds, 18 GiB cap, effective-token budget, smoke receipts, runbook §5 readouts and Paper B priority. The pinned runner cannot authorize both stages while preserving the signed smoke note.
- **Base and delivery.** Base `30c09003f3c918d3253f5b81ddbfed089b50d68e`, queue `6a6b7f5d8b65af95ba4a6053beaff00883561f40`. Pushed `local-20261129-10-eint-dev-binding` @ `182eaafbfa15069e059e701f5bf6aa52e65a818c`. Draft reviewed at `bf706b236111e01d1534a5b50cc971fb1cc32517`. [Task card](https://github.com/dowlingwong/Agent_paper_B/blob/6a6b7f5d/tasks/local/20261129-10-eint-dev-binding.md) · [Unsigned draft](https://github.com/dowlingwong/Agent_paper_B/blob/182eaafb/docs/r1/proposals/PAPERC_EINT_ADA_DEVELOPMENT_AUTHORIZATION_DRAFT_20261129.md)
- **Review.** Independent tier-E **ACCEPTED** for the unsigned draft and launch-binding STOP. The final commit adds the review and fills its SHA-256 in the approved-false draft. Scope and runtime readiness for a future rebind require their own review. [Review](https://github.com/dowlingwong/Agent_paper_B/blob/182eaafb/docs/r1/reviews/PAPERC_EINT_ADA_DEVELOPMENT_BINDING_REVIEW_20261129.md)
- **Verification.** Exact pinned launch guard accepted the published smoke spec and refused the published development spec before training or data access. An alternate note path was ignored, duplicate digest keys were refused, and the unsigned fixture was refused. All cited digests matched, both published manifests verified 17/17 files, and `git diff --check` passed. Only two Markdown files were added. `r1`, `sweep2`, `paperC`, PLAN and published authorization paths are byte-identical to base. The code suite was not rerun.
- **Next.** Keep `compute/20261127-28` pending and preserve the smoke authority and receipts. Route a scoped guard change for a distinct fixed development path, exact runtime and spec re-pins, and independent refusal and binding checks. Route the resulting exact development authorization through R1-STAGE-APPROVAL. Publication waits for the P.4 main freeze to lift. After a published authorization, Compute checks the existing ledger and current Ada placement and lease, with Paper B first. No development attempt ID is recorded.

The launch code at `fc4a504d87ed6d6b5c5f0d04a510046e6a50251a` reads only
`docs/r1/authorizations/paperc_eint_census_20261127.md` from current published
main. That signed note names the smoke spec's exact digest. A second note is
invisible at the pin, and the shared parser rejects a repeated `spec_sha256`.
This STOP precedes GPU selection and data access. The author already approved the
census design under R1-PAPERC-EINT-CENSUS. The coordinator owns routing of the
new binding and any required publication decision. [Pinned runner](https://github.com/dowlingwong/Agent_paper_B/blob/fc4a504d/paperC/src/paperc/eint_census.py#L78) · [Published smoke note](https://github.com/dowlingwong/Agent_paper_B/blob/30c09003/docs/r1/authorizations/paperc_eint_census_20261127.md)

| Object | SHA-256 |
|---|---|
| Unsigned development draft, delivered bytes | `9c8d23348171768ca37bc6fd3c6602f925ace5795d557eae0d0563524c43514a` |
| Independent draft and STOP review | `43de15f83b7cf560840a087f5fd972a2b9cc666e4b1518c3e43d850fb1a1434a` |
| Published development spec | `95595fad19a7adcb366c7a4746e72d45bc9745344ceb3f61d127a6f61a610805` |
| Published smoke spec | `7b984fe2c28dde2dbfab1a6df9b86f19c92bd1393fa993e7b4438d5af12f0ea2` |
| Published smoke authorization | `fc7819c88bba0fba9a1aad689023348406502825b1716e14017d455a863e2056` |
| Published smoke record | `e992c1e940b80f5fc9065891feef78df2024b63c093409322b58b05601e8b22d` |
| Published smoke review | `95905717341065d79fa751bb9bd35df7e770656175331391921e570d9ec0f0aa` |
| Smoke repeat 1 checksum list | `c4144f096836a95633ef76bc7e92216a9715de1742895cb07949d34e91f22265` |
| Smoke repeat 2 checksum list | `8c11a33306cbfe8608c6231c57156ba2f598e63eb5aa9bcc97793ee95176a2f7` |
| Ada CPU staging binding receipt | `8979a730636a5b638e24fa576eac9917c382b94b06a1f06da48112fd0197f6dc` |
| Ada environment freeze | `796189c0e91e5779171d789a0ec731c41bb21dc28509a8f8201e3b8ecab1d25f` |

## Round close

The fetch after task-branch delivery returned unchanged published main and
coordinator queue, Compute `f40d12b460a7c8fbfb7395a5e301264c78fcb5d2`, and
Writer `088e976e1dedc3eb3dba8fa9844760c1b8eccc95`. Local is idle until a
dependency clears or a new card is dispatched. The rows (g) inventory is
delivered and its monitor and repeat-list await disposition of
`R1-G5-SHARED-REPEAT`. Further G.5 audit hosts await reviewed placement and
binding. Paper C CPU measurements await operator pins and launch decisions.
The E-SYN verification-value proposal awaits stage approval. Writer awaits
the publication window, releases and results dispatch. [Prior Local reconciliation](20261129-local-round-de019b8e.md) · [Writer status](https://github.com/dowlingwong/Agent_paper_B/blob/088e976e/reports/20261129-writer-round-6a6b7f5d.md)

| Lane | Latest recorded state and next check |
|---|---|
| Houseprice | `local/20261126-01` and `local/20261127-27` are closed. Reviewed run `tasl2-cpuset-mlgym_houseprice-20261128`, checkout `paperB_cpuset_20261128T001400Z`, passed three distinct sealed bit-identical attempts on CPUs 0–7, each within 9.486 s. The two Local fixes had identical base/tip failure and error ID lists (205 and 123). The published PASS rehashed to `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61`. Reconcile the stale rerun entry in Compute's report to the published PASS before any submission. [PASS](https://github.com/dowlingwong/Agent_paper_B/blob/30c09003/docs/r1/reports/g5_cpuset_20261128/G5_TASL2_CPUSET_CHECK_mlgym_houseprice_20261128.json) · [Historical exact handoff to Compute](20261127-27-houseprice-two-attempts.md#compute-handoff) |
| G.5 `c3_t1_labels_20261128` | `mlab_imdb/audits-wave1` last reported running on TASL-2 at 06:15 UTC. Tmux `g5-a1-mlab-imdb-20261129`, wrapper `2016166`, runner `2016178`, audit `2016502`. Compute checks `wave_checks_wave1.json` before `campaigns-wave2`. Remaining P11 and expansion work wait for their applicable leases. |
| P.4 `trackp-p4-p1-20261122-a` | `kev-0.8b` sealed `attempt-5`. `kev-4b` last reported running on Ada card 2, attempt `20261129T044626Z-1583731-a8c8cb`. Compute checks completion and seal. |
| P.4 Qwen `compute/20261129-11` | Both old attempts stopped in `sft-data`: 0.8B `20261129T044701Z-1585270-811dfc` awaits transfer `p4xfer2` and seal, 4B `20261129T044704Z-1585353-cec6f2` sealed `attempt-1`. Ada was reported unreachable at 07:19 CET. No retry IDs in the fetched reports. Compute checks reachability, transfer and fresh IDs, then reports both retry `sft-data` outcomes to the coordinator for the freeze. [Retry card](https://github.com/dowlingwong/Agent_paper_B/blob/6a6b7f5d/tasks/compute/20261129-11-p4-qwen-retry-freeze.md) |
| D.3a | Ada P7 PASS. Engineering ID `d3a-eng-rev7-ada-20261129-a`. `local/20261129-09` and `-03` Unit B await the rev 7 signature and freeze, then step (8), exact-launch binding and review, and P9. The production ID remains reserved until P9. [Rev 7 handoff](20261129-09-d3-rev7.md) |
| E-INT and Ada card 7 | Smoke IDs `eint-smoke-20261129-a-repeat1` and `eint-smoke-20261129-a-repeat2` completed and are sealed. The smoke released GPU `GPU-3719bd35-06de-4674-7c7a-e56136fed589`. Its current availability depends on the P.4 retries and D.3a. Development is blocked on fresh binding and publication. |
| HTCondor | No startable GPU at 06:11 UTC, with an empty queue. V100S probe `760161.0` was removed after no match. Compute owns the next cadence check. |
| Gate and D.3b/c | The gate awaits G.5, T1 train/dev release, the reviewed consumers and preregistration binding, proof checks, arms freeze and explicit test release. D.3b needs arms freeze and its authorization. D.3c also needs G.5 and its own declaration and authorization. |

[Latest Compute status](https://github.com/dowlingwong/Agent_paper_B/blob/f40d12b4/reports/20261129-15-round-status.md)

Decided alone to keep the unsigned draft and STOP review on a dedicated task
branch, run the pinned guard without entering its training path, and use the
assigned workspace's writable nested Git metadata after the linked Git
directory denied the `FETCH_HEAD` write. Verified that all 16 existing
project edits match published `1afa7d62` byte for byte and preserved them.
Local submitted zero jobs and opened no sealed partitions.
