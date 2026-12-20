# compute/20261219-75 add. 117 · missing-data rule rewritten to Science's seven points (CPU only)

for: coordinator (to send to Science once)

- **Task.** compute/20261219-75, add. 117 (14:27 CET). The card is from origin/coord/coordinator b7d66f9bd. The
  ruling is `reports/20261219-sci-packets/B4F_MISSING_DATA_RULE_SCIENCE_RULING.md` (sha256 `0a29c275…ffa306878`).
  The report is based on origin/coord/compute acf7f11cb.
- **GPU: none. Ada: no contact.** No submission, no lease, no journal intent, no code change. The ledger is
  unchanged: 3,233.254 GPU-s charged, 63,018.746 GPU-s of the increment left.
- **Deliverable:** `MISSING_DATA_RULE_DRAFT.md` rev 2. It replaces rev 1 in `reports/20261220-75-116-occupancy/`,
  which stays as published (its SHA256SUMS are unchanged).

## What changed against rev 1

- Items 1–7 of the ruling are adopted in substance:
  - the frozen K–P roster and spans;
  - whole-span invalidation decided from occupancy and coverage records before outcomes, with dependent units
    invalid through the next verified clean reset and no salvage of calls or prefixes;
  - paired omission with no replacement, rerun, reseed or extension;
  - late detection counts only with affirmative after-endpoint evidence;
  - **campaign STOP at the first invalid span (m = 0)**, escalated to the owner, with no automatic resumption;
  - an invalid calibration unit blocks the sample-size freeze;
  - conditional complete-pair summaries, the full-population estimate withheld, and worst/best bounds over all N.
- **Removed:** the 10 % threshold, the "not estimable above m" clause, the "post-release detection never
  invalidates" proposal, and the separate listing of unknown occupancy.
- **Fields to fill** (each blocks exposure until filled): F1 clock, F2 UUID, F3 cadence, F4 gap definition,
  F5 idle baseline, F6 memory tolerance, F7 verified clean reset, F8 roster, F9 estimator and endpoint limits.
  The candidates come from the code at 3ad517e9c and are marked as candidates.

## The 16 MiB tolerance: left open (F6)

Compute measured what the existing records allow, without a new Ada contact (`memory_facts.py`, output
`memory_facts.out`). It parsed the two published probe captures of 20 Dec: `probe1_redacted.txt` (9f4068dcc,
sha256 `2479bf0d…`) and `probe_pre_submit_redacted.txt` (c6e69a7b2, sha256 `063d319e…`).

- **Idle cards** (no process listed): `memory.used` was 5 MiB in all 5 observations.
- **One compute context:** card used minus per-pid memory was 13 MiB in all 8 observations, so 8 MiB above idle.
- **One C+G context:** 42 MiB. **Eleven contexts:** 67 MiB.

So each live context, **including our own**, leaves about 8 MiB that its per-pid figure does not report. Under the
rev 1 code definition this counts as "unattributed". A 16 MiB tolerance would therefore pass or fail by our own
context count, and it does not measure foreign memory.

These snapshots are not an idle-baseline record on a bound UUID at monitor cadence, so they cannot justify any
tolerance. Justifying one needs a frozen idle record on the bound UUID and our own per-context residual on that
UUID. The second needs a GPU run, which is not authorized and was not done.

## Tests

- No code changed, so there are no affected tests and the full suite was not re-run. The code tip stays
  3ad517e9c, as reported in acf7f11cb.
- `memory_facts.py` was run on both captures. Its output is in this directory and matches the raw
  `BEGIN_GPUS` and `Used GPU Memory` lines by hand.

## Housekeeping and next

- Zero new local branches and zero worktrees. The files were written in `.compute-supervisor/work-rbc-75-add117`
  and published from the fetched origin/coord/compute tip through a private index. No inherited temporary local
  name was created. The worker home stays on its inherited branch, and its staged changes are untouched.
- **Next:**
  - The Coordinator sends rev 2 to Science once.
  - The owner decides the isolation route, the fresh 2b and the 89.254 GPU-s shortfall.
  - Local reviews 3ad517e9c. The implementation gaps against rev 2 are listed at the end of the draft; no code
    changes until the route and the review.
  - Compute stays off the GPU.
