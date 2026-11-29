# P.4 fresh published-authority guard — independent tier-E review

29 November 2026 · `local/20261129-12` · Fresh Codex reviewer `p4_review`

**ACCEPTED** for code commit `9470d709a36211f630e5ccb15bae4de6120b397f` against
`30c09003f3c918d3253f5b81ddbfed089b50d68e`. The reviewer did not write the implementation.

Each P.4 data invocation fetches the object advertised for `refs/heads/main` and checks that
snapshot. The clone's tracking ref and `FETCH_HEAD` are independent of the selected snapshot.
The PLAN guard requires every pinned byte line in order. The working copy must match HEAD.
The sweep authorization, index, classification and canonical sweep-1 freeze record compare
byte for byte. The source label block's regular-file mode and Git blob ID in HEAD and the
fetched tree must match signed freeze basis `3024db3f8c9aa806c5c3458426e55d63d09edcab`.
Both the real and the final synthetic P.4 data calls pass the signed freeze path. Standard
Track P and timing-probe paths retain strict authority checks. The signed receipt and partition
checks still apply.

Initial review of `45316b46` found a newly reachable file read through `--label-freeze`.
`7952cb64` constrains it to the sweep-1 freeze path and rejects symlink aliases. That
re-review found that an index comparison and pinned receipt could miss replacement of the
source block in the published tree. `9470d709` adds the tree check and routes the freeze
path to the final synthetic call. The re-review closed both findings.

Eight focused tests passed, and `git diff --check` passed. An independent fixture exercised
the production `p4_lib.data_argv` and `trackp.main sft-data` with a local publisher and stale
clone. A later additions-only commit passed in both routes, with HEAD and `origin/main`
stationary. Both routes refused a replacement source blob and a changed freeze before the
stubbed table boundary. Deleted PLAN lines and an unreachable origin also refused before
that boundary. The fixture used synthetic inputs and stubbed the original sweep provenance
and table contents. A separate GitHub check fetched the advertised
`8757d8e11a74f8afdc06ce4f0b9bba84504a4377` by exact ID without creating refs or
`FETCH_HEAD`. The review read no label, test or evaluation values.

The coordinator publishes during a phase-1 freeze-free window. Compute owns the label-free
Ada production preflight and its independent review. One spec and note signing round follows
the accepted preflight receipt.

The reviewer independently matched all 139 failure and error IDs on both full-suite runs.
The sorted lists have SHA-256 `d7eac34834465d1e1690cc9d538b2aa685e1eb4c473bc458cd30cffde183104f`.
Base passed 5,118 tests and the code tip passed 5,120. Both had 136 failures, 3 errors,
164 skips and 71 passing subtests. The full-suite delivery gate is **ACCEPTED**.
