# Independent tier-E review: T1 train/dev neg_inf rerun receipt (compute/20261206-07)

**Candidate.** Branch `compute-20261206-07-t1-neg-inf-rerun`, tip `e0d49ad8ca029195780b23db644922c6f65b9ca5`.
Its single parent is published `main` `83803af7b8ffd3bf6954673251f4e695ccb39e85` (PUBLISHED, frozen for this run).
The candidate adds exactly seven files under `docs/r1/reports/t1_traindev_neg_inf_20261206/` and changes no code.

**Card.** `tasks/compute/20261206-07-t1-neg-inf-rerun.md` on `coord/coordinator` (issued at `3c4865df`).
**Driver.** `docs/r1/proposals/t1_traindev_neg_inf_production_20261206/` (README, `run.sh`, `check.py`), reviewed in
`docs/r1/reviews/T1_NEG_INF_PRODUCTION_DRIVER_INDEPENDENT_REVIEW_20261206.md` (ACCEPTED WITH MINORS @ `57f763eb`).
**Authority.** PLAN §10 "4 December 2026 (a)" (R1-G5-TAILS-PREREG-AMEND, R1-G5-T1-TRAINDEV-SEALED-READER,
R1-T1-LABELS-UNSEAL) and "6 December 2026 (b)" (R1-G5-S8-READINGS-AMENDMENT, R1-G5-P11-C15-NEG-INF).

**Method.** I used a fresh scratch clone of GitHub and a worktree at `83803af7`, and only committed bytes. I had no host
access and opened no sealed payload or credential. Commands I ran: `shasum -a 256 -c MANIFEST.sha256`,
`git check-ignore --no-index`, `git diff 57f763eb 83803af7 -- <driver dir>`, and
`release.release_row("T1","traindev",writing=True)` and `release.test_released("T1")` at `83803af7`. I also ran
`g5_seal.sealed_run(load_spec(...))` for both specs, which only resolves paths. I re-serialized `summary.json` the
way `check.py receipt` prints it and cross-checked every hash between the seven files.

## Checks

### 1. PUBLISHED, reviewed driver, fresh a1 paths, preflight before the run: PASS (with MINOR m3)

- **PUBLISHED.** Receipt `head` = `published` = `83803af7…`. `release.py` writes `published` from
  `refs/remotes/origin/main`, so `origin/main` equalled PUBLISHED when the release ran. `check.py receipt` also requires
  `rec["head"] == rec["published"] == git rev-parse HEAD`. Today `origin/main` is still `83803af7`.
- **Driver.** `git diff 57f763eb 83803af7 -- docs/r1/proposals/t1_traindev_neg_inf_production_20261206/` is empty, so
  the bytes at PUBLISHED are exactly the reviewed package. `run.sh --run` refuses unless it is invoked from
  `$PAPER/$PACKAGE` in the hard-coded fresh checkout (`run.sh:84`).
- **Fresh a1 paths.** The checkout and driver paths in REPORT.md and `private-sha256.txt` are exactly the hard-coded
  `…/release-checkout-20261206-neg-inf-a1` and `…/release_driver_t1-traindev-release-20261206-neg-inf-a1`.
  `mkdir -m 700 "$DRIVER"` fails if the directory already exists. A refusal at that point would leave no `status.txt`,
  so the existence of `status.txt` together with exit 0 shows the attempt directory was new.
- **Preflight before assembly.** In `--run`, `preflight` runs under `set -euo pipefail` inside the
  `{ … } > preflight.log` group, before `readers-before` and before assembly. `DRIVER_EXIT=0` together with a non-empty
  `summary.json` therefore shows that the full preflight passed in that checkout before any seal read: the HEAD,
  `origin/main` and published-SHA checks, the clean tree, the C15 manifests, `inputs.sha256`, the FIX_BASE and
  REVIEW_BASE diff guards, `authority.py`, the readings amendment `6c7c2156…`, and the node-spec digests.
- **Inert `--preflight` first (card step 1).** The only evidence is the text of REPORT.md. Its details match the
  reviewed inert logs (`authority.py` cell `70bc8238…` = `verification/*-preflight.log:35`, sealed-reader `bf62e64d…`,
  eight node-spec PASS lines). No hash, timestamp or clone path of that inert run is recorded (m3).

### 2. Success conditions: PASS

- `status.txt` is exactly `DRIVER_EXIT=0\n` (14 bytes; sha256 `dd190149…` matches MANIFEST).
- `summary.json` has 3,340 bytes and is non-empty. It equals `json.dumps(..., indent=2, sort_keys=True) + "\n"`
  byte for byte, so it is exactly what `check.py receipt` prints. Its 23 keys are exactly the receipt projection in
  `check.py` (`rec` subset + `row` + `receipt_sha256`, `build_sha256`, `integrity`, `counts`). It does not carry
  `label_kinds`.
- `receipt.stderr` is empty: `private-sha256.txt` gives `e3b0c442…`, the SHA-256 of zero bytes. `readers.stderr` is
  also empty.
