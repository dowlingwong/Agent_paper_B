# STOP — T1 train/dev release (compute/20261204-03)

**Result: STOP before any sealed payload read.** The published G.5 assembly's own
node-spec binding check failed for the first roster node and, on a full read-only
check, for every roster node. No table, evidence directory or release receipt was
written. The package was not adjusted, and the line was not retried.

| Item | Value |
|---|---|
| Task | `compute/20261204-03` — T1 train/dev release on TASL-2 |
| Published base | `origin/main` `3b6abfb099037a56952fb8143c69f59abed7457a` |
| Queue tip used | `origin/coord/coordinator` `451611a5ba1c9cbf8ba935e7705efdc935b7cece` |
| Report base | `origin/coord/compute` `ce4e300eb1f0dfc6cab7459ac91b17fd7e3fc12c` |
| Checkout | `/home/dowling/r1_tracks/t1_tasl/release-checkout-3b6abfb0` (fresh clone, `HEAD == origin/main`, no tracked changes) |
| Interpreter | `/home/dowling/r1_tracks/t1_tasl/envs/torch312/bin/python`, Python 3.12.16 |
| Environment freeze | `sweep2/g1b/env/torch312.freeze.txt` sha256 `d2e70fe45ce8db8dcf478c28a89a4d3c40fe448edd83b834c0eb8cd63ad09a42` |
| Run window | start `2026-12-04T22:32:28Z`; exit `2026-12-04T22:32:30Z` (`DRIVER_EXIT=2`) |
| Driver / private tree | `/home/dowling/r1_tracks/t1_tasl/release_driver_t1-traindev-release-20261204-3b6abfb0` (mode 700, preserved) |

## What passed before the STOP

The exact post-publication metadata preflight from
`docs/r1/proposals/T1_TRAINDEV_RELEASE_BINDINGS_DRAFT_20261130.md` passed:

- `git fetch origin`; `HEAD == origin/main == 3b6abfb0…`; no tracked changes.
- C15 candidate-code manifest `docs/r1/reports/g5_p11_c15_rehearsal_20261204/candidate-code.sha256`
  sha256 `8f36c16d19cc6ab59f1b31c5e2c3911577dc5adddae6baec706c8a20341849f6`, and all
  seven listed hashes verified.
- `git diff --exit-code a70c8872… HEAD -- sweep2/t1_tasl sweep2/g1b sweep2/g4 sweep2/s2_c2_lib.py`
  with the five published spec exclusions: clean.
- The exact sealed-reader decision is unique and hashes to
  `bf62e64ddb6e0b41666df52908a11522f05f1fe32b46e57841e7fdb8a224037e`.
- `release.release_row("T1", "traindev", writing=True)` returned:
  `row_id` `R1-T1-LABELS-UNSEAL`, `decision_sha256`
  `554cb59a595d0d1d93d6e145ed19d974c683d9d32f9de55007cf5304671b9e18`,
  `g5_tail_amendment_sha256`
  `edcd696a2f170f8859b62b89e492a527bda2520824bd4e071587056dfb57fd1d`,
  `prereg_sha256` `aa1a961ba8eb4ab5c45579ea194260597ea3c2a804c731c92ed4ee778d7d7cc5`,
  `split_sha256` `4dd46796e50ec188b5f89ebc8f4c04e6ab60a5056f124538936dd1bb5d6ae53a`,
  `gate_sha256` `a3f7d002b54829c1fa40b7b18a1e2f4c5327749f20ae3ab7e0751b68c009cf23`,
  `builder_sha256` `0feed789e5e98b005995b4e0e933f3ef33ef1efcede02591e4f2df29bbf62c6e`,
  `release_commit` `8af98215ef10558d3aef944ba84ffe71ff260fa3`. Test is not released.
- The eight-node roster is exactly the seven sealed main nodes minus
  `autoresearch_fixedtokens`, plus `mlgym_titanic`.
- Spec and note hashes match the reviewed ledger: `g5_tasl_spec.json`
  `7dcc5815…dfaa4e`, Titanic addendum `2b68a4f4…f50ad5b`, main note
  `4000c1db…b4f59`, and all four addendum notes.

