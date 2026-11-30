# Independent Review — Paper C (b) Ada-Origin Forward Record (`compute/20261130-08`)

Code-Commit: ffc0ccd5e99e0d912812d88b83ee7e3c66627c75

Verdict: ACCEPTED WITH MINORS

I did not author this unit. I reviewed commit `ffc0ccd5…` as a fresh, independent
reviewer against base `origin/main` `ecece3030…`, using local desk review only.

## Summary

The central claim is supported: the exact BatchMode command from
`zli538@ucrtasl` to `dwong@deepthought.etp.kit.edu` returned
`Permission denied (publickey,password)` with `rc=255`, and no alternative
Ada-origin identity or configured jump route succeeds. Nothing in the record or
captures shows key/credential handling. The capture hashes verify, the output
estimate reproduces byte-for-byte, the population matches the draft spec, and
the `/ceph` recommendation follows from the measured `/work` pressure. The
findings below are accuracy/audit-trail minors; none changes the conclusion.

## Findings

### F1 — minor — The "representative audit row" does not match the reviewed runner schema

`estimate_output.py:27-48` builds the row by spreading `expected_worker` at top
level and adding `seed/success/failure/metric/changed_files/wall_seconds/worker_runtime`.
The reviewed runner instead writes `{"node", "config_hash", "expected_worker": {...}, ...}`
(`r1/c3/audit.py:1278-1283`, merged at `r1/c3/audit.py:339`). A real row is
**1,072 B** for `digits_mlp` (1,073 B for `tabular_mlp`), not the **946 B** used.
Recomputed with the real schema, expected output is **45,563,244 B = 43.45 MiB**
(+318,780 B, +0.70% over the published 45,244,464 B), and the 4× planning bound
is **182,252,976 B = 173.81 MiB**. The docstring's claim that the row is "as
written by `r1.c3.audit.run_config`" is therefore inaccurate, and the row
component is not a strict upper bound. The aggregate conclusion, the 4× margin
and the `/ceph` recommendation are unaffected.

### F2 — minor — Unexplained capture gap `03`, and two quoted observations are uncaptured

`captures/` contains `01, 02, 04, 05, 06, 07, 08`; there is no `03`, and
`RECORD.md:104-112` does not explain the gap. Two claims in `RECORD.md` are
quoted as observations but have no capture: the `ssh-add -l` result
("Could not open a connection to your authentication agent", `RECORD.md:43-44`)
and the short-name DNS failure ("Temporary failure in name resolution",
`RECORD.md:41`). Capture `02` only shows aliases with an empty `jump=` field.
Severity is minor because no load-bearing claim depends on the missing text and
all present captures hash-verify.

### F3 — minor — The card's "through the jump" branch was not exercised

The card allowed the direct route "or through the jump the ETP hosts already
allow" (`RECORD.md:15-17`). Capture `02:11-19` shows the Ada aliases
(`deepthought`, `deepthought2`, `portal1`, `bms1`–`bms3`, `tasl2`, `tasl7`) have
no configured `ProxyJump`, but no `ssh -J`/ProxyCommand attempt is recorded.
This does not undermine the verdict: the observed failure is authentication at
deepthought, which a TCP jump cannot cure, and the direct FQDN probe already
reached deepthought's auth stage (`04-exact-reverse.txt:2-4`), so reachability is
not the blocker. The "through the jump" sub-branch is nevertheless undemonstrated.

### F4 — note — `/ceph/dwong free` is filesystem free space, not a directory quota

`06-disk.txt` shows `/ceph` mounted from `…:/ceph_data` with 355,679,453,184 KiB
available; `RECORD.md:78` and `estimate_output.py:94` label that as
"`/ceph/dwong` free". That is the shared `/ceph` filesystem, not a per-user or
per-directory quota, and no quota check is recorded. The `/ceph` recommendation
still follows: the output is small relative to either filesystem, the seal path
is already on `/ceph`, and the move relieves a 98%-full `/work` mount.

### F5 — note — The spec hash is hardcoded, not verified by the script

`estimate_output.py:70` emits `spec_sha256` as a literal and never hashes
`SPEC`. The literal is correct today —
`shasum -a 256 docs/r1/proposals/PAPERC_MEASURE_B_RUN_SPEC_DRAFT_20261130.json`
returns `6693e6c42fd1a469fcb5a43a8636d1feb6ffb1352f0b3292ae7d49f08b68d982` — and
capture `07-population.txt:2` shows the same value. But a future spec edit would
not invalidate the estimate automatically.

### F6 — note — Captures are curated summaries, not raw command transcripts

