# `compute/20261213-10` — consolidated D.3c launch-binding fix (delivered for tier-E)

**Task.** `compute/20261213-10`, coordinator card of 14 Dec ~06:45 (`origin/coord/coordinator`
`19b2a185f`): one consolidated change set on a new commit off `2bd42a46`, implementing the ruling
after the launch-04b prior-pins STOP (report `14169cf7` / `00b282c4`).
**Status: code, tests, independent review and the TASL-2 value-free suites delivered; tier-E pending.
No lease, GPU, model load, sidecar start, campaign, release or protected read; no attempt 4.**

**Base SHAs when this delivery started.** `origin/main` `dceffdd786a99481bb62b21486ad6ad9a2a82adc`;
`origin/coord/coordinator` `f0fc51fb38e742321bf54085a8de5b0a79cda906`; `origin/coord/compute`
`00b282c47be37745c440c3d81cbb9a8bf88ee26c`. Code base `2bd42a462cd403fefda8a207b80099e4f7bbecdb`.

**Next action stated before the work.** Build one consolidated commit off `2bd42a46` that (1) removes
the launcher's hard-coded paper commit and reads it from the bound launch spec, (2) binds explicit
`pin_supersessions` in the addendum and enforces them in `_validate_prior_attempts`, (3) covers the
four required cases with regression tests, then re-run the focused and matched suites on TASL-2 with
zero skips and no new FAILED/ERROR ids. No lease, GPU, model or campaign.

## Result (five lines)

- **Consolidated fix PASS as a candidate.** New commit `c2bdf9aa` off `2bd42a46`: the sidecar
  launcher's hard-coded paper commit is gone (it reads and verifies `spec["paper_commit"]` against the
  live checkout HEAD), and prior-attempt pin differences are accepted only where the addendum's
  `pin_supersessions` map matches `from_sha256`/`to_sha256` exactly.
- **Four regression tests** cover listed key PASS, unlisted key STOP, `from_sha256` mismatch STOP and
  `to_sha256` mismatch STOP; the driver key is not in `spec.pins`, confirmed.
- **Focused lanes on TASL-2: 91 passed, 0 failed, 0 skipped** across all seven lanes.
- **Matched full suite on TASL-2 (base then tip): 0 new FAILED/ERROR ids.** Base `8d7b1a3e`
  59 failed / 6 errors / 5,958 passed / 145 skipped; tip `c2bdf9aa` 59 failed / 6 errors / 6,368
  passed / 138 skipped; `new_failure_error_ids: []`.
- **Independent review: ACCEPT**, no blocking issue. Minors M1–M4 are test-coverage/evidence notes,
  not correctness defects.

## What changed (`2bd42a46..c2bdf9aa`, 3 files, +278/−6)

| File | Change |
|---|---|
| `docs/r1/reports/20261214-10-consolidated/evidence/d3c_sidecar_launcher.py` | deployed copy of revision B: `PAPER = "2bd42a46…"` removed; `verify()` accepts a 40-hex `spec["paper_commit"]`; `main()` checks `git -C <paper> rev-parse HEAD == spec["paper_commit"]`. Other constants/checks unchanged. Old `42086633…` → new `d62fa66a…`. |
| `r1/c3/d3c_smoke.py` | +64/−6: addendum schema requires `pin_supersessions`; shape/key/`to_sha256` checks; `_validate_prior_attempts` allows a prior record's pins to differ only at listed keys with exact `from`/`to`; all other pins, harness, hardware, launch id and ordering unchanged. Old `83d68cce…` → new `95aeb575…`. |
| `r1/tests/test_d3c_smoke.py` | +57: four pin-supersession regression tests. |

The only pinned files touched are `r1/c3/d3c_smoke.py` (paper file pin / addendum `driver_sha256`) and
the sidecar launcher (`pins.sidecar`). No other paper or harness pin changed. `git diff --check` clean.

## Tests

### TASL-2 (Python 3.12.16, NumPy 2.4.4, harness `100dd560`, static harness `0af0a49c`, value-free)

Fresh clones of the pushed branch; interpreter
`/home/dowling/r1_tracks/d3c_smoke_20261213b/envs/torch312-np244/bin/python`. No lease, GPU, model,
sidecar or campaign.

