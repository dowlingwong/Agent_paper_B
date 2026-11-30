# Paper C (b) retry after the worker-runtime STOP

**Local task** `local/20261130-18` · **Base** `4f33f5f819b49c542454199cd8474594cfd12fab`

**Recommend B.** Keep attempt `20261130T0300Z` and its sealed STOP in place.
A retry needs a fresh attempt ID, newly rendered `out`, `scratch` and `seal`
paths, independent Tier E acceptance and a new author signature. The launch
at 11:16Z stopped at `audit.worker_runtime` before the start evaluation,
proposer calls or any audit. The driver used the signed interpreter for its
own process, while the worker command's bare `python3` resolved to Anaconda
because the driver had left `PATH` untouched.
[Compute STOP and process cleanup](https://github.com/dowlingwong/Agent_paper_B/blob/aa5f5ba3432be37ea0380d3ed6efff914036dc71/docs/r1/reports/paperc_b_launch_20261130/RECORD.md)

**Why the signed paths cannot be reused.** At code pin `9f8edcc12`, the
runner creates both leaf directories with plain `mkdir()`. Existing leaves
raise `FileExistsError`; Compute's driver also refuses either existing leaf.
The CLI takes both paths from the operator and lacks an equality check against
`paths` in the spec. Moving the old leaves aside would make the original names
available to the code, but the signed note requires fresh bound attempt paths
and preservation of the STOP scene. Its spec fixes the attempt ID and
all three path patterns. Section 10's allowance for a lost-forward
infrastructure re-attempt covers a different failure. The runtime mismatch
is an explicit STOP in the note.
[Runner at its code pin](https://github.com/dowlingwong/Agent_paper_B/blob/9f8edcc12a313fba89b58c31ead4b6b34982ff72/paperC/src/paperc/guarded_first_accept.py#L112-L189)
[Signed note](../authorizations/paperc_measure_b_20261127.md)
[Signed spec](PAPERC_MEASURE_B_RUN_SPEC_DRAFT_20261130.json)
[PLAN §10](../PLAN.md#10-open-decisions)

**What the coordinator needs for the signature.** Render the new ID and
three paths together. Carry forward the roster, seeds, caps, worker
fingerprint, proposer identity, route R1, registry and readout. The pinned
runner selects the old note by a fixed filename and requires its digest in
the `R1-PAPERC-MEASURE-B-LAUNCH` row. A separate retry note and row therefore
need a narrowly reviewed authority change and a new executable pin.
Keep the old note, row, spec and STOP available at their existing locations.
Have the operator verify each supplied path against the new spec before
dispatch.

**Compute preflight after publication.** Inside the clean deepthought paper
checkout at the new note's exact code pin, refresh published authority
and set the worker environment before invoking the reviewed roster driver.

```sh
git -C "$PAPER" fetch origin
export PATH="/ceph/dwong/r1_prepare_20261025/venv/bin:$PATH"
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
test "$(command -v python3)" = /ceph/dwong/r1_prepare_20261025/venv/bin/python3 || exit 1
```

Require the signed worker fingerprint through the runner's preflight.
Verify the fresh output, scratch and seal paths, hold the shared root lock
across the serial roster, retain the 16-worker maximum and ten free CPUs,
and recheck the Ada card 2 lease and Mac two-hop route at dispatch and
after reconnect. Deepthought is reserved for Paper B from the earliest
terminal-audit boundary, 20:46Z on 30 November, until its audit is sealed.
Compute must confirm a spare CPU and Ada window before starting.
[D.3a window receipt](https://github.com/dowlingwong/Agent_paper_B/blob/609e8d3af42b231f2084c32b05163270644e0668/docs/r1/reports/d3a_audit_window_20261130/RECORD.md)
