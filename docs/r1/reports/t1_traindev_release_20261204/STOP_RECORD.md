# STOP — T1 train/dev release (compute/20261204-03), r4

**Result: STOP at the published assembly's node-spec check; no release output and no
sealed outcome decoded, returned or released.** The assembly stopped at the first
roster node, `mlab_cifar10`; the read-only full check reproduces the same mismatch
for all eight release nodes and the excluded AR control. It compares the **raw Git
blob** SHA-256 with a signed **canonical YAML** digest, and all eight release nodes
reproduce the signed value under the canonical digest. R3 corrected the
root-cause and sealed-access wording of r1/r2 after the independent desk review
(`local-20261204-39`, CHANGES REQUIRED); **r4 applies the three precision minors of
the r3 review** (`compute-20261204-03-t1-release-review-r3`). Neither version
changes the refusal, the package or the attempt.

| Item | Value |
|---|---|
| Task | `compute/20261204-03` — T1 train/dev release on TASL-2 |
| Published base | `origin/main` `3b6abfb099037a56952fb8143c69f59abed7457a` |
| Queue tip used | `origin/coord/coordinator` `451611a5ba1c9cbf8ba935e7705efdc935b7cece` |
| Report base | `origin/coord/compute` `a48bf56a99e917912839b13ccb013bd8d95098da` (round 72) |
| Checkout | `/home/dowling/r1_tracks/t1_tasl/release-checkout-3b6abfb0` (fresh clone, `HEAD == origin/main`, no tracked changes) |
| Interpreter | `/home/dowling/r1_tracks/t1_tasl/envs/torch312/bin/python`, Python 3.12.16 |
| PyYAML (canonical check) | 6.0.3 |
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

`g5_tasl.py assemble --stage traindev` exited before reading any outcome with:

```text
STOP: mlab_cifar10's node spec at the G.5 commit is missing or differs from node_spec_sha256
```

`g5_assemble.node_metric()` runs

```text
git -C <harness_dir> show <g5_commit>:<spec_path>
```

and compares the SHA-256 of that **raw Git blob** with the spec's `node_spec_sha256`.
At the spec's own `harness_families.G5-7.g5_commit`
`cbf7a0030d73fbc73e2735a6b0e33f25ddf04a98`,
`configs/trackg/nodes/mlab_cifar10.yaml` has raw SHA-256
`0f9d5d2173b76fb0387456f22548f1c7c8909a6bedffbda460c611c987ff73a5`, while the
published spec records `90c8364f3c35b276ad97c73ea66b9e31d9f8e128aa9be7db5a013b5eb7b4093f`.

## Corrected root cause: canonical digest, not raw blob

The signed `node_spec_sha256` values are the harness's **canonical** node-spec
digest, not a raw-file digest. `node_template.TrackGNodeSpec.from_mapping` assigns

```text
raw_sha256 = _canonical_sha256(payload)
             = sha256(json.dumps(payload, sort_keys=True, separators=(",", ":"),
                                 ensure_ascii=False, default=str))
```

over `yaml.safe_load(blob)` (`src/autoresearch/trackg/node_template.py`, the
`_canonical_sha256` helper at the pinned `cbf7a003`/`d2ce4701` commits). Applying
that exact rule to the published harness blobs reproduces **all eight release
nodes and the excluded AR control**:

