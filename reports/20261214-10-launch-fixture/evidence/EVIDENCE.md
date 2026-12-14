# Evidence — `compute/20261213-10` option A launch-fixture fix

Engineering evidence only. No lease, GPU, model load, sidecar start, campaign or protected
partition read was used. This directory is a copy of the sealed output of the TASL-2 run
`d3c-launchfixture-20261214b`; the files are unchanged except for the two derived files named
below (`driver.log.sealed-prefix`, `remote-root-SHA256SUMS.sha256`) and this note.

## Source

| Item | Value |
|---|---|
| Host | TASL-2 (`dowling@100.120.160.70`), remote name `d3c-launchfixture-20261214b` |
| Output root | `/home/dowling/r1_tracks/d3c_launch_fixture_20261214b` |
| Driver | `remote/d3c-launchfixture-20261214b.sh`, sha256 `ae57f8be…` (full hash below) |
| Started | `2026-12-14T01:59:30Z` (first PASS line after fresh checkouts) |
| Finished | `2026-12-14T02:14:22Z` (`DONE`) |
| Tip | `8b7ba65f383da9d1184b682ae820b417cdfad346`, tree `71989e1dd264845e6859b00ebc995da019cde4a8` |
| Base | `8d7b1a3ebfb9b378a9dc4f162754dc1f9419c9e4` |
| Harness | `100dd560a3819853aebe2d366eca581e0bd3014a`; static harness `0af0a49c4bee598231ab6f2193d3e25a93838a9b` |
| Interpreter | `/home/dowling/r1_tracks/d3c_smoke_20261213b/envs/torch312-np244/bin/python` (Python 3.12.16, NumPy 2.4.4) |

The first attempt, `d3c-launchfixture-20261214a` (`remote/d3c-launchfixture-20261214a.sh`), produced
one extra checkout-only test ID because the fresh clone lacked
`refs/remotes/origin/c1-chain-checkout-20261210`. Attempt `-b` fetched that ref before the suite and
is the run of record. The `-a` script is retained for the attempt history; its output root is not part
of this bundle.

## Result

Focused lanes (all zero skipped):

| Lane | Result |
|---|---|---:|
| `fixture-static` | 5 passed |
| `fixture-launch` | 1 passed |
| `feature-bytes` | 18 passed |
| `audit-readiness` | 12 passed |
| `smoke-driver` (includes the new identity tests) | 44 passed |
| `noise-floor` | 2 passed |
| `t0-identity` | 2 passed |

Matched full suite (`python -m pytest -q -p no:cacheprovider -rfE --continue-on-collection-errors r1/tests`):

| Run | Failed | Errors | Passed | Skipped | New FAILED/ERROR ids |
|---|---:|---:|---:|---:|---|
| base `8d7b1a3e` | 58 | 6 | 5959 | 145 | — |
| tip `8b7ba65f` | 58 | 6 | 6362 | 138 | **none** |

`suite/compare.json` is the machine-readable receipt; `new_failure_error_ids` is `[]`.

## Files and hashes

Everything below is shipped in this directory. `sha256sum -c SHA256SUMS` from this directory verifies
the subset seal.

