# D.3c pre-declaration draft — published-code rebind

`local/20261210-05` · D3C-B3/B4 + P1–P5 refresh · Tier E · `approved: false` · `frozen: false`.

**Desk base.** Published `origin/main` `33e4625f6af8b04a4745f08508b0440cef783d47`.
**Status.** This revision preserves the author's selected baseline and verify-seed
policies and binds the now-published per-call implementation to the published
Paper B commit and tree. It is a review candidate, not a signed pre-declaration,
engineering authorization, launch note or permission to read a
label/test/evaluation value.

**D3C-B3/B4 disposition.** `paper_code_candidate` and `paper_code_tree` below are
rebound from the pre-merge candidate to published main. All 27 Paper B
code/artifact pins named by the bundle condition, both seed registries and all
four harness files (33 unique file paths in total) are rechecked at the named
refs. The C6 start-equals-final rule remains explicit in §6: all ten matched
audits run and `Y = 0` is enforced.

**Supersedes for the next review only.**
`docs/r1/authorizations/D3C_PREDECLARATION_DRAFT_20261212.md`, SHA-256
`2e2a5471633a03ffcd81feed94213a572c6f89daafef9bfc5b6320e989d25125`.
The older draft and its review trail remain unchanged as the record.

**Authority.** R1-D3-ORDER, R1-D3C-SCOPE-Q1-Q8, R1-D3C-POLICIES, R1-STEP-ORDER,
R1-HOST-FREE, R1-CARD-SHARE, R1-NO-TIMEOUT and R1-PROCESS-TIERS. The D.3c stage
remains descriptive and optional for submission (R1-STEP-ORDER (2)(c)).

```text
approved: false
frozen: false
stage: d3c_t1_descriptive
task: local/20261210-05
base: 33e4625f6af8b04a4745f08508b0440cef783d47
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
reporting_threshold_gpu_hours: 150 (replace by the smoke projection if higher; report before signature)
sidecar_placement: Q6(a) beside_worker if the smoke fits; otherwise Q6(d) fixed_card
arms_frozen_record_sha256: 4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178
paper_code_candidate: 33e4625f6af8b04a4745f08508b0440cef783d47
paper_code_tree: 73439d284dfa7384b3e43322c71eac469c5aadd8
launch_paper_commit: <pending: coordinator-published integration commit with the pinned code bytes>
harness_commit: 100dd560a3819853aebe2d366eca581e0bd3014a
harness_tree: 43d9078b2fa514efc3c1a982073d196cffd855aa
analysis_sha256: da298be13b8a38a8339dfa1c3de67484da7a4031cd2d58cc36e65faa717466ca
seed_namespace_record_sha256: ca8bdb13b8d7d3efb4099bbdf7bfd8a206911f5574e760bebc30291c10e0c4c0
sigma_source_sha256: 945abc0a7ced28a7ffa27905c3282b7ad4b25ed6f9c49de01ca7c595491e7a67
smoke_spec: docs/r1/proposals/D3C_CODE_DIFF_SIDECAR_SMOKE_SPEC_20261130.md
smoke_spec_sha256: 7db7efe3bbdbdd5c3a068d4231d96257e2aa16ee021142df795cacf4c089d4d9
smoke_receipt_sha256: <pending: separately authorized engineering smoke has not run>
signed_by: <pending: author>
```

## 1. Scope fixed by R1-D3C-SCOPE-Q1-Q8

| Item | Fixed value | Implementation consequence |
|---|---|---|
| Q1 | (a) engine-file hook | Harness integration `100dd560` descends from `0af0a49c` and G5-7 `cbf7a003`; `diff_support.py`, `runner.py` and `noise_floor`'s import closure stay unchanged. |
| Q2 | (b) A0 executes applicable duplicates | `execute_duplicates=True` is the A0 no-controller path. Inert/no-op diffs remain unexecuted; controlled arms keep the rule layer. |
| Q3 | 12 instances per node | 3 nodes × 12 instances × 4 arms = 144 campaigns. |
| Q4 | (a) W = 20 worker runs plus 80 proposer calls | `counted_in_w`: the baseline is one of the 20 worker runs; proposal, retry and verify charges remain inside W. |
| Q5 | (a) `history` memory | Disclosed as different from T0's memory mode; the C4 prompt/features use the same 80-call horizon online and offline. |
| Q6 | (a) beside the TASL-2 worker if the smoke fits; else (d) another fixed card | C8 implements `beside_worker` and `fixed_card`; the smoke must measure memory/overlap and the final note records the selected route. |
| Q7 | (a) R1-D3-OUTCOMES2 (b) and (d) only | Compute/accounting and mechanism counts; no Y(w) curve. |
| Q8 | 150 GPU-h reporting threshold | Replace by the smoke projection if higher and report it before signature. Reaching it is a report, not a STOP (R1-NO-TIMEOUT). |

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