| Node | Raw blob | Canonical | Recorded | Raw | Canonical |
|---|---|---|---|---|---|
| `mlab_cifar10` | `0f9d5d21…` | `90c8364f…` | `90c8364f…` | DIFFERS | **MATCH** |
| `mlab_imdb` | `96a79725…` | `0123a8a7…` | `0123a8a7…` | DIFFERS | **MATCH** |
| `mlab_ogbn_arxiv` | `97feff8a…` | `e952df6a…` | `e952df6a…` | DIFFERS | **MATCH** |
| `mlgym_cifar10` | `a03585ff…` | `f1360bcd…` | `f1360bcd…` | DIFFERS | **MATCH** |
| `mlgym_fmnist` | `a9844f01…` | `65f229af…` | `65f229af…` | DIFFERS | **MATCH** |
| `mlgym_breakout_minatar` | `b3cedcd6…` | `db57b202…` | `db57b202…` | DIFFERS | **MATCH** |
| `mlgym_houseprice` | `1b95447d…` | `2f150cde…` | `2f150cde…` | DIFFERS | **MATCH** |
| `mlgym_titanic` (addendum) | `08876175…` | `059fd0d5…` | `059fd0d5…` | DIFFERS | **MATCH** |
| `autoresearch_fixedtokens` (excluded) | `5bdce00a…` | `5c1bdf3d…` | `5c1bdf3d…` | DIFFERS | **MATCH** |

The full 64-character values and commits are in `node_spec_canonical.tsv`,
regenerated on TASL-2 by `node_spec_canonical_check.py` (read-only) from the
published specs and the pinned harness checkouts; the earlier raw-only table is
retained unchanged in `node_spec_check.tsv`. The independent review reproduced the
same nine canonical matches from the published metadata and source
(`T1_TRAINDEV_RELEASE_STOP_NODE_HASHES_20261204.tsv`, sha256
`a86ceae1e5d502c5439209a7d3ec87d18f2ec0bd09b4effdacd85392f3c16228`).

**Therefore the refusal is a representation mismatch inside `node_metric()`
(raw blob vs canonical digest) for the same published node specification. It is
not evidence that the signed values changed, that the pinned commit is wrong, or
that the package needs new `node_spec_sha256` values.** The earlier r1/r2
attribution to a "provenance mismatch" and the proposal to reconcile or replace
the signed pins were incorrect and are withdrawn. Compute did not edit the signed
spec, the harness checkout or the package, and did not substitute a harness.

## Sealed access

`g5_assemble.derive()` calls, in order:

```text
inputs = sealed_node(spec, node, spec_sha256)
metric = node_metric(spec, node, git=git)      # <-- stops here
data   = read_node(spec, node, inputs, tree, stage, purpose_head=purpose_head)
```

`derive()` first calls `sealed_run_checks()`, which verifies the sealed run
directory `_run`. For the first sorted roster node (`mlab_cifar10`),
`sealed_node()` verifies `root/_node`, and `_one_attempt()` verifies each
campaign/audit attempt directory. `g5_seal.verify_sealed()` hashes every
non-receipt regular file in each verified directory, including the campaign
`out.tar` archives. Because `derive()` stops at that first node, only
`mlab_cifar10`'s verified attempt archives were hashed before the STOP; no other
roster node's archives were touched. `_one_attempt()` also loads each attempt's
`job_record.json` and inspects its `stop`/`stop_class`; the verified first-node
attempts contained no stopped sibling, and no STOP text was printed or published.
The refusal occurs before `read_node()`, which is the outcome reader; it did not
decode, return, print or publish a campaign or audit outcome.

`runs/c3_t1_labels_20261128/_access_log.jsonl` is unchanged: 14,927 bytes, mtime
`2026-12-01T18:29`, sha256
`e963a896e01e8c1cd35afdbe1f234443493f7ea98226d1149bba595b3be18d90`; no
`2026-12-04T22:3x` entry was added. `work/` contains only `assembly.log` (93 bytes):
no `table/`, `evidence/`, `release/`, `label_block.traindev.jsonl` or
`RECEIPT.json`. The coordinator should record the seal-verification archive
hashing separately from outcome decoding and decide its disposition under the
signed reader scope.

## What was not done

- No table, `evidence/`, `release/`, `label_block.traindev.jsonl` or
  `RECEIPT.json` was written.