| Lane | Result |
|---|---|
| `test_d3c_fixed_smoke_fixture.py` (static harness) | 5 passed, 0 skipped |
| `test_d3c_per_call_integration.py` (launch harness) | 1 passed, 0 skipped |
| `test_d3c_c4_features.py` | 18 passed, 0 skipped |
| `test_d3c_audit.py` | 12 passed, 0 skipped |
| `test_d3c_smoke.py` | 51 passed, 0 skipped |
| `tests/trackg/test_trackg_noise_floor.py` (2 selected) | 2 passed, 0 skipped |
| `tests/trackg/test_trackg_t0_identity.py` (2 selected) | 2 passed, 0 skipped |
| **focused total** | **91 passed, 0 failed, 0 skipped** |

Matched full suite (same interpreter, harness and environment; exact command
`python -m pytest -q -p no:cacheprovider -rfE --continue-on-collection-errors r1/tests`):

| Run | Failed | Errors | Passed | Skipped | New FAILED/ERROR ids |
|---|---:|---:|---:|---:|---|
| base `8d7b1a3e` | 59 | 6 | 5,958 | 145 | — |
| tip `c2bdf9aa` | 59 | 6 | 6,368 | 138 | **none** |

`matched-suite.json` is the machine-readable receipt; `new_failure_error_ids` is `[]`.
Feature-byte host-tokenizer digests PASS; final-fixture receipt regenerated at `c2bdf9aa`.

### Desk (macOS; independent reviewer, not the author)

`r1/tests/test_d3c_smoke.py`: 50 passed, 1 Linux-only skip; `r1/tests/test_d3c_runner.py`: 19 passed.

## Evidence

| Item | Value |
|---|---|
| Code branch | `compute-20261214-10-consolidated-fix` @ `c2bdf9aa8d2b6072f76d903c53140727d22e0ed5` (pushed) |
| Base | `2bd42a462cd403fefda8a207b80099e4f7bbecdb` |
| Tree | `626c37d7e91e0053d41e6245f7f266cb1a61d4c8` |
| New driver sha256 | `95aeb575913005ec4b42add79f16e74fbb2542b286e3b48ccb0fb0b07594b525` |
| Previous driver sha256 | `83d68cce061b2e7d9c6a3cc79e85b8f4cec98d9c3621bda2eb5618ac52dbbd7d` |
| New sidecar launcher sha256 | `d62fa66a0885fd25458c41353fc7c4ef1f55115dfce509a3868a415f52dd5851` |
| Previous sidecar launcher sha256 | `42086633e476f0686ca17205a1c6377a680f3acfa26e0182fe46e84dc72af8f7` |
| New test-file sha256 | `90c64f6b8e061d48f6ee772a062898582ebf8b1fc6c1f7ddd4d835e5b25130f7` |
| `matched-suite.json` sha256 | `0787fbb1e21a9012ded905e7e8e9509affa163b6348aee39b7c1ccd8bfa1aa9d` |
| Final-fixture receipt sha256 | `d378e68046c0b591d999772721c0fc96fb58ad8e9702257f080d76d32c2cd086` |
| `prep-summary.json` sha256 | `296275a92a69844b8e6c54ff388b589601c8a5aa43a7ef96f8b651080e4ab21f` |
| Review | `REVIEW.md` in this directory; independent reviewer `d3c-consolidated-review`; **ACCEPT**, no blocking issue |
| Evidence directory | `reports/20261214-10-consolidated-binding/evidence/` on `coord/compute` |
| Evidence seal | `SHA256SUMS` sha256 `738f7ef75838ca1c187ada30f85d798665b545b008937b1e8e892a8ca2dc4e71` (25 entries; all 23 remote-root files re-hash identically on TASL-2) |
| Remote name / root | `d3c-consolidated-20261214e` / `/home/dowling/r1_tracks/d3c_consolidated_20261214e` on TASL-2 |
| Remote launcher script | `d3c-consolidated-20261214e.sh`, sha256 `65f684e1861c9ea41e64169e503cd7522380218b6fb5f313d35bc4a33cf966ba` |
| Remote terminal | `DONE 2026-12-14T06:29:21Z`; `run-record.txt` `finished_utc 2026-12-14T06:29:17Z` |
| Journal | `intent` then `submitted` recorded before launch (key `d3c-consolidated-20261214e`, TASL-2, tmux) |

