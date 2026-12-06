# Paper C digits E2 paired-fork feasibility — completed attempt and verified seal

**Status: COMPLETE — `stage_summary.status = COMPLETE`, no STOP, no pooled-contrast suspension.**
Attempt `20261205T0000Z-fork01` ran the signed paired-fork package on `deepthought2`, sealed itself,
and the final seal verifies exactly. This record reports the frozen development result; it decides
no Paper C comparison, releases no test label and makes no Q1/RL go-no-go claim.

Task: `compute/20261206-02` under `R1-PAPERC-E2-FORK-LAUNCH` (Paper B first). Signed note
`docs/r1/authorizations/paperc_digits_e2_fork_20261205.md` sha256
`93142c61a98fe4e6d346e566a369e1eedec84fcdf125755ac46443d8ca8d86af`.

The launch evidence remains in [`LAUNCH.md`](LAUNCH.md) at task-branch tip
`39d42e5ef5cd8e654acc6868ac632a6993a0b84e`.

## 1. Authority and binding

| Item | Value |
|---|---|
| Published `main` at launch | `8bc3669aba31fb49133d0a1e05359238e3b014c2` |
| Executable checkout | `d5892031942b29b5b36e84011f6f3b2b29152466` (ancestor of published `main`) |
| Harness | `a3fedbbd44309b3fdf99d853ad841b9ec2c299e2` |
| Signed note | `93142c61a98fe4e6d346e566a369e1eedec84fcdf125755ac46443d8ca8d86af` |
| Spec (outside the checkout) | `ec2fb159a5ce877e6c3c83be0636d6d65520b3ecb6e88eb2b15177826fe95026` |
| Seed manifest | `055a64c8f5498fb1298d0ef11809aa9fc947cf3a876754a43648623b455e2d5d` |
| Binding review | `a8e9ba63fb64be04e6cb9c1349066dda0ab6f6eb49919927f472f9280c97ee64` |
| Inert preflight | `7eba35287bd5d2fc090364fff237e57c80a757e7970a69bff08491f27d6e4031` |
| Launch driver | `e8ba8359e1ecfbcedaa0d9885e99554be95b5c5e54730eeee8cb02d45ebe8523` |
| Attempt | `20261205T0000Z-fork01` |
| Output root | `/ceph/dwong/paperc_digits_e2_fork/20261205T0000Z-fork01` |
| Sealed root | `/ceph/srv/dwong/paperb/paperc_digits_e2_fork/20261205T0000Z-fork01` |

`spec.json` in the sealed tree rehashes to the signed spec digest; the launch record's admission and
authorization capture the fresh ready window and the signed authority. The driver rechecked published
`main` and the note/spec/PLAN bindings immediately before `--execute` at `09:19:18Z`.

## 2. Execution

| Item | Value |
|---|---|
| Driver start | `2026-12-06T09:17:55Z` (tmux `fork-launch-20261205T0000Z-fork01`) |
| Inert preflight | `PREFLIGHT_OK dispatch=false`, rc 0; zero calls, zero CPU executions |
| Signed execute | `2026-12-06T09:19:18Z` |
| Reference phase sealed | `2026-12-06T11:10Z` (`sealed_reference/SEAL_RECEIPT.json`) |
| Fork phase / final seal | `2026-12-06T12:27Z` (`stage_summary.json`, `SEAL_RECEIPT.json`) |
| Driver end | `FORK_LAUNCH_DONE 2026-12-06T12:29:31Z rc=0`; `FORK_LAUNCH_EXIT rc=0 12:29:33Z` |
| Elapsed | `FORK_LAUNCH_ELAPSED_S=11498` (3 h 11 m 38 s) |
| References | 24 / 24 complete (`s54072`–`s54095`) |
| Selected points | 24 / 24; 2 replicates each; 48 / 48 root×repetition pairs |
| STOP / FIDELITY_STOP / DEFER | none; none of those files exists in the output or sealed root |

`stage_summary.completed` lists all 24 `(seed, trial)` points and `pooled_contrasts_suspended` is
`false`. `paired_readout.missing_pairs = 0` and
`between_action_truncation_imbalance = 0`; every stratum has zero truncated keep/discard.

