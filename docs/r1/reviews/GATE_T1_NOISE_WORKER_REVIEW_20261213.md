# Independent worker review of local/20261213-13

## Round 1 — CHANGES REQUIRED

Reviewed `e2f1c415d` against `99abe5f2c` under R1-GATE-STEP5-ATTEMPT-1-RULING.
The changes touch only the unpinned wrapper, synthetic tests and execution plan.
I used an isolated review checkout, the gate-prep interpreter and harness9b.
No host access, evidence job, gate invocation on evidence, partition read or retry.

- The focused `test_d3_gate_output.py` suite passed 48 tests. The published-record check covered
  seven primary T0 nodes, WDBC and eight T1 nodes. Its merged mapping SHA-256 was
  `babce9cedbc836fc57479545766cde269adb2ac7ed26a5f3aeabe1be38d0d9b8`.
  The T1 computation binds the G.1b summaries through ASSEMBLY to runs and uses D18 and D6-σ B.
- With empty synthetic files for presence checks, `_partition_metadata` accepted the three
  published test receipts and the sweep1 and sweep2-v2 train/dev receipts. I did not have a
  G.5 train/dev receipt copy in this checkout. The real host preflight remains separate.
- **B1.** With synthetic `test_gate_input_builder._world()` proposal rows, stub receipt metadata,
  and empty G.5, the table preflight accepted a valid control and three invalid T0 cases.
  For one node I separately removed every test row, made every dev row a no-op, and assigned
  every test row the same incumbent and candidate hashes as one train row. Each makes refusal
  predictable before partition access. The pinned builder needs a non-inert dev proposal for
  A2 and a nonempty T0 block in every split after PRE-DUP (lines 447 and 526). Validate these
  conditions from rows and both sources of repeat keys, retaining PRE-T1 omissions.
  No positive stage test in this revision exercised the real table preflight. Add coverage with
  a source spy and a late-table fault.
- **B2.** Check output ancestors before source creation. A regular file in place of
  `results/r1/evidence` passes the existing leaf absence test and causes the final mkdir to fail.
  Guard against redirected input metadata before reading it to validate a digest.
- **Procedure.** Make §3.2 agree with §3.3 on reusing the preserved G.5 copy, and explicitly
  reserve the exclusive attempt directory and record before creating its checkout.

The local worker owns the matched suite. Tier-E and author confirmation remain necessary for execution.

## Round 2 — ACCEPTED

Rechecked `829a709de32814d38f130f3f9c043ff763509cdc` against the round 1 findings and
the published ruling at `99abe5f2c`. The diff remains confined to the same three files.
`git diff --check` passed. With gate-prep Python and harness9b, a fresh TMPDIR and
`python -m pytest -q -p no:cacheprovider r1/tests/test_d3_gate_output.py --tb=short`,
54 tests passed in 37.65 seconds.

- **B1 closed.** I repeated my independent proposal-only control and three faults.
  The control passed. Missing T0 test rows, entirely inert T0 dev proposals and
  complete test overlap with train were each refused in the table preflight.
  The new regression also exercises the frozen 16-node mapping with synthetic tables,
  a late G.5 sigma mismatch, an absent T0 dev split, no G.5 dev candidates and
  sweep1-to-sweep2 repeats, with source and partition spies. T1 omission remains
  possible under the pinned builder's declared split rules.
- **B2 closed.** The wrapper checks the nearest existing output ancestor before
  staging. Receipt, table, prediction and G.1b metadata paths have redirection
  checks. The new path and published receipt proof cases passed.
- **Procedure clarified.** The plan retains the staged G.5 copy and first attempt
  scene, reserves the fresh record before checkout creation and uses the path-only
  wrapper. Neither this review nor the synthetic tests authorize a host invocation.

The matched full-suite comparison and coordinator tier-E review remain separate
conditions. No actual host tables, partitions, predictions or gate values were read.
