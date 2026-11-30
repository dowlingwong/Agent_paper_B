# Paper C (b) retry after the worker-runtime STOP

**Local task** `local/20261130-18` · **Base** `4f33f5f819b49c542454199cd8474594cfd12fab`

**Recommend B.** Keep attempt `20261130T0300Z` and its sealed STOP in place.
Render a separate spec with a fresh attempt ID and new `out`, `scratch`
and `seal` paths, obtain Tier E acceptance and ask the author to sign. The STOP occurred
before the start evaluation, proposer calls or audits. The driver invoked the
signed Python by absolute path, but left the worker's bare `python3` to resolve
to Anaconda through `PATH`.
[Compute STOP](https://github.com/dowlingwong/Agent_paper_B/blob/aa5f5ba3432be37ea0380d3ed6efff914036dc71/docs/r1/reports/paperc_b_launch_20261130/RECORD.md)
[Exact driver](https://github.com/dowlingwong/Agent_paper_B/blob/aa5f5ba3432be37ea0380d3ed6efff914036dc71/docs/r1/reports/paperc_b_launch_20261130/RUN_DRIVER.sh)

**A is outside the signed authorization.** The driver refuses either existing
leaf. The runner's plain `mkdir()` also raises `FileExistsError` for an existing
leaf. Its CLI takes paths from the operator without checking them against
`spec["paths"]`. Moving the leaves aside would free those names at the
filesystem level. The signed note requires fresh bound attempt paths and
preservation of the STOP scene. The signed spec fixes the attempt ID and
all three path patterns. The PLAN row's infrastructure re-attempt provision
covers a lost forward. The note explicitly makes a runtime mismatch a STOP.
[Runner at its code pin](https://github.com/dowlingwong/Agent_paper_B/blob/9f8edcc12a313fba89b58c31ead4b6b34982ff72/paperC/src/paperc/guarded_first_accept.py#L112-L189)
[Signed note](../authorizations/paperc_measure_b_20261127.md)
[Signed spec](PAPERC_MEASURE_B_RUN_SPEC_DRAFT_20261130.json)
[PLAN §10](../PLAN.md#10-open-decisions)

**Preferred reissue.** Keep executable pin `9f8edcc12a313fba89b58c31ead4b6b34982ff72`.
With explicit author approval, archive the original signed note byte-for-byte
and cite its digest and original main commit. Publish the reviewed replacement
at the runner's fixed `docs/r1/authorizations/paperc_measure_b_20261127.md` path.
Keep `task: local/20261127-19b`. The published note uses `approved: true`
and binds the new spec and the accepted review under `docs/r1/reviews/`. That review must name the same
`Code-Commit` and contain `Verdict: ACCEPTED`. The coordinator records both
attempts in the existing `R1-PAPERC-MEASURE-B-LAUNCH` row, with the new note
digest in that row. Carry forward the signed roster, seeds, caps, fingerprint,
proposer, route R1, registry and readout. This route needs one reviewed
spec-and-note reissue and keeps the reviewed runner. An additive retry note
and row at new locations preserve the original active paths. That alternative
needs a narrowly reviewed authority-selector change, a new executable pin,
the full suite comparison and renewed binding checks.

**Compute after publication.** In the locked serial roster, refresh authority
immediately before each root. Run from the clean paper checkout at the
approved code pin. Create only common parents, check freshness of the seal
destination and both root leaves, and match each CLI path to the new spec.

```sh
cd "$PAPER" || exit 1
git fetch origin || exit 1
git merge-base --is-ancestor HEAD origin/main || exit 1
export PATH="/ceph/dwong/r1_prepare_20261025/venv/bin:$PATH"
export PYTHONPATH="$PAPER/paperC/src"
export LLAMACPP_BASE_URL=http://127.0.0.1:18095/v1
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
test "$(command -v python3)" = /ceph/dwong/r1_prepare_20261025/venv/bin/python3 || exit 1
```

Require the signed worker fingerprint at preflight. Keep the 16-worker
maximum and ten free CPUs, and recheck the Ada card 2 lease and Mac two-hop
route at dispatch and after reconnect. Before 20:46Z on 30 November, admit
only roots expected to finish before that bound and only if both windows
are clear. From 20:46Z, wait for the D.3a terminal-audit completion record.
The audit triggers at the actual chunk-49 seal and reserves 10 hours for
planning. Confirm the live CPU and Ada windows before dispatch.
[Compute review F6](https://github.com/dowlingwong/Agent_paper_B/blob/438bde1d1dea6ff35ac73ef8e0ae30758d898e92/docs/r1/reports/paperc_b_launch_20261130/REVIEW.md#9-findings)
[D.3a window receipt](https://github.com/dowlingwong/Agent_paper_B/blob/609e8d3af42b231f2084c32b05163270644e0668/docs/r1/reports/d3a_audit_window_20261130/RECORD.md#4-reserved-window-the-cb-exclusion)
