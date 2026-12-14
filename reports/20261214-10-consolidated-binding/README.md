# compute/20261213-10 — consolidated D.3c launch-binding fix (candidate for tier-E)

**Task.** `compute/20261213-10`, coordinator ruling of 14 Dec ~06:45: one consolidated change set on a
new commit off `2bd42a46`.

**Status: code, tests, independent review and the TASL-2 value-free suites delivered for tier-E.
No lease, GPU, model load, sidecar start, campaign, release or protected read; no attempt 4.**

**Base SHAs when this delivery started.** `origin/main` `dceffdd786a99481bb62b21486ad6ad9a2a82adc`;
`origin/coord/coordinator` `f0fc51fb`; `origin/coord/compute` `00b282c47`. Branch base `2bd42a46`
(the M-1 delivery accepted by the coordinator at 05:30).

**Branch / commit.** `compute-20261214-10-consolidated-fix` @
`c2bdf9aa8d2b6072f76d903c53140727d22e0ed5`, parent `2bd42a462cd403fefda8a207b80099e4f7bbecdb`.
Tree `626c37d7e91e0053d41e6245f7f266cb1a61d4c8`.

**Scope.** Engineering code and tests only. No lease, GPU, model load, sidecar start, campaign, release
or protected read was used for this commit. The TASL-2 run is a value-free test job.

## What changed

1. **Sidecar launcher no longer hard-codes the paper commit.**
   `docs/r1/reports/20261214-10-consolidated/evidence/d3c_sidecar_launcher.py` (deployed copy of
   revision B, sha256 `42086633…`) removes `PAPER = "2bd42a46…"`; `verify()` accepts a 40-hex
   `spec["paper_commit"]`, and `main()` checks `git -C <paper> rev-parse HEAD == spec["paper_commit"]`
   (the existing live-checkout check). No other launcher constant or check changed.
   New launcher sha256:
   `d62fa66a0885fd25458c41353fc7c4ef1f55115dfce509a3868a415f52dd5851`.

2. **Pin supersessions are explicit.** The launch-binding addendum
   (`r1_d3c_launch_binding/v1`) now binds `pin_supersessions`:
   `{pin_key: {from_sha256, to_sha256, plan_row}}`. `_validate_prior_attempts` allows a prior record's
   `pins` to differ from `spec.pins` only at keys in that map and only where the prior value equals
   `from_sha256` and the launch value equals `to_sha256`; all other pins, hardware, harness, launch id
   and ordering are unchanged. The map is shape-checked on load, key-checked against `spec.pins`, and
   `to_sha256` must equal the launch pin. The driver key is not in `spec.pins`, as the M-1 report
   established.

3. **Tests.** Four regression tests cover the required cases: listed key PASS, unlisted key STOP,
   `from_sha256` mismatch STOP, `to_sha256` mismatch STOP.

## Pinned files touched

| Pin | File | Why |
|---|---|---|
| paper file pin / addendum `driver_sha256` | `r1/c3/d3c_smoke.py` | prior-attempt pin-supersession logic and addendum schema |
| addendum `pins.sidecar` | `docs/r1/reports/20261214-10-consolidated/evidence/d3c_sidecar_launcher.py` | hard-coded paper commit removed |

No other pinned file (paper or harness) changed.

## Hashes

| Item | sha256 |
|---|---|
| `r1/c3/d3c_smoke.py` (new driver) | `95aeb575913005ec4b42add79f16e74fbb2542b286e3b48ccb0fb0b07594b525` |
| `r1/tests/test_d3c_smoke.py` | `90c64f6b8e061d48f6ee772a062898582ebf8b1fc6c1f7ddd4d835e5b25130f7` |
| sidecar launcher (new) | `d62fa66a0885fd25458c41353fc7c4ef1f55115dfce509a3868a415f52dd5851` |
| old driver `83d68cce…` | `83d68cce061b2e7d9c6a3cc79e85b8f4cec98d9c3621bda2eb5618ac52dbbd7d` |
| old sidecar `42086633…` | `42086633e476f0686ca17205a1c6377a680f3acfa26e0182fe46e84dc72af8f7` |

