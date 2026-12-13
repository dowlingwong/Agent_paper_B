# C1 chain rebind — unsigned decision draft

approved: false

**Task.** `local/20261213-14` · unsigned decision package based on the accepted -11 handoff
`8ec46e23a790ad02f1298abe3339c2dbe602bb4b`. Publication and signature remain pending.
**Authority checked.** Published main `99abe5f2c309c5a2f41f7604e8aff69c9e60ed0a`.
**Signed chain checkout.** `3c5d359779cd903bf1a280ca828fec8743137e49` (`c1-chain-checkout-20261210`).  
**Proposed side branch.** `local-20261213-03-c1-chain-rebind`. **Immutable execution code pin:** `63824c96380b4771e7bde3bff45a56aa063539bb`. Later commits on the branch are documentation-only and are not execution inputs; Compute detaches at the code pin.

This draft grants no C1 rate computation, test/evaluation read, release or retry. The label-free check is complete. Do not repeat it or merge the restored builder into main.

## 1. Why the signed chain cannot be reused unchanged

`R1-POSTFREEZE-C1-UNIT5-CONFIRM` binds `r1/c3/c1_rates.py` at
`b74551a42d6d86629a9bd148827b123ce83ab6951965a49c814868e5780f58d3` and the attempt-06 chain receipt at
`c96994c633c6fec6b4f4cfe101bf3b294215614b46cc5006ed19765b41789e02`. The signed receipt's `code_bindings`
no longer match an executable published checkout:

- `dataset.py` changed after the signed sweep-2 builder freeze. A§7.4(4) requires the in-tree builder to be
  byte-identical to the receipt's release-code builder, so the side branch restores the signed
  `30a195e2951ee6b842d54268eec097df625ce00df916e5a3cac162856a0eaff1` bytes.
- `release.py` changed to the signed T0 P3 v1 / T1 P3 v2 row grammar and current release safeguards. The old
  chain parser cannot read the current rows, so the side branch keeps current
  `df803881ab972989aa22b0742e9c9cf8e0464af65fefb4bdc4bb2014ee1235fc`.
- `audit.py` changed only the bounded worker-runtime probe retry. The C1 chain check calls
  `audit._verify_replay`, not `worker_runtime`; the side branch therefore keeps current
  `efab80b206ad34329d6160f07d2a51df7beb880686e2794cbee2a3d53209e286` and discloses the changed binding.
- `c1_rates.py`, `features.py`, `gate.py`, `arms.py`, `p3_split.py`, `sweep1_compat.py` and
  `sweep2_batch.py` are byte-identical between the signed chain and the execution pin.
- The accepted `r1/scripts/c1_chain_check_run.py` is absent from current main; the side branch restores it
  at `5351b9413c960baa95a5014c7403912c463ad5c3a3d3bdf49fcdb9bb3e43d33d` so the A§7.1 table/receipt pins are
  checked before the chain command.

The complete hash/effect table is `docs/r1/reports/c1_chain_rebind_20261213/dependency_comparison.json`.

## 2. Replacement check completed without label or evaluation values

Compute report `711b070a2cad6c903763f3e00fa33aa569c14922` records attempt-02 on 13 December.
The receipt branch `compute-20261213-07-c1-chain-check` at
`c980cde0656e9fe099ec0542c5c07ab314167a4a` merged into
`local-20261213-14-c1-rebind-row-final` at `6334eca4cd960b22926bef78fd63abd8f5d98176`.
Only documentation differs from the execution pin. No file from the refused attempt substitutes for this receipt.

The submitted exact-mode check passed 576 of 576 campaigns (10,011 proposals, 963 kept).
The two receipts match in full after allowing only the two dependency hashes in §4 and
the sweep-1 ledger checkout HEAD substitution from `3522e59bf52e738c92981a1ffde67527059f071b`
to `63824c96380b4771e7bde3bff45a56aa063539bb` in 288 entries. Every ledger blob SHA-1 and SHA-256,
campaign, input path, count and both false read attestations match. All ten code hashes
match the execution tree. The runner returned zero. Compute disclosed a historical archived
builder's Git metadata probe returning unknown outside a Git tree. Its metadata field does
not enter those bindings. The original STOP and the -11 handoff remain historical records.

