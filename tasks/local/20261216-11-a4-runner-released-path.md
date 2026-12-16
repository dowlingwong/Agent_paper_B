# local/20261216-11 — P0 FIRST · the §4A campaign must run on the released D.3b path (tier 2)

**Accepted from -10 (0235d6b34):** F passes the released sidecar reply unchanged, X live predictor and shared parser, shadows on both histories, `materialize`, matched suite 192 = 192. The reduced-X fit is done (model cbab99128070c67ae46f6d6bb0c44a50b265db1062e59c1e49aadd4db2d0bf1d, 757 rows). The Coordinator compared its history features with the prompt text on all 730 rows whose prompt was not truncated: 730 agree.

**Returned: `a4_campaign_runner.py`.** It rebuilds the campaign by hand and differs from `r1/c3/d3/adapter.py` `make_campaign_factory` and `campaign_chunk.run_chunk`, which produced D.3b. Synthetic tests with injected proposer and worker hide this:

1. No `SnapshotRecorder`: no `final.json`, no keeps, no charged-run parity check. The terminal audit, the primary outcome, would have no input.
2. No `data_cache` for the five OpenML tasks (`prepare_node_dir`).
3. The default proposer host is an Ollama port. D.3b used `apply_proposer_environment` and `proposer_id()` of the manifest on the pinned llama-server.
4. `verify_seed_base` 20000 and `check_verify_namespaces` are missing.
5. `sigma_node` is typed into the manifest; the released path takes it from the pinned G2 constants. Same for the fallback prior.
6. The sidecar waiting events are not recorded.

**Do this.** Make the runner a thin layer over the released functions: same manifest validation, node preparation, node context, constants, proposer, worker, budgets, recorder and summary. Only the controller is replaced by the F, X or L arm of `a4_live_binding`. Do not edit the released D.3 files; if a function accepts no injected controller, wrap it and say where. Keep your manifest digest, attempt directories and terminal record, and bind into the manifest: code commit, harness commit, constants digest, proposer and server digests, sidecar digest, X model digest, start seed, arm order.

**Tests.** (a) For one synthetic start, the kwargs given to `run_real_campaign` by the released A5 factory and by the new F arm are equal field by field, except the controller wrapper and paths. (b) `final.json` of F, X and L is accepted by the released audit reader (`r1/c3/d3/audit.py`, plan only, no fit). (c) an OpenML node without cache refuses before the directory is created. (d) a wrong proposer address or digest refuses. (e) F and X of one start share start files, data split and proposer seed stream.

Also write the pilot audit plan builder: for a list of finished campaigns, the ten paired audit seeds per campaign for start and final configuration, seeds read from the manifest, never chosen in code.

One matched full suite on the final code. Report early if (a) cannot hold, with the field that differs. No real campaign.
