# C3 theory diagnostics

Mode: **run**. Status: **complete**.

Aggregate output only. Root identifiers are SHA-256 hashed. No label row, proposal row, or protected value is emitted.

## Authority and firewall

- Labels: R1-S2-LABELS-TRAINDEV-RELEASE
- Sweep 1: R1-SWEEP1-RELEASE-COMPAT; R1-SWEEP1-CLASSIFY
- Sweep 2: R1-SWEEP2-LABELS-FREEZE
- Resampling unit: P3 instance <node>__s<seed>, both memory modes together
- Firewall: Diagnostic outputs do not inform A4 arm design or selection before the A4 freeze or signed omission is recorded.

## Code and environment

- Code SHA-256: `3ca473f3549387abc176520acbda90864febfc679083a7370a0bdccd206cd601`
- Revision: `e35fbd69b9e88d9c2180c91e603d0c9a39e3e14c`; dirty: `False`
- Environment: `{"blas_threads":{"MKL_NUM_THREADS":"1","OMP_NUM_THREADS":"1","OPENBLAS_NUM_THREADS":"1"},"numpy":"2.4.4","platform":"Linux-4.18.0-553.156.1.el8_10.x86_64-x86_64-with-glibc2.28","python":"3.13.15","scikit_learn":"1.8.0","scipy":"1.17.1"}`

## Methods

- P1: three-fold instance-grouped OOF over nine train+dev instances per node; both modes together
- P1 fold rule: `int(sha256('theory_diagnostics_p1/v1:' + instance_id).hexdigest(), 16) % 3`
- P1 bootstrap: `{"generator":"PCG64","replicates":10000,"seed":20261210}`
- P1 standardized continuous inputs: `cur:position, aug:slot<j>:delta_z`
- P1 tokens: `node=<node>, mode=<memory_mode>, chronology=raw_ledger, cur:position_available=1, cur:position=<p>, cur:symbol=<symbol>, cur:value=<canonical-json-literal>, slot<j>:position=<j>, slot<j>:present=0|1, slot<j>:symbol=<symbol>, slot<j>:value=<canonical-json-literal>, slot<j>:missing=1, aug:slot<j>:available=0|1`
- P2: train+dev; adjacent full-ledger proposal ordinals; within-spell and one-keep boundary pairs
- P2 bootstrap: `{"generator":"PCG64","replicates":10000,"seed":20261211}`
- Fallback: table order plus explicit budget-gap markers; attempt position remains unknown; unavailable; chronology and spells are never invented

## sweep1

### P1

Chronology: `raw_ledger`; position: 1-based proposal-attempt ordinal in raw ledger.

#### primary_crossfit

| Improvement | Proposal loss | Augmented loss | Improvement 95% interval | Included nodes |
|---|---|---|---|---|
| -20.2975 | 8.64178 | 28.9393 | [-49.87650529721297,-3.7852030486950494] | ["digits_mlp","openml_breast_w","openml_climate","openml_credit_approval","openml_ionosphere","openml_sonar","tabular_mlp"] |

| Node | Status | Instances | Improvement |
|---|---|---|---|
| digits_mlp | available | 9 | -127.363 |
| openml_breast_w | available | 9 | -0.00018426 |
| openml_climate | available | 9 | -3.8384 |
| openml_credit_approval | available | 9 | -0.000542016 |
| openml_ionosphere | available | 9 | -0.02295 |
| openml_sonar | available | 9 | -0.0127276 |
| tabular_mlp | available | 9 | -10.8449 |
| openml_wdbc | available | 9 | -0.0310464 |

#### train_to_dev_sensitivity

| Improvement | Proposal loss | Augmented loss | Improvement 95% interval | Included nodes |
|---|---|---|---|---|
| -3.27531 | 6.20808 | 9.48339 | [-7.044436629799211,-0.9816759210686629] | ["digits_mlp","openml_breast_w","openml_climate","openml_credit_approval","openml_ionosphere","openml_sonar","tabular_mlp"] |

| Node | Status | Instances | Improvement |
|---|---|---|---|
| digits_mlp | available | 3 | -17.6027 |
| openml_breast_w | available | 3 | -1.75244e-05 |
| openml_climate | available | 3 | -0.325861 |
| openml_credit_approval | available | 3 | -0.00328836 |
| openml_ionosphere | available | 3 | -0.0478613 |
| openml_sonar | available | 3 | -0.00572711 |
| tabular_mlp | available | 3 | -4.94173 |
| openml_wdbc | available | 3 | -0.00110701 |