The published PLAN consumed at attempt-06 (`136976010589d2005829c740a9dbfc9149bbd21e`)
and at attempt-02 (`40f1ad9fd09cafe1d0770b0b5506615672780b75`) differed by 115 added
lines and no deletions. The latter PLAN matched the execution pin. Subsequent main
`99abe5f2c` added the gate ruling and runtime row. The consumed `R1-SWEEP1-CLASSIFY`
row is identical across those revisions. The recorded sweep-1 authorization hash is
`563374f6b0a8369cadc7739878725362a89ec28e3774bf1b69859cc0076797cd`.
See `docs/r1/reports/c1_chain_rebind_20261213/COMPUTE_HANDOFF.md` for the
read-only namespace, input checks and comparison protocol.

## 3. Options

### A — reviewed side-branch rebind and new author row (recommended)

Authorize the replacement label-free receipt after independent review, then bind the side-branch commit,
new code map and receipt hash in `R1-C1-CHAIN-REBIND`. The row supersedes the old "same code bytes" clause
only for the disclosed `release.py`/`audit.py` changes and scopes A§7.4(3)'s timing to the replacement receipt.
The signed `dataset.py`/`features.py` builder identity and both sweep denominators remain unchanged.

### B — explicit builder amendment plus reviewed adapter

Only if the author rejects restoring the signed builder bytes: amend A§7.4(4), review a `c1_rates.py` adapter
that validates the historical chain map and amended builder rule, obtain a new unit hash and repeat the
label-free check. This changes the signed C1 code and is slower.

### C — report C1 as unavailable

Keep the signed chain receipt as historical evidence and report that full C1 cannot be computed from an
executable published checkout. This avoids a rebind but leaves the C1 required part unresolved.

**Recommendation:** A. It preserves the signed builder and C1 unit bytes, changes no scientific population or
denominator, and makes the dependency difference explicit before any rate is computed.

## 4. Proposed PLAN §10 row text (unsigned)

