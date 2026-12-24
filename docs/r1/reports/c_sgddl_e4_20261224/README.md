# Paper C §4E · E4 · prospective CIFAR-10 SGD-DL study (R1-C-SGDDL-E4) · 24 Dec 2026

- `STAGE_REQUEST.md`: the accepted request, revision 5, byte for byte as Science read it (private commit `d3b4486133541629daf134c54a9134cf18591a1b`).
- `INDEPENDENT_CHECK.md`: the check of the text before submission. It says which late changes it did not cover, and its CPU figures are older than the request. The request binds.
- `STAGE_SCIENCE_RULING.md`: ACCEPT, case `quality-e4-stage-r3`.

- `ADMISSION_RULING.md`: ACCEPT, case `quality-e4-admission-r1`: which D.3c ACCEPT refuses the admission, and who computes the next step after an interruption.
- `ADMISSION_RULING_2.md`: ACCEPT, case `quality-e4-admission-r2`: the card may be shared (4 GiB free), and the exact rule for a synced final receipt that a kill kept out of the ledgers.
- `REPORT_TEMPLATE.md`: the form of the result report, fixed before the lease. Its digest is part of the design file.
- `CODE_CHECK.md`: the independent reading of the code before the lease: what was found, what was changed, which limits stay.
- Code: `r1/c3/sgd_dl_e4.py`, `r1/c3/sgd_dl_e4_wrapper.py`, `r1/c3/sgd_dl_e4_verify.py`, tests in `r1/tests/test_sgd_dl_e4.py`.

**Card.** The card of TASL-7 may be shared (R1-CARD-SHARE): 4 GiB must be free, the runner may use 2 GiB.

**Sealing key.** The private key lies on another host, encrypted when it was made. Its passphrase lies only on TASL-7, which never gets the key. So no sealed record can be opened without a login to TASL-7, and from the freeze to the terminal record every such login is recorded with its commands. The key was made on 24 December 2026, 04:00 UTC, before any root.

**State on 24 December 2026:** bound in PLAN section 10, code and tests published. No root trained, no validation image opened. The design and prediction digest follows on `coord/compute`, then the lease.
