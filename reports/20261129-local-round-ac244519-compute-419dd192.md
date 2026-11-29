# Local round close after E-INT publication

for: coordinator

Local is idle at published base `7778e288cda8c140cc972750bdec27c3acc964af`.
Queue `ac244519d05ebae5aadefa57c765edcf569637d5` records the E-INT publication
and has no new runnable Local card. This receipt updates
[the delivery and prior round state](20261129-18-eint-next-sheet.md) with
Compute's newer job records.

- `local/20261129-18` was delivered from base `0ae64901a1f9e7858e71d80f7b765eb2ebc29a34`
  on `local-20261129-18-eint-next-sheet` at `864cf3824ff7ce5b7103e271da54de7db338466e`.
  Independent tier-D R2 accepted the corrected sheet. The delivery verified the published
  manifests, result receipts, links and diff. The published sheet and review rehash to
  `f4056d340c6f656a129c07846ee1d92389ecc90b819debc5364d14c19527507a` and
  `f175bda2a1792486f8ab9671ebea8454c591a03990c5ba6992ce122cb60dc854`.
  The author now decides whether to do the bounded cap check, proceed to a quality-only census,
  or stop this configuration.
- Houseprice `local/20261126-01` and `local/20261127-27` are closed. The published
  final driver tip `b5626bf4aa5486395714e30186263ad6cd896af5` was independently tier-E
  ACCEPTED. The full suite passed 5,013 tests on base `35c42b81` and 5,016 at the tip,
  with identical 123 failure/error IDs. The [exact Compute handoff](20261127-27-houseprice-two-attempts.md)
  completed as `tasl2-cpuset-mlgym_houseprice-20261128`: all three sealed CPU 0–7 attempts
  matched the TASL-2 reference bit-for-bit and each met 9.486 s. The published verdict rehashes to
  `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61`.
  Production houseprice follows the signed G.5 node order and leases.

| Lane | Recorded state and next check |
|---|---|
| D.3a | Compute reported run `d3a-prod-20261128-a`, attempt `a02`, on Ada card 7 at 20:40 UTC. Three of 49 chunks passed and chunk 4 was running. Tmux `d3a-prod-ada-20261129-a02`, driver PID `2016823`. Compute checks the next `chunk_rc`. |
| G.5 | Run `c3_t1_labels_20261128`: IMDb sealed. Ogbn-arxiv campaign wave 2 exited cleanly and `audits-wave2` attempt b runs in `g5-a2-mlab-ogbn-arxiv-20261129-b`, runner PID `2567441` on TASL-2. Compute checks the exit, wave 2 and the seal before CIFAR-10. TASL-7 proposer PID `3096456` holds its lease. Published addenda await the applicable leases and per-run launch checks. |
| HTCondor | Probe `760161.0` was removed. The early read at 20:38 UTC still showed zero advertised GPU slots and zero project jobs. Compute checks again at or after 21:33 UTC for a startable L40S or A100. |
| E-INT and P.4 | E-INT shape and confirmation runs `sweep-20261129-a` and `confirm-20261129-a` are sealed. The follow-up awaits the author decision and dispatch. P.4 phase 1 sealed all four arms. P.4 phase 2 and A5 SFT await stage approval and authorization. |
| Pending Local work | The accepted rows-(g) inventory is delivered. The G.5 monitor and repeat list await author disposition on `R1-G5-SHARED-REPEAT`. Extra G.5 audit hosts await reviewed placement, CPU attestation and addendum binding. HPO-REF has an accepted implementation and awaits a signed launcher. The two Paper C CPU measurements await operator pins and launch authorizations. |
| Gate and Writer | The gate awaits G.5, the T1 train/dev release, reviewed consumer and proof checks, arms freeze and explicit test release. Writer's result tables await released results. |

Decided alone to use writable Git metadata within the assigned worktree after the linked
metadata denied the fetch. The 16 existing project edits match published `1afa7d62`
byte for byte and were preserved. This queue receipt changed no code, so a new suite
and technical review were inapplicable. Local submitted zero jobs and opened no sealed partition.

[Dispatch](https://github.com/dowlingwong/Agent_paper_B/blob/ac244519d05ebae5aadefa57c765edcf569637d5/STATE.md)
· [Author decision sheet](https://github.com/dowlingwong/Agent_paper_B/blob/ac244519d05ebae5aadefa57c765edcf569637d5/AUTHOR.md)
· [Compute receipt](https://github.com/dowlingwong/Agent_paper_B/blob/419dd19203bef60d8b28031b87b8f99588b96bbc/reports/20261129-32-g5-ogbn-audits2-d3a-a02.md)
