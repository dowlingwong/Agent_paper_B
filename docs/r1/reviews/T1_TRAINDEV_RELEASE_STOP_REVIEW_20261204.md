# Independent review — T1 train/dev release STOP (compute/20261204-03)

**Verdict: ACCEPTED WITH MINORS.**

**Reviewer statement.** I did not write the work under review. This was a read-only review: I did
not submit a job, start a tmux/session, edit the task branch, push `main`, or modify any remote
file. I read the record and evidence only; the values below are paths, counts, hashes and status.
No label, test-label, evaluation value, raw run log, sealed STOP text or per-split test
label-kind count is reproduced here.

**Target.** Branch `compute-20261204-03-t1-release` at
`d18b97afcb249385bf6a5d50835e71d3092ea808`, cut from published `origin/main`
`3b6abfb099037a56952fb8143c69f59abed7457a`.

## 1. Ref, parentage and scope — PASS

- `git fetch origin` completed; `git rev-parse origin/main` = `3b6abfb099037a56952fb8143c69f59abed7457a`.
- `git rev-parse origin/compute-20261204-03-t1-release` = `d18b97afcb249385bf6a5d50835e71d3092ea808`.
- `git rev-list --parents -n1 d18b97afc` = `d18b97afc 3b6abfb0`; the merge-base with `origin/main`
  is exactly `3b6abfb0`, so the branch is one commit on top of the published base.
- `git diff --name-status 3b6abfb0..d18b97afc` lists exactly six added files, all under
  `docs/r1/reports/t1_traindev_release_20261204/`: `MANIFEST.sha256`, `STOP_RECORD.md`,
  `node_spec_check.py`, `node_spec_check.tsv`, `run.sh`, `status.txt`. No package, harness or
  other path is touched.
- `git diff --check 3b6abfb0..d18b97afc` exited 0 (clean).

## 2. MANIFEST and evidence hashes — PASS, with a packaging minor

All seven entries in `MANIFEST.sha256` resolve to bytes with the recorded SHA-256:

| File | Recorded SHA-256 | Verified at | Result |
|---|---|---|---|
| `STOP_RECORD.md` | `546a60a29a1ba7ec672a2ed70808b4721d91a713fea7822b13807dd4a5f76a98` | branch | OK |
| `node_spec_check.py` | `0656b89875c15264f5c34f9c897cd7f3029817b438352fd89b31cf64ebd803a4` | branch | OK |
| `node_spec_check.tsv` | `8f4df6449c19c91e228a3019d453d1f79d39cdf0f2fb4ed28f78b7aa3e78bb1a` | branch | OK |
| `run.sh` | `c91a8f8586ab57881e9d672af2b16f63b694dea4976273f726c57c01351e6a78` | branch | OK |
| `status.txt` | `0cb90c6643bc98d55917612cb5c21064d37475473159ac47ffc2a1ecca8bf72e` | branch | OK |
| `assembly.log` | `c0ce8b78c315ec6e65429dab88a7ad7713002aaeb2fbd1dc72130e99c371371a` | author attempt worktree and TASL-2 `work/` | OK |
| `execution.log` | `863ca651396c9dd67f68e66b104fc55808235cf192f18ecd5d825db1dc0b2eed` | author attempt worktree; byte-identical to TASL-2 `driver.log` | OK |

The two `.log` files are **not tracked in the branch**: `git check-ignore` reports
`.gitignore:3:*.log`, and `git ls-files` lists only the six non-log files. They exist in the
authoring worktree, and `assembly.log` also exists in the preserved TASL-2 attempt. Their hashes
match. This does not undermine the STOP, but the branch alone cannot verify those two manifest
entries; see Minor 1.

## 3. Published preflight facts — PASS (recomputed)

Using the committed `r1.c3.release.author_rows` parser and `release.release_row("T1", "traindev",
writing=True)` on a clean checkout at the task tip:

- `R1-G5-T1-TRAINDEV-SEALED-READER` is present exactly once; decision-cell SHA-256
  `bf62e64ddb6e0b41666df52908a11522f05f1fe32b46e57841e7fdb8a224037e`.
- `R1-T1-LABELS-UNSEAL` is present exactly once; decision-cell SHA-256
  `554cb59a595d0d1d93d6e145ed19d974c683d9d32f9de55007cf5304671b9e18`.
