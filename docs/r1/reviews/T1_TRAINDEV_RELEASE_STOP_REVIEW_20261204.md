# Independent review — T1 train/dev release STOP (compute/20261204-03), r3

**Verdict: ACCEPTED WITH MINORS.**

**Reviewer statement.** I did not write the record under review. This was a
read-only review of the candidate plus my own review branch/worktree. I submitted
no job, started no tmux/session, did not edit the task branch, did not push `main`,
and did not modify the deliverable files. I did not read or reproduce any sealed
label, test-label, evaluation value, raw run log, sealed STOP text or per-split
label-kind count.

**Target.** Branch `compute-20261204-03-t1-release` at
`16effa69e5e6b82840014d48b36849050003215b` (r3), child of
`6a53b2a74d1faefa1c106fc4e30d06d64d094c23` (r2), child of
`d18b97afcb249385bf6a5d50835e71d3092ea808` (r1), all cut from published
`3b6abfb099037a56952fb8143c69f59abed7457a`. `git ls-remote origin` returns
`refs/heads/compute-20261204-03-t1-release` = `16effa69e5e6b82840014d48b36849050003215b`
and `refs/heads/main` = `3b6abfb099037a56952fb8143c69f59abed7457a`.

## 1. Ref, parentage, scope — PASS

- `git rev-list --parents -n1 16effa69e` is `16effa69e 6a53b2a74`;
  `git merge-base 3b6abfb0 16effa69e` is `3b6abfb0`; the candidate is three
  commits above published main.
- `git diff --name-status 3b6abfb0..16effa69e` lists exactly ten added files, all
  under `docs/r1/reports/t1_traindev_release_20261204/`. No path outside that
  report directory is touched; `sweep2/`, `r1/`, the specs, the authorizations and
  `docs/r1/PLAN.md` are unchanged. No product code is in the diff.
- `git diff --check 3b6abfb0..16effa69e` exits 0.
- The r3 delta `git diff --name-status 6a53b2a74..16effa69e` is exactly four
  files, all in the same directory: modified `MANIFEST.sha256` and
  `STOP_RECORD.md`; added `node_spec_canonical.tsv` and
  `node_spec_canonical_check.py`. The r3 commit does not alter the package, the
  signed spec or the private attempt.

## 2. `MANIFEST.sha256` — PASS (9/9)

In a clean worktree at exactly `16effa69e` (`git status --porcelain` empty),
from the report directory:

```text
$ sha256sum -c MANIFEST.sha256
assembly.log: OK
execution.log: OK
node_spec_canonical.tsv: OK
node_spec_canonical_check.py: OK
node_spec_check.py: OK
node_spec_check.tsv: OK
run.sh: OK
status.txt: OK
STOP_RECORD.md: OK
```

The manifest covers every deliverable file except itself; all nine entries verify.
The two `.log` captures are tracked (`git ls-files`) despite `.gitignore:3:*.log`;
`git check-ignore -v --no-index` confirms the ignore rule would otherwise catch
them. The record's explanation of the force-add is correct.

## 3. Central claim: signed digest is canonical, not raw — PASS (9/9)

I independently parsed the published specs at the candidate tip and read each
pinned blob by exact commit and path. For the seven main nodes and the excluded
AR node I used the local harness clone
`/Users/wongdowling/Documents/autoresearch_harness` with
`git -C ... show <commit>:<path>`; for Titanic I used
`ssh tasl2 'git -C /home/dowling/r1_tracks/t1_tasl_x/harness_titanic_g5 show d2ce4701...:<path>'`.
I computed both the raw blob SHA-256 and

```python
sha256(json.dumps(yaml.safe_load(blob), sort_keys=True, separators=(",", ":"),
                  ensure_ascii=False, default=str).encode("utf-8"))
```

with PyYAML 6.0.4 locally, and re-computed the Titanic row on TASL-2 with its
PyYAML 6.0.3. The result is **9/9 raw differs and 9/9 canonical matches the
recorded value**:

