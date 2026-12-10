# C1 unit 5 (`r1/c3/c1_rates.py`) — independent tier-E review (Claude), 10 December 2026

Code-Commit: d23cbb2a1a906af4f5e5b4b9fbff27365536e062
Verdict: ACCEPTED WITH CONDITIONS

## Scope

- Delivery branch `local-20261210-02-c1-unit5`, remote tip `d23cbb2a1a906af4f5e5b4b9fbff27365536e062` (reviewed
  from a fresh clone; detached checkout byte-identical to the remote tip). Base `origin/main` @
  `f09d73f19b1470de4467d15b4cf90609a0993201` is an ancestor. The base→tip delta adds two files only:
  `r1/c3/c1_rates.py` (sha256 `9ca9dc66b62d57d24099f1e5dd410045f72b133e53812a9182805a954289acaf`, 1,381 lines) and
  `r1/tests/test_c3_c1_rates.py` (sha256 `1403a58520dc41273bff0325e50b20358c71f353f38953d9437c7d528f385bc0`).
- Task card `tasks/local/20261210-02-c1-unit5.md` on `coord/coordinator`.
- Governing text on `main` @ `f09d73f1`: the frozen post-freeze amendment
  `docs/r1/authorizations/C3_SWEEP2_PREREG_AMENDMENT_POSTFREEZE_20261123.md` (sha256 `ef35a349…8a51`, re-hashed),
  A§2, A§7.1–A§7.4, A§8 unit 5, A§12 items 1–10, 14, 22, A§13; `docs/r1/PLAN.md` §10 rows R1-SUBMISSION-MIN (line 1493),
  R1-POSTFREEZE-READS (1509), R1-POSTFREEZE-READS-CHOICES (1511), R1-STEP-ORDER (1632), R1-A4-DECISIONS (1994).
- Worker reviews read (not relied on): `review-20261210-02-c1-unit5` @ `297b56d7` (initial review, re-reviews R2/R3),
  `review-20261210-02-c1-unit5-r2` @ `b5323870` (R4–R7, final "ACCEPTED" after matched full suite). There is no remote
  branch `review-20261210-02-c1-unit5-final`; its R5–R7 commits are on `-r2`.
- No credential file, label block, evaluation block, partition file, run log or ledger was opened. The only release
  artefact read was the committed train/dev receipt copy `RECEIPT_sweep2_traindev_v2.json` (metadata; field
  `release_commit` only). All code executed was the unit's tests, synthetic fixtures and the scripts listed below.

## Verdict in one paragraph

The unit computes the declared C1 rates, denominators, secondaries, record bias, wasted-run share, aggregation and
intervals and adds no analysis choice that changes a headline number. The chain-check mode reads tables, ledgers and
receipt metadata only, writes campaign ids, counts, statuses, failure codes and sha256s, and fails closed. Release
guarding is sound: full mode needs a valid `R1-S2-LABELS-TEST-RELEASE` row through `release.release_row` (the same
check behind `release.test_released`), and partial mode is refused unless the canonical parser and a stricter
whole-PLAN scan both find no candidate; I could not fool it with fenced, commented, HTML-block or malformed text
(600,000 differential fuzz cases, 0 misses). It does not touch `release.py`, `arms_freeze.py` or any
`G5_TAILS_CODE_PINS` file. **One operational blocker none of the worker reviews caught:** as A§7.4 (4) requires, the
sweep-2 replay refuses unless the in-tree `r1/c3/dataset.py` is byte-identical to the receipt's release-code commit
`a9d8ff5e`. `main`'s `dataset.py` (and so the reviewed tree's) is not, so the chain check **cannot run on `main`'s
tree as it is** (verified: `C1Refusal: sweep2: dataset.py differs from the receipt's release-code commit`). This is the
code doing what the amendment says, not a defect. It does mean the chain-check run needs a dedicated, committed run
checkout (condition C1 below).

## 1. Declared rates, denominators, intervals, coverage

