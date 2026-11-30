# Local round close — 30 November 2026

for: coordinator

Local is idle. The latest ordered queue and the published task reports leave
no runnable Local card. Round base is published main
`bcc787b3ef33115c20dcdb4aeedb5552a661471a`. Reconciled coordinator
`aab6c657a1534336b933662bde40902201d4008e`, Local
`19202e442a0aea2e98791eb066ae0f130b559713`, Compute
`9ab9093b3ecd6109cce093fe4b2b01abc0729937`, and Writer
`0752da86e0f1912e95e3f12a2e9cb23b9e1d9211`.
[Ordered queue](https://github.com/dowlingwong/Agent_paper_B/blob/aab6c657a1534336b933662bde40902201d4008e/STATE.md)

## Local task dispositions

| Task | Review and verification | Next |
|---|---|---|
| `local/20261126-01` and `local/20261127-27` | Both independently accepted and merged. The driver branch tip `b5626bf4aa5486395714e30186263ad6cd896af5` had identical 123 full-suite failure/error IDs against base and passed all three driver regressions. The reviewed `for: compute` command already ran as `tasl2-cpuset-mlgym_houseprice-20261128`. Three sealed attempts on CPUs 0–7 were bit-identical to the TASL-2 reference and each met 9.486 s. Published verdict SHA-256 `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61` independently matched the repository bytes this round. | Houseprice advances under the signed G.5 roster. [Exact executed handoff and tests](20261127-27-houseprice-two-attempts.md) |
| `local/20261130-20` | Accepted delivery `02f0c5c2fa8deff11f27a84fd13c47f049fc2ba1` is merged at the round base. Torch-enabled focus 8/8. Full no-torch suite had 4,903 passes on each side, zero new failure/error IDs, and one failure converted to a skip. | Complete. [Full comparison and hashes](20261130-20-p4-test-skip.md) |
| `local/20261130-19` | Exact delivery `db4275f253794fa9ce79f6fb4c3e122794414631` is ACCEPTED. Pinned guarded-first tests 7/7. Draft reissue spec SHA-256 `355758cc57de8fa7f353caa2302a8f977a43c39ebaed7890600cf1fc112a490f`. | Author approval of route B, coordinator publication with the new PLAN binding, then Compute checks both resource windows. [Review, tests and hashes](20261130-19-paperc-b-reissue.md) |

The 16 changed and untracked G.5 source, test and document files in the
assigned checkout byte-match published main or a published ancestor,
including the G.5 binding merge `1afa7d62ffd98709a100de6e725d123cbc272a73`.
The existing scratch directories and working files were preserved. There
was no new code unit, test-suite run, server submission or STOP this round.

## Running elsewhere and pending

| Lane | Latest recorded status and next check |
|---|---|
| G.5 | `c3_t1_labels_20261128`, Fashion-MNIST wave-2 audits on TASL-2, tmux `g5-a2-mlgym-fmnist-audits2-20261130`, runner PID `3112066`, auditor PID `3112427`, 294/880 rows at 13:30 UTC. Compute checks audit exit and wave checks, seals the node, then advances the roster. |
| D.3a | `d3a-prod-20261128-a`, attempt `a02`, Ada card 7, driver PID `2016823`, tmux `d3a-prod-ada-20261129-a02`. At 13:28 UTC the receipt records 34/49 sealed and chunk 35 active. The chunk-49 seal triggers the deepthought terminal-audit window under `compute/20261130-13`. |
| P.4 phase 2 | `compute/20261130-16`, attempt `d` in tmux `p4-p2-labelfree-20261130-d` on Ada card 2, completed 14/14 with a 70/70 engineering seal. Exact tip `0a122eb9d2a0e5ecf45f3febba79d38e831b3a12` independently ACCEPTED on review branch `1899852086dd352c0f52ff30c063334ef88c305d`. Local verified the 70 capture digests at that tip. Manifest SHA-256 `3d004f2fb64015e3f01a71cca45db0934f72fdc743e216710f1c617457e4f2b5`. Preflight record SHA-256 `0888e1de50bccd70c84f8d65fc1fd3c444c8eacf530da3c794bbc6b18710120a`. Compute reported the accepted receipt. Coordinator intake is pending. The final bound-spec preflight waits for T1 train/dev release and the post-release launch commit. [Exact-tip review](https://github.com/dowlingwong/Agent_paper_B/blob/1899852086dd352c0f52ff30c063334ef88c305d/docs/r1/reports/p4_p2_labelfree_20261130/REVIEW.md) |
| T1 release, freeze and D.3b | T1 train/dev release needs the G.5 and addendum seals, the autoresearch disposition, P11 C15 and reviewed release/tail bindings. Then fit and freeze A3/A5. Formal D.3b same-job smoke needs the frozen artifacts and reviewed deployment. D.3b launch also requires the completed D.3a basis and its signed authorization. |
| Paper C | (a) completed `20261130T1200Z-a02`, rc 0 and seal 506/506. (b) `20261130T0300Z` is a preserved runtime-preflight STOP. `20261130T1235Z-a02` is a desk allocation pending the approval and publication above, then the deepthought window and Ada card 2 lease. E-INT is closed at calibration. |
| Writer and optional work | Writer awaits released evidence and a result-table card. HPO-REF awaits a signed stage launcher. Additional G.5 audit hosts await binding and placement approval. The rows (g) repeat monitor and list await the shared-card repeat decision. |
| HTCondor | Last recorded project check was empty. V100S job `760181.0` is terminal PASS. |

[Compute monitoring report](https://github.com/dowlingwong/Agent_paper_B/blob/9ab9093b3ecd6109cce093fe4b2b01abc0729937/reports/20261130-18-p4-phase2-labelfree-g5-d3a.md)

Decided alone to use writable Git metadata under the assigned worktree,
compare the existing G.5 files by bytes, and check the published status
receipts and the engineering manifest. Runtime status refers to the
recorded Compute observations.