| Node | Commit | Raw SHA-256 | Canonical SHA-256 | Recorded | Raw / Canonical |
|---|---|---|---|---|---|
| `mlab_cifar10` | `cbf7a0030d73fbc73e2735a6b0e33f25ddf04a98` | `0f9d5d2173b76fb0387456f22548f1c7c8909a6bedffbda460c611c987ff73a5` | `90c8364f3c35b276ad97c73ea66b9e31d9f8e128aa9be7db5a013b5eb7b4093f` | `90c8364f3c35b276ad97c73ea66b9e31d9f8e128aa9be7db5a013b5eb7b4093f` | DIFFERS / **MATCH** |
| `mlab_imdb` | `cbf7a003...` | `96a79725f08e2630da7a8c92041e94069e789d087ed33162c7e0b2e78148b38b` | `0123a8a771f5abc1028dd83fab7afdf67afb053f7bf064c693f081ec13601510` | `0123a8a771f5abc1028dd83fab7afdf67afb053f7bf064c693f081ec13601510` | DIFFERS / **MATCH** |
| `mlab_ogbn_arxiv` | `cbf7a003...` | `97feff8a52ff0a083239766a2a15eb2ffcdcbe5b8d3fb8450b47b1a8a2c19be3` | `e952df6a2f3f9abfdca944805e57a86604770d289101135fe45763b510752c0c` | `e952df6a2f3f9abfdca944805e57a86604770d289101135fe45763b510752c0c` | DIFFERS / **MATCH** |
| `mlgym_cifar10` | `cbf7a003...` | `a03585ff396d579e19e024c80824344fadd52dcfbc92b74292ef76926d6c8d99` | `f1360bcd01b0a68b8262360c68a6d5b4adad70cd46d127b539791b1ee3eadad1` | `f1360bcd01b0a68b8262360c68a6d5b4adad70cd46d127b539791b1ee3eadad1` | DIFFERS / **MATCH** |
| `mlgym_fmnist` | `cbf7a003...` | `a9844f013dfb204b363386e1af68c5f2e5b837e289c83a91ee6babb53d52378b` | `65f229affedca7abcc0a78792053cf5fa3c8a1237bf683298faa03e674a152e9` | `65f229affedca7abcc0a78792053cf5fa3c8a1237bf683298faa03e674a152e9` | DIFFERS / **MATCH** |
| `mlgym_breakout_minatar` | `cbf7a003...` | `b3cedcd6bbb0f306eb6a536037fafbd8e8a374e42f0d30b7b2e104a2ea539f1c` | `db57b202301e323d4471cf23ef6ad3b822d5f5e0d471f1896ffda3041af2a10a` | `db57b202301e323d4471cf23ef6ad3b822d5f5e0d471f1896ffda3041af2a10a` | DIFFERS / **MATCH** |
| `mlgym_houseprice` | `cbf7a003...` | `1b95447d3d1c0753a11749fc4b11639959e770f1aa10a142b2ff583d5a92a389` | `2f150cded7c846a28fd97113519333a33d9775588a7d6c7bd0d9dcc05e85c049` | `2f150cded7c846a28fd97113519333a33d9775588a7d6c7bd0d9dcc05e85c049` | DIFFERS / **MATCH** |
| `autoresearch_fixedtokens` (excluded) | `ccdb3774f60dbca21adc918777a0ddd2e6e634f8` | `5bdce00ac51718de8547ce2d065c0e5ae83f26406ff9404f01ac42b0e2b866e7` | `5c1bdf3d84c0721818adc239186ac30ffa2c2bb3b6b373e56b236e47cbd61192` | `5c1bdf3d84c0721818adc239186ac30ffa2c2bb3b6b373e56b236e47cbd61192` | DIFFERS / **MATCH** |
| `mlgym_titanic` | `d2ce4701faf03f00efaf9c475879acf213411d3b` | `08876175e02d498b10680d3c35b5969b731404c513ec3fffc858374fa484ddac` | `059fd0d50059b4627382979fc9064a9f223f79e06b616eba195eefbb3f3380c1` | `059fd0d50059b4627382979fc9064a9f223f79e06b616eba195eefbb3f3380c1` | DIFFERS / **MATCH** |

