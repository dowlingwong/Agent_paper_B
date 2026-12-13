# Draft launch card — D.3c engineering smoke (after the author's signature)

**for: coordinator · from: compute · status: DRAFT, not a launch card until the
signed note, the published launch binding and the author's smoke signature
exist.**

Readiness evidence is independently reviewed at
`reports/20261213-03-d3c-launch-readiness/REVIEW.md` (ACCEPTED WITH MINORS;
delta re-check in `REVIEW_DELTA.md`).

## Authority and fixed inputs

| Item | Value / rule |
|---|---|
| Signed smoke note | `<path>` SHA-256 `<signed note sha>`; only `approved`, `signed_by`, `signed_utc` changed by the author |
| Launch binding addendum | `<path>` SHA-256 `<addendum sha>`; supplies `launch_spec_sha256`, `independent_review_commit`, `launch_id_and_fresh_attempt_root`, final-fixture receipt, matched-suite receipt, prior-attempts receipt, runtime and `paper_commit` |
| Launch commit `L` | X3 tip `3388f7471a6abf3f32cfa514de693ebc8b2f1a4f` merged onto the allowed additions of `8d7b1a3ebfb9b378a9dc4f162754dc1f9419c9e4` (include the S3 final-fixture unit `982a1779` and the final draft `62a9431d` on `3d008a85`, which binds the X3 driver pin `d44cb10f`); no other change inside the D.3c import closure |
| Launch tree `T` | `git rev-parse L^{tree}`; recorded by the final-fixture receipt and the note |
| Harness | `100dd560a3819853aebe2d366eca581e0bd3014a` (tree `43d9078b2fa514efc3c1a982073d196cffd855aa`), clean |
| Static-fixture harness | `0af0a49c4bee598231ab6f2193d3e25a93838a9b`, used only for the focused static lane |
| Paper base | `8d7b1a3ebfb9b378a9dc4f162754dc1f9419c9e4` (tree `671e3c268189aa21bb50940ccde5af531eafadc5`) |
| Stage | `d3c_smoke`, `ENGINEERING_ONLY`, `evidence_authority: false` |

## Placement and leases

| Item | Value |
|---|---|
| Worker + Q6(a) A5 sidecar | TASL-2, `GPU-4d623e76-7587-ee15-a633-46f60d220d94`, CPU set 0–7 (never 8–11), leases `gpu0.lock`, `cpus-0-3.lock`, `cpus-4-7.lock` |
| Proposer | TASL-7, `GPU-ab72fb4a-f3de-6e37-f03b-4b92654babb1`, lease `gpu0.lock` |
| Proposer URL from the worker | `http://100.106.74.50:8095` (TASL-2 sees the shared node name as `.50`; TASL-7 binds `.51`) |
| Admission | `max_foreign_processes = 0`; worker reserve + sidecar peak + 2048 MiB headroom; refuse a foreign process with unknown memory; re-check before and after the sidecar and at the end of every campaign |
| Driver | observed TASL-2 `580.196.11`, TASL-7 `580.196.07` (bind these actual values; do not copy the older G.1b values) |

Do not take a lease until the launch card is issued. A busy card at admission
is a STOP of that attempt (the driver is non-blocking); the operator waits
before starting and re-checks.

## Roster and accounting

- `mlgym_fmnist`, instance seeds `79001` and `79002`; arms A0, A2, A3, A5;
  eight campaigns.
- W = 20 worker runs and at most 80 charged LLM calls per campaign; aggregate
  maxima 160 runs / 640 calls.
- `baseline_policy: counted_in_w`; `verify_seed_policy: per_call`; verify
  seeds `79201–79360` and `79361–79520`; A0 has no verify action.
- Proposer `gemma4_31b`, thinking off, `manager_proposal/v2-diff`, `history`,
  temperature 0.2.
- Fresh attempt root: `.../attempts/<launch_id>-attempt-<n>`; output root
  outside every paper/harness checkout; never reuse or resume an earlier root.

