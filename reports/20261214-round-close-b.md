# Compute round close (14 Dec, after the pre-round close) — launch-04 prep STOP/candidate; seed-table recheck PASS

**Round base.** `origin/main` `dceffdd786a99481bb62b21486ad6ad9a2a82adc`;
`origin/coord/coordinator` `daa7dbb68b3cc622983e975148930262bbe25162`;
`origin/coord/compute` `39986c1f0` at start. At close: `origin/main` `dceffdd78`;
`origin/coord/coordinator` `daa7dbb68`; `origin/coord/compute` carries this report after
`f7aa98599`.

## Tasks taken

1. **`compute/20261213-10` launch-04 preparation.** Regenerated the receipts at launch commit
   `2bd42a46` / harness `100dd560`: focused 87 passed / 0 skipped; final-fixture `dc9f33e2…`;
   matched suite 0 new FAILED/ERROR ids; launch-fixture rebuilt with trackp-gpu at `2bd42a46`
   (`b5e55cae…`, byte-identical to option A). Built `prior-attempts-v4`, `runtime-04`, `launch-04`
   and addendum E. **Gate A STOP:** the bound sidecar launcher `ac192057…` hard-codes
   `PAPER = e277cf48…`; it refuses launch-04 (`wrong launch`). Prepared a one-line candidate
   revision B (launcher `42086633…`; `launch-04b` / `runtime-04b` / addendum E2) which passes Gate A
   with 0 failures. No launch, lease, GPU, model, sidecar, campaign or protected read; no attempt 4.
   Report: `reports/20261214-10-launch04-prep.md`; evidence branch
   `compute-20261214-10-launch04-prep` @ `52648c40d`.
2. **`compute/20261213-13` seed-table recheck.** Independently checked Local's `[6901,6957)`,
   `[100000000,200000000)` and `[300000010,400000801)` against the 83 distinct reserved intervals at
   `10cd31084`: **0 collisions**, three blocks mutually disjoint, Paper C registries unchanged at
   current main. D26 actual streams and later Paper C reservations remain INCOMPLETE; no seed was
   assigned, reserved or drawn. Report: `reports/20261214-13-seed-recheck.md`; evidence branch
   `compute-20261213-13-seed-recheck` @ `26054db5f`.

## Jobs

| Job | Host | State |
|---|---|---|
| `d3c-launch04-prep-20261214d` | TASL-2 | DONE `2026-12-14T04:34:09Z`; root sealed (`SHA256SUMS` `dade5cd6…`, 76,029 entries) |
| `d3c-launch04-lfixture-20261214e` | TASL-2 | DONE `2026-12-14T04:42:05Z`; root sealed; receipt `b5e55cae…` |

No unresolved intent remains in the round journal (`pending_intents 0`). No new HTCondor, Ada or
TASL-7 job was submitted. The old `d3c-smoke-20261213b` tmux staging shell is idle, not a job.

## Idle, running elsewhere and blocked

- **Idle:** TASL-2 (no pytest/driver process; the old staging tmux shell is idle); TASL-7 (no
  proposer, model or lease); no local test job.
- **Blocked — launch-04:** independent review of candidate revision B, then the coordinator's
  sidecar-pin row (`ac192057…` → `42086633…`) and publication of addendum E2. Only after that: fresh
  TASL-7 attestation, updated runtime/launch/addendum hashes, Gate A on the published bytes, Gate B
  ACCEPT, then "launch-04 go". Do not publish the prepared addendum E or launch from the prepared
  binding.
- **Blocked — `compute/20261213-13` Ada half:** deployment/service manifest, two cleared lanes with
  P1, A/A and isolation trials, four-charge verify test at W = 5, measured cost model and device
  replay wait on the pilot declaration/pins and the coordinator's accepted block.
- **Done on the queue:** `compute/20261213-14` inventory, `-15` sweep-1 table hash, `-16` batch
  accounting, `-17` gate step 5, `-18` batch GPU conditions, `-19` ablation addendum, `-20` scratch
  reclaim (with the documented HOLDs), `-90` storage inventory. No other runnable Compute card was
  on `origin/coord/coordinator` at `daa7dbb68`.

## What the next round should check

1. `origin/coord/coordinator` for the tier-E review of revision B, the sidecar-pin supersession and
   the launch-04 / seed-table instructions.
2. `origin/coord/local` for the frozen 56-root map and the private exact draws after the block is
   accepted.
3. That `launch-04` root and its intent are still absent before any launch.
4. The standing pool watch and Ada occupancy; no resource was reserved or launched this round.
