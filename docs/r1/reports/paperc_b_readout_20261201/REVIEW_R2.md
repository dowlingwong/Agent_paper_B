# Independent review r2 — Paper C (b) sealed development readout transfer

**Reviewed tip.** `a377f7113c05193d571330c233bd415fc061242f`
(`compute/20261201-05: review F1/F2 — state the paper and harness pin locations precisely and the capture time`)
**Previously reviewed tip.** `819f7cc5f7517c762779345e56142b08eb71c4ad` (r1, `ACCEPTED WITH MINORS`)
**Base.** `origin/main` `12e35a7406abdb66b64b51531bf89d40f6751339`
**Unit branch.** `compute-20261201-05-paperc-cb-readout` (not modified by this review)
**Review branch.** `compute-20261201-05-paperc-cb-readout-review-r2` (this commit adds only this file)
**Reviewer.** `compute-review <compute-review@paperb.local>`, independent of the unit author.

Scope of r2: confirm the two r1 documentation minors are fixed and that nothing material changed.
The r1 evidence for the seal, manifest, exact members, coverage and scope still stands and was
re-run against the new tip where relevant.

## 1. Branch shape

```bash
git fetch origin --prune
git ls-remote origin refs/heads/compute-20261201-05-paperc-cb-readout
git diff --stat 819f7cc5f..a377f7113
git diff --name-status 819f7cc5f..a377f7113
```

* `origin` unit tip is **`a377f7113c05193d571330c233bd415fc061242f`**.
* `git diff --stat 819f7cc5f..a377f7113` is exactly:
  `RECEIPT.md | 4 ++--` and `SHA256SUMS | 2 +-` (2 files, +3/−3). No other path changed.
* `git merge-base --is-ancestor 819f7cc5f a377f7113` → true (one commit on top).
* The only substantive edit is the `RECEIPT.md` host/time line and the paper/harness pin row;
  `SHA256SUMS` updates only the `RECEIPT.md` hash (`9b89db87…` → `4e8f62b4…`).

## 2. Clean-archive seal and receipt hashes

```bash
TMP=$(mktemp -d); git archive a377f7113 | tar -x -C "$TMP"
cd "$TMP/docs/r1/reports/paperc_b_readout_20261201" && sha256sum -c SHA256SUMS
```

* **18/18 entries `OK`**; `diff -r` against the committed worktree artifact dir is empty.
* `RECEIPT.md` transfer-table hashes still match: `COVERAGE.json` `90aed667…`,
  `COVERAGE.tsv` `2f538585…`, `derive_readout.py` `aca1e5c1…`, `SEALROOT_SHA256SUMS.txt`
  `a1d1bcfd…`.
* All 12 per-root rows still match `COVERAGE.json` and the on-disk `result.json` hashes
  (`c4577527…`, `635a8663…`, `f8f0040e…`, `8b93783d…`, `a1423210…`, `2aa19857…`, `54092f1d…`,
  `29fc1ce7…`, `fe015027…`, `b49b3565…`, `cdd78998…`, `101dde07…`).
* New `RECEIPT.md` sha256 `4e8f62b4cfd2859d7a40af023f55ed4785f917de32950febd34092ddceab173f`
  matches both the file and the `SHA256SUMS` entry.

## 3. No artifact/hash/count changed

```bash
git diff --name-only 819f7cc5f..a377f7113 -- docs/r1/reports/paperc_b_readout_20261201/
git diff --name-only 819f7cc5f..a377f7113 -- docs/r1/reports/paperc_b_readout_20261201/roots/
```

* No `roots/*/result.json` changed (**0** paths).
* `CAPTURE.txt`, `COVERAGE.json`, `COVERAGE.tsv`, `derive_readout.py` and
  `SEALROOT_SHA256SUMS.txt` are byte-identical at both tips:
  `18223845…`, `90aed667…`, `2f538585…`, `aca1e5c1…`, `a1d1bcfd…` respectively.
* Re-ran the r1 reviewer recomputation against the `a377f7113` clean archive: **12 roots,
  690 expected, 690 present, 690 valid, 0 invalid, 0 missing; 0 findings**; totals identical to
  `COVERAGE.json`.
* No new inconsistency: the manifest is still `a1d1bcfd…`, the coverage totals are unchanged, and
  the corrected receipt remains consistent with `CAPTURE.txt`.

## Findings

**F1 — RESOLVED.** The receipt now reads: paper pin `9f8edcc1…` "(echoed in every `result.json`)";
harness pin `a3fedbbd…` "(in each archive's `spec.json`, bound transitively by the `spec_sha256`
field of `result.json`)". This is factually correct: the paper pin is present in all 12 committed
`result.json` files, the harness pin is in each archive's `spec.json`, and every `result.json`
carries `spec_sha256 = 355758cc…`.

**F2 — RESOLVED.** The receipt now reads "derivation `2026-12-01T06:42Z` (capture `06:44Z`)",
consistent with `CAPTURE.txt` (`2026-12-01T06:44:05Z`).

No new CRITICAL, MAJOR or MINOR finding.

## Verdict

All required r1 controls still pass at `a377f7113`; the two r1 minors are fixed; no artifact, hash
or count changed; no new inconsistency.

FINAL VERDICT: ACCEPTED @ a377f7113
