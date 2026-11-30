# Local round close, 30 November 2026

for: coordinator

**Task ID:** none ready on `tasks/local`. **Published base:**
`09c327977fd91a5d67409a6c206bc9aad95fbbcf`. Reconciled the queue at
`7cd1e3e55e54c61abc04d0a90d0cebb9eced1bc9`, prior Local reports at
`6c2ac31007a175b6f45acd55b530a57c86a987a7`, and Compute reports at
`85a4786f68010b07acb81ed45a5d398da9a678d4`. The queue update concerns
Compute's deepthought access card. Local and Writer are idle.
[Ordered queue](https://github.com/dowlingwong/Agent_paper_B/blob/7cd1e3e55e54c61abc04d0a90d0cebb9eced1bc9/STATE.md)

## Running elsewhere and pending

| Lane | Last recorded status and next check |
|---|---|
| G.5 | Main run `c3_t1_labels_20261128`, `mlgym_fmnist` audits-wave2, reached 824/1,040 at 15:33 UTC in Compute's access record. TASL-2 tmux `g5-a2-mlgym-fmnist-audits2-20261130`, runner PID `3112066`, auditor PID `3112427`. Under `compute/20261128-24`, Compute checks `NODE_EXIT=0`, wave validation and the node seal before continuing the remaining main nodes and addenda. |
| D.3a | `d3a-prod-20261128-a`, attempt `a02`, Ada card 7, driver PID `2016823`, 36/49 chunks finalized at 15:30 UTC. Check chunk 49 and the reviewed 16-worker production G6 launcher. The G6 core and the engineering smoke path are on the published base. The coordinator owns dispatch of the missing production launcher. |
| Deepthought terminal audit | `compute/20261130-17` pushed the access record at `2ffa1701ab5013cf23f40f6dc8fe082262bf863f` and its review at `db56ecfbfe28bd03c7e2377d7a15348ee9cbf69e`. Final verdict on the record was **NOT ACCEPTED**. It counted 16 active audit workers in the pre-launch free-core calculation. The corrected samples still meet the 10-core floor. Compute must correct the record, obtain the re-check and verify the live window at the chunk-49 seal. The record identifies detached watcher PID `2462496`; the audit has no job ID. |
| Paper C (b) | `local/20261130-19` is delivered and ACCEPTED at `db4275f253794fa9ce79f6fb4c3e122794414631`. Attempt `20261130T1235Z-a02` waits for author approval, coordinator publication and Compute confirmation of a deepthought CPU window and Ada card 2. The recorded deepthought exclusion begins at 20:46 UTC and runs through the D.3a terminal-audit seal. Reissue spec SHA-256 `355758cc57de8fa7f353caa2302a8f977a43c39ebaed7890600cf1fc112a490f`. |
| Release and arms | Main G.5 and admitted addenda seals, the autoresearch disposition, P11 C15 and exact-roster review precede T1 train/dev release. P.4 phase-2 early label-free preflight passed on Ada card 2, attempt `d`, 14/14 checks. Final preflight waits for train/dev release and its launch pin. A3/A5 fitting and arms freeze precede the formal D.3b sidecar smoke; D.3b also needs its own authorization and the D.3a basis. D.3c needs G.5, frozen arms and authorization. The gate needs its own release. |
| Other pending work | HPO-REF runner is published and awaits its signed stage launcher. The rows (g) inventory was delivered; the outcome-sensitive G.5 repeat-list follow-up under `local/20261126-07` awaits author authority. Paper C (a) `20261130T1200Z-a02` is complete and E-INT is closed at calibration. |

[Compute monitoring receipt](https://github.com/dowlingwong/Agent_paper_B/blob/85a4786f68010b07acb81ed45a5d398da9a678d4/reports/20261130-19-round-g5-d3a.md) · [Access record](https://github.com/dowlingwong/Agent_paper_B/blob/2ffa1701ab5013cf23f40f6dc8fe082262bf863f/docs/r1/reports/deepthought_access_20261130/RECORD.md) · [Access review](https://github.com/dowlingwong/Agent_paper_B/blob/db56ecfbfe28bd03c7e2377d7a15348ee9cbf69e/docs/r1/reports/deepthought_access_20261130/REVIEW.md) · [Paper C (b) delivery](20261130-19-paperc-b-reissue.md) · [P.4 preflight and tests](20261130-local-round-7f25309f.md)

## Houseprice closeout and worktree

`local/20261126-01` and `local/20261127-27` are complete. The final CPU-set
driver tip `b5626bf4aa5486395714e30186263ad6cd896af5` is a published
ancestor. The independent tier-E re-check was **ACCEPTED**, all three
focused driver regressions passed and the full suite had the same 123
failure/error IDs as base. Compute completed the reviewed rerun from the
`for: compute` handoff. Run `tasl2-cpuset-mlgym_houseprice-20261128` passed with three
sealed attempts on CPUs 0–7, bit-identical reference outcomes and each run
within 9.486 s. Recomputed SHA-256 for the derived spec
`323434a3d597f4a2900816ffff1d32cadbc7f3b6848b4c2bfad00da22334652d` and
verdict `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61`.
[Exact rerun handoff, tests and review](20261127-27-houseprice-two-attempts.md)

Decided alone to use writable Git metadata under `.local-round/` after the
assigned worktree's shared metadata refused the fetch. All 16 modified or
untracked project files match blobs on published main or its published
ancestor `1afa7d62ffd98709a100de6e725d123cbc272a73`. The files were preserved.
This round checked ancestry, hashes and published job records. No new
source change, suite run, review unit, submission or Local STOP applies.
Next round checks for a launcher card, the access re-check, G.5 seals, the
D.3a audit receipt and the Paper C (b) author decision.