The canonical rule is not inferred from the record's script alone. At both pinned
commits (`cbf7a003...` and `d2ce4701...`) the tracked
`src/autoresearch/trackg/node_template.py` has the same SHA-256
`8ac50a9f939ff23bbe1cae739632d0441625cf47fbb2d76483b66aaf27c0d378`;
`TrackGNodeSpec.from_mapping` assigns
`raw_sha256=_canonical_sha256(payload)` at line 403, and
`_canonical_sha256` at line 486 is the exact JSON rule above. The G.1b AR
authorization also states the distinction explicitly: `node_spec_sha256` is
"the canonical raw_sha256" while "the spec file's own sha256 is
`5bdce00a...`" (`docs/r1/authorizations/g1b_ar_t1_tasl_20261122.md`).

I also ran the record's own two reproducers on TASL-2, over SSH stdin (no host
file written), with
`/home/dowling/r1_tracks/t1_tasl/envs/torch312/bin/python` (PyYAML 6.0.3):

```text
$ ssh tasl2 '/home/.../torch312/bin/python -' < node_spec_canonical_check.py | diff - node_spec_canonical.tsv
# no difference: byte-identical TSV
$ ssh tasl2 '/home/.../torch312/bin/python -' < node_spec_check.py | diff - node_spec_check.tsv
# no difference: byte-identical TSV
```

The earlier Local review's table
`T1_TRAINDEV_RELEASE_STOP_NODE_HASHES_20261204.tsv` really does hash to
`a86ceae1e5d502c5439209a7d3ec87d18f2ec0bd09b4effdacd85392f3c16228`
and contains the same nine canonical matches, so the record's citation is
accurate.

## 4. Code order and meaning at `3b6abfb0` — PASS

- `sweep2/t1_tasl/g5_assemble.py` `node_metric()` (lines 162–172) runs
  `git -C <harness_dir> show <g5_commit>:<spec_path>`, takes `res.stdout` as the
  raw blob, and compares `_sha(raw)` (plain `hashlib.sha256`) with
  `n["node_spec_sha256"]`. It does not parse the YAML. The STOP is a raw-blob vs
  canonical-digest comparison.
- `derive()` (lines 601–618) calls, in order:
  `sealed_run_checks()`, then for each sorted node:
  `inputs = sealed_node(...)`, `metric = node_metric(...)`,
  `data = read_node(...)`. The current run stops in `node_metric()` for
  `mlab_cifar10`, the first sorted roster node, before `read_node()`.
- `g5_seal.verify_sealed()` (lines 260–275) calls `_files(d)`; `_files`
  (lines 238–247) hashes every non-receipt regular file under the sealed
  directory, including `out.tar`. `_one_attempt()` (lines 313–327) calls
  `verify_sealed(p)` on each campaign/audit attempt, and `sealed_node()` also
  verifies `root/_node`. Thus archive bytes were read and hashed before the
  refusal, even though no outcome was decoded.

This supports the record's corrected access description. The one imprecision is
minor 1 below.

## 5. Private tree, access log and sanitization — PASS (with a scope minor)

Read-only checks on `tasl2`:

- The preserved driver tree
  `/home/dowling/r1_tracks/t1_tasl/release_driver_t1-traindev-release-20261204-3b6abfb0`
  is mode `700`. `work/` contains exactly one file, `assembly.log` (93 bytes); a
  `find` for `table/`, `evidence/`, `release/`, `label_block.traindev.jsonl` and
  `RECEIPT.json` returns nothing. `status.txt` is `DRIVER_EXIT=2`.
