# C1 chain rebind — unsigned decision draft

approved: false

**Task.** `local/20261213-03` (label-free preparation only).  
**Current main.** `9e44891ca0d98675095dc4ad465e47160c8616fe` (the card's `70ba7fce` plus published planning and manuscript-pin commits).  
**Signed chain checkout.** `3c5d359779cd903bf1a280ca828fec8743137e49` (`c1-chain-checkout-20261210`).  
**Proposed side branch.** `local-20261213-03-c1-chain-rebind`. **Immutable execution code pin:** `63824c96380b4771e7bde3bff45a56aa063539bb`. Later commits on the branch are documentation-only and are not execution inputs; Compute detaches at the code pin.

This draft grants no C1 rate computation, test/evaluation read, release or retry. The separate label-free chain check is the only requested execution.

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
  `sweep2_batch.py` are byte-identical between the signed chain and current main.
- The accepted `r1/scripts/c1_chain_check_run.py` is absent from current main; the side branch restores it
  at `5351b9413c960baa95a5014c7403912c463ad5c3a3d3bdf49fcdb9bb3e43d33d` so the A§7.1 table/receipt pins are
  checked before the chain command.

The complete hash/effect table is `docs/r1/reports/c1_chain_rebind_20261213/dependency_comparison.json`.

## 2. Proposed label-free replacement check

Use the byte-identical `binding-r9.json` and the same train/dev tables, ledgers, indexes, classification,
noise summary and receipts as attempt-06. Run only `r1.scripts.c1_chain_check_run` from a clean detached
checkout of the proposed side branch on the authorized Compute host. No `analyze` command is permitted.

Acceptance for the replacement receipt:

- `schema`, `mode="exact"`, `pass`, both false read attestations, `campaigns` and `counts` equal attempt-06;
- `input_bindings` equal attempt-06 after normalizing only the sweep-1 `ledger_git_bindings.<campaign>.commit`
  from the original data-root HEAD `3522e59bf52e738c92981a1ffde67527059f071b` to the new pin
  `63824c96380b4771e7bde3bff45a56aa063539bb`; every `blob_sha1` and ledger `sha256` remains identical;
- `code_bindings` differ only in the exact current `release.py` and `audit.py` hashes; the restored
  `dataset.py` and every other dependency remain identical to attempt-06;
- the consumed authority drift from attempt-06's published PLAN `4548bd06…` to the pin/current PLAN
  `99341e1b…` is recorded; the full diff is additive-only, the consumed `R1-SWEEP1-CLASSIFY` row and
  sweep-1 authorization hash are identical, `evidence_classification` passes against live `origin/main`,
  the sweep-2 collection-count/authorization hashes match, and the harness remains `a3fedbbd…`;
- 576/576 campaigns, 10,011 proposals and 963 kept proposals reproduce;
- the new `chain_check.json`, `SHA256SUMS`, `run_record.json` and binding hash are committed before any
  author decision or C1 statistic.

The exact Compute handoff and command are in
`docs/r1/reports/c1_chain_rebind_20261213/COMPUTE_HANDOFF.md`. The `local/20261213-11` revision responds to
Compute STOP `18a16e60`: it uses a new clean pin checkout, copies only the exact label-free inputs from the
preserved dirty tree, and runs in a private read-only mount namespace so the byte-identical binding and
attempt-06 path/content comparison remain like for like.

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
| R1-C1-CHAIN-REBIND | Under R1-POSTFREEZE-C1-UNIT5-CONFIRM and the author's remedy-A decision, bind the reviewed C1 side branch `local-20261213-03-c1-chain-rebind` at `<side-branch-commit>` for the label-free replacement chain receipt `docs/r1/reports/c1_chain_rebind_20261213/attempt-02/chain_check.json` sha256 `<chain-check-sha256>`, with `binding-r9.json` sha256 `d17f4d22d1ef57aa903f6d0617b04b6a29b94b4071a62b02a4a8eaefbaf5092f` and code bindings: c1_rates `b74551a4…`, dataset `30a195e2…`, features `61309a3b…`, release `df803881…`, audit `efab80b2…`, sweep1_compat `5c122fdf…`, sweep2_batch `8a7e47a8…`, gate `a3f7d002…`, arms `4af42c43…`, p3_split `fd3e436a…`. The replacement receipt must equal attempt-06 in campaigns, counts, pass, exact mode, both label/evaluation-read attestations and input bindings after normalizing only the sweep-1 ledger Git-binding commit to the new paper-root HEAD; every ledger blob SHA-1 and SHA-256 must remain identical. Code bindings may differ only in the disclosed release.py/audit.py changes. Record the consumed published-PLAN drift from attempt-06 (`4548bd06…`) to the pin/current PLAN (`99341e1b…`): the full diff is additive-only, the consumed `R1-SWEEP1-CLASSIFY` row and sweep-1 authorization hash are identical, `evidence_classification` passes against live `origin/main`, the sweep-2 collection-count/authorization hashes match, and the harness remains `a3fedbbd…`. This row supersedes the prior same-code-bytes clause only for the disclosed release.py/audit.py changes, scopes A§7.4(3)'s timing to the replacement receipt, and preserves the signed sweep-2 dataset.py/features.py builder identity, both sweep denominators, missing flags and coverage checks. No C1 statistic is authorized before this row; the later formal read remains one-time under the existing release and analysis rules. |
```

## 5. Later authorized rate-analysis plan (no run)

- Keep sweep 1 and sweep 2 as separate denominators; report seven-primary-node and all-eight-node pooled rows.
- Preserve the chain receipt's per-campaign eligibility unchanged; missing campaigns are never imputed.
- Report FK/MK, delta variants, Z, RB/RB_keep and WR with audit, label, ledger and input coverage.
- Use the existing label seeds 7001–7005 and evaluation seeds 7006–7011 only after the formal release/read authority.
- Compute the rate analysis once from the accepted side-branch pin; no retry or alternate denominator after outcomes are seen.
