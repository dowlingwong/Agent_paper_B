# Independent review — T1 train/dev release STOP (compute/20261204-03), r2

**Verdict: ACCEPTED.**

**Revision.** The r1 review of `d18b97afcb249385bf6a5d50835e71d3092ea808` was
ACCEPTED WITH MINORS. This r2 review is of `6a53b2a74d1faefa1c106fc4e30d06d64d094c23`
(two commits on `3b6abfb099037a56952fb8143c69f59abed7457a`) and verifies the three
r1 minors: the two `.log` captures are now tracked, the record explains the
`execution.log`/`driver.log` naming, and the provenance wording is corrected. The
substantive STOP evidence is unchanged and remains correct. No remaining minor.

**Reviewer statement.** I did not write the work under review. This was a
read-only review: I did not submit a job, start a tmux/session, edit the task
branch, push `main`, or modify any remote file. I read the record and evidence
only; the values below are paths, counts, hashes and status. No label, test-label,
evaluation value, raw run log, sealed STOP text or per-split test label-kind count
is reproduced here.

**Target.** Branch `compute-20261204-03-t1-release` at
`6a53b2a74d1faefa1c106fc4e30d06d64d094c23`, two commits cut from published
`origin/main` `3b6abfb099037a56952fb8143c69f59abed7457a`.

## 1. Ref, parentage and scope — PASS

- `git fetch origin`; `git ls-remote origin` confirms `refs/heads/main` =
  `3b6abfb099037a56952fb8143c69f59abed7457a` and `refs/heads/compute-20261204-03-t1-release`
  = `6a53b2a74d1faefa1c106fc4e30d06d64d094c23`.
- `git rev-list --parents -n1 6a53b2a74` = `6a53b2a74 d18b97afc`; the r2 tip is
  one commit on r1 `d18b97afc`, which is one commit on `3b6abfb0`. The r2
  merge-base with `origin/main` is `3b6abfb0`.
- `git diff --name-status d18b97afc..6a53b2a74` lists exactly four files, all
  under `docs/r1/reports/t1_traindev_release_20261204/`: modified
  `MANIFEST.sha256` and `STOP_RECORD.md`; added `assembly.log` and
  `execution.log`.
- `git diff --name-only 3b6abfb0..6a53b2a74` has no path outside that report
  directory; the package and harness are untouched.
- `git diff --check 3b6abfb0..6a53b2a74` and `git diff --check d18b97afc..6a53b2a74`
  both exited 0.
- `git ls-tree -r 6a53b2a74 -- docs/r1/reports/t1_traindev_release_20261204`
  contains all eight files, including both `.log` captures (93-byte
  `assembly.log` and 4,051-byte `execution.log`), plus `MANIFEST.sha256`,
  `STOP_RECORD.md`, `node_spec_check.py`, `node_spec_check.tsv`, `run.sh` and
  `status.txt`.

## 2. MANIFEST and evidence hashes — PASS

In a clean checkout of `6a53b2a74`, from the report directory,
`shasum -a 256 -c MANIFEST.sha256` returns `OK` for all seven listed files
(exit 0):

| File | Recorded SHA-256 | Verification | Result |
|---|---|---|---|
| `STOP_RECORD.md` | `ff9d91713e150da90d0043366163546fe60def7a964b5aecfb4dacd48b038152` | branch tree | OK |
| `node_spec_check.py` | `0656b89875c15264f5c34f9c897cd7f3029817b438352fd89b31cf64ebd803a4` | branch tree | OK |
| `node_spec_check.tsv` | `8f4df6449c19c91e228a3019d453d1f79d39cdf0f2fb4ed28f78b7aa3e78bb1a` | branch tree | OK |
| `run.sh` | `c91a8f8586ab57881e9d672af2b16f63b694dea4976273f726c57c01351e6a78` | branch tree | OK |
| `status.txt` | `0cb90c6643bc98d55917612cb5c21064d37475473159ac47ffc2a1ecca8bf72e` | branch tree | OK |
| `assembly.log` | `c0ce8b78c315ec6e65429dab88a7ad7713002aaeb2fbd1dc72130e99c371371a` | branch tree and TASL-2 `work/` | OK |
| `execution.log` | `863ca651396c9dd67f68e66b104fc55808235cf192f18ecd5d825db1dc0b2eed` | branch tree; equals TASL-2 `driver.log` | OK |

