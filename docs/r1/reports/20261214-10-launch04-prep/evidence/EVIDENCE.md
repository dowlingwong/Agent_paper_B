# Evidence — `compute/20261213-10` launch-04 preparation (D.3c engineering smoke)

Engineering evidence only. This preparation used **no lease, no GPU work, no model load, no sidecar,
no campaign, no worker run and no protected-partition read**. It did not create or resume any attempt;
`launch-04` remains absent.

## Source

| Item | Value |
|---|---|
| Host | TASL-2 (`dowling@100.120.160.70`), remote name `d3c-launch04-prep-20261214d` |
| Output root | `/home/dowling/r1_tracks/d3c_launch04_prep_20261214d` |
| Driver | `d3c-launch04-prep-20261214d.sh`, sha256 `ce92ebabf4de9a309067f4725928cc9435ade5531e2f16cc6d563e19b51b138e` |
| Started / finished | `2026-12-14T04:18:59Z` / `2026-12-14T04:34:09Z` (`DONE`) |
| Launch commit | `2bd42a462cd403fefda8a207b80099e4f7bbecdb` (tree `33efee4c7ead05cd437061557caa88640725608f`) |
| Base commit | `8d7b1a3ebfb9b378a9dc4f162754dc1f9419c9e4` |
| Harness / static harness | `100dd560a3819853aebe2d366eca581e0bd3014a` / `0af0a49c4bee598231ab6f2193d3e25a93838a9b` |
| Interpreter | `/home/dowling/r1_tracks/d3c_smoke_20261213b/envs/torch312-np244/bin/python` (Python 3.12.16, NumPy 2.4.4) |
| Driver hash | `83d68cce061b2e7d9c6a3cc79e85b8f4cec98d9c3621bda2eb5618ac52dbbd7d` |
| Remote `SHA256SUMS` | `dade5cd606f62bda29ff404e282f53b686f44c0a1593746f228b2fe4c26e582a` (76,029 entries; re-hashed on the host) |

## Result

Focused lanes (every lane zero skipped; total 87 passed):

| Lane | Result |
|---|---:|
| `test_d3c_fixed_smoke_fixture.py` (static harness) | 5 passed |
| `test_d3c_per_call_integration.py` (launch harness) | 1 passed |
| `test_d3c_c4_features.py` | 18 passed |
| `test_d3c_audit.py` | 12 passed |
| `test_d3c_smoke.py` | 47 passed |
| `tests/trackg/test_trackg_noise_floor.py` (2 selected) | 2 passed |
| `tests/trackg/test_trackg_t0_identity.py` (2 selected) | 2 passed |

Matched full suite (`python -m pytest -q -p no:cacheprovider -rfE --continue-on-collection-errors
r1/tests`; base then tip, same interpreter/harness/environment):

| Run | Failed | Errors | Passed | Skipped | New FAILED/ERROR ids |
|---|---:|---:|---:|---:|---|
| base `8d7b1a3e` | 58 | 6 | 5,959 | 145 | — |
| tip `2bd42a46` | 58 | 6 | 6,365 | 138 | **none** |

Receipts at the launch commit:

| Receipt | Path (host) | sha256 |
|---|---|---|
| Final fixture | `…/d3c_launch04_prep_20261214d/final-fixture/receipt.json` | `dc9f33e2a4a807223dd708db9b46799de2455d4b8df87a6953d14f42a9175059` |
| Matched suite | `…/d3c_launch04_prep_20261214d/matched-suite.json` | `d7bc47f6fc35ee924a0aeb520271c4b54853731ea07579d2b81eee6088e61429` |
| Launch fixture (rebuilt at `2bd42a46` with trackp-gpu) | `…/d3c_launch04_lfixture_20261214e` → `…/launch-binding/launch04/launch-fixture-receipt.json` | `b5e55caedbfea2eb60a09ed1f7e9ec236b8e60b02b6345a24d90d3e285ceb31d` |

The rebuilt `d3c_launch_fixture/v1` receipt is byte-identical to the option-A receipt
(`b5e55cae…`), as expected: the M-1 change did not touch the offline fixture builder.

## Gate A — prepared binding fails, candidate revision B passes

**Prepared binding (must not be published).** `launch-04.json` `675d4e95…`, `runtime-04.json`
`0a8ab44f…`, addendum E (draft) `45e6e4bd…`: Gate A walked 61 expected paths / 32 named paths and
failed exactly one check:

```
FAIL sidecar.verify() raised ValueError: wrong launch
```

Cause: the bound sidecar launcher `runtime/d3c_sidecar_launcher.py` (sha256
`ac192057befe2d2ebf10f6af03e02ab121bc35cdcb901f18b1fc248de0106857`) hard-codes
`PAPER = "e277cf48dbfa0ea811329f457e19ee3ff13c19b7"`, the launch-03 commit. Launch-04 runs at
`2bd42a46…`, so the launcher refuses before any sidecar start. This is a launch-binding defect, not a
scientific outcome.

**Candidate revision B (for independent review).** A new sidecar launcher copies the pinned launcher
with exactly one line changed, `PAPER = "2bd42a462cd403fefda8a207b80099e4f7bbecdb"` (sha256
`42086633e476f0686ca17205a1c6377a680f3acfa26e0182fe46e84dc72af8f7`; diff is one line). `runtime-04b`
and `launch-04b` repoint only the launcher path/argv and the derived hashes; `launch-04b.pins.sidecar`
is the new hash. The driver, harness, paper file pins, A5 deployment, worker runtime, cgroup scope,
final/matched/launch-fixture receipts and prior attempts are unchanged. Candidate addendum E2 records
the new launch-spec/runtime hashes and the same note/receipts.

