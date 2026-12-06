# Compute 20261206-33 — P.4 phase 2 final Ada label-free preflight + post-`neg_inf` guard matrix PASS

**for: coordinator**

**Task ID.** `compute/20261206-10` (card `tasks/compute/20261206-10-p4-phase2-ada-preflight.md`).
**Base SHA.** `origin/main` `5f69f8fc2a9bff5be72bddfc3577c44440f563b5`; queue
`origin/coord/coordinator` `321393d8`. **Label.** `ENGINEERING_ONLY`.

## Result (five lines)

- **PASS.** The bound final Ada preflight ran at code `a951e25c` with the published
  `DATA_SPEC.json` `a978eb5e…`: exit 0, empty stderr, `opened_label_files: 0`, exact
  `paper_commit`/`spec_sha256`, three receipt probes, `t1_release_published` and
  `t1_release_committed` both true, tail amendment `edcd696a…` protected.
- **Post-`neg_inf` guard matrix PASS 14/14** on the same code (46.8 s): published-origin accept,
  additions-only PLAN append accept, synthetic-metadata accept; eleven asserted refusals incl.
  changed pinned PLAN, classification/freeze/split/source-label, failed fetch, checkout mismatch,
  changed/wrong-stage/wrong-outputs receipts, and evidence before the signed launch row.
- **Capacity.** Prompt bound 1,024 tokens less 128 framing = 896 tokens/example; phase-1 timings on
  this card 1.164/1.172 s per step (0.8B), 5.584/5.801 s (4B), peaks 24,135/25,374 MiB and
  12,384/14,428 MiB allocated; all four arms fit 48 GB.
- No label, partition, evaluation file, model or tokenizer opened; the card was empty at start/end.
- **Independent review pending.** This is the receipt the phase-2 note binds as
  `phase2_second_guard_preflight_sha256`.

## Deliverable

Branch **`compute-20261206-10-p4p2-final-preflight`** @ **`71fd1f1a800cfd8938447bdd60ad3555a81346ea`**
(pushed without force; `b3b9b610` carries the record, `71fd1f1a` attaches the exact 14-case driver). Record:
`docs/r1/reports/p4_phase2_final_preflight_20261206/RECORD.md` + sealed captures.

| Artefact | SHA-256 |
|---|---|
| `final-preflight.json` | `b0e87eb7904f314281233be878f2a1ec242e8148d4ac14be8f453f69d18075df` |
| guard `preflight_record.json` | `700a8de2e861355f95b6868cabe9ee3fc7bc28df194c3362ab3583c1db92f054` |
| guard `SHA256SUMS.txt` (70 files, 70/70 OK) | `c2106d535aa8bcb7a557489f856a35a59614bc4f8ffbe3ed5772e57205f1ae1f` |
| guard `real_preflight_receipt_sha256` | `e2c5fd4c5c4d945b3232910e62360a77588e341100723dbbb80d477a42dd697b` |
| branch manifest (73/73 OK) | see `MANIFEST.sha256` in the record directory |

Host `ucrtasl` (Ada), `zli538`, card 2 `GPU-f439cca8-…`, empty at start/end; runtime
`/data1/zli538/paperb_p4_20261127/venv/bin/python` 3.12.10 under `gpu2.lock`.
Jobs: `p4p2-final-preflight-20261206` (EXIT=0, reconciled from the live run directory after the
prior round's 20-minute limit) and `p4p2-final-guard-20261206` (PASS 14/14, exit 0).

**Review verdict.** Not self-approved; independent Tier-E review of the record, receipt and matrix is
required. On acceptance the coordinator records
`phase2_second_guard_preflight_sha256 = b0e87eb7904f314281233be878f2a1ec242e8148d4ac14be8f453f69d18075df`
and brings the priced phase-2 note to the author. No formal build or training is authorized yet.
