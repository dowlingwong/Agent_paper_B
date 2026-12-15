# D.3c production pre-declaration · R8 · 15 December 2026

**Unsigned Tier E draft for review.** This document grants no access, launch,
retry or analysis. The coordinator signs only after independent acceptance.
A separate reviewed production launch note is required. **Not ready for
signature.** The author settled the four design questions in
[PLAN §10, 15 Dec (d), R1-D3C-PRODUCTION-AUTHOR-RULINGS](https://github.com/dowlingwong/Agent_paper_B/blob/25c9355c9397dbaee27ee41f5073632fd9524faf/docs/r1/PLAN.md#L2306-L2310).
The [joint Tier E review](https://github.com/dowlingwong/Agent_paper_B/blob/a83dece8e6433fe5871ba71c4c55f318dfb704d2/reports/20261215-d3c-production-r3-review.md#L631-L661)
accepted the R7 code with changes. R8 binds Local’s revised driver.
The Linux comparison remains open. Obtain joint
acceptance of the declaration and code before signature. The live
two-host rehearsal follows signature under separate engineering authority (§9).

**For the author before signature.** We project **111.54 GPU-hours**
for 144 campaigns including terminal audits with both GPUs reserved.
Report usage at **150 GPU-hours** and continue unless a separate STOP
applies. The stress case reaches 167.60 GPU-hours (§8.1).

**Question.** On three code-editing tasks, how much does the final program
improve over the starting program under each of four fixed policies? Each
policy can use up to 20 worker runs and 80 proposer calls at each start.
Ten fresh paired audits measure the improvement after search. The comparisons
describe the complete policies on these tasks. They cannot isolate the value
of reading an edit. Terminal gain remains unmeasured.

**Engineering evidence.** The two Fashion-MNIST smoke starts completed all
eight campaigns and 160 worker runs in 263 calls. None of the 47 A5 forecasts
fell back or overlapped training. This supports running the sidecar beside
the worker, subject to the live memory checks in §8. The smoke had no terminal
audits and contributes zero starts to the comparison. The §4.5 desk assessment
in the engineering summary recommends retaining the four arms. A fifth margin
arm would require a separate proposal and author decision.

**Revision history.** R8 follows the [Writer card](https://github.com/dowlingwong/Agent_paper_B/blob/a83dece8e6433fe5871ba71c4c55f318dfb704d2/tasks/writer/20261215-01-d3c-production-predeclaration.md).
It keeps the question, policies, roster, analysis and costs of
[R7](D3C_PREDECLARATION_DRAFT_20261215_R7.md) at
`3358d641d16a3ed7b82ddbe940b87822d8b2c4e9`
(SHA-256 `1f2d1dd483bae4fbd315b4a0b9c76b48a679f297f52778aad7b41c78363b030e`).
It updates the code and review hashes, defines which losses qualify
for operator review and separates the Linux comparison from the live
rehearsal. R7 adds Local’s test report to the
[R7 dispatch revision](https://github.com/dowlingwong/Agent_paper_B/blob/ae0f612438e08567866a97113596f353bf5e2df9/docs/r1/authorizations/D3C_PREDECLARATION_DRAFT_20261215_R7.md)
(SHA-256 `19b1bf107919062e05367d5865af0a74145542324962ac7ccde11ce0cbc0dcbd`).
The dispatch revision builds on [R7](https://github.com/dowlingwong/Agent_paper_B/blob/74a1db981a84546ea2e4238574bb193a8b32b7fa/docs/r1/authorizations/D3C_PREDECLARATION_DRAFT_20261215_R7.md)
(SHA-256 `179e49706274a72b2e325a76ac5aa0ac0497cb654ea0d7e90c70a597b4366bb3`)
and applies the [dispatch instruction](https://github.com/dowlingwong/Agent_paper_B/blob/9d6cdce7eb6517c18a0bf9ea27768b8799112bb6/tasks/local/20261215-02-d3c-production-driver.md#L60-L64).
It updates the production code and import hashes, the status of the
freeze tests and the procedure for checking an interrupted attempt.
R7 follows the [coordinator’s instructions](https://github.com/dowlingwong/Agent_paper_B/blob/ce76733115d17ea9deb5db0026f47377a1619a13/tasks/local/20261215-02-d3c-production-driver.md)
and [Writer card](https://github.com/dowlingwong/Agent_paper_B/blob/ce76733115d17ea9deb5db0026f47377a1619a13/tasks/writer/20261215-01-d3c-production-predeclaration.md).
It updates the code references and the checks for interrupted jobs,
proposer identity and release. [R6](D3C_PREDECLARATION_DRAFT_20261215_R6.md)
at `90bee5d4a6dd649f5e12a23839fc02a5fe299475`
(SHA-256 `b197063583942c624cc04a01f8abf08e18343e9694a1a20b55520f9759541f5c`)
supplies the unchanged research question, policies, roster, analysis,
cost estimates and §8.4 recovery rules.

R6 revises [R5](D3C_PREDECLARATION_DRAFT_20261215_R5.md)
at `71c6a53a78fc867d7b0aa38aa16e818d21f087aa`
(SHA-256 `039f167d4964976911d2824ac3e33e52096612f1b4d5e71c2f12ad7e0f89aaa2`).
It follows the [coordinator’s recovery ruling](https://github.com/dowlingwong/Agent_paper_B/blob/e30ed6fd93327ab2fb583744efa614c83405ebb0/tasks/local/20261215-02-d3c-production-driver.md)
and [Writer card](https://github.com/dowlingwong/Agent_paper_B/blob/e30ed6fd93327ab2fb583744efa614c83405ebb0/tasks/writer/20261215-01-d3c-production-predeclaration.md).
Sections 6 and 8 define the recovery unit, extend monitoring through the
audits and specify how to report gain when shared campaigns are excluded.

The earlier revisions address the [independent Tier E review](https://github.com/dowlingwong/Agent_paper_B/blob/b6cbaf14abbad8c94e94388849b16507f1d9d589/reports/20261215-d3c-production-r3-review.md)
of [R3](D3C_PREDECLARATION_DRAFT_20261215_R3.md) at `b21f81cd967067bc2a9d211e31aeb1cb844a9dbb`
(SHA-256 `201f2f071a88add4b5085e13a14e4ef04aafb6f4cfec3120de634c0bbdae14ae`).
[Local’s R2](https://github.com/dowlingwong/Agent_paper_B/blob/8a1bf8ced1098e8bcc480a815be67ee62c6c712b/docs/r1/authorizations/D3C_PREDECLARATION_DRAFT_20261212_R2.md)
(SHA-256 `b9c727544f9f74425b1e929120073b18d3af673acc775939096204f443a78f0e`)
is on `local-20261212-d3c-b3-rebind`, outside the published baseline.
R3 applied M10 of the combined review and [Compute’s binding table](https://github.com/dowlingwong/Agent_paper_B/blob/b0fa4853165adc47807f0bad8e759fea5366419f/reports/20261215-10-production-binding-table.md)
(SHA-256 `f798fd461c9ec54533ff0b6627a6cc3a3640768128fc5fb15f8364823a5b8683`).
Under the author’s ruling, §8.4 replaces the table’s whole-stage restart
rule. R5 builds on [R4](D3C_PREDECLARATION_DRAFT_20261215_R4.md) at
`0e8d6002c1425b8cafb6a2035d03b4517d9a92ac`
(SHA-256 `abb648ba372cf3873e8c3678a90728d4d87dcb43387ca74eaad99f7998ffc7bd`).
It uses [Compute’s receipts](https://github.com/dowlingwong/Agent_paper_B/tree/b21743de423858cded4e3fa3640a5845903cf57e/reports/20261215-10-r3-compute-items/evidence)
and the [production driver assignment](https://github.com/dowlingwong/Agent_paper_B/blob/4444fde2ee3f26bd720292602661c2580bbb20de/tasks/local/20261215-02-d3c-production-driver.md).
The header’s `base` is the published smoke baseline. The later
`author_rulings_commit` governs the decisions in this revision.
No smoke approval extends to production.

**Authority.** R1-D3-ORDER, R1-D3C-SCOPE-Q1-Q8, R1-D3C-POLICIES, R1-STEP-ORDER,
R1-HOST-FREE, R1-CARD-SHARE, R1-NO-TIMEOUT and R1-PROCESS-TIERS. The D.3c stage
remains descriptive and optional for submission (R1-STEP-ORDER (2)(c)).

```text
approved: false
frozen: false
stage: d3c_t1_descriptive
task: writer/20261215-01
base: 97417f5e7436b289a743199613d123ae86e6408b
nodes: mlab_cifar10, mlgym_fmnist, mlgym_breakout_minatar
arms: A0, A2, A3, A5
instances_per_node: 12
worker_run_budget: 20
proposer_call_cap: 80
memory: history
paired_audit_K: 10
baseline_policy: counted_in_w
verify_seed_policy: per_call
fixed_verify_call_index: null
secondary_outcomes: R1-D3-OUTCOMES2 (b) and (d) only
reporting_threshold_gpu_hours: 150
sidecar_placement: Q6(a) beside_worker
required_worker_mib: 1110
required_sidecar_mib: 9360
headroom_mib: 2048
max_foreign_processes: 0
infrastructure_recovery: affected_unit_only
author_rulings: R1-D3C-PRODUCTION-AUTHOR-RULINGS
author_rulings_commit: 25c9355c9397dbaee27ee41f5073632fd9524faf
production_driver_commit: a9d93b127f4b3844de34dd7d3290cf9572e5abc8
production_driver_tree: fe95d91ae6a09161a4c24fbe9832e8cd0c3a67aa
production_driver_sha256: 323bfd721909799bf07cc0d2d796e0e6359817387697840206f82c7d29ed01c9
runner_sha256: 6ca8b0db2b70256d7dda8c25c0b30e5b333c30313ed8180862ce39622532110d
tree_module_sha256: 85581ef16391516b03242b7be5960f2b1c93af197b7eecd43cae52e29f62551d
wrapper_sha256: 9177031e389538d56baeacee47f760132f8cec37bbe309ce9aa3db6a1a646522
driver_tests_sha256: 6c6c26546ad9831cd710c909140aa5a00e5ac7aa8ed4a07be1180988da62d4a3
wrapper_tests_sha256: 8ab70a1dd229083e08fce36cdbf0b5d5884429dea812f5166b292c1c84e780ec
paper_minimum_map_sha256: 3709ced75b1bf3c7248dedb5017a1a4c652327f3d4c915a3ef928906e65daf19
harness_minimum_map_sha256: 9caca05d7a0b8eff1b3da11250c7654e4c03d92d7d30c5156de32d38d782a704
integration_code_review_commit: 9308c7d00802f7a6d2f4d96a856edbb6c0a2cbea
integration_code_review_sha256: e62afd5c7d06082d6fc93101d054bdca430421a3d629820fd0175d32ef950096
integration_report_commit: 3dfc623b22aa805d9f05c74159b5a8bb4a36a8c8
integration_report_sha256: b14e72991b89142d4ce93de644e7418af43b4aa9c1f32108472937661056a61c
linux_comparison_commit: null
linux_comparison_sha256: null
compute_receipts_commit: b21743de423858cded4e3fa3640a5845903cf57e
compute_manifest_sha256: d5775bfbe30a9a676f06a40d9a3ba18b8617bca1d4541bcaaca19a3469f9943a
proposer_pins_sha256: 4a558b7bf7d7c1cc44da77b91f8af00f2bee1b7e951929df3212a917d91b3b90
production_driver_delta_sha256: 93122e7ee82b2c42e623b41cd1ba6189552f293a6b29d1195560316b59adfb25
audit_inclusive_projection_sha256: f13f1dc84af6ef4a7f3f468eaba4ab9091b3cb7d721e0bb8a0eda134773f3ec0
arms_frozen_record_sha256: 4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178
paper_code_candidate: 4e023faf137e3ca1904e14f2b6714bc34e4a4b20
paper_code_tree: 4661f1794054883892e3ae458dbd5d5f8e077c9a
launch_paper_commit: 97417f5e7436b289a743199613d123ae86e6408b
launch_paper_tree: e5182c1c807bea0e1b3142599ca591a2cc70c4bd
harness_commit: 51c4a1695ad04b2a0bf87f3bc017d9ffffc59b09
harness_tree: 932aabe52a243091b8e284d0622c6fb8e632e849
smoke_driver_sha256: 5fdb57445fe7dd15359174c0fe89b590a1e432aa27b6c9be334a5ace14082df5
smoke_runner_sha256: 01dbac1380350e405aeccb9c6707a2ccd800a24c387888916e2b30ee3fabecd0
sidecar_launcher_sha256: feb9e25097e7434d0c682d267d89ac37992700d6cf85c60cb89009182696622c
health_adapter_sha256: 02e745223e5cc35eb64a10c9d1e103740ceb32637a55a7d8a6a61be4cce51c8d
watchdog_commit: a9d93b127f4b3844de34dd7d3290cf9572e5abc8
watchdog_tree: fe95d91ae6a09161a4c24fbe9832e8cd0c3a67aa
watchdog_sha256: 9f76088f9613c79dc5d02e80ef4b4049f66239b20e3616c08025f30401b38f05
heartbeat_sender_sha256: 2a525c21009d3cbcef767ed7fdab7ee5ade1e1f0f7f5c38ea6ae5815670ac862
watchdog_tests_sha256: 80ce7de15102e56cf00420f64dcbd76fb5bdffd92a03a99843cb142be8978a33
component_watchdog_commit: 8f137627efdddde2d6cda92ee493057310930830
component_watchdog_tree: 5c49550835c5a79c3a4966623e60822f8f0bef47
component_watchdog_suite_sha256: 261b254c07bf37b212dc3d111a95f958ff7c4be8b583c4934cdced0cd5e06865
component_watchdog_review_sha256: d6db98f0a2e98e23c6d15becec61a1a3353f59e0c5fad690ad2c3d0579a151b1
analysis_sha256: da298be13b8a38a8339dfa1c3de67484da7a4031cd2d58cc36e65faa717466ca
seed_namespace_record_sha256: ca8bdb13b8d7d3efb4099bbdf7bfd8a206911f5574e760bebc30291c10e0c4c0
sigma_source_sha256: 945abc0a7ced28a7ffa27905c3282b7ad4b25ed6f9c49de01ca7c595491e7a67
c7_sigma_source_sha256: 817e7ae69d767b3c345598272bc9d03347485a35e7a31c05301f517629c315ca
c7_sigma_node_sha256: aafd42c3690314f008ce06226ca4364e31c4820f934b94a48dc8de1061eea0db
smoke_spec: docs/r1/proposals/D3C_CODE_DIFF_SIDECAR_SMOKE_SPEC_20261130.md
smoke_spec_sha256: 7db7efe3bbdbdd5c3a068d4231d96257e2aa16ee021142df795cacf4c089d4d9
smoke_receipt_sha256: 1cd1566de0a5935ce6cfa9e03de5a0ed0dd5c178238e65c00233a67ce1d5a71e
smoke_summary_sha256: c792f2d11d94999161709cd6805e7a89588fe414597cb2f27c2e0b800c76388f
signed_by: null
```

## 1. Scope fixed by R1-D3C-SCOPE-Q1-Q8

| Item | Fixed value | Implementation consequence |
|---|---|---|
| Q1 | (a) engine-file hook | Harness integration `51c4a169` descends from `0af0a49c` and G5-7 `cbf7a003`; `diff_support.py`, `runner.py` and `noise_floor`'s import closure stay unchanged. |
| Q2 | (b) A0 executes applicable duplicates | `execute_duplicates=True` is the A0 no-controller path. Inert/no-op diffs remain unexecuted; controlled arms keep the rule layer. |
| Q3 | 12 instances per node | 3 nodes × 12 instances × 4 arms = 144 campaigns. |
| Q4 | (a) W = 20 worker runs plus 80 proposer calls | `counted_in_w`: the baseline is one of the 20 worker runs; proposal, retry and verify charges remain inside W. |
| Q5 | (a) `history` memory | Disclosed as different from T0's memory mode; the C4 prompt/features use the same 80-call horizon online and offline. |
| Q6 | (a) beside the TASL-2 worker | Load the sidecar only for A5. Keep it idle throughout training. Verify fit at admission. No automatic move to another card. |
| Q7 | (a) R1-D3-OUTCOMES2 (b) and (d) only | Compute/accounting and mechanism counts; no Y(w) curve. |
| Q8 | 150 GPU-h reporting threshold | Use max(150, reviewed central projection including audits). See §8.1 for the audit allowance. Report before signature and notify the author immediately on reaching the line. Continue under R1-NO-TIMEOUT (3). |

The stage uses validation-only search metrics. It produces no training data,
selects or tunes no arm, and reads no test label or evaluation value.

## 2. Author-selected policies (R1-D3C-POLICIES)

The author selected both recommended policies on 11 Dec 2026. These are fixed;
this draft introduces no new choice.

### 2.1 Baseline policy

`baseline_policy: counted_in_w`

The accepted C2 engine executes and charges one baseline inside each campaign's
W = 20. C5 and C7 support this policy directly. The unused
`separate_shared_setup` alternative remains refused by C5 and would require a
separate reviewed adaptation; it is not part of this stage.

### 2.2 Verify-seed policy

`verify_seed_policy: per_call`

A0 is verify-less. A2, A3 and A5 use a fresh pair at each verify action's
proposer-call index `j`:
`[verify_seed(instance, j, 0), verify_seed(instance, j, 1)]` from §5. The harness
provider and C5 wiring are bound in §3 and §7. The accepted verify-block schema
is unchanged; the enclosing ledger step records the proposer-call index and the
block records the pair. No prior call's seed is reused.

`fixed_verify_call_index: null`

The `fixed_pair` alternative remains implemented for compatibility but is not
selected and has no fixed call index in this stage.

## 3. Code and review history

`paper_code_candidate` identifies the launch-08 implementation.
`launch_paper_commit` identifies the published integration baseline for
**this draft**. The two trees agree on the baseline pins in §§3.3 and 4.
The smoke driver binds the engineering checks only. It fixes the smoke roster
and cannot dispatch 144 production campaigns. Neither tree includes the
production watchdog. Local based the driver on `3ab5a3be680971647a19a05becb8754b35161139`,
which changes only a G.5 test relative to the baseline. Section 3.4
binds the production implementation separately. Before signing, review
that exact tree with this draft and recheck all pins. A later
commit requires an explicit reviewed rebind. No commit here is a launch order.

### 3.1 Harness C1–C3 and integration

| Unit | Candidate commit | Independent review tip | Verdict |
|---|---|---|---|
| C1 controller hook | `c9d26a8decd7c7f7e1dfc5502fe20bac338ee48e` | `b3eba6d873e3158f593a4cfe8ceab0c54f4755be` | ACCEPTED |
| C2 worker-run/call caps | `6228840445490527768513207b5a4af0ddd88866` | `821000c27493f1b96cd3305a9e6e386eb8ad40e1` | ACCEPTED |
| C3 diff rule layer/A0 switch | `3e25782732103c85ebf5114ec830732582b56a7f` | `69c90990b2c59b7c25198f3a12bcfd8a248c66d3` | ACCEPTED |
| C1–C3 integration | `0af0a49c4bee598231ab6f2193d3e25a93838a9b` | covered by fixture review `2fc387b06687635e0628de583919391b2e664462` | ACCEPTED |
| Per-call verify-seed provider | `100dd560a3819853aebe2d366eca581e0bd3014a` | `377c27b11b2d41d0ccef4b37d49a06100da79b96` | ACCEPTED |

The production harness includes the per-call provider. R1-D3C-ROUTE1-SUPERSESSION
changed the two engine files below. Only a top-level external `data` link
with the bound manifest and verified file sizes and hashes may escape the
tree. Keep snapshots code-only. Reject all other escaping or nested links.
Breakout uses the simulator without a data directory. Route 1’s matched
harness suite introduced zero new failure or error IDs.

| File at harness `51c4a169` | SHA-256 |
|---|---|
| `src/autoresearch/trackg/campaign_v2_diff.py` | `2abe6e06905c74a81372ceab8fddfcb60df5e6e7b8e867af90dfa0a433e57b74` |
| `src/autoresearch/trackg/controller_v2_diff.py` | `3be5418ab4edc8d5ea0757ed06ca315b8f9925f0126aa669bfac1815cb747f6d` |
| `tests/trackg/test_trackg_d3c_c123_integration.py` | `35549596fd32daddac08d3aad9eac03d6dff6240063b466c68bf68a30ee5c3b8` |
| `tests/trackg/test_trackg_d3c_verify_seed_provider.py` | `afd41ee146a0e52fda91613ae2d86b745939ed6b8675e95872553a679c847251` |

### 3.2 Paper-side units

| Unit | Candidate commit | Independent review tip | Verdict |
|---|---|---|---|
| C4 online T1 features | `6210b29a261a793b731bc7a079ffd044fedaec33` | `bb349135fba1ce84caebfc92d97013ad3203e680` | ACCEPTED |
| Fixed smoke fixture | `b8081b6a4477dc9cb045430a935b90f085ec245f` | `2fc387b06687635e0628de583919391b2e664462` | ACCEPTED |
| A5 sidecar deployment binding | `d514a6259e3aadc717361bf84b414b29f32decb2` | `40d8b61238f9ff16825d8b0015b284cdb0ce8bab` | ACCEPTED |
| C9 seed namespaces | `7cfb99b4c87f3ccf76748a16a3595e7870e7c883` | `e0d52f10865fa57c177522dd4d3ba79dd3b30a9b` | ACCEPTED |
| C7 outcome/accounting/analysis | `21405d93905037a0f9c739d1327efb56b0d3b44d` | `2caad0326f4e0fdb122932e68fc4368993feb83c` | ACCEPTED (ENGINEERING_ONLY) |
| C5/C6/C8 integrated candidate | `717f54500c4a30dc8d184e4d3de195fef35406fa` | `a79fabfdd6afd2bfc2dd509fe6b2282bf7d8e4bc` | C5/C6 ACCEPTED WITH MINORS; C8 ACCEPTED |
| Per-call C5 wiring | `53f38821fbb979b679e72de750d8e7b655ad605b` | `377c27b11b2d41d0ccef4b37d49a06100da79b96` | ACCEPTED |

Each Paper B review tip is a descendant of its exact candidate. The C5/C6/C8
review is `docs/r1/reviews/D3C_C5_C6_C8_INDEPENDENT_REVIEW_20261211.md` on the
review branch; its non-blocking residuals remain part of the launch-readiness
check. The per-call publication gate is recorded by
`docs/r1/reviews/D3C_PER_CALL_VERIFY_SEED_INDEPENDENT_REVIEW_20261212.md`: the
Paper B base and tip had the same 89 FAILED/ERROR IDs, and the harness base and
tip had the same 45 FAILED/ERROR IDs, with zero new IDs in both matched lanes.
The coordinator published that stack at `8d7b1a3e`. This refresh does not claim a
new full-suite run.

### 3.3 Baseline module hashes at `4e023faf` and `97417f5e`

| File | SHA-256 |
|---|---|
| `r1/c3/d3c_features.py` | `4a296bf35c1985021e1c9ca9a5043c75ad54cfc918b6be6cf5c2811862be729e` |
| `r1/c3/d3c_namespaces.py` | `72dbf25d3fbcd7e6225c6149a8209dec70b176977dd2b8a141e0fc5dae6dc165` |
| `r1/c3/d3c_outcome.py` | `da298be13b8a38a8339dfa1c3de67484da7a4031cd2d58cc36e65faa717466ca` |
| `r1/c3/d3c_sidecar.py` | `d1007edcf9839784985be1749f8b7dc6dbd17e786093b61e5cd837c38d30e851` |
| `r1/c3/d3c_runner.py` | `01dbac1380350e405aeccb9c6707a2ccd800a24c387888916e2b30ee3fabecd0` |
| `r1/c3/d3c_audit.py` | `dc7493f26c53187a95248d14e0afed90bf1f7004bfd86f18481498c5c479825e` |
| `r1/c3/d3c_placement.py` | `2e5d82fe5281e2862882ae793b3307ce3d83f964b3e8939739b1015acedf6743` |
| `r1/c3/d3c_tree.py` | `863bb247e31d65aeaa74d5ae56de9c18e71a237b19bf14aa5a87043bc3e591cd` |
| `sweep2/t1_tasl/g5_features.py` | `b857da4026b7f354b56114f898fd356d4d4cd3960b1f9187e214e4c4f5f8d047` |
| `r1/c3/prior_model.py` | `4418c08343f573262c052876af62c23a4fdb6d1638e93ae33fd0435d07c01fc9` |
| `r1/c3/d3_sidecar.py` | `dd35e2e687927d36253635bdfb17f0fc028c96ab7caacb78d48d2eb256ce813e` |
| `r1/c3/serve.py` | `70062c60e2d987d7b2368e12965d48ff9f08819e64e20840150d1ce30ba73a5e` |
| `r1/c3/d3/learned.py` | `edc3a2aada2e9d7c1d8ff5692da83349743c7be8733033b915003e34f4bc3f71` |

The runner and fixture manifest changed since R2. The manifest now covers
`e1_record.json` too. The following pins complete the paper table together
with §§3.3–4. The launch-08 driver follows R1-D3C-ROUTE1-SUPERSESSION,
R1-D3C-MONITOR-RETRY and R1-D3C-FOREIGN-SHARE.

| Additional file | SHA-256 |
|---|---|
| `r1/c3/d3c_smoke.py` | `5fdb57445fe7dd15359174c0fe89b590a1e432aa27b6c9be334a5ace14082df5` |
| `r1/c3/d3c_control.py` | `9fe873d44b29f75ee8bd0f5c97d6a002051d6f7c606523d8e72f744d2ee827f3` |
| `r1/scripts/configs/trackp_ada_v1.json` | `bb0c7251a5d47e04e82e33c738160be317bfbf59984b82a0d611b0798c4fa908` |
| `r1/tests/fixtures/d3c_fixed_smoke/README.md` | `31bda5e9a7c135085eda1837c11aa7a024131dfc179a60e311621d2f6a3755ef` |
| `r1/tests/fixtures/d3c_fixed_smoke/a0_proposals.json` | `9da47750cc724b90f5d91fb639ddd5176914eb28a72652328506487a62a17ac0` |
| `r1/tests/fixtures/d3c_fixed_smoke/controlled_proposals.json` | `bd51f1718aeacde99f398796205f47cb3cf03beb8361c0452d9670a381112e05` |
| `r1/tests/fixtures/d3c_fixed_smoke/e1_record.json` | `f9948ba0979266154cb7ef7121ef2fdf8b07af87c55f2da2c24775549a8b859a` |
| `r1/tests/fixtures/d3c_fixed_smoke/node_spec.json` | `2c177489dfea61b2550f85f929ae19cccc4e11a6976d3e2c0bfc98a55f505be2` |
| `sweep2/t1_tasl/g1b_tasl_spec.json` | `7ff3c95b963a2f1690461ca58dc98bec7ad79e31ccbbe159c57004716a8cc5f7` |

### 3.4 Integrated production code for review

The [review candidate](https://github.com/dowlingwong/Agent_paper_B/commit/a9d93b127f4b3844de34dd7d3290cf9572e5abc8) is
`a9d93b127f4b3844de34dd7d3290cf9572e5abc8` with tree
`fe95d91ae6a09161a4c24fbe9832e8cd0c3a67aa`. This commit contains the driver,
runner, wrapper, heartbeat sender and watchdog. The driver uses
`d3c_t1_descriptive_runtime/v1`. The production runner and tree module
below replace their §3.3 counterparts for production only. The tree
module rejects a symbolic link or a nonregular file at the seal path.

| File at `a9d93b127` | SHA-256 |
|---|---|
| `r1/c3/d3c_tree.py` | `85581ef16391516b03242b7be5960f2b1c93af197b7eecd43cae52e29f62551d` |
| `r1/c3/d3c_production.py` | `323bfd721909799bf07cc0d2d796e0e6359817387697840206f82c7d29ed01c9` |
| `r1/c3/d3c_runner.py` | `6ca8b0db2b70256d7dda8c25c0b30e5b333c30313ed8180862ce39622532110d` |
| `tools/d3c_production_wrapper.py` | `9177031e389538d56baeacee47f760132f8cec37bbe309ce9aa3db6a1a646522` |
| `tools/d3c_proposer_heartbeat.py` | `2a525c21009d3cbcef767ed7fdab7ee5ade1e1f0f7f5c38ea6ae5815670ac862` |
| `tools/d3c_proposer_release_watchdog.py` | `9f76088f9613c79dc5d02e80ef4b4049f66239b20e3616c08025f30401b38f05` |
| `r1/tests/test_d3c_production.py` | `6c6c26546ad9831cd710c909140aa5a00e5ac7aa8ed4a07be1180988da62d4a3` |
| `r1/tests/test_d3c_production_wrapper.py` | `8ab70a1dd229083e08fce36cdbf0b5d5884429dea812f5166b292c1c84e780ec` |
| `r1/tests/test_d3c_proposer_release_watchdog.py` | `80ce7de15102e56cf00420f64dcbd76fb5bdffd92a03a99843cb142be8978a33` |

**Review of this candidate.** The [independent R18 review](https://github.com/dowlingwong/Agent_paper_B/blob/9308c7d00802f7a6d2f4d96a856edbb6c0a2cbea/docs/r1/reviews/D3C_PRODUCTION_DRIVER_REVIEW_R18_20261215.md)
returned **ACCEPTED WITH MINORS** after 84 focused tests passed on
macOS with zero skips. Only the driver and its tests changed from
`a280d6dc2`. The reviewer tested recovery in separate steps.
Gate A must still exercise the entire sequence (§8.5).

**Integration report.** [Local’s report](https://github.com/dowlingwong/Agent_paper_B/blob/3dfc623b22aa805d9f05c74159b5a8bb4a36a8c8/reports/20261215-02-d3c-production-driver.md#L7-L177)
compares `97417f5e` with `a9d93b127` on macOS. Both runs had 169
failures, 28 errors and 178 skips. Passing tests rose from 6,036 to
6,120. Both sorted lists of 197 failure and error IDs have SHA-256
`d140e87faf47d5348342472fa11f920bb3671fd29edab0cc14bbc284c4e2cbe9`.

**Linux comparison required before signature.** The two null
`linux_comparison_*` fields block signature. Bind Compute’s report
commit and the SHA-256 of its matched suite receipt on the Linux
launch interpreter. Verify the host, job ID, interpreter path and
version, harness `51c4a169`, exact base `97417f5e` and tip `a9d93b127`,
trees, log digests, counts, sorted failure and error IDs and both set
differences. Use the command in Local’s handoff.

```sh
python -m pytest -q -p no:cacheprovider -rfE --continue-on-collection-errors r1/tests
```

Check both ID lists for equality, equal skip counts and no required
skip. Verify each of the six Linux entries in §8.5 with its own
evidence digest. The `gate_a` test entry uses fixtures. The live
two-host rehearsal remains mandatory after signature. No prior
exclusion carries over.

Rebuild `paper_file_pins` and `paper_file_pins_sha256` for the launch
runtime and binding, including the revised tree module.

The [driver](https://github.com/dowlingwong/Agent_paper_B/blob/a9d93b127f4b3844de34dd7d3290cf9572e5abc8/r1/c3/d3c_production.py#L460-L506)
follows local imports from each required file. For each repository,
map each relative path to the SHA-256 of its bytes and apply the driver’s
`_mapping_sha` to that dictionary. Check that every starting file exists.
The two starting lists alone miss 73 dependencies.

| Repository | Starting files | Files including imports | SHA-256 of minimum map |
|---|---:|---:|---|
| Paper `a9d93b127` | 17 | 85 | `3709ced75b1bf3c7248dedb5017a1a4c652327f3d4c915a3ef928906e65daf19` |
| Harness `51c4a169` | 9 | 14 | `9caca05d7a0b8eff1b3da11250c7654e4c03d92d7d30c5156de32d38d782a704` |

Recompute both maps at launch. Include separate runtime inputs, command
paths, watchdog, wrapper and any batch dependencies in the applicable
bindings. Hash the complete runtime maps for the launch addendum.
An import check confers no permission to read data.

## 4. Artifact, sigma and receipt pins

| Item | Path or source | SHA-256 / value |
|---|---|---|
| Arms-frozen record | `docs/r1/arms_frozen/C3_ARMS_FROZEN_20261208.md` | `4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178` |
| A5 deployment manifest | `docs/r1/proposals/d3c_sidecar_20261211/DEPLOYMENT_PINS.json` | `8f507a54d4b79459236667b65a15db96ba12bbf49705177c508960143f21ffcd` |
| A5 composite digest | deployment manifest | `a27ed3f1cd136a8aaef6104f84d40c39defa7ecee3138b7b3a75a00c14caea0e` |
| A5 temperature | deployment manifest | `1.0392511862253513` |
| G.1b sigma summary | `docs/r1/reports/g5_rel_t1_g1b_20261126/seven/summary.json` | `945abc0a7ced28a7ffa27905c3282b7ad4b25ed6f9c49de01ca7c595491e7a67` |
| G.1b sigma runs | `docs/r1/reports/g5_rel_t1_g1b_20261126/seven/runs.jsonl` | `1f56c0681d3a6cbd8005b3ee45da4ef2680d9354c869a0d16433b72afc971385` |
| G.1b assembly | `docs/r1/reports/g5_rel_t1_g1b_20261126/seven/ASSEMBLY.json` | `e4056710beff92b4e0628372831632c9a54d070be1c41497e990eb45924236dd` |
| T1 train/dev release summary | `docs/r1/reports/t1_traindev_neg_inf_20261206/summary.json` | `8062f16a433bde9b6ebfd6e01e7ed800d992661c365004137feebb19bcdfad28` |
| CIFAR-10 cross-host verdict | `docs/r1/reports/tasl_chain_20261122/G1B_XC2_STEP1_VERDICT_mlab_cifar10_20261122.json` | `e5264c0b4f03d29b1e01f7348ca9a7e0aa4bbf5af4638f070963c08743b55987` |
| Fashion-MNIST cross-host verdict | `docs/r1/reports/tasl_chain_20261122/G1B_XC3_SHORT_VERDICT_mlgym_fmnist_20261125.json` | `cb2ac690825e0928d2c2ebed8ce0f4eead780b3279856221f28687f5d8876565` |
| Breakout cross-host verdict | `docs/r1/reports/tasl_chain_20261122/G1B_XC2_STEP1_VERDICT_mlgym_breakout_minatar_20261122.json` | `29fe460eab12544a5e24964651a095ffa28e9d4c1314d3d4b9eaaddefcb6ca0a` |
| Smoke specification | `docs/r1/proposals/D3C_CODE_DIFF_SIDECAR_SMOKE_SPEC_20261130.md` | `7db7efe3bbdbdd5c3a068d4231d96257e2aa16ee021142df795cacf4c089d4d9` |
| Fixture manifest | `r1/tests/fixtures/d3c_fixed_smoke/SHA256SUMS` | `8b1840a50d0dc738083bc0660bf2da7f0b9c70efb9af0fd20d5c0d137329fd2d` |
| Fixture expected record | `r1/tests/fixtures/d3c_fixed_smoke/expected.json` | `ce106d9e09f3398e0081496211ca90ca8acf2b67d2b5ccb850a6863f70bd9a01` |
| Fixture baseline receipt | `r1/tests/fixtures/d3c_fixed_smoke/baseline_receipt.json` | `7fd5c303180a1226945170661f5383b1875c46b035f23d22b542301f7a65aee1` |
| Seed-namespace PASS record | `docs/r1/reports/d3c_seed_namespaces_20261211.json` | `ca8bdb13b8d7d3efb4099bbdf7bfd8a206911f5574e760bebc30291c10e0c4c0` |
| Seed registry | `paperC/seeds/registry_v1.json` | `e1f57ddd7d4c627fcbf9e5548b169efd4f890e8708a56c75b5461b5179fdc733` |
| Seed registry extension | `paperC/seeds/registry_e2_extension_v1.json` | `de958af79eb73647f795305bcfe5a309ef55116fafc1d6f2cb25eeb7a2cdc68f` |

| Controller input | SHA-256 |
|---|---|
| `docs/r1/reports/arms_t1_20261206/a1_a2_constants.json` | `6cb2199b2aee3ce6491cafcd1785269ca1e4e07b797381b00ee8cb2f6536965c` |
| A3 checkpoint (arms-frozen record) | `0f54e1ae3bba649a1bf8beb07a26b5b64fb0a2e87eb1eef3952b4865152a5bf3` |
| A3 calibration (arms-frozen record) | `dcc60720dcbdb2371a8a13061357c715d3f2c98ac0f4dcede21aa5a4eedb78d8` |

The three sigma values are the bound summary's `sigma_joint` values:
`mlab_cifar10` = `0.018578266872881336`, `mlgym_fmnist` =
`0.0040357128669948296`, and `mlgym_breakout_minatar` =
`7.7516153743556515`. A2 constants and A3/A5 entries are exactly those in the
immutable arms-frozen record; D.3c performs no refit, selection or calibration.

**Outcome scales for C7.** The header's `sigma_source_sha256` identifies the
original seven-task G.1b summary. [C7](../../../r1/c3/d3c_outcome.py#L214-L231)
requires a separate file with exactly the three tasks above. Before signing
and again before analysis, verify the summary hash and reproduce both files
below from `verdicts[task].sigma_joint` for the three tasks in `nodes`.
Use the full values without rounding. Stop on any hash or value mismatch.

| Draft input | Contents | C7 use |
|---|---|---|
| [sigma-source.json](d3c_r5_20261215/sigma-source.json) | Schema `r1_d3c_sigma_source/v1` and the three task scales in `values` | `--sigma-source` for both `build` and `analyse` |
| [sigma-node.json](d3c_r5_20261215/sigma-node.json) | Schema `r1_d3c_sigma_node/v1`, the same `values` and `source_sha256` equal to the SHA-256 of `sigma-source.json` | `--sigma-node` for `build` |

Serialize each object in Python with
`json.dumps(obj, sort_keys=True, indent=2, allow_nan=False)`.
Append one LF, encode as UTF-8 and verify each file's SHA-256 against its
`c7_sigma_*` entry above. C7's `--sigma-node` argument carries the outcome
scales. The controller uses the separate scales in §6.1.

Compute must stage and rehash all required A3 and A5 artifacts on the
authorized host. The manifest alone cannot establish live model identity.

### 4.1 Engineering evidence only

R1-D3C-SMOKE-SIGNED and R1-D3C-LAUNCH-08 bind the [smoke note](D3C_SMOKE_AUTHORIZATION_20261213.md)
(`519ff57ea324680a3dac75a616ebb6a9dddc000df178e8e8347bc03f5ffb0440`)
and [addendum I](D3C_SMOKE_LAUNCH_ADDENDUM_20261215I.md)
(`97f360d34deb403e505dbfbcae4b8cda0503be802fff7460d5e52b5923128c29`).
`smoke_receipt_sha256` hashes the 21,614-entry root manifest. The summary
has its own hash. Both are in [Compute’s launch-08 record](https://github.com/dowlingwong/Agent_paper_B/tree/b0fa4853165adc47807f0bad8e759fea5366419f/reports/20261215-10-launch08-final/evidence).
R1-D3C-SMOKE-RESULT closes that engineering stage.

| [Published package](../reports/d3c_smoke_20261215/) | SHA-256 |
|---|---|
| [D3C_144_CAMPAIGN_PROJECTION_20261215.md](../reports/d3c_smoke_20261215/D3C_144_CAMPAIGN_PROJECTION_20261215.md) | `f5051ff18471f2a8147751f343c6967455c3d9e42dceb8d31704c838f0a73955` |
| [D3C_SMOKE_ENGINEERING_SUMMARY_20261215.md](../reports/d3c_smoke_20261215/D3C_SMOKE_ENGINEERING_SUMMARY_20261215.md) | `5cd0148c62f4608b429c6c7895708f9de8b9858cd77aceb6be31d4ee67b61e16` |
| [REVIEW_engineering_summary.md](../reports/d3c_smoke_20261215/REVIEW_engineering_summary.md) | `bf0a1ef339abeeab8c726b5ec219a198d29fde412bdd8431ee96e51de6be4854` |
| [REVIEW_projection.md](../reports/d3c_smoke_20261215/REVIEW_projection.md) | `a96bbf3a4cf8b9f048c251dde6abf7854e919c2696d2966886a3e81b414c9c7d` |
| [SHA256SUMS](../reports/d3c_smoke_20261215/SHA256SUMS) | `093c54c4b845899d835629b19c32befe696bb1dffe1c7708a2fbc43394c3b50f` |
| [node-preflight-summary.json](../reports/d3c_smoke_20261215/node-preflight-summary.json) | `8987d6e45806b467400cb95978b1a0a74daef99d754430a4f945ba0979bcbe07` |

The separate [Compute projection package](https://github.com/dowlingwong/Agent_paper_B/tree/b0fa4853165adc47807f0bad8e759fea5366419f/reports/20261215-10-projection-preflight/evidence)
binds `projection.json` (`282cce4c61d21e023c1788aa5dd219b3b12a90efb805e8e2f78d9583adae69db`)
and its own `SHA256SUMS` (`98edfce752066855432a23d752390d2391c6f784636838f710ec88edfb109da7`).

### 4.2 Proposer fixed across arms

Use the same TASL-7 proposer for every instance. These pins come from
the [launch-08 binding](https://github.com/dowlingwong/Agent_paper_B/blob/b0fa4853165adc47807f0bad8e759fea5366419f/reports/20261215-10-g81/evidence/binding/runtime-08.json)
and the [identity and attestation](https://github.com/dowlingwong/Agent_paper_B/tree/b0fa4853165adc47807f0bad8e759fea5366419f/reports/20261215-10-launch08-final/evidence/proposer).
The [T1 build record](c3_t1_labels_20261128.md#L21) identifies the same binary.
Use `proposer_pins.json` for the fixed model, build, flags, decoding
and schema. Record the actual process IDs, observation times, device
identity, lease paths and endpoints for this launch. Check all files and
process arguments again. A smoke receipt cannot establish the identity
or ownership of a production process.

| Item | Fixed value or SHA-256 |
|---|---|
| Model | `gemma4_31b`, `google_gemma-4-31B-it-Q4_K_M.gguf`, 19,598,489,952 bytes |
| GGUF | `2959c1b0a4f792493bb0092846ea06aec54547e47be979c282634d938d501b75` |
| llama.cpp | `llama-server` 0.7.0-dev, build 1, commit `620d222` |
| Server executable | `b70f488248ba6c77c1a0750ba666e08d827fc42cfdac918726b6704aaca47d8b` |
| Smoke runtime | `7d41d8b7e4fa49981f5cdc45b4144f87c3de470f4abe84755c9b486c3f6abecd` |
| Smoke identity | `3ef1bbfd2319f12dcd829f08fdead5b964b428aa7545d604ca6997d35d25922d` |
| Smoke attestation | `4c36d3f55db6f9a43b23866fa8f96b126fff10350b8dfb32d268c46193be4719` |
| `src/autoresearch/trackg/manager_v2_diff.py` at §3.1 | `d8ca6a41addb227f0393ee4b7aabcdccd16861c6f2560df268b1438ac3abc236` |
| `src/autoresearch/trackg/proposal_v2_diff.py` at §3.1 | `05894ba95adda3aab6ccdc97a872a6e17e04078aea3845441c78050217980fae` |

Keep the runtime’s `-m` model, `--alias gemma4_31b -c 32768 -ngl 999 -np 1 --jinja`,
`--chat-template-kwargs '{"enable_thinking":false}'` and
`--cache-type-k q8_0 --cache-type-v q8_0 --no-webui`. The smoke used
`--host 0.0.0.0 --port 8095` with the adapter on 8096. Bind the actual
server and adapter endpoints, paths and complete argv in the launch note.

Use `trackg_v2_diff_prompt/v1` with history, thinking off, `temperature=0.2`,
`max_tokens=4096`, `cache_prompt=false` and the structure-only
`manager_proposal/v2-diff` response format and parser. Require exactly four
strings (`rationale`, `summary`, `objective`, `diff`). Charge a malformed
proposal and leave it invalid. Keep the pinned server’s remaining
sampling defaults. The manager takes the first eight
hex digits of SHA-256 of the UTF-8 string `{instance_seed}:{step}` as a
base-16 integer. Use the harness step unchanged for all arms and recovery attempts.

## 5. Roster and seed namespaces

The C9 checker PASS record covers 81 registered ranges plus the D.3 reserved
table and the pinned P3 node mapping. Its deterministic rerun at published base
`97417f5e` is byte-identical to the committed record.

For roster index `i = 0..35`, instance seed `s`, audit index `k = 0..9`,
proposer-call index `j = 1..80`, and pair index `p = 0..1`:

```text
audit_seed(s, k)     = 72001 + 10*i + k
verify_seed(s, j, p) = 73001 + 160*i + 2*(j-1) + p
```

The initial training and split seeds are the instance seed. All four arms of a
node/instance use the same initial code, dataset fingerprint, proposer and seed
stream. Audit seeds are shared across the four arms.

| i | Node | Instance seed | Ten audit seeds | Reserved 160-seed verify block |
|---:|---|---:|---:|---:|
| 0 | `mlab_cifar10` | 71001 | 72001–72010 | 73001–73160 |
| 1 | `mlab_cifar10` | 71002 | 72011–72020 | 73161–73320 |
| 2 | `mlab_cifar10` | 71003 | 72021–72030 | 73321–73480 |
| 3 | `mlab_cifar10` | 71004 | 72031–72040 | 73481–73640 |
| 4 | `mlab_cifar10` | 71005 | 72041–72050 | 73641–73800 |
| 5 | `mlab_cifar10` | 71006 | 72051–72060 | 73801–73960 |
| 6 | `mlab_cifar10` | 71007 | 72061–72070 | 73961–74120 |
| 7 | `mlab_cifar10` | 71008 | 72071–72080 | 74121–74280 |
| 8 | `mlab_cifar10` | 71009 | 72081–72090 | 74281–74440 |
| 9 | `mlab_cifar10` | 71010 | 72091–72100 | 74441–74600 |
| 10 | `mlab_cifar10` | 71011 | 72101–72110 | 74601–74760 |
| 11 | `mlab_cifar10` | 71012 | 72111–72120 | 74761–74920 |
| 12 | `mlgym_fmnist` | 71013 | 72121–72130 | 74921–75080 |
| 13 | `mlgym_fmnist` | 71014 | 72131–72140 | 75081–75240 |
| 14 | `mlgym_fmnist` | 71015 | 72141–72150 | 75241–75400 |
| 15 | `mlgym_fmnist` | 71016 | 72151–72160 | 75401–75560 |
| 16 | `mlgym_fmnist` | 71017 | 72161–72170 | 75561–75720 |
| 17 | `mlgym_fmnist` | 71018 | 72171–72180 | 75721–75880 |
| 18 | `mlgym_fmnist` | 71019 | 72181–72190 | 75881–76040 |
| 19 | `mlgym_fmnist` | 71020 | 72191–72200 | 76041–76200 |
| 20 | `mlgym_fmnist` | 71021 | 72201–72210 | 76201–76360 |
| 21 | `mlgym_fmnist` | 71022 | 72211–72220 | 76361–76520 |
| 22 | `mlgym_fmnist` | 71023 | 72221–72230 | 76521–76680 |
| 23 | `mlgym_fmnist` | 71024 | 72231–72240 | 76681–76840 |
| 24 | `mlgym_breakout_minatar` | 71025 | 72241–72250 | 76841–77000 |
| 25 | `mlgym_breakout_minatar` | 71026 | 72251–72260 | 77001–77160 |
| 26 | `mlgym_breakout_minatar` | 71027 | 72261–72270 | 77161–77320 |
| 27 | `mlgym_breakout_minatar` | 71028 | 72271–72280 | 77321–77480 |
| 28 | `mlgym_breakout_minatar` | 71029 | 72281–72290 | 77481–77640 |
| 29 | `mlgym_breakout_minatar` | 71030 | 72291–72300 | 77641–77800 |
| 30 | `mlgym_breakout_minatar` | 71031 | 72301–72310 | 77801–77960 |
| 31 | `mlgym_breakout_minatar` | 71032 | 72311–72320 | 77961–78120 |
| 32 | `mlgym_breakout_minatar` | 71033 | 72321–72330 | 78121–78280 |
| 33 | `mlgym_breakout_minatar` | 71034 | 72331–72340 | 78281–78440 |
| 34 | `mlgym_breakout_minatar` | 71035 | 72341–72350 | 78441–78600 |
| 35 | `mlgym_breakout_minatar` | 71036 | 72351–72360 | 78601–78760 |

Production blocks are therefore 36 instance seeds, 360 audit seeds and 5,760
reserved verify seeds. The engineering smoke used `mlgym_fmnist` instances
79001–79002 and verify seeds 79201–79520; it had no Y-estimation audit block.

## 6. Campaign, outcome and analysis contract

Run one fresh repetition for each node/instance/arm. A0 executes applicable
duplicates, skips inert/no-op diffs, uses the default strict-improvement keep
rule and never verifies. A2 uses the rule layer, table prior, screen, verify and
keep logic. A3 and A5 use the same A2 control with the frozen T1 forecasters.

Each campaign starts with 80 proposer calls and 20 worker runs. A skip
costs one call and no worker run. Charge the baseline once inside the
20 runs. Keep every C5 charge for proposals, retries and verification.
A two-pair verification runs candidate and incumbent on each seed and
costs up to four charges.

After a confirmed infrastructure loss, repeat the interrupted campaign
from its original start, including its C6 audits (§8.4). Apply the same
caps from that start. Only the single verified completion supplies the
scientific ledger. Count each logical call once under R1-NO-TIMEOUT (1).
Never combine credits, calls or results across attempts. Keep a separate
physical record of every attempt, including all worker charges, calls,
tokens, audits and costs incurred before a loss.

C4 builds `trackp_prompt_t1/1`, the bounded diff excerpt, feature row, exact
request bytes and cache key from the live ledger prefix. The D.3c horizon is 80
calls: `budget_frac_left = 1 - prior_calls/80` and `budget_index` is the charged
call index. Calls 21–80 extrapolate beyond G.5's 20-call training horizon; this
is a disclosed transfer condition. Offline and live paths must be byte-identical
at calls 20, 21, 79 and 80.

Use the TASL-7 RTX 4090 proposer and TASL-2 RTX 4090 worker. All arms of one
instance stay on the same GPU model, and each campaign keeps its proposer on
one GPU model. Check CUDA identity, per-card and CPU leases, free memory,
foreign-process counts and TASL-2 CPUs 8–11 exclusion. The proposal-run budget
is the node's G.1b-based 3 × slowest census record and decides only on an
exclusive-card attempt (R1-NO-TIMEOUT (2)). Audit start and final on the same
hardware class. The proposed placement for both audits is the TASL-2 worker
card, serially, with the same node environment and no simultaneous training.
The TASL-7 proposer does no audits. A change to TASL-7 audits would need
the three §4 cross-host checks and a reviewed placement and lease binding.

### 6.1 A5 sidecar failure, fallback and card-ownership contract

The A5 sidecar uses `d3_sidecar_failures/v2`. Preserve the fixed A1 table
prior from the §4 constants. The [D.3 adapter](../../../r1/c3/d3/adapter.py#L388)
(`ca3988810dc6a0b3e07cf78d13d1d4917c18563ca7a18595a452d7dde8a62c76`)
uses `build_prior("A1", node, constants)`. For Fashion-MNIST this selects
`nodes.mlgym_fmnist.A1`, the entry named in R2 and exercised in the smoke.
Before signature, verify the same lookup against `nodes.mlab_cifar10.A1`
and `nodes.mlgym_breakout_minatar.A1` in the production fixtures. Refer
any departure from the frozen rule to the author.

A malformed or error reply logs `prior_unavailable` and uses that fallback. Strictly
more than 1% fallback among fresh A5 forecasts on admitted attempts is a STOP;
E1 and fresh E2 forecasts count, while E2 reuse does not. A deployment-digest
mismatch is a protocol STOP. Seal a confirmed lost connection as an infrastructure loss under §8.4.
Count the cost outside admitted campaigns. The production driver must
remove inference read deadlines as specified in §8.5.

For R1-NO-TIMEOUT (2) and R1-CARD-SHARE, "a card to itself" means no **foreign**
compute process under C8. The campaign worker and its own idle A5 sidecar are own
PIDs. A budget hit or worker OOM on a proposal with only owned processes
and an idle sidecar counts as a proposal failure if the campaign has had
no foreign process. Preserve baseline, audit and service STOP rules.
If the sidecar exceeds its reserve or overlaps training, stop on the
placement violation. Apply §8.2 to any shared campaign.

**Placement differs from the smoke.** The [smoke driver](../../../r1/c3/d3c_smoke.py#L2281)
kept the service loaded across all four arms. Under PD-6, load it only
for A5. Verify it is absent for A0, A2 and A3. Record service residence,
peak memory, available memory and owned and foreign process counts by arm.
With the §8.1 idle load and reserve, A5 has about 14,802 MiB left for
the worker and other overheads. The other arms have about 24,162 MiB.
An edit that fits in memory under the other arms could fail under A5.
Report charged proposal failures by arm alongside the gains. Keep
infrastructure losses separate under §8.4. The comparison cannot separate this memory effect
from differences in the edits the policy chooses.

**Controller inputs.** As in the [smoke driver](../../../r1/c3/d3c_smoke.py#L1717),
set `sigma_local = sigma_structural = sigma_node` and `delta_n = 0.0`
for each task. Use its frozen controller scale in C4 and the controlled
arms. C7 alone divides the audited gain by the §4 `sigma_joint`.
Test both scales separately on each node. Fit neither from the smoke.

| Task | Controller `sigma_node` | Outcome `sigma_joint` |
|---|---:|---:|
| CIFAR-10 | 0.02126268458898224 | 0.018578266872881336 |
| Fashion-MNIST | 0.004375999475774913 | 0.0040357128669948296 |
| Breakout | 8.438601792785187 | 7.7516153743556515 |

Any difference from the signed D.3b fallback or card-ownership treatment
returns to the author.

### 6.2 Paired terminal gain

For each campaign, average the oriented final-minus-start validation metric
over its ten matched audit seeds, then divide by that task's `sigma_joint` from §4.
When start equals final, C6 runs the ten start-tree audits once and reuses them
as the final audits: **10 runs, not 20; D.3 runs none**. `Y = 0` remains enforced;
the audit is not shortcut. Report per node:

- arm means for A0, A2, A3 and A5;
- paired A2−A0, A3−A2 and A5−A2 with 95% intervals;
- A3−A0 and A5−A0 as descriptive context;
- complete-pair and campaign coverage, failures and `ended_on` counts;
- R1-D3-OUTCOMES2 (b) compute/accounting and (d) mechanism counts only.

The analysis is C7 `analyse` at `r1/c3/d3c_outcome.py` SHA-256
`da298be13b8a38a8339dfa1c3de67484da7a4031cd2d58cc36e65faa717466ca`:
10,000 paired whole-instance bootstrap draws within node, NumPy
`Generator(PCG64)`, bootstrap seed `20261211`, linear 95% percentile intervals.
No Holm adjustment, p-value, confirmatory verdict or D.3a/b family inference is
assigned. A stage STOP leaves coverage and resource accounting only.

**GPU sharing.** Under R1-D3C-PRODUCTION-AUTHOR-RULINGS, include
campaigns marked `card_to_itself = false` in the full analysis above.
Report the shared count by task and arm. Carry the §8.2 flag with each
task, start and arm. Check it against the sealed run and admission
records. Resolve any missing or conflicting flag before analysis.
Never infer exclusive use from a missing flag.

**Sensitivity to sharing.** Once C7 validates the full table, report all
five contrasts above separately for each task. Join the verified flags
to the full table by task, instance seed and arm. For a contrast A−B,
keep a start exactly when both A and B have `card_to_itself = true`
through their audits. Sharing by a third arm does not remove that pair.
Sort by increasing instance seed. For each retained start compute
`d = Y_A − Y_B` using the same normalized gains as above. Give each
start equal weight. Never replace, impute or pair across starts.

| Retained pairs n out of 12 | Estimate | 95% interval | Status |
|---|---|---|---|
| 0 | null | null | `no_pairs` |
| 1–5 | Mean of the n differences | null | `too_few_pairs` |
| 6–11 | Mean of the n differences | Paired bootstrap below | `reduced` |
| 12 | Copy the full C7 estimate | Copy the full C7 interval | `full` |

For each row with 6–11 pairs, initialize a new NumPy generator
`rng = Generator(PCG64(20261211))`. Draw `rng.integers(0, n, size=(10000, n))`
once. Each index selects a whole paired start with replacement. Average
the n differences in each draw, counting repeated indices each time.
Use the 0.025 and 0.975 quantiles of the 10,000 means with linear
interpolation. Never resample audit seeds or arms independently.
The six-pair reporting floor requires at least half the assigned starts.
It gives no assurance of precision. Sharing may depend on duration, so
these descriptive rows cannot establish what would have happened if
every campaign had run alone.

Emit 15 rows in §5 task order and the contrast order above. Each row
contains `node`, `contrast` (e.g. `A2-A0`), `n_total` (12), `n`,
`n_excluded` (12 minus n), `estimate`, `ci95_bootstrap` (lower and upper
bounds or null) and `status`. Retain the paired seed lists and reasons
for exclusion in the verification record. Show the counts and status
even when the gain or interval is unavailable. A missing campaign or
unresolved flag blocks analysis and cannot reduce n.

The [frozen C7 calculation](https://github.com/dowlingwong/Agent_paper_B/blob/ee61745c33d7785e67b15570b914d3e4f40a3746/r1/c3/d3c_outcome.py#L833-L861)
requires twelve pairs per task and contrast. Leave its inputs and output
schema intact. Before any analysis, independently review and bind the
separate sensitivity code by commit and SHA-256. Test n = 0, 1, 5, 6,
11 and 12, asymmetric sharing across arms, repeated draws, identical
differences, and invalid or duplicate keys. Require exact agreement
with C7 at full support. The stage STOP rule applies to both analyses.

## 7. Original `per_call` implementation and review history

The author selected `per_call`. The §3.1 harness descends from the implementation below. Its original branch was
`local-20261212-d3c-per-call-verify-seeds` @
`100dd560a3819853aebe2d366eca581e0bd3014a`, descending from
`0af0a49c4bee598231ab6f2193d3e25a93838a9b`:

1. An optional provider receives `(instance_seed, proposer_call_index)` and
   returns the two seeds. With no provider, the static `verify_seeds` path is
   byte-identical at one output path with a deterministic clock.
2. Every pair uses the existing strict two-seed contract. Malformed pairs and
   any seed reused from an earlier verify call are refused. The accepted
   verify-block schema is unchanged; the enclosing ledger step is the
   proposer-call index and the block records the pair.
3. W = 20, the 80-call cap, four-worker verify charges, A0 behavior,
   snapshot/accounting logic and `noise_floor`'s import closure are unchanged.
4. Focused tests cover calls 1, 2, 79 and 80, invalid proposals, malformed and
   reused pairs, provider failure, unfundable verify and static-path identity:
   **112 passed**. The matched full harness suite has the same 45 FAILED/ERROR
   IDs at base and tip, with **0 new**; the pre-existing elapsed-time helper is
   watchdog-terminated in both lanes.
5. C5 candidate `local-20261212-d3c-per-call-runner` @
   `53f38821fbb979b679e72de750d8e7b655ad605b` passes the provider derived from
   `d3c_namespaces.verify_seed`. A synthetic production-roster C5 -> real harness
   -> C7 test passes, including exact seed law, schema, four verify charges and
   six total worker runs. No outcome or analysis semantics change.

The independent tier-E review is
`docs/r1/reviews/D3C_PER_CALL_VERIFY_SEED_INDEPENDENT_REVIEW_20261212.md` at
review tip `377c27b11b2d41d0ccef4b37d49a06100da79b96`, SHA-256
`4b155c9f4286331698d577ae1dfd71f2cb62cdf87ea99efe3c9b1a2aadf8d95a`:
**FINAL VERDICT: ACCEPTED**, with no blocking, major or minor findings. The
Paper B matched suite has the same 89 FAILED/ERROR IDs at base and tip, with zero
new failures. `fixed_pair` remains supported but is not selected;
`separate_shared_setup` remains refused and is outside this stage.

## 8. Production requirements

### 8.1 Worker environment, placement and cost

Use `/home/dowling/r1_tracks/t1_tasl/envs/torch312/bin/python` for the two image tasks
and `/home/dowling/r1_tracks/t1_tasl/envs/jax312/bin/python` for Breakout.
The preflights used Python 3.12.16 and NumPy 2.5.4 with torch 2.6.0+cu124
or JAX 0.4.35. Re-stage each node from the pinned harness and verify the
runtime, manifest list and data hashes before admission. Record the exact
environment in the launch binding.

| Node | Environment | Observed peak (MiB) | Manifest-list SHA-256 | Data-manifest SHA-256 |
|---|---|---:|---|---|
| `mlab_cifar10` | `torch312` | 1,110 | `1693274e5c77288a4c62c0a3d1338ca2bf3db32a50aba8ab2aaae81d01754e46` | `43fdf860d14167926815428e09cb507f491cc7504fec8fd228bc2d8974f408a3` |
| `mlgym_fmnist` | `torch312` | 990 | `a53c0d8e4a1ec4e814a0b3d71dccc5d04ebcfab32262887d2de1718cd72a02bd` | `24cb34483c5a23b4e7a198ac2840044171f2668d4f8cb3fe8b5e53ac69cadc32` |
| `mlgym_breakout_minatar` | `jax312` | 952 | `36cd924f98e66b3c82664ee1b540551d766fea36044b184fce122102d667094e` | None (gymnax simulator) |

CIFAR-10 passed three seeds after an import-order failure on the first
attempt. Preserve both records. Breakout passed three seeds. Fashion-MNIST
has the eight-campaign smoke and the separate worker peak measurement.
These checks establish feasibility only.

Reserve **at least 1,110 MiB** for the worker on every task and keep
2,048 MiB of headroom. The smoke worker reserve fell 86 MiB short on
CIFAR-10. A5 also needs a 9,360 MiB sidecar reserve. The measured
increment was 9,346 MiB (9,748 total less 402 idle), only 14 MiB below
that reserve. Apply these minimum free-memory checks before placement.

| Arm | Worker + headroom + resident service (MiB) | Minimum free (MiB) |
|---|---:|---:|
| A0, A2, A3 | 1,110 + 2,048 + 0 | 3,158 |
| A5 | 1,110 + 2,048 + 9,360 | 12,518 |

Raise the required total by any increase in the worker reserve. Recheck
actual memory after loading A5, verify the reserve and remaining worker
capacity, and enforce zero forecast/training overlap. Require §8.2 for
every arm. These thresholds do not guarantee that each edit will fit.

**Cost including terminal audits.** The published 77.68 GPU-h central
estimate covers search and its staging allowance. It omits C6. At 48
campaigns per task, C6 adds 1,440 runs if all final programs equal their
starts and 2,880 if all differ. No campaign borrows another’s audit.
Using the §4.1 `projection.json` full-run estimates in seconds, the larger
case adds `48 × 20 × (6.9155 + 13.2841 + 43.2958) / 3600 = 16.9321`
worker GPU-h. The smaller case adds half. Neither is an audit measurement.

Compute’s `audit_inclusive_projection.json` gives the following totals.
Each range runs from all finals unchanged to all finals distinct from
their starts. The task mix for audits stays fixed in every row.

| Search scenario (GPU-h) | Before audits | Worker only during audits | Both leases during audits |
|---|---:|---:|---:|
| Lower, one staging period | 61.89 | 70.36–78.82 | 78.82–95.75 |
| Central | 77.68 | 86.15–94.61 | 94.61–111.54 |
| Full calls at Breakout speed | 133.74 | 142.21–150.67 | **150.67–167.60** |

Plan for **111.54 GPU-h** in the central case until a reviewed schedule
shows the idle proposer can be released during serial audits. The stress
case crosses 150 GPU-h with both leases even if every final equals its
start. With only the worker held, the all-distinct case also crosses.
These estimates omit extra losses, restarts and queue waits. Before
signature, review the projection and lease schedule and report
`max(150, reviewed central projection)` to the author. The current line
is **150 GPU-h**. At the first crossing, notify the author immediately
and continue unless a separate STOP applies.
Count each physical card’s held time once, including staging, idle periods,
failed attempts and retries. Separate deployment, verification, sidecar
and audit costs. The smoke used 13.56 GPU-h across all attempts including
staging. Keep those engineering charges separate from production.

### 8.2 Card sharing and monitor failures

Apply R1-D3C-FOREIGN-SHARE. Require zero foreign processes at admission
and each campaign end. Wait for a busy card before admission. An end
check that fails cannot admit the campaign. Monitor every worker run
and every physical C6 audit run, including the ten start audits when
the final tree is unchanged. Record start, intermediate and end samples
with index, time, count and memory in `co_tenancy`. Omit foreign PIDs.

A mid-run sighting alone allows work to continue. Mark that run and its
campaign `card_to_itself = false`. Carry the flag through the last audit,
even after the other process leaves. Reset it only at a new campaign
attempt. A sighting confined to an audit still excludes the campaign
from the paired sensitivity rows that use it. It stays in the full
analysis if it completes.

Before classifying a resource failure or reporting exclusive use, match
the monitor IDs and counts to the worker intervals and charged ledger
(baseline, proposals, retries and verification). Reconcile audits
separately against the C6 execution record, counting reused results
only once. Recompute foreign presence from raw samples and check the
run and cumulative flags. On missing or contradictory records, withhold
classification and stop for reconciliation. Never default to exclusive.

A proposal or audit that times out or runs out of memory (OOM) on a shared
card counts as an infrastructure loss under §8.4. This holds even
if the foreign process left after an earlier sighting in the campaign.
For an audit, record the loss before applying §9.4 and recover the
campaign with all its audits. Exclude the lost attempt
from the results. Only an exclusive campaign can incur a proposal
failure from the G.1b time budget. Preserve baseline and exclusive audit
STOP rules. A kill, reset or lost connection also follows §8.4 when
confirmed as infrastructure loss.

R1-D3C-MONITOR-RETRY still bounds sampling. On an OS error, nonzero exit,
signal, five-second probe timeout or unparsable result, retry the failed
sample at most three times with 0.5, 1 and 2 seconds of backoff. Log every
error and retry with foreign PIDs removed. The initial probe and three
retries bound the nominal gap at about 23.5 seconds. Three failed retries
STOP. A successful sample follows the sharing rule above, which supersedes
the earlier immediate STOP on any sighting. This retry applies only to
monitoring and never repeats a scientific observation.

### 8.3 Proposer release

Use the [sidecar launcher](../reports/20261214-10-consolidated/evidence/d3c_sidecar_launcher.py)
at the header hash. Rehash `d3c_health_adapter.py` against the bound
[proposer record](https://github.com/dowlingwong/Agent_paper_B/blob/b0fa4853165adc47807f0bad8e759fea5366419f/reports/20261215-10-launch08-final/evidence/proposer/run-record.txt).

**Component history.** The [watchdog at `8f137627`](https://github.com/dowlingwong/Agent_paper_B/commit/8f137627efdddde2d6cda92ee493057310930830)
passed nine focused tests in job `d3c-watchdog-fix-suites-20261215c`.
The [component review](https://github.com/dowlingwong/Agent_paper_B/blob/e20b583f4bb0ea105bc5c29f1eed9286e9e06d57/REVIEW.md)
accepted it with minors. The component suite recorded zero new failure
or error IDs against `97417f5e`. Only the `component_watchdog_*` fields
refer to those receipts. The older job on `65e4f7b3` failed and stays closed.

**Before dispatch.** Use the three tools and tests in §3.4. The watchdog
still matches the component. The sender and wrapper have changed.
Compute must establish that the worker reaches the watchdog that owns
release of this particular proposer. A path can have the same spelling
on both hosts and refer to different files.

1. **Bind both ends.** On TASL-2 verify the worker files, the local
   copies of the three scripts and the wrapper and sender URLs. Pin the
   routable client address and the TASL-7 listener address separately.
   The explicit client port must equal the listener’s `--port`. Check
   the complete argument lists below against their declared types and
   values. Supply one `argv_argument_kinds` entry per argument, including
   flags and the separator. Use absolute paths. Verify immutable files
   by digest, directories by purpose and a fresh output root by its
   absence and existing parent. Verify the note, binding, specification
   and runtime against separate digests. Keep private token files out
   of digest maps. Record paths only.
2. **Verify the remote paths on TASL-7.** At staging, Compute writes
   `d3c_watchdog_attestation/v1` on TASL-7. Bind `watchdog_attestation_path`
   and `watchdog_attestation_sha256` through the reviewed runtime.
   Record `host`, `observed_utc`, watchdog `pid`, `process_identity` from
   Linux process start time, actual `argv` from `/proc/<pid>/cmdline`,
   `watchdog_sha256`, `proposer_dir`, `lease_path` and `token_file_path`.
   Match the last three fields to the watchdog arguments, and the host
   and lease to the proposer attestation. Include a separate hash-bound
   staging record of the directory listing, executable hashes and
   observed lock holder. Connect the directory’s process IDs to the
   attested adapter and server. Check the private path and permissions
   on its own host. Require new records for any restart.
3. **Check the live listener.** Before the first heartbeat and before
   each dispatch, require `GET /health` to return `status=ok`,
   `released=false` and the attested watchdog PID, proposer directory
   and lease path. Confirm the watchdog starts unarmed. Check the first
   authenticated heartbeat advances the counter and arms it. Require
   a fresh, armed heartbeat at dispatch, no decrease in count, and
   evidence of progress between successive root checks. Validate the
   proposer separately under §8.5. A changed identity stops the driver.
   An unavailable check holds dispatch until ownership is established.

**Gaps at this candidate.** The [wrapper](https://github.com/dowlingwong/Agent_paper_B/blob/a9d93b127f4b3844de34dd7d3290cf9572e5abc8/tools/d3c_production_wrapper.py#L418-L444)
starts the sender without waiting for the [driver’s check](https://github.com/dowlingwong/Agent_paper_B/blob/a9d93b127f4b3844de34dd7d3290cf9572e5abc8/r1/c3/d3c_production.py#L1300-L1313).
The driver accepts an already armed listener on its first check. It
requires a count increase across its own first beat, then checks for
freshness and a nondecreasing count. Demonstrate the order from the
first process start and verify counter progress at each root. The
[attestation check](https://github.com/dowlingwong/Agent_paper_B/blob/a9d93b127f4b3844de34dd7d3290cf9572e5abc8/r1/c3/d3c_production.py#L1486-L1525)
compares fields and hashes. Compute must verify the live lock holder,
the directory contents and the source of the process identity separately.

**Heartbeat failure.** On the first failed heartbeat, alert and record
the failure. Let work already in flight finish. Hold new campaigns,
worker runs (including verification), C6 audits and manager calls.
Use one shared check immediately before each launch, after any
blocking setup. The wrapper writes a sibling
`<fresh-root>.heartbeat-freeze.json` marker. Record the freeze and
resume events. On `HEARTBEAT_OK`, clear the marker and recheck health
and identity before resuming. If the marker cannot be written or read
reliably, stop dispatch and escalate. With a working marker, one failed
beat alone keeps the driver alive. Stop on sender exit (including
after three consecutive failures), an identity change or a marker
failure. Independent failures and signed STOPs still apply. The
watchdog can release the proposer after 20 seconds of silence. If an
in-flight call then fails, reconcile a possible `manager_transport_loss`
under §8.4. Never infer an outcome from elapsed time.

**Dispatch check.** The [shared check](https://github.com/dowlingwong/Agent_paper_B/blob/a9d93b127f4b3844de34dd7d3290cf9572e5abc8/r1/c3/d3c_production.py#L361-L387)
waits for the freeze marker to clear, queries the watchdog and
checks the marker again. If a freeze starts during that query,
the driver waits and requests fresh health and identity information
before continuing. Both [worker and verification runs](https://github.com/dowlingwong/Agent_paper_B/blob/a9d93b127f4b3844de34dd7d3290cf9572e5abc8/r1/c3/d3c_production.py#L3994-L4013)
and [individual audit seeds](https://github.com/dowlingwong/Agent_paper_B/blob/a9d93b127f4b3844de34dd7d3290cf9572e5abc8/r1/c3/d3c_production.py#L4384-L4396)
pass this check after monitor setup. Each [manager call](https://github.com/dowlingwong/Agent_paper_B/blob/a9d93b127f4b3844de34dd7d3290cf9572e5abc8/r1/c3/d3c_production.py#L3913-L3928)
passes it after prompt construction and before transport.

In simulated failures, the [earlier manager callback](https://github.com/dowlingwong/Agent_paper_B/blob/c6895c339c9f76d48674aeafac1a3e0bd1e01e88/reports/20261215-01-r7-manager.md)
started a second request during the freeze in nine of nine injected
cases. At `a280d6dc2`, the same nine cases produced zero such
starts. No request reached a live model. Repeat the checks in §8.5
with the gate supplied when constructing the campaign factory.
Verify that each held operation starts once after a successful
health check. Keep these timing tests separate from campaign results.

**Marker failures.** The [wrapper](https://github.com/dowlingwong/Agent_paper_B/blob/a9d93b127f4b3844de34dd7d3290cf9572e5abc8/tools/d3c_production_wrapper.py#L176-L249)
tries a direct write if replacement fails. If both writes fail or
the marker cannot be cleared, the [supervisor](https://github.com/dowlingwong/Agent_paper_B/blob/a9d93b127f4b3844de34dd7d3290cf9572e5abc8/tools/d3c_production_wrapper.py#L352-L387)
requests driver termination. Treat an unreadable or malformed marker,
including any symbolic link even if its target is absent, as a hard
STOP. A valid marker uses `d3c_heartbeat_freeze/v1` and a positive
integer `wrapper_pid`. The driver waits 50 ms between checks while
frozen. If the owner disappears during a valid freeze, it records
`confirmed_kill_or_reset`. A malformed marker alone cannot establish
that loss. Verify the cause before considering recovery.

**Argument checks.** Retain the [R13 checks](https://github.com/dowlingwong/Agent_paper_B/blob/ab7d3c677e59858cd915d87aaf8c4561bfa01f8e/docs/r1/reviews/D3C_PRODUCTION_DRIVER_REVIEW_R13_20261215.md#L189-L228).
Reject missing, repeated, swapped and extra arguments. Match the live
arguments to their templates, including each PID, process identity
and digest. Test private path exclusion using fabricated files only.
Use Linux `proc:` identities on both hosts and test both process markers.

**Release timing.** The threaded service uses a five-second handler
timeout. The nominal release budget after the last heartbeat is
20 s silence + 0.25 s polling + 15 s graceful shutdown + 5 s forced
shutdown + 10 s lease wait = 50.25 s before recording. An in-flight
heartbeat can add time. Measure loss to recorded release in Gate A.
Never reuse the smoke watchdog, runtime, attestation or lease.

1. On TASL-7 start with `9>&-` and close inherited descriptors above
   stderr. Bind the watchdog only to the Tailscale interface. Keep the
   token private (mode `0600`). Verify staged health with `released=false`
   and `armed=false`. At driver start require a successful authenticated
   `POST /heartbeat` and verify `armed=true` before dispatch.
2. Review the proposed argument vectors below. Angle brackets identify values that
   Compute must resolve and bind in the reviewed launch materials.
   Supply the script interpreter and paths by absolute path. Match the
   wrapper’s interpreter for the sender. Bind the token file path only.
   Record the two PIDs and their process identities at creation and
   check both identities on every beat. A surviving sender must cease
   when either process dies. A stalled request must never delay expiry
   past the end-to-end release bound.

   ```text
   <python> <wrapper> --driver-python <driver-python> --driver-script <driver>
     --watchdog-url <url> --token-file <path> --heartbeat-sender <sender>
     --token-env D3C_WATCHDOG_TOKEN --heartbeat-interval 5.0 --heartbeat-timeout 5.0
     --max-failures 3 --freeze-grace-s 5.0 --
     --note <note> --note-sha256 <digest> --binding <binding> --binding-sha256 <digest>
     --launch <spec> --runtime <runtime> --out-root <fresh-root>

   <python> <sender> --url <url> --token-file <path>
     --wrapper-pid <wrapper-pid> --driver-pid <driver-pid>
     --wrapper-identity <wrapper-identity> --driver-identity <driver-identity>
     --interval 5.0 --timeout 5.0 --max-failures 3

   <watchdog-python> <watchdog> --proposer-dir <proposer-dir> --lease <lease>
     --bind <interface-address> --port <port> --token-file <watchdog-token-path>
     --adapter-marker d3c_health_adapter.py --server-marker llama-server
     --heartbeat-timeout-s 20
   ```

   Each paragraph is one argument vector with visual line breaks.
   Verify the driver can import the bound checkout in script mode.
   The runtime checks agreement between declared argument lists.
   They cannot by themselves establish which processes actually ran.
3. Preserve the driver exit code. On exit or catchable termination
   (`EXIT`, `INT`, `TERM`, `HUP`) request authenticated `POST /release`.
   Follow the heartbeat rule above. If the watchdog dies,
   freeze dispatch, log and alert. Check ownership via G8-2 and use
   the owned manual release path if needed. A network partition can trigger release during a live run.
   Reconcile the job and lease before classifying a confirmed lost
   connection under §8.4. Uncertain ownership is a STOP.
4. Gate A must send SIGKILL to the test wrapper alone and
   observe `trigger = "heartbeat_timeout"`. Also test driver loss, a
   stalled client and failed release. Require release within **60 s**
   of loss, including detection, shutdown, lease check and recording.
   Verify the successful release record, absence of the owned processes
   and free lock independently even on exit zero. A missing or FAILED
   record blocks dispatch and requires escalation.
5. Rehash all three tools and their tests in the integrated tree.
   Bind the wrapper and exact argv, including first-failure monitoring
   independent of the sender’s three-failure exit. Recheck the integrated
   tree under §9. A source change needs new hashes, tests and review.

### 8.4 Attempt integrity and retries

**One unit is one campaign and its C6 audits.** R1-D3C-PRODUCTION-AUTHOR-RULINGS,
R1-CARD-SHARE (3) and R1-NO-TIMEOUT (1) govern recovery. Schedule all
four arms and their audits together for each task and start. Identify
each campaign by stage digest, task, instance seed and arm. A campaign
is complete only when its required audits and checks have passed and
its completion is sealed. A loss during an audit interrupts that unit
even when search has finished.

- Pause dispatch. Seal the incomplete attempt, including the point of
  interruption, logs, receipts, sample counts, memory and costs. Preserve
  it for reconciliation only. Verify an allowlisted infrastructure cause,
  terminal job state, unique ownership, charges, reservations, leases,
  unchanged inputs and a fresh path under the signed conditions. Hold
  any ambiguity for review. Never choose by performance.
- Verify each prior completion and its audits against their sealed hashes
  and the manifest. Import them as immutable inputs with their original
  flags and charges. Never reopen them, even under another ID spelling.
  Stop on a tampered record, duplicate key or unexplained gap.
- Under the reviewed operator procedure, rerun only the interrupted unit
  from its initial state in a new attempt directory. Keep the same command,
  assignment, seeds, pins, hardware class and caps (§6). Run its audits
  afresh. Never resume a partial ledger, repeat just one operation or
  reuse a partial audit. Continue with untouched units in roster order.
  Reconcile charges across attempts once per physical execution. Require
  exactly one verified completion for each of the 144 campaign keys
  before sealing the analysis input.
- A valid scientific failure, invalid proposal, failed or nonfinite
  audit under §9.4 or signed STOP is ineligible. Classify a shared-card
  audit timeout or OOM under §8.2 before applying that audit rule.
- Separate operator recovery from automatic batch retries. R1-CARD-SHARE
  places no numerical limit on confirmed infrastructure losses. They
  produce no scientific outcome. Automatic retry is disabled for this
  stage. Any future authorization enabling automation must retain
  BATCH_EXECUTION §4, including
  the one-retry ceiling and the stop before retrying the second consecutive
  distinct failed root in manifest order across batches. A second loss
  on the same unit stops automation. Escalate for reconciliation before
  any further action. Neither the batch guard nor a failed monitor sample
  grants a new scientific attempt.
- A refusal, operator error, unknown job state, conflicting receipt or
  unreconciled cost blocks recovery. Preserve all prior STOP records and
  commits in a hash-linked history. Never resume into an old directory.
  Before signature, reconcile the manifest and reviewed driver on
  the recovery unit and the W ledger.

**Which losses can qualify?** The [driver allowlist](https://github.com/dowlingwong/Agent_paper_B/blob/a9d93b127f4b3844de34dd7d3290cf9572e5abc8/r1/c3/d3c_production.py#L208-L239)
limits the causes an operator may consider. A recorded type still
requires independent confirmation and all the checks above.
For watchdog or monitor losses, retain `loss_source=structured`,
`loss_type` and `structured_loss_evidence` from the sealed STOP,
including when a runner wraps the original exception.

| Recorded type | What to verify |
|---|---|
| `confirmed_lost_connection` | Watchdog transport failed or the matching watchdog reported `released=true`. Retain the endpoint and error type or the release event. Verify ownership and release. |
| `monitor_lost` | A co-tenancy sample failed after all three retries in §8.2. Preserve the errors and retry count for worker or audit runs. Other monitor warnings alone remain hard STOPs. |
| `confirmed_kill_or_reset` | Check the signal or loss of the wrapper during a freeze against host records. |
| `shared_card_resource_loss`, `card_share_timeout_or_oom` | Verify the resource loss and sharing history under §8.2, including audits. |
| `lost_verification_run`, `manager_transport_loss` | Confirm a lost verification run or manager connection. Preserve every charge. |
| `host_or_kill` | Reserved for the operator reconciliation record in §8.5 when no terminal record exists. |

The [health check](https://github.com/dowlingwong/Agent_paper_B/blob/a9d93b127f4b3844de34dd7d3290cf9572e5abc8/r1/c3/d3c_production.py#L3222-L3277)
checks PID, proposer directory and lease path before interpreting
`released`. Any mismatch, invalid response body or invalid heartbeat
is a hard STOP. The client also catches HTTP status exceptions as
transport failures. A 403 on a heartbeat can therefore carry
`confirmed_lost_connection`. Inspect the cause. Refusal, authentication
or configuration error bars recovery even with that label.

**When a sealed STOP has no loss type.** Only the coordinator may
classify a previously unclassified infrastructure interruption after
reviewing independent evidence. Leave the original `STOP.json` and
seal intact. Bind one separate [record](https://github.com/dowlingwong/Agent_paper_B/blob/a9d93b127f4b3844de34dd7d3290cf9572e5abc8/r1/c3/d3c_production.py#L2366-L2427)
with exactly these fields.

- Set `schema` to `r1_d3c_loss_reclassification/v1`. Match the positive
  integer `attempt`, original file digest `stop_sha256` and the launch
  binding’s `note_sha256`. Require the canonical roster `campaign_id`
  matching the failed unit. Use JSON null only when no unit was active
  and the sealed record has no failed unit. Verify the completed prefix
  and next pending campaign independently in that case.
- Give `reclassified_loss_type` as one string from the table excluding
  `host_or_kill`. Require `signed_by`, `signed_utc`, `reason` and
  `evidence`. Verify the signer against the coordinator decision.
  The driver checks for a nonempty name. A name alone proves no authority.
- In the bound prior-attempts receipt, add the absolute `path` and
  `sha256` under `loss_reclassifications`. Reject duplicates, unmatched
  records, changed bytes, a classified STOP or a reconciliation record.
  Retain `original_loss_type` and `loss_reclassification_sha256` in
  the history. Check `recovery.loss_reclassification_record_sha256`
  for a reclassified last attempt.
  This step cannot override a hard STOP, permit an automatic retry or
  replace the separate second-loss escalation in §8.5.

### 8.5 Production driver and engineering rehearsal

The smoke driver cannot serve as the production driver. Require the
reviewed production commit and tree, driver digest, runtime schema,
wrapper, full dependency list and synthetic receipts before signing.
The header digest of `production_driver_delta.json` binds the proposed
PD-1 through PD-10 requirements. It cannot fill `production_driver_commit`.
After signature and before production, demonstrate the following
conditions in Gate A under separate engineering authority.

| Check | Acceptance condition |
|---|---|
| Roster and decisions | Remove smoke-only node and seed assumptions from constants, controller, fallback, GPU checks, node spec, paths and validation. Exercise all three tasks × four arms with stubs, through C6 including reuse, failure and disjoint run IDs. Check §4.2 request bytes, §6 scales, 20/80 caps, C4 boundary calls and per-call verification. |
| Runtime | Walk every bound path, argv and hash including nested runtime references. Verify the launch-08 driver interpreter `/home/dowling/r1_trackp/venvs/trackp-gpu/bin/python3` and its LightGBM import separately from §8.1 worker interpreters. Verify both hosts and the routable adapter endpoint before Gate A. |
| Isolation and data | Use sibling delegated scopes and a live fork/join probe. Exercise a non-evidence worker on each task inside the 8 GiB worker scope. Verify both image manifests, Route 1 snapshots, Breakout with no data directory and `XLA_PYTHON_CLIENT_PREALLOCATE=false`. |
| Memory | Exercise the longest admissible history prompt at call 80, including the actual bounded C4 input. The call-21 fixture left only 14 MiB. Verify peak within reserve, both §8.1 admission thresholds, sidecar absence outside A5 and zero forecast/training overlap. |
| Attestation | Require an observation at or after signature and at most 24 h old at launch. At each root verify health, identity, GPU, ownership, lease, model and a record no older than 24 h. Under PD-2, link each renewal to the prior digest within 12 h of the previous observation for the same live process. Test both 12 h and 24 h boundaries. Reject a gap, changed identity or stale record. Restart requires a new binding. |
| Transport | Remove the smoke driver’s explicit 600 s LLM read timeout and override the harness default. Verify no LLM or sidecar inference read deadline throughout the client and adapter path. Test a reply delayed beyond 600 s with a simulated clock. Bound connection establishment and health probes. An operator may classify documented loss of progress under §8.4. |
| Dispatch | Exercise §8.3 at campaign entry and before every worker, verification, audit and manager launch. Record start times, freeze and resume events, health checks and call counts. Verify that an in-flight call finishes without replay and the next call waits. |
| Recovery | Exercise §8.2–8.4 with fabricated losses, failed probes, ambiguous acknowledgements, exhausted W, repeated roots, and recovery across a batch boundary. Require unique intents, no repeated admitted work and complete charge reconciliation. |

**Records for interrupted work.** Apply §8.4 to every case. These records
describe what happened. They never authorize an automatic retry.

1. **Catchable signal.** During execution, SIGTERM, SIGINT or SIGHUP
   raises a structured loss. Seal `STOP.json` with `loss_source=signal`,
   `loss_type=confirmed_kill_or_reset` and the signal number in
   `structured_loss_evidence`. Retain the failed unit, verified prefix,
   progress count and chain head, monitoring and cleanup records.
   Confirm the actual cause independently. A signal alone cannot
   turn operator error or an evidence STOP into an eligible loss.
2. **No terminal record after a kill or reset.** First confirm job
   termination and ownership from the journal, host and lease records.
   Resolve costs and reservations. With reviewed operator authority,
   use the [reconciliation mode](https://github.com/dowlingwong/Agent_paper_B/blob/a9d93b127f4b3844de34dd7d3290cf9572e5abc8/r1/c3/d3c_production.py#L2481-L2753)
   of the bound driver on the original unsealed attempt. Supply
   `--reconcile-root`, `--note`, `--note-sha256`, `--binding`,
   `--binding-sha256`, `--launch`, `--launch-sha256`, `--operator`
   and `--evidence`. Match the launch ID and exact root against the
   signed binding. Verify paper ancestry. For a harness supersession,
   pass the verified harness checkout to [`--harness-root`](https://github.com/dowlingwong/Agent_paper_B/blob/a9d93b127f4b3844de34dd7d3290cf9572e5abc8/r1/c3/d3c_production.py#L5432-L5448)
   so that the driver [checks ancestry](https://github.com/dowlingwong/Agent_paper_B/blob/a9d93b127f4b3844de34dd7d3290cf9572e5abc8/r1/c3/d3c_production.py#L2514-L2536)
   as well as both endpoints. Test an ancestor and a non-ancestor in
   that repository. Inspect the root read-only first.
   Verify the ordered `progress/` chain and every completed campaign
   and audit seal, including imported records. Refuse an existing seal
   or terminal record, a gap, tampering or an unjournaled completed pair.
   If a terminal file or seal is partial, preserve it and escalate
   before any write. The [seal writer](https://github.com/dowlingwong/Agent_paper_B/blob/a9d93b127f4b3844de34dd7d3290cf9572e5abc8/r1/c3/d3c_tree.py#L248-L254)
   refuses symbolic links but can overwrite a regular `SHA256SUMS`.
   Confirm the seal is absent before invoking reconciliation.
   Write `RECONCILIATION.json` once (`r1_d3c_operator_reconciliation/v1`),
   then seal the root. Record `host_or_kill`, operator, signing time,
   attempt identity, pins, completion provenance, next pending campaign
   and evidence including root, progress count, chain head and operator
   evidence. Match that campaign to the interruption independently.
   Preserve the record and seal digests in the reviewed recovery
   materials. Bind the prior root seal through the prior-attempts
   receipt. An ambiguous boundary stays on hold.
3. **Second or later loss on one campaign.** Count all prior losses
   for its canonical ID. Hold recovery until the coordinator signs
   exactly one matching `r1_d3c_recovery_escalation/v1` record for
   one further attempt. Require `campaign_id`, `prior_losses`,
   `authorized_attempt`, `note_sha256`, `signed_by`, `signed_utc`,
   `reason` and `evidence` alongside `schema`. Bind the absolute path
   and SHA-256 in `recovery_escalations` in the prior-attempts receipt
   covered by the launch binding. Verify the signer against the
   coordinator decision separately. A nonempty name alone cannot
   establish authority. Reject an absent, duplicate, stale or mismatched
   authorization. Retain the record digest and approved attempt in
   recovery history. Another loss needs another reconciliation.

**Gate A checks after signature and before production.** Use separately authorized engineering
fixtures. Keep synthetic outcomes out of the evidence table.

1. **Recovery and accounting.** Interrupt campaign k separately during
   search and during C6. Exercise all three signals, an uncatchable kill
   and a host reset. Test the first campaign and the interval between
   campaigns. Require byte-identical completions 1 through k−1, one
   fresh k with its audits and one execution of each remaining unit.
   Reconcile all 144 unique completions and every physical charge.
   Verify the imported worker ledger at each admission. Test missing
   and altered progress, duplicate imports, and two losses with and
   without the exact escalation record. Keep automatic retries disabled.
2. **Sharing and STOPs.** Require `audit_monitoring=true` on import.
   Require `ledger_run_ids` and reconcile them with worker intervals,
   raw samples, boundary counts and the campaign flags. Missing IDs
   cannot support an exclusive classification. Check explicit error
   lists, unique nonempty run IDs, physical audit seeds and the failed
   unit snapshot. Exercise audit reuse, sharing on the last audit,
   a later timeout or OOM and a clean next campaign. Preserve the
   exclusive A5 rule and the §6.2 sensitivity analysis.
3. **Runtime and identity.** Require integer `max_tokens=4096` and
   reject other positive values. Reject a wrong port, substituted lease,
   missing remote directory, second listener or stale prior watchdog.
   Verify TASL-7 lock ownership at every root against the observed
   holder. The renewal copies `lease_held=true`. A matching path alone
   cannot verify occupancy. Retain Compute’s G8-2 checks. Account for
   all 36 planned A5 starts and warm-ups plus recovery costs.
4. **Heartbeat, release and tests.** Exercise a transient failure,
   successful resume, sender exit, identity change, failed marker write
   and all §8.3 release cases. Reject malformed, linked and dangling
   markers. Simulate a partition longer than 20 seconds. Observe
   watchdog release and exit, then a structured loss at the next
   dispatch. Verify the sealed STOP and operator recovery end to end.
   Exercise exhausted monitor retries and a signed reclassification
   with valid, duplicate, stale and mismatched records. Verify that
   identity and authorization errors block recovery under §8.4.
   Verify sidecar inactivity against training
   intervals. Require the [matched suite receipt](https://github.com/dowlingwong/Agent_paper_B/blob/a9d93b127f4b3844de34dd7d3290cf9572e5abc8/r1/c3/d3c_production.py#L1725-L1827)
   for the signed base and launch tip with `required_skips=0`. Check all
   [six focused entries](https://github.com/dowlingwong/Agent_paper_B/blob/a9d93b127f4b3844de34dd7d3290cf9572e5abc8/r1/c3/d3c_production.py#L84-L94)
   with zero skips on Linux. Preserve the harness comparison under
   G6-1 while the harness stays at `51c4a169`. Recheck §9 at launch.

**Existing recovery limits.** In harness `51c4a169`,
[`campaign_v2_diff.py`](https://github.com/dowlingwong/autoresearch_harness/blob/51c4a1695ad04b2a0bf87f3bc017d9ffffc59b09/src/autoresearch/trackg/campaign_v2_diff.py#L788)
stops on a lost verification run. Its ordinary worker loop defaults
to two retries. The [manager](https://github.com/dowlingwong/autoresearch_harness/blob/51c4a1695ad04b2a0bf87f3bc017d9ffffc59b09/src/autoresearch/trackg/manager_v2_diff.py#L146)
stops on a transport exception. Neither the default loop nor catching
a STOP implements §8.4. Bind the worker retry setting explicitly.
Test lost verification and transport separately. Preserve the fixed
four-charge verification contract and all terminal STOPs. If the
implementation cannot respect these conditions, return the conflict
for a decision before signing. No automatic replay of a partial pair.

## 9. Review and launch gates

1. **Before signature.** Verify the implementation against
   R1-D3C-PRODUCTION-AUTHOR-RULINGS. Resolve every open field,
   verify the code and synthetic checks in §8.5, bind the Linux
   comparison in §3.4 and reconcile Compute’s proposed bindings.
   Confirm the exact base for the launch comparison. The proposed
   baseline `97417f5e` is an ancestor of the candidate. If the coordinator
   selects `25c9355c`, first integrate that revision, verify ancestry,
   update the pins and repeat the comparison on the exact pair.
   Report the 150 GPU-h line and 111.54 GPU-h central plan to the
   author (§8.1).
   Confirm the frozen policies, all §3–4 pins, §6
   fallback mapping, C6 audit reuse, launch machinery and projection.
   Rehash artifacts and resolve the watchdog conditions. Obtain fresh,
   committed Tier E acceptance of this declaration and the exact code
   under R1-PROCESS-TIERS. The coordinator records the stage decision,
   signature and PLAN row under R1-COORDINATOR-EXPERIMENT-AUTHORITY.
2. **After signature, before production.** Require a healthy TASL-2,
   a free TASL-7 card, fresh proposer and watchdog attestations and
   the complete live Gate A rehearsal in §§8.3–8.5 under separate
   engineering authority. Require a separately reviewed, signed and
   published launch note and binding addendum. Bind the actual production
   driver, wrapper, runtime, argv, hardware, ownership and input hashes.
   Pin every `r1/batch` dependency used by this driver.
   At the final commits regenerate final and launch fixture receipts,
   check identity on all three nodes, exercise sidecar faults and verify
   the cost and audit paths. Require independent launch-commit acceptance,
   matched full paper and harness suites with zero new failures and no
   required test skipped. Smoke-only exclusions confer no new waiver.
3. **Dispatch.** Apply R1-BC-BATCH-POLICY and [BATCH_EXECUTION](../runbooks/BATCH_EXECUTION.md)
   under the signed manifest. Keep each start with all four arms and their
   audits. Preserve order and enforce isolation, reservations, health,
   unique ownership and verified receipts. Resolve existing IDs before
   submitting. No automatic transition from smoke or into analysis.
4. **STOP.** A missing or mismatched pin, invalid seed, failed pairing,
   wrong hardware, unchecked artifact, nonfinite audit or other audit
   failure after §8.2 infrastructure classification, budget
   violation, data-boundary breach or evidence change stops the line.
   A shared-card audit timeout or OOM follows §8.4 instead.
   Preserve and report the scene. The author decides evidence-validity
   STOPs and changes to claims or scope. Keep smoke and campaign data out
   of training and arm selection. Any protected access or supersession
   requires its own authority under R1-COORDINATOR-PROTECTED-AUTHORITY.
