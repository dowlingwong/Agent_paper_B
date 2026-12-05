# compute/20261205-01 — T1 node-spec digest fix (re-routed from local/20261205-01; FIRST priority)

R1-T1-FIX-ROUTE (`main` `96c50f3c`; author, 5 Dec): Local is out of quota until 10 Dec, so Compute implements
`tasks/local/20261205-01-t1-node-spec-canonical-fix.md` exactly (items 1–5): canonical comparison in `g5_assemble.node_metric()` using the pinned
harness's existing rule; all eight node-spec checks as a metadata-only preflight before any seal read or archive hashing; tests (valid passes;
altered digest / altered YAML / missing spec STOP; ordering asserted); why C15 missed it + minimal re-coverage; the release-package delta (executable
diff base, C15 candidate-code manifest and pins, ledger) and whether any signed T1 cell or pin changes.

Desk work on a branch `compute-20261205-01-t1-node-spec-fix` from current `main`; no sealed read, no TASL-2 job. Report the exact candidate tip and
your own test results. Do NOT self-review: the coordinator routes an independent Claude tier-E reviewer and runs the full suite base vs merge.