- `driver.log` SHA-256 is
  `863ca651396c9dd67f68e66b104fc55808235cf192f18ecd5d825db1dc0b2eed`,
  byte-identical to `execution.log`; `work/assembly.log` is
  `c0ce8b78c315ec6e65429dab88a7ad7713002aaeb2fbd1dc72130e99c371371a`,
  byte-identical to `assembly.log`; `status.txt` is
  `0cb90c6643bc98d55917612cb5c21064d37475473159ac47ffc2a1ecca8bf72e`.
  The file mtimes (driver log 22:32:29Z, status 22:32:30Z) are consistent with
  the recorded start/exit window.
- `runs/c3_t1_labels_20261128/_access_log.jsonl` is unchanged: 14,927 bytes,
  mtime `2026-12-01 18:29:58 -0800`, SHA-256
  `e963a896e01e8c1cd35afdbe1f234443493f7ea98226d1149bba595b3be18d90`, zero
  lines matching `2026-12-04T22`, 46 lines total. No sealed-reader open was
  appended.
- The release-checkout on `tasl2` is at `3b6abfb0`, equal to its `origin/main`,
  with zero tracked changes; its spec, Titanic addendum and environment freeze
  hashes match the record.

These checks, together with the `derive()` order, support "no release output and
no sealed outcome decoded". They do not support a claim that no sealed bytes were
read: the record correctly says the campaign `out.tar` bytes were hashed, and I
found no contrary evidence.

## 6. Withdrawal of the earlier "provenance mismatch" — PASS

The r1 and r2 records said the mismatch was a "provenance mismatch" and
recommended reconciling or replacing the signed `node_spec_sha256` values
(`d18b97afc` and `6a53b2a74`, around lines 102/138). The r3 record explicitly
withdraws that attribution and the pin-replacement proposal, states that the
signed values did not change and the pinned commit is not wrong, and asks the
coordinator to route a separately reviewed assembly/preflight correction. The
r3 diff does not touch the specs, authorizations, `PLAN.md`, the package or the
harness. This matches the reproduced evidence and does not overclaim.

On the specific wording test: the record does **not** say "no sealed payload bytes
were ever read". It says the campaign `out.tar` archive bytes were read and hashed
by seal verification, and that no outcome was decoded, returned, printed or
published. That is the correct distinction.

## 7. Preflight and roster values — PASS

Independently recomputed at `16effa69e` with the committed `r1.c3` code:

- `R1-G5-T1-TRAINDEV-SEALED-READER` occurs exactly once; cell SHA-256
  `bf62e64ddb6e0b41666df52908a11522f05f1fe32b46e57841e7fdb8a224037e`.
- `R1-T1-LABELS-UNSEAL` cell SHA-256
  `554cb59a595d0d1d93d6e145ed19d974c683d9d32f9de55007cf5304671b9e18`.
- `release.release_row("T1", "traindev", writing=True)` returns `row_id`
  `R1-T1-LABELS-UNSEAL`, `decision_sha256` `554cb59a...`,
  `g5_tail_amendment_sha256` `edcd696a...`, `prereg_sha256` `aa1a961b...`,
  `split_sha256` `4dd46796...`, `gate_sha256` `a3f7d002...`,
  `builder_sha256` `0feed789...`, `release_commit` `8af98215...`, and the
  eight-node roster (seven main nodes minus `autoresearch_fixedtokens`, plus
  `mlgym_titanic`). `release.test_released("T1")` is `False`.
- C15 candidate manifest SHA-256 `8f36c16d...`; all seven listed package files
  verify `OK`. The preflight `git diff --exit-code a70c8872... HEAD` over
  `sweep2/t1_tasl`, `sweep2/g1b`, `sweep2/g4` and `sweep2/s2_c2_lib.py` with the
  five published spec exclusions exits 0.