## 3. Accepted code and review pins

The D.3c bundle, D3C-B1/B2 fixes and per-call C5 wiring are published on main at
`33e4625f6af8b04a4745f08508b0440cef783d47`. The per-call C5 wiring entered main
through merge `8d7b1a3ebfb9b378a9dc4f162754dc1f9419c9e4`; later A4-record and
D.3c-review merges changed documentation only. The candidate fields above bind the current
published commit and tree, which carry the exact reviewed code bytes. The final
launch commit remains pending and belongs to the coordinator.

### 3.1 Harness C1–C3 and integration

| Unit | Candidate commit | Independent review tip | Verdict |
|---|---|---|---|
| C1 controller hook | `c9d26a8decd7c7f7e1dfc5502fe20bac338ee48e` | `b3eba6d873e3158f593a4cfe8ceab0c54f4755be` | ACCEPTED |
| C2 worker-run/call caps | `6228840445490527768513207b5a4af0ddd88866` | `821000c27493f1b96cd3305a9e6e386eb8ad40e1` | ACCEPTED |
| C3 diff rule layer/A0 switch | `3e25782732103c85ebf5114ec830732582b56a7f` | `69c90990b2c59b7c25198f3a12bcfd8a248c66d3` | ACCEPTED |
| C1–C3 integration | `0af0a49c4bee598231ab6f2193d3e25a93838a9b` | covered by fixture review `2fc387b06687635e0628de583919391b2e664462` | ACCEPTED |
| Per-call verify-seed provider | `100dd560a3819853aebe2d366eca581e0bd3014a` | `377c27b11b2d41d0ccef4b37d49a06100da79b96` | ACCEPTED |

The per-call candidate descends from the C1–C3 integration and keeps
`diff_support.py`, `runner.py` and `noise_floor`'s import closure unchanged. Its
pinned files are:

| File at harness `100dd560` | SHA-256 |
|---|---|
| `src/autoresearch/trackg/campaign_v2_diff.py` | `f9b637770d7d1d957c1ba1e8bb95439e72f7d1e216245233bbd5c4a4e6d650e9` |
| `src/autoresearch/trackg/controller_v2_diff.py` | `dd5bfbd2e1524530e2c9f3ffcfe2c7447eea2059bf3bc2983147489f3025c746` |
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

### 3.3 Module hashes at published main `33e4625f6`

| File | SHA-256 |
|---|---|
| `r1/c3/d3c_features.py` | `4a296bf35c1985021e1c9ca9a5043c75ad54cfc918b6be6cf5c2811862be729e` |
| `r1/c3/d3c_namespaces.py` | `72dbf25d3fbcd7e6225c6149a8209dec70b176977dd2b8a141e0fc5dae6dc165` |
| `r1/c3/d3c_outcome.py` | `da298be13b8a38a8339dfa1c3de67484da7a4031cd2d58cc36e65faa717466ca` |
| `r1/c3/d3c_sidecar.py` | `d1007edcf9839784985be1749f8b7dc6dbd17e786093b61e5cd837c38d30e851` |
| `r1/c3/d3c_runner.py` | `6cdd7e868c15097f7d6701f5a5f1a4060931cc6297e8918f1299763b4cee8125` |
| `r1/c3/d3c_audit.py` | `dc7493f26c53187a95248d14e0afed90bf1f7004bfd86f18481498c5c479825e` |
| `r1/c3/d3c_placement.py` | `2e5d82fe5281e2862882ae793b3307ce3d83f964b3e8939739b1015acedf6743` |
| `r1/c3/d3c_tree.py` | `863bb247e31d65aeaa74d5ae56de9c18e71a237b19bf14aa5a87043bc3e591cd` |
| `sweep2/t1_tasl/g5_features.py` | `b857da4026b7f354b56114f898fd356d4d4cd3960b1f9187e214e4c4f5f8d047` |
| `r1/c3/prior_model.py` | `4418c08343f573262c052876af62c23a4fdb6d1638e93ae33fd0435d07c01fc9` |
| `r1/c3/d3_sidecar.py` | `dd35e2e687927d36253635bdfb17f0fc028c96ab7caacb78d48d2eb256ce813e` |
| `r1/c3/serve.py` | `70062c60e2d987d7b2368e12965d48ff9f08819e64e20840150d1ce30ba73a5e` |
| `r1/c3/d3/learned.py` | `edc3a2aada2e9d7c1d8ff5692da83349743c7be8733033b915003e34f4bc3f71` |