## 3. Result (descriptive; development feasibility only)

### Reference selection and inverse weights

All 24 fixed roots were eligible with 20 eligible points each. Selection sampled every root
(no shortfall, `shortfall = 0`) and one trial per root uniformly; every logged point has
`p_select = 1/20`, `selection_weight = 20/1`, and is reproduced in `selection.json`. The reference
seal bound by the selection is `sealed_reference/SEAL_RECEIPT.json` sha256
`5d7f6fd849470fd58e7dee99628f2fa2405b99007a47e7a511da50d6bd464a0f`.

Selected trials: `54072:13, 54073:11, 54074:1, 54075:3, 54076:8, 54077:10, 54078:15, 54079:7,
54080:12, 54081:15, 54082:8, 54083:19, 54084:5, 54085:2, 54086:19, 54087:15, 54088:9, 54089:14,
54090:10, 54091:6, 54092:13, 54093:12, 54094:14, 54095:12`.

### Paired variation (the declared precision quantities)

All values are `val_score` differences on `digits_mlp`; `q` is the mean terminal keep−discard
difference over the 10 joint audit seeds, `immediate` is candidate−incumbent, and `d = q − immediate`.

| Quantity | Between-root variance of replicate means | Mean within-fork replicate variance |
|---|---:|---:|
| `q` | 5.330089980869569e-06 | 1.0144909392500012e-05 |
| `immediate` | 7.241691683318844e-05 | 1.5340679983333318e-06 |
| `d` | 5.572340110231889e-05 | 1.117146101916668e-05 |

Equal-weight descriptive grand means over the 24 points: `q` 0.001114, `immediate` 0.000168,
`d` 0.000946 `val_score`. These are small and are not an effect estimate for any Paper C contrast.

### Stratum coverage and termination

| Stratum (`keep` policy, budget above half) | Completed pairs | Truncated keep | Truncated discard |
|---|---:|---:|---:|
| `[false, false]` | 28 | 0 | 0 |
| `[false, true]` | 18 | 0 | 0 |
| `[true, false]` | 2 | 0 | 0 |

Every one of the 96 branches (48 pairs × 2 actions) terminated at `candidate_run_cap`; no branch
reached `manager_call_cap`. `zero_suffix` is false for all 48 pairs; `proposer_cursor_diverged` and
`worker_cursor_diverged` are false for all 48 pairs.

### Descriptive diagnostics

Repeated-bad proposal rate over 96 branch suffixes: mean 0.908 (range 0.0–1.0; denominator 908
suffix trials). `failed_invalid_count` is empty and scope rejections are 0 in every branch. These
diagnostics are descriptive only.

## 4. Charges against the signed ceilings

| Phase | Manager calls | CPU executions | Start runs | Candidate runs | Audit runs |
|---|---:|---:|---:|---:|---:|
| 24 references, including measured starts | 480 | 504 | 24 | 480 | 0 |
| 24 forks, both actions, two replicates, all audits | 908 | 2,318 | 0 | 908 | 1,410 |
| Aggregate | **1,388** | **2,822** | 24 | 1,388 | 1,410 |
| Signed ceiling | 9,600 | 4,344 | — | — | — |

Headroom: **8,212 manager calls** and **1,522 CPU executions**. The reference phase sits exactly at
its own 504-CPU ceiling (24 measured starts + 480 candidate runs) and used 480 of its 1,920 calls;
the fork phase used 908 of 7,680 calls and 2,318 of 3,840 CPU executions. No root exceeded the
per-root envelope of 80 calls / 20 candidate executions. The runner reserves each charge durably
before dispatch; there are no charged retries or resumed attempts.

## 5. Seal verification

The final `SEAL_RECEIPT.json` hashes **7,320** files. A post-run independent check recomputed every
file hash and the exact coverage set:

- `coverage_equal = True`, `missing = 0`, `extra = 0`, `digest_mismatches = 0`.
- Receipt sha256 `f16b7f12b04336780dc695997f5af93217d7d8c47f299437e9f0c290d800d835`.
- Reference receipt sha256 `5d7f6fd849470fd58e7dee99628f2fa2405b99007a47e7a511da50d6bd464a0f`,
  equal to `selection.json`'s `reference_seal_sha256`.
- `stage_summary.json` sha256 `b6963c128a6731e10ce7447353d74ed459238a8a4bf9b189de78afbd2c30484a`,
  equal to the driver's post-run `stage_summary_sha256`.
- `paired_readout.json` sha256 `c73dc4c70cfa4929eae1738b60e8fd5e55003cee02771ce8da46eaf7c3245953`.
- `selection.json` sha256 `51edbda0b50f64395516132b7881ab622f88daec375d6435aca9f99072ad073b`.
- `spec.json` sha256 `ec2fb159a5ce877e6c3c83be0636d6d65520b3ecb6e88eb2b15177826fe95026`.
- `admission.json` sha256 `29b43fdc14174a36a8cf2e4ae4aaa416d73cd2a5d7d69dd69377982e2b1df4f7`.
- `authorization.json` sha256 `18ba94bcfd6d3fc3c64f34054d99169b1c04cb96ca8b95b144a85380dd2ee3f5`.
- `forks/charges.jsonl` sha256 `81734713fd2ed2c6c7334c30ea85d9b02285032efed0d4c6fd834aca31e57e37`.
- `reference/charges.jsonl` sha256 `52f7b03f02cb1a6185a35c11f885dbb5155504771f50750cc5706846725faaaf`.
- `sealed_reference/eligibility.json` sha256 `bcad96596fa28cccf87801bfe9f662a02a7272a90cc87da51125131e0e61568a`.

The full verification output is `captures/final/verify.log`.

## 6. Cleanup and resource release

Post-run capture at `2026-12-06T12:31:19Z` (`captures/final/post_run_state.txt`):

- tmux session `fork-launch-20261205T0000Z-fork01`: absent.
- `e2_fork_run`, `e2_route_watch` and `llama-server`: none running under `dwong`.
- Card 0 `GPU-201a1f72-1bae-43dc-5e34-2b35cdc9daaa`: 0 % and 0 MiB; `gpu0.lock` unheld.
- Port `18095`: `PORT_CLOSED`.
- Card 1 foreign process `847292` (13,598 MiB): untouched.

All three canonical attempt roots remain present; the attempt is not resumed. The submission
journal has no open intent for this task; the tmux key is the one recorded at launch.

## 7. Captures

`captures/sealed/` holds byte copies of the frozen metadata: `stage_summary.json`,
`paired_readout.json`, `selection.json`, `spec.json`, `admission.json`, `authorization.json`,
`SEAL_RECEIPT.json`, both charge ledgers, both seal receipts and eligibility records, all 24
`forks/*/point.json`, all 24 `audit_join.json`, and all 48 `*-pair.json` files. `captures/final/`
holds the verification log, the post-run state capture and the driver's exit markers.
`CAPTURES_SHA256SUMS` covers every file in the captures tree and verifies from the record directory
with `sha256sum -c`.

## 8. Review and what happens next

This record is Compute's self-check of the exact sealed tree. An independent tier-E review of the
result branch is still required before the coordinator merges or relays the result; the coordinator
owns that review and any publication to `main`.

1. Coordinator: route an independent reviewer at this branch tip; on acceptance, merge the result and
   record the Paper C development result. No rerun or resume is permitted.
2. The result feeds the Paper C paired-fork feasibility readout and later design only. It is not a Q1,
   RL go/no-go, gate, or test analysis and it releases no label.
3. No further Compute card is open after this record. The T1 C15/release lane remains blocked on the
   author's signature, publication, exact package review and a fresh TASL-2 launch card.

## 9. Decided alone

Waited for the signed driver to finish rather than interrupting it; verified the seal by recomputing
all 7,320 file hashes and exact coverage; copied metadata-only captures; read no label value and no
evaluation outcome; did not rerun, resume or extend the attempt; left the foreign card-1 process
untouched. The launch record and its review stand unchanged.