- `g5_tasl_spec.json` `7dcc5815...`, Titanic addendum `2b68a4f4...`, main note
  `4000c1db...`, all four addendum notes, split v2 `4dd46796...`, tails
  amendment `edcd696a...`, and environment freeze `d2e70fe4...` all match the
  record and the execution log.

## 8. Minors (non-blocking)

1. **Seal-verification scope sentence.** The record says
   "`sealed_node()` calls `verify_sealed()` on the run root and the addendum
   node." The code is more specific: `derive()` first calls
   `sealed_run_checks()`, which verifies `_run`; `sealed_node()` verifies
   `root/_node`; and `_one_attempt()` verifies each campaign/audit attempt
   directory. Because `derive()` stops at the first sorted node
   (`mlab_cifar10`), only that node's attempt `out.tar` archives were hashed
   before the STOP. The record should name these directories and state this
   scope explicitly, so the coordinator's disposition of seal-verification
   hashing is not over-scoped. This does not change the conclusion that archive
   bytes were hashed or that no outcome was decoded.
2. **Summary wording "refused for every roster node".** The assembly actually
   stopped at the first roster node (`mlab_cifar10`); it did not run the other
   seven. The read-only full check reproduces the same raw-vs-canonical mismatch
   for all eight, so the check would refuse each. The body and the evidence make
   this clear, but the opening summary should say "stopped at the first node;
   the full check shows the same mismatch for all eight" to avoid implying eight
   runtime refusals.
3. **Wording note, not a finding.** The phrase "no ... STOP text ... was read"
   is broader than the code in general, because `_one_attempt()` loads each
   `job_record.json` and inspects `stop`/`stop_class`. In this run the verified
   node's attempt directories contain only complete `attempt-1` records, so no
   stopped sibling/STOP text was present; the intended claim is "not decoded,
   printed or published". Prefer that wording. The record's explicit
   archive-hashing carve-out is correct.

**Limits.** The absence of a scheduler job, a new tmux attempt or a retry is an
operator attestation. I verified the repository side (no package change), the
private-tree side (no release output, mode 700, preserved) and the access log,
and found no contrary evidence; I did not audit cluster/scheduler history. The
canonical reproduction is a metadata-only check; it does not open labels or
outcomes.

## 9. Judgement

The r3 record's central claim is correct and independently reproduced: the signed
`node_spec_sha256` values are the harness canonical YAML digests, the raw Git
blob digests differ for all nine checked nodes, and the STOP is a representation
mismatch inside `node_metric()` rather than a provenance defect. The STOP itself,
the absence of release output, the unchanged access log, and the withdrawal of
the earlier pin-replacement proposal all hold. The record is accepted with the
two precision minors and the wording note above; none changes the STOP
disposition or asks the coordinator to change a signed pin. A separately reviewed
assembly/preflight correction remains the right next step.

## Reproduction commands

Run in a fresh worktree at exactly
`16effa69e5e6b82840014d48b36849050003215b` unless noted:

```text
git fetch origin compute-20261204-03-t1-release compute-20261204-03-t1-release-review-r2 \
  local-20261204-39-t1-release-stop-review main
git worktree add .worktrees/t1-release-stop-review-r3-20261204 \
  -b compute-20261204-03-t1-release-review-r3 16effa69e5e6b82840014d48b36849050003215b
git status --porcelain
git rev-list --parents -n1 16effa69e
git merge-base 3b6abfb0 16effa69e
git diff --name-status 3b6abfb0..16effa69e
git diff --name-status 6a53b2a74..16effa69e
git diff --check 3b6abfb0..16effa69e
git ls-remote origin refs/heads/main refs/heads/compute-20261204-03-t1-release
cd docs/r1/reports/t1_traindev_release_20261204 && sha256sum -c MANIFEST.sha256
```

Independent canonical/raw reproduction (local PyYAML 6.0.4; the seven main nodes
and AR via the local harness clone, Titanic via SSH):

