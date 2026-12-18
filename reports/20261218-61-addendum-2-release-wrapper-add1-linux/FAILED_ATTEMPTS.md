# Preserved failed fixture-setup attempts (before any wrapper invocation)

Both failed in `setup_add2.py` before any fixture root, consumption record or production-root
change. Logs are included under `failed-a1/` and `failed-a2/`; the remote work directories remain
preserved on deepthought2.

- **a1** (`tmux pbc-20261218-61-add2-a1`, deepthought2, work
  `/var/tmp/pbc-20261218-61-add2-work-a`): `deployed-release-patch.diff` and
  `a4_job.patched.py` had not been copied into the work directory, so `sha(patch)` raised
  `FileNotFoundError` before any fixture root or bare repository was created. Logs in `failed-a1/`.
- **a2** (`tmux pbc-20261218-61-add2-a2`, deepthought2, work
  `/var/tmp/pbc-20261218-61-add2-work-a2`): the scripts did not include the patch files either
  and their internal `WORK` constant still pointed at the a1 work directory, so the same
  `FileNotFoundError` occurred; no fixture root, local bare repository, record or wrapper call
  was created. Logs in `failed-a2/`.
- **a3** (`tmux pbc-20261218-61-add2-a3`, deepthought2): patch files copied and `WORK` fixed;
  setup rc 0 and run rc 0; all 18 setup and 15 run checks passed.
- **b1** (`tmux pbc-20261218-61-add2-b1`, deepthought): waited for the forced-kill pair's copy
  record, then 5 copy-root call checks passed (rc 0).
