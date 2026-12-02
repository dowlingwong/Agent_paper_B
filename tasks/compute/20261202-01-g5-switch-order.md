# compute/20261202-01 — G.5 switch order: finish the running Titanic attempt, then node 8, then the rest of Titanic, then addenda 2–4 (supersedes the order in `compute/20261201-08`)

Coordinator check at 01:05:54Z (TASL-2): addendum-1 `mlgym_titanic` `audits-wave1/chunk-0/attempt-1` running, 307/319 rows; job 291389 holds `gpu0`,
`cpus-0-3`, `cpus-4-7`, `cpus-12-15`. A second tmux `g5-add1-mlgym-titanic-a2-20261202` exists with an idle bash pane and no job — say what it is.
**Order (author, 2 Dec):**
1. Let the **current attempt** (chunk 0) end normally; verify its exit record (`NODE_EXIT=0`, `engine_rc 0`, `stop: null`, seal). If the next Titanic segment
   (chunk 1) has **already been submitted** by then, let it end normally too and verify it before switching. Do not submit chunk 1 otherwise.
2. **Node 8 `autoresearch_fixedtokens` next** (main note, launch base `2178bc6e`, `ar-cond7a`, `check-ar-record` rc 0): before launch, re-verify the
   **proposer** — the main-run proposer `server-1` was stopped and sealed when addendum 1 started, so bring up the main note's proposer exactly as its
   procedure requires (new server record, pinned GGUF/argv, health) on TASL-7 after Titanic's proposer is idle and stopped/sealed — and the **S13 leases**:
   the operator holder takes `cpus-0-3.lock` and `cpus-4-7.lock` for the whole job; the job takes `gpu0.lock`; record the holder PIDs.
3. After node 8 is sealed: **finish Titanic** (remaining audits-wave1 chunk 1, wave checks, campaigns-wave2, audits-wave2, seal), restoring its own
   proposer record as its addendum requires.
4. Then addenda 2, 3, 4 serially, each from its clean base with all its leases.
Report in each round: the exact step running, and what remains before the switch to node 8. Priority: standing.

**Coordinator check 01:49Z:** node 8 launched — tmux `g5-node8-ar-c1-20261202` (job holds `gpu0.lock`, pid 477124), operator holder `g5-s13-holder-20261202`
(pid 476926) holds both CPU leases, main proposer `g5-main-server2-20261202` up on TASL-7. Your report since 01:14 is missing from `coord/compute`: file it
with the node-8 launch record (holder PIDs, proposer record, Titanic chunk-0 exit verification) and explain the held HTCondor job 760186 you are inspecting
(what it is, who submitted it, under which card).
