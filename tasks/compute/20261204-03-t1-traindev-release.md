# compute/20261204-03 — T1 train/dev release on TASL-2 (Paper B first priority; ahead of compute/20261204-02)

The author signed the batch (4 Dec, "签 T1 发布：… 按审阅包 + 推 main"). Published on `main` `3b6abfb0`: the frozen amendment
`docs/r1/authorizations/C3_SWEEP2_G5_TAILS_AMENDMENT_20261127.md` (sha256 `edcd696a…fd1d`) and the dated table "4 December 2026 (a)" with
R1-G5-TAILS-PREREG-AMEND, R1-G5-T1-TRAINDEV-SEALED-READER, R1-T1-LABELS-UNSEAL (cells verbatim; sha256 d26b444f / bf62e64d / 554cb59a).
Coordinator check on published main: unmodified `release.release_row("T1","traindev")` passes (split v2, amendment edcd696a, test not released,
8 nodes = 7 main + mlgym_titanic); the sealed-reader cell is unique with the reviewed hash.

Run `docs/r1/proposals/T1_TRAINDEV_RELEASE_BINDINGS_DRAFT_20261130.md` exactly: publication-checklist step 5 — repeat the authority and SHA-256
checks in a clean published checkout, the C15 candidate-code manifest + seven hashes, the metadata preflight, then the "TASL-2 command sequence after
publication" (train/dev only). Release only train and dev label rows; no evaluation block; test labels, evaluation values, raw logs, STOP text and
per-split test label-kind counts stay private. STOP and report on any refusal; do not adjust the package. Deliver the sanitized receipt record on
branch `compute-20261204-03-t1-release`; Local and a fresh reviewer then verify the receipt and bindings before I publish it.
