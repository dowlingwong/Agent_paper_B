# T1 train/dev release readiness — 4 December 2026

Updated by `local/20261204-01` at published base `055d2601e0945ed3bc337d32212c4d6821045825`,
coordinator queue `9ba7dd8546ec5637ffbbb32803c85be900113648` and Compute report tip
`758518b8e925b2cf57519b3c369d38a3dbe62131`. This is a label-free snapshot and an
unsigned decision-cell template. The [release procedure](T1_TRAINDEV_RELEASE_BINDINGS_DRAFT_20261130.md)
pins the five signed note/spec pairs. The main launch uses signed split v1. The addenda
and release use signed split v2.

In C15, verify that v2 preserves the assignments for the eight original main nodes. The
split records all signed assignments. Seven sealed main nodes and Titanic supply the eight-node
primary table. The recorded STOPs exclude node 8, MetaMaze, ETTh1 and Forest Cover.
The 1GC record reports both node STOPs.

Compute verified the seven main node receipts and 29 attempt checksums in the
[receipt ledger][main-seals]. Node 8 and the main run have separately reported
STOP and seal digests. The addendum records below distinguish node receipts from
the four independently reviewed run-final receipts. All listed digests are SHA-256.

| Item | Current record (commit or SHA-256) | Missing | Owner | Release condition |
| --- | --- | --- | --- | --- |
| `mlab_cifar10` | Sealed; node receipt `2c8b23116e0a409879b14be49be8597bcae925f14b3ede916b322c340b5fbfe8`; 4 verified attempts. [Ledger][main-seals] | Carry the verified metadata into the exact package | Local / reviewer | Bind node seal and attempt ledger. |
| `mlab_imdb` | Sealed; node receipt `ad1026a7f78a101182c8c109a8e262bed8ba10f53df8273caec949ba06ad53fb`; 4 verified attempts. [Ledger][main-seals] | Carry the verified metadata into the exact package | Local / reviewer | Bind node seal and attempt ledger. |
| `mlab_ogbn_arxiv` | Sealed; node receipt `61736d68ca55fee135e182fce18545278833bae9f8663b619d586fca63fee84e`; 4 verified attempts. [Ledger][main-seals] | Carry the verified metadata into the exact package | Local / reviewer | Bind node seal and attempt ledger. |
| `mlgym_breakout_minatar` | Sealed; node receipt `4f6ce191c283aef1bcf1c645695688294790474529ee03fc48c7f3653e2c8d96`; 5 verified attempts. [Ledger][main-seals] | Carry the verified metadata into the exact package | Local / reviewer | Bind node seal and attempt ledger. |
| `mlgym_cifar10` | Sealed; node receipt `dc39a28bdfec45ec53712098439c5f11303f06def731f0bda98effb23a8a0503`; 4 verified attempts. [Ledger][main-seals] | Carry the verified metadata into the exact package | Local / reviewer | Bind node seal and attempt ledger. |
| `mlgym_fmnist` | Sealed; node receipt `b9be63cc99f5a6f07438c77194c9303b9bc913576181f7fb5c7121ce8e92af8b`; 4 verified attempts. [Ledger][main-seals] | Carry the verified metadata into the exact package | Local / reviewer | Bind node seal and attempt ledger. |
| `mlgym_houseprice` | Sealed; node receipt `65ad36969553e4532a34911c38ba4ca6a75e195649713dc4f71507b418264b59`; 4 verified attempts. [Ledger][main-seals] | Carry the verified metadata into the exact package; include S13 disclosure | Local / reviewer | Bind node seal and attempt ledger. |
| Main 8 · `autoresearch_fixedtokens` | **STOP on record**. STOP 3 (9/80 < 0.25), STOP 9 (6 audited groups, projecting 18 outside [100, 200]); sealed `wave_checks_wave1.json` `7cbaa1d58a2ff7f4e26937ca80591a59f943115739e0079420d7b625f2e9de0a`, node receipt `f76ca62730254325dd5d580b28ee9df83f007bc5df410407a1649893d4e2625e`. [STOP record][stop] | Carry STOP and prior exposure disclosure into the release package | Compute / Local / Writer | R1-G5-NODE8-EXCLUDED: zero node-8 labels, assemble no node-8 rows, no wave 2 or rerun. |
| Addendum 1 · `mlgym_titanic` (primary) | Sealed at 02:48:11Z. Node receipt `ba43c0084aba6ec2528f08f173f99cc66b233c21d14d3f15682cf699186c2080`; seven verified attempts with K = 10. [Ledger][titanic] | Bind the reviewed node and run seals and seven attempts | Compute / Local / reviewer | Include Titanic in the primary MLGym table. |
| Addendum 2 · `mlgym_metamaze` (primary route at launch) | **Timing STOP on record** in `campaigns-wave1/attempt-1` under R1-G1B-TIMEOUT. Attempt receipt `57eebb7185f1179d6b038401453545a3659be53da781e8a5d1c3fce9b9e0ebe2`; node receipt `97c26b1eb3310720a31eef4e13fb72d91733ecfa66c49420053a9bfb94fde7a6`. [STOP record][metamaze] | Carry the STOP into the release package, amendment and manuscript | Compute / Local / Writer | R1-G5-METAMAZE-EXCLUDED: no audits, labels, rerun, wave 2 or re-basing. |
| Addendum 3 · `gc7rc_etth1` (descriptive 1GC route at launch) | **G5-DIV A node STOP on record**. Sealed wave-2 checks `4ffaae55d99c07e9b1d74f9d086a1c137d0758a35d290bd009b58ca82f1bb6fd` record E5 divergence above 0.2 (39/132). Node receipt `7bbc159e974a7177908b94b9f4f99247c9543777bea42389e71b8c5fbfacac1c`; four verified attempts. Its helper status reads `wave 2 checked`. [STOP and ledger][etth1] | Carry the signed-rule STOP into the release package, amendment and manuscript | Compute / Local / Writer | Exclude ETTh1 from assembly and release. Its artifacts stay sealed; no rerun. |
| Addendum 4 · `gc7rc_forestcover` (descriptive 1GC route at launch) | **Timing STOP on record** in `campaigns-wave1/attempt-1` under R1-G1B-TIMEOUT. Attempt receipt `0a37a110797eee2831175e96875f9d5f86e9f6ea18dc32e00f5800847d00edbe`; node receipt `2d38e782f7a86447eabb554fc3812746dc3df102cc2ed103d7d12472e1ff118c`. [STOP record][forest] | Carry the STOP into the release package, amendment and manuscript | Local / Writer | R1-G5-FORESTCOVER-EXCLUDED: no audits, labels, rerun, wave 2, re-basing or descriptive value. |
| Run seals, K lock and proposer/remote final | Main run sealed at 06:53:32Z, receipt `198330e5fab74d9c55331bec7c515de2fff02239c9dede71199d8947ed4715a4`. [Main seal][stop] · [Four verified addenda][run-final] | Bind the run-final ledger below | Local / reviewer | K = 10 recorded. Addenda 1 and 3 have a K lock. Addenda 2 and 4 stopped before audits and record K in the attempt; all six server spans have stop records and no remote claims are open. See [server spans and remote claims][run-final-spans]. |
| S13 admission and disclosure | R1-G5-S13-DISPOSITION option A; reviewed [audit](../reports/g5_s13_locks_20261201/RECORD.md) SHA-256 `4055562323ad23975e8eb5fbbc891ea5bc207cfd8aeb927430baa9c6281ba4a3` | Include deviation in the seal and release records and carry subsequent per-job lease records | Compute / Local / Writer | Admit the 28 named attempts, including houseprice campaigns-wave2, with disclosed CPU lease omission. Record operator CPU-lease holder PIDs on subsequent main TASL-2 jobs and job-holder PIDs for addenda. Carry the disclosure into the paper. |
| Node-8 exposure disclosure | R1-G5-NODE8-EXCLUDED (3)–(4) | Include the disclosure in the seal record, release record and paper deviations table | Compute / Local / Writer | Record premature exposure of one node-8 audit value (label seed 7001), subsequent redaction and metadata-only monitoring. The exposed value enters no label table. |
| P11 C15 · existing pre-run coverage | Signed main note P11 and [accepted two-host matrix](../reports/g5_p11_engineering_20261128_rerun/G5_P11_ENGINEERING_RERUN_20261128.md) `37cc4014edce94650205cce3ab2bace72f34d06ae72ff9839202d47029d591cc`; review `a6f8e66706e3ba0b9d232166b80fddc7c401c329bcb1eef461654da9ac02f30f`. Engineering release negative control refused before evidence. | Pre-use assembly and release coverage below | Compute / tier-E reviewer | Carry pre-run coverage scoped to seal paths, span, noise pre-check and reviewed D6 copies. |
| P11 C15 · assembly before first use | Both lanes PASS under R1-G5-P11-C15-REHEARSAL. Main Gaussian and Student-t, Titanic Gaussian and the final eight-node roster; label-free lane excludes all four STOPped nodes. [Execution][c15] | Accepted final-tip review. Coordinator publication remains pending. | Coordinator | Publish the coverage record and review before any label assembly. |
| P11 C15 · release before author row | Synthetic train/dev writes only the receipt and train/dev block. Test assembly and test release refuse before payload open. [Execution][c15] | Accepted final-tip coverage review. Exact-package review and authority for the [production reader boundary](T1_TRAINDEV_RELEASE_BINDINGS_DRAFT_20261130.md#sealed-reader-boundary-for-the-signing-batch) | Coordinator / tier-E reviewer | Bind accepted coverage, and settle authority for the scoped in-reader evaluation validation before production. |
| REL-T1-G1B copies | Seven-node and expansion copies pinned in the [procedure](T1_TRAINDEV_RELEASE_BINDINGS_DRAFT_20261130.md#published-inputs) | Include verified mappings and source links in exact package | Local / reviewer | Bind the published `summary.json` digest per admitted node, verify linked D6 copies, and record D21 as a verdict. The four excluded nodes have no summary binding in the release row. |
| Tail-law amendment | [Current unsigned draft](G5_TAILS_PREREG_AMENDMENT_DRAFT_20261130.md) for this roster. R1-G5-TAILS and R1-G5-TAILS-EXPANSION supply all included node laws. | Exact publication digest prepared in the [signing batch](T1_TRAINDEV_RELEASE_BINDINGS_DRAFT_20261130.md#unsigned-signing-batch), plus `R1-G5-TAILS-PREREG-AMEND` | Local / tier-E reviewer / author / coordinator | Carry the exact digest bindings in the amendment draft's resolver key block. All eight current consumer files match implementation `8af98215ef10558d3aef944ba84ffe71ff260fa3`. Bind the original preregistration and original builder, and verify gate v3.1. The proposed signature fields and publication digest are fixed for review and author approval. |
| Split, original preregistration and release implementation | P3 v2 `4dd46796e50ec188b5f89ebc8f4c04e6ab60a5056f124538936dd1bb5d6ae53a`; PRE-SPLIT amendment `970d3e45b5177f0d9f6668e9495905e1878a4ffa8eab3d73c4df6b9292a3bea7`; original preregistration `aa1a961ba8eb4ab5c45579ea194260597ea3c2a804c731c92ed4ee778d7d7cc5`; release executable `5b5f6d4f397765bfc997c3ef39ef2b56c698f5e5130acf7d413968cc0672b993` at `8af98215`. | Resolver checks on the final publication snapshot | Local / coordinator / Compute | Verify exact bytes, code ancestry, D8 guard and the split-v2 roster again at publication and preflight. |
| Train/dev author row | Candidate below, for PLAN §10 `R1-T1-LABELS-UNSEAL` | Exact-package review, publication of accepted C15 coverage, and author approval | Local / tier-E reviewer / author / coordinator | Reproduce the exact decision cell from the signing batch against the published checkout and obtain the author's approval before publication. |
| Train/dev execution and receipt | [Post-publication procedure](T1_TRAINDEV_RELEASE_BINDINGS_DRAFT_20261130.md#tasl-2-command-sequence-after-publication) | Assembly, build, completion and release receipt digests | Compute / Local / tier-E reviewer / coordinator | After publication and preflight, publish the sanitized metadata record and supply the exact receipt only to authorized consumers under its bound hash. Bind original preregistration, final tails amendment, gate and builder, split, G.1b copies, input, completion, build and integrity checks, and train/dev output. Require zero released evaluation rows. The receipt is the A3/P.4 phase-2 handoff. |

Student-t with ν = 5 applies to `mlab_ogbn_arxiv` and
`mlgym_breakout_minatar`. The six other primary nodes use Gaussian. The authorized matched scale is
`s * sqrt((nu - 2) / nu)`. The amendment's frozen key block pins code and
preregistration. Seal, coverage, assembly and release digests belong in
the release evidence package at their respective steps.

## Addendum run-final bindings

| Addendum | Run receipt SHA-256 |
| --- | --- |
| 1 · Titanic | `0608e89646fb8a65d67d4b58e61d86b33c9801c883105833eb972e60f09bd1e0` |
| 2 · MetaMaze | `795494f3f009e709ad14be0a28756a5ed6b10d7c28024315a27a850073e849c5` |
| 3 · ETTh1 | `9c3518218866ed05475f28427d92901f9b940a8194bd8bec08e028c26354a79b` |
| 4 · Forest Cover | `bf828e0c73b8bd4a6507119274fc05453f8a16ae2e9accfe8e7b8de707febabe` |

The [run-final ledger][run-final] binds the run receipts to the node receipts,
attempts, K and proposer/remote checks, including the pre-audit timing STOPs.

## Accepted C15 rehearsal coverage

The [Compute handoff][c15] binds execution at
`09574f9e3205d7a8982626407ca78c50e6b51817` and the independent final-tip review at
`c2ac2d4c75e8a40a021039e6d88cdc523a0220fb`. The review accepted both lanes
with minors applied. The coordinator publishes the record and review before use.

| Binding | SHA-256 |
| --- | --- |
| Reviewed SPEC | `b18c552b9b239ecacc7614440e01fc4f63848d247b40699ef93ba05d593f81fe` |
| Final execution record | `c48f84343ba5d34117d52aba0ca57eecbace30e04bc915e84ef0ce39ff6dc4a4` |
| Final artifact manifest | `0e8e67b6b45735ba2d00208965d2ed22473de8ba74047e074d2cfe63705b2ed2` |
| Reviewed candidate-code manifest | `8f36c16d19cc6ab59f1b31c5e2c3911577dc5adddae6baec706c8a20341849f6` |
| Final result manifest | `f48fc6354bce8fea86fed35760e42a9cdff907b74cc39df67d3c4b0c6fa9957d` |
| Synthetic trace | `ba31d514f1a79c4f4a8d9d4fed1b770700e020bf9eff909833b9e99740b96d51` |
| Label-free roster trace | `f4c982979195412c6ede95dd958d95bfb2cf6a805ea49ecf547460052abd67cb` |
| Final-tip coverage review | `a01d5cf4df1a921e0ac297c077f31df219c6ce0b1d5cb0cdd8043803d5f8d4e7` |

## Unsigned train/dev decision cell

This cell uses the proposed publication digest of the amendment. Verify it
against the [signing batch](T1_TRAINDEV_RELEASE_BINDINGS_DRAFT_20261130.md#unsigned-signing-batch)
and publish it after author approval. Titanic enters the primary MLGym suite
under split v2.

<!-- DECISION -->
```text
Release under PRE-STAGE A of the frozen sweep-2 analysis preregistration (`docs/r1/authorizations/C3_SWEEP2_ANALYSIS_PREREG_20261121.md`, sha256 `aa1a961ba8eb4ab5c45579ea194260597ea3c2a804c731c92ed4ee778d7d7cc5`) and the G.5 tail-law amendment (`docs/r1/authorizations/C3_SWEEP2_G5_TAILS_AMENDMENT_20261127.md`, sha256 `edcd696a2f170f8859b62b89e492a527bda2520824bd4e071587056dfb57fd1d`): the train and dev label blocks of the G.5 T1 tables, with the T1 nodes' G.1b noise summaries `mlab_cifar10`: `docs/r1/reports/g5_rel_t1_g1b_20261126/seven/summary.json` (sha256 `945abc0a7ced28a7ffa27905c3282b7ad4b25ed6f9c49de01ca7c595491e7a67`); `mlab_imdb`: `docs/r1/reports/g5_rel_t1_g1b_20261126/seven/summary.json` (sha256 `945abc0a7ced28a7ffa27905c3282b7ad4b25ed6f9c49de01ca7c595491e7a67`); `mlab_ogbn_arxiv`: `docs/r1/reports/g5_rel_t1_g1b_20261126/seven/summary.json` (sha256 `945abc0a7ced28a7ffa27905c3282b7ad4b25ed6f9c49de01ca7c595491e7a67`); `mlgym_breakout_minatar`: `docs/r1/reports/g5_rel_t1_g1b_20261126/seven/summary.json` (sha256 `945abc0a7ced28a7ffa27905c3282b7ad4b25ed6f9c49de01ca7c595491e7a67`); `mlgym_cifar10`: `docs/r1/reports/g5_rel_t1_g1b_20261126/seven/summary.json` (sha256 `945abc0a7ced28a7ffa27905c3282b7ad4b25ed6f9c49de01ca7c595491e7a67`); `mlgym_fmnist`: `docs/r1/reports/g5_rel_t1_g1b_20261126/seven/summary.json` (sha256 `945abc0a7ced28a7ffa27905c3282b7ad4b25ed6f9c49de01ca7c595491e7a67`); `mlgym_houseprice`: `docs/r1/reports/g5_rel_t1_g1b_20261126/seven/summary.json` (sha256 `945abc0a7ced28a7ffa27905c3282b7ad4b25ed6f9c49de01ca7c595491e7a67`); `mlgym_titanic`: `docs/r1/reports/g5_rel_t1_g1b_20261128/x/summary.json` (sha256 `67355b668aad1d930814b51e91ccd76620bdad349516d7d630a467d884feaa10`), partitioned by the P3 split file (sha256 `4dd46796e50ec188b5f89ebc8f4c04e6ab60a5056f124538936dd1bb5d6ae53a`) with the release step `r1/c3/release.py` @ `8af98215ef10558d3aef944ba84ffe71ff260fa3`. No test label and no evaluation value is released by this row.
```

[main-seals]: ../reports/g5_t1_release_inputs_20261202/RECORD.md
[stop]: https://github.com/dowlingwong/Agent_paper_B/blob/8cc69eab1ef908b4d62f2a2dc1ccd9de0cf3e3fc/reports/20261202-09-round.md#node-8--job-ids-hashes-and-sealed-records
[titanic]: ../reports/g5_t1_release_inputs_addendum_1_20261203/RECORD.md
[metamaze]: https://github.com/dowlingwong/Agent_paper_B/blob/25bb569d3146848467de6f59f851700889039199/reports/20261203-06-round.md#finished-deliverable--metamaze-addendum-2-stop-and-node-seal
[etth1]: ../reports/g5_t1_release_inputs_addendum_3_20261203/RECORD.md
[forest]: ../reports/g5_t1_release_inputs_addendum_4_20261203/RECORD.md
[run-final]: ../reports/g5_addenda_run_final_20261203/RECORD.md
[run-final-spans]: ../reports/g5_addenda_run_final_20261203/RECORD.md#server-spans-and-remote-claims
[c15]: https://github.com/dowlingwong/Agent_paper_B/blob/4977441c40d666af525874c8931f1609bbf6770e/reports/20261204-38-c15-coverage-accepted.md
