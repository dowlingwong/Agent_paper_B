# local/20261129-11 — E-INT development authorization guard

for: coordinator

- **Result.** The launcher selects one fixed published authorization path from the hashed spec's phase. The development binding uses `docs/r1/authorizations/paperc_eint_census_dev_20261129.md`. The signed smoke authorization and both smoke receipts retain their published bytes. This resolves the launcher-path STOP from `local/20261129-10`. [Prior STOP](20261129-10-eint-dev-binding-stop.md)
- **Base and tip.** `30c09003f3c918d3253f5b81ddbfed089b50d68e`, dispatch `86da8b72a758561acf95752497bcdab1cf63dc0e`. Branch `local-20261129-11-eint-dev-guard` @ `541e339aec62bf7690ca9a8a5cf1047699dbdb1e`. Launch code `18cd410597822759d8e029eb9eec6be353d35549`. The spec commit `2d4e25c4514d933366eb71a84ed6ac3924a46b0f` has that launch code as its parent. [Task card](https://github.com/dowlingwong/Agent_paper_B/blob/86da8b72/tasks/local/20261129-11-eint-dev-guard.md) · [Deliverable](https://github.com/dowlingwong/Agent_paper_B/commit/541e339aec62bf7690ca9a8a5cf1047699dbdb1e)
- **Review.** Fresh tier-E **ACCEPTED**. The reviewer checked the exact launch code and spec, the phase and Git authority refusals and the updated preflight in a fresh sparse checkout. The preflight fetch stays on the main ref and skips unrelated submodule recursion. [Independent review](https://github.com/dowlingwong/Agent_paper_B/blob/541e339aec62bf7690ca9a8a5cf1047699dbdb1e/docs/r1/reviews/PAPERC_EINT_ADA_DEVELOPMENT_GUARD_REVIEW_20261129.md)
- **Tests.** 16 focused Paper C tests passed. The full `r1/tests` suite ran serially on base and tip with zero new failures or errors. Both runs had 5,118 passed, 136 failed, 3 errors and 164 skipped, with all 139 failure and error IDs identical. The verbatim draft preflight accepted a local synthetic publication with the exact rebound spec and refused the historical development spec. The exact historical smoke launcher also passed its published authorization check. `git diff --check` passed. [Full-suite IDs](20261129-11-eint-full-suite-ids.txt)
- **Next.** After the coordinator lifts the P.4 phase-1 publication freeze, merge the branch and route the exact unsigned draft for publication at the fixed development path under R1-PAPERC-EINT-CENSUS and R1-STAGE-APPROVAL. Then Compute `20261127-28` checks the job ledger and Ada lease with Paper B first, executes the draft's CPU-only preflight, reproduces the reviewed staging receipt and environment freeze, and uses fresh attempt directories. The draft includes the paste-ready preflight and exact checkout pin. [Unsigned authorization draft](https://github.com/dowlingwong/Agent_paper_B/blob/541e339aec62bf7690ca9a8a5cf1047699dbdb1e/docs/r1/proposals/PAPERC_EINT_ADA_DEVELOPMENT_AUTHORIZATION_DRAFT_20261129.md)

| Object | SHA-256 |
|---|---|
| Rebound development spec | `7f334422e1c2664caa602003116337c14059fd1b6d129ee03c2336b98f58f871` |
| Pinned launcher source | `f244f690fa1908d00ef236fb19a4fe55418639a8fc75bb0538e774d45b2dd980` |
| Data loader source | `621fe4c3d11acb30beae3c4827b3c1b96126bdb8dc03b73e9d100861fbaa82e1` |
| Unsigned development authorization draft | `6f1a1b77f307c317ac93336ee080a890c446346dbe358e48734b79f26011e697` |
| Independent tier-E review | `2f01ef157a4b1545d2cfb9f268533a833e967cac436eda652ae9c06ad2a8f320` |
| Published staging receipt | `8979a730636a5b638e24fa576eac9917c382b94b06a1f06da48112fd0197f6dc` |
| Published Ada environment freeze | `796189c0e91e5779171d789a0ec731c41bb21dc28509a8f8201e3b8ecab1d25f` |
| Signed smoke authorization | `fc7819c88bba0fba9a1aad689023348406502825b1716e14017d455a863e2056` |
| Published smoke spec | `7b984fe2c28dde2dbfab1a6df9b86f19c92bd1393fa993e7b4438d5af12f0ea2` |
| Published smoke record | `e992c1e940b80f5fc9065891feef78df2024b63c093409322b58b05601e8b22d` |
| Published smoke review | `95905717341065d79fa751bb9bd35df7e770656175331391921e570d9ec0f0aa` |
| Smoke repeat 1 checksum list | `c4144f096836a95633ef76bc7e92216a9715de1742895cb07949d34e91f22265` |
| Smoke repeat 2 checksum list | `8c11a33306cbfe8608c6231c57156ba2f598e63eb5aa9bcc97793ee95176a2f7` |
| Full-suite failure/error ID list | `d7eac34834465d1e1690cc9d538b2aa685e1eb4c473bc458cd30cffde183104f` |

## Verification environment

The full-suite command was `python -B -m pytest -q -p no:cacheprovider -rfE --continue-on-collection-errors r1/tests`.
Both runs used Python 3.12.8, pytest 9.2.0, torch 2.15.0, a fresh temporary directory,
LightGBM off the path and harness `9bb416805175149eb87b71f28d77530572aa4bce`.
The first focused invocation lacked PyArrow. The rerun with the prepared PyArrow
26.0.1 module passed all 16 tests. The only spec changes are `paper_commit` and
`model.source_sha256`. The published staging receipt binds the same interpreter,
initial weights, environment and validation targets, and the launch procedure
requires byte equality with a fresh Ada CPU staging receipt.

Decided alone to retain the historical development spec and add a separate
rebound spec, and to use writable nested Git worktrees inside the assigned
workspace after the linked Git metadata denied the fetch write. All 16 existing
project files in the outer worktree matched published `1afa7d62` byte for byte
and were preserved. Local submitted zero jobs and opened no sealed partition.
