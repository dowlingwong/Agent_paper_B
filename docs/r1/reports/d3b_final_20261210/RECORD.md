# D.3b final handoff — F1 write-protect, F2 provenance, F3 relay (10 December 2026)

**Task.** `compute/20261208-01` — D.3b first priority, conditions F1–F3 of the
accepted finish review `D3B_FINISH_CLAUDE_REVIEW_20261210.md` (review commit
`64505785`, review sha `7c36ad85…`), whose FINAL_OUT seal is
`14d24ef5d08fcdc35bfcf4a0c199c1367b9c032b39f7e095cf79df9aa5124fe1`.

**Base.** `origin/main` `b6a7e4613e9262f294cac0a39e0d490e1f6ab520`. This
branch is one commit on the accepted finish deliverable
`ce68f44628e5d10321200dcc723f490e614d8353` (itself one commit on the accepted
audit-seal deliverable `e8442778`).

**Result.** **F1, F2 and F3 complete.** FINAL_OUT, audit attempts a and b and
the staged tree are write-protected on deepthought; the six FINAL_OUT files
and `SHA256SUMS` verify against `14d24ef5…` in this repository; the author's
table is filled from `results.json` only. No value is interpreted here.

## F1 — read-only checks, then write-protect (deepthought)

The review's F1 block was run once from
`/work/dwong/d3b_audit_20261210/f1-20261210a.sh` (capture
`captures/f1-20261210a.log`). Checks that passed before the single-count
check:

- `SHA256SUMS` sha256 = `14d24ef5d08fcdc35bfcf4a0c199c1367b9c032b39f7e095cf79df9aa5124fe1`;
- `sha256sum --check --strict --quiet SHA256SUMS` = PASS, no `STOP.json`;
- the FINAL_OUT file set equals the `SHA256SUMS` name list exactly;
- zero symlinks in FINAL_OUT;
- exactly one `final-out-*` directory under the run root.

**Deviation, disclosed.** The review's check
`find /work/dwong -name analysis_started.json -path '*d3b*' | wc -l = 1`
counted **3**, not 1, so the block stopped before `chmod`. The three files are:

| Path | sha256 |
| --- | --- |
| `…/final-out-d3b-prod-20261208-a/analysis_started.json` | `b42015feffcbbdecd4c738820fddcb2cd36e5652d9fc87aa1b93f4437f6430ac` |
| `…/finish-capture-20261210a/analysis_started.json` | `b42015feffcbbdecd4c738820fddcb2cd36e5652d9fc87aa1b93f4437f6430ac` |
| `…/finish-capture-20261210b/analysis_started.json` | `b42015feffcbbdecd4c738820fddcb2cd36e5652d9fc87aa1b93f4437f6430ac` |

The two extras are the finish wrapper's own captures, written at 23:43 from
the same FINAL_OUT file; all three are byte-identical, and the m2 record
(`7469ab83…`) already establishes that no `analysis_started.json` existed
before this `finish`. The check's purpose — one frozen analysis — holds. The
remaining checks were then run separately:

- exactly one `final-out-*` directory: PASS;
- no `r1.c3.d3.d3b_audit` process: PASS;
- `chmod -R a-w` on FINAL_OUT, `out-d3b-terminal-audit-20261210-a`,
  `out-d3b-terminal-audit-20261210-b` and `staged-d3b-audit-20261210-a`.

Capture `captures/f1b-20261210a.log`. Post-chmod modes:
`dr-xr-xr-x` FINAL_OUT, `dr-xr-xr-x` out-a, `dr-xr-xr-x` out-b,
`dr-x------` staged. The outputs remain on deepthought; nothing was moved.

## F2 — m4 provenance

- m4 launcher `m4-20261210c/run.sh`, sha256
  `f3d3e4d4aa826411cc3eac58f5d5c6c1eb641c7504932108f50587ee770e4aa7`,
  committed here as `captures/m4-20261210c-run.sh`.
- D.3a audit output:
  `/work/dwong/d3a_audit_20261130/out-d3a-terminal-audit-20261201-a`; its
  `cache.jsonl` sha256 is
  `4b68950c72d325673f1c4ce9afae7021197168671651f2933fa8bbed8449d43a`,
  which equals the published D.3a value `4b68950c…`
  (`docs/r1/reports/d3a_terminal_audit_20261201/RECORD.md`).
- D.3b audit output:
  `/work/dwong/d3b_audit_20261210/out-d3b-terminal-audit-20261210-b`; its
  `cache.jsonl` sha256 is
  `74adc47696170ac273b72a0fa4edf35538182b6ed8512d780a023ee560db5084`,
  sealed inside audit seal `d99f0cee…`.

This is provenance only; neither cache file is copied into the repository.

## F3 — relay of the frozen output

`docs/r1/reports/d3b_final_20261210/` holds the six FINAL_OUT files and
`SHA256SUMS`, byte-for-byte as sealed:

| File | sha256 |
| --- | --- |
| `analysis.json` | `91d50b8c12187b29ef195d8e5567251ba4f3bf8e598ecf1a5511968028018989` |
| `analysis_started.json` | `b42015feffcbbdecd4c738820fddcb2cd36e5652d9fc87aa1b93f4437f6430ac` |
| `COMPLETE.json` | `c9c35c41a3b5acf5bec7cda94402cc0c74eab557c6266add99bbc99ac3cd088c` |
| `r1_d3_outcome_v2.json` | `81be8b5a03ad9ca7e404531cf24e781e51653c771c34f43d983ca88e09a73ea5` |
| `results.json` | `a6e8839709e4da18a690e85dc5f5fa2ddcf391832f819d549ac0f112bd104be0` |
| `signed_d3b_note.md` | `3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4` |
| `SHA256SUMS` | **`14d24ef5d08fcdc35bfcf4a0c199c1367b9c032b39f7e095cf79df9aa5124fe1`** |

In this directory `sha256sum SHA256SUMS` returns `14d24ef5…` and
`sha256sum --check --strict SHA256SUMS` returns `6/6 OK`.

`AUTHOR_TABLE.md` is filled field by field from `results.json` alone
(`sha256 a6e88397…`): the four arm rows, the five paired intervals in file
order, and the infrastructure line. `unmeasured` and `n/a` are copied as
written. No estimate was recomputed, rounded or interpreted.

## Review

The finish record was ACCEPTED by the independent review `64505785`
(conditions F1–F3, which this record closes). The relay itself is routed to a
fresh reviewer; its verdict is in the `coord/compute` report that carries this
branch tip, not in this file.

## Tests and checks

- `sha256sum --check --strict SHA256SUMS` in the committed relay directory:
  6/6 OK; `SHA256SUMS` = `14d24ef5…`.
- F1 block and its remaining checks: PASS, with the disclosed three-file
  count deviation above.
- `chmod -R a-w` verified by mode listing.
- No repository code, signed file, production byte or chunk record changed;
  this is a records-only deliverable, so no code suite is implicated.

## Idle, running elsewhere and blocked

- **Running here:** none. The F1/F2/F3 steps are short read-only or copy
  steps; no job is left running.
- **Running elsewhere:** Step5 `infer`/`freeze` finished at 22:55:46Z
  (exit 0, `FREEZE.json` `5cdb43dc…`); its acceptance is a separate card
  (`compute/20261209-01`) and it is not scored.
- **Idle:** deepthought CPU lane, Ada card lane (other users' processes only),
  TASL-2, TASL-7. No Paper B HTCondor job.
- **Blocked:** Step5 `score` on the independent `FREEZE.json` acceptance;
  publication of this relay to `main` on the coordinator.