Stop-state and process claims appear as pre-summarised lines (`05-stop-state.txt`:
`18095: no listener`, `paperc procs: none`, `card2: … 5 MiB`) rather than the raw
`ss`/`ps`/`nvidia-smi` output and exit codes. The mixed CRLF/LF line endings are
consistent with genuine pty-captured SSH stderr, and the exact reverse probe does
show the command and `rc=255`, but the stop-state capture is less independently
reproducible than a raw transcript would be. This is a documentation-strength
note, not a contradiction.

### F7 — note — Scope is clean: additions only, inside the new report directory

`git diff --name-status ecece3030…..HEAD` lists 11 added paths, all under
`docs/r1/reports/paperc_forward_origin_20261130/`; there are no modifications,
deletions or renames elsewhere. No pre-existing signed record, evidence file or
repository source file is touched. `estimate_output.py` is a new standalone
review-local analysis script (mode `100644`, imports only stdlib, reads only the
draft spec); it is not repository code and is not imported anywhere.

### F8 — note — No key/credential handling is evidenced

Nothing in `RECORD.md` or any capture reads, copies, prints, creates or edits a
key, `authorized_keys` or SSH config. A targeted scan for
`authorized_keys|id_rsa|id_ed25519|ssh-keygen|ssh-add|ssh-copy-id|.ssh/|private key|identity file|credential|ssh_config|config.d`
matched only the record's affirmative denials (`RECORD.md:9,43-44,93,115`).
`ssh-add -l` queries the agent, not key files, and reported no agent; it is not a
key read. The record's statement that `authorized_keys` and SSH config were left
untouched is consistent with the captures.

### F9 — note — "No server/forward left running" is consistent with the stop capture

`05-stop-state.txt` shows no listener on `127.0.0.1:18095` on Ada or deepthought,
no Paper C process on Ada, Ada card 2 (`GPU-f439cca8…`) at 5 MiB, and the only
tmux session being the unrelated Paper B `d3a-prod-ada-20261129-a02`. Since the
SSH leg never authenticated, the conditional `ssh -R` was never started
(`RECORD.md:48-50`), so "no server/forward left running" is consistent. The one
weakness is that deepthought has no process/SSH-client check, only a port check;
this does not create a contradiction because no forward could have been created.

## Recomputed values

- `shasum -a 256 -c SHA256SUMS` in `captures/`: all 7 entries **OK**, `rc=0`.
- SHA-256 of `captures/SHA256SUMS`:
  `39a7326d0e5095c3df73001bed6b5d7669b5cad4af0f704db56cd511c7f2b56e`.
- Draft-spec SHA-256 (recomputed): `6693e6c42fd1a469fcb5a43a8636d1feb6ffb1352f0b3292ae7d49f08b68d982`
  (matches `estimate_output.py`, `OUTPUT_ESTIMATE.json`, and capture `07`).
- Population: 12 roots; 20 charged runs/root = **240 charged runs**;
  21 audit configs × 10 seeds = 210 rows/root = **2,520 seed rows**;
  80 proposer calls/root = **960 calls** total. All match the spec.
- `python3 estimate_output.py` reproduces `OUTPUT_ESTIMATE.json` exactly
  (`diff` empty, `rc=0`):
  - expected **45,244,464 B = 43.15 MiB**;
  - planning bound (4×) **180,977,856 B = 172.59 MiB**;
  - `/work` free **4,698,112 KiB = 4,810,866,688 B = 4.48 GiB** (98% used);
  - expected share **0.9405%**, bound share **3.7619%**;
  - `/ceph` free **355,679,453,184 KiB = 331.25 TiB** (76% used);
  - `/work` inodes free **9,394,709** (10% used).
- With the real journal-row schema (F1): expected **45,563,244 B = 43.45 MiB**,
  bound **182,252,976 B = 173.81 MiB**, shares **0.9471%** and **3.7884%**.
  The `/ceph` recommendation is unchanged.

## What was checked

1. Diff/commit scope against `origin/main` `ecece3030…`; all 11 added paths and
   their modes.
2. Exact reverse command and exit status in `04-exact-reverse.txt`, corroborated
   by `01`, `02` and `08`.
3. Full text of every capture and the record, plus a targeted key/credential and
   SSH-config scan.
4. `shasum -a 256 -c SHA256SUMS` and the SHA-256 of `SHA256SUMS` itself.
5. `python3 estimate_output.py` output diffed against `OUTPUT_ESTIMATE.json`.
6. Spec SHA-256 and every population field the estimate consumes; independent
   re-derivation of the arithmetic and shares.