`git show HEAD:.../execution.log | shasum -a 256` =
`863ca651396c9dd67f68e66b104fc55808235cf192f18ecd5d825db1dc0b2eed`; the same
operation on `assembly.log` =
`c0ce8b78c315ec6e65429dab88a7ad7713002aaeb2fbd1dc72130e99c371371a`. Both are
now `git ls-files` entries despite `.gitignore:3:*.log`, so the r1 packaging
minor is resolved. The record's new paragraph correctly states that
`execution.log` is the byte-identical copy of the TASL-2
`release_driver_t1-traindev-release-20261204-3b6abfb0/driver.log` with the same
sha256 and that both captures were force-added.

## 3. Published preflight facts — PASS (recomputed at r2)

Using the committed `r1.c3.release.author_rows` parser and
`release.release_row("T1", "traindev", writing=True)` on the clean r2 checkout:

- `R1-G5-T1-TRAINDEV-SEALED-READER` is present exactly once; decision-cell SHA-256
  `bf62e64ddb6e0b41666df52908a11522f05f1fe32b46e57841e7fdb8a224037e`.
- `R1-T1-LABELS-UNSEAL` is present exactly once; decision-cell SHA-256
  `554cb59a595d0d1d93d6e145ed19d974c683d9d32f9de55007cf5304671b9e18`.
- `R1-G5-TAILS-PREREG-AMEND` cell SHA-256 is
  `d26b444f816680105bb973138a568fa930c35ab9cce50b4be3191c1eb4a39110`; the
  amendment file `docs/r1/authorizations/C3_SWEEP2_G5_TAILS_AMENDMENT_20261127.md`
  hashes to `edcd696a2f170f8859b62b89e492a527bda2520824bd4e071587056dfb57fd1d`.
- Split v2 file `r1/c3/splits/c3_p3_split_v2.json` hashes to
  `4dd46796e50ec188b5f89ebc8f4c04e6ab60a5056f124538936dd1bb5d6ae53a`.
- C15 candidate-code manifest
  `docs/r1/reports/g5_p11_c15_rehearsal_20261204/candidate-code.sha256` hashes to
  `8f36c16d19cc6ab59f1b31c5e2c3911577dc5adddae6baec706c8a20341849f6`; all seven
  listed package files verify `OK`.
- `release_row` returns `row_id` `R1-T1-LABELS-UNSEAL`, decision `554cb59a…`,
  amendment `edcd696a…`, split `4dd46796…`, release commit `8af98215…`, and the
  eight expected G.1b summaries. This matches the record.

The r2 diff does not touch `PLAN.md`, the authorizations, the specs, the split,
the C15 manifest, `r1/c3/release.py` or any package file, so these values are
unchanged from the r1 review.

## 4. TASL-2 read-only reproduction — PASS (unchanged, full eight-node mismatch)

- `/home/dowling/r1_tracks/t1_tasl/release-checkout-3b6abfb0` is still at
  `3b6abfb099037a56952fb8143c69f59abed7457a` with zero tracked changes.
- Running the committed `node_spec_check.py` from the r2 branch (via stdin, so
  no host file is written) from that checkout produces output byte-identical to
  `node_spec_check.tsv`.
- Direct check:
  `git -C /home/dowling/r1_tracks/t1_tasl/harness_g5 show cbf7a003…:configs/trackg/nodes/mlab_cifar10.yaml | sha256sum`
  = `0f9d5d2173b76fb0387456f22548f1c7c8909a6bedffbda460c611c987ff73a5`, not the
  recorded `90c8364f3c35b276ad97c73ea66b9e31d9f8e128aa9be7db5a013b5eb7b4093f`.