```text
| R1-C1-CHAIN-REBIND | Under R1-POSTFREEZE-C1-UNIT5-CONFIRM adopt remedy A for C1 only. Bind the execution tree `local-20261213-03-c1-chain-rebind` at `63824c96380b4771e7bde3bff45a56aa063539bb`, harness `a3fedbbd44309b3fdf99d853ad841b9ec2c299e2`, runner `r1/scripts/c1_chain_check_run.py` sha256 `5351b9413c960baa95a5014c7403912c463ad5c3a3d3bdf49fcdb9bb3e43d33d` and `binding-r9.json` sha256 `d17f4d22d1ef57aa903f6d0617b04b6a29b94b4071a62b02a4a8eaefbaf5092f`. Bind the replacement receipt at commit `c980cde0656e9fe099ec0542c5c07ab314167a4a` under `docs/r1/reports/c1_chain_rebind_20261213/attempt-02/`: `chain_check.json` sha256 `0915d3867a663251e4425a56719f228465707b3ba76f876085a8e8b3bed7aa5e`, `run_record.json` sha256 `df607e01db6ea6aaacf489af0db1701ed703c482ed31edb634d991d919a03120`, `SHA256SUMS` sha256 `38d08f6ab055656a8d024b56e67ba80e691f15999c522e43df7f491daae6ac23`. Attempt-06 remains the original pre-signing and pre-release check under A§7.4(3) and R1-POSTFREEZE-READS-CHOICES (A§12 item 8). For the replacement only, explicitly accept the timing exception to A§7.4(3) and A§8 unit 5. Attempt-02 ran after the T0 test release and before this decision and any C1 statistic. Its exact label-free check passed, 576/576 campaigns, 10,011 proposals, 963 kept, neither label nor evaluation values read. Code SHA-256 under `r1/c3/` — arms.py `4af42c4330e6c9d2ae727c40afa75e13b94786bfa16811b5a8d2344c3b3c8254`, audit.py `efab80b206ad34329d6160f07d2a51df7beb880686e2794cbee2a3d53209e286`, c1_rates.py `b74551a42d6d86629a9bd148827b123ce83ab6951965a49c814868e5780f58d3`, dataset.py `30a195e2951ee6b842d54268eec097df625ce00df916e5a3cac162856a0eaff1`, features.py `61309a3b834e8a0902dfcbda904b43cea4ba40790bd0b4dfca69d4e96dc9be33`, gate.py `a3f7d002b54829c1fa40b7b18a1e2f4c5327749f20ae3ab7e0751b68c009cf23`, p3_split.py `fd3e436af4729b3588bb3ae4a9b249f74b7eec734293cf2f7b578241b0be2207`, release.py `df803881ab972989aa22b0742e9c9cf8e0464af65fefb4bdc4bb2014ee1235fc`, sweep1_compat.py `5c122fdf4199d8d34d8bd77b2451ae6565bfc969cd8eecfc43c5cb7752ed1284`, sweep2_batch.py `8a7e47a843ff2e55525a21c4aca13c28f726d0cd3f99a33f69ac3056b06a8eca`. The prior same-code-bytes clause is superseded only for release.py and audit.py at these hashes. All other code bindings and the signed sweep-2 builder identity under A§7.4(4) remain fixed. Relative to attempt-06 only the sweep-1 ledger Git HEAD changes in input bindings, from `3522e59bf52e738c92981a1ffde67527059f071b` to `63824c96380b4771e7bde3bff45a56aa063539bb`, with all 288 blob IDs, ledger hashes and index/classification paths unchanged. Consumed published PLAN sha256 changed from `4548bd06fd6a870612695b0f20b71f758f7c7271149e2c0f9aa47816b439f0ca` to `99341e1b7452f4c892d303b18bebb2ed60093c60954206e6b793605c3373e945` by additions only, preserving R1-SWEEP1-CLASSIFY. Retain both sweep denominators, missing flags and coverage checks. For the C1 checkout only, this row supersedes the unchanged-dependency condition of §2 of `docs/r1/proposals/C3_GATE_C1_READ_EXECUTION_PLAN_20261212.md`: C1 runs from a clean detached checkout at `63824c96380b4771e7bde3bff45a56aa063539bb`, whose eleven supersession-pinned files and nine of the ten C1 dependencies equal those at the test-row commit `70ba7fcee49eb864c6e2a22463c60bade2f50821`, dataset.py alone differing as the restored signed bytes above; that condition still governs gate and main checkouts, and main remains ineligible for C1. Preserve the replacement receipt's per-campaign eligibility unchanged (576 campaigns, all passing); missing campaigns are never imputed. Before dispatch, a values-free dry run at that checkout of reading-mode `release_row` and `check_prerequisite_proof` for the sweep-1 and sweep-2 test receipts, stopping before any partition row is opened, must pass. C1 rates are computed once, by `c1_rates analyze --mode full` at that pin with the attempt-02 receipt; no retry, alternate checkout or alternate denominator follows any outcome. No change to release, retry or gate authority. The formal C1 read remains one-time and requires this signed row, the applicable gate and release/read authority and a separate dispatch. |
```

## 5. Later authorized rate-analysis plan (no run)

- Keep sweep 1 and sweep 2 as separate denominators; report seven-primary-node and all-eight-node pooled rows.
- Preserve the chain receipt's per-campaign eligibility unchanged; missing campaigns are never imputed.
- Report FK/MK, delta variants, Z, RB/RB_keep and WR with audit, label, ledger and input coverage.
- Use the existing label seeds 7001–7005 and evaluation seeds 7006–7010 only after the formal release/read authority.
- Compute the rate analysis once from the accepted side-branch pin; no retry or alternate denominator after outcomes are seen.