| File | sha256 |
|---|---|
| `driver.log` | `e1db1257d6bcb68826e3c8d8ba669e4d3c7f6c3d6ec32fafa0ea0891ba8bab6d` |
| `driver.log.sealed-prefix` | `80c9010403fef6cf2bde77b876edaf0bd17446617edd8dffc4f18ef822b6b105` |
| `run-record.txt` | `6cb2815aff3df44e20d5c69a1f321441f7d66304e8ba2c036bda85bad364a96f` |
| `DONE` | `7525dc1d1dfc537a2753948715287adfe62d402f88c4b0a466787d1c1d03a44e` |
| `suite/base-suite.log` | `2eec9fde8337e3dc6f9dcfeb0794b6286d6d9eb6e25f77a7115b9e81e40813ae` |
| `suite/tip-suite.log` | `2e585b93d1d886548f4a24efe17797552d8eb39038ebb496fffa328b97657c7e` |
| `suite/compare.json` | `694b9cea0c4918a05eb842a4554a6b1af45b4e3d64fa96f060100aec4d94e2ad` |
| `suite/progress.log` | `45f9b674e7d8c3d055cda20959d9c0e1ad19c99e31dc183193950b175b8f4298` |
| `focused/audit-readiness.log` | `661c08cfc688c5d67763ac43c93ab7bb6b3b8a318afa5347e77aaaa6e87373cf` |
| `focused/feature-bytes.log` | `80cb615b2c424488baa365feb3bdb8326f89a3181efe5de241cb0e60798e0fe3` |
| `focused/fixture-launch.log` | `9a6e34bed5eb9890bf813ac8fb052bed1e198a4b3b22bd8bec59a069b5da5fe4` |
| `focused/fixture-static.log` | `e972d9aa1f197b4e3910053ce624c59c8c16a177445af8a0ae425f16bd212e65` |
| `focused/noise-floor.log` | `449f48faab28952069f2e297454c2a3b0f42069bcbc27c7b2b56439fc80297ed` |
| `focused/smoke-driver.log` | `018f826574689276a18defa9f046f577c2f2cfd45f729b568bb4604cf7f36a68` |
| `focused/t0-identity.log` | `471c77f65875e4c272e08d0f1104f654c2ee63bed8cefdd055594fbb60385d29` |
| `remote/d3c-launchfixture-20261214a.sh` | `9050259a48fb62244cdf8c25c4a1cad83f406d3e4b9e687955694dfcea7d5fc9` |
| `remote/d3c-launchfixture-20261214b.sh` | `ae57f8be62eb71261918989987c9b88e84d8289fd557453c617f48e3f8895fd9` |
| `remote-root-SHA256SUMS.sha256` | `591821d002f1623370266e83187168e3e5feabf50917554fe09be352d944f1b5` |
| `journal-reconciliation-launchfixture.json` | `750de7c958b6072a5882c22b5483992e36bbca3990e1eff58cb6f4ac021a4879` |

## Journal terminal overlays

Both remote records were still `status: submitted` after they finished. Their terminal states were
added in place to `$PAPERB_COMPUTE_STATE/round.json` under an exclusive lock, preserving every
original field:

| Key | State | Finished |
|---|---|---|
| `d3c-launchfixture-20261214a` | `SUPERSEDED` (two new ids: the known `/proc` fork/exec race and the checkout-only C1 row) | `2026-12-14T01:50:42Z` |
| `d3c-launchfixture-20261214b` | `DONE` (new ids `[]`) | `2026-12-14T02:14:22Z` |

Journal before `cd159564e2d56eef01c03162784d0932589c9ebc8eaf9012e11e10938b74d0c3`, after
`1d406946de7165c413f7372fce8e6833b39f45a50be6e2d9212b424c04bbf16a`;
`journal-reconciliation-launchfixture.json` records the changed records.

## The `driver.log` seal

The driver runs under `exec > >(tee -a "$LOG") 2>&1` and writes the root `SHA256SUMS` before its
last line. The sealed entry is therefore the 60-line log without the final
`D3C_LAUNCHFIXTURE_DONE 2026-12-14T02:14:22Z` line:

```
$ shasum -a 256 driver.log.sealed-prefix
80c9010403fef6cf2bde77b876edaf0bd17446617edd8dffc4f18ef822b6b105
$ grep ' ./driver.log$' remote-root-SHA256SUMS  # (the remote root seal, not shipped)
80c9010403fef6cf2bde77b876edaf0bd17446617edd8dffc4f18ef822b6b105  ./driver.log
$ shasum -a 256 driver.log   # full log includes the final DONE line
e1db1257d6bcb68826e3c8d8ba669e4d3c7f6c3d6ec32fafa0ea0891ba8bab6d
```

This is a seal-boundary artifact, not a content change: the sealed prefix reconstructs the sealed
hash exactly, and `run-record.txt`, `suite/compare.json`, the suite logs and the focused logs all
match their sealed entries independently.

## Remote root seal

The remote run sealed its whole output root (including the three fresh checkouts) into
`$ROOT/SHA256SUMS`, sha256 `67248b6791600a9473cdd8e2d2b815b49e2a64873f1b3f8ebeb266a8ac7ce037`.
That file names thousands of checkout paths and is not shipped here; its hash is
`remote-root-SHA256SUMS.sha256`. The shipped subset seal `SHA256SUMS` covers every file in this
directory except `SHA256SUMS` itself.

`DONE` is not in the remote root seal because it is written after the seal.
