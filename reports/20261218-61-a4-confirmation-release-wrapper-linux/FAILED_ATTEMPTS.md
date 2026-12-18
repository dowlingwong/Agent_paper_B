# Preserved failed fixture-setup attempts (before any wrapper invocation)

All three failed in `setup_add1.py` before any release-wrapper call, before any
consumption record or production-root change. Logs are included under `failed-a{1,2,3}/`.

- **a1** (`tmux pbc-20261218-61-add1-a1`, deepthought2): sparse source checkout omitted
  `paperC/seeds/registry_v1.json`; `build_confirmation_roster(112)` raised
  `D3CNamespaceError` while reading the seed registry. No fixture root created.
  Logs preserved in `/var/tmp/pbc-20261218-61-add1-work-a/failed-a1/`.
- **a2** (`tmux pbc-20261218-61-add1-a2`, deepthought2): fixture copied `fake-sidecar-pin`
  from the old root instead of its parent; `FileNotFoundError` in setup after creating the
  partial `run-normal` directory and the fixture bare repository. Partial paths preserved at
  `/var/tmp/pbc-20261218-61-add1-failed-a2` and `/work/dwong/pbc-20261218-61-add1-failed-a2`;
  logs in `work-a/failed-a2/`.
- **a3** (`tmux pbc-20261218-61-add1-a3`, deepthought2): setup smoke check read
  `switches["totals"]` instead of `switches["overall"]`; `KeyError` after the normal pair
  was built and its in-memory exports validated. No wrapper call. Partial paths preserved at
  `/var/tmp/pbc-20261218-61-add1-failed-a3` and `/work/dwong/pbc-20261218-61-add1-failed-a3`;
  logs in `work-a/failed-a3/`.
- **a4** (`tmux pbc-20261218-61-add1-a4`, deepthought2): setup rc 0 and run rc 0;
  all 13 result checks passed. **b1** (`tmux pbc-20261218-61-add1-copycall-b1`, deepthought):
  copy-root call checks passed.
