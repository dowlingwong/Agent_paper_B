# P.4 phase-1 signed spec — independent review (compute/20261129-08)

Independent tier-E review by `Independent reviewer <reviewer@r1.local>`, 29 Nov 2026. I did not
write the signed spec commit, the record, its captures or the signing key. I reviewed the
deliverable from a fresh worktree (`.worktrees/p4-sign-review`) created from
`origin/compute-p4-sign-20261129`; no signed object, record branch or `main` ref was modified.

**Verdict: ACCEPTED.**

The signed commit is exactly one file over its reviewed parent, that file is byte-identical to the
independently reviewed candidate, its SHA-256 and blob id match the record, and the project SSH
signature verifies against the repository `allowed_signers` for `r1-p4-phase1-20261128` with the
expected ED25519 fingerprint. The record document states those same facts and its two captures are
present and reproduce independently.

## Exact bindings

| Item | Value |
|---|---|
| Signed commit | `eda949ed2dae3049458da2820a4020971ea2c189` |
| Signed commit parent | `67292ac46a7d21a0bcd5a9434b344c5d27ea2531` |
| Signed branch tip (`origin/p4-phase1-signed-20261129`) | `eda949ed2dae3049458da2820a4020971ea2c189` |
| Reviewed candidate (`local-20261129-08-p4-repin`) | `ddd60759e45ad1e04d935e5a4479dcf7a53dd992` |
| Record commit / `origin/compute-p4-sign-20261129` tip | `e010f362cd7c03e08839f5576db084baf06d254f` |
| Signed commit tree | `a86d0fa7e16101cba7ff65c3561551df16512696` |
| Spec blob at `eda949ed` | `1dfed0740a549eece2741f6d1891664632c73bf3` |
| Spec SHA-256 at `eda949ed` | `459f799b3d1265f1c5867d58e5eb12999f9e728ed9f25d0a17ea2985fff8d8fa` |
| Commit signature | `Good "git" signature for r1-p4-phase1-20261128 with ED25519 key SHA256:4Pw8bY6TGiiEhO0dik670Cj8p0JRCSAgqmiACRKbiA8` |
| Signing identity / time | `P4 phase-1 signer <p4-phase1@r1.local>`, `2026-11-28T17:26:11-08:00` (`1795915571 -0800`) |

## What I checked

1. **Branch and history.** `git log --oneline -3` at the review base shows `e010f362` (record),
   `eda949ed` (signed spec) and the reviewed parent `67292ac4`; `git rev-parse HEAD` is
   `e010f362cd7c03e08839f5576db084baf06d254f`. `origin/p4-phase1-signed-20261129` is
   `eda949ed` and `git merge-base --is-ancestor eda949ed HEAD` exits 0.
2. **Exactly one file versus parent.** `git diff-tree --no-commit-id --name-status -r eda949ed`
   reports only `M r1/scripts/htcondor/trackp_p4/p4_spec_ada_phase1_20261127.json`. The parent is
   exactly `67292ac46a7d21a0bcd5a9434b344c5d27ea2531`.
3. **Candidate bytes preserved.** `git diff ddd60759e45ad1e04d935e5a4479dcf7a53dd992 eda949ed --`
   the spec path is empty (exit 0, no output). As a stronger check, `git diff --stat ddd60759
   eda949ed` is also empty: the whole signed tree is identical to the reviewed candidate tree. The
   signed commit is therefore the reviewed candidate's tree re-committed on the reviewed parent,
   with a signature, and no byte changed.
4. **Spec hash and blob.** `git show eda949ed:<spec> | shasum -a 256` and `shasum -a 256` on the
   worktree file both give
   `459f799b3d1265f1c5867d58e5eb12999f9e728ed9f25d0a17ea2985fff8d8fa`; the blob at `eda949ed`
   is `1dfed0740a549eece2741f6d1891664632c73bf3`, matching the record.
5. **Signature.** With `git -c gpg.ssh.allowedSignersFile=docs/r1/keys/allowed_signers verify-commit
   eda949ed`, Git prints the Good signature above and exits 0. `ssh-keygen -lf` on the
   `r1-p4-phase1-20261128` line of `docs/r1/keys/allowed_signers` gives
   `SHA256:4Pw8bY6TGiiEhO0dik670Cj8p0JRCSAgqmiACRKbiA8`, matching the fingerprint printed by Git
   and the fingerprint recorded in `docs/r1/keys/P4_SIGNING_KEY_20261128.md`. The commit object
   carries an `SSH SIGNATURE` for `ssh-ed25519`.
6. **Only the pin moved.** `git diff 67292ac4 eda949ed -- <spec>` is a single hunk changing
   `paper.commit` from `0b46595418bb21dc0e8e5b234b30f2a84ac5082c` to
   `67292ac46a7d21a0bcd5a9434b344c5d27ea2531`. This matches the record's claim that the commit
   only re-pins the reviewed paper pin to the reviewed guard fix and edits no other byte.
7. **Record commit scope.** `git diff-tree --no-commit-id --name-status -r e010f362` adds only the
   three record paths: `docs/r1/reports/p4_sign_20261129/P4_SIGNED_SPEC_20261129.md`,
   `captures/spec_sha256.txt` and `captures/verify_commit.txt`. The signed commit is not rewritten.
8. **Record document and captures.** The record's stated parent, single changed path, spec hash,
   blob id, commit identity, signature text and branch are all consistent with the values above.
   `captures/spec_sha256.txt` is byte-equal to the independently recomputed
   `<sha256>  <path>` line, and the `Good ...` line of `captures/verify_commit.txt` is byte-equal to
   the actual `verify-commit` output. The record commit adds the captures; nothing in the record
   claims anything the Git objects contradict.

## Minors (non-blocking)

- `captures/verify_commit.txt` records the command as `verify-commit HEAD` while its header names
  `eda949ed`. At the record tip `HEAD` is `e010f362`, so a reader who reruns the line verbatim from
  the record commit would verify the record commit, not the signed commit. The header names the
  target and the recorded output identifies the signed commit, so this is a documentation nit only.
- The "What was done" narrative (fresh clone on TASL-2, `git commit -S`, push) is not re-derivable
  from the repository; only the resulting commit, signature, tree and captures are. That is
  expected for a signature record and does not weaken the verified bindings.
- `docs/r1/keys/P4_SIGNING_KEY_20261128.md` still describes the earlier 28 Nov signature (spec
  sha256 `d9ab6269…`, parent `0b465954`, branch `p4-phase1-signed-20261128`). It is the historical
  key-generation record and does not conflict with this 29 Nov re-pin, but the two should not be
  conflated when the note is amended.

## Scope

I used Git objects, the committed record and the repository key files only. I did not access the
private key, TASL-2, sealed data, credentials or any compute host. Nothing was launched and no
deliverable was edited. Full command output is in
`docs/r1/reviews/captures/P4_SIGNED_SPEC_REVIEW_20261129.txt`.

Verdict: ACCEPTED