| Declared (amendment) | Implementation | Result |
|---|---|---|
| A ⊂ P: no no-ops (`arms.is_noop`), no within-campaign duplicates (`arms.is_duplicate`) (A§7.4, lines 458–462) | `prepare_audit_values` `audited` set (`c1_rates.py:829`); `compute_source` skips noop/duplicate (`:969–970`) | ✓ |
| No weights, no PRE-DUP exclusion; other decisions counted, in neither FK nor MK (A§7.4, A§12 item 6) | plain integer counts; `other_decisions` counted (`:964–965`), only `kept`/`discarded` branches enter FK/MK (`:979–991`) | ✓ |
| FK = #{kept, Δ^aud ≤ 0}/#{kept} (A§7.4 1.; item 7) | `fk_num += delta <= 0.0`, `fk_den` over kept p ∈ A (`:979–981`) | ✓ |
| MK = #{discarded, Δ^aud > 0}/#{discarded} (A§7.4 2.) | `:988–991` | ✓ |
| Kept duplicates counted and reported | `coverage.kept_duplicates`/`kept_noops` (`:966–968`) | ✓ |
| Δ^aud = (Δ_label + Δ_evaluation)/2 full; Δ_label partial (A§7.3) | `:868–874` | ✓ |
| Refuse incomplete rows: `k_label`≠5, non-`audit` kind on audited, `divergent_seeds`, `k_evaluation`≠5 (A§7.3) | `_validate_audit_label`/`_validate_audit_evaluation` (`:780–822`); schema matches the evidence writer at both sweeps' code (`audit.py:1043–1049`; same at `ab79b4ce`) | ✓ |
| Ten-seed identity vs `audit.paired`, stated tolerance (A§7.3, A§8) | `IDENTITY_REL_TOL = IDENTITY_ABS_TOL = 1e-12` (`:103–104`); test `:102` | ✓ |
| RB = mean over campaigns of B_c, B_c = Σ_{K_c}(Δ̂ − Δ^aud)/σ_node, 0 without keep; chain-failed campaigns get no B_c (A§7.4 3.; items 3, 8) | `rb_denom += 1` per chain-eligible campaign in the population (`:957–958`); `rb_sum` only if eligible (`:986–987`); σ from pinned source, checked equal to each row's `sigma_node` (`_noise`) | ✓ |
| Secondary per-keep RB over kept p ∈ A | `rb_keep_*` over all kept p ∈ A (`:984–985`) | ✓ (literal reading) |
| WR = Σ W_c / Σ R_c via `features.row_worker_runs`; wasted = table no-op/duplicate or invalid (`skipped` or no parsed metric); all instances in both modes (A§7.4 4.; item 4) | `_wasted_runs` (`:891–908`); added for every campaign before the population filter (`:944–950`) | ✓ |
| FK_δ (Δ < δ_n), MK_δ (Δ ≥ δ_n), Z = #{|Δ| < δ_n}/#A; δ_n unscaled from the pinned noise source (A§7.4 secondaries; A§7.3) | `:977–991`; `NOISE_SHA256 = 3d12ce05…4310` checked (`_noise`) | ✓ |
| Per node and sweep, both modes; wdbc own row; pooled = ratio of summed counts, RB mean over all campaigns, WR ratio of runs; seven primary + eight-node beside (A§7.4 Aggregation; item 2) | `summarize_source` (`:1047–1074`): per node, `primary_seven`, `all_eight` | ✓ |
| Intervals: per sweep, PCG64(20261108), 2,000 resamples, nodes sorted, one `integers(0,n,(2000,n))` per node over sorted instances, instance carries both campaigns; all statistics from the same draws; two-sided 95 % linear percentile; zero-denominator resamples dropped and counted (A§7.4 Intervals; items 9, 14) | `_bootstrap` (`:1012–1024`), `_interval` (`:999–1009`), pooled draws summed per resample (`_cell`) | ✓ |
| Full: all instances, seeds 7001–7010, only receipted partitions via `open_partition` with pinned receipt sha; never a raw block or evidence directory; refuse unless T0 test release (A§7.2) | `_partition_dir` refuses `RAW_NAMES` and evidence roots before any read and calls `guard_raw_label_path(tier="T0")` (`:1077–1086`); `_load_partitions` checks the pinned receipt sha before `open_partition` and binds `inputs.proposals_sha256` to the table (`:1089–1128`) | ✓ |

No extra analysis choice affects a declared number. Two implementation readings need disclosure (N1, N2).

## 2. Chain-check mode: label-free, fail-closed, output format

- Inputs: `load_source` (`:559–595`) reads `build.json`, the table (rows carrying any of `TABLE_VALUE_KEYS` are
  refused, `:449–451`), the sweep index, the classification, the root ledgers and, for sweep 2, the train/dev receipt
  JSON as metadata (to pin the replay builder). No partition file is opened. The replays (`audit._verify_replay`,
  `sweep2_batch.verify`, `sweep1_compat.rebuild_v2_table`) read ledgers and manifests only. Ledger metrics are the
  default loop's logged values, which A§7.4 (3) names as the check's inputs ("reads tables and ledgers only").
- Checks (`chain_check_campaign`, `:598–636`): every pre-keep proposal has incumbent r_c; consecutive keeps chain
  `incumbent_hash`→`candidate_hash` and `current_best_before`→`metric`; Δ̂ = metric − current_best_before by exact
  float equality; a kept no-op or duplicate fails. Failures are counted, never raised. A§12 item 8 / R1-POSTFREEZE-READS-
  CHOICES: exact at signing ✓.
- Output (`build_chain_receipt`, `:639–683`): per campaign only `campaign_id`, `proposal_count`, `kept_count`,
  `status`, `failures`; totals and failure-code counts; code, amendment and input sha256s. This matches A§7.4 (3)
  ("campaign ids and counts, no values"). The schema is closed both ways: the loader refuses extra keys, including a
  smuggled `metric` field (my tamper test). Exit codes: 0 pass, 2 valid receipt with failures, 1 refusal with no file
  written; the output directory must not exist (`_write_outputs`).