- `R1-G5-TAILS-PREREG-AMEND` cell SHA-256 is
  `d26b444f816680105bb973138a568fa930c35ab9cce50b4be3191c1eb4a39110`; the amendment file
  `docs/r1/authorizations/C3_SWEEP2_G5_TAILS_AMENDMENT_20261127.md` hashes to
  `edcd696a2f170f8859b62b89e492a527bda2520824bd4e071587056dfb57fd1d`.
- Split v2 file `r1/c3/splits/c3_p3_split_v2.json` hashes to
  `4dd46796e50ec188b5f89ebc8f4c04e6ab60a5056f124538936dd1bb5d6ae53a`.
- C15 candidate-code manifest `docs/r1/reports/g5_p11_c15_rehearsal_20261204/candidate-code.sha256`
  hashes to `8f36c16d19cc6ab59f1b31c5e2c3911577dc5adddae6baec706c8a20341849f6`; all seven
  listed package files verify `OK` from the repository root.
- `release_row` returns `row_id` `R1-T1-LABELS-UNSEAL`, decision
  `554cb59a…`, amendment `edcd696a…`, prereg `aa1a961b…`, split `4dd46796…`, gate
  `a3f7d002…`, builder `0feed789…`, release commit `8af98215…`, and the eight expected
  G.1b summaries. This matches the record.
- The queue/report refs cited in the record also resolve: `origin/coord/coordinator` =
  `451611a5ba1c9cbf8ba935e7705efdc935b7cece` and `origin/coord/compute` =
  `ce4e300eb1f0dfc6cab7459ac91b17fd7e3fc12c`.

## 4. TASL-2 read-only reproduction — PASS (full eight-node mismatch)

- `/home/dowling/r1_tracks/t1_tasl/release-checkout-3b6abfb0` is at
  `3b6abfb099037a56952fb8143c69f59abed7457a` with no tracked changes. The report directory is
  absent there, as expected for a branch-only record.
- I ran the committed `node_spec_check.py` from that checkout via stdin (no host file was
  written). Its output is **byte-identical** to `node_spec_check.tsv`.
- Direct check:
  `git -C /home/dowling/r1_tracks/t1_tasl/harness_g5 show cbf7a003…:configs/trackg/nodes/mlab_cifar10.yaml | sha256sum`
  = `0f9d5d2173b76fb0387456f22548f1c7c8909a6bedffbda460c611c987ff73a5`, not the recorded
  `90c8364f3c35b276ad97c73ea66b9e31d9f8e128aa9be7db5a013b5eb7b4093f`.
- The Titanic addendum was checked against its own harness
  `/home/dowling/r1_tracks/t1_tasl_x/harness_titanic_g5` at `d2ce4701faf03f00efaf9c475879acf213411d3b`,
  path `third_party/mlgym/configs/trackg/nodes/mlgym_titanic.yaml`: actual
  `08876175e02d498b10680d3c35b5969b731404c513ec3fffc858374fa484ddac`, recorded
  `059fd0d50059b4627382979fc9064a9f223f79e06b616eba195eefbb3f3380c1`.

Eight-node result:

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
(`5bdce00ac51718de8547ce2d065c0e5ae83f26406ff9404f01ac42b0e2b866e7` actual vs
`5c1bdf3d84c0721818adc239186ac30ffa2c2bb3b6b373e56b236e47cbd61192` recorded); it is not in
the roster and contributes no labels, as the record says.

Provenance checks, independently repeated:

- `harness_g5` is clean at `cbf7a003`; its working-tree `mlab_cifar10.yaml` is also `0f9d5d21…`.
- The `g1b_pin` `c025f89aeafc2199bf3487b4bcaa16678273c702` also carries `0f9d5d21…` for that path.
- The content history of that path in `harness_g5` contains three SHA-256 values:
  `0f9d5d21…`, `32173877…`, `59254d1f…`; none is `90c8364f…`.
- Hashing all 321 tracked files under `configs/`, `nodes/` and `third_party/` at `cbf7a003`
  found no blob with `90c8364f…`.
- The expected `90c8364f…` does appear in the published G.1b/G.4 authorizations and in the
  G.5 cpuset spec (`cpuset_spec.mlgym_houseprice.json`, which carries all seven main-node
  values), consistent with the record's provenance diagnosis.

## 5. No release output — PASS

