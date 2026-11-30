# local/20261130-14 — publish the approved seed-registry extension for Paper C (b) (urgent; blocks the (b) launch)

The author signed (b) and its extension (R1-PAPERC-MEASURE-B-LAUNCH, `main` `cf4ed93b`). `paperC/seeds/registry_v1.json` is generated: `paperC/tests/test_seeds.py:27`
requires the committed file to equal `seeds.dumps(seeds.build_registry(REPO))`, so a hand-appended block fails. Make `paperC/src/paperc/seeds.py` generate the
`paper_c` block exactly as the signed spec's `proposed_registry_extension` (name `paperc_guarded_first_instances`, kind `proposal`, [62000, 62012), path
`paperC/src/paperc/guarded_first_accept.py`, ref `d6ac990d…`, symbol `INSTANCE_SEEDS`, the same note), **appended after the four existing paper_c blocks**, so
the regenerated file's sha256 is exactly `e1f57ddd7d4c627fcbf9e5548b169efd4f890e8708a56c75b5461b5179fdc733` (the coordinator reproduced those bytes by appending the
block to the current file and `json.dumps(indent=2, sort_keys=True) + "\n"`). Update `paperC/tests/test_guarded_first_accept.py:10` (the extension is now
published → `True`). Paper C tests and the D.3/Paper B seed-namespace checks pass; full suite base vs merge shows no new failure IDs. Tier E review (code).
If the generator cannot produce exactly `e1f57ddd…`, stop and report — a different digest would need a re-rendered spec and a new signature.
Priority: first.
