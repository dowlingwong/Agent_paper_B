# Independent tier-E review of the Paper C E-INT development launch guard

Task `local/20261129-11`, 29 November 2026. I did not write the launcher change,
the rebound spec or the authorization draft. I reviewed candidate
`16b2f247bd79fd5084a00e947e4b311ec2aa8507` against base
`30c09003f3c918d3253f5b81ddbfed089b50d68e`. The launcher pin is
`18cd410597822759d8e029eb9eec6be353d35549`. The spec was added at
`2d4e25c4514d933366eb71a84ed6ac3924a46b0f`.

## Launch authority

The parsed spec phase selects one fixed authorization path. Smoke selects
`docs/r1/authorizations/paperc_eint_census_20261127.md` and development selects
`docs/r1/authorizations/paperc_eint_census_dev_20261129.md`. The shared helper
requires the fetched main ref to match the authoritative remote and reads the
note from that commit. The launcher requires one spec digest, affirmative
approval, the original signed task key, a review digest and the exact checkout
commit. The checkout must be clean and its commit must be an ancestor of published
main. These checks precede GPU and data access.

I exercised the real pinned launcher against a local synthetic Git origin.
The guard refused an absent note, a worktree-only note, unsigned and pending
review notes, a repeated identical digest, both cross-phase placements, a
stale fetched main, a dirty checkout, an incorrect code pin and an unmerged
checkout with an otherwise matching note. The CLI rejected an unknown phase
before creating outputs. The exact historical smoke launcher accepted the exact signed smoke note and smoke spec
from the published base in that fixture.

The draft preflight on the first candidate failed during the initial fetch in
a fresh sparse checkout because Git tried to recurse into the unrelated
manuscript submodule. The final candidate restricts the fetch to the main ref
and disables submodule recursion, including for the adapted attempt block. I
ran the verbatim revised draft preflight in a fresh sparse checkout with no
tracking refs. It refused the unsigned draft, passed after simulated approval
and publication of the correct binding, and rejected an incorrect launcher
source digest even when the fixture note approved that modified spec.

## Rebound identity and historical record

I compared the rebound spec against the historical bound development spec
byte for byte after substituting only `paper_commit` and
`model.source_sha256`. I independently checked the content pins.

| Object | SHA-256 |
|---|---|
| Rebound development spec | `7f334422e1c2664caa602003116337c14059fd1b6d129ee03c2336b98f58f871` |
| Launcher source at the pinned code commit | `f244f690fa1908d00ef236fb19a4fe55418639a8fc75bb0538e774d45b2dd980` |
| Loader source | `621fe4c3d11acb30beae3c4827b3c1b96126bdb8dc03b73e9d100861fbaa82e1` |
| Published Ada staging receipt | `8979a730636a5b638e24fa576eac9917c382b94b06a1f06da48112fd0197f6dc` |
| Published Ada environment freeze | `796189c0e91e5779171d789a0ec731c41bb21dc28509a8f8201e3b8ecab1d25f` |

The staging receipt matches the spec's manifest, validation-target and three
initial-weight digests. The draft states the reviewed four-cell plan, 12 attempts,
128 updates per attempt, common validation targets and 18 GiB allocator cap.
It binds the exact code and spec, calls for reproducing the Ada staging receipt
before taking the lease and retains Paper B's priority. The draft remains
unsigned and awaits coordinator action after the freeze.

Git tree and blob identities verify preservation of both historical bound
specs, the signed smoke note, the smoke receipt tree and the staging receipt
tree. The published smoke note binds the smoke specification, the historical
launcher and the prior review digest. I checked the five published prerequisite
hashes cited by the draft. There is no change under `r1/`.

Four focused batching tests and `git diff --check` passed. This review used local
synthetic fixtures and published metadata only. I did not access a server, push
Git refs, submit a job, or read sealed data or outcome files.

## Full-suite comparison

I independently compared the two completed `r1/tests` logs and confirmed the
checkout and harness revisions. Base and tip ran serially with Python 3.12.8,
pytest 9.2.0, Torch 2.15.0 and harness
`9bb416805175149eb87b71f28d77530572aa4bce`, with LightGBM absent from the path.

| Revision | Passed | Failed | Errors | Skipped | Passed subtests |
|---|---:|---:|---:|---:|---:|
| Base `30c09003` | 5,118 | 136 | 3 | 164 | 71 |
| Tip `16b2f247` | 5,118 | 136 | 3 | 164 | 71 |

The pytest progress status sequences matched. I compared all 139 failure and error
entries by test ID and status. They matched exactly, with SHA-256
`d7eac34834465d1e1690cc9d538b2aa685e1eb4c473bc458cd30cffde183104f`
for the sorted, newline-terminated status and ID lines. The focused Paper C
suite reported 16 passing tests.

## Verdict

**ACCEPTED** for the launcher, rebound spec and unsigned authorization draft.
Adding this review and filling only its SHA-256 in the draft's `review` field
are within this verdict while the draft remains `approved: false`. Development
launch requires coordinator approval and publication at the fixed development
path after the freeze.