## The STOP

`g5_tasl.py assemble --stage traindev` exited before reading any sealed payload with:

```text
STOP: mlab_cifar10's node spec at the G.5 commit is missing or differs from node_spec_sha256
```

`g5_assemble.node_metric()` runs

```text
git -C <harness_dir> show <g5_commit>:<spec_path>
```

and compares the SHA-256 of that blob with the spec's `node_spec_sha256`. At the
spec's **own** `harness_families.G5-7.g5_commit` `cbf7a0030d73fbc73e2735a6b0e33f25ddf04a98`,
`configs/trackg/nodes/mlab_cifar10.yaml` hashes to
`0f9d5d2173b76fb0387456f22548f1c7c8909a6bedffbda460c611c987ff73a5`, while the
published spec records `90c8364f3c35b276ad97c73ea66b9e31d9f8e128aa9be7db5a013b5eb7b4093f`.

The read-only full check `node_spec_check.py` (in this directory) reproduces the
same failure for every roster node:

| Spec | Node | Family commit | Actual sha256 at that commit | Recorded `node_spec_sha256` | Verdict |
|---|---|---|---|---|---|
| `g5_tasl_spec.json` | `mlab_cifar10` | `cbf7a003…` | `0f9d5d2173b76fb0387456f22548f1c7c8909a6bedffbda460c611c987ff73a5` | `90c8364f3c35b276ad97c73ea66b9e31d9f8e128aa9be7db5a013b5eb7b4093f` | MISMATCH |
| `g5_tasl_spec.json` | `mlab_imdb` | `cbf7a003…` | `96a79725f08e2630da7a8c92041e94069e789d087ed33162c7e0b2e78148b38b` | `0123a8a771f5abc1028dd83fab7afdf67afb053f7bf064c693f081ec13601510` | MISMATCH |
| `g5_tasl_spec.json` | `mlab_ogbn_arxiv` | `cbf7a003…` | `97feff8a52ff0a083239766a2a15eb2ffcdcbe5b8d3fb8450b47b1a8a2c19be3` | `e952df6a2f3f9abfdca944805e57a86604770d289101135fe45763b510752c0c` | MISMATCH |
| `g5_tasl_spec.json` | `mlgym_cifar10` | `cbf7a003…` | `a03585ff396d579e19e024c80824344fadd52dcfbc92b74292ef76926d6c8d99` | `f1360bcd01b0a68b8262360c68a6d5b4adad70cd46d127b539791b1ee3eadad1` | MISMATCH |
| `g5_tasl_spec.json` | `mlgym_fmnist` | `cbf7a003…` | `a9844f013dfb204b363386e1af68c5f2e5b837e289c83a91ee6babb53d52378b` | `65f229affedca7abcc0a78792053cf5fa3c8a1237bf683298faa03e674a152e9` | MISMATCH |
| `g5_tasl_spec.json` | `mlgym_breakout_minatar` | `cbf7a003…` | `b3cedcd6bbb0f306eb6a536037fafbd8e8a374e42f0d30b7b2e104a2ea539f1c` | `db57b202301e323d4471cf23ef6ad3b822d5f5e0d471f1896ffda3041af2a10a` | MISMATCH |
| `g5_tasl_spec.json` | `mlgym_houseprice` | `cbf7a003…` | `1b95447d3d1c0753a11749fc4b11639959e770f1aa10a142b2ff583d5a92a389` | `2f150cded7c846a28fd97113519333a33d9775588a7d6c7bd0d9dcc05e85c049` | MISMATCH |
| `g5_tasl_addendum_mlgym_titanic_20261128.json` | `mlgym_titanic` | `d2ce4701…` | `08876175e02d498b10680d3c35b5969b731404c513ec3fffc858374fa484ddac` | `059fd0d50059b4627382979fc9064a9f223f79e06b616eba195eefbb3f3380c1` | MISMATCH |
| `g5_tasl_spec.json` (excluded) | `autoresearch_fixedtokens` | `ccdb3774…` | `5bdce00ac51718de8547ce2d065c0e5ae83f26406ff9404f01ac42b0e2b866e7` | `5c1bdf3d84c0721818adc239186ac30ffa2c2bb3b6b373e56b236e47cbd61192` | MISMATCH |

