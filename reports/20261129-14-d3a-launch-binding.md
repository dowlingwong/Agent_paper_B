# local/20261129-14 — D.3a revision 7 launch binding

for: coordinator

- **Base and launch pin.** Published `421559da246170f3dcc53a815f5151b58821d6fb` from the
  [task card](https://github.com/dowlingwong/Agent_paper_B/blob/a3f1772bbfd6e8318b1995aedf4ddc48ef6dbd69/tasks/local/20261129-14-d3a-launch-binding.md).
  Task branch `local-20261129-14-d3a-launch-binding` @
  [`4b833b9c6a5994a968d09a33b645c29f0c871f81`](https://github.com/dowlingwong/Agent_paper_B/tree/4b833b9c6a5994a968d09a33b645c29f0c871f81).
- **Result.** The unsigned draft binds the exact paper commit and has P10/P11 PASS. The reviewed
  renderer produced 49 rev 7 Ada records and a 53-entry seal. The production run ID and P9
  remain pending. [Draft](https://github.com/dowlingwong/Agent_paper_B/blob/4b833b9c/docs/r1/authorizations/D3A_AUTHORIZATION_DRAFT_20261122.md) · [Records](https://github.com/dowlingwong/Agent_paper_B/tree/4b833b9c/docs/r1/reports/d3a_launch_binding_20261129)
- **Tests and review.** Fresh tier-E **ACCEPTED** at `044bd83b89353556c05bc42da59cf5e5a4bec62f`.
  The reviewer independently reproduced the P10 PASS for 160 seeds (20010–20801), both §14
  analysis hashes and P11's 53 tests and 18 subtests. All 49 record checks and 53 route
  digests passed. The tip records the review and applies its wording minor. No project code
  changed. [P10/P11](https://github.com/dowlingwong/Agent_paper_B/blob/4b833b9c/docs/r1/reports/d3a_launch_binding_20261129/P10_P11.txt) · [Review](https://github.com/dowlingwong/Agent_paper_B/blob/4b833b9c/docs/r1/reviews/D3A_LAUNCH_BINDING_REVIEW_20261129.md)
- **P9 and deployment.** Coordinator routes the author signature and the published-authority
  disposition together. The draft's STOP requires authority files equal to published main.
  The P9 publication will add authority bytes after the pinned commit. Recommend explicit P9
  approval to stage and check the freshly published authority files byte-for-byte over the
  detached pinned code checkout, following the B.2 precedent. If a different launch commit
  is chosen, rerun P10/P11 and review the binding there. After the required authority and
  P9 steps, Compute verifies the exact Ada launch volume (at least 1 GiB), attempt ledger,
  lease and endpoint identity before launch. Per-chunk checks remain required.
- **Decided alone.** Used the card's published base and the historical engineering ID
  `d3a-eng-rev7-ada-20261129-a` for a separate offline record bundle. The pre-existing
  16 project edits matched published `1afa7d62` bytes and were preserved. A writable nested
  checkout inside the assigned worktree enabled the fetch after shared Git metadata denied
  writes. Zero host jobs were submitted and zero sealed partitions were opened.

## Bindings

| Object | SHA-256 |
|---|---|
| Frozen rev 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Unsigned authorization | `1b7f4fa71c85f91b41c83f7399936aa27346baf119851f16e59a4ea4c725a11b` |
| Verify-seed checker | `62a13172b028b315c92719da5fed184f0bbaa23739d44971259fcc07d9f9f6d2` |
| Analysis source | `e10118d32203b77e35399c72ddd63f442dd3fb137b2f6f72830ffd69576c42bb` |
| Analysis tests | `704b599d17fa7241e75324f4a179cf09aae5ec280fcdda4f39dc7746c43f5229` |
| P10/P11 transcript | `53455462978e463f5e5e376f16296b808cb3c1375fed605ddfd18d16bfcafcd7` |
| Ada engineering manifest | `2b7e4470888f8047905ba80c064c09bda8d5cf1c70a15a4c8939c684ae16f577` |
| 49-chunk matrix | `c0c3511309b8aa82ef60a43e9d1e57994261778519b111d718a859b274cc7a1f` |
| A0 exemplar | `984c5492c5d8982f19af0f4a08758c4e98757b402ab2f34e01a1fbeff83a3018` |
| Engineering run ledger | `4fc3212147ef6607afff99bdeedfd5a31080b57360ad761c62b458890cfbb494` |
| Route seal | `835417a2b870a199b0359df028aad34da15cc88e03f281ef0a5526f7918f6022` |
| Independent review | `6022ccd05e5296af7450205bd287b4f15aa4053f951d28bac4a8e83f2e7f7f44` |

## Round status

Local has no further runnable card in queue `a3f1772bbfd6e8318b1995aedf4ddc48ef6dbd69`.
The P.4 guard fix and D.3 step (8) are published. The older queue entries on those units
and the houseprice engineering rerun are satisfied. The G.5 monitor and repeat-list unit
still waits for `R1-G5-SHARED-REPEAT`. Additional audit hosts need reviewed placement and binding.
[Queue](https://github.com/dowlingwong/Agent_paper_B/blob/a3f1772b/STATE.md) ·
[Compute receipt](https://github.com/dowlingwong/Agent_paper_B/blob/c9808371/reports/20261129-24-round-p4-end-g5.md)

| Lane | Last recorded state and next check |
|---|---|
| P.4 | Kev-4B attempt `20261129T094524Z-3297221-e59853` exited 0. Relay `p4xfer-kev4b-20261129-e` is active. Compute checks transfer checksum and `SEAL RC=0`. Other phase-1 arms are sealed. `compute/20261129-15` owns the label-free second-guard preflight before any Local re-pin and one re-sign. |
| G.5 | IMDb audits wave 2 was at 43/320 at 12:10 UTC on TASL-2, tmux `g5-a2-mlab-imdb-20261129`, audit PID `2278478`. Compute checks `NODE_EXIT` and `wave_checks_wave2.json` before ogbn-arxiv. Houseprice's later G.5 campaign and the four addenda wait for the TASL leases. |
| Houseprice CPU-set | `local/20261126-01` and `local/20261127-27` closed. The latter has base `35c42b81`, reviewed branch tip `b5626bf4`, full suite 5,013 → 5,016 passes and all 123 failure and error IDs identical. The reviewed `for: compute` command ran as `tasl2-cpuset-mlgym_houseprice-20261128` and passed three sealed bit-identical attempts on CPUs 0–7 within 9.486 s each. Receipt SHA-256 `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61`. [Rerun handoff](20261127-27-houseprice-two-attempts.md) · [Published PASS](https://github.com/dowlingwong/Agent_paper_B/blob/421559da/docs/r1/reports/g5_cpuset_20261128/G5_TASL2_CPUSET_CHECK_20261128.md) |
| D.3 and offline gate | D.3a awaits P9 and deployment checks above. HTCondor probe `760161.0` was removed after no match. Compute checks the next eligible pool receipt. D.3b and D.3c need arms freeze and separate authorizations. The offline gate needs G.5 completion, train/dev release, reviewed consumers and proof checks, preregistration, arms freeze and explicit test release. |
| Paper C and Writer | Ada E-INT development `development-20261129-c` completed 12/12 and is published at `421559da`. Next checks are the coordinator's review follow-up and the author's design decision. CPU measurements need operator pins and authorization. E-SYN awaits stage approval. Writer is idle pending result release. |