## Pre-launch gates (all must be green, in this order)

1. `L` checkout and harness are clean; `L` equals the tree the final-fixture
   receipt binds; the note/addendum/runtime hashes agree.
2. Final-fixture receipt at `L`: PASS, 2 passed, 0 skipped, 0 protected reads,
   distinct per-call pairs `(79203,79204)/(79205,79206)`, static runs 6,
   per-call runs 11.
3. Matched full suite base `8d7b1a3e` vs tip `L`: zero new FAILED/ERROR ids;
   the five focused evidence files present and passing.
4. Prior-attempts receipt covers every earlier attempt in order (empty for
   attempt 1) and its seals verify.
5. A3/A5 frozen artefacts are present and rehashed **on TASL-2**; the A5 base
   files match `DEPLOYMENT_PINS.json`; the sidecar runtime and model digests
   are bound; the live endpoint returns the pinned identity and device UUID.
6. Host admission: TASL-2 card empty (`max_foreign_processes = 0`); TASL-7
   proposer card has enough free memory for the 19,598,489,952-byte GGUF under
   R1-CARD-SHARE and the reviewed server wrapper's policy (the reviewed G.1b/
   G.5 code waits for an empty card, so if that wrapper is reused, wait);
   clocks within the driver's skew tolerance; no conflicting Paper B job on any
   host.
7. `d3c_namespaces` PASS and the four-arm seed gate are still green on `L`.

Any missing item is a STOP before lease; report it with its owner. The small
TASL-2 clock skew observed at readiness (about +43 s, NTP not synchronised) is
inside the 5-minute future-skew tolerance but must be re-checked at launch.

## Stop rules (from the signed draft)

A missing/mismatched pin, unsupported policy, seed collision, data-boundary
breach, wrong state or pairing, protocol failure, cap/accounting violation,
failed required fixture or unchecked admission prevents launch or stops the
attempt. On a live attempt: a sidecar fallback rate above 1 %, zero fresh A5
forecasts, any forecast overlapping a worker run, any infrastructure failure,
a shared-card loss, or a cleanup failure STOPs the attempt (`max_infra_reruns
= 0`; no in-attempt reissue). Preserve the scene and seal the STOP record; a
retry is a fresh eight-campaign attempt with a new root and a prior-attempts
receipt, on the same hardware class, within the note's retry limit. Wall time
decides no acceptance or outcome.

## Required smoke report contents

- Per campaign: `ok` / divergent / infrastructure run counts, executed vs
  charged runs, baseline decision and outcome, first and last worker duration,
  calls/runs by arm, A5 forecast/fallback counts, end reason and cap state.
- Per arm and seed: controller path reached, at least one valid worker
  execution; A5 accepted real-sidecar response and calibration identity on both
  seeds.
- Accounting: charged runs/calls, sidecar peak memory, co-tenancy records,
  worker and proposer held seconds, actual GPU-hours against 6.2, lease
  records, admissions, foreign processes count/memory at start and end.
- Fixture/identity/namespace/seal hashes; the reviewed engineering summary and
  seal digest. Not a terminal audit gain, arm contrast or scientific verdict.

## What the next round checks

1. Is the author's smoke signature in PLAN §10 and is the signed note on
   `main` with `approved: true`?
2. Has the coordinator published the launch binding and the `L` commit, and is
   `L` exactly the X3 + S3 + final draft (`62a9431d` on `3d008a85`) merge with
   a clean tree?
3. Are the A3/A5 frozen artefacts staged on TASL-2? (Current readiness blocker:
   absent; Ada source `/data1/zli538/paperb_arms_frozen_20261208/artefacts`
   rehashes PASS.)
4. Is TASL-7's card still occupied by `tianyu`'s 12,454 MiB process? (Current
   readiness blocker: only 11,561 MiB free; the 19.6 GB proposer does not fit.)
5. Is TASL-2 still empty and all five leases free?