- Every `require` in `check.py receipt` that STOPs writes to `receipt.stderr` and leaves `summary.json` empty, and
  neither happened. So the receipt check passed in full. That covers: receipt = release authority; two outputs only;
  label-block lines = released rows; integrity PASS bound to `completion_sha256` and `build_sha256`; and a build with
  the eight-node roster, `campaign_divergent_delta_hat == "neg_inf"` and readings amendment `6c7c2156…`.

### 3. Bindings, roster, counts: PASS (with MINOR m4)

At `83803af7`, `release_row("T1","traindev",writing=True)` gives exactly the `summary.json` values:

| Field | Value | Matches |
|---|---|---|
| `row_id` | `R1-T1-LABELS-UNSEAL` | yes |
| `decision_sha256` | `554cb59a…9e18` | yes (PLAN cell hash) |
| `split_sha256` | `4dd46796…e53a` (split v2) | yes |
| `g5_tail_amendment_sha256` | `edcd696a…fd1d` | yes (R1-G5-TAILS-PREREG-AMEND) |
| `prereg_sha256` | `aa1a961b…7cc5` | yes |
| `gate_sha256` | `a3f7d002…cf23` | yes |
| `builder_sha256` | `0feed789…2c6e` | yes |
| `release_commit` | `8af98215ef10558d3aef944ba84ffe71ff260fa3` | yes (= both 4 Dec cells) |
| `g1b_summaries` | 7 × `seven/summary.json` `945abc0a…`, `mlgym_titanic` `x/summary.json` `67355b66…` | yes, eight nodes |

`test_released("T1")` is `False` at PUBLISHED. The roster is `T1_NODES_V1` minus `autoresearch_fixedtokens` (the seven
main nodes) plus `mlgym_titanic`, which matches the sealed-reader cell. `evaluation_rows` = 0. `released_label_rows` =
703 = 487 (train) + 216 (dev). The internal hashes agree: `receipt_sha256`, `build_sha256`,
`integrity.completion_sha256` and `outputs["label_block.traindev.jsonl"]` each equal the matching line of
`private-sha256.txt`. Readings amendment file sha256 at PUBLISHED = `6c7c2156…` = R1-G5-S8-READINGS-AMENDMENT. The
`neg_inf` reading and `6c7c2156…` are **not** fields of `summary.json`. They are bound only through the `check.py`
gate and the private `build.json` hash (m4).

### 4. Nothing private published: PASS

- `counts` holds only `label_rows.{train,dev,test}`, `released_label_rows` and `evaluation_rows`, all integers.
  `release.py:737-766` builds `label_rows` as split row totals. Label-kind counts sit in a separate `label_kinds` map,
  which `check.py receipt` drops. `label_rows.test = 629` is therefore an aggregate split size, which the sealed-reader
  cell permits. It is not a per-split label-kind count.
- No label value, evaluation value, label kind or STOP text appears in any of the seven files (I read each in full).
  `inputs.label_block_sha256` and `proposals_sha256` are hashes of private intermediates. They are binding metadata,
  and inverting a SHA-256 of a multi-row block is not feasible.
- REPORT.md names host paths and file hashes only. Raw logs, the receipt, label blocks and reader logs are listed as
  kept on TASL-2.

### 5. Reader logs: PASS on substance; MINOR m1, m2 on reporting

- Both runs are captured before and after: `c3_t1_labels_20261128` (6 lines / 4,267 B / `fc9427b6…` → 92 / 65,886 B /
  `2649f619…`) and `c3_t1_labels_20261128_addendum_1` (absent → 18 / 12,611 B / `1c20fba4…`).
- **Continuity.** The before state of the main log equals the after state recorded by the 5 Dec a2 STOP record
  (`t1_traindev_release_rerun_20261205/STOP_RECORD.md:71,150`: six train/dev entries, 4,267 B, `fc9427b6…`). No
  opening happened between the attempts.
- **Paths.** `check.py readers` fingerprints `sealed_run(spec)/ACCESS_LOG.jsonl`. With the committed specs these
  resolve to `/home/dowling/r1_tracks/t1_tasl/sealed_g5/c3_t1_labels_20261128/ACCESS_LOG.jsonl` and
  `/home/dowling/r1_tracks/t1_tasl/sealed_g5/c3_t1_labels_20261128_addendum_1/ACCESS_LOG.jsonl` (I re-ran the
  resolution). These are the correct logs, and not the job code's `_access_log.jsonl`. **The record names neither
  absolute path** (m1).
- **Purposes.** The raw entries are private, so I cannot see purposes from committed bytes. The code constrains them.
  `g5_seal.require` raises before `SealedTree.log` writes anything unless the purpose is declared and its lock rows
  resolve. Any `assembly test:`, `release integrity test:` or `server log:` purpose needs
  `R1-T1-LABELS-TEST-RELEASE`, which is absent at PUBLISHED. So the only entries that can have been appended carry
  `assembly traindev:` or `release integrity traindev:` with the lock row `R1-T1-LABELS-UNSEAL`. In addition,
  `sealed_run_checks` (STOP 11 over all earlier openings) runs at the start of the integrity derivation, and integrity
  PASSed. The sizes fit that reading: the mean line size is ~716 B, as before (~711 B), and the appended counts are even
  (86 = 2 × 43 for seven nodes; 18 = 2 × 9 for Titanic). That fits one assembly pass and one integrity pass over the
  same chunks. The record itself states no purpose, lock row or UTC window for the appended entries (m2).

