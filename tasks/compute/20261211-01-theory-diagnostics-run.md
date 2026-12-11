# compute/20261211-01 — run the P1/P2 theory diagnostics (train/dev only), after the HPO completion and A4 Ada steps

Local handoff `local-20261210-04-theory-diagnostics` @ e35fbd69 (report on coord/local @ 603b827a; worker review accepted 090af7aa;
analysis module byte-identical to accepted b570fc3c). Coordinator decisions on the card local/20261210-04 (F4 hash-only full-table read;
A4 firewall). Priority: below the HPO-REF completion attempt 2 (deepthought CPUs) and the A4 Ada preflight. Run exactly the handoff block
from a clean detached checkout of e35fbd69, fresh output dirs: label-free preflight first, then the real run. Labels only via the
receipted traindev_labels reader; no test/evaluation data; keep outputs firewalled from A4 (evidence store + branch, not cited in A4
material). Report coverage, cluster counts, intervals (values may be reported for this descriptive diagnostic), output hashes; the
coordinator routes an independent review before Writer uses them.

## Result review ACCEPTED WITH CONDITIONS @ 4d1c3672 (`review-20261211-diagnostics-result-claude` @ de8be21a) — docs-only addendum
On the record (docs only, no rerun): R2 disclose the 10 Dec preflight scope incident with the coordinator's classification (card
local/20261210-04); R1 state that the negative P1 interval reflects estimation failure of the fixed recipe (worse at every node) — no
"history uninformative/harmful" or "(NI) supported" reading; R3 per-node P1 values / node-dominance caveat (Sweep 1 digits_mlp −18.2 of
−20.3; Sweep 2 tabular_mlp −17.6 of −21.2); R4 Sweep 2 P2 = one node (openml_sonar); R5 disclose per-node model fitting; R6 add the P2 wdbc
and distinct-candidate sensitivities; R8 fold sizes "1–5 instances" (openml_climate {3,1,5}). Any robustness rerun would be post hoc and
exploratory and needs its own declaration — not now. Push, report the tip; then Writer uses only the review's "What Writer may state".
