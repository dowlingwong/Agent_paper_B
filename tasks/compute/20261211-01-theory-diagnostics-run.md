# compute/20261211-01 — run the P1/P2 theory diagnostics (train/dev only), after the HPO completion and A4 Ada steps

Local handoff `local-20261210-04-theory-diagnostics` @ e35fbd69 (report on coord/local @ 603b827a; worker review accepted 090af7aa;
analysis module byte-identical to accepted b570fc3c). Coordinator decisions on the card local/20261210-04 (F4 hash-only full-table read;
A4 firewall). Priority: below the HPO-REF completion attempt 2 (deepthought CPUs) and the A4 Ada preflight. Run exactly the handoff block
from a clean detached checkout of e35fbd69, fresh output dirs: label-free preflight first, then the real run. Labels only via the
receipted traindev_labels reader; no test/evaluation data; keep outputs firewalled from A4 (evidence store + branch, not cited in A4
material). Report coverage, cluster counts, intervals (values may be reported for this descriptive diagnostic), output hashes; the
coordinator routes an independent review before Writer uses them.
