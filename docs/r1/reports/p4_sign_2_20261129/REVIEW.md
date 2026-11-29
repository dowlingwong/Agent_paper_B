# Independent review — P.4 phase-1 spec second-guard re-pin (`compute/20261129-16`)

**Verdict: ACCEPTED WITH MINORS**

Reviewed 29 November 2026 by **Compute reviewer (independent)**. I did not write
this unit. Every object-level claim below was recomputed from the git objects in
the shared repository; the text of the signing record was not trusted for any
hash, parent, file list or signature result.

## Artifacts examined

| Artifact | Ref | Commit |
|---|---|---|
| Signed spec | `origin/p4-phase1-signed-2-20261129` | `8e72197097dca66e2749ca7e597aa9c53f837945` |
| Signing record | `origin/compute-p4-sign-2-20261129` | `f3d2e8369056d89ef2cf53215e8f6d0170559c4f` |
| Reviewed candidate | `origin/local-20261129-15-p4-repin` | `75887b3fc2e0bac301a766b83f46f147ac8bae2e` |
| Publication base | `origin/main` | `e624ef3166f34eccc06d4c8c79e594b6243ab375` |

`git ls-remote origin` at review time returned exactly those four tips.

## Independently recomputed evidence

### 1. Commit, parent and ancestry

```
$ git cat-file -p 8e72197097dca66e2749ca7e597aa9c53f837945
tree 451f5c92161c0aac0a3be330493acf96cab4b354
parent 421559da246170f3dcc53a815f5151b58821d6fb
author P4 phase-1 signer <p4-phase1@r1.local> 1795963069 -0800
committer P4 phase-1 signer <p4-phase1@r1.local> 1795963069 -0800
gpgsig -----BEGIN SSH SIGNATURE-----
 ...
 -----END SSH SIGNATURE-----

P.4 phase-1 spec: re-pin to second authority guard fix (R1-P4-GUARD-FIX-2, R1-P4-SIGNING-KEY)
```

- Signed commit: `8e72197097dca66e2749ca7e597aa9c53f837945`
- Sole parent: `421559da246170f3dcc53a815f5151b58821d6fb`
- `git merge-base --is-ancestor 421559da246170f3dcc53a815f5151b58821d6fb origin/main` → exit `0`. The parent is an ancestor of `origin/main`, but **not** the tip: `origin/main` is `e624ef31`, which has advanced past it with a net diff that touches only `docs/` paths (`git diff --name-status 421559da origin/main` contains only `docs/` paths).
- `git merge-base --is-ancestor 8e721970... origin/main` → exit `1`: the signed commit is not yet published on `main`, as the record says.

### 2. Exactly one file changed

```
$ git diff-tree --no-commit-id --name-status -r 8e72197097dca66e2749ca7e597aa9c53f837945
M	r1/scripts/htcondor/trackp_p4/p4_spec_ada_phase1_20261127.json

$ git diff --stat 421559da246170f3dcc53a815f5151b58821d6fb 8e72197097dca66e2749ca7e597aa9c53f837945
 .../trackp_p4/p4_spec_ada_phase1_20261127.json | 2 +-
 1 file changed, 1 insertion(+), 1 deletion(-)
```

No other path, mode change, rename or deletion. `git diff --check` exits `0`;
`git fsck --no-dangling 8e721970...` exits `0`.

### 3. Blob, SHA-256 and candidate byte equality

| Object | Value |
|---|---|
| Signed spec blob | `f6217ed2d8f3dd04836ae33879f5601b621bd9e7` |
| Signed spec SHA-256 | `b1213009ec66ea71c340facb91cee9b0b23e0d4a1c8f107a9ddde404270e576f` |
| Candidate blob | `f6217ed2d8f3dd04836ae33879f5601b621bd9e7` |
| Candidate SHA-256 | `b1213009ec66ea71c340facb91cee9b0b23e0d4a1c8f107a9ddde404270e576f` |
| Signed tree | `451f5c92161c0aac0a3be330493acf96cab4b354` |
| Candidate tree | `451f5c92161c0aac0a3be330493acf96cab4b354` |

