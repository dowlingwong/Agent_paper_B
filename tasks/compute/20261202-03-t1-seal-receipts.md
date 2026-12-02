# compute/20261202-03 — T1 release inputs Compute can collect now (read-only, between G.5 job checks)

From the merged checklist `docs/r1/proposals/T1_TRAINDEV_RELEASE_CHECKLIST_20261202.md` (`main` `aeb0ee48`): for every **already sealed** main node (1 `mlab_cifar10`,
2 `mlab_imdb`, 3 `mlab_ogbn_arxiv`, 4 `mlgym_cifar10`, 5 `mlgym_fmnist`, 6 `mlgym_breakout_minatar`, 7 `mlgym_houseprice`), record the full node receipt
sha256, the attempt ledger (every attempt with its seal sha256, `engine_rc`, `stop`), and verify each seal (`sha256sum -c`); for houseprice add the S13
disposition reference. Read-only; no job, no move, no re-seal. Never delay `compute/20261202-01` (the switch to node 8). Also state what the P11 C15
**assembly** coverage needs and when it can run (the checklist names Compute as owner). Record + review; report on `coord/compute`.
