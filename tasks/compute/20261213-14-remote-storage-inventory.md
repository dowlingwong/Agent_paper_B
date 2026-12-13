# compute/20261213-14 — remote storage inventory on all hosts (READ-ONLY; basis for a remote storage protocol)

The Mac has a storage/backup protocol (docs/r1/runbooks/STORAGE_AND_BACKUP_PROTOCOL_20261210.md); the SSH hosts do not. Produce, read-only,
per host (deepthought + shared /work and /ceph, deepthought2, TASL-2, TASL-7, Ada): filesystem size/free (`df -h` of every path we use,
home and system disk incl. Ada `/`), `quota -s` where it exists, and a table of every directory we own (user dwong/dowling/zli538) with
size, last-modified, and class: EVIDENCE (sealed run/campaign dirs, receipts, ledgers, frozen artefacts, release roots, gate/C1 scenes —
cite the PLAN row/note that binds it), ACTIVE (a running job or a launch staging path), SCRATCH (old checkouts, pytest tmp, caches, pip/conda
caches, superseded attempt dirs not bound by any note), UNKNOWN. Note which evidence exists only on one host (no second copy). Use `du -sh`
with care on shared filesystems (nice/ionice; skip other users). Delete, move or compress NOTHING. Report with totals per class per host
and the top 20 SCRATCH candidates. Priority: after -10/-09, in parallel with -13 when idle.

## 13 Dec — protocol approved (R1-REMOTE-STORAGE-PROTOCOL, main e2dc93b4; docs/r1/runbooks/REMOTE_STORAGE_PROTOCOL_20261213.md)
Classify per the protocol's four classes and cite the binding for each EVIDENCE path. After the coordinator clears the SCRATCH list (written on
this card), remove only cleared items one at a time with a log. The coordinator pulls EVIDENCE to the drive (you provide host-side manifests:
`find <dir> -type f -print0 | sort -z | xargs -0 sha256sum` per evidence dir, written next to it, not inside sealed partitions).