## 3. Release guarding

- Full mode: `_t0_test_release_state` (`:1213–1244`) returns `released` only if the whole-PLAN presence scan counts
  exactly 1, `release.author_rows` gives exactly 1 candidate, and `release.release_row("T0","test")` passes. This is
  stricter than `release.test_released` (A§7.2's wording), never weaker. The test partitions are then opened by
  `release.open_partition`, which calls `release_row` again with release.py's own root. That is an independent second
  guard.
- Partial mode: `absent` only when presence = 0 **and** canonical = 0. A canonical/presence mismatch refuses
  (`:1232–1234`).
- Canonical parser: the row ids come from `release.author_rows` and `release.ROWS`. The scanner `_release_row_presence`
  (`:1153–1210`) uses the same state-machine order: HTML block, raw fence, per-line comment removal, indent, HTML tag.
- My own tests against the tip, with synthetic PLAN text only:
  - Differential fuzz, `author_rows` vs the scanner: 200,000 random-fragment PLANs plus 600,000 skeleton-mutation
    PLANs (fences of both kinds, unclosed fences, single- and multi-line comments, comment-prefixed fences and
    separators, HTML blocks, indented rows, bold/backtick ids, malformed and wrong-width rows, rows outside §10). In
    0 cases did the canonical count exceed the presence count, and canonical = presence in about 67 % of
    skeleton cases. So `absent` can never hide a canonically present row.
  - Directed cases: a fenced-only, tilde-fenced, multi-line-commented or `<details>`-wrapped row gives `absent`. A
    valid row with a fenced duplicate gives `released`. Two valid rows, or a malformed candidate outside §10, give a
    refusal. With `release_row` raising, every present form is refused. A row hidden by an unclosed fence or comment,
    or an id with a suffix or zero-width character, gives `absent`. In each such case `release.author_rows`, and so
    release.py itself, cannot see a release either, so the result agrees with the release authority.
  - The worker findings M1 (and M1-R4, M1-R5: comment normalization and fence ordering), M2 (first-keep incumbent),
    M3 (sweep-1 remap and ledger blob binding) and M4 (receipt recomputation) are fixed at this tip. The direct
    mismatch regression is `test_c3_c1_rates.py:501`.

## 4. Sweep-1 ledger binding and chain receipts

- Sweep 1: the sealed table must carry `commit == sweep1_compat.V2_BUILDER_COMMIT` (`:563–565`). The index and
  classification must be the ones `build.json` pins, by path and sha256 (`_index_binding`). The classification remap
  is applied as `dataset.sweep_sources` does. Every active ledger is bound to a clean regular blob at HEAD before any
  row is read (`_bind_sweep1_ledger_blobs`, `:395–437`). Replay goes through `sweep1_compat.rebuild_v2_table`
  (`_verify_replay`, `:312–330`). The ledger count must equal instances × nodes per mode. ✓ A§7.4 (4).
- Sweep 2: `_assert_sweep2_builder` (`:273–289`) compares in-tree `dataset.py` and `features.py` with
  `git show <receipt.release_commit>:…`, then runs `sweep2_batch.verify` and the in-tree replay. ✓ A§7.4 (4). See C1
  for the consequence.
- The table is checked against the root ledgers field by field (decision, Δ̂, current_best_before, metric;
  `_bind_table_to_ledgers`).
- Tampered receipts: `_load_chain_receipt` (`:709–775`) refuses a wrong sha, different `c1_rates.py` bytes, different
  dependency code sha256s, another amendment, non-`exact` mode, a false attestation, extra or missing keys, changed
  input bindings (a later HEAD is allowed only with identical sweep-1 blob and sha256), and any campaign item, `pass`
  or count that differs from a full recomputation. I confirmed code-sha, dependency-binding, ledger-sha, mode,
  extra-key, smuggled-field, dropped-campaign and binding-sha tampering with my own script. The untampered receipt is
  accepted. RB eligibility comes from the recomputed statuses, which must equal the committed ones.

## 5. Frozen files untouched

`release.py` sha256 `5b5f6d4f…b993` at the tip equals `main`'s. `gate.py`, `gate_input_builder.py`, `labels.py`,
`arms_freeze.py`, `arms_constants.py`, `train/sft_data.py` and `fold_analysis.py` have the same blobs as `main`. The
delta has two added files and no modification.

## 6. Tests

- Focused: `python -m pytest -q -p no:cacheprovider r1/tests/test_c3_c1_rates.py` (Anaconda Python 3.11.5) gave
  **73 passed** at the tip. It also gave 73 passed in a scratch tree with `dataset.py` replaced by `a9d8ff5e`'s bytes
  (C1).
- Full suite, matched (`-p no:cacheprovider --continue-on-collection-errors`, fresh TMPDIR, same interpreter): base
  `f09d73f1` vs tip `d23cbb2a`, run by me, concurrently.
  Base: **126 failed, 3815 passed, 196 skipped, 185 errors** (rc 1). Tip: **125 failed, 3889 passed, 196 skipped, 185
  errors** (rc 1). Unique FAILED/ERROR ids: 311 at base, 310 at tip. **New at tip: 0.** One id fails only at base,
  `r1/tests/test_t1_tasl_g1b.py::test_seal_assemble_summarise`. That is an unrelated module, and the base and tip runs
  were concurrent, so I treat it as flaky. No id from `test_c3_c1_rates.py` fails. The tip has 74 more passes: the 73
  C1 tests plus that one flipped test.
- The worker claim (R7 addendum): base 134 failed / 3807 passed / 196 skipped / 185 errors, tip the same plus 73
  passes, 0 new IDs.
  My absolute counts differ from the worker's (134/185 there, 126/185 here) because the environment differs (a fresh
  clone, no local untracked inputs). The conclusion the worker drew is the same: zero new failures at the tip.

