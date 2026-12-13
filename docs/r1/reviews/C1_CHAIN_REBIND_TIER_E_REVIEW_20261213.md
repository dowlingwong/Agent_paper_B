# C1 chain rebind — tier-E review (R1-C1-CHAIN-REBIND)

**Reviewer.** Coordinator-side tier-E reviewer (Claude). I did not write any part of the package.
**Date.** 13 Dec 2026. **Published main read.** `99abe5f2c309c5a2f41f7604e8aff69c9e60ed0a`.

**Under review.**

| Item | Commit or SHA-256 |
|---|---|
| Delivery report | `origin/coord/local` `98ebf7869` (`reports/20261213-14-c1-rebind-row-final.md`) |
| Package branch tip | `local-20261213-14-c1-rebind-row-final` @ `d9a53c8be68d7b4e0a2a5710fdc5b2bd2ae1f89b` |
| Draft `docs/r1/proposals/C1_CHAIN_REBIND_DRAFT_20261213.md` | `7adf0b23378c27c919c8bc8cf04b375c93c8b07c75eb9bdadcf469caf10607c0` (reproduced) |
| Delivered row (UTF-8, no newline) | `3c43420f1af3af964ee7866e368610971725d79589190e29fd598e321d59d153` (reproduced) |
| Execution pin | `63824c96380b4771e7bde3bff45a56aa063539bb` |
| Receipt commit (Compute) | `c980cde0656e9fe099ec0542c5c07ab314167a4a`; report `origin/coord/compute` `711b070a2` |
| Background | `origin/coord/local` reports -03 (`fbef1f86`/`a265da96`) and -11 (`8ec46e23`) |

Scope rules followed: no test label, sealed or evaluation data, credential, host access or server run.
Only repository objects, code and values-free receipts were read. Nothing was deleted.

## Verdict

**CHANGES REQUIRED to the row text only.** The evidence is sound. The dependency comparison is complete. All
hashes reproduce from git objects. The replacement receipt is like-for-like with attempt-06 under a
normalization that the signed `c1_rates.py` itself applies. The focused tests pass. The delivered row,
however, misses three things the governing execution plan requires of this row (B1, B2). §6 gives a
corrected row; with that text the package is **ACCEPTED** for author signature.

## 1. Dependency comparison (check 1)

- **Completeness.** `c1_rates._code_bindings()` at the pin (`r1/c3/c1_rates.py:160-164`) lists exactly ten
  files: `c1_rates`, `audit`, `dataset`, `features`, `release`, `sweep1_compat`, `sweep2_batch`, `gate`,
  `arms` and `p3_split`. `dependency_comparison.json` covers all ten.
- **Hashes.** I recomputed every SHA-256 with `git show <commit>:r1/c3/<f>.py | shasum -a 256` at the signed
  chain checkout `3c5d3597`, the pin `63824c96`, base `9e44891c`, the test-row commit `70ba7fce` and main
  `99abe5f2`. All values match the JSON, the draft and the row. The runner `r1/scripts/c1_chain_check_run.py`
  is `5351b941…` at both `3c5d3597` and the pin and is absent on main. The runner and its test are restored
  byte-identically.
- **Pin compared with the test-row commit `70ba7fce`.** Nine of the ten dependencies are identical. Only
  `dataset.py` differs: it is restored to the signed `30a195e2…`, while main has `60e8ac92…`. The eleven
  supersession-pinned files are identical across `70ba7fce`, the pin and main: the 8 G5 code pins
  including `release.py`, plus `a4_contract.py`, `a4_freeze.py` and `release_prerequisites.py`.
- **`audit.py` (`31feb07a…` → `efab80b2…`).** It is genuinely outside the C1 path. The diff touches only
  `worker_runtime`, adding the bounded probe retry. `c1_rates` calls only `audit._verify_replay`
  (`c1_rates.py:318,325`). `worker_runtime` is called only from audit's own run path (`audit.py:364`), not
  from `_verify_replay`, `c1_rates`, the runner, `dataset`, `features` or `release`. The package therefore
  departs from plan §4.3's suggestion to restore `31feb07a` "if it imports cleanly". This is disclosed and
  harmless.
- **`release.py` (`5b5f6d4f…` → `df803881…`).** It is **on** the formal rate path, not outside it.
  `_t0_test_release_state` calls `release.author_rows`/`release_row`, and `_load_partitions` calls
  `release.open_partition`. The package discloses this correctly: the row supersedes the clause for
  `release.py` by name. Two facts strengthen the justification, though the draft does not state them:
  (a) `df803881…` is byte-identical to `release.py` at `7afb2cfcb`, the release-code commit bound by
  `R1-S2-LABELS-TEST-RELEASE`, so C1 reads the partitions with the very code that wrote them; (b) the
  diff in `open_partition` adds checks only (`release_row(..., expected=receipt)` and
  `check_prerequisite_proof`). The partition assignment and row return logic are unchanged.
