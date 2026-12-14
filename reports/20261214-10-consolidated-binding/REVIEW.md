# Independent review — consolidated D.3c launch-binding fix

**Reviewer.** A fresh agent that did not write the change (`d3c-consolidated-review`), asked for a
blocking-defect review of the diff `2bd42a46..c2bdf9aa` and the four required pin-supersession cases.

**Verdict: ACCEPT.** No blocking issues. The reviewer inspected the launcher against revision B
(`42086633…`), the addendum schema and validation, the prior-attempt pin path, the four regression
tests, and ran `r1/tests/test_d3c_smoke.py` (50 passed, 1 Linux-only skip on the Mac) and
`r1/tests/test_d3c_runner.py` (19 passed). The launcher parses.

## What the reviewer confirmed

- Only `PAPER` was removed from the launcher and the two paper-commit uses changed; `HARNESS`, `GPU`,
  `LEASE`, `MANIFEST` and `PROC` are unchanged. `verify()` validates `spec["paper_commit"]` as 40-hex;
  `main()` still checks the live checkout `HEAD` against it. No paper launch commit remains hard-coded.
- The `pin_supersessions` map is shape-checked, its keys must exist in `spec.pins`, and `to_sha256`
  must equal the launch pin. Prior record pins are checked for exact key set, unlisted differences,
  `from_sha256` and `to_sha256`; the same check is applied to prior STOPs, prior summaries and each
  prior `run.json`. An unlisted pin cannot pass and a map entry cannot be bypassed.
- The four tests (listed PASS, unlisted STOP, `from_sha256` mismatch, `to_sha256` mismatch) reach real
  guards.
- The only in-checkout addendum constructor (`_world`) includes `"pin_supersessions": {}`.
- Pinned files touched: driver `r1/c3/d3c_smoke.py` (`83d68cce…` → `95aeb575…`) and the sidecar
  launcher (`42086633…` → `d62fa66a…`). No other paper or harness pin changed.

## Minors (non-blocking)

- **M1.** The `to_sha256` mismatch test stops at the addendum-level check, so the redundant per-record
  `to` guard is not independently exercised.
- **M2.** `plan_row` is checked as a non-empty trimmed string, not cross-checked against a PLAN row.
- **M3.** No launcher unit test in this checkout; the spec-derived paper commit/live-HEAD behaviour is
  verified by inspection. Gate A's `launcher.verify()` call on the final bytes exercises it.
- **M4.** The launch spec, runtime and addendum must still be re-pinned to `95aeb575…` / `d62fa66a…`,
  and the addendum generator must add `pin_supersessions` when E is rebuilt. This is expected after
  tier-E acceptance.

## Note

The reviewer's checkout did not include the untracked `README.md` in this directory; the review covers
the code commit only.
