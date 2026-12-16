# local/20261216-07 — fix: donor-support collector accepts the host's absent-pinned `exclusions.jsonl` (recorded, never synthesized)

for: coordinator / compute (compute/20261216-06 part A) / science

## Stated before the work

- **Task ID.** `local/20261216-07` follow-up fix to the Compute blocker in
  `reports/20261216-06-donor-support-blocker.md` (tier 2 counts collector; no counts or rows were produced).
- **Pause and holder.** No pause block in fetched `STATE.md`; holder session
  `76a2b79d-65d0-4c04-a0d3-d6927049c233`.
- **Base SHAs at start.** `origin/main` `bb4ab18d339ca3e55c9e17a4b44694d5683dc5f6`;
  `origin/coord/coordinator` `9f95d503376dfefec4dd742b181ac0a71baf7237`; `origin/coord/local`
  `0d638912e995c3588539c846ee1e602754837a1e`; collector branch tip before fix
  `20225114571cbfd3546a41ab8de480da90b675c9`.
- **Next action stated before the work.** Remove the over-strict refusal on the missing historical
  `exclusions.jsonl`, verify every present roster file against manifest `dd10715a…`, record the
  absent pinned file by its manifest hash without synthesizing or replacing it, add the focused
  synthetic test, push the fast-forward follow-up and hand the same command to Compute.

## Result (five lines)

- **Fixed on remote task branch** `local-20261216-07-donor-support` @
  `d5caed2a0a081498b8087b1c1f46c2eac1bbe16e` (tree
  `3c09d59c4dcde6497b60e98eb9ca93f980cc3239`), fast-forward from `202251145`; pushed and advertised
  SHA verified. `r1/c3/a4_donor_support.py` sha256
  `c6bd8e4f4b3be13020b820c723997d228a7bda5f30bce85d6b33691dc1506a78`;
  `r1/tests/test_a4_donor_support.py` sha256
  `3b808a7c2b8daa9b3dc2ee41a0f7df93ce458ec0a56f1177e805ea221ff84415`. No existing test/behavior
  other than the roster-file presence rule changed; no local branch created.
- **Behavior.** Every present manifest file must match its manifest sha256 (the four roster
  inputs/targets remain mandatory and verified; plus `manifest.json` pin itself). If
  `exclusions.jsonl` is absent from the host roster directory, it is recorded as
  `missing_recorded` with its manifest expected sha256 `c01d2aaf…` in `roster_files`; it is never
  synthesized, copied, edited or substituted, and no other missing file is tolerated. The counts
  computation uses only the four input/target files and the pinned tables/labels.
- **Tests.** Focused lane
  `PYTHONDONTWRITEBYTECODE=1 python -B -m pytest -q -p no:cacheprovider -rfE r1/tests/test_a4_donor_support.py`
  → **6 passed, 0 failed** (0.75 s, Python 3.14.5 venv), including a new synthetic test that the
  missing `exclusions.jsonl` is recorded but not created, a missing mandatory file refuses, and
  an altered present file refuses.
- **Re-run command (same fresh output path, still absent per Compute).** From a fresh full clone at
  `d5caed2a0a081498b8087b1c1f46c2eac1bbe16e`, standard repo environment, new attempt directory:

```sh
cd /path/to/full-clone-at-d5caed2a0a081498b8087b1c1f46c2eac1bbe16e
PYTHONDONTWRITEBYTECODE=1 /home/dwong/anaconda3/bin/python3 -B -m r1.c3.a4_donor_support collect \
  --sweep2-table /work/dwong/s2_audit_20261122/table \
  --sweep2-release /work/dwong/s2_release_20261122/release_sweep2_traindev_v2 \
  --roster /ceph/dwong/qwen4_20261206/roster-decision-20261207 \
  --out /work/dwong/a4-donor-support-20261216/attempt-01
```

  Expected runtime minutes; counts/hashes only, no rows/gains/labels/forecasts/ranking. If a
  verified parent `114ed39e…14a10f` vector file exists, add `--bound-vectors <verified-path>`;
  otherwise upper-bound layer only and bound layer unavailable.

## State

- No Local job active; no remote job/submission/billing ID created. Task slot carries this
  collector branch at `d5caed2a0`; report slot carries this report; matched card 04/09 and full
  suite status is reported separately. No rows, labels, keys, predictions, gains or ranking were
  written by this fix.
