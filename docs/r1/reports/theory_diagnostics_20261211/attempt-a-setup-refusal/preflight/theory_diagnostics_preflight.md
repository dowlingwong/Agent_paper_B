# C3 theory diagnostics

Mode: **preflight**. Status: **available**.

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

## Label-free source preflight

| Source | Status | Chronology | Label reads | Expected roots | Readable roots | Ledger tree SHA-256 | Reason |
|---|---|---|---|---|---|---|---|
| sweep1 | available | raw_ledger | 0 | 144 | 144 | 6233bdc7eb6669de9be01197ef30152ff3f297933614046653bc2ffe872e40e7 | NA |
| sweep2 | available | raw_ledger | 0 | 144 | 144 | d98585b72b584343f40bccd008ddc36b6f5d52aee2668449baaa68775bc418bb | NA |

## Limitations

- Descriptive, unadjusted diagnostics; no combined verdict across sweeps.
- P1 encoding approximates the full NI conditioning history and cannot identify a controller replacement effect.
- P2 associations can reflect reused incumbent scores, reused audit means, selection, or stable task effects.
- Released audit means do not identify the shared audit-mean component or a fresh comparator remeasurement.
- Table-only fallback loses attempt position, unlogged intervening attempts, and all P2 spell information.
