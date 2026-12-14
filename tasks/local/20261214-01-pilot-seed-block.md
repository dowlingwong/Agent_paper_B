# local/20261214-01 + compute — budget-pilot seed block ruling (coordinator, 14 Dec ~05:15, under R1-B-BUDGET-PILOT-COSTING)
Inputs: Local STOP c99fa0d8 (reports/20261214-18-exclusions.md; review 0b928420 ACCEPT), Compute -13 part 1 39986c1f (88 descriptors, 83 distinct
intervals). Ruling:
1. **Instance roots: one distinct seed per (task, start) = 56 distinct integers 6901–6956**, assigned in a fixed, documented order (task order as in
   design v1.1 24dea8d2, then start index). This replaces Compute's 6901–6908 × 7 (which trips the runner's uniqueness check). Not the raw
   `e1b_collect._instance_seed` formula (collides with paperC registry `e1b_instances` [100, 997)). Fix the declaration wording ("a fresh reserved
   block 6901–6956", not "sampled under the D.3 start generator") — Writer card follows once the block is frozen.
2. **Audit and verify ranges:** Local + Compute jointly propose ranges that (a) are what the reviewed generator actually emits for these 56 roots,
   (b) meet 0 of the 83 reserved intervals and each other, (c) are recorded as exact draws after the complete checks. One table; I accept or replace.
3. Compute: re-run the reserved-interval check on 6901–6956 and the final audit/verify ranges; Local: run the unchanged runner's uniqueness /
   collision checks on the full 56-root map (synthetic sentinel, no real roster launch).
4. Scheduler admission and manifest serialization: Local proposes the default it recommends (one paragraph each, with the code location), and
   I settle them in the same reply. No reservation is written to a registry until I accept the table; no pilot, lease or launch.