- No sealed outcome was decoded, returned or released; no label, test label,
  evaluation value, raw log, STOP text or per-split label-kind count was decoded,
  printed or published. Seal verification did hash archive bytes and read
  `job_record.json` `stop`/`stop_class` fields (above).
- No scheduler job, no new tmux attempt, no retry, no package edit, no check
  relaxed, no file moved or deleted. The private driver tree is preserved.

## Evidence hashes

| File | sha256 |
|---|---|
| `execution.log` (driver log, includes the exact preflight and the STOP) | `863ca651396c9dd67f68e66b104fc55808235cf192f18ecd5d825db1dc0b2eed` |
| `assembly.log` (93-byte STOP line) | `c0ce8b78c315ec6e65429dab88a7ad7713002aaeb2fbd1dc72130e99c371371a` |
| `status.txt` (`DRIVER_EXIT=2`) | `0cb90c6643bc98d55917612cb5c21064d37475473159ac47ffc2a1ecca8bf72e` |
| `run.sh` (exact driver) | `c91a8f8586ab57881e9d672af2b16f63b694dea4976273f726c57c01351e6a78` |
| `node_spec_check.tsv` (raw-only, r2 capture) | `8f4df6449c19c91e228a3019d453d1f79d39cdf0f2fb4ed28f78b7aa3e78bb1a` |
| `node_spec_canonical.tsv` (r3 capture, nine rows) | recorded in `MANIFEST.sha256` |
| `node_spec_canonical_check.py` (r3 read-only reproducer) | recorded in `MANIFEST.sha256` |
| `STOP_RECORD.md` (this file) | recorded in `MANIFEST.sha256` |
| Sealed access log (unchanged) | `e963a896e01e8c1cd35afdbe1f234443493f7ea98226d1149bba595b3be18d90` |
| C15 candidate manifest | `8f36c16d19cc6ab59f1b31c5e2c3911577dc5adddae6baec706c8a20341849f6` |
| Train/dev decision cell | `554cb59a595d0d1d93d6e145ed19d974c683d9d32f9de55007cf5304671b9e18` |
| Sealed-reader cell | `bf62e64ddb6e0b41666df52908a11522f05f1fe32b46e57841e7fdb8a224037e` |
| Tails amendment | `edcd696a2f170f8859b62b89e492a527bda2520824bd4e071587056dfb57fd1d` |
| Split v2 | `4dd46796e50ec188b5f89ebc8f4c04e6ab60a5056f124538936dd1bb5d6ae53a` |

`execution.log` is the byte-identical copy of the TASL-2 driver log
(`.../release_driver_t1-traindev-release-20261204-3b6abfb0/driver.log`), with the
same sha256. Both `.log` captures are force-added to this branch because the
repository's `.gitignore` ignores `*.log`; `MANIFEST.sha256` verifies them from
the branch tree.

## What happens next

1. The coordinator owns the disposition of the STOP and of the seal-verification
   archive hashing under the signed reader scope.
2. Route a separately reviewed **assembly/preflight correction** that compares
   each committed node spec with the harness's existing canonical meaning, handles
   mismatches before any seal read, and adds a metadata-only preflight against all
   eight pinned production blobs. That unit needs valid and altered-digest tests,
   the before-open ordering, a full-suite comparison against its base, an
   independent review of the exact candidate, and reconciliation of the changed
   executable and C15 pins with the signed release boundary before any new
   authorization.
3. After a corrected package/authorization is published, repeat the metadata
   preflight and the train/dev release in a **new** private attempt directory. The
   current attempt is consumed as a STOP and is not resumed.
4. Independent review of this r3 record (r4 precision edits) and its evidence is
   requested before the coordinator publishes the disposition.

**Sanitization.** This record and its captures carry only paths, counts, hashes and
status. They contain no label, test-label, evaluation, raw-run or split-kind value.
No sealed outcome was decoded or published.

**Review status:** r3 review **ACCEPTED WITH MINORS**; r4 applies the three precision minors, delta recheck requested.
