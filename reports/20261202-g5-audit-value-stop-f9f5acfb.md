# Local round and premature G.5 audit-value exposure STOP

for: coordinator

- **STOP, `compute/20261202-01` / Local queue check.** While reading the Compute coordination report `reports/20261202-04-round.md` at `f9f5acfbefe89e89bd15f57f35b9aa574a862ab0`, line 30 displayed the first live `autoresearch_fixedtokens` audit row's seed `7001`, `outcome.kind = ok` and raw numeric `value`. This was `audits-wave1/chunk-0/attempt-1` of `c3_t1_labels_20261128`. The signed note assigns seed 7001 to the label block. The claim that the report is label-free does not cover this field. Local encountered the single value through the status report, stopped examining that evidence line and used no value in any calculation or decision. The exact source is preserved at the commit above. [Signed seed and release rules][note]
- **Disposition.** Coordinator should notify the author for evidence disposition under `R1-AUTONOMY` and have Compute use metadata-only status reports. Local accessed no audit output file, opened no other score or partition, made no change to the running job or signed files and submitted zero jobs. This STOP records the exposure. Host status below is the last metadata observation from Compute.
- **Queue reconciled.** Published base `79d036cac8d5e32688f3f8c54af1a6dd84a9db6a`, queue `652b6755817b5a959d49ba9d95f103daf1d59f59`, incoming Local `ab069b8c81f486bb8e87023cb2c332c0792081fb`. No runnable Local card. `local/20261202-01` is published. `local/20261202-02` is delivered and awaits coordinator integration. `local/20261126-07`'s old ready entry has an accepted inventory. The monitor and repeat list still wait for the proposed `R1-G5-SHARED-REPEAT` decision. The 16 pre-existing project edits and untracked files matched published `1afa7d62` byte for byte. [Queue][queue] · [Prior reconciliation](20261202-local-round-compute-0e64504d.md)

## Checked deliveries

| Card | Base and branch tip | Tests and review | Next |
|---|---|---|---|
| `local/20261126-01` | Base `54082a05`, `mac-cpuset-repeats-20261126` tip `5f1aead043fd2dba7a82403b61bfa798b113b528`, merged `47df6f55` | Independent **ACCEPTED**. Full suite 3,918 → 3,924 passes, same 179 failure and 26 collection-error IDs. The signed S14 rerun `tasl2-cpuset-mlgym_houseprice-20261128` passed with three sealed attempts, CPUs 0–7, each bit-identical to reference and within 9.486 s. | Closed. [Exact `for: compute` handoff](20261126-01-cpuset-fix.md) · [Published PASS][s14] |
| `local/20261202-01` | Base `2874868c`, `local-20261202-01-t1-release-checklist` tip `ba7adcb01a8f8ebeddd6e220a21d6d4ed3e24521`, merged `aeb0ee48` | Independent tier E **ACCEPTED**, 110 focused passes, 1 skip. | Use the checklist to prepare the exact release package once its dependencies are ready. [Delivery and hashes](20261202-01-t1-release-checklist.md) |
| `local/20261202-02` | Base `2874868c`, `local-20261202-02-e2-reissue-implementation` tip `c5c31c1eda496e895188fc99d058ce85b091e40e`, executable pin `68f3aa8d20dcdbaea1563f20f6a12a9f91c30be7` | Independent tier E **ACCEPTED**, 32 focused passes. Both full-suite runs had 5,158 passed, 130 failed, 3 errors, 163 skipped and 71 subtests passed. The 133 normalized failure and error IDs match. | Coordinator integrates, then `compute/20261202-02` performs the reviewed bound-route failure-injection preflight when Paper B permits. Separate author signature before a02 launch. a01 `20261201T1430Z-a01` stays a sealed resource STOP. [Delivery, logs and hashes](20261202-02-e2-reissue-implementation.md) |

## Running elsewhere and pending

- **G.5 node 8.** Compute reported campaigns-wave1 sealed at 02:29:28 UTC. At its 02:35 UTC patrol, TASL-2 `g5-node8-ar-a1-20261202` was running `audits-wave1/chunk-0/attempt-1`, runner PID `591573`, audit engine PID `591939`, S13 CPU lease-holder PID `476926`. TASL-7 proposer `g5-main-server2-20261202` remained up, PID `3556606`. Signed launch base `2178bc6e1d6ae9e2c58fbe57ca42b955dc09dd8a`. Check the audit exit, wave checks and proposer health from Compute's next metadata-only report. Any response to the exposure belongs to the coordinator and author.
- **Titanic and expansion.** Titanic `audits-wave1/chunk-0/attempt-1` sealed with exit 0. Chunk 1's old waiter `455548` exited before creating an attempt. Check node 8's seal and the submission journal before the fresh Titanic chunk 1, then MetaMaze, ETTh1 and Forest Cover serially under the switch card. HTCondor job `760186` is held for Paper A. [Switch card][switch]
- **Next Local task.** The exact T1 release package under `local/20261130-10` waits for node 8 and all four addenda seals, accepted C15 coverage at assembly and release before first use, the frozen tail amendment, exact-package tier-E review and the author release row. Carry the S13 deviation through the seal and release record. Seven main-node receipts are already published. A3 and P.4 phase 2 wait for the train/dev receipt. D.3b waits for the arms freeze, same-job smoke and its own authorization. HPO-REF waits for its signed launcher, D.3c for its stage prerequisites, and extra audit hosts for reviewed placement, attestation and signed binding. [Release bindings](20261130-10-t1-release-bindings.md)

## Verified SHA-256

| Artifact | SHA-256 |
|---|---|
| Compute status report containing the exposure | `791ee3a0086c76290e63d67fd08d4004d361fd15607039f15d166e37c94f45f1` |
| Signed houseprice S14 PASS record | `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61` |
| T1 release checklist | `5d85158579845847fe048eab7bf2571ecfcef65ffe209c4eade9b1946be40fa6` |
| Unsigned tail-law amendment | `0a56f230e0e90512e24e811fcf80548ebc08e37899f628a5c15382a126322f20` |
| Unsigned E2 a02 authorization | `471f8411e019cdf0da82006c073fde0f2b979cc60a484a37066e2ac8b0a1623e` |

**Decided alone.** Used existing isolated Git metadata inside the assigned worktree after direct fetch was denied at the linked checkout's `FETCH_HEAD`. Verified refs, published ancestry, artifact hashes and the S14 acceptance fields. This is a queue and incident report with the earlier units' test and review verdicts. There was no new code or evidence unit.

[note]: https://github.com/dowlingwong/Agent_paper_B/blob/79d036cac8d5e32688f3f8c54af1a6dd84a9db6a/docs/r1/authorizations/c3_t1_labels_20261128.md#L39-L41
[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/652b6755817b5a959d49ba9d95f103daf1d59f59/STATE.md
[s14]: https://github.com/dowlingwong/Agent_paper_B/blob/79d036cac8d5e32688f3f8c54af1a6dd84a9db6a/docs/r1/reports/g5_cpuset_20261128/G5_TASL2_CPUSET_CHECK_mlgym_houseprice_20261128.json
[switch]: https://github.com/dowlingwong/Agent_paper_B/blob/652b6755817b5a959d49ba9d95f103daf1d59f59/tasks/compute/20261202-01-g5-switch-order.md
