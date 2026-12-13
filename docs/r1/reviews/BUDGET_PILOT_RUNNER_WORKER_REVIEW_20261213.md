# Independent worker review of local/20261213-15

**CHANGES REQUIRED** for engineering acceptance of
`7777cf362edbca59bcccdafcd21ff1d80488e0bf` against
`80431e48fb3c7f3ca1d0a53fb9074a7b7a2a9026`.

I compared the runner, private auditor and tests with design `24dea8d2`
and the proposed pilot text at `101c6855`. The latter remains unsigned.
The diff leaves the pinned D.3 paths unchanged. The external adapter
announces W at reset and in the manager prompt, preserves A5 and LADDER,
and provides separate randomized cell order and cap-stream assignment.
The trace checks charge revisions, failures and four attempts per funded
verification. The auditor requests ten paired fits at each endpoint.

## Blocking finding

`r1/c3/budget_pilot.py` in `check_root` checks the format of the terminal
digest and compares it with the supplied audit records. It never binds
the digest to the actual last incumbent. In a synthetic root from
`build()["batches"][0][0]`, I supplied 80 invalid one-draw trials in each
cell, reconciled counts and a terminal digest of `digest("changed")`
also used in its ten terminal records. The checker accepted all four
cells with zero worker runs. This permits an arbitrary gain for an
unchanged start.

Bind the terminal to the last kept configuration digest in the ordered
trace, defaulting to the restored start in the absence of a keep. Test
coherent substitution of both terminal and audit digests after zero
keeps and after multiple keeps. Include a passing unchanged-start case.

## Evidence and limits

The focused synthetic suite passed 27 tests in 1.56 seconds.

```sh
AR_HARNESS_ROOT=$HOME/.paperb-coordinator/harness9b ../gate-prep-venv/bin/python -B -m pytest -q -p no:cacheprovider r1/tests/test_budget_pilot.py
```

The matched full suite belongs to the implementer. No campaign, device
test, scheduler operation, protected read or launch approval was part of
this review. Replay of a pinned complete manifest and isolation of the
private auditor remain prerequisites for any future deployment.
