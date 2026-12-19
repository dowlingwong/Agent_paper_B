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