- **Transitive modules.** On the read path, `release.py` imports `release_prerequisites`, `a4_freeze`
  (which imports `a4_contract`) and `p3_split`. These are not in the ten-file map. The commit binding
  fixes them, and they equal the test-row commit and main. Restored `dataset.py` lacks
  `decode_g5_proposal` and the `p4_plan_additions` parameter. Only Track-P/P4 scripts use them, never the
  C1 path. This confirms the draft's instruction never to merge the side branch into main.

## 2. Like-for-like receipt (check 2)

I compared attempt-06 (`origin/main`, `c96994c6…`, reproduced) and attempt-02 (`c980cde06`,
`0915d386…`, reproduced) independently in Python:

- Identical top-level key sets. `schema`, `pass` (true), `mode` (`exact`), both read attestations (false),
  `code_sha256` (`b74551a4…`), `amendment_sha256`, all 576 `campaigns` entries and `counts` (576 passed,
  10,011 proposals, 963 kept, all failure counters 0) are equal.
- `code_bindings` differ only in `audit` and `release`, to the pin's hashes. All ten match the pin.
- `input_bindings` differ only in `sweep1.ledger_git_bindings[*].commit`: all 288 entries change from
  `3522e59bf52e738c92981a1ffde67527059f071b` to `63824c96…`. All 288 `blob_sha1` and `sha256` values are
  identical. `binding_sha256` (`d17f4d22…`), `sweep2` and every other sweep-1 key are identical. After
  normalizing those two fields, the receipts are **exactly equal**.
- **The normalization is legitimate.** `_bind_sweep1_ledger_blobs` records the executing checkout's `HEAD`
  as `commit`, so a different checkout must produce a different value. The signed unit already tolerates
  it at analyze time: `_source_bindings_match` (`c1_rates.py:701-721`) ignores `commit` but requires an
  identical campaign set, `blob_sha1` and `sha256`. The -11 handoff had already corrected plan §4.3's
  literal "identical `input_bindings`" to this allowance. The row discloses it.
- The run records are equal apart from the output paths and the `SHA256SUMS` digest, which follow from the
  new receipt. Tables, train/dev receipts, the binding, runner and `c1_rates` hashes are the same, and
  `return_code` is 0. The PLAN digests `4548bd06…` (at `13697601`) and `99341e1b…` (at `40f1ad9f` and the
  pin) reproduce, with 115 lines added and none deleted.
- Compute disclosed one stderr line, `fatal: not a git repository`, from the archived sweep-1 builder's
  `git_head`. It is inert: the field enters neither binding map.

## 3. Row text (check 3)

| Requirement | Delivered row |
|---|---|
| No placeholder | Pass (no `<…>`, TBD or pending) |
| Binds side-branch commit, code map, receipt hash | Pass. The pin, harness, runner, binding, receipt commit and three receipt digests are bound, and all ten code hashes match the pin |
| "Same code bytes" superseded narrowly | Pass: "only for release.py and audit.py at these hashes"; builder identity under A§7.4(4) kept |
| Both sweep denominators | Pass ("Retain both sweep denominators, missing flags and coverage checks") |
| Per-campaign eligibility | **Missing.** It appears only in draft §5, which the author does not sign (B2) |
| Computed once from the accepted pin, no retry | **Incomplete.** The row says "remains one-time", but not *from which checkout* and not "no retry". "No change to … retry … authority" is ambiguous (B2) |
| Timing exception | Pass. Attempt-06 stays the pre-signing check, and the exception is explicitly scoped to attempt-02 |

## 4. Plan §2 main-eligibility condition (check 4)

Plan §2 states: "A later main is eligible only when the pinned files and the ten C1 chain dependencies are
unchanged from the test-row commit … Remedy A … its new author CONFIRM row must therefore explicitly
supersede or scope this unchanged-dependency condition for that new C1 checkout. Until such a row exists,
the condition stands." Plan §4.3 A repeats this: the row must scope "plan §2's unchanged-dependency rule
to gate/main checkouts". **The delivered row never mentions plan §2.** The pin fails that condition on
`dataset.py`, and §2 also requires a published-main checkout. Binding the execution tree implies the
exception but does not state it, contrary to what the plan requires (**B1**).

## 5. Can C1 run before the signature or differently from the preregistration? (check 5)

