# D.3b launch note — narrow recheck (Claude)

Reviewed-Branch: local-20261208-06-d3b-launch-note-m1-m2 @ 3669f41694a27991bb933420aff1e529b9dc6935
Prior review: review-20261208-d3b-launch-note-claude @ 712599c3 (CHANGES REQUIRED: M1, M2; m1–m3; n1–n4) of 37c91fcc
Paper-Commit: ee80538c2ce5d21ee5118b7f9a5a3c0a1a9d14d3
Verdict: ACCEPTED

## Scope and method

`3669f416` is a single commit on main `36a0f22d`. Against main, it adds only the five launch-package files.

Against `37c91fcc`, the only differences are:
- the note;
- the signature draft;
- `SHA256SUMS.launch-note`;
- the erratum files already on main (`docs/r1/reports` equals `origin/main`).

The roster `a56276f0…` and the deployment `22e20cc9…` are unchanged. I used committed bytes only.

## Findings disposition

| Prior finding | Status | Evidence at 3669f416 |
| --- | --- | --- |
| M1 smoke a/b STOPs | **RESOLVED** | A new "Smoke disclosures" bullet covers both stopped attempts. Attempt a (card 0) was refused at admission because of a foreign process, an infrastructure failure. Attempt b (card 1) failed on a NaN in the A3 reference's diagnostic row under strict JSON; the booster outputs were finite. The bullet adds that the fix is `ee80538c`, accepted by the second launch-commit review, and that attempt c passed at that commit. Both FAIL receipts are preserved. Together the two attempts held ≈0.031 device-h, with zero calls and zero forecasts. All of this agrees with `RECORD.md`. |
| M2 post-campaign authority | **RESOLVED** | The paragraph "After the campaigns" states that the launcher is D.3a-only. It says this signature also authorizes the deepthought terminal audit, G7 and the single frozen analysis on a separate audit checkout. The coordinator publishes `R1-D3B-TERMINAL-AUDIT` (audit commit and review digest) after independent tier-E acceptance. Design changes return to the author. The PLAN prose carries the same text. |
| m1 Kev and observed-only wording | **RESOLVED** | The table now has a separate "Kev sidecar service elapsed seconds (`compute_s`)" column. Cells are filled from sealed records. Missing measurements read `unmeasured` and inapplicable cells read `n/a` (both Kev columns for A0, A2 and A3). The production Kev GPU-time column reads `unmeasured` unless an independent GPU measurement is accepted. |
| m2 card wording | **RESOLVED** | The note and the PLAN prose both read "one card at a time, on any RTX 6000 Ada (card) that is empty at that chunk's admission". The note adds "Recheck occupancy at each admission". |
| m3 threshold basis | **RESOLVED** | The threshold counts every held lease, including per-chunk startup, sealed infrastructure-loss attempts and retries. Reaching it is reported to the author immediately. The run continues under the existing STOP rules. The note and the PLAN prose agree. |
| n1 m-label sources | **RESOLVED** | m2–m5 are attributed to the linked smoke driver review. m1–m3 are attributed to the linked smoke PASS and capacity review. |
| n2 `"approved": false` | **RESOLVED** | Signature-draft step 4 says the roster and deployment keep `"approved": false` in their hash-bound bytes. |
| n3 cgroup capture | **RESOLVED** | Compute captures `/proc/self/cgroup`, `MemoryMax` and `MemorySwapMax` at the first chunk. |
| n4 absolute erratum link | unchanged, acceptable | The pinned blob URL resolves. |

The new text introduces no change to scope, design, cap, node, instance or seed.

## Bytes and digests

- **Key block:** byte-identical to the block at `37c91fcc`. I extracted the single ```` ```text ```` block from both commits and diffed them.
- **`SHA256SUMS.launch-note`:** `shasum -c` reports OK for all four entries.
- **Unsigned note:** `60940b1f9eb9636074f9f2b54ebddc2811709377311a27650f2e0f6be583e6b5`.
- **Signed note:** I changed only `approved: false` → `approved: true` and `signed_by: <pending author signature>` → `signed_by: author`; the diff shows exactly those two lines. The resulting digest is `3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4`. This is the value the signature draft already writes into the PLAN row.

## The `signed_by` line format

`note_fields` requires `fields["signed_by"] == "author"` exactly. I tested candidate lines against `note_fields` at the paper pin:

| Line | Result |
| --- | --- |
| `signed_by: author` | accepted |
| `signed_by: author ` (trailing space) | refused |
| `signed_by: Author` | refused |
| `signed_by: author ("签 D.3b")` | refused |
| `signed_by:author` | refused (parse error) |

Do not put the author's quoted reply in the note. It belongs only in the PLAN §10 dated prose. Any other `signed_by` value also changes the digest away from `3410b8dd…`.

## Gate simulation

The setup is the same as in the first review: a local fake origin, no push to GitHub, a checkout detached at `ee80538c`, harness `9bb41680` and Python 3.11 with `-I`.

**Signed run.**
- I used main `36a0f22d` plus `3669f416` plus a commit that flips only the two lines and adds the simulated `R1-D3B-LAUNCH` row with `3410b8dd…` in a §10 "8 December 2026 (d)" section.
- `read_authority` passed for **14 of 14** roster chunks.
- The published note's digest is `3410b8dd…`.
- Three negative controls were refused: a launch outside the roster, run ID `…-b`, and the engineering deployment.

**Unsigned run.** I published the unsigned note with a row carrying `60940b1f…`. It was refused for **0 of 14** chunks with "D.3b needs the signed two-arm Ada note".

## PLAN row template (confirmed)

`plan_row` requires exactly one row in `## 10.` beginning `| R1-D3B-LAUNCH | `, containing the backticked path, digest and paper commit. This text passed the simulation:

```markdown
| R1-D3B-LAUNCH | Use the signed D.3b closed-loop authorization `docs/r1/authorizations/d3b_20261208.md` (sha256 `3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4`) with paper commit `ee80538c2ce5d21ee5118b7f9a5a3c0a1a9d14d3`. |
```

The heading suffix is (d) on current main. Use the dated prose from `LAUNCH_SIGNATURE_DRAFT_20261208.md` at `3669f416`, with only the author's verbatim reply substituted.

FINAL VERDICT: ACCEPTED (M1, M2, m1–m3, n1–n3 resolved; key block byte-identical; signed-note digest 3410b8dd with `signed_by: author` exactly; gate simulation PASS 14/14, unsigned refused) @ 3669f41694a27991bb933420aff1e529b9dc6935
