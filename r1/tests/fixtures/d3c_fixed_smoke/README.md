# D.3c fixed code-diff smoke fixture

Synthetic, value-free acceptance fixture for `local/20261210-05`. It contains a
fixed start tree, two scripted proposal sequences and a baseline receipt. The
trainer prints only synthetic validation/test-like strings; no project label,
sealed partition, model, GPU or network resource is used.

The A0 sequence covers an applicable edit, an equivalent no-op and an executed
duplicate. The controlled sequence covers an E1 skip, an executed candidate with
r=2 verification and keep, and a duplicate skipped by the rule layer. Both
sequences use the C2 worker-run/LLM-call caps and the integrated C1-C3 harness
branch recorded by the test.
