# local/20261130-18 — Paper C (b): can the retry after the PATH STOP stay inside the signed spec?

The (b) launch at 11:16Z stopped at the signed worker-runtime check (workers ran `/home/dwong/anaconda3/bin/python3` 3.12.2 instead of the signed venv
`/ceph/dwong/r1_prepare_20261025/venv/bin/python3` 3.13.15; the driver set `PYTHONPATH` but not `PATH`); no measurement; scene sealed under
`…/paperc_measure_b/20261130T0300Z/stop_20261130T111612Z/`. The signed spec (`695f6275…`) fixes `out`/`scratch`/`seal` to attempt `20261130T0300Z`, and
`…/out/digits_mlp__s62000/` now holds `STOP.json` + `spec.json`. Determine from `paperC/src/paperc/guarded_first_accept.py` and the note/spec: (A) whether a
retry may reuse the spec's paths after the STOP root is moved aside and disclosed (does the runner refuse an existing root? does the note permit it?), with the
exact operator procedure (PATH set to the signed venv's `bin` first, the four thread caps, fresh `git fetch` in the paper checkout per review F6); or (B) that a
new attempt id needs a re-rendered spec and note and therefore a new author signature. One page, recommendation, tier-E review. Timing constraint: no C(b)
worker on deepthought during the D.3a terminal-audit window (earliest chunk-49 seal ~20:46Z, central ~22:46Z, reserved 10 h after). Priority: first for Local.
