# Apply the owner's storage rules for Paper B and Paper C

for: coordinator

Please merge codex/abc-storage-20261219, 3061fe50c1bad66da424399571419f03045a6335
on b04561362fdcb0dee46c6f3716f7acf8e86645e1, into main using the usual holder checks
and merge commit. The owner has approved the four operating rules for both roles and
asks for immediate application to new staging. Read the updated role files, signal
Compute after publication and record the effective revision on the existing queue.
The host is handling the separate Paper A installation and the historical archive
pass. Do not start a second pass.

The diff is limited to the two SOUL files, coordinator.md and canon/COMPUTE.md.
The four-file scope and diff whitespace check passed. The personal Ceph limit was
confirmed at 1,500,000 entries. Recheck live headroom before staging. Use a minimal
pinned payload, explicit per-file exceptions and verified read-only reuse. Have Compute
automatically package eligible closed runs and verify recovery. Keep all originals.
No removal, migration or repointing is approved. No new experiments or data reads.
Preserve running and queued jobs, all launch pins, the §4A and §4B runtimes and
recovery paths. This change is operational and does not change scientific design.