Gate A on revision B: **PASS, 0 failures**, 61 expected paths / 32 named paths, no warnings
(`candidate/gate-a-launch-04b.txt`, `.json`).

| Candidate item | sha256 |
|---|---|
| `candidate/d3c_sidecar_launcher.py` | `42086633e476f0686ca17205a1c6377a680f3acfa26e0182fe46e84dc72af8f7` |
| `candidate/runtime-04b.json` | `4b2a50e22d0a026cb9bbbb922636981a18f5ddc2d6688cd59bc7b69aa62ff352` |
| `candidate/launch-04b.json` | `a363c92ea57ad1c2e13abc88f11980fee488de8a220158d813918f0398483bf4` |
| `candidate/ADDENDUM_D3C_20261213E2.md` | `d65250bda7e7d7ba3305e8bab0656796120b0ef9467fc61f31c2adb4bd05fa31` |
| `candidate/prior-attempts-v4.json` | `0f9d8f46ccf1301d071ed8175f710f99cfc76ece9f69cd8198669109adfec3e1` |
| `candidate/gate-a-launch-04b.json` | `bd5a1f943559d7ff1709da12dfff1a38804db1c6abe1b64d2130bf39a8f328a7` |
| `candidate/gate-a-launch-04b.txt` | `5f43be06dcf8d6561600b1309fb6cf9c78218ba9b6b9e287c1d70529b47f23ab` |

**Disposition.** Revision B is a candidate, not an authorized binding. The new launcher and
`launch-04b` require a fresh independent review and a coordinator launch-binding row (a supersession of
the `sidecar` pin `ac192057…` → `42086633…`) before any publication or launch. The prepared addendum E
is kept only as evidence of the failed Gate A and must not be published. No attempt 4 was started.

## Files and hashes

`SHA256SUMS` in this directory seals the subset shipped here; `sha256sum -c SHA256SUMS` verifies it.

| File | sha256 |
|---|---|
| `remote/DONE` | `85371856f20e1e967a13a972d76edf500cacce6e13c62a5544f0dc2cb5f878a8` |
| `remote/driver.log` | `2c9ec3663f765081ede73131ed30c0621593f2dc255c4886216d7f1a72deb39d` |
| `remote/prep-summary.json` | `bf99fc07cb9a3944b1c95fd0b951e63b4c042daee113cffaaf9171451168de90` |
| `remote/run-record.txt` | `acec0a9811b738eb131c3f5f2d06cc496320cd578563d448c34f9acdf54e4396` |
| `remote/final-fixture-receipt.json` | `dc9f33e2a4a807223dd708db9b46799de2455d4b8df87a6953d14f42a9175059` |
| `remote/matched-suite.json` | `d7bc47f6fc35ee924a0aeb520271c4b54853731ea07579d2b81eee6088e61429` |
| `remote/launch-fixture-receipt.json` | `b5e55caedbfea2eb60a09ed1f7e9ec236b8e60b02b6345a24d90d3e285ceb31d` |
| `remote/launch-04.json` (prepared; not publishable) | `675d4e95a330242c9e65f4a006c60e45f82661295b8f9923a0f7fec57dea83ba` |
| `remote/runtime-04.json` (prepared; not publishable) | `0a8ab44ffa078c570929b6d21e567e6a03e026369c82b9d372ac3f36bdf51295` |
| `remote/prior-attempts-v4.json` | `0f9d8f46ccf1301d071ed8175f710f99cfc76ece9f69cd8198669109adfec3e1` |
| `remote/snapshot-policy.json` | `cf5a3d383edc08243e63a86901a9d65abf1632ec8b75f1bd9a8c55df785f19d9` |
| `remote/gate-a-launch-04.json` (failed) | `f54f10c06a97e032fe58d1feb33b279f2de0a45258c3dd82d24efe6a43ae0ca3` |
| `remote/gate-a-launch-04.txt` (failed) | `d058f7e05ed812e242a11926e7aa65e98a714d2eb63279e2cfc4c0a22e3d1c3d` |
| `drafts/ADDENDUM_D3C_20261213E.md` (prepared; not publishable) | `45e6e4bd2ea375dd9b4e3278c74dfa212768c4e6c32ad1ad35c5745a7cdefc38` |

`focused/*.json` are the focused-lane receipts named in `remote/prep-summary.json`.

## Journal

The round journal (`$PAPERB_COMPUTE_STATE/round.json`, round
`c5aa6c0c57b54152867971d1dcbb2eab`) recorded the `submitted` event for
`d3c-launch04-lfixture-20261214e` at `2026-12-14T04:41:23Z`; its remote name, pane and output root are
in `journal-launch04-lfixture.json`. The intent was written immediately before submission and was
replaced by the matching `submitted` row (the recorder keeps one row per host/kind/key). The rebuild
finished at `2026-12-14T04:42:05Z`; its `DONE` and receipt are sealed in the remote root.

## Decided alone

Chose to build the launch-fixture receipt in a detached tmux session with a stable remote name and to
keep every output in a new root; used the already-pinned trackp-gpu interpreter and no GPU, lease or
model. Chose to prepare the one-line sidecar-launcher candidate rather than edit the shared pinned
launcher in place, so the original binding and the three sealed attempts stay byte-identical. Did not
publish, launch or resume anything.
