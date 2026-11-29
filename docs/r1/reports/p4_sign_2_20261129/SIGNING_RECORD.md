# P.4 phase-1 spec: second-guard re-pin, project-signed

**Task:** `compute/20261129-16` (R1-P4-GUARD-FIX-2 (4); R1-P4-SIGNING-KEY).
**Base:** `origin/main` `e624ef3166f34eccc06d4c8c79e594b6243ab375`.
**Result:** the reviewed re-pinned spec bytes are committed as one file on the reviewed parent
`421559da246170f3dcc53a815f5151b58821d6fb` and carry the project SSH signature. The signature
verifies as `r1-p4-phase1-20261128` with ED25519 key
`SHA256:4Pw8bY6TGiiEhO0dik670Cj8p0JRCSAgqmiACRKbiA8`. The spec sha256 is
`b1213009ec66ea71c340facb91cee9b0b23e0d4a1c8f107a9ddde404270e576f`, identical to the
independently reviewed local candidate. No launch happened: `main` is still `e624ef31`, so the
coordinator has not yet published this signed commit and the amended note.

## What was signed

| Item | Value |
|---|---|
| Signed commit | `8e72197097dca66e2749ca7e597aa9c53f837945` |
| Parent | `421559da246170f3dcc53a815f5151b58821d6fb` (ancestor of `origin/main`; main tip `e624ef31` has advanced with docs-only changes) |
| Task branch | `p4-phase1-signed-2-20261129` |
| Changed files vs parent | exactly one: `r1/scripts/htcondor/trackp_p4/p4_spec_ada_phase1_20261127.json` |
| Spec sha256 | `b1213009ec66ea71c340facb91cee9b0b23e0d4a1c8f107a9ddde404270e576f` |
| Spec blob | `f6217ed2d8f3dd04836ae33879f5601b621bd9e7` |
| Reviewed candidate | `local-20261129-15-p4-repin` @ `75887b3fc2e0bac301a766b83f46f147ac8bae2e` |
| Candidate blob equality | identical (`git diff --name-only 75887b3f 8e721970` is empty for the spec path) |
| Signer | `~/.config/r1-signing/p4_ed25519_20261128` on TASL-2; signer name `r1-p4-phase1-20261128` |
| Signature check | `Good "git" signature for r1-p4-phase1-20261128 with ED25519 key SHA256:4Pw8bY6TGiiEhO0dik670Cj8p0JRCSAgqmiACRKbiA8` |

The only content change from the parent is the reviewed paper-pin substitution
`67292ac46a7d21a0bcd5a9434b344c5d27ea2531` → `421559da246170f3dcc53a815f5151b58821d6fb`.
The parent is the exact second authority-guard fix tested by the reviewed Ada label-free
preflight (`docs/r1/reports/p4_fix2_labelfree_20261129/captures/preflight_record.json`,
sha256 `d4d7e6fc57a9f751e4edc4ca3c25b0d4474a3d87335c2c274a68257ac593bf90`). Its published
preflight descendant differs from it only under `docs/`.

## Method

The commit was made from a fresh TASL-2 linked worktree at the published parent, using the
project key only through `git commit -S`. The private key bytes were never read, copied or
printed. The candidate blob came from the reviewed local branch, not from a hand edit:

```
git cat-file blob f6217ed2d8f3dd04836ae33879f5601b621bd9e7 > r1/scripts/htcondor/trackp_p4/p4_spec_ada_phase1_20261127.json
git add r1/scripts/htcondor/trackp_p4/p4_spec_ada_phase1_20261127.json
git commit -S
git push origin HEAD:refs/heads/p4-phase1-signed-2-20261129
```

The Mac then fetched the branch and re-verified the commit independently from the pushed bytes.

## Checks

| Check | Result |
|---|---|
| One-file commit on the reviewed parent | PASS (`captures/name_status.txt` proves file scope; `captures/parent.txt` proves the parent) |
| Bytes equal to the independently reviewed candidate | PASS (`captures/blob.txt`, `captures/bytes_vs_candidate.txt`) |
| Spec sha256 equals Local's candidate | PASS (`captures/spec_sha256.txt`) |
| Signature against `docs/r1/keys/allowed_signers` | PASS (`captures/verify_commit.txt`) |
| Parent published on `origin/main` | PASS (`captures/ancestry.txt`: ancestor, `rc=0`) |
| Change is only the reviewed pin line | PASS (`captures/spec_diff.txt`) |
| Code tests | Not applicable: no `r1/` code changed; this is a one-line spec re-pin |

An independent reviewer (`Compute reviewer (independent)`) reviewed record tip `f3d2e836` and the signed
commit and returned **ACCEPTED WITH MINORS**; its review is on
`compute-p4-sign-2-20261129-review` @ `fdc307d2320fcf9a6a26ea40a9efd6cf438cab67`
(`REVIEW.md`, sha256 `302afd7ab555811651e5d692b9614f04835470fd3643986b85117a36767fe05c`).
The five minors were record-capture and wording defects only: this record adds `captures/ancestry.txt`,
`captures/spec_diff.txt`, a literal `rc=0` in `captures/bytes_vs_candidate.txt`, the `parent.txt`
reference above, and the sharper ancestry wording. The reviewed signed commit `8e721970` is unchanged.

Captures are in `captures/`; `captures/SHA256SUMS` binds them.

## What happens next

1. Local re-checks the signed bytes, parent and signature, fills the two
   `<P4_SIGNED_SPEC_COMMIT>` references and the approval state in
   `docs/r1/authorizations/trackp_p4_20261128.md`, and re-checks the joint publication.
2. The coordinator publishes the signed commit and the amended note together.
3. Only then may P.4 phase 1 relaunch from the new pin, after the published-authority check and
   under the applicable phase-2 / A5 SFT authorization. This round launched nothing.

**Decided alone:** to build the commit from the exact reviewed blob (rather than re-applying a
text substitution) and to keep the record on a separate docs-only branch so the signed commit
stays a one-file commit. **Rows (g):** no request edited; no sealed, test or label value read;
no other user's process touched; no `main` push.