- The Titanic addendum at its own harness
  `/home/dowling/r1_tracks/t1_tasl_x/harness_titanic_g5` at `d2ce4701…`, path
  `third_party/mlgym/configs/trackg/nodes/mlgym_titanic.yaml`, is
  `08876175e02d498b10680d3c35b5969b731404c513ec3fffc858374fa484ddac`, not the
  recorded `059fd0d50059b4627382979fc9064a9f223f79e06b616eba195eefbb3f3380c1`.

Eight-node result (all mismatch):

| Node | Actual at family commit | Recorded `node_spec_sha256` | Verdict |
|---|---|---|---|
| `mlab_cifar10` | `0f9d5d2173b76fb0387456f22548f1c7c8909a6bedffbda460c611c987ff73a5` | `90c8364f3c35b276ad97c73ea66b9e31d9f8e128aa9be7db5a013b5eb7b4093f` | MISMATCH |
| `mlab_imdb` | `96a79725f08e2630da7a8c92041e94069e789d087ed33162c7e0b2e78148b38b` | `0123a8a771f5abc1028dd83fab7afdf67afb053f7bf064c693f081ec13601510` | MISMATCH |
| `mlab_ogbn_arxiv` | `97feff8a52ff0a083239766a2a15eb2ffcdcbe5b8d3fb8450b47b1a8a2c19be3` | `e952df6a2f3f9abfdca944805e57a86604770d289101135fe45763b510752c0c` | MISMATCH |
| `mlgym_cifar10` | `a03585ff396d579e19e024c80824344fadd52dcfbc92b74292ef76926d6c8d99` | `f1360bcd01b0a68b8262360c68a6d5b4adad70cd46d127b539791b1ee3eadad1` | MISMATCH |
| `mlgym_fmnist` | `a9844f013dfb204b363386e1af68c5f2e5b837e289c83a91ee6babb53d52378b` | `65f229affedca7abcc0a78792053cf5fa3c8a1237bf683298faa03e674a152e9` | MISMATCH |
| `mlgym_breakout_minatar` | `b3cedcd6bbb0f306eb6a536037fafbd8e8a374e42f0d30b7b2e104a2ea539f1c` | `db57b202301e323d4471cf23ef6ad3b822d5f5e0d471f1896ffda3041af2a10a` | MISMATCH |
| `mlgym_houseprice` | `1b95447d3d1c0753a11749fc4b11639959e770f1aa10a142b2ff583d5a92a389` | `2f150cded7c846a28fd97113519333a33d9775588a7d6c7bd0d9dcc05e85c049` | MISMATCH |
| `mlgym_titanic` | `08876175e02d498b10680d3c35b5969b731404c513ec3fffc858374fa484ddac` | `059fd0d50059b4627382979fc9064a9f223f79e06b616eba195eefbb3f3380c1` | MISMATCH |

The excluded `autoresearch_fixedtokens` row in the TSV is also `MISMATCH`
(`5bdce00a…` actual vs `5c1bdf3d…` recorded); it is not in the roster and
contributes no labels, as the record says. The provenance checks are unchanged:
`harness_g5` is clean at `cbf7a003`; the working file and the `g1b_pin`
`c025f89a…` both carry `0f9d5d21…`; the path's content history has three
SHA-256 values (`0f9d5d21…`, `32173877…`, `59254d1f…`), none `90c8364f…`; and
hashing all 321 tracked files under `configs/`, `nodes/` and `third_party/` at
`cbf7a003` found none.

## 5. No release output — PASS

