# compute/20261202-02 — Paper C E2 a02: supervised forward and watcher, then the label-free failure-injection preflight (after Paper B steps)

R1-PAPERC-E2-REISSUE-A. Implement Compute's part of the route-hardening design (a supervised Mac two-hop forward that restores itself; watcher checks
`/v1/models` several times before revoking admission), review it, and — after `local/20261202-02` is merged — run the label-free failure-injection preflight
on the bound route (deliberate forward drops of short and long duration; show recovery for brief loss and a clean STOP for persistent loss). **Paper B
first:** never delay G.5 (node 8, Titanic, addenda) for this; do it in idle time. No pilot job.
