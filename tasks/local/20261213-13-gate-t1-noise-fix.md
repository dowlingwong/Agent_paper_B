# local/20261213-13 — P0 gate step-5 STOP: wire the pinned T1 δ_n into stage_inputs, fail-closed BEFORE any partition opens (desk only)

Compute STOP report 5475a29f (compute-20261213-08-gate-read-stop): `stage_inputs` (plan §3.3 template) raised
`BuilderError: no positive δ_n for mlab_cifar10` (gate_input_builder.py:449) because `d3_constants.load_noise(repo)` covers T0 only and no
code on the executed path loads the T1 δ_n from the G.1b summaries pinned in the arms-frozen record (`g1b_summaries`). The wrapper's mixed
T1 test supplied `noise["mlab_cifar10"]` by hand, so both reviews missed it. `release.builder_source` had already opened the sweep2 and g5
test blocks; nothing was printed or written. The author decides whether a corrected second invocation is allowed (AUTHOR.md). Prepare the fix
now so it is ready either way — DO NOT run anything on a host, never touch the scene.
1. In the UNPINNED wrapper (never the 11 pinned files; gate_input_builder.py is pinned): load T0 δ_n from the pinned D28 summary and T1 δ_n
   from the arms-frozen record's pinned g1b_summaries (verify each file's sha256 against the record), merge, and assert δ_n > 0 for every
   node the sources will supply — BEFORE `release.builder_source` or any partition open. Reorder so every input that can refuse without test
   values is checked first; document the order.
2. Tests on the REAL T1 path without hand-supplied noise: a values-free check on published main that the merged mapping covers exactly the
   T0 + T1 node sets of the arms-frozen record with δ_n > 0 (hash and counts only), and a regression test that a missing T1 δ_n refuses before
   builder_source is called (spy on it).
3. Update plan §3.3 and the attempt-record rules for "step-5 attempt 2" (fresh step-5 path; ATTEMPT.json of attempt 1 preserved).
Focused tests (gate-prep venv) + matched full suite + worker review; the coordinator routes tier-E. No execution without the author's line.