`/home/dowling/r1_tracks/t1_tasl/release_driver_t1-traindev-release-20261204-3b6abfb0/work`
still contains exactly one file, `assembly.log` (93 bytes). There is no
`table/`, no `evidence/`, no `release/` and no
`release/g5/traindev/RECEIPT.json`. `status.txt` is `DRIVER_EXIT=2`.

## 6. No sealed payload read — PASS

`/home/dowling/r1_tracks/t1_tasl/runs/c3_t1_labels_20261128/_access_log.jsonl`:

- size `14927` bytes;
- mtime `2026-12-01 18:29:58 -0800`;
- SHA-256 `e963a896e01e8c1cd35afdbe1f234443493f7ea98226d1149bba595b3be18d90`;
- zero lines matching `2026-12-04T22:3`.

So there is no 2026-12-04 access-log entry and no sealed-reader open. As in r1,
the assembly verifies sealed receipts/tarball hashes via `sealed_node()` before
`node_metric()`, but it does not open the access-logged `SealedTree` reader or
parse label/evaluation rows. The record's "no sealed payload read" is correct in
the reader/ledger sense.

## 7. Sanitization — PASS

The record, TSV, script, driver capture and manifest contain paths, counts,
hashes, status and the binding STOP text only. The newly tracked `execution.log`
is the driver log (`START`/path/preflight hashes/`BLOCK` markers), and
`assembly.log` is the 93-byte `node_metric()` refusal; neither carries a label,
test-label, evaluation value, raw run-log content, sealed STOP diagnostic or
per-split test label-kind count. I found no protected value in the r2 additions.

## 8. Judgement — correct STOP, not an operator fix

The failure is inside the published package's own binding: `node_metric()` reads
the spec's `harness_dir` at the spec's `g5_commit` and compares the blob to the
spec's `node_spec_sha256`. The operation used the spec's own values; it did not
select a different harness or commit. Because the expected values are carried by
signed G.1b/G.4 authorizations and the G.5 cpuset spec, but are not reproduced by
any published `harness_g5` object, the mismatch is a provenance defect in the
signed package, not something Compute could repair without editing the package.
Changing the spec, harness or expected hash would be exactly the unauthorized
adjustment the record refused. Stopping before any label write, leaving the
access log unchanged, and preserving the private attempt is the correct action.

The next-step recommendation remains correct: the coordinator/author must
reconcile the signed `node_spec_sha256` values with the published
`g5_commit`/`harness_dir` binding (or issue a corrected signed spec and note),
after which a fresh attempt and independent review are required. The
reconciliation should cover every artifact carrying the same values (G.1b/G.4
authorizations, the cpuset spec and the G.5 specs), not only the two G.5 spec
files.

## Findings

The three r1 minors are resolved:

1. **Logs tracked — resolved.** `git ls-tree -r 6a53b2a74` lists `assembly.log`
   and `execution.log`; `shasum -a 256 -c MANIFEST.sha256` in a clean checkout
   passes for all seven entries.
2. **`execution.log` naming — resolved.** The record now states that it is the
   byte-identical copy of the TASL-2 `driver.log` with the same sha256, and that
   both `.log` captures were force-added.
3. **Provenance wording — resolved.** The record now says "G.1b and G.4
   authorizations and the G.5 cpuset spec", which matches what I could verify.

Remaining note, not a defect: `node_spec_check.tsv` has nine data rows (the eight
roster nodes plus the excluded `autoresearch_fixedtokens` row), and the record
explains the exclusion. Because `.gitignore` still matches `*.log`, any future
regeneration of the two captures must again be force-added to stay tracked.

## Conclusion

The r2 tip resolves the r1 packaging and wording minors. The substantive STOP is
unchanged and independently reproduced: all eight roster `node_spec_sha256`
values fail at the spec's own published `harness_dir`/`g5_commit`, no table,
evidence or receipt was written, and the sealed access log is unchanged. Compute
did not adjust the package or work around the binding. **ACCEPTED** at
`6a53b2a74d1faefa1c106fc4e30d06d64d094c23`.
