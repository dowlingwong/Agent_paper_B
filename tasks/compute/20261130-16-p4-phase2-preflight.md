# compute/20261130-16 — P.4 phase 2: early label-free Ada preflight (spec in the merged `local/20261130-17` unit)

Run the early label-free preflight exactly as specified in the merged P.4 phase-2 unit (formal entry point, live authority path, empty sources, the guard
matrix; no label, no partition opened) on one leased RTX 6000 Ada card that no running Paper B job needs (D.3a holds card 7; C(b) is not running).
Record the host, card UUID, lease, runtime, the guard results and the receipt fields the spec names; record + review; report on `coord/compute`. The final
pass at the post-release launch commit comes later. Priority: after the standing G.5/D.3a monitoring.
