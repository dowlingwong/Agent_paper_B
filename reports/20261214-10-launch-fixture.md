# `compute/20261213-10` — option A: a launch-fixture receipt for the real A5 sidecar fixture (delivered for tier-E review)

**Task.** `compute/20261213-10`, coordinator ruling of 14 Dec ~02:15 (PLAN §10 14 Dec (a)
R1-D3C-LAUNCH-03; `D3C_SMOKE_LAUNCH_ADDENDUM_20261213D.md`): replace the launch-03 like-for-unlike
fixture comparison with a separate offline `launch_fixture` receipt bound by sha256 in the launch
binding. **Status: code and tests delivered; independent review ACCEPT WITH MINORS (no blocking
issue); coordinator tier-E review pending; no lease, GPU, model load, campaign or protected read; no
attempt 4.** Engineering only.

**Base SHAs.** At start: `origin/main` `bb5dcae4f77737910220f6eeb1889c1a1280a5f9`;
`origin/coord/coordinator` `f975b3537bd946295e6cecb17aef9b3be847cb33`;
`origin/coord/compute` `a91a3d95946eef477e60c0101a2cdf2adfae141b`. Branch base `e277cf48…`
(the launch commit of addendum D). At close: `origin/main` `bb5dcae4f`;
`origin/coord/coordinator` `6a9a67c7f`; `coord/compute` carries this report after
`7ec74925941fbc961013c97754bfb33a17246ea0`.

**Next action stated before the work.** Re-read the coordinator's option-A ruling and the launch-03
STOP, then implement the minimal driver change on a new branch off `e277cf48`, add the identity-stop
and matched-identity tests, and run the focused and matched suites without any lease, GPU or model.

## Deliverable

| Item | Value |
|---|---|
| Branch | `compute-20261214-10-launch-fixture` |
| Tip | `8b7ba65f383da9d1184b682ae820b417cdfad346` |
| Tree | `71989e1dd264845e6859b00ebc995da019cde4a8` |
| Base | `e277cf48dbfa0ea811329f457e19ee3ff13c19b7` |
| Diff | 2 files, +163/−13 (`r1/c3/d3c_smoke.py`, `r1/tests/test_d3c_smoke.py`) |
| New driver sha256 | `101d4bb386115c7f1599156e224a4195fca717088d69ae1cf00062f810a1b241` |
| Old driver sha256 | `d44cb10f11953c87c22d85747f6cb5ab3e1015dac29d8cf059fd46c3d046d0f4` |
| New test-file sha256 | `c95c2f9e373250caeb96fc5ff43b47dab792781061d7f69bf72380a2a775b383` |
| Review | **ACCEPT WITH MINORS** (independent, `review-20261214-10-launch-fixture` @ `58728a716a6c7338530a488697aad890b9cecf90`; `REVIEW.md` sha256 `51c890df…`); coordinator tier-E pending |

## What changed, and why

At `e277cf48` (`r1/c3/d3c_smoke.py:1996-1999`) the driver compared the real call-21 runtime/A5
fixture's four digests with the focused readiness evidence's **call-20 synthetic / test-constants**
top-level digests. The diagnostic (report `87c95688`, accepted in report `43f4affa`) showed the two
are different fixtures, so launch-03 stopped before any campaign. The fix:

1. **New `d3c_launch_fixture/v1` receipt.** `build_launch_fixture_receipt()` rebuilds the fixed E1
   record (`instance_seed` `79001`, node `mlgym_fmnist`, call `21`) through
   `d3c_features.build_online_t1_from_record` with the pinned A2 constants sigma and the pinned A5
   digest, and records the four byte digests **plus** the identity fields `call_index`,
   `record_sha256`, `sigma_node`, `model_digest`. The sidecar is never started or called.
2. **Driver comparison.** `_check_launch_fixture()` checks the four identity fields first and STOPs
   with a precise message (`the real sidecar fixture identity differs at call_index: launch receipt
   20, live 21`), then the four digests. The real fixture record now carries the same identity fields.
3. **Launch binding.** `ADDENDUM_KEYS` gains `launch_fixture_receipt_path` and
   `launch_fixture_receipt_sha256`; `_validate_launch_fixture_receipt()` verifies the receipt's
   schema, identity, A5 digest and that `record_sha256` equals the runtime's pinned
   `fixture_e1_record_sha256`. Addendum E must carry both new keys; addendum D (without them) is
   correctly refused by the new driver.
