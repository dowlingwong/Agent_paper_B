# Independent review — Paper C (b) sealed development readout transfer

**Reviewed tip.** `819f7cc5f7517c762779345e56142b08eb71c4ad`
(`compute/20261201-05: COVERAGE metadata-only — drop the copied sigma_d/trial_one fields; regenerate capture and SHA256SUMS`)
**Base.** `origin/main` `12e35a7406abdb66b64b51531bf89d40f6751339` (confirmed identical to `origin/main`)
**Unit branch.** `compute-20261201-05-paperc-cb-readout` (not modified by this review)
**Review branch.** `compute-20261201-05-paperc-cb-readout-review` (this commit adds only this file)
**Unit file dir.** `docs/r1/reports/paperc_b_readout_20261201/`
**Reviewer.** `compute-review <compute-review@paperb.local>`, independent of the unit author.
**Method.** Read-only against the git objects and the deepthought seal. The seal was read over SSH
(`deepthought`) and its archives were copied to local `/tmp` for independent extraction; nothing was
written to the unit branch, the seal, or any Paper B partition.

This review re-derived the coverage numbers from the sealed bytes with a reviewer-written script
(`/tmp/cb_independent_recompute.py`), not by invoking the author's `derive_readout.py`.

## Result

All eight required checks pass. The 12 committed `result.json` files are the exact sealed members,
the manifest is identical across all three copies, the live seal verifies 14/14, and the independent
recomputation reproduces **12 roots / 690 expected / 690 present / 690 valid / 0 invalid / 0 missing**
exactly. One minor documentation inaccuracy is recorded as F1; it has no effect on any artifact,
hash, count or verdict.

---

## Checks

### C1. Branch shape

```bash
git diff --stat 12e35a7406abdb66b64b51531bf89d40f6751339..819f7cc5f7517c762779345e56142b08eb71c4ad
git diff --name-status 12e35a7406abdb66b64b51531bf89d40f6751339..819f7cc5f7517c762779345e56142b08eb71c4ad
git merge-base --is-ancestor 12e35a7406abdb66b64b51531bf89d40f6751339 819f7cc5f7517c762779345e56142b08eb71c4ad
```

* 19 files added, 3037 insertions, 0 deletions; **every** path is under
  `docs/r1/reports/paperc_b_readout_20261201/`. No unit file outside that directory changed.
* `12e35a740` is an ancestor of `819f7cc5f`; exactly two commits (the initial transfer `6743449d6`
  and the correction `819f7cc5f`).
* Correction commit `6743449d6..819f7cc5f` was inspected: it removes `sigma_d` and `trial_one` from
  `COVERAGE.json` and the two corresponding assignment lines from `derive_readout.py`, and regenerates
  `CAPTURE.txt`, `RECEIPT.md` and `SHA256SUMS`. That is exactly the advertised metadata-only
  correction; no measurement or member file was touched. **Legitimate.**
* `git status` in the review worktree before writing this file was clean.

### C2. Clean-archive seal

```bash
TMP=$(mktemp -d); git archive 819f7cc5f7517c762779345e56142b08eb71c4ad | tar -x -C "$TMP"
cd "$TMP/docs/r1/reports/paperc_b_readout_20261201" && sha256sum -c SHA256SUMS
```

* **18/18 entries `OK`** (7 top-level files including `SHA256SUMS` itself, plus 12 `result.json`
  members; `SEALROOT_SHA256SUMS.txt` is the 7th top-level file and the 18th checked entry).
  No `FAILED` line.
* `diff -r` between the clean-archive artifact dir and the committed worktree artifact dir is empty:
  the committed tree is exactly the archived tree.

### C3. Manifest identity

```bash
sha256sum docs/r1/reports/paperc_b_readout_20261201/SEALROOT_SHA256SUMS.txt
git show origin/compute-20261201-02-paperc-b-roster:docs/r1/reports/paperc_b_measure_20261201/SEALROOT_SHA256SUMS.txt | sha256sum
ssh deepthought 'cd /ceph/srv/dwong/paperb/paperc_measure_b/20261130T1235Z-a02 && sha256sum SHA256SUMS.txt && sha256sum -c SHA256SUMS.txt'
cmp ...   # committed vs roster copy; committed vs live copy; roster vs live copy
```

* Committed, roster-branch (`origin/compute-20261201-02-paperc-b-roster`, tip `d7f7403ad`) and live
  `/ceph/srv/dwong/paperb/paperc_measure_b/20261130T1235Z-a02/SHA256SUMS.txt` all hash to
  **`a1d1bcfdda1c28b7fe6b99fefe597223af27b2815bb42544047e6590b08011b0`**.
* All three files are **byte-identical** (`cmp` clean, all 2109 bytes).
* Live `sha256sum -c` against that manifest: **14/14 `OK`** (the 12 root archives including the
  `62000` re-attempt, plus the failed `digits_mlp__s62000.tar` and its `STOP.json`).

### C4. Exact members

