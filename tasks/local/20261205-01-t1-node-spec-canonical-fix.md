# local/20261205-01 — T1 release: fix the node-spec digest comparison in assembly (Paper B first priority)

**Re-routed 5 Dec → `compute/20261205-01` (R1-T1-FIX-ROUTE); Local does not take this card.**

STOP record merged on `main` `60ddcbfc` (`docs/r1/reports/t1_traindev_release_20261204/STOP_RECORD.md`, r4, ACCEPTED by Compute and Local).
`g5_assemble.node_metric()` hashes the raw Git blob of each node YAML, but the signed `node_spec_sha256` values are the harness's canonical digest
(`node_template._canonical_sha256` over `yaml.safe_load(blob)`). All 8 release nodes + the AR control match canonically. Nothing was decoded or
released; seal verification hashed `mlab_cifar10`'s attempt archives before the refusal.

Build one reviewed correction unit:
1. `node_metric()` compares with the harness's existing canonical meaning at the pinned commit (reuse its rule; no new hashing convention), and a
   mismatch still STOPs.
2. Ordering: all eight node-spec checks run as a metadata-only preflight **before any seal read or archive hashing** (so a metadata failure touches
   no sealed byte); add that preflight to the release procedure against the eight pinned production blobs.
3. Tests: valid canonical digests pass; altered digest, altered YAML and missing spec STOP; the before-open ordering is asserted.
4. Say why C15's synthetic lane missed this (fixture digest convention) and give the minimal re-coverage of the changed path.
5. Update the release package: the executable-diff base, the C15 candidate-code manifest and pins, the ledger, and an exact **delta** for the author
   (what changes versus the signed batch, and whether the R1-G5-T1-TRAINDEV-SEALED-READER / R1-T1-LABELS-UNSEAL cells need any change — the
   train/dev cell binds only `release.py` @ `8af98215`).
Coordinator runs the full suite base vs merge; independent tier-E review of the exact candidate. Then I bring the author one short confirmation and
Compute reruns the release. No sealed read under this card.