4. **Offline builder entry point.** `python -m r1.c3.d3c_smoke --build-launch-fixture --launch …
   --runtime … --output …` writes the receipt once; no lease, sidecar, GPU or model. Only
   `r1/c3/d3c_smoke.py` is a pinned research file in this diff; `r1/tests/test_d3c_smoke.py` is not
   in `paper_file_pins`.

The focused readiness cross-checks that are like-for-like are kept unchanged; the top-level focused
feature-byte digests are still validated, but they no longer stand in for the real-sidecar fixture.

## Evidence that the receipt targets the sealed real fixture

The offline builder was exercised at `8b7ba65f` on TASL-2 with the launch driver's interpreter
`/home/dowling/r1_trackp/venvs/trackp-gpu/bin/python3` (Python 3.12.16, NumPy 2.4.4,
transformers 5.19.0) and `AR_HARNESS_ROOT` = harness `100dd560`:

```
python -m r1.c3.d3c_smoke --build-launch-fixture \
  --launch /tmp/d3c-lf-check/launch.json \
  --runtime /tmp/d3c-lf-check/runtime.json \
  --output /tmp/d3c-lf-check/receipt.json
```

The temporary launch and runtime files are byte-copies of `launch-03.json` and `runtime-03.json`
with only `fixture_e1_record_path` and `constants_path` pointed into the new checkout and the
launch note's `smoke_runtime_sha256` updated to the temporary runtime hash. That rewrite is
required because `_refuse_protected_runtime_path` admits the `d3c_fixed_smoke` tree only when it is
inside the checkout that runs the driver; launch-04's runtime will point into its own checkout.
Nothing else changed, and no signed file, pinned file or receipt was edited. The builder wrote
receipt sha256 `b5e55cae…` with identity call `21`, record `f9948ba0…`, sigma
`0.004375999475774913` and A5 `a27ed3f1…`; its four digests equal the sealed launch-03
`real_sidecar_fixture` (`STOP.json` `6c86e2f7…`) byte for byte.

| Field | Builder receipt | launch-03 sealed `real_sidecar_fixture` |
|---|---|---|
| `call_index` | 21 | the fixed E1 record's `step` 21 (the old STOP record does not store identity) |
| `record_sha256` | `f9948ba0979266154cb7ef7121ef2fdf8b07af87c55f2da2c24775549a8b859a` | same record file read by launch-03 |
| `sigma_node` | `0.004375999475774913` | runtime-03 A2-constants sigma |
| `model_digest` | `a27ed3f1cd136a8aaef6104f84d40c39defa7ecee3138b7b3a75a00c14caea0e` | launch-03 `forecast_digest` `a27ed3f1…` |
| `features_bytes_sha256` | `57417df447ee37bee43a0fd7105aad6032e2aad49fc3e432d8ff6e40f3d7d2ac` | `57417df4…` |
| `prompt_bytes_sha256` | `029f4bac1dda8f2bc5176559be016c4edb4b7568709c9051a3b72270b58e971d` | `029f4bac…` |
| `model_input_bytes_sha256` | `c59ee40a3e16484db3619dc0ad58b2e462abd8762f0c4832f2daba8299ad20bc` | `c59ee40a…` |
| `cache_key` | `e5839b7b17b0a38693d26b6dadae99b6e26cc632762a562a266f1b6e4aa2bd4a` | `e5839b7b…` |

## Tests (TASL-2, `torch312-np244`, Python 3.12.16, NumPy 2.4.4; harness `100dd560`, static harness `0af0a49c`)

Focused lanes — every lane zero skipped:

| Lane | Result |
|---|---|
| `test_d3c_fixed_smoke_fixture.py` (static harness) | 5 passed, 0 skipped |
| `test_d3c_per_call_integration.py` (launch harness) | 1 passed, 0 skipped |
| `test_d3c_c4_features.py` | 18 passed |
| `test_d3c_audit.py` | 12 passed |
| `test_d3c_smoke.py` (includes the new identity tests) | 44 passed, 0 skipped |
| `tests/trackg/test_trackg_noise_floor.py` (2 selected) | 2 passed |
| `tests/trackg/test_trackg_t0_identity.py` (2 selected) | 2 passed |

Matched full suite (`python -m pytest -q -p no:cacheprovider -rfE
--continue-on-collection-errors r1/tests`; base `8d7b1a3e` then tip `8b7ba65f`, same interpreter,
harness and environment):

| Run | Failed | Errors | Passed | Skipped | New FAILED/ERROR ids |
|---|---:|---:|---:|---:|---|
| base `8d7b1a3e` | 58 | 6 | 5959 | 145 | — |
| tip `8b7ba65f` | 58 | 6 | 6362 | 138 | **none** |