## Tests (TASL-2, value-free)

Interpreter `torch312-np244` (Python 3.12.16, NumPy 2.4.4), harness `100dd560`, static harness
`0af0a49c`, tip `c2bdf9aa`, base `8d7b1a3e`. Fresh clones of the pushed branch; no lease, no GPU,
no model, no sidecar and no campaign. Remote name `d3c-consolidated-20261214e`; root
`/home/dowling/r1_tracks/d3c_consolidated_20261214e`; `DONE 2026-12-14T06:29:21Z`.

| Lane | Result |
|---|---|
| fixture-static | 5 passed, 0 skipped |
| fixture-launch | 1 passed, 0 skipped |
| feature-bytes | 18 passed, 0 skipped |
| audit-readiness | 12 passed, 0 skipped |
| smoke-driver | 51 passed, 0 skipped |
| noise-floor | 2 passed, 0 skipped |
| t0-identity | 2 passed, 0 skipped |
| **focused total** | **91 passed, 0 failed, 0 skipped** |
| matched full suite | base `8d7b1a3e` 59 failed / 6 errors / 5,958 passed / 145 skipped; tip `c2bdf9aa` 59 failed / 6 errors / 6,368 passed / 138 skipped; `new_failure_error_ids: []` |

Matched-suite receipt `matched-suite.json` sha256
`0787fbb1e21a9012ded905e7e8e9509affa163b6348aee39b7c1ccd8bfa1aa9d`; final-fixture receipt
`final-fixture/receipt.json` sha256
`d378e68046c0b591d999772721c0fc96fb58ad8e9702257f080d76d32c2cd086`. Exact suite command:
`python -m pytest -q -p no:cacheprovider -rfE --continue-on-collection-errors r1/tests`.

## Review

Independent review of the code commit and the four required pin-supersession cases (`REVIEW.md`,
fresh agent `d3c-consolidated-review` that did not write the change): **ACCEPT**, no blocking issue;
minor M1–M4 are test-coverage/evidence notes, not correctness defects. The reviewer also ran
`test_d3c_smoke.py` (50 passed, 1 Linux-only skip on the Mac) and `test_d3c_runner.py` (19 passed).

## Evidence

| Item | Value |
|---|---|
| Code branch | `compute-20261214-10-consolidated-fix` @ `c2bdf9aa8d2b6072f76d903c53140727d22e0ed5` (pushed) |
| Base | `2bd42a462cd403fefda8a207b80099e4f7bbecdb` |
| Tree | `626c37d7e91e0053d41e6245f7f266cb1a61d4c8` |
| Diff | 3 files, +278/−6: driver, test file, deployed-launcher copy; `git diff --check` clean |
| Remote name / root | `d3c-consolidated-20261214e` / `/home/dowling/r1_tracks/d3c_consolidated_20261214e` on TASL-2 |
| Remote launcher script | `d3c-consolidated-20261214e.sh`, sha256 `65f684e1861c9ea41e64169e503cd7522380218b6fb5f313d35bc4a33cf966ba` |
| `prep-summary.json` | sha256 `296275a92a69844b8e6c54ff388b589601c8a5aa43a7ef96f8b651080e4ab21f` |
| `driver.log` / `run-record.txt` | sha256 `f57188138990c7359c5adddc8e6e561a4e11460b7ae03b12ce349f8a461babd3` / `740a399f6f31aebf9490f339cf0c362d55abd7e4381af58d67aaf6e385ad6757` |
| Evidence seal | `SHA256SUMS` (subset seal; all 23 remote-root files re-hash identically on TASL-2) |

## Next

The coordinator records the driver and sidecar supersession rows and routes tier-E. Only after
ACCEPT does the launch-04 preparation rebuild the final-fixture, launch-fixture, focused and
matched-suite receipts at the accepted commit, write `prior-attempts-v4`, `runtime-04`, `launch-04`
and addendum E, and run the extended Gate A (static walk plus the driver's complete value-free
pre-lease sequence) on the final bytes. No proposer, lease or driver run before then.
