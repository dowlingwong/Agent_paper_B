# local/20261210-02 — C1 chain-check checkout and hash-checked runner

for: coordinator; compute after acceptance

**Task ID.** `local/20261210-02`, coordinator conditions C1–C3 from review `17c97078`.

**Base.** `origin/main` `f09d73f19b1470de4467d15b4cf90609a0993201`.

**Deliverable branch.** `c1-chain-checkout-20261210` at
`3c5d359779cd903bf1a280ca828fec8743137e49`, pushed and independently **ACCEPTED** for the chain-check conditions.
The earlier `95a1eb17` acceptance is superseded by coordinator B1 (`a8c09964`).

## Pinned checkout

| File | SHA-256 | Source |
|---|---|---|
| `r1/c3/c1_rates.py` | `b74551a42d6d86629a9bd148827b123ce83ab6951965a49c814868e5780f58d3` | B1 revision `459ca166b` |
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

- Focused suite at `3c5d35977`: **80 passed in 5.76 s** (76 C1 cases including the three B1 regressions + 4 wrapper
  cases), fresh `TMPDIR`, no cacheprovider, `PYTHONDONTWRITEBYTECODE=1`, Anaconda Python and LightGBM absent.
- Builder check: `c1_rates._assert_sweep2_builder(RECEIPT_sweep2_traindev_v2.json, paper_root)` **PASS**.
- `py_compile`, `pyflakes` and `git diff --check`: **PASS**.
- Full `r1/tests`: base **134 failed, 3807 passed, 196 skipped, 185 errors**; special checkout **142 failed,
  3867 passed, 192 skipped, 187 errors**. ID sets are 319 base / 329 tip with **10 new, 0 missing**. All 10 are
  expected historical-dataset deltas in post-`a9d8ff5e` P4/dataset tests (8 failures + 2 collection errors); no C1 or
  wrapper test failed. This is scoped acceptance of the special checkout, not zero-new full-suite performance and not
  approval to merge the historical dataset into main. Log SHA-256
  `5839f2d09fca6ad6f0b036088adbe593796907c03efb4f941365f1f63c2222ac`; comparison SHA-256
  `7d62a5a639cea5448753ffd028bd28c3b4067bcc01960e09d8912e2016e356e5`.
- Fresh R9 review `review-20261210-02-c1-b1-index-binding-r9` @
  `cfb71f6cb803d06077f34d31e5e002af349a7199` returned **FINAL VERDICT: ACCEPTED** after verifying both B1 suites.
  Review SHA-256 `1aeab9235451dde4758baa12e7f499467290b093cc603009dbbecbaf0efb7434`.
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

- **Local:** matched B1 suites `bash-a98daede9afb4477` are complete; no evidence-run job submitted.
- **Elsewhere:** HPO-REF `tmux:hpo-ref-prod-20261210a` remains stopped before audit. Remedy A is live as
  `tmux:hpo-ref-prod-20261210b` (pane PID `449132`, launcher PID `449136`) on deepthought CPUs 0–23, stage
  `stage-20261210g`; campaigns are complete and audits are running with no STOP. No duplicate chain check has been
  submitted.
- **Compute result:** report 184, branch `compute-20261210-c1-chain-check-r9` @
  `f9a7111865a52257a73c0a8bbcd91850c881db39`: **PASS**, exit 0, **576/576 campaigns**, **10,011 proposals**,
  **963 keeps**, zero failure counters, no label/evaluation reads. `chain_check.json` SHA-256
  `c96994c633c6fec6b4f4cfe101bf3b294215614b46cc5006ed19765b41789e02`; `run_record.json`
  `f0d059917281e364d8e79784e8d6ffa32311a84e3544d04c1b58fb39d76a29cd`; binding `d17f4d22…`.
- **Next:** coordinator verifies the receipt/binding/code hashes and brings the unit-5 CONFIRM row for hash
  `b74551a4…`. Units 3/4 remain absent and become omissions unless bound. Partial mode remains submission-assembly-only.

**Decided alone:** used the receipt's release-code bytes for `dataset.py`, retained the already-identical
`features.py`/`release.py`, added the C2 hash-check wrapper, and applied the coordinator's B1 path-binding fix to
`c1_rates.py` with regressions.