7. Comparison of the estimate's journal-row schema with `r1/c3/audit.py`
   (`run_config`, `journal_identity`) and a byte recount.
8. Stop-state capture versus the "nothing left running" claim; cross-checked the
   port and card with the prior `paperc_joint_receipts_20261130` record.

No remote command was run; no file other than this `REVIEW.md` was created or
modified; nothing was committed or pushed.

## Re-check

Code-Commit re-checked: `fcfbe63fb7e0b6728b3040ee76c688d61480c828`
(parent `ffc0ccd5e99e0d912812d88b83ee7e3c66627c75`).

**Final verdict (supersedes the header verdict above): NOT ACCEPTED.**

The substantive conclusion of the unit is still supported and the scientific
claims are untouched, but the re-check was asked to confirm that the capture
manifest verifies, and it does not. This requires one mechanical fix and one
correction before acceptance.

### R1 — blocking — `captures/SHA256SUMS` fails its own verification

The reworked manifest now contains a ninth entry that asserts a hash for the
manifest itself:

```text
b7ce1441dd0e85d7f78bbb72e598a1457738f51435f9bac3c968850c823dcd9c  SHA256SUMS
```

`shasum -a 256 -c captures/SHA256SUMS` returns:

```text
01-ada-to-deepthought.txt: OK
02-ada-etp-targets.txt: OK
03-no-key-inventory.txt: OK
04-exact-reverse.txt: OK
05-stop-state.txt: OK
06-disk.txt: OK
07-population.txt: OK
08-reverse-identities.txt: OK
SHA256SUMS: FAILED
shasum: WARNING: 1 computed checksum did NOT match
rc=1
```

The listed `b7ce1441…` is the hash of the first eight lines only (verified by
hashing `head -8 SHA256SUMS`), i.e. it is stale by construction: a file cannot
contain its own final hash. The **actual** SHA-256 of the committed
`captures/SHA256SUMS` is
`1098a19e692b82fc31f40f13a5a6c080151a2860ccc14b6c5643b80cc95f80fe`.
All eight capture entries verify. Required fix: remove the self-referential
ninth line (bind the captures only, as in the original manifest) and, if a
manifest digest is wanted, publish it outside the file it hashes.

### R2 — minor — F1 is only half applied; the row is still not the journal row

`estimate_output.py:28-49` now nests `expected_worker`, but still omits the
runner's `node` and `config_hash` fields. The reviewed runner writes
`{"node", "config_hash", "expected_worker": {...}, ...}`
(`r1/c3/audit.py:1276-1283`, merged at `r1/c3/audit.py:339`). The estimated row
is **967 B**; a real row is **1,072 B** for `digits_mlp` and **1,073 B** for
`tabular_mlp`. `RECORD.md:68-70` and the script docstring claim the row is
"exactly as the guarded-first `measure()` writes it", which is not true.
Published values are **45,297,384 B = 43.20 MiB** and bound
**181,189,536 B = 172.80 MiB** (shares 0.9416% / 3.7663%). With `node` and
`config_hash` included, the correct figures are approximately
**45,561,984–45,563,244 B = 43.45 MiB** and bound
**182,247,936–182,252,976 B = 173.81 MiB** (shares ≈0.9471% / ≈3.7884%).
The 0.6% difference does not change the `/ceph` recommendation, but F1 is not
resolved and the "exactly" wording should be corrected.

### Confirmed resolved / still clean

- **F5 resolved.** `spec_sha256` is now computed with
  `hashlib.sha256(SPEC.read_bytes()).hexdigest()` (`estimate_output.py:71`);
  it equals `6693e6c42fd1a469fcb5a43a8636d1feb6ffb1352f0b3292ae7d49f08b68d982`,
  matching the actual spec file.
- **F2 resolved, with a wording note.** `captures/03-no-key-inventory.txt` now
  exists, is listed, and hashes OK (`a19231a2…`). Its sentence "a transient
  filename listing was used only to confirm the absence of an agent" is
  imprecise: a filename listing cannot demonstrate agent absence, and the
  action itself is deliberately uncaptured; `ssh-add -l` is the relevant check.
  No key content is shown, so this is not a key-handling contradiction.
- **F3/F4 resolved as documentation.** `RECORD.md:45-47` now states why no
  `ssh -J` branch was run (direct FQDN reached deepthought auth; a TCP jump
  cannot supply a credential), and the table now labels the `/ceph` figure as
  filesystem-level free space with no directory quota exposed. Both are
  accurate and sufficient.
- **Estimate reproduction.** `python3 estimate_output.py` reproduces the
  committed `OUTPUT_ESTIMATE.json` exactly (`diff` empty, `rc=0`), giving the
  published expected **45,297,384 B / 43.20 MiB**, bound
  **181,189,536 B / 172.80 MiB**, with row size 967 B.
