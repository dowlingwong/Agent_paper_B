# local/20261130-09 — Paper C measurement (b): the bound run spec (`spec_sha256`) and the proposer route

Draft (b) is pending `spec_sha256` and proposes the Track X pick (`gemma4_31b`, thinking off) as proposer — so (b) needs a proposer server, i.e. a GPU
(not CPU only). Bind the run spec (12 roots, 20-run / 80-call caps, seeds, outputs), name the proposer host route that fits without displacing Paper B
(an empty Ada card, the TASL pair after G.5, or a GridKa A100 if compute's probe confirms the route), review, and fill A's operator values when
`compute/20261130-03` reports them. Then both notes go to the author together. Priority: after `local/20261130-02`.