`/home/dowling/r1_tracks/t1_tasl/release_driver_t1-traindev-release-20261204-3b6abfb0/work`
contains exactly one file, `assembly.log` (93 bytes). There is no `table/`, no `evidence/`, no
`release/` and no `release/g5/traindev/RECEIPT.json`. The private tree's other files are
`driver.log`, `run.sh` and `status.txt`; `status.txt` is `DRIVER_EXIT=2`.

## 6. No sealed payload read — PASS

`/home/dowling/r1_tracks/t1_tasl/runs/c3_t1_labels_20261128/_access_log.jsonl`:

- size `14927` bytes;
- mtime `2026-12-01 18:29:58 -0800` (`2026-12-01T18:29` as recorded);
- SHA-256 `e963a896e01e8c1cd35afdbe1f234443493f7ea98226d1149bba595b3be18d90`;
- 46 lines, and zero lines matching `2026-12-04T22:3`.

So there is no 2026-12-04 access-log entry and no sealed-reader open. Precision note: the assembly
calls `sealed_node()` (seal-receipt and tarball hash verification) before `node_metric()`, so it
does hash sealed attempt files; it does not open the access-logged `SealedTree` reader or parse
label/evaluation rows. The record's "no sealed payload read" is correct in the reader/ledger sense
and is what the unchanged access log demonstrates.

## 7. Sanitization — PASS

The record, TSV, script, driver log and manifest contain paths, counts, hashes, status and the
binding STOP text only. I found no label, test-label, evaluation value, raw run-log content,
sealed STOP diagnostic or per-split test label-kind count. The record's STOP line is the
`node_metric()` binding refusal, which contains no protected value. Reviewers were not asked to
and did not open a sealed payload.

## 8. Judgement — correct STOP, not an operator fix

The failure is inside the published package's own binding: `node_metric()` reads the spec's
`harness_dir` at the spec's `g5_commit` and compares the blob to the spec's `node_spec_sha256`.
The operation used the spec's own values; it did not select a different harness or commit.
Because the expected values are carried by signed G.1b/G.4 authorizations and the G.5 cpuset
spec, but are not reproduced by any published `harness_g5` object, the mismatch is a provenance
defect in the signed package, not something Compute could repair without editing the package.
Changing the spec, harness or expected hash would be exactly the unauthorized adjustment the
record refused. Stopping before any label write, leaving the access log unchanged, and preserving
the private attempt is the correct action.

The next-step recommendation is correct: the coordinator/author must reconcile the signed
`node_spec_sha256` values with the published `g5_commit`/`harness_dir` binding (or issue a
corrected signed spec and note), after which a fresh attempt and independent review are required.
The recording should make clear that the reconciliation covers every artifact carrying the same
values (G.1b/G.4 authorizations, the cpuset spec and the G.5 specs), not only the two G.5 spec
files.

## Findings

1. **Minor — the two log entries are not in the branch.** `MANIFEST.sha256` lists
   `execution.log` and `assembly.log`, but both are ignored by `.gitignore:3:*.log` and are not
   tracked. They exist in the authoring worktree, and `assembly.log` in the preserved TASL-2
   attempt; all hashes match. A branch-only reader cannot verify those two entries. Recommend
   force-adding sanitized copies (as the prior Paper C STOP record does for its wrapper log) or
   stating in the record that the two captures are private attempt files and naming their
   locations.
2. **Minor — name mismatch for `execution.log`.** On TASL-2 the file is `driver.log`; its SHA-256
   is the manifest's `execution.log` value. The authoring worktree has an `execution.log` copy with
   the same hash. This is a naming/provenance ambiguity, not a hash failure.
3. **Note — "G.5 authorizations" wording.** I confirmed the expected values in the G.1b/G.4
   authorizations and the G.5 cpuset spec; I did not locate a separate G.5 authorization file
   carrying the `mlab_cifar10` value. The material claim (the values are published but absent from
   the harness) is correct; only the wording is loose.
4. **Note — TSV includes the excluded AR row.** `node_spec_check.tsv` has nine data rows: the
   eight roster nodes plus the excluded `autoresearch_fixedtokens` row. The record explains this,
   so it is not a defect; the eight roster rows are the required eight-node finding.

## Conclusion

The STOP is genuine and independently reproduced: all eight roster `node_spec_sha256` values fail
at the spec's own published `harness_dir`/`g5_commit`, no table, evidence or receipt was written,
and the sealed access log is unchanged. Compute did not adjust the package or work around the
binding. The minors concern evidence packaging and naming, not the correctness of the STOP.
