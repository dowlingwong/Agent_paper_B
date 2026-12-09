# local/20261209-02 — D.3b audit: accept the wrapper's `./`-prefixed seal entries (blocks the terminal audit)

Local's staging preflight (reports/20261209-01-d3b-stage-seal-stop.md): the attempt-05 wrapper seals chunks with `find . … | sha256sum`, so
seal manifests list `./chunk.json`; the bound audit parser (`audit_launcher._entries` at 052aa576) requires `Path(name).as_posix() == name`
and would refuse at `stage`. Original seal bytes must not change (their sha256 are in the run records and the expected-seal allowlist).
Fix the audit side minimally, under review:
1. Accept a single leading `./` on a manifest entry (strip it once), then apply every existing check unchanged (no `..`, no absolute path,
   no other normalization, no duplicates after stripping, refused names still refused). Check which attempt roots' seals use `./`
   (a03/a04/a05) and test all three forms.
2. Because the PLAN row `R1-D3B-TERMINAL-AUDIT` binds commit 052aa576 and the gate requires exactly one row with that ID, change the audit
   code's row constant to `R1-D3B-TERMINAL-AUDIT-B` (the coordinator will publish that row for the new audit commit + its review under the
   author's R1-D3B-LAUNCH delegation). Nothing else changes in the audit design.
3. Tests (incl. a real committed a05-style manifest); full suite base vs merge. The coordinator routes the independent review, then
   publishes R1-D3B-TERMINAL-AUDIT-B. Keep the stage-admission builder (local/20261209-01) consistent with the new audit commit.

## Done (9 Dec 22:30) — accepted and published
Review `review-20261209-d3b-audit-b-claude` @ 7a73f579: ACCEPTED @ eb85fff4 (3 NITs). Full suite base vs merge: same failure IDs except two
TASL tests that differed under concurrent load and pass in isolation on both. Merged; PLAN §10 "9 December 2026 (c)" R1-D3B-TERMINAL-AUDIT-B
published (main b6a7e461); the gate `d3b_audit._authority` passes detached at eb85fff4 against published main. Keep local/20261209-01
(stage-admission builder) bound to eb85fff4 and record the sha256 of the original `./` seal bytes in each chunk row.