#### unseen_pair_sensitivity

| Improvement | Proposal loss | Augmented loss | Improvement 95% interval | Included nodes |
|---|---|---|---|---|
| -12.3801 | 28.2082 | 40.5883 | [-28.102899474486115,-2.1985291398630054] | ["digits_mlp","openml_breast_w","openml_climate","openml_credit_approval","openml_ionosphere","openml_sonar","tabular_mlp"] |

| Node | Status | Instances | Improvement |
|---|---|---|---|
| digits_mlp | available | 3 | -64.4458 |
| openml_breast_w | available | 3 | 0.000100976 |
| openml_climate | available | 3 | -0.4567 |
| openml_credit_approval | available | 3 | -0.00703968 |
| openml_ionosphere | available | 3 | -0.0207933 |
| openml_sonar | available | 3 | -0.0114357 |
| tabular_mlp | available | 3 | -21.7191 |
| openml_wdbc | available | 3 | -0.00479405 |

### P2

Pair construction: `available`.

| Node | Mode | Within r | Boundary r | Difference | Within roots | Boundary roots | Supported |
|---|---|---|---|---|---|---|---|
| digits_mlp | none | NA | -0.427692 | NA | 0 | 5 | False |
| digits_mlp | append_only_summary | -0.0551752 | -0.341877 | 0.286702 | 9 | 9 | True |
| openml_breast_w | none | NA | NA | NA | 6 | 0 | False |
| openml_breast_w | append_only_summary | 0.295251 | 0.204594 | 0.0906572 | 9 | 9 | True |
| openml_climate | none | NA | NA | NA | 0 | 1 | False |
| openml_climate | append_only_summary | 0.261376 | -0.259671 | 0.521047 | 8 | 7 | True |
| openml_credit_approval | none | NA | NA | NA | 0 | 0 | False |
| openml_credit_approval | append_only_summary | 0.704847 | -0.0874631 | 0.79231 | 9 | 5 | True |
| openml_ionosphere | none | NA | NA | NA | 1 | 1 | False |
| openml_ionosphere | append_only_summary | 0.241158 | -0.363603 | 0.604761 | 8 | 5 | True |
| openml_sonar | none | NA | NA | NA | 3 | 1 | False |
| openml_sonar | append_only_summary | 0.328503 | 0.139514 | 0.188989 | 9 | 8 | True |
| tabular_mlp | none | NA | -0.909914 | NA | 0 | 4 | False |
| tabular_mlp | append_only_summary | 0.129398 | -0.441623 | 0.571021 | 9 | 9 | True |

Pooled P2 unavailable: no_supported_nodes

Included nodes: []; excluded nodes: ["digits_mlp","openml_breast_w","openml_climate","openml_credit_approval","openml_ionosphere","openml_sonar","tabular_mlp"].

## sweep2

### P1

Chronology: `raw_ledger`; position: 1-based proposal-attempt ordinal in raw ledger.

#### primary_crossfit

| Improvement | Proposal loss | Augmented loss | Improvement 95% interval | Included nodes |
|---|---|---|---|---|
| -21.194 | 1.75914 | 22.9531 | [-51.00140625965973,-1.5355295497646704] | ["digits_mlp","openml_breast_w","openml_climate","openml_credit_approval","openml_ionosphere","openml_sonar","tabular_mlp"] |

| Node | Status | Instances | Improvement |
|---|---|---|---|
| digits_mlp | available | 9 | -2.89344 |
| openml_breast_w | available | 9 | -0.00284236 |
| openml_climate | available | 9 | -21.638 |
| openml_credit_approval | available | 9 | -0.0103386 |
| openml_ionosphere | available | 9 | -0.270889 |
| openml_sonar | available | 9 | -0.121353 |
| tabular_mlp | available | 9 | -123.421 |
| openml_wdbc | available | 9 | -0.0197988 |

#### train_to_dev_sensitivity