## Findings

### MAJOR (operational; condition, not a code defect) C1: the chain check cannot run on `main`'s tree

`_assert_sweep2_builder` (`c1_rates.py:273–289`) refuses because the in-tree `r1/c3/dataset.py` (sha256
`60e8ac92…e3dd`, blob `66a6536b`, changed after `a9d8ff5e` by the P.4/G.5 commits `a9bcd053…0d9d07c6`) differs from
the sweep-2 train/dev receipt's `release_commit` `a9d8ff5e6964ae25730b266d854927d85dc99c94` (sha256
`30a195e2951ee6b842d54268eec097df625ce00df916e5a3cac162856a0eaff1`, blob `c9506d48`). `features.py` is identical.
A§7.4 (4) requires exactly this refusal. As things stand, a chain-check run at `main` or at this tip exits 1 with no
receipt, so the A§7.4 (3) output cannot be committed before the release row. **Condition:** Compute runs chain-check
(and later `analyze`, because `code_bindings` must match the receipt) from one committed run checkout in which:
`r1/c3/dataset.py` = `a9d8ff5e`'s bytes; `c1_rates.py` = `9ca9dc66…`; `release.py` = `5b5f6d4f…` (A4 recheck); and
every other file = `main`'s. Nothing else in the C1 path needs the newer `dataset.py`: the post-`a9d8ff5e` additions are
used only by P.4/G.5 paths and their tests, and the focused suite passes in such a tree. One real production-path
chain-check run on the host must succeed before the receipt is relied on. The CONFIRM row should name this
arrangement, so that no one later "fixes" it by editing the comparison.

### MINOR C2: chain-check does not bind the tables to A§7.1's pins

In chain-check mode the sweep-2 receipt is used only for `release_commit`. Its `inputs.proposals_sha256` and the
A§7.1 table pins (`b713c423…7c4` sweep 1, `379b17ca…9d7` sweep 2) are not compared with the table. `analyze` does bind
the table to the receipts (`:1108–1110`), and its input-binding equality would then refuse a mismatched chain receipt.
That refusal would come after the release row, when a valid re-run of the chain check is no longer possible.
**Condition:** the chain-check run record checks `input_bindings.<source>.table_proposals_sha256` against A§7.1 and
the sweep-2 `traindev_receipt_sha256` against `de95b218…d2d9c` before the receipt is committed.

### MINOR C3: the partial-mode guard is a free-text attestation

`run_analysis` (`:1250–1252`) accepts any non-empty `--assembly-fallback` string. Dropping the date guard follows
R1-STEP-ORDER (1)/(2)(d), which withdrew the dated fallback of R1-POSTFREEZE-READS(-CHOICES). It supersedes the
A§7.2/A§8 "refuse before 2027-01-04T12:00Z" test. The remaining guard (row provably absent) is sound. Running partial
mode early would compute a C1 statistic, though, and close item 8's window for a tolerance switch.
**Condition:** partial mode is run only when the submission version is assembled without the T0 test row, as
R1-STEP-ORDER (2)(d) says. The CONFIRM row says so.

### NIT N1: an extra chain-check part

`first_keep_incumbent_mismatch` (`:616–617`) checks the first keep's incumbent against r_c. A§7.4 (3) literally lists
only proposals *before* the first keep. The extra check is label-free and is fixed before any value is read. It is
what the telescoping claim "Σ Δ̂ = recorded metric(final) − metric(r_c)" needs. Disclose it in the C1 report as part
of the implemented check.

### NIT N2: the partial-mode bootstrap draws over all instances

The bootstrap draws over all instances of a node (`:1012–1024`). In partial mode, test instances add only WR, and zeros
to the other rates' numerators and denominators. Full mode is unaffected (all instances selected). If partial is ever
run, disclose this.

### NIT N3: the unit does not self-check its binding

`AMENDMENT_PATH` (`:95`) is unused. The unit neither re-hashes the committed amendment nor checks A§13 or a CONFIRM row
for its own sha256. The A§12 item 22 rule "a unit bound by neither is not run" therefore rests on the run record. It is
not enforced in code.

