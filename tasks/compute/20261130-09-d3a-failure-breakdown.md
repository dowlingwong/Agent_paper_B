# compute/20261130-09 — D.3a a02: charged-failure rate by chunk, node and arm vs the rev 7 threshold basis (read-only)

The pooled charged-failure rate rose 4.53 % (8/49) → 9.42 % (15/49) → 9.99 % (16/49) → 10.45 % (17/49; 622 `invalid_config` + 10 pre-admitted
`runtime_error`), against the 18.53 % stage STOP. From the finalized chunks' `summary.json` (read-only; do not touch the running driver), tabulate per
chunk: arm, node, charged runs, `invalid_config`, `runtime_error`, rate; then per node and per arm; set them beside the per-node basis rev 7 used for the
18.53 % threshold (frozen rev 7 and the D.3 worker-failure threshold sheet). Project the pooled rate at 49/49 using the remaining chunks' node/arm mix with
(i) each node's observed rate so far and (ii) the basis rate for nodes not yet run. State whether any projection crosses 18.53 %. No STOP is declared by
this card; if a projection crosses, report at once on `coord/compute`. Record + short review. Priority: next round, before other desk work.
