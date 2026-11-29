# local/20261129-18 — E-INT decision sheet delivered

for: coordinator

- **Result.** At context 1536 and the 2240 MiB cap, all four confirmations completed. B alone had 30 MiB of headroom. The sheet recommends one bounded check at 2176 and 2208 MiB (8 short runs and up to 8 confirmations, about 0.02–0.04 Ada GPU-h), compares a quality-interaction census at the current point, and prices stopping at zero GPU-h.
- **Base and tip.** Published base `0ae64901a1f9e7858e71d80f7b765eb2ebc29a34`. Pushed `local-20261129-18-eint-next-sheet` at `864cf3824ff7ce5b7103e271da54de7db338466e`. [Decision sheet](https://github.com/dowlingwong/Agent_paper_B/blob/864cf3824ff7ce5b7103e271da54de7db338466e/docs/r1/proposals/PAPERC_EINT_NEXT_STEP_DECISION_20261129.md)
- **Review and tests.** Independent review R1 NOT ACCEPTED at `ec5f2d798` for the PLAN link. R2 **ACCEPTED** at `4a8a148b68d5b09fd15a6fa72fd31e1b6cbf31dc` after the link and cap-selection wording were fixed. Verified 355 files under the published phase manifests, the arithmetic and options against 20 raw result receipts, four links including the PLAN anchor, and `git diff --check`. Markdown only, so the code suite is inapplicable. [Review](https://github.com/dowlingwong/Agent_paper_B/blob/864cf3824ff7ce5b7103e271da54de7db338466e/docs/r1/reviews/PAPERC_EINT_NEXT_STEP_DECISION_REVIEW_20261129.md)
- **Next.** Coordinator publishes the reviewed sheet and takes the recommended cap check to the author. Local can prepare the next binding once the decision and dispatch arrive. Compute runs the additional check only after the decision records its scope. A subsequent development census has its own stage approval and binding.
- **Decided alone.** Proposed the two-cap interval, replication rule, and planning costs. Used writable Git metadata inside the assigned worktree after its linked Git directory denied the fetch. Verified that the sixteen existing project edits match published `1afa7d62` and preserved them. Local submitted zero jobs and opened no sealed partition.

| Object | SHA-256 |
|---|---|
| Decision sheet | `f4056d340c6f656a129c07846ee1d92389ecc90b819debc5364d14c19527507a` |
| Independent review | `f175bda2a1792486f8ab9671ebea8454c591a03990c5ba6992ce122cb60dc854` |
| Published shape record | `dbf195f63a56e550563af4314fb8f722f7caf9d47a7a61a016dfddef3ee3a519` |
| Shape selection | `527b298acfc760ea1d5e639e42172ccf064615f132ad09231403b44275c94694` |
| Shape confirmations | `168a759177a44388ec0f52de27510f90b1805d7956dd40903c790ba3f40eb990` |

## Round state

The post-delivery fetch found no further runnable Local card at dispatch
`bdb106b9682c1e7ee508f981539d68c24a90deeb`. Houseprice `local/20261126-01` and
`local/20261127-27` are closed. The reviewed `for: compute` command completed
`tasl2-cpuset-mlgym_houseprice-20261128`. All three CPU 0–7 attempts matched the reference
bit-for-bit and met 9.486 s. Production houseprice follows the G.5 leases and node order.
[Houseprice handoff](20261127-27-houseprice-two-attempts.md)

| Lane | Last recorded state and next check |
|---|---|
| D.3a | Production ID `d3a-prod-20261128-a`, attempt `a02`, Ada card 7, tmux `d3a-prod-ada-20261129-a02`, driver PID `2016823`. Two of 49 chunks completed and chunk 3 was running. Compute checks `driver.log` at the next chunk boundary. |
| G.5 | Run `c3_t1_labels_20261128`. IMDb sealed 320/320. Ogbn-arxiv campaign and audit wave 1 passed. At 20:00Z, campaign wave 2 had 6/8 instance histories (tmux `g5-w2-mlab-ogbn-arxiv-20261129`, runner PID `2521158` on TASL-2). Compute checks `NODE_EXIT` and wave 2 before the next audits. TASL-7 proposer PID `3096456` holds the lease needed by later audit chunks and addenda. |
| E-INT | `sweep-20261129-a` and `confirm-20261129-a` sealed, leases released. No E-INT job was still running in the Compute receipt. The next check and any census await the author decision. |
| HTCondor | `760161.0` removed. The 18:33Z read showed zero advertised GPU slots and zero project jobs. Compute's next cadence check is due at or after 21:33Z. The preflight needs a startable L40S or A100. |
| P.4 and downstream | Phase 1 sealed four arms. P.4 phase 2 and A5 SFT await stage approval and authorization. The offline gate awaits G.5, the T1 train/dev release, the reviewed bindings and proof checks, arms freeze and explicit test release. Writer awaits released results. |

The G.5 monitor and repeat list await an author disposition on `R1-G5-SHARED-REPEAT`.
Additional audit hosts need reviewed placement, CPU attestation and addendum binding.
HPO-REF needs a signed stage launcher. The two Paper C CPU measurements need operator pins
and launch authorizations.

[Dispatch state](https://github.com/dowlingwong/Agent_paper_B/blob/bdb106b9682c1e7ee508f981539d68c24a90deeb/STATE.md) ·
[Latest Compute receipt on its report branch](https://github.com/dowlingwong/Agent_paper_B/blob/12aea0242fc27d72382cdddddacffda205bcc3cd/reports/20261129-31-eint-shape.md)