```text
git -C /Users/wongdowling/Documents/autoresearch_harness show <commit>:<path>
ssh tasl2 'git -C /home/dowling/r1_tracks/t1_tasl_x/harness_titanic_g5 show <commit>:<path>'
python: sha256(json.dumps(yaml.safe_load(blob), sort_keys=True,
                separators=(",", ":"), ensure_ascii=False, default=str))
```

TASL-2 read-only checks:

```text
ssh tasl2 'git -C <checkout> rev-parse HEAD; git -C <checkout> status --porcelain --untracked-files=no'
ssh tasl2 'git -C /home/dowling/r1_tracks/t1_tasl/harness_g5 rev-parse HEAD'
ssh tasl2 'git -C /home/dowling/r1_tracks/t1_tasl/harness_g5_ar rev-parse HEAD'
ssh tasl2 'git -C /home/dowling/r1_tracks/t1_tasl_x/harness_titanic_g5 rev-parse HEAD'
ssh tasl2 'find <driver>/work -maxdepth 5 -printf "%P\t%y\t%s\n"'
ssh tasl2 'stat -c "size=%s mtime=%y" <access-log>; sha256sum <access-log>'
ssh tasl2 'grep -c "2026-12-04T22" <access-log>'
ssh tasl2 'sha256sum <driver>/driver.log <driver>/work/assembly.log <driver>/status.txt'
```

The record's own reproducers were also run over SSH stdin against the TASL-2
checkout and diffed byte-for-byte against the two committed TSVs; both diffs were
empty. The Local review's `T1_TRAINDEV_RELEASE_STOP_NODE_HASHES_20261204.tsv` was
hashed from the review branch and matched the record's cited
`a86ceae1e5d502c5439209a7d3ec87d18f2ec0bd09b4effdacd85392f3c16228`.

## Delta recheck of r4

**Delta recheck verdict: ACCEPTED.** Reviewed r4 tip
`f159e739d02822f1802a5ed2c05b5978dc35f44c` (child of r3 `16effa69e`) in a
detached worktree at that exact commit.

- `git diff --name-status 16effa69e..f159e739d` is exactly
  `M MANIFEST.sha256` and `M STOP_RECORD.md`; no other path and no product code.
- In the r4 worktree, `sha256sum -c MANIFEST.sha256` passes 9/9. The only changed
  digest is `STOP_RECORD.md`
  (`2155c68890a615542076359a7b47365db066229bb6764e2de7501b2362fe95f4`); all
  canonical/raw evidence files are byte-unchanged, so the r3 9/9 reproduction
  stands.
- **Minor 1 (seal scope) resolved.** The "Sealed access" section now states that
  `sealed_run_checks()` verifies `_run`, `sealed_node()` verifies `root/_node`,
  and `_one_attempt()` verifies each campaign/audit attempt directory; because
  `derive()` stops at `mlab_cifar10`, only that node's verified attempt archives
  were hashed before the STOP, and no other roster node's archives were touched.
  It also records that `_one_attempt()` loads `job_record.json` and inspects
  `stop`/`stop_class`. This matches the code.
- **Minor 2 (first-node summary) resolved.** The summary now says the assembly
  stopped at the first roster node (`mlab_cifar10`) and the read-only full check
  reproduces the same mismatch for all eight release nodes plus the excluded AR
  control. This matches the evidence.
- **Minor 3 (read wording) resolved.** The sanitization bullet now says
  "decoded, printed or published" and separately acknowledges that seal
  verification hashed archive bytes and read the `job_record.json`
  `stop`/`stop_class` fields. It no longer makes the broad "was read" claim.
- No new inaccuracy or overclaim found. Residual note only: the record calls the
  r3 review's third item a "precision minor", while the r3 review called it a
  wording note. This is cosmetic and does not affect the STOP evidence.

This recheck was read-only; no deliverable file was modified.
