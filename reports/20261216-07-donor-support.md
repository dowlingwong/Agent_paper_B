# local/20261216-07 — P0 FIRST · §4A donor support counts collector DELIVERED; exact Compute command below

for: coordinator / compute (compute/20261216-06) / science

## Stated before the work

- **Task ID.** `local/20261216-07` (P0 FIRST, critical path; includes the open 16 Dec addendum of
  `local/20261216-01`, GROUPS/SUPPORT; counts only, tier 2).
- **Pause and holder.** Checked fetched `STATE.md`: no pause block; holder session
  `76a2b79d-65d0-4c04-a0d3-d6927049c233`; owner restart active.
- **Base SHAs at start.** `origin/main` `bb4ab18d339ca3e55c9e17a4b44694d5683dc5f6`;
  `origin/coord/coordinator` `1cc2cc015d98e23082a5ea9f99943cec0944f246`; `origin/coord/local`
  `1d361f5e207df35e89d321cb2391e2490cdab0e8`.
- **Next action stated before the work.** Build the donor-support collector and synthetic tests on
  the same cleared reader, push code + tests, hand the exact run command to Compute at once; no
  gain, label value, forecast value or ranking in any output; no live run, not even the counts,
  started by Local.

## Result (five lines)

- **Delivered on remote task branch** `local-20261216-07-donor-support` @
  `20225114571cbfd3546a41ab8de480da90b675c9` (tree
  `0b3146aaf2808861133c98c0c0bef7c94746bd4e`), based on `origin/main` `bb4ab18d3`; pushed
  fast-forward and advertised SHA verified. Two new files:
  `r1/c3/a4_donor_support.py` sha256
  `fa5fdc7ff1e0c08fc14eb6fada7b85eee3957f035ad277d292561b7a7690e65e` and
  `r1/tests/test_a4_donor_support.py` sha256
  `00d0de317e7bf86eff2857bd39e5e9a089fd81f4f14189cd6473dccde2c62cea`. No existing file, PIN,
  PLAN row or branch changed; no local branch created (20/20).
- **What the collector emits (counts only).** Upper-bound layer before vector binding to parent
  `114ed39e…14a10f`: fine cells task × proposer/decoding × memory mode × structural/local × worker
  half (1–10, 11–20 from actual preceding-charge feature `budget_frac_left`, verified integral 1–20)
  with rows and distinct parents and zeros included (56-cell grid); the same after collapsing worker
  halves globally once (28-cell grid); hold-one-parent-out check removing all rows of each of the 21
  development parents (both modes/descendants) and requiring ≥2 distinct remaining donor parents for
  every held-out lookup; all legally reachable live cells (append-only summary, seven T0 tasks,
  legal edit classes per task, both halves; 24 cells, 0–? parents, empty cells included) with the
  reachability rule; branch implication (fine map / collapsed map / omit M globally). Optional bound
  layer `--bound-vectors PATH` verifies the pinned parent `114ed39e…14a10f` sha256 and emits only
  bound-row counts; without a verified file it reports bound layer unavailable. Optional
  reconciliation checks the 181/21 dev and 757/42 train roster against the pinned roster manifest
  `dd10715a…`, checks `source`/P3 split joins, and reconciles the two 371 populations: G2 A2 371 =
  roster dev 181 + 190 train-repeat exclusions; P4 validation 371 = T0 205 (181 + WDBC 24) + T1
  166. History-X availability on all 757 training rows counts availability of every context field
  and chooses full vs reduced X by masked dropped-line availability only; no actual dropped count is
  substituted, no label/y value, forecast vector, gain, score or ranking is written.
- **Synthetic tests (tier 2, no real data opened).**
  `PYTHONDONTWRITEBYTECODE=1 python -B -m pytest -q -p no:cacheprovider -rfE
  r1/tests/test_a4_donor_support.py` → **5 passed, 0 failed** (0.75 s, Python 3.14.5 venv).
  Covered planted zero cells (56/28 grids), parent shared by both modes and descendant removal,
  live-cell legality/zero-cell failure, collapse branch (fine fail/collapse pass), a bound that
  passes before and fails after collapse (fine map retained), non-integer charge rejection, and X
  field availability/reduced-vs-full decision by masked-count availability only.
- **Exact command handed to Compute (`compute/20261216-06`) at once.** From a full checkout of
  `20225114571cbfd3546a41ab8de480da90b675c9` with the standard repo environment (no GPU, CPU
  minutes; fresh output directory so an existing attempt is never overwritten):

```sh
cd /path/to/full-clone-at-20225114571cbfd3546a41ab8de480da90b675c9
PYTHONDONTWRITEBYTECODE=1 /home/dwong/anaconda3/bin/python3 -B -m r1.c3.a4_donor_support collect \
  --sweep2-table /work/dwong/s2_audit_20261122/table \
  --sweep2-release /work/dwong/s2_release_20261122/release_sweep2_traindev_v2 \
  --roster /ceph/dwong/qwen4_20261206/roster-decision-20261207 \
  --out /work/dwong/a4-donor-support-20261216/attempt-01
```

  Expected runtime minutes (counts/metadata only; tier 2). Use a new attempt directory for any
  retry; preserve previous attempts and receipts. If, and only if, a verified copy of the calibrated
  dev parent `114ed39e…14a10f` is found (not found on deepthought by `compute/20261216-04`), add
  `--bound-vectors <verified-path>` (default `--bound-sha256 114ed39eced2d9a907fc330b9e482bec3aa51cc311aa88e545611641ae14a10f`);
  otherwise run the upper-bound command above and report bound layer unavailable. Return paths,
  counts, hashes and verdict lines only; no rows, keys, text, labels, predictions, gains or ranking.
  The reader applies the P3 train/dev allowlist before decoding mixed proposal-table rows, reads
  labels only through `release.traindev_labels` with the pinned Sweep 2 receipt `de95b218…`, and
  reads the roster only through its pinned manifest `dd10715a…`.

## Next / state

- **Next action.** Compute runs the exact command; the resulting donor-support counts decide the
  §4A map (fine / collapsed / omit M) and the full-vs-reduced X availability decision is reported
  with the run. No outcome/gain/forecast/label values or ranking are produced by this collector.
- **Then per Local order:** `local/20261216-08` LeadingOnes B scoring code (same card file), then
  `local/20261216-03` A fold builder, then `local/20261216-05` Paper C P1 report; D.3c stays P2.
- **Jobs / slots.** No Local job active; no remote job/submission/billing ID created.
  Card 04 suite job `bash-c35fd2e68d634de0` completed earlier; no inherited temporary local name.
  Task slot is clean at `20225114571cbfd3546a41ab8de480da90b675c9`; report slot carries this report;
  local branches remain 20/20.
