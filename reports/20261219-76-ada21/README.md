# compute/20261219-76 addendum 21 · technical STOP

compute-20261219-76-d3c-budget 051257076d789a2fbc8460fff8c2434825a6d839 directly on ce4e724180f709aea6e359dc64bb1e4106ebd428. Main 034b1556130db911437293a8224c0042faf62c81, queue 2ff1bfed8c8b3cebbb864c402d5e31987038c134. Local 4fd190123 NOT ACCEPT on parent. New tip needs Local recheck. Keep D.3c P2 STOPs, attempts, limits and teardown unchanged. No submission, host configuration, live scope exercise, GPU or study access.

## Changes and remaining proof

- Require launch inputs --run-dir (private owned canonical child of Ada D.3c root), --run-key, --attempt-id, --gpu-uuid (single leased UUID), --scope-unit (fresh per-run pbc-d3c-<32hex>.scope pinned in runtime), plus driver --runtime. Refuse missing or conflicting inputs before spawn. Wrapper retains the binding and compares the durable record with the live scope and boot on stop even when caller environment is absent. Ambiguity holds without signalling.
- Delegate=yes. Verify the signed paths against the actual scope. Move leader to driver before enabling memory and pids at root. Set workers memory and zero swap on the nested workers group. Both runner and audit use that parent for fresh ar_* children. Sidecar inherits driver placement. At preparation and resource construction compare recursive cgroup.procs membership against the leader and all thread descendants. Quiescent snapshots only. No continuous guarantee against migration or proof of live teardown.
- Ada read-only 21:08:27 UTC saw systemd 249 and memory pids on app.slice. Whether the transient user scope permits delegation, nested creation, controller writes, fork/join and complete recursive cleanup remains unproved. Require live evidence before reliance. No change to RuntimeMaxSec 8380, grace 3 or scope-only teardown. Keep other deployment and binding holds.
- Mac pbc-20261219-76-ada19-runtime PID 1638 and Ada receiver 1194027 remain one transfer. Correct cwd and 20819 manifest lines, Mac subsequently 21000 files / 5304404265 bytes. Preserve stream. Next combined query no earlier than 21:13:27 UTC.

## Tests and fixture scope

Local unchanged attack 63783a4699e83882ff74ad9aaff8c7607f994b18, file SHA-256 2ab81eaf2493bf27b23a813bdf327d6f9bcbbc116f302766adb81ce045ed4e85. Seven of eight pass. test_production_workers_still_join_sibling_cgroup_outside_scope supplies two external siblings, requires validation to return normally, then asserts the original worker string descends from a hard-coded unit absent from its inputs. Candidate rejects at validation. Local needs to resolve this assertion before acceptance. Added direct tests for refusal and valid limits on all nodes, exact recursive membership with missing and extra PIDs, missing launch fields, captured pre-spawn environment and durable stop fallback. Focused q21e.log 21 passed, one failure above.

No edits to the nine failing wrapper cases. Eight use stub launches without the mandatory binding and one requests termination of a bare subprocess without a verified scope. None specifies sibling paths. Preserved these failures rather than bypassing identity or ownership. Fixture edits:
1. test_d3c_production shared synthetic runtime uses driver and workers beneath one job unit.
2. PD4 temporary filesystem uses the same layout.
3. Separate previously passing test_wrapper_spawns_driver_with_host_hard_limit_prefix now supplies the required job layout, private run directory, test UUID and identities. Original prefix and payload assertions retained.

Final tip targeted rerun of all wrapper, scope and unchanged Local tests plus PD4 and process-sidecar checks gave 27 passed, 10 failed (the nine and the rejected sibling input). Development run of production, wrapper, scope, smoke, revision6 and Local began before final corrections and gave 168 passed, 12 failed, 1 skipped and 2 subtests passed. Its two other failures passed on final. No full suite claim. Raw logs retained in /Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/work-rbc-75-add45 per local.sha256.

Release after clean push under /Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/ with no remaining slot dependencies. wt-report-round-close-x-20261215T1940Z at 051257076d789a2fbc8460fff8c2434825a6d839, wt-report-round-close-v-20261215T183057Z at this report commit. Reviewers require owner release, verified full detached SHA and worktree_budget.py --check-reuse. No additions. Inherited compute-20261209-round155 b787b04b9bc52df53fcedafec55c928a1e639bcf still needs index and tree reconciliation before collection.