### NIT N4: exact mode only

The receipt loader accepts only `mode: "exact"`. If exact equality leaves campaigns out and the author switches to a
tolerance (R1-POSTFREEZE-READS-CHOICES), that needs a code change, a re-review and a new CONFIRM row before any C1
statistic is computed.

## Units 3 and 4

`r1/c3/descriptive_rows.py` and `r1/c3/dispersion_estimate.py` do not exist on the tip or on `main`. A§13 still shows
all three unit 3–5 fields pending. Under A§12 item 22, unless they are bound before the test release row, (a)–(d)'s
unit-3/4 items are listed as omissions.

## Proposed CONFIRM-type row (A§12 item 22) — Proposed row (NOT yet given by the author)

| R1-POSTFREEZE-C1-UNIT5-CONFIRM | Post-freeze amendment unit 5 `r1/c3/c1_rates.py` @ `d23cbb2a1a906af4f5e5b4b9fbff27365536e062`, sha256 `9ca9dc66b62d57d24099f1e5dd410045f72b133e53812a9182805a954289acaf`, is bound under A§12 item 22 of `authorizations/C3_SWEEP2_PREREG_AMENDMENT_POSTFREEZE_20261123.md` (sha256 `ef35a3499c18cc9dcac73fc1fe96e068b6c270687ba25b22031f5d45ca958a51`) as the code of C1 (A§7, A§8 unit 5), reviewed `docs/r1/reviews/C1_UNIT5_CLAUDE_REVIEW_20261210.md` (accepted with conditions). Its label-free chain check (exact equality) runs before the T0 test release row, from a committed checkout whose `r1/c3/dataset.py` and `r1/c3/features.py` are byte-identical to the sweep-2 release-code commit `a9d8ff5e6964ae25730b266d854927d85dc99c94` (A§7.4 (4)) and whose `r1/c3/release.py` has sha256 `5b5f6d4f397765bfc997c3ef39ef2b56c698f5e5130acf7d413968cc0672b993`; its `chain_check.json` and `SHA256SUMS` (campaign ids and counts, no values) are committed with the table and receipt sha256s checked against A§7.1. The full C1 is computed once after the T0 test release row from the same code bytes; the partial mode runs only if the submission version is assembled without that row (R1-STEP-ORDER (2)(d)). |

FINAL VERDICT: ACCEPTED WITH CONDITIONS @ d23cbb2a1a906af4f5e5b4b9fbff27365536e062

---

## Addendum (10 December 2026): chain-check checkout `c1-chain-checkout-20261210`

Code-Commit: 95a1eb173c02ecabad37138526502eb8b26fe691
Verdict: NOT ACCEPTED (the checkout is prepared correctly, but `c1_rates.py` cannot pass sweep 1 on the real inputs; the earlier verdict above is withdrawn for binding)

Scope: branch `c1-chain-checkout-20261210` @ `95a1eb173c02ecabad37138526502eb8b26fe691` (commits `75931d55`, `95a1eb17`;
parent `f09d73f1`) and Local's report `coord/local` @ `dc97fae5`. I ran only synthetic code and read only receipt
metadata (`inputs.proposals_sha256`, `release_commit` of the two committed receipt copies).

### (1) Diff and (2) pins

- Against its base `f09d73f1` the branch changes five files only: `r1/c3/c1_rates.py` (added), `r1/c3/dataset.py`
  (reverted to `a9d8ff5e`), `r1/scripts/c1_chain_check_run.py` (added), `r1/tests/test_c1_chain_check_run.py`
  (added) and `r1/tests/test_c3_c1_rates.py` (added). Every other file is `f09d73f1`'s bytes.
- **`origin/main` has since moved to `13697601`.** It adds the 10 Dec (b) PLAN rows (R1-HPO-REF-STAGE-B,
  R1-A4-SUPPLEMENTARY-FREEZE), `r1/c3/d3/hpo_stage.py`, its test and HPO/A4 documents. None of these is on the C1
  code path, and the chain check compares PLAN and gate with HEAD only (`analysis_guard.require_d8_confirmation`). So
  being behind main does not block the chain check. Note, though, that "every other file is main's bytes" holds against
  the base and not against current main. `release.py` and every `G5_TAILS_CODE_PINS` file are unchanged on current
  main as well.