- **The code does not enforce the signature.** `c1_rates analyze` checks the T0 test-release row, the ten
  code hashes, the receipt hash, the attestations and recomputed campaigns. It does not check for an
  `R1-C1-CHAIN-REBIND` row. Today, on the Compute host, `analyze --mode full` at the pin with the attempt-02
  receipt would pass every code guard. The barrier is procedural only (the card or dispatch). The dispatch
  card must therefore verify that the signed row is on published main and record that main commit in the
  run record (N1).
- **The §4.3 dry run was skipped.** Plan §4.3 A requires "a values-free side-branch dry run of reading-mode
  `release_row` and `check_prerequisite_proof` up to, but not including, partition rows" before the new
  chain check. Neither the handoff nor the Compute report records one. I traced the code and found no
  pin-specific STOP:
  - `check_prerequisite_proof` binds chain code at the receipt's `release_commit`, not at `HEAD`.
  - `70ba7fce` and `7afb2cfcb` are ancestors of the pin.
  - `release_pin_allowed`/`check_supersession` compare only the eleven pinned files and PLAN rows, which
    are unchanged.
  - `_published_clean`, which pins `dataset.py`, is used only by the release writer.

  Without host receipts this cannot be confirmed. The rate read is one-time, so a pre-read STOP would
  waste it. The corrected row makes the dry run a dispatch precondition (part of B2).
- **The read-plan binding is stale.** Plan §4.1's binding still names attempt-06. `analyze` would refuse it
  at the pin because the code bindings differ, so this fails closed. The dispatch binding must cite
  `docs/r1/reports/c1_chain_rebind_20261213/attempt-02/chain_check.json` `0915d386…` (N2).
- **Other checks.** The fetch requirements stand: the C1 checkout needs `origin/main` and
  `origin/c1-chain-checkout-20261210`, because the test receipts' sealed proof re-validates attempt-06
  against `3c5d3597`. No scientific population, denominator, seed or threshold changes: seeds are fixed in
  `c1_rates.py`, and the evaluation seeds 7006–7010 in draft §5 match the earlier review's correction.

## 6. Findings and corrected row

**Blocking (row text):**
- **B1.** Explicitly supersede or scope the plan §2 unchanged-dependency condition for the C1 checkout.
- **B2.** State in the row itself:
  - per-campaign eligibility is preserved;
  - the dry-run precondition;
  - the rates are computed once, at the pin, with the attempt-02 receipt, with no retry, alternate
    checkout or alternate denominator.

**Non-blocking (dispatch card):**
- **N1.** Verify that the signed row is on published main before `analyze`, because the code does not.
- **N2.** Bind attempt-02, not the attempt-06 named in plan §4.1.
- **N3.** Never merge the side branch: it breaks the P4/Track-P `dataset` API.

**Corrected row.** The text below is the delivered row (`3c43420f…`) with one inserted passage placed
immediately before " No change to release, retry or gate authority." It is UTF-8 without a trailing
newline, sha256 `820cf9fda7b347e88ca3b1f55aa3481ac96bd6001798bc181402fe55cb91e79e`. Local should adopt it,
or equivalent wording, and re-hash it.