The excluded `autoresearch_fixedtokens` row is shown only for completeness; it
contributes zero labels and is not part of the release roster.

## Provenance check (read-only)

- The expected values appear in the G.1b and G.4 authorizations and in
  `docs/r1/reports/g5_cpuset_20261128/cpuset_spec.mlgym_houseprice.json`, but no
  tracked file at the spec's `harness_dir`/`g5_commit` reproduces them.
- The current `harness_g5` history has three `mlab_cifar10.yaml` blobs
  (`0f9d5d21…`, `32173877…`, `59254d1f…`), none of them `90c8364f…`.
- A scan of all 321 tracked files under `configs/`, `nodes/` and `third_party/`
  at `cbf7a003` found no file with the expected `90c8364f…` hash.
- The paper repository's `sweep2/g1b` tree and its history contain no file with
  the expected hash; the census commit `76f1d7ba` is a paper-repository commit,
  not an object in `harness_g5`.
- The `g1b_pin` `c025f89a…` and the current G.5 commit `cbf7a003…` both carry
  `0f9d5d21…` for this file, so this is not a G.5-only checkout drift.

This is a provenance mismatch between the published `node_spec_sha256` values and
the published `g5_commit`/`harness_dir` binding. Compute did not edit the signed
spec, the harness checkout or the package, and did not substitute another harness.

## What was not done

- No table, `evidence/`, `release/`, `label_block.traindev.jsonl` or
  `RECEIPT.json` was written. `work/` contains only `assembly.log` (93 bytes).
- No sealed payload was read. `runs/c3_t1_labels_20261128/_access_log.jsonl`
  is unchanged: 14,927 bytes, mtime 2026-12-01T18:29, sha256
  `e963a896e01e8c1cd35afdbe1f234443493f7ea98226d1149bba595b3be18d90`;
  no entry at 2026-12-04T22:3xZ.
- No label, test label, evaluation value, raw log, STOP text or per-split
  label-kind count was read, printed or published.
- No scheduler job, no new tmux attempt, no retry, no package edit, no file
  moved or deleted. The private driver tree is preserved.

## Evidence hashes

| File | sha256 |
|---|---|
| `execution.log` (driver log, includes the exact preflight and the STOP) | `863ca651396c9dd67f68e66b104fc55808235cf192f18ecd5d825db1dc0b2eed` |
| `assembly.log` (93-byte STOP line) | `c0ce8b78c315ec6e65429dab88a7ad7713002aaeb2fbd1dc72130e99c371371a` |
| `status.txt` (`DRIVER_EXIT=2`) | `0cb90c6643bc98d55917612cb5c21064d37475473159ac47ffc2a1ecca8bf72e` |
| `run.sh` (exact driver) | `c91a8f8586ab57881e9d672af2b16f63b694dea4976273f726c57c01351e6a78` |
| `node_spec_check.tsv` | recorded in `MANIFEST.sha256` |
| `node_spec_check.py` | recorded in `MANIFEST.sha256` |

`execution.log` is the byte-identical copy of the TASL-2 driver log
(`.../release_driver_t1-traindev-release-20261204-3b6abfb0/driver.log`), with the
same sha256. Both `.log` captures are force-added to this branch because the
repository's `.gitignore` ignores `*.log`; `MANIFEST.sha256` verifies them from
the branch tree.

## What happens next

1. Coordinator/author reconcile the signed `node_spec_sha256` values with the
   published `g5_commit`/`harness_dir` binding (or issue a corrected signed spec
   and note). Compute cannot adjust or work around this.
2. After a corrected signed package is published, repeat the metadata preflight
   and the train/dev release in a **new** private attempt directory. The current
   attempt is consumed as a STOP and is not resumed.
3. Independent review of this STOP record and its evidence is requested before
   the coordinator publishes the disposition.

**Sanitization.** This record and its captures carry only paths, counts, hashes
and status. They contain no label, test-label, evaluation, raw-run or split-kind
value. No sealed payload was opened.

**Review status:** pending independent review.