Every file above was re-hashed at published main `33e4625f6`; the bytes match
the accepted individual tips and the integrated per-call candidate.
`d3c_runner.py` is the per-call candidate's reviewed byte string, and
`g5_features.py` is the published D3C-B1/B2 byte string. No module pin changes
in this rebind; only the binding commit/tree and the verification basis change.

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
| Fixture manifest | `r1/tests/fixtures/d3c_fixed_smoke/SHA256SUMS` | `bcc3a2409e174540b5564594c288ab292288b34cf6b1c2d4b1c9ee9570f1afb9` |
| Fixture expected record | `r1/tests/fixtures/d3c_fixed_smoke/expected.json` | `ce106d9e09f3398e0081496211ca90ca8acf2b67d2b5ccb850a6863f70bd9a01` |
| Fixture baseline receipt | `r1/tests/fixtures/d3c_fixed_smoke/baseline_receipt.json` | `7fd5c303180a1226945170661f5383b1875c46b035f23d22b542301f7a65aee1` |
| Seed-namespace PASS record | `docs/r1/reports/d3c_seed_namespaces_20261211.json` | `ca8bdb13b8d7d3efb4099bbdf7bfd8a206911f5574e760bebc30291c10e0c4c0` |
| Seed registry | `paperC/seeds/registry_v1.json` | `e1f57ddd7d4c627fcbf9e5548b169efd4f890e8708a56c75b5461b5179fdc733` |
| Seed registry extension | `paperC/seeds/registry_e2_extension_v1.json` | `de958af79eb73647f795305bcfe5a309ef55116fafc1d6f2cb25eeb7a2cdc68f` |

The three sigma values are the bound summary's `sigma_joint` values:
`mlab_cifar10` = `0.018578266872881336`, `mlgym_fmnist` =
`0.0040357128669948296`, and `mlgym_breakout_minatar` =
`7.7516153743556515`. A2 constants and A3/A5 entries are exactly those in the
immutable arms-frozen record; D.3c performs no refit, selection or calibration.

The protected A5 checkpoint/base binaries are not on this Mac. Their published
hashes are bound above; Compute must stage and rehash them on an approved host
before any live sidecar use.

## 5. Roster and seed namespaces

The C9 checker PASS record covers 81 registered ranges plus the D.3 reserved
table and the pinned P3 node mapping. Its deterministic rerun at published base
`33e4625f6` is byte-identical to the committed record.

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
reserved verify seeds. The engineering smoke uses `mlgym_fmnist` instances
79001–79002 and verify seeds 79201–79520; it has no Y-estimation audit block.

## 6. Campaign, outcome and analysis contract

Run one fresh repetition for each node/instance/arm. A0 executes applicable
duplicates, skips inert/no-op diffs, uses the default strict-improvement keep
rule and never verifies. A2 uses the rule layer, table prior, screen, verify and
keep logic. A3 and A5 use the same A2 control with the frozen T1 forecasters.

Every charged proposer request spends one of 80 calls. Every executed proposal,
retry and verify run spends campaign worker budget; the baseline charge follows
the selected baseline policy in §2. A two-pair verify reruns candidate and
incumbent on each seed and consumes up to four worker charges.
A pre-execution skip spends a call and no worker run. Reissued calls after
infrastructure failures are exempt under R1-NO-TIMEOUT (1). Lost attempts stay
out of admitted campaign counts and remain in resource accounting.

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
hardware class; the three node-specific cross-host PASS records above are
required before any TASL-7 audit.

### 6.1 A5 sidecar failure, fallback and card-ownership contract

The A5 sidecar uses `d3_sidecar_failures/v2`. Its fallback prior is the fixed A1
table prior for `mlgym_fmnist` from
`docs/r1/reports/arms_t1_20261206/a1_a2_constants.json` (SHA-256
`6cb2199b2aee3ce6491cafcd1785269ca1e4e07b797381b00ee8cb2f6536965c`). A
malformed or error reply logs `prior_unavailable` and uses that fallback. Strictly
more than 1% fallback among fresh A5 forecasts on admitted attempts is a STOP;
E1 and fresh E2 forecasts count, while E2 reuse does not. A deployment-digest
mismatch is a protocol STOP. A lost connection is a sealed infrastructure loss,
excluded from admitted accounting and retried in a fresh path on the same GPU
model. No read timeout is imposed on sidecar or LLM calls.