```
$ git cat-file blob 8e721970...:r1/scripts/htcondor/trackp_p4/p4_spec_ada_phase1_20261127.json | shasum -a 256
b1213009ec66ea71c340facb91cee9b0b23e0d4a1c8f107a9ddde404270e576f  -

$ git diff --name-status 75887b3fc2e0bac301a766b83f46f147ac8bae2e 8e72197097dca66e2749ca7e597aa9c53f837945
(no output)
```

The empty diff covers the whole tree, so the signed commit and the candidate
commit are byte-identical trees, not merely identical spec blobs.

### 4. Content delta is only the paper pin

```
$ git diff 421559da246170f3dcc53a815f5151b58821d6fb 8e72197097dca66e2749ca7e597aa9c53f837945 -- r1/scripts/htcondor/trackp_p4/p4_spec_ada_phase1_20261127.json
-  "commit": "67292ac46a7d21a0bcd5a9434b344c5d27ea2531"
+  "commit": "421559da246170f3dcc53a815f5151b58821d6fb"
```

I also parsed both JSON blobs, flattened every key path and compared them: the
key sets are identical and the only value difference is `paper.commit`
(`67292ac4...` → `421559da...`). No harness, image, route, seed or authorization
field changed.

### 5. SSH signature

`allowed_signers` was extracted from `origin/main` into a temporary file (the
review worktree based on the record branch also contains it at
`docs/r1/keys/allowed_signers`):

```
$ cat <temp>/allowed_signers
r1-p4-phase1-20261128 ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIN/LeEjujyR6PgtZLn79UWYTcUpZPc8A4Gln9hhLTHQq
```

Exact command and output:

```
$ git -c gpg.ssh.allowedSignersFile=<temp>/allowed_signers verify-commit 8e72197097dca66e2749ca7e597aa9c53f837945
Good "git" signature for r1-p4-phase1-20261128 with ED25519 key SHA256:4Pw8bY6TGiiEhO0dik670Cj8p0JRCSAgqmiACRKbiA8
```

Exit status `0` (the GOOD line is written to stderr, as usual for
`verify-commit`).

Signer identity: principal `r1-p4-phase1-20261128`; ED25519 public key
`AAAAC3NzaC1lZDI1NTE5AAAAIN/LeEjujyR6PgtZLn79UWYTcUpZPc8A4Gln9hhLTHQq`; fingerprint
`SHA256:4Pw8bY6TGiiEhO0dik670Cj8p0JRCSAgqmiACRKbiA8`. That key is identical to
`docs/r1/keys/p4_ed25519_20261128.pub`, and the same `allowed_signers` file is
present at the signed commit's parent `421559da`, so the key was already
authorized before the signed commit was made. I also ran the record's exact
command (relative path) in the review worktree: same output, exit `0`.

### 6. No `r1/` code changed; record branch is docs-only

The signed commit changes exactly one JSON spec file under
`r1/scripts/htcondor/trackp_p4/`; no Python, shell, config or other executable
artifact changed.

```
$ git diff-tree --no-commit-id --name-status -r f3d2e8369056d89ef2cf53215e8f6d0170559c4f
A	docs/r1/reports/p4_sign_2_20261129/SIGNING_RECORD.md
A	docs/r1/reports/p4_sign_2_20261129/captures/SHA256SUMS
A	docs/r1/reports/p4_sign_2_20261129/captures/blob.txt
A	docs/r1/reports/p4_sign_2_20261129/captures/bytes_vs_candidate.txt
A	docs/r1/reports/p4_sign_2_20261129/captures/commit.txt
A	docs/r1/reports/p4_sign_2_20261129/captures/name_status.txt
A	docs/r1/reports/p4_sign_2_20261129/captures/parent.txt
A	docs/r1/reports/p4_sign_2_20261129/captures/spec_sha256.txt
A	docs/r1/reports/p4_sign_2_20261129/captures/verify_commit.txt
```

