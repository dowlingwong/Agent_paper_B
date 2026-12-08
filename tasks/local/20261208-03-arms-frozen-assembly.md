# local/20261208-03 — arms-frozen record: assemble everything now, leave only the A5-family prediction digests (Paper B FIRST PRIORITY path)

While the author's A5 predict-only signature is pending, prepare the complete arms-frozen record so that it can be finished within an hour of
Compute's predict-only run:
- A3 entries (fits `docs/r1/reports/arms_t1_20261206/`, entries 8c2ca995, predictions), A1/A2 constants (constants 6cb2199b, fitter ec0c8aa5),
  the 22 merged arm pins + PRE-SELECT records, the post-freeze amendment bindings (`constants_fitter_sha256` = ec0c8aa5 and its frozen block),
  `code_commit` on main, copies of each pin file under the artifact root with unchanged bytes, the kernel-pin scope statement (dev shapes only;
  test and fold forecasts are pinned-config outputs), the bin-token reporting scope + Qwen bin-logit files, the `suite:autoresearch` STOP
  (two computable T1 folds), learning curves as secondary diagnostic.
- Leave placeholders only for the 13 A5-family `predictions` file digests, the Qwen bin-logit digests and the predict-only receipts.
- Script the host-side `arms_freeze check` invocation for Compute (artifact root, rehash trees/temperatures/predictions/pins).
- Draft the one-line freeze confirmation for the author with every hash.
Independent review is routed by the coordinator. No test labels; no run.