### 6. Manifests and force-add: PASS

`shasum -a 256 -c MANIFEST.sha256` gives OK for all six entries from the committed tree. MANIFEST does not list itself.
All seven files are tracked at the tip. `git check-ignore --no-index` matches none of them, so no force-add was needed.
The REPORT's public-hash table agrees with MANIFEST.

### 7. Overclaiming: minor wording issues only (m1, n1–n3)

The PASS claim, the counts, the bindings and "evaluation rows 0 / test unreleased" are all supported. REPORT.md correctly
defers approval to independent review and does not claim publication.

## Findings

### BLOCKING

None.

### MAJOR

None.

### MINOR

- **m1. Card condition M2 (absolute reader-log paths) not met, and REPORT.md says it was.** The card's publish set
  requires "both reader logs, absolute paths named — M2". The driver review asked that the record name
  `/home/dowling/r1_tracks/t1_tasl/sealed_g5/c3_t1_labels_20261128/ACCESS_LOG.jsonl` and
  `…/sealed_g5/c3_t1_labels_20261128_addendum_1/ACCESS_LOG.jsonl`, because earlier records cited the wrong log. The
  readers JSONs are keyed by `run_id`, and REPORT.md gives only run IDs and the bare filename `ACCESS_LOG.jsonl`. Yet
  REPORT.md §"Reader logs" says the fingerprints are "reported as absolute-path fingerprints". The run's validity is not
  affected: `check.py readers` provably reads those two files under the committed specs, and I resolved them
  independently. *Fix:* the coordinator ledger or a one-line addendum names both absolute paths. The published JSONs
  need no change.
- **m2. The appended reader-log entries are not described.** The record gives only before and after fingerprints. It
  does not give the count of appended entries by purpose prefix, the lock row or the UTC window. All of these are
  label-free, and the 5 Dec record published that kind of metadata. Train/dev-only purposes follow from the code (§5),
  not from the record. *Fix:* if desired, Compute adds a sanitized per-log summary from the host, for example
  "main: 86 appended, purposes {assembly traindev: a, release integrity traindev: b}, lock R1-T1-LABELS-UNSEAL,
  14:52:xx–14:52:yyZ; addendum_1: 18 …".
- **m3. No evidence artifact for the inert step-1 preflight.** The card makes `--preflight` first a condition. The
  REPORT asserts PASS and its details are plausible, but no hash, timestamp or scratch-clone path of that run is
  recorded. The hashed `preflight.log` is the `--run` embedded preflight. It is also unclear whether the inert run used
  a separate scratch clone, as card step 1 says, or the a1 checkout. In the second case the README's
  `test ! -e "$checkout"` would have had to be skipped. The embedded `--run` preflight passing (§1) covers the
  substantive risk. *Fix:* state the inert run's clone path and UTC, and the sha256 of its output if kept.
- **m4. `neg_inf` is not a field of the public receipt.** `summary.json` carries no readings-amendment hash and no
  reading. The binding to `6c7c2156…` / `neg_inf` rests on the `check.py receipt` require (`build["readings"]…`), the
  empty `receipt.stderr` and the private `build.json` hash `9ca92436…`. This comes from the reviewed driver's output
  format, not from a Compute error. Consumers and the ledger should cite that chain explicitly, because "under neg_inf"
  is the point of this rerun.

### NIT

- **n1.** REPORT.md says "All four card conditions hold". The card lists three (status 0, non-empty summary, empty
  `receipt.stderr`). The fourth ("verified release receipt") is implied by the third.
- **n2.** "Post-run `git status --porcelain` empty" and "manifest verification … recorded in the dispatch report after
  the push" are assertions that cannot be checked from the record. I verified the manifest independently (§6).
- **n3.** The driver README asks the release ledger to carry the four excluded-node STOPs, the node-8 exposure and the
  S13 CPU-lease deviation from the 4 Dec package. This receipt does not mention them. That is acceptable for a receipt,
  but the coordinator should make sure the ledger entry for this release does.

## Conclusion

The run used exactly PUBLISHED `83803af7`, the byte-identical reviewed driver and the fresh a1 paths. The embedded
preflight passed before any seal read. All three success conditions hold from committed bytes. Every binding equals the
signed release row recomputed at PUBLISHED. The roster is seven main nodes plus `mlgym_titanic`, there are 0 evaluation
rows, and 703 = 487 + 216. The published set has no label value, evaluation value, label-kind count or STOP text. The
manifest verifies. The minors are reporting gaps, and m1 is an unmet card wording condition that an addendum or ledger
note fixes without any rerun.

FINAL VERDICT: ACCEPTED WITH MINORS @ e0d49ad8ca029195780b23db644922c6f65b9ca5