```text
| R1-C1-CHAIN-REBIND | Under R1-POSTFREEZE-C1-UNIT5-CONFIRM adopt remedy A for C1 only. Bind the execution tree `local-20261213-03-c1-chain-rebind` at `63824c96380b4771e7bde3bff45a56aa063539bb`, harness `a3fedbbd44309b3fdf99d853ad841b9ec2c299e2`, runner `r1/scripts/c1_chain_check_run.py` sha256 `5351b9413c960baa95a5014c7403912c463ad5c3a3d3bdf49fcdb9bb3e43d33d` and `binding-r9.json` sha256 `d17f4d22d1ef57aa903f6d0617b04b6a29b94b4071a62b02a4a8eaefbaf5092f`. Bind the replacement receipt at commit `c980cde0656e9fe099ec0542c5c07ab314167a4a` under `docs/r1/reports/c1_chain_rebind_20261213/attempt-02/`: `chain_check.json` sha256 `0915d3867a663251e4425a56719f228465707b3ba76f876085a8e8b3bed7aa5e`, `run_record.json` sha256 `df607e01db6ea6aaacf489af0db1701ed703c482ed31edb634d991d919a03120`, `SHA256SUMS` sha256 `38d08f6ab055656a8d024b56e67ba80e691f15999c522e43df7f491daae6ac23`. Attempt-06 remains the original pre-signing and pre-release check under A§7.4(3) and R1-POSTFREEZE-READS-CHOICES (A§12 item 8). For the replacement only, explicitly accept the timing exception to A§7.4(3) and A§8 unit 5. Attempt-02 ran after the T0 test release and before this decision and any C1 statistic. Its exact label-free check passed, 576/576 campaigns, 10,011 proposals, 963 kept, neither label nor evaluation values read. Code SHA-256 under `r1/c3/` — arms.py `4af42c4330e6c9d2ae727c40afa75e13b94786bfa16811b5a8d2344c3b3c8254`, audit.py `efab80b206ad34329d6160f07d2a51df7beb880686e2794cbee2a3d53209e286`, c1_rates.py `b74551a42d6d86629a9bd148827b123ce83ab6951965a49c814868e5780f58d3`, dataset.py `30a195e2951ee6b842d54268eec097df625ce00df916e5a3cac162856a0eaff1`, features.py `61309a3b834e8a0902dfcbda904b43cea4ba40790bd0b4dfca69d4e96dc9be33`, gate.py `a3f7d002b54829c1fa40b7b18a1e2f4c5327749f20ae3ab7e0751b68c009cf23`, p3_split.py `fd3e436af4729b3588bb3ae4a9b249f74b7eec734293cf2f7b578241b0be2207`, release.py `df803881ab972989aa22b0742e9c9cf8e0464af65fefb4bdc4bb2014ee1235fc`, sweep1_compat.py `5c122fdf4199d8d34d8bd77b2451ae6565bfc969cd8eecfc43c5cb7752ed1284`, sweep2_batch.py `8a7e47a843ff2e55525a21c4aca13c28f726d0cd3f99a33f69ac3056b06a8eca`. The prior same-code-bytes clause is superseded only for release.py and audit.py at these hashes. All other code bindings and the signed sweep-2 builder identity under A§7.4(4) remain fixed. Relative to attempt-06 only the sweep-1 ledger Git HEAD changes in input bindings, from `3522e59bf52e738c92981a1ffde67527059f071b` to `63824c96380b4771e7bde3bff45a56aa063539bb`, with all 288 blob IDs, ledger hashes and index/classification paths unchanged. Consumed published PLAN sha256 changed from `4548bd06fd6a870612695b0f20b71f758f7c7271149e2c0f9aa47816b439f0ca` to `99341e1b7452f4c892d303b18bebb2ed60093c60954206e6b793605c3373e945` by additions only, preserving R1-SWEEP1-CLASSIFY. Retain both sweep denominators, missing flags and coverage checks. For the C1 checkout only, this row supersedes the unchanged-dependency condition of §2 of `docs/r1/proposals/C3_GATE_C1_READ_EXECUTION_PLAN_20261212.md`: C1 runs from a clean detached checkout at `63824c96380b4771e7bde3bff45a56aa063539bb`, whose eleven supersession-pinned files and nine of the ten C1 dependencies equal those at the test-row commit `70ba7fcee49eb864c6e2a22463c60bade2f50821`, dataset.py alone differing as the restored signed bytes above; that condition still governs gate and main checkouts, and main remains ineligible for C1. Preserve the replacement receipt's per-campaign eligibility unchanged (576 campaigns, all passing); missing campaigns are never imputed. Before dispatch, a values-free dry run at that checkout of reading-mode `release_row` and `check_prerequisite_proof` for the sweep-1 and sweep-2 test receipts, stopping before any partition row is opened, must pass. C1 rates are computed once, by `c1_rates analyze --mode full` at that pin with the attempt-02 receipt; no retry, alternate checkout or alternate denominator follows any outcome. No change to release, retry or gate authority. The formal C1 read remains one-time and requires this signed row, the applicable gate and release/read authority and a separate dispatch. |
```

## 7. Tests

In the scratch worktree `~/.paperb-coordinator/rev-c1-20261213`, a clean detached checkout at the pin `63824c96`, I ran
`AR_HARNESS_ROOT=~/.paperb-coordinator/harnessa3` (harness `a3fedbbd`), with a fresh `TMPDIR` and
`python3.11 -B -m pytest -q -p no:cacheprovider -rs r1/tests/test_c3_c1_rates.py r1/tests/test_c1_chain_check_run.py r1/tests/test_c3_dataset.py`.
Result: **84 passed, 0 skipped, 0 failed** in 10.3 s, and the tree stayed clean. This matches the delivered `focused.log`.
The `pilot data` skipif in `test_c3_dataset.py` did not trigger. Without `AR_HARNESS_ROOT`, one dataset test fails
because the historical harness object `411c6054` is unavailable. That failure comes from the environment, not the code.