| Improvement | Proposal loss | Augmented loss | Improvement 95% interval | Included nodes |
|---|---|---|---|---|
| -4797.24 | 1.86882 | 4799.11 | [-7661.5159996347265,-65.22373724300714] | ["digits_mlp","openml_breast_w","openml_climate","openml_credit_approval","openml_ionosphere","openml_sonar","tabular_mlp"] |

| Node | Status | Instances | Improvement |
|---|---|---|---|
| digits_mlp | available | 3 | -58.7016 |
| openml_breast_w | available | 3 | -0.00140223 |
| openml_climate | available | 3 | -33242.6 |
| openml_credit_approval | available | 3 | -0.0153349 |
| openml_ionosphere | available | 3 | -0.0306775 |
| openml_sonar | available | 3 | -0.0513374 |
| tabular_mlp | available | 3 | -279.312 |
| openml_wdbc | available | 3 | -0.0989603 |

#### unseen_pair_sensitivity

| Improvement | Proposal loss | Augmented loss | Improvement 95% interval | Included nodes |
|---|---|---|---|---|
| -4653.39 | 2.92147 | 4656.31 | [-9193.731362868893,-109.48073378569434] | ["digits_mlp","openml_breast_w","openml_climate","openml_credit_approval","openml_ionosphere","openml_sonar","tabular_mlp"] |

| Node | Status | Instances | Improvement |
|---|---|---|---|
| digits_mlp | available | 3 | -68.6153 |
| openml_breast_w | available | 3 | -0.00264358 |
| openml_climate | available | 3 | -31945.4 |
| openml_credit_approval | available | 3 | -0.0221255 |
| openml_ionosphere | available | 3 | -0.00359239 |
| openml_sonar | available | 3 | -0.0941147 |
| tabular_mlp | available | 3 | -559.614 |
| openml_wdbc | available | 3 | -0.219266 |

### P2

Pair construction: `available`.

| Node | Mode | Within r | Boundary r | Difference | Within roots | Boundary roots | Supported |
|---|---|---|---|---|---|---|---|
| digits_mlp | none | NA | -0.402863 | NA | 1 | 5 | False |
| digits_mlp | append_only_summary | 0.103641 | -0.177971 | 0.281611 | 9 | 8 | True |
| openml_breast_w | none | NA | NA | NA | 1 | 0 | False |
| openml_breast_w | append_only_summary | -0.105471 | 0.393348 | -0.498819 | 9 | 6 | True |
| openml_climate | none | NA | NA | NA | 1 | 1 | False |
| openml_climate | append_only_summary | 0.0377593 | 0.519735 | -0.481975 | 9 | 6 | True |
| openml_credit_approval | none | NA | 0.467127 | NA | 0 | 8 | False |
| openml_credit_approval | append_only_summary | -0.00849419 | 0.174455 | -0.182949 | 9 | 9 | True |
| openml_ionosphere | none | NA | 0.381575 | NA | 0 | 6 | False |
| openml_ionosphere | append_only_summary | -0.0350418 | 0.378258 | -0.413299 | 9 | 8 | True |
| openml_sonar | none | -0.0298721 | 0.543528 | -0.5734 | 5 | 6 | True |
| openml_sonar | append_only_summary | 0.0164581 | 0.127536 | -0.111078 | 9 | 9 | True |
| tabular_mlp | none | NA | -0.202485 | NA | 1 | 7 | False |
| tabular_mlp | append_only_summary | -0.0454824 | 0.0774045 | -0.122887 | 9 | 9 | True |

| Pooled within r | Within 95% interval | Pooled difference | Difference 95% interval | Undefined fraction |
|---|---|---|---|---|
| -0.006707 | [-0.5118970163980505,0.5629411722382391] | -0.342239 | [-1.0139922995115613,0.7263460487596927] | 0.0275 |
Included nodes: ["openml_sonar"]; excluded nodes: ["digits_mlp","openml_breast_w","openml_climate","openml_credit_approval","openml_ionosphere","tabular_mlp"].

## Limitations

- Descriptive, unadjusted diagnostics; no combined verdict across sweeps.
- P1 encoding approximates the full NI conditioning history and cannot identify a controller replacement effect.
- P2 associations can reflect reused incumbent scores, reused audit means, selection, or stable task effects.
- Released audit means do not identify the shared audit-mean component or a fresh comparator remeasurement.
- Table-only fallback loses attempt position, unlogged intervening attempts, and all P2 spell information.
