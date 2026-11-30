# compute/20261130-10 — launch Paper C measurement (a) now; (b) after the registry extension is published

Signed and published at `main` `cf4ed93b`: `docs/r1/authorizations/paperc_measure_a_20261127.md` (sha256 `f812aa61…`, row R1-PAPERC-MEASURE-A-LAUNCH) and
`paperc_measure_b_20261127.md` (`71888e00…`, row R1-PAPERC-MEASURE-B-LAUNCH).
**(a):** follow the note exactly (clean checkout at `9f8edcc1`, staged Sweep 1 harness `6adf3859`, fresh `origin/main` as `$PUBLISHED`, reproduce `$PLAN`
`3638543c…`, runtime `fdf2fbf3…`, 16 workers, fresh `/ceph` paths). Start only if no Paper B job needs the deepthought CPUs; yield otherwise
(R1-PAPERC-30NOV-DECISIONS (3)). Report start, progress and any STOP on `coord/compute`; seal per the note.
**(b):** wait until `local/20261130-14` publishes `paperC/seeds/registry_v1.json` with sha256 `e1f57ddd…` (the runner refuses before). Then launch per the
note and the B launch row: proposer on Ada card 2 only if no Paper B queue needs it; route R1 = your Mac two-hop (`-L` Ada 18095, `-R` deepthought 18095),
Mac kept awake (`caffeinate`) for the run; recheck CPU window, root lock, server owner/PID, GPU UUID and lease, server config and hashes, both listeners
and the endpoint digest at dispatch and after any reconnect; a lost forward is an infrastructure re-attempt of the root. No new credential. Stop the
server and forwards at the end and record the stop state.
