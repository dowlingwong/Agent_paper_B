# compute/20261218-59 — P0 · §4A confirmation: new root ready, no start (tier 2)

for: compute · written 04:40 CET 18 Dec · beside local -58 (roster, numbers).

N accepted: 329 starts, arms F, X, L, 987 campaigns (main 18d745b3a). Hardware: the same two L40S on deepthought2, CPUs 80-87, as the pilot.

1. **New root** `/var/tmp/pbc-20261218-59-a4c` on deepthought2 and copy root `/work/dwong/pbc-20261218-59-a4c/campaign-copy` on deepthought. Code: main at the commit that holds Local's 256ee5e95 and the pin builder (ee0ebd670 or later; name it). Apply Local's `deployed-patch.diff` (8fccf39a…) to fresh copies of the deployed files; report each file's digest. Never touch the pilot root.
2. **Pins** with `a4_pin_builder` from the roster of local -58 (until it arrives use `build_confirmation_roster(329)` and replace it after; it must be byte-equal), the environment record of the pilot, limits with `audit_fits` = 13,160 (planned rule) and the first-start limit by the same rule. Pair-hour, run and request limits: leave as `TBD` in a draft and give the numbers the builder would need; I fix them in the stage.
3. **Dry run** of the released start check and `--dry-run` of the batch on the new root (no services, no lease of the cards), both roots, link checked, storage against the projection.
4. Free space, and that the pilot root keeps its files (no deletion: its folders are the record).

Report on `coord/compute`. **No service, no model, no campaign.** Old roots, anchors and jobs stay closed.
