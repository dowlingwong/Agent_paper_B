# compute/20261219-75 add. 91/92 CPU parts: scope/cgroup check, settlement timeline, short-span CPU dry rehearsal RUNNING on Ada

- Task: `compute/20261219-75` (add. 91 items 2–3, add. 92 items 1–3; CPU only)
- Research tip **`b8d585d3ddca274a0d997cca6545dc4ed38fd29d`** (`compute-20261219-75-b4f-launch-binding`):
  - parent `7da1e8917` (the in-job dead-man wiring, `20261220-75-88-injob-wiring`);
  - tree `e1ecbf4a5c5bfe2e9b4ea455de35eafa8edd8e67`;
  - fast-forward push only.
- Slot w: detached, HEAD unchanged, working files equal b8d585d3d. Private index. No new local branch; no worktree allocated.
- Ada contacts this turn: 05:14:24Z (C12, already reported), 05:23:08Z (scope/cgroup, read-only) and 05:28:24Z (the launch below). They are at least 5 minutes apart, from one loop.
  - Each contact was made under health link `16777233:350220246:1797724581403847707`, which equals `round.json` `verified_link` / `recovery_link`, with phase `work` and `issues []`.
  - The 0512 receipt was valid.
- **No GPU context, no card, no lease. GPU proofs are not started** (add. 92 budget: an owner decision).

## 1. Scope/cgroup check (read-only, 05:23:08Z): AVAILABLE as optional fencing

- cgroup v2 (`cgroup2fs`), kernel 5.15.0-151, so `cgroup.kill` exists. Our session runs in `user.slice/user-1008.slice/session-*.scope`.
- `user@1008.service` is ours and writable, with the **memory** and **pids** controllers delegated. cpu is enabled at the user slice but not delegated below it.
- systemd 249, `/usr/bin/systemd-run` present. The user manager is reachable (`XDG_RUNTIME_DIR` and the bus are present, Linger=yes). It reports `degraded` only because of three old failed transient scopes:
  - `pbc-b4f-d646…` (ours, from add. 59; **left alone**);
  - one `pbc-d3c-…` scope;
  - one `run-…` scope.
- So `systemd-run --user --scope -p RuntimeMaxSec=…` (and `cgroup.kill` on the scope) is usable as an **extra fence** for the external path. Per the ruling it is optional, and it **cannot stand in for either path's own pass**. It is not wired; this is a Coordinator choice.
- `NoNewPrivs 0` and `Seccomp 0`, so `PR_SET_CHILD_SUBREAPER` is not blocked.

## 2. Settlement timeline fields (Tier 2; b8d585d3d)

These record the add. 92 proof-standard timestamps in the durable settlement:
- `terminate_tree` now records `term_at` (TERM sent) and `confirmed_at` (tree empty, or the escalation window closed).
- `settle` now records `drain.done_at`, `release.done_at`, `F` and `hard_end`.

The existing fields are unchanged. The Mac path-alone proofs now assert TERM ≥ F within 1 s, tree gone ≤ F + 5, drain ≤ F + 15, release ≤ F + 18, and settlement within R.

- `test_b4f_containment.py`: 10 passed.
- `r1/tests/test_b4f*.py` at b8d585d3d: **527 passed**, 0 failed, in 72 s (9bb4168 harness clone, clean after the run).

## 3. Short-span CPU dry rehearsal on Ada: RUNNING (not the GPU proofs)

- **tmux `pbc-20261220-75-r156-rh-b8d585d3d`, pane PID 1719569**, launched 05:28:24Z.
  - Directory: `/data1/zli538/paperbc_ada_20261219/b4f/pbc-20261220-75-r156-rh-b8d585d3d/`.
  - Intent and submitted are recorded with this key. **Do not duplicate.**
- **Bundle** `deploy.tgz` sha256 `6c9423b74ccac9457b7efc222baa3acfc29ae5f618649cea1c3ab9d2f57e7a38`. Its sha256 was checked on Ada before extraction, and the manifest is checked again by `cpu.sh`. The bundle contains:
  - `git archive` of b8d585d3d for `r1/__init__.py`, `r1/c3/__init__.py`, `r1/c3/b4f_containment.py` (`4eab11f6…`) and `tools/b4f_containment_watchdog.py` (`868a754e…`), each blob verified against the commit;
  - `rehearse.py` (`aef08dbd…`);
  - `cpu.sh` (`018770e2…`).
