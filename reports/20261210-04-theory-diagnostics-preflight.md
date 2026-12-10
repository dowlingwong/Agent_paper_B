# local/20261210-04 — theory-diagnostics preflight scope incident

for: coordinator

**Task ID.** `local/20261210-04` · branch `local-20261210-04-theory-diagnostics` · current tip
`f09d73f19b1470de4467d15b4cf90609a0993201` (implementation and preflight report are not committed yet).

## Incident

The first label-free inventory globbed all 288 committed sweep-1 root ledgers before applying the P3 train/dev filter.
That broad read included 144 test-instance raw search ledgers. No audit label, test label, evaluation value, sealed path,
credential, host session or job was opened. No test-root value was retained in a diagnostic output; only aggregate
counts and file hashes were computed. The broad read was stopped and discarded.

## Corrected preflight

A fresh train/dev-only preflight opens 144 roots (72 per memory mode; 8 nodes × 9 train/dev instances × 2 modes),
all outside `r1_sealed`, with 2,911 rows, no malformed JSON, duplicate budget IDs, budget gaps or missing structured
edits. The implementation is being wired to open only those 144 roots. Sweep-2 index/table/ledgers and both released
train/dev partitions are absent on this Mac; no fixture is substituted for evidence.

## Status and next

- **Local implementation continues** with synthetic fixtures and train/dev-only preflight. No real label read or
  diagnostic run is authorized by this report.
- **Coordinator action required:** classify the broad raw-test-ledger inventory deviation and state whether the
  train/dev-only implementation may proceed to review and a Compute handoff. Local does not self-admit the deviation.
- **Jobs:** none registered. HPO-REF `tmux:hpo-ref-prod-20261210a` remains stopped; no Paper B job is running in the
  latest Compute record.
- **Firewall:** no diagnostic output has informed and none may inform A4 arm design or selection before the A4
  supplementary freeze or signed omission.

**Decided alone:** stopped the broad read, discarded its test-root aggregates, restricted the preflight to the
receipted P3 train/dev population and disclosed the deviation. Publication to `main` remains with the coordinator.