Independent script verifies each chosen `source_archive` SHA-256 against the live manifest, opens the
tar, extracts `<root>/result.json`, and compares bytes to the committed `roots/<root>/result.json`.

* **12/12 archives match the manifest**; **12/12 extracted `result.json` are byte-identical** to the
  committed members.
* Root `digits_mlp__s62000` is sourced from `digits_mlp__s62000.reattempt-20261201T0423Z.tar`
  (sha `533f2811…`); roots 62001–62011 use the ordinary tars; all match the manifest.
* The failed `digits_mlp__s62000.tar` contains **no `result.json` at all** (members: `STOP.json`,
  `worker_runtime.json`, `events.jsonl`, `spec.json`, `start.jsonl`), so its exclusion is material and
  correct. `digits_mlp__s62000.STOP.json` is likewise not referenced by the readout.
* Each committed `result.json` is exactly the sealed member; no member is a re-serialisation.

### C5. Independent coverage recomputation (reviewer's own script)

The reviewer script reads each committed `result.json`, forms the deduplicated union
`[start_config] + kept[].config`, opens the matching `<config>.jsonl` from each source tar, and
computes `expected = 10 × |union|`, rows, `success is True and failure is None` valid rows, invalid,
missing, exact-ten-`audit_seeds` per journal with no duplicates, `terminal.config ∈ kept`, and
`start.jsonl` exclusion. It then compares every per-root number with `COVERAGE.json`/`COVERAGE.tsv`.

* **12 roots; 69 distinct configs; expected 690; present 690; valid 690; invalid 0; missing 0;
  all 12 `coverage_ok`.**
* Every journal has exactly the ten `audit_seeds` with **0 duplicate seeds** (69/69 journals).
* `terminal.config` is a retained config on **all 12** roots; no root has `terminal == start`.
* `start.jsonl` is present in every archive (one campaign-seed row, seed `6200x`) and is **excluded**
  from every count — counting it would have produced 702, not 690.
* **0 mismatches** against `COVERAGE.json` (every field, including `distinct_configs`, `kept_configs`,
  `terminal_config`, all counts, `coverage_ok`) and **0 mismatches** against `COVERAGE.tsv` row-by-row.
* The 69 `journal_sha256` values in `COVERAGE.json` were independently re-hashed from the tars:
  **69/69 match**.
* Totals in `COVERAGE.json` (`coverage_ok_roots 12`, `expected_rows 690`, `rows_present 690`,
  `valid_rows 690`, `invalid_rows 0`, `missing_rows 0`) match the recomputation; `errors` is empty.
* `result_json_bytes` matches the actual member sizes on all 12 roots.

### C6. Receipt consistency

* `RECEIPT.md` transfer-table hashes for `COVERAGE.json` (`90aed667…`), `COVERAGE.tsv`
  (`2f538585…`), `derive_readout.py` (`aca1e5c1…`) and `SEALROOT_SHA256SUMS.txt` (`a1d1bcfd…`)
  all match the files.
* All 12 per-root rows in `RECEIPT.md` match `COVERAGE.json` on archive, archive sha, result sha,
  config count, expected/valid/invalid/missing and PASS status; each named `result.json` re-hashes to
  the claimed value.
* `RECEIPT.md` totals line (12 / 690 / 690 / 690 / 0 / 0) matches.
* **Metadata-only holds.** `COVERAGE.json` top-level keys are only counts, config ids, file hashes and
  identity fields; `COVERAGE.tsv` has only those columns. A scan for `sigma_d`, `trial_one`,
  `c1_regrets`, `c1_sha256`, `start_metric`, `delta_audit`, `"sd"`, `"se"`, `ledger_sha256`,
  `paper_commit`, metrics, deltas, regrets, accuracy, loss or score found **none**.
* `CAPTURE.txt` is consistent with the final artifacts: all 14 artifact-hash lines re-hash correctly;
  it shows the **14/14 live-seal `OK`** lines and the **two identical runs**
  (`COVERAGE_IDENTICAL`, `ROOTS_IDENTICAL`, run-1 == re-run for both `COVERAGE.json` and
  `COVERAGE.tsv`); the quoted derivation-script hash matches the committed script; the totals block
  matches `COVERAGE.json`.

### C7. Scope

* The committed tree contains only the 12 exact sealed `result.json` members plus
  `COVERAGE.json` / `COVERAGE.tsv` / `derive_readout.py` / `CAPTURE.txt` / `RECEIPT.md` /
  `SEALROOT_SHA256SUMS.txt` / `SHA256SUMS`. No journal, metric table, label file, test partition or
  evaluation partition was copied in.
* `COVERAGE.*` carries counts, config ids and file hashes only (C6). The `result.json` files do carry
  sealed measurement fields (`metric`, `sigma_d`, `delta_audit`, `c1_regrets`, …), but those are the
  exact sealed members the handoff explicitly asked to stage; they are not aggregated, interpreted or
  re-derived anywhere in the committed metadata.