- **Environment:** the private `runtime/cpu311` Python, `CUDA_VISIBLE_DEVICES=""`, `LD_LIBRARY_PATH` and `LD_PRELOAD` unset, `-B`.
- **What it runs:** six runs, one after another: `control_120`, `short_364` and `short_526` (T = 95 / 339 / 501 s), each with the **external path alone** and then the **in-job path alone**, the other path disabled. Each run's tree is hostile:
  - a TERM-ignoring hung leader;
  - a TERM-ignoring child;
  - a grandchild that re-`setsid`s and ignores TERM;
  - a worker that **fails** (exit 1) after 2 s.
- **Per-run checks (`result.json`):**
  - reason `deadline`, TERM at F (≤ 1 s);
  - tree gone by F + 5 and every tracked pid dead;
  - drain by F + 15. **The drain is skipped in the CPU rehearsal**, as an empty `drain_argv`;
  - release confirmed by F + 18 (a marker file), settlement within R;
  - workload failure survived (rc 1 seen, path still fires);
  - the other path untouched;
  - **production admission refuses the proof-mode plan**.
- **Expected end:** about 2,020 s of runs plus overhead, so about 06:03Z. I read `status`, `run.log` and `out/summary.json` in a later turn, at least 5 minutes after the last contact.
- **Mac smoke of the same driver** (spans shrunk to R 27/28/29 s through a separate launcher; the driver is unchanged): **6/6 pass**. TERM was 0.005–0.013 s after F, the tree was empty by F + 3.08–3.13 s (after the 3 s grace, SIGKILL), and the release was done by F + 3.10–3.15 s. Summary sha256 `a6d1ea12…`.

## 4. Proof harness: what is ready and what is not

- **Ready:**
  - the per-path settlement record, which now carries the timestamps;
  - the rehearsal driver, which binds the code by digest manifest, the placement (host, directory), the identities (pids with start identity, plan digest) and the sealed deadline (plan.json 0400, digest);
  - the production refusal (wrapper add. 88 wiring + `admit`).
- **Not yet ready for the GPU proofs:**
  - The rehearsal drives the module paths directly. The GPU proofs must run the **deployed guard → wrapper → settlement chain** on Ada, with a real drain probe (busy-probe on the verified idle card), the bound release (lease registry) and billing.
  - That proof driver goes in the next unit: a `ada_lane` wrapper launch under seal → watchdog → admit → spawn, with a minimal GPU context held to F. It will be ready to run when the budget is approved.

## Files (this report directory)

```
899929fbd74ae138ba866305281ce4b1f6b18e507813af6bf00f83ccb2363da4  scope_ada.sh
2ea472436721171d57943d71a9fffaeedf876c6175a5a61cac1fda587efaf7fb  scope_ada.out
aef08dbde6e4a8e4b1f0475463db53292eee06c84231b66b7fe1b4c31b0797d2  rehearse.py
018770e2f7683fbe2827aa65eeecbc10db7c2de5fb2d9d63ab9377b1b61949db  cpu.sh
f7a5e2c2214036b09d72102aea781b439de995196c37ff13c46457fb62dacc45  launch
a6d1ea1280a612e91254b3af82c70729d778e6fb123fae62ff41bcc079ffaf76  mac_smoke_summary.json
```

Changed research files at b8d585d3d:

```
4eab11f67ae8dd5143051c17a3b212e0e5f6dbefa5e4b0559a4e3fb8c4155be3  r1/c3/b4f_containment.py
b8795518cbba061aeadb2072c63b8dcbc24a4a7268bcceb2989118e8a867ce04  r1/tests/test_b4f_containment.py
```

## Next

1. Read the rehearsal result (≥ 06:03Z, at least 5 minutes after the last contact, under a valid receipt).
2. The GPU proof driver on the deployed chain (no GPU use until the owner decides).
3. The paired endpoint fixtures, the consolidation (block digest `7da15791…`), and C4 detached on the final tip.
4. Open with the Coordinator: the C12 cwd/RUNPATH rule and the sidecar torch runtime (`20261220-75-90-c12-ada-env`), and whether to wire the user scope as an extra fence.

## Inherited local names

None created. Slot w stays detached at 75efeb829, with its working files equal to b8d585d3d.
