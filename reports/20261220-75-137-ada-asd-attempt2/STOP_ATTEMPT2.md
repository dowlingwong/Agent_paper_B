# compute/20261219-75 add. 137 · Ada CPU-only A/S/δ attempt 2 · STOP (seed registry not shipped), no measurement. No attempt 3

| Field | Value |
|---|---|
| Remote ID | tmux `pbc-20261220-75-r178-ladder-a2-01e23e4cc`, pane 3229493 (submitted 18:25:01Z, b1e5a3322; journal intent + submitted) |
| Code / harness / cpu.sh | `01e23e4cc` (code manifest `ok`) / `9bb41680` (HEAD verified on Ada) / `fbe5d835…4ff84998` |
| Run | 18:25:01.137Z → 18:26:08.451Z (67 s). Session gone at the read (18:42:27Z); no process with the key |
| Condition-1 fix | **worked on Ada**: the probe chose `venv-9bb4168` (Python 3.11.12, sklearn 1.8.0, numpy 2.4.4); `runtime_probe.txt` empty (no refusal) |
| Result | **STOP: settle, delta and audit each rc 1** with `D3CNamespaceError: cannot read seed registry <job>/code/paperC/seeds/registry_v1.json`. `summary` rc 0 with `bounds: null`, "measurement incomplete". **No A, S or δ value.** |
| Exposure | none: no GPU (`CUDA_VISIBLE_DEVICES` empty), no lease, no card, no lane, loopback only, no fetch |
| Real roots | lanes, leases, lane-markers and proofs before = after (`real roots unchanged`) |
| Leftovers | `leftover_cmdlines` empty, no user scope left (`scopes_after` empty) |
| Job dir | 50,703,617 bytes in the b4f scratch area (kept as evidence) |
| GPU ledger | no charge |
| Ada contact | one read-only contact at 18:42:27Z (`read.sh`, `read.out`); spacing guard passed (1,040 s), stamped after; round link and fresh health link equal to the round's connection id, `issues: []`; coord/coordinator re-fetched first (18f5b80b5, no revocation) |

**Cause.** `r1/c3/b4f_roster.build_roster` calls `collision_check`, which reads the seed registry through
`r1/c3/d3c_namespaces.REGISTRY_PATH = REPO_ROOT / "paperC/seeds/registry_v1.json"` (lines 20–21), with
`REPO_ROOT` = the code root. The payload's `code.tgz` was built from `git archive 01e23e4cc r1 tools` only:
its manifest has 875 `r1/` files and 23 `tools/` files, and **no `paperC/`**. All three measurement parts build a
roster first (`b4f_ladder_measure.py:101, :156, :277`), so all three failed at once.

**Why the rehearsal missed it** (the second time this happened: see the attempt-1 STOP). The condition-1 probe proof
(5d13c652c) proved only the interpreter probe, which imports modules and never builds a roster. The Mac smoke
run used a full repository checkout, where `paperC/seeds` exists. **No pre-submit run executed the measurement
parts against the exact payload.**

**Local reproduction and correction (Mac, development-only, tier 1; not Ada evidence).** `rehearse.sh` unpacks the
**exact shipped** `code.tgz` and `harness-git.tgz` into a fresh directory, runs the four parts as `cpu.sh` does
(same arguments; substitutions: Mac venv interpreter, no `systemd-run` scope), with no repository on the path:
- `exact` (payload as shipped): settle/delta/audit **rc 1** with the same `D3CNamespaceError`: the Ada failure reproduces;
- `seeds` (the same plus `paperC/seeds/*.json` from `01e23e4cc`: `registry_v1.json`, `registry_e2_extension_v1.json`,
  `digits_e2_fork_manifest_20261205.json`): **all four parts rc 0**, `bounds` produced, `tasks_incomplete: []`.
  The Mac values (A 82 s, S 1 s, δ 4 s) are **Mac observations only**. Science ruled those insufficient (add. 129),
  so they are **not** proposed as bounds.

So `paperC/seeds` is the only missing input on this path for the two staged tasks.

**Second finding (coverage, independent of the cause).** On Ada `stage_caches.py` found the OpenML `data` and
`download` files for all five OpenML tasks but **not** `features`/`qualities`. All five are therefore `unstaged`, and
`TASKS = digits_mlp,tabular_mlp`. A corrected run on the same path would measure A on **2 of 7** primary tasks only.
The worst task for A could be an unmeasured OpenML task. Staging the missing cache files needs a fetch, which this
run's scope forbids. Science should decide whether A from the two local tasks is acceptable or how the OpenML
caches may be obtained.

**Held (add. 137 item 3: no attempt 3).** I have not resubmitted. A, S and δ stay at their **provisional bounds
(A 606 s, S 10 s, δ 6 s)**, and the startup-fit question stays open. If the Coordinator authorizes a further run, the
minimal correction is:
1. Build the payload from `git archive 01e23e4cc r1 tools paperC/seeds` (new code manifest digest; `cpu.sh` unchanged).
2. Pre-submit gate: run `rehearse.sh`-style **all four parts against the exact payload** with no repository on the path,
   not only the probe.
3. Settle the OpenML coverage question above first.

Evidence (this directory): `read.sh`, `read.out` (Ada, read-only), `rehearse.sh`, `rehearse-exact.txt`,
`rehearse-seeds-summary.json`.