* `derive_readout.py` reads only the manifest and the 12 named seal archives; it never opens
  `start.jsonl` for coverage and never writes to the seal. Nothing in the reviewed tree references a
  Paper B label/test/evaluation partition. No value was re-run or changed.

### C8. Determinism / independence

The two-run byte-identical claim is confirmed from `CAPTURE.txt` (run-1 and re-run hashes for
`COVERAGE.json` and `COVERAGE.tsv` are identical, plus `COVERAGE_IDENTICAL` / `ROOTS_IDENTICAL`
markers). This was **not** the sole evidence: the reviewer's independent script reproduced every
per-root number from the sealed bytes, and re-hashing all 12 committed `result.json` files against
the seal reproduced the committed hashes.

---

## Findings

**F1 — MINOR (documentation only).** `RECEIPT.md` "Bindings" row reads
`Paper / harness pins | 9f8edcc… / a3fedbb… (echoed in every result.json)`. The harness pin
`a3fedbbd44309b3fdf99d853ad841b9ec2c299e2` is **not** present in any `result.json`; it lives in each
archive's `spec.json`, and is bound transitively because every `result.json` carries
`spec_sha256 = 355758cc…`, which is the reviewed spec containing `harness_commit`. The paper pin
`9f8edcc12a…` *is* in every `result.json`. No artifact, hash, count or coverage number is affected.
Suggested wording: `(paper pin echoed in every result.json; harness pin bound via spec_sha256)`.

**F2 — INFO.** `RECEIPT.md` states host/time `2026-12-01T06:42Z`, while `CAPTURE.txt` is stamped
`2026-12-01T06:44:05Z`. This is consistent with the receipt being written before the capture was
finalised and has no bearing on the artifacts.

No CRITICAL or MAJOR finding. No mismatch was found in any required check.

---

## Independently observed values

| Item | Observed |
|---|---|
| Base `origin/main` | `12e35a7406abdb66b64b51531bf89d40f6751339` |
| Reviewed unit tip | `819f7cc5f7517c762779345e56142b08eb71c4ad` |
| Commits base..tip | 2 (`6743449d6`, `819f7cc5f`) |
| Files added outside unit dir | 0 |
| `git archive` seal check | 18/18 `OK` |
| Manifest sha256 (committed = roster = live) | `a1d1bcfdda1c28b7fe6b99fefe597223af27b2815bb42544047e6590b08011b0` |
| Manifest byte-identical (3 copies) | yes (2109 bytes) |
| Live `sha256sum -c` seal | 14/14 `OK` |
| Exact `result.json` members byte-identical | 12/12 |
| Source archives sha256 == manifest | 12/12 |
| Roots | 12 |
| Distinct configs (union start + kept) | 69 |
| Expected rows | 690 |
| Rows present | 690 |
| Valid rows (`success is true`, `failure is null`) | 690 |
| Invalid rows | 0 |
| Missing rows | 0 |
| Journals with exactly the ten `audit_seeds`, no duplicates | 69/69 |
| `terminal.config ∈ kept` | 12/12 |
| `start.jsonl` excluded | yes |
| `COVERAGE.json` / `COVERAGE.tsv` mismatches vs recomputation | 0 / 0 |
| `journal_sha256` mismatches | 0/69 |
| `COVERAGE.json` sha256 | `90aed667554200a65f24b449f3af8a75019948ba5a08493968ab7013d1f606df` |
| `COVERAGE.tsv` sha256 | `2f53858514db2fcb991aac9705d872806b2a6d2ed274eddc0d32fb0ea1571494` |
| `derive_readout.py` sha256 | `aca1e5c1e6deaa4ed00da1d105cb4a3acad89c65a4b6511a0fe23405e9ee595c` |
| Bound note sha256 | `e4a3e2b6aa45cec5aef8d120af23da0b7d1d28d18545570d217103aabdaf4c7d` |
| Bound spec sha256 | `355758cc57de8fa7f353caa2302a8f977a43c39ebaed7890600cf1fc112a490f` |
| Failed `62000` tar contains `result.json` | no (correctly excluded) |

## Reviewer command trace (key)

```bash
git worktree add -b compute-20261201-05-paperc-cb-readout-review .worktrees/review-cb-readout 819f7cc5f
git diff --stat 12e35a740..819f7cc5f
git archive 819f7cc5f | tar -x -C "$TMP" && (cd "$ART" && sha256sum -c SHA256SUMS)
git show origin/compute-20261201-02-paperc-b-roster:.../SEALROOT_SHA256SUMS.txt | sha256sum
ssh deepthought 'cd <seal> && sha256sum SHA256SUMS.txt && sha256sum -c SHA256SUMS.txt'
scp -q deepthought:<seal>/{*.tar,*.STOP.json,SHA256SUMS.txt} /tmp/cb-review-src/
python3 /tmp/cb_independent_recompute.py "$ART" /tmp/cb-review-src "$ART"
```

FINAL VERDICT: ACCEPTED WITH MINORS @ 819f7cc5f