The run of record is the `-b` attempt
(`/home/dowling/r1_tracks/d3c_launch_fixture_20261214b`, `DONE` `2026-12-14T02:14:22Z`). The first
attempt `-a` (`DONE` `2026-12-14T01:50:42Z`) produced two new IDs:
`test_c3_a4_run.py::test_proc_reader_reads_live_linux_process` (the known `/proc` fork/exec race
already documented in M9) and
`test_c3_release_prerequisites.py::test_actual_signed_c1_row_and_committed_receipt_shape` (the fresh
clone lacked `refs/remotes/origin/c1-chain-checkout-20261210`). `-b` fetched that remote ref before
the suite and passed both: the tip has 403 more passing and 7 fewer skipped tests than base, with no
new FAILED/ERROR id. Both scripts are preserved in the evidence below.

## Evidence

| Item | Value |
|---|---|
| Code branch | `compute-20261214-10-launch-fixture` @ `8b7ba65f383da9d1184b682ae820b417cdfad346` (pushed) |
| Evidence directory | `reports/20261214-10-launch-fixture/evidence/` on `coord/compute` |
| Evidence subset seal | `SHA256SUMS` in that directory, 20 files; `shasum -a 256 -c SHA256SUMS` 20/20 OK; seal sha256 `a7b1bd528272585f2ea1130b73afaf46e03c23f13416f5df1b864d6fc6358fbf` |
| `suite/compare.json` sha256 | `694b9cea0c4918a05eb842a4554a6b1af45b4e3d64fa96f060100aec4d94e2ad` |
| `EVIDENCE.md` sha256 | `995774726f2a5be6bb9190f05b7d0c2a3758555c1416a677546a3f528b1f6881` |
| Journal reconciliation | before `cd159564…`, after `1d406946…`; `journal-reconciliation-launchfixture.json` |
| Remote root seal | `$ROOT/SHA256SUMS` sha256 `67248b6791600a9473cdd8e2d2b815b49e2a64873f1b3f8ebeb266a8ac7ce037` |
| Seal note | the sealed `./driver.log` entry is the 60-line prefix excluding the final `D3C_LAUNCHFIXTURE_DONE` line; its sha256 is `80c90104…`, matching the seal exactly (`driver.log.sealed-prefix`) |

The evidence bundle is a verbatim copy of the sealed TASL-2 output root except for the derived
`driver.log.sealed-prefix`, `remote-root-SHA256SUMS.sha256` and `EVIDENCE.md`. No lease, GPU, model
load, sidecar start, campaign or protected read was involved.

New tests on the branch:

- `test_launch_fixture_identity_stops_when_the_focused_call20_is_bound` — a call-20 focused receipt
  against the call-21 live fixture STOPs on the identity, with the precise field in the message.
- `test_launch_fixture_accepts_matched_identity_and_rejects_a_digest` — matched identity passes;
  a changed byte digest STOPs.
- `test_launch_fixture_receipt_must_bind_this_record_and_a5_model` — the receipt is refused if it
  names another E1 record or another A5 digest.

Local desk runs (same tree, `harness_pin`, Python 3.12.8): `test_d3c_smoke.py` 43 passed, 1 skipped
(the skip is the Linux-only `/proc` test on macOS); the full D.3c set 197 passed, 6 platform skips.

## Pins for addendum E (launch-04)

- `driver_sha256` → `101d4bb386115c7f1599156e224a4195fca717088d69ae1cf00062f810a1b241`.
- The only changed `paper_file_pins` entry is `r1/c3/d3c_smoke.py`:
  `d44cb10f…` → `101d4bb3…`. The pin-map digest therefore changes from
  `20ca7054b676f2f29fc8b2abc8c8e71b5128d5c8e7e58450e97bbd1e8d92a506` (matches addendum D) to
  `f98967b8a3f060578eb8938b6da4ffdfec3958521a6e0ecfff3e43fda9fb24ec`.
- Addendum E adds `launch_fixture_receipt_path` and `launch_fixture_receipt_sha256`; the receipt
  itself is generated at the new commit on the host with
  `python -m r1.c3.d3c_smoke --build-launch-fixture`.
- The final-fixture, focused-readiness and matched-suite receipts must be regenerated at the new
  commit and tree `71989e1d…` before Gate A/Gate B; the pinned harness `100dd560` and the signed
  note `519ff57e…` are unchanged.

## Review and next

Independent review (a fresh agent that did not write the change, `REVIEW.md` below):
**ACCEPT WITH MINORS, no blocking issue.**

