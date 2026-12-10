# local/20261210-02 — C1 chain-check checkout and hash-checked runner

for: coordinator; compute after acceptance

**Task ID.** `local/20261210-02`, coordinator conditions C1–C3 from review `17c97078`.

**Base.** `origin/main` `f09d73f19b1470de4467d15b4cf90609a0993201`.

**Deliverable branch.** `c1-chain-checkout-20261210` at
`95a1eb173c02ecabad37138526502eb8b26fe691`, pushed to GitHub.

## Pinned checkout

| File | SHA-256 | Source |
|---|---|---|
| `r1/c3/c1_rates.py` | `9ca9dc66b62d57d24099f1e5dd410045f72b133e53812a9182805a954289acaf` | accepted `d23cbb2a1` |
| `r1/c3/dataset.py` | `30a195e2951ee6b842d54268eec097df625ce00df916e5a3cac162856a0eaff1` | release-code `a9d8ff5e6964ae25730b266d854927d85dc99c94` |
| `r1/c3/features.py` | `61309a3b834e8a0902dfcbda904b43cea4ba40790bd0b4dfca69d4e96dc9be33` | byte-identical at `a9d8ff5e` and main |
| `r1/c3/release.py` | `5b5f6d4f397765bfc997c3ef39ef2b56c698f5e5130acf7d413968cc0672b993` | unchanged main bytes |

The new `r1/scripts/c1_chain_check_run.py` checks both A§7.1 proposal-table pins
(`b713c42338c42cea6991ee8ac8e598183fc79c22aeef6a2e8539c7f971dd57c4`,
`379b17ca0783571f87724fc1687d02dfb4084d7ebcec69ab296e855de02197d9`), the published train/dev receipt hashes
(`f06e37a95266aa3267f978dd1d471722f418c1b6b34f6212df6dfd2b7eb665c1`,
`de95b218486e39369f5143637de904d1f73ae18c13d31a9a1aebaa4072ed2d9c`) and each receipt's
`inputs.proposals_sha256` before invoking the unchanged `c1_rates chain-check`. Its `run_record.json` contains hashes,
return status and false label/evaluation-read attestations only.

## Tests and review state

- Focused suite: **77 passed in 5.99 s** (73 accepted C1 cases + 4 wrapper cases), fresh `TMPDIR`, no cacheprovider,
  `PYTHONDONTWRITEBYTECODE=1`, Anaconda Python and LightGBM absent.
- Builder check: `c1_rates._assert_sweep2_builder(RECEIPT_sweep2_traindev_v2.json, paper_root)` **PASS**.
- `py_compile`, `pyflakes` and `git diff --check`: **PASS**.
- Full `r1/tests`: base **134 failed, 3807 passed, 196 skipped, 185 errors**; special checkout **142 failed,
  3864 passed, 192 skipped, 187 errors**. ID sets are 319 base / 329 tip with **10 new, 0 missing**. All 10 are
  expected historical-dataset deltas in post-`a9d8ff5e` P4/dataset tests (8 failures + 2 collection errors); no C1 or
  wrapper test failed. This is scoped acceptance of the special checkout, not zero-new full-suite performance and not
  approval to merge the historical dataset into main. Log SHA-256
  `df9ec21aaca005298f8506ea1487f2a13f1b3a460c2f24528119a9fecb9c3bed`; comparison SHA-256
  `dbf9ac9e57bb242520bd13909f6903320b70422dc602fca3ecc6f47e9906976c`.
- Independent R8 review `docs/r1/reviews/C1_CHAIN_CHECKOUT_INDEPENDENT_REVIEW_R8_20261210.md`, review tip
  `bf9f70b9f55a5c31096fc8ee4766ee1b267603c6`, returned **FINAL VERDICT: ACCEPTED** for the C1 chain-checkout
  conditions. Review SHA-256 `9e56aa2c25bffaf551dc02e92b85f4e947e1f9d4a56607f74ec54e43086afe6a`.
- The earlier `bash-b15a547504d14123` run was killed and discarded because the working tree changed after it started.

## Compute handoff (after acceptance)

Use a clean code worktree at the accepted branch tip and keep the existing audit paper root as the data root. Create a
fresh binding file with these documented paths (adjust only if the host record shows a different mounted root):

```json
{
  "schema": "r1_c3_c1_binding/v1",
  "paper_root": "/work/dwong/s2_audit_20261122/paper",
  "noise_summary": "/work/dwong/s2_audit_20261122/paper/results/r1/noise/D28_REPAIR_20261027/summary.json",
  "sources": {
    "sweep1": {
      "table_dir": "/ceph/srv/dwong/paperb/b2-ab79b4ce-20261119T002306Z/table",
      "index": "/work/dwong/s2_audit_20261122/paper/results/r1/pilot/C3_sweep_index_20261028T033315Z.json",
      "classification": "/work/dwong/s2_audit_20261122/paper/results/r1/evidence/C3_sweep_classification_20261028.json"
    },
    "sweep2": {
      "table_dir": "/work/dwong/s2_audit_20261122/table",
      "index": "/work/dwong/s2_audit_20261122/paper/results/r1/evidence/C3_sweep2_batch_s2ev-20261119-a/C3_sweep2_index_s2ev-20261119-a.json"
    }
  },
  "receipts": {
    "sweep1": {
      "traindev": {
        "path": "/work/dwong/s2_release_20261123/release_sweep1_traindev/sweep1/traindev/RECEIPT.json",
        "sha256": "f06e37a95266aa3267f978dd1d471722f418c1b6b34f6212df6dfd2b7eb665c1"
      }
    },
    "sweep2": {
      "traindev": {
        "path": "/work/dwong/s2_release_20261122/release_sweep2_traindev_v2/sweep2/traindev/RECEIPT.json",
        "sha256": "de95b218486e39369f5143637de904d1f73ae18c13d31a9a1aebaa4072ed2d9c"
      }
    }
  }
}
```

From the clean code worktree, with the audited harness and a fresh `TMPDIR`:

```text
TMPDIR=<fresh> PYTHONDONTWRITEBYTECODE=1 \
OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
/ceph/dwong/r1_prepare_20261025/venv/bin/python3 \
  -m r1.scripts.c1_chain_check_run \
  --binding /work/dwong/c1_chain_check_20261210/binding.json \
  --out-dir /work/dwong/c1_chain_check_20261210/attempt-01
```

The output directory must not exist. Commit `chain_check.json`, `SHA256SUMS` and `run_record.json` on the checkout
branch after independent review. A valid `pass:false` receipt is a result, not a reason to edit inputs; an input refusal
writes no receipt. The later `analyze` run must use this same checkout and the signed release procedure.

## Jobs and next

- **Local:** full-suite job `bash-f86e7f8849ce4e71` is complete; no evidence-run job submitted.
- **Elsewhere:** HPO-REF `tmux:hpo-ref-prod-20261210a` remains stopped before audit; the author selected remedy A and
  signed the re-issue, with coordinator publication pending. No duplicate chain check has been submitted.
- **Next:** hand this exact accepted checkout to Compute for the single label-free chain check. Commit its
  `chain_check.json`, `SHA256SUMS` and `run_record.json`, then route the unit-5 CONFIRM row. Units 3/4 remain absent and
  become omissions unless bound. Partial mode remains submission-assembly-only.

**Decided alone:** used the receipt's release-code bytes for `dataset.py`, retained the already-identical
`features.py`/`release.py`, and added the C2 hash-check wrapper without modifying accepted `c1_rates.py`.