For R1-NO-TIMEOUT (2) and R1-CARD-SHARE, "a card to itself" means no **foreign**
compute process under C8. The campaign worker and its own idle A5 sidecar are own
PIDs, not co-tenants. An A5 proposal-budget hit with only its own idle sidecar
resident is a proposal failure. Record sidecar residence and own/foreign process
counts per campaign so arm parity is visible. Q6(a) admission requires free MiB
at least the measured worker reserve + sidecar peak + headroom, with
`max_foreign_processes = 0`; a busy card waits and is never made available by
touching another process.

Controller/C4/A3/A5 decisions use the frozen constants' `sigma_node`; for
Fashion-MNIST this is `0.004375999475774913`. C7 outcome normalization uses the
bound summary's `sigma_joint`, `0.0040357128669948296`. These are different
frozen quantities and are not interchanged. Any difference from the signed D.3b
fallback or card-ownership treatment returns to the author.

For each campaign, average the oriented final-minus-start validation metric
over its ten matched audit seeds, then divide by the bound per-node sigma.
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

## 7. Implemented `per_call` verify-seed unit

The author selected `per_call`. The harness candidate is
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

## 8. Preconditions and STOPs

Before signature or any smoke/evidence launch, all of the following must hold:

- the author's selected policies are recorded (`counted_in_w`, `per_call`,
  `fixed_verify_call_index: null`);
- the selected policy's implementation exists, is independently accepted and
  is published with zero new full-suite failures against its base;
- the D.3c code stack is published at `paper_code_candidate` (satisfied by this
  rebind), and the coordinator fills `launch_paper_commit` with the final commit
  carrying the exact pinned bytes;
- the protected A5 artefacts are staged and rehashed on an approved host;
- the live smoke driver pin (S2) and final-fixture receipt pin on harness
  `100dd560` (S3) are independently accepted; a SKIP of any required test is a
  failure, and Q6(d) is never taken automatically;
- the exact signed smoke note and launch-binding addendum are published, with
  no placeholder pin remaining;
- the separately authorized engineering smoke passes every check in the smoke
  spec, seals its receipt, measures Q6 placement and replaces the 150 GPU-h
  projection if higher;
- this pre-declaration and the separate launch note are independently reviewed
  until accepted and signed by the author.

A missing pin, invalid seed, failed pairing, wrong hardware, unchecked sidecar
artefact, nonfinite/failed audit seed, budget violation, data-boundary breach or
evidence change is a STOP. Preserve and report the scene. Infrastructure loss
preserves the attempt and retries the whole affected unit in fresh paths on the
same hardware class under R1-CARD-SHARE. Smoke and campaign outputs stay outside
training and arm selection.

## 9. Verification performed for this published-code rebind

- Re-hashed all 27 Paper B code/artifact pins named by the bundle condition,
  both seed registries and all four harness files (33 unique file paths) at
  published main `33e4625f6` and harness `100dd560`; a read-only verification
  script passed 88 assertions and accounted for every one of the draft's 37
  distinct SHA-256 values, including the A1 fallback constants.
- Verified every full commit/tree pin resolves, each Paper B review tip descends
  from its exact candidate, and the harness integration contains C1, C2, C3 and
  the per-call provider.
- Verified the published C4/fixture/sidecar/C9/C7 files match their accepted
  individual tips byte for byte; `d3c_runner.py` matches the per-call candidate.
- Reran the C9 checker at published base `33e4625f6`; its output is
  byte-identical to `docs/r1/reports/d3c_seed_namespaces_20261211.json`
  (SHA-256 `ca8bdb13b8d7d3efb4099bbdf7bfd8a206911f5574e760bebc30291c10e0c4c0`).
- Ran `sha256sum -c SHA256SUMS` in the fixed fixture directory; all 12 fixture
  files pass.
- Confirmed §6 retains D3C-B3 and adds the exact cost reading: ten start-tree
  audits are reused as final audits (10 runs, not 20), with `Y = 0` enforced.
- Checked the per-call task report: focused harness 112 passed; focused Paper B
  62 passed/1 skipped; real-harness integration alone 1 passed; matched harness
  and Paper B suites both have zero new failure IDs; static-path ledgers are
  byte-identical under a deterministic clock.
- No code, signed file, label, test/evaluation value, host, lease, server or job
  was changed or started. This documentation unit does not re-claim the code
  units' full-suite evidence.