## Pins for addendum E (launch-04)

- `driver_sha256` → `95aeb575913005ec4b42add79f16e74fbb2542b286e3b48ccb0fb0b07594b525`; supersedes
  the signed-note pin `d44cb10f…` and the M-2 row's `83d68cce…`. A **new** supersession row is required
  (the M-2 row only covered `d44cb10f → 83d68cce`).
- `pins.sidecar` → `d62fa66a0885fd25458c41353fc7c4ef1f55115dfce509a3868a415f52dd5851`; supersedes
  `ac192057…`.
- The addendum's `pin_supersessions` must list both keys with `{from_sha256, to_sha256, plan_row}`;
  prior-attempts-v4 keeps `paper_commit: e277cf48…` on launch-01..03 rows and the launch commit stays
  `2bd42a46` (this fix is a descendant; the driver itself is not in `spec.pins`).
- The deployed sidecar runtime on TASL-2
  (`/home/dowling/r1_tracks/d3c_smoke_20261213a/runtime/d3c_sidecar_launcher.py`) is still
  `ac192057…`; it must be replaced by the reviewed `d62fa66a…` copy and rehashed before Gate A.

## Review and next

Independent review (fresh agent, did not write the change) is **ACCEPT**, no blocking issue. It
inspected the launcher against revision B, the addendum schema and validation, the prior-attempt pin
path and the four tests, and ran the focused driver suites on the desk.

Minors, all non-blocking: **M1** the `to_sha256` mismatch test stops at the addendum-level check, so
the redundant per-record `to` guard is not independently exercised; **M2** `plan_row` is a non-empty
string check, not cross-checked against a PLAN row; **M3** no launcher unit test in this checkout —
Gate A's `launcher.verify()` on the final bytes exercises it; **M4** the launch spec, runtime and
addendum must be re-pinned to `95aeb575…` / `d62fa66a…` after tier-E.

**Next:** coordinator tier-E diff check of `2bd42a46..c2bdf9aa`; then the coordinator records the two
supersession rows (driver `83d68cce → 95aeb575`, sidecar `42086633 → d62fa66a`); then, on the go,
launch-04 preparation (receipts at the accepted commit, prior-attempts-v4, runtime-04, launch-04,
addendum E, extended Gate A static walk + the driver's complete value-free pre-lease sequence,
Gate B, fresh TASL-7 proposer attestation). No lease, GPU, driver run or proposer before the go.

## Decided alone

Kept the existing delivery branch and added no new code commit beyond `c2bdf9aa`; ran the suites from
fresh clones of the pushed branch on TASL-2 with no lease or GPU; used the same interpreter, harness
and suite command as the accepted M-1 delivery so the matched comparison is like-for-like; did not
deploy the new launcher on the host because the card forbids a lease/run before tier-E.

## Idle, running elsewhere and blocked

- **Finished this round:** the consolidated code (`c2bdf9aa`, already pushed), independent review,
  and the TASL-2 focused + matched suites (remote `d3c-consolidated-20261214e`, `DONE
  2026-12-14T06:29:21Z`).
- **Running elsewhere:** none of ours. The TASL-7 proposer was released at 00:38:53Z; no TASL-2
  driver, lease, sidecar or campaign is running. `tmux` on TASL-2 shows only the standing
  `d3c-smoke-20261213b` session.
- **Blocked:** launch-04 waits on coordinator tier-E ACCEPT of `c2bdf9aa`, the two supersession rows
  and a fresh "launch-04 go". No attempt 4 and no resume of launch-03.
- **Next round should check:** `origin/coord/coordinator` for the tier-E verdict/supersession rows,
  then the launch-04 preparation card; also the still-open `compute/20261213-19` (ablation inventory
  addendum) and `compute/20261213-20` (remote scratch reclamation) cards if they are ready in order.