All nine additions are mode `100644` and lie under
`docs/r1/reports/p4_sign_2_20261129/`; nothing under `r1/` and nothing else in
`docs/` is touched. The record commit's sole parent is `origin/main` at
`e624ef3166f34eccc06d4c8c79e594b6243ab375`; `git rev-list --count f3d2e836^..f3d2e836`
is `1`; `git diff --name-status origin/main...f3d2e836` is the same nine
additions.

`captures/SHA256SUMS` was checked against the extracted capture files:

```
blob.txt: OK
bytes_vs_candidate.txt: OK
commit.txt: OK
name_status.txt: OK
parent.txt: OK
spec_sha256.txt: OK
verify_commit.txt: OK
```

### 7. Supporting cross-checks of record statements

- The cited preflight record
  `docs/r1/reports/p4_fix2_labelfree_20261129/captures/preflight_record.json`
  exists on `origin/main` and hashes to
  `d4d7e6fc57a9f751e4edc4ca3c25b0d4474a3d87335c2c274a68257ac593bf90`,
  exactly as the record states.
- The preflight's `publisher_main` `3c77d2d2e9f33f4c1a9272af40e69fcc8cb313e1`
  is a descendant of `421559da`; `git diff --name-only 421559da 3c77d2d2`
  contains zero non-`docs/` paths. The claim that the preflight's published
  descendant differs only under `docs/` is correct at tree level.
- The candidate's acceptance is corroborated by
  `c88235ffb10cae28c7d6b74cc3eae57dc885e78a` on
  `origin/local-20261129-15-p4-note` (`P4_REPIN_2_NOTE_AMENDMENT_REVIEW_20261129.md`,
  ACCEPTED for signing handoff) and by handoff
  `81c69fd31c6af922e4e81fb4e2543946830db0c9` on `origin/coord/local`.

## Checks performed against the task list

| # | Check | Result |
|---|---|---|
| 1 | Signed commit exists; parent is `421559da`; parent is an ancestor of `origin/main` | PASS |
| 2 | Exactly one file changed (`git diff-tree --name-status`) | PASS |
| 3 | Blob `f6217ed2...`; SHA-256 `b1213009...`; bytes identical to candidate `75887b3f` | PASS |
| 4 | Only the paper pin `67292ac4...` → `421559da...` changed | PASS |
| 5 | SSH signature verifies with `origin/main` `allowed_signers`; signer recorded | PASS |
| 6 | No `r1/` code changed; record branch adds only the report directory | PASS |
| 7 | Discrepancies / missing captures / process defects | Minors below; no blocker |

## Minors

1. **No captured ancestry output.** The record's Checks table claims "Parent
   published on `origin/main` PASS", but `captures/parent.txt` only prints the
   parent hash; no capture records the `git merge-base --is-ancestor` result.
   I reproduced it independently (exit `0`), so this is a documentation gap,
   not a factual error.
2. **No captured content diff.** The record asserts that the only content change
   is the paper pin, and that is true, but the captures contain no `git diff` of
   the spec file (and no programmatic JSON-key comparison). A diff capture would
   make the one-line-only claim self-contained.
3. **`captures/bytes_vs_candidate.txt` is an assertion, not literal output.**
   It records the command `git diff --name-only 75887b3f 8e721970` and the note
   "(empty means identical bytes)" but no exit status. It also compares whole
   trees rather than scoping to the spec path. The claim is correct (the whole
   trees are identical), but the capture is weaker than the prose implies.
4. **Capture citation for the parent check.** The Checks row "One-file commit on
   the reviewed parent PASS (`captures/name_status.txt`)" cites a capture that
   proves only the one-file scope; the parent is in `captures/parent.txt`.
   Minor citation inaccuracy.
5. **Observation, not a defect:** the parent is described as "(on `origin/main`)".
   It is an ancestor, not the tip; `origin/main` has advanced past it with
   docs-only net changes (tip `e624ef31`). The record states both the base and
   the parent explicitly, so this is not misleading, but "ancestor of
   `origin/main`" would be sharper.

## Blockers

None. The signed commit and the record branch were not modified. No push to
`main`, no force-push, no private key read and no remote job touched.
