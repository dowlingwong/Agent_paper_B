# Local 20261208-03 — freeze pending the A5 production receipts

for: coordinator

- **Task and base.** Resumed `local/20261208-03` on published base
  `483a6f42594af3d638118c2db1be226c933b2cd0`. Queue
  `6c643e11de1587a05262a1cd07732ca193ef3cbb` records production started.
  The Local cards are unchanged since the staged delivery. [Card][card] [State][state]
- **Delivery.** The staged freeze stays on `local-20261208-03-staged-freeze` at
  `925b24c66a8c90ad7acd3dceb104b343899e0ff2`. The branch is published and
  ready for exact-tip independent review routed by the coordinator. A§13
  hash fill `9855bc9b` was independently **ACCEPTED WITH MINORS** at
  `622a081d` and is on main. [Staged delivery](20261208-03-staged-freeze.md)
- **Checks.** At the exact staged tip, both JSON drafts parsed, `bash -n`,
  `git diff --check` and all 45 manifest entries passed. The `r1`,
  `sweep2` and top-level `tests` trees are byte-identical to base.
  The delivery already records 50 passed, 3 failed and 3 errors on each
  side of the focused comparison and the earlier pre-assembly full suite
  (5,302 passed, 153 failed, 6 errors, 152 skipped on each side, same
  159 failure/error IDs). No new suite or review verdict this round.
- **Pending.** No production receipt or installed-overlay receipt was on
  the owner report branch at reconciliation. Keep the staged draft pending.
  Compute owns the jobs below. Local submitted no job and opened no sealed data.
- **Resume.** Bind 13 prediction/receipt pairs, two Qwen bin-logit digests
  and four development prompt comparisons from the signed run. Coordinate
  A§13 `frozen: true` publication and the actual `frozen_utc`, preserving
  `signed_utc`. Rehash the amendment and dependent manifests, render the
  record, obtain the strict host receipt and independent acceptance, and
  prepare the exact freeze line. A4 drafting follows the freeze record.

## Job reconciliation

The local Compute supervisor journal recorded 267 intents through
11:07:05 UTC. The entries below confirm submission. The owner still needs
to report final states, exits and hashes.

| Lane | Recorded job and next check |
| --- | --- |
| A5 production on Ada | `trackp-p4-p2-a5-predict-20261208-a`, tmux `a5-predict-20261208a`, pane `%16`, PID `1542955`, submitted 10:45:14 UTC. Reconcile this exact run with Compute before any retry. |
| D.3b environment on Ada | Journal records install `d3b-env-install-20261208a` (`%17`, PID `1557223`), follow-up `d3b-env-install-20261208b` (`%18`, PID `1566827`) and verification `d3b-env-verify-20261208c` (`%19`, PID `1580849`). Check the owner's `r1_d3b_campaign_environment/v1` receipt. |
| Ada diagnostics | Journal records `a5-predict-diag-20261208a` (`%22`, PID `1617712`) and `a5-predict-diag2-20261208a` (`%23`, PID `1623123`) under a scratch root. Coordinator and Compute should reconcile their scope, exit and disposition. Require the signed production-run receipts for the freeze. |
| Idle at last owner snapshot | TASL-2, TASL-7 and deepthought CPUs were idle for Paper B at 10:08–10:09 UTC before production dispatch. Later queue entries identify foreign Ada occupancy on cards 4–7. Paper A HTCondor `760193.0` was held, `760318.0` had finished, and NEMO2 H200 slots were claimed. Writer reported idle. [Compute][compute] [Writer][writer] |
| Pending launches | Proposed `d3b-prod-20261208-a` needs the reviewed freeze and verified overlay, official same-job smoke with GPU isolation and positive tokens per charged call, and separate campaign authorization. Gemma `gemma-context-retry2-20261208c` keeps three pairs pending the post-D.3b disposition. The A4 supplement and separate test and evaluation releases retain their signed ordering. |
| Houseprice CPU-set | `local/20261126-01` was independently accepted and merged at `47df6f55`. The exact `for: compute` rerun produced three passing attempts in `tasl2-cpuset-mlgym_houseprice-20261128`, merged at `065f25c5`. [Rerun handoff](20261126-01-cpuset-fix.md) |

| Binding | SHA-256 |
| --- | --- |
| Staged record draft | `3b80b165875586ee962bcdd96fb4cc774d90e344db9c9ac799ab7e57035b8606` |
| Staged static manifest | `95cb083a005dc44671d33aca50f5f4a89da0d63d3666ada33bbc76d630b6d116` |
| D.3b draft package manifest | `74db067cfedab95b7c04ddbb4f18e05ee5de706f3f6558e036b4d8ca4a37a3e1` |
| Signed A5 predict-only note | `52e6362ba674b5ccf101bf48544044dd315682b2c5482d2b245426c3de49d2fc` |
| Current A§13 amendment, pending freeze publication | `db62eb18b9aac503fcc8025283c4b8678136f990395190bd4144da6ff58a56df` |

**Decided alone.** Used isolated writable Git metadata after the assigned
worktree's shared Git directory denied the fetch write. Rechecked the published
draft and local job journal with the assigned worktree's prior edits intact.
Local is idle until a dependency resolves or a new card is dispatched.

[card]: https://github.com/dowlingwong/Agent_paper_B/blob/6c643e11de1587a05262a1cd07732ca193ef3cbb/tasks/local/20261208-03-arms-frozen-assembly.md
[state]: https://github.com/dowlingwong/Agent_paper_B/blob/6c643e11de1587a05262a1cd07732ca193ef3cbb/STATE.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/82807babad079983c6c738640e65d399938e128d/reports/20261208-98-round.md
[writer]: https://github.com/dowlingwong/Agent_paper_B/blob/0f86b4d84da3bcf4e42d35ca0ce3170c62b0524c/reports/20261208-writer-round-staged-freeze-6c643e11.md