- **Scope.** `git diff --name-status ecece3030…..fcfbe63…` lists 13 additions,
  all under `docs/r1/reports/paperc_forward_origin_20261130/`; no file outside
  the report directory is modified, deleted or renamed.

### Re-check bottom line

The forward-origin conclusion, the no-key-handling position and the `/ceph`
recommendation remain accepted in substance. Acceptance at `fcfbe63` is held
only because the manifest cannot verify itself and F1's "exact" row model is
still missing two runner fields. After removing the self-hash line and adding
`node`/`config_hash`, re-run `shasum -a 256 -c` and `estimate_output.py`; the
expected manifest digest will have to be recomputed and published separately.

## Final re-check

Commit checked: `a7e50a84d3fe1c7f0da7365be2c569c8b5fb8b8f`
(parent `fcfbe63fb7e0b6728b3040ee76c688d61480c828`).

Final-Verdict: ACCEPTED

This is the final verdict for the unit. It supersedes both the header
`ACCEPTED WITH MINORS` and the intermediate `NOT ACCEPTED` in the `## Re-check`
section above, which remain as the record of the `ffc0ccd5` and `fcfbe63`
states respectively.

### R1 resolved — the manifest verifies

Run from `captures/`, `shasum -a 256 -c SHA256SUMS` returns **8/8 `OK`, `rc=0`**:

```text
01-ada-to-deepthought.txt: OK
02-ada-etp-targets.txt: OK
03-no-key-inventory.txt: OK
04-exact-reverse.txt: OK
05-stop-state.txt: OK
06-disk.txt: OK
07-population.txt: OK
08-reverse-identities.txt: OK
```

Note on invocation: the manifest lists bare filenames, so it must be checked
from its own directory. Invoking the literal `shasum -a 256 -c captures/SHA256SUMS`
from the report directory (or repo root) resolves the entries against the wrong
cwd and reports them unreadable. This is normal checksum-file behavior, not a
content defect; `(cd captures && shasum -a 256 -c SHA256SUMS)` is the portable form.

`SHA256SUMS` now contains exactly the eight capture lines; the self-referential
entry is gone, and `RECORD.md:118-121` correctly explains that a file cannot hold
its own final digest. The SHA-256 of the committed `captures/SHA256SUMS` is
`b7ce1441dd0e85d7f78bbb72e598a1457738f51435f9bac3c968850c823dcd9c`,
matching the value published by the lead and in this review rather than inside
the manifest.

### R2 resolved — the row bound and wording are now correct

`estimate_output.py` models a 1,029 B row and takes
`max(model, AUDIT_ROW_BYTES_MEASURED)` with the measured **1,073 B** upper bound
(`estimate_output.py:25,68-69`). `python3 estimate_output.py` reproduces the
committed `OUTPUT_ESTIMATE.json` exactly (`diff` empty, `rc=0`), giving:

- `audit_journal_row_bytes`: **1,073**
- expected **45,564,504 B = 43.45 MiB**
- 4× planning bound **182,258,016 B = 173.81 MiB**
- expected share **0.9471 %**, bound share **3.7885 %**
- `spec_sha256` **`6693e6c42fd1a469fcb5a43a8636d1feb6ffb1352f0b3292ae7d49f08b68d982`**
  (computed, matches the spec)

The arithmetic re-derives correctly: `(210 × 1,073) + 200×16,384 + 20×8,192 +
128×1,024 = 3,797,042 B/root × 12 = 45,564,504 B`. `RECORD.md:68-70` no longer
claims 967 B is exact; it states the 1,029 B model and the 1,073 B measured bound.
This is conservative for both the `digits_mlp` (1,072 B) and `tabular_mlp`
(1,073 B) row variants.

### Remaining findings

None blocking. The earlier non-blocking notes still stand and need no action:
F2's "transient filename listing" wording is imprecise (no key content is shown),
F4 records `/ceph` free space as filesystem-level, and F6 notes that the
stop-state capture is a curated summary rather than raw command output. The
substantive forward-origin conclusion, the no-key-handling position and the
`/ceph` recommendation are unchanged.

### Scope

`git diff --name-status ecece3030…..a7e50a84…` lists 13 additions, all under
`docs/r1/reports/paperc_forward_origin_20261130/`; no file outside the report
directory is modified, deleted or renamed, and no signed/evidence/repository
code file is touched.

No remote command was run; only this `REVIEW.md` was modified in the worktree;
nothing was committed or pushed.
