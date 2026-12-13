# compute/20261213-15 — P0 read-only: confirm the sealed sweep-1 table hash for the gate template (small; do before other cards)

On deepthought, read-only (no partition, no label file): sha256 of `/ceph/srv/dwong/paperb/b2-ab79b4ce-20261119T002306Z/table/proposals.jsonl`
(and build.json if present) vs the hash the committed sweep-1 test receipt binds (b713c423…; docs/r1/reports/release_20261212/RECEIPT_sweep1_test.json
on main) and vs `/work/dwong/htcondor_prep_20261114/w2_3_rebuild_20261115/tables/c3_features_v3_20261115T232007Z/proposals.jsonl` (d0048567…).
Also list every table path each of the three test receipts binds. Report hashes only, `for: local`.