| Item | Value |
|---|---|
| Review branch | `review-20261214-10-launch-fixture` @ `58728a716a6c7338530a488697aad890b9cecf90` |
| `REVIEW.md` sha256 | `51c890df57af4388eae0f8cd88a392b32e6a2ae5e478b5793681c1b6a9b42b69` |
| Verdict | ACCEPT WITH MINORS |

The reviewer independently reproduced: the sealed `driver.log` prefix; the base/tip counts and the
empty symmetric difference of FAILED/ERROR IDs; all seven focused lanes; the driver sha256 and pin-map
change; and that only `r1/c3/d3c_smoke.py` is a pinned file in the diff. It could not reproduce the
real `d3c_launch_fixture/v1` receipt locally (`huggingface_hub` absent on the desk) — the host run
does. Minors, all non-blocking:

1. `call_index` and `sigma_node` are checked against the live fixture, not bound offline in
   `_validate_launch_fixture_receipt`; hardening only, because the addendum binds the receipt hash.
2. The call-20 identity test does not pin identity-before-digest ordering (its digests match); a
   stronger test would change a digest too.
3. `_world`'s synthetic receipt uses `sigma_node 0.05` and fake digests; no unit test drives a
   value-accurate receipt through `run_smoke`.
4. No negative unit test for an addendum missing the new keys or for a wrong receipt key set.
5. `--build-launch-fixture` is a hidden flag; the builder does not refuse an output path inside the
   launch checkout (the driver would reject it later).
6. The four-digest check is mostly a code/version-skew check because both sides share
   `_fixed_fixture_parts`; the identity check carries the pin binding. This is the requested design.
7. The authorization doc still records the pre-fix driver hash `d44cb10f…`; addendum E must re-pin
   `101d4bb3…` and carry the two new keys.

No code change was made for the minors: they are non-blocking, the card requires the minimal diff,
and editing now would invalidate the sealed matched-suite run. They are routed with this report to
the coordinator's D.3c tier-E reviewer and to addendum E.

After the coordinator's tier-E ACCEPT, in order: launch-04 runtime and launch spec with the new
driver hash and pin map → launch-fixture receipt on the host → regenerated
final-fixture/focused/matched-suite receipts and the `d3c_s2_matched_full_suite/v1` receipt object →
addendum E → Gate A → Gate B → fresh TASL-7 proposer attestation. **No lease, GPU, model or
proposer until then; no attempt 4 and no resume of launch-03.**

## Decided alone

Kept the builder inside the existing driver (the note's minimal-diff rule and its one pinned file)
rather than adding a new `tools/` module; made the receipt schema carry the identity plus the four
digests; implemented the identity check as a pure function so both required tests run without the
harness; ran the matched suite with `torch312-np244` because the gate pins NumPy 2.4.4; re-ran the
suite in a fresh root with the C1 remote ref fetched after the first environment-only new ID, and
exercised the builder with a path-rewritten temporary runtime/launch because the protected-path
guard admits the fixture only inside the running checkout. No signed file, note, receipt or
protected partition was touched.

## Idle, running elsewhere and blocked

- **Idle / finished:** both test jobs are terminal. `d3c-launchfixture-20261214a` finished
  `2026-12-14T01:50:42Z` and `d3c-launchfixture-20261214b` finished `2026-12-14T02:14:22Z`; neither
  used a lease, GPU, model or campaign. TASL-2 has only the old staging tmux
  `d3c-smoke-20261213b` (not a job); TASL-7 is free (GPU 48 MiB, no tmux); deepthought,
  deepthought2 and Ada were not used this round.
- **Running elsewhere:** the foreign HTCondor job `friemer` 760341 (Paper A) was not touched; no
  `dwong` Paper B job is live.
- **Blocked:** `compute/20261213-13` budget-pilot readiness still waits on Local's scheduler
  integration, the frozen pilot seed map and the declaration (no pilot campaign before it). The
  launch-04 work waits for this fix's ACCEPT and the coordinator's new launch commit/addendum; do
  not take a lease, restart the proposer or start attempt 4 before they exist.
- **Delivered earlier, not blocked:** `compute/20261213-14` (full storage classification) and
  `compute/20261213-20` (scratch reclamation, with its recorded HOLDs) are complete.
- **Next round should check:** `origin/coord/coordinator` for the tier-E review routing and any
  `launch-04` card/addendum, then the standing pool watch. Do not submit a duplicate test job for
  this code: it already has a sealed matched-suite run with zero new IDs.