- The four pinned files have the stated hashes: `c1_rates.py` `9ca9dc66…`, `dataset.py` `30a195e2…` (=
  `a9d8ff5e`'s), `features.py` `61309a3b…` (identical at `a9d8ff5e` and main), `release.py` `5b5f6d4f…`. ✓

### (3) Runner

`r1/scripts/c1_chain_check_run.py` (sha256 of the branch file is in its `run_record.json` at run time) implements C2:
- It checks both A§7.1 table pins.
- It checks the sweep-2 train/dev receipt against `de95b218…` and against the binding's sha.
- It checks each receipt's `inputs.proposals_sha256` against the A§7.1 pin.

Both committed receipt copies carry exactly those `inputs.proposals_sha256` values (`b713c423…`, `379b17ca…`).
`verify_inputs` runs before `c1_rates.main`. On any mismatch it raises, the output directory is never created, and no
receipt or run record is written. It reads table bytes for hashing and receipt metadata only, never a label or value.

Small points, no change required:
- The sweep-1 receipt is checked only if the binding supplies it. Local's binding does supply it.
- A `C1Refusal` from the runner ends in a traceback (exit 1) rather than the CLI message.
- `run_record.json` does not cross-check `chain_check.json`'s own `table_proposals_sha256`. The hashes it records make
  that check easy for a reviewer.

### (4) Tests and builder check in that tree

- `r1/tests/test_c3_c1_rates.py` + `r1/tests/test_c1_chain_check_run.py`: **77 passed**.
- `c1_rates._assert_sweep2_builder(<committed sweep-2 receipt copy>, repo)` **passes** in this tree.

### MAJOR B1 (new; a defect in `c1_rates.py`, which my first review missed): sweep 1 is refused on the real inputs

`_index_binding` (`c1_rates.py:332–352`, here `:336–337` and `:348`) requires the supplied index and classification
paths to resolve to the paths written in the table's `build.json`. Sweep 1's sealed `build.json` records
(`SWEEP1_RELEASE_DIAGNOSIS_20261122.md` lines 58–64):
- `classification.path` =
  `/ceph/srv/dwong/paperb/b2-ab79b4ce-20261119T002306Z/paper/results/r1/evidence/C3_sweep_classification_20261028.json`;
- a **relative** `sweep_index.path`, which `Path(...).resolve()` resolves against the process CWD.

The sweep-1 replay that A§7.4 (4) requires runs `sweep1_compat.rebuild_v2_table`, and the `ab79b4ce` builder inside it
requires the index and classification to lie **inside the supplied paper root** (`ab79b4ce:r1/c3/dataset.py:273–274`).
The binding has one `paper_root` for both sweeps, and it must be the `/work` audit checkout for sweep 2. So no binding
satisfies both:
- `/work` paths fail `_index_binding`;
- the `/ceph` classification fails the replay;
- a `/ceph` paper root breaks sweep 2, and that root's `origin/main` is stale (diagnosis lines 75–78).

I reproduced the `_index_binding` refusals synthetically with the diagnosis's path shapes:
- `sweep1: supplied index is not the index pinned by build.json`;
- with the index matched, `sweep1: supplied classification is not the one pinned by build.json` for a `/work`
  classification with identical bytes.

The amendment declares the opposite: A§7.4 (4) runs the sweep-1 replay "with `build.json` equal after the provenance
normalisation of R1-SWEEP1-RELEASE-COMPAT-SCOPE (the classification and sweep-index paths removed, their sha256s still
checked)". The release step itself ran with the `/work` paths. The Compute command below would therefore exit 1 with no
receipt. That is fail-closed, so no harm is done, but it blocks the chain check.

**Required fix (new `c1_rates.py` bytes, then re-review):**
- For sweep 1, drop the path equality in `_index_binding`. Keep the sha256 equality of the supplied index and
  classification with `build.json`'s pins, require both to lie inside `paper_root` (as the release check does), and
  record the pinned and supplied paths in `input_bindings`.
- Sweep 2's absolute `/work` pin is unaffected.
- Add a regression with exactly these shapes (relative index pin, `/ceph` classification pin, `/work` supplied paths
  with identical bytes → accepted; different bytes → refused).
- The fix changes the `c1_rates.py` sha256. **Do not bring a CONFIRM row for `9ca9dc66…`.** The proposed row above
  must cite the fixed sha, and the checkout must carry the fixed file.

### (5) What Compute must do on deepthought (after the fix is reviewed and the checkout updated)

1. Use a clean code worktree at the accepted checkout tip. Do not run from inside `/work/dwong/s2_audit_20261122/paper`:
   `-m` would put that tree's `r1` package first on `sys.path`.
2. Refresh the data root `/work/dwong/s2_audit_20261122/paper`. The `ab79b4ce` builder's `_verify_published`
   (`ab79b4ce:r1/c3/dataset.py:221–230, 290`) requires this root's `refs/remotes/origin/main` to equal
   `git ls-remote origin main`, and its working `docs/r1/PLAN.md`, `docs/r1/authorizations/c3_sweep1_20261027.md`, the
   classification's source index and the sidecar to equal the published main bytes. So run `git fetch origin` and
   bring those tracked files to current main. Also check:
   - its HEAD has the sweep-1 ledgers as committed, clean regular blobs (`_bind_sweep1_ledger_blobs`);
   - it holds the commit `a9d8ff5e` (for `_assert_sweep2_builder`);
   - it holds the pinned sweep-2 collection counts (`sweep2_batch.verify`).
3. Use the binding from Local's report. Under the fixed code the sweep-1 index and classification stay at the `/work`
   paths, as in the release step.
4. Command (interpreter as used by both train/dev releases), with `/tmp` on local disk (`audit._verify_replay`):

```text
cd <clean code worktree at the accepted checkout tip>
TMPDIR=$(mktemp -d /tmp/c1chain.XXXXXX) PYTHONDONTWRITEBYTECODE=1 \
OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
/ceph/dwong/r1_prepare_20261025/venv/bin/python3 -B -m r1.scripts.c1_chain_check_run \
  --binding /work/dwong/c1_chain_check_20261210/binding.json \
  --out-dir /work/dwong/c1_chain_check_20261210/attempt-01
```

5. The output directory must not exist.
   - Exit 0 means pass; exit 2 means a valid receipt with campaigns left out. Commit
     `attempt-01/chain_check.json`, `attempt-01/SHA256SUMS` and `attempt-01/run_record.json`, plus the binding file
     (paths and hashes only), on the checkout branch with a short run record: host, code worktree HEAD, data-root HEAD,
     interpreter.
   - Exit 1 means an input refusal: nothing is written. Do not edit inputs or code to get around it. Report it.
6. Do the step-2 freshness check immediately before the run. The later `analyze` must use the same code bytes
   (`code_bindings`).

FINAL VERDICT: NOT ACCEPTED @ 95a1eb173c02ecabad37138526502eb8b26fe691

---

## Addendum 2 (10 December 2026): B1 fix re-review

Code-Commit: 3c5d359779cd903bf1a280ca828fec8743137e49
Verdict: ACCEPTED WITH CONDITIONS (B1 resolved; conditions C1–C3 and nits N1–N4 carried over, C1 and C2 now met by the checkout and its runner)

Scope:
- Chain checkout `c1-chain-checkout-20261210` @ `3c5d359779cd903bf1a280ca828fec8743137e49` (parent `95a1eb17`).
- Unit branch `local-20261210-02-c1-unit5` @ `459ca166b7f2c9c34de84f35e2ab5521cea08058` (parent `d23cbb2a`).
- Both carry `r1/c3/c1_rates.py` sha256 **`b74551a42d6d86629a9bd148827b123ce83ab6951965a49c814868e5780f58d3`**.
- The two fix commits have identical diffs: `c1_rates.py` +19/−4 and `test_c3_c1_rates.py` +49.
- Worker review `review-20261210-02-c1-b1-index-binding-r9` @ `cfb71f6c` was read (FINAL VERDICT: ACCEPTED). I did
  not re-run the full suites; its matched results are 0 new at `459ca166`, and at `3c5d3597` only the 10
  historical-`dataset.py` ids already accepted at `95a1eb17`.

### (1) The fix

`_index_binding` (`c1_rates.py:332–367`) now takes `paper_root`.

- **Sweep 1:**
  - The path equality with `build.json` is dropped for both the index and the classification.
  - The supplied index must resolve inside `paper_root` (`:345–346`), and so must the supplied classification
    (`:360–361`). Symlinks are resolved first.
  - The sha256 equality with `build.json`'s pins is unchanged for both (`:349–350`, `:362–363`). A non-string pinned
    path, or a missing classification pin, still refuses.
  - The pinned and supplied paths are recorded as `sweep_index_paths` and `classification_paths` in the source's
    input bindings (`:365–366`).
- **Sweep 2:** unchanged. Path equality and sha256 are both required (`:347–348`).
- The only other change is the call site in `load_source` (`:587–588`).

This is exactly A§7.4 (4)'s "paths removed, their sha256s still checked". The in-root rule matches the `ab79b4ce`
builder's own rule, so the sweep-1 replay sees the same files.

### (2) Regressions and my own checks

- **New tests.** Three new tests (`test_c3_c1_rates.py:684–731`): sealed `/ceph` pins with in-root supplied files are
  accepted and the paths recorded; files outside the root are refused; sweep 2 keeps path equality.
- **My synthetic check** reproduced the diagnosis's real shapes: a **relative** index pin and an **absolute `/ceph`**
  classification pin, with identical bytes supplied from the `/work` root. This is now **accepted**, with pinned and
  supplied paths recorded. All of the following still **refuse**:
  - a wrong classification sha;
  - a wrong index sha;
  - a classification outside the root;
  - an index outside the root;
  - an in-root symlink pointing outside;
  - a malformed index path;
  - no classification pin;
  - sweep 2 with a non-matching pin.
- **Chain-receipt tampering** (code sha, dependency sha, ledger sha, mode, extra key, smuggled field, dropped campaign,
  binding sha): all still refused, and the untampered receipt is accepted.
- **Release-row fuzz:** 200,000 more cases, 0 misses.

### (3) Scope of the diff

The diff against `9ca9dc66` is limited to the above. The release guard, the rates, the chain check, the receipt loader,
the bootstrap and the partial-mode guard are byte-unchanged. C3 and N1–N4 stand as written.

New NIT N5: the sweep-1 input bindings now include the supplied absolute paths, and `_source_bindings_match` compares
them exactly. So the later `analyze` must use the same index and classification paths as the chain check (it must
anyway use the same binding inputs).

### (4) Checkout pins and tests

- Against `f09d73f1` the checkout still changes only `c1_rates.py`, `dataset.py`, the runner, the runner test and
  `test_c3_c1_rates.py`.
- Pinned file hashes:
  - `dataset.py` `30a195e2…` (= `a9d8ff5e`);
  - `features.py` `61309a3b…`;
  - `release.py` `5b5f6d4f…`;
  - runner `5351b941…` (unchanged since `95a1eb17`).
- Focused `test_c3_c1_rates.py` + `test_c1_chain_check_run.py`: **80 passed**.
- `_assert_sweep2_builder` against the committed sweep-2 receipt copy: **PASS**.

### (5) Compute: may it run?

**Yes on the code, from this checkout exactly (`3c5d3597`, `c1_rates.py` `b74551a4…`).** Sequencing note: the task card
puts the author's CONFIRM row binding `b74551a4…` before Compute's chain check. The amendment itself only requires the
chain check before the test release row, and the run is label-free. If it runs before the CONFIRM row, the row must
bind these same bytes; otherwise the receipt (`code_sha256`) is void. Which order to use is the coordinator's call.

Run steps 1–6 of Addendum 1 still apply unchanged, in particular:
- the data root `/work/dwong/s2_audit_20261122/paper` must be fetched;
- its `PLAN.md`, the c3_sweep1 authorization, the classification's source index and the sidecar must equal published
  main (`ab79b4ce` `_verify_published`);
- its HEAD must hold the sweep-1 ledgers committed and clean, the commit `a9d8ff5e`, and the pinned sweep-2 counts;
- the run goes from a clean code worktree.

Same command:

```text
cd <clean code worktree at 3c5d359779cd903bf1a280ca828fec8743137e49>
TMPDIR=$(mktemp -d /tmp/c1chain.XXXXXX) PYTHONDONTWRITEBYTECODE=1 \
OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
/ceph/dwong/r1_prepare_20261025/venv/bin/python3 -B -m r1.scripts.c1_chain_check_run \
  --binding /work/dwong/c1_chain_check_20261210/binding.json \
  --out-dir /work/dwong/c1_chain_check_20261210/attempt-01
```

- Exit 0 or 2: commit `chain_check.json`, `SHA256SUMS`, `run_record.json`, the binding file and a short run record.
- Exit 1: nothing is written. Report it; change neither inputs nor code.

### Updated proposed CONFIRM-type row (A§12 item 22) — Proposed row (NOT yet given by the author); replaces the one above

| R1-POSTFREEZE-C1-UNIT5-CONFIRM | Post-freeze amendment unit 5 `r1/c3/c1_rates.py`, sha256 `b74551a42d6d86629a9bd148827b123ce83ab6951965a49c814868e5780f58d3` (unit branch `local-20261210-02-c1-unit5` @ `459ca166b7f2c9c34de84f35e2ab5521cea08058`; chain checkout `c1-chain-checkout-20261210` @ `3c5d359779cd903bf1a280ca828fec8743137e49`), is bound under A§12 item 22 of `authorizations/C3_SWEEP2_PREREG_AMENDMENT_POSTFREEZE_20261123.md` (sha256 `ef35a3499c18cc9dcac73fc1fe96e068b6c270687ba25b22031f5d45ca958a51`) as the code of C1 (A§7, A§8 unit 5), reviewed `docs/r1/reviews/C1_UNIT5_CLAUDE_REVIEW_20261210.md` (addendum 2, accepted with conditions) and `C1_B1_INDEX_BINDING_INDEPENDENT_REVIEW_R9_20261210.md` (accepted). Its label-free chain check (exact equality) runs before the T0 test release row from that checkout, whose `r1/c3/dataset.py` (sha256 `30a195e2951ee6b842d54268eec097df625ce00df916e5a3cac162856a0eaff1`) and `r1/c3/features.py` are byte-identical to the sweep-2 release-code commit `a9d8ff5e6964ae25730b266d854927d85dc99c94` (A§7.4 (4)) and whose `r1/c3/release.py` has sha256 `5b5f6d4f397765bfc997c3ef39ef2b56c698f5e5130acf7d413968cc0672b993`, through `r1/scripts/c1_chain_check_run.py`, which checks the A§7.1 table and receipt sha256s first; its `chain_check.json`, `SHA256SUMS` and `run_record.json` (campaign ids and counts, no values) are committed. The full C1 is computed once after the T0 test release row from the same code bytes; the partial mode runs only if the submission version is assembled without that row (R1-STEP-ORDER (2)(d)). |

FINAL VERDICT: ACCEPTED WITH CONDITIONS @ 3c5d359779cd903bf1a280ca828fec8743137e49
