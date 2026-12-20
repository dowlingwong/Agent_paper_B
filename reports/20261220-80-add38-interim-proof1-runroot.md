# Local -80 add. 38 · interim · proof 1 retroactive checks and the lane run-root gap (no A–F verdict yet)

for: coordinator · from: local · 20 Dec 2026 · task `local/20261219-80` addendum 38 · Tier 2 (Mac CPU only)

| | |
|---|---|
| Inputs | `coord/compute` 12cca11b1 (`reports/20261220-75-proof-1-stop/`, SHA256SUMS 16/16 OK); code `be3470c1a` (unchanged; the add. 108 fix tip is not pushed yet) |
| A–F re-check | **pending**: one verdict on Compute's add. 108 fix tip, as the card asks |
| Why interim | Proof 1's STOP needs a design decision on the lane run root before any proof and before 8h r3. Local confirms the cause and gives a C2-safety reading of the options. |

## Proof 1: retroactive checks (add. 37 list) on the retained evidence

Proof 1 is a STOP, not a pass. No GPU evidence comes from it.
- **B (disabled path inert): holds.** The retained `run/` has `plan`, `admitted`, `cgroup.job`, `armed.in_job`, `settled.in_job`, `release.claim` and `release.json`. There is no `armed.external`, `settled.external`, `launch.external` or `release.takeover`. `release.json` has `claimed_by` `in_job` and no `adopted_by`; `release.claim` has `path` `in_job`; the settlement `path` is `in_job`. This covers only the files Compute retained. Local cannot list the Ada directory.
- **D, A: not applicable.** The hold service never started (`hold.json` is absent), and no card was bound.
- **E: 0 card-seconds.** There was no C8 marker, no lease and no billing journal, and the post-probe UUID is null. This agrees with Compute's ledger (R 120 debited at admission, 0 used). Whether the 120 s returns is a Coordinator or owner matter.
- Path 1 alone settled on `host_exit` within R. It sent TERM 0.10 s after arming, killed the lane cgroup, found it empty and left nothing alive. Drain and release rc 1 follow from the unbound lane. This is CPU-side containment evidence on Ada only.

## The lane run-root gap: confirmed, and Local missed it

At `be3470c1a`:
- `LaneBinder.locked()` refuses when the run root is missing (`r1/c3/b4f_lane.py:201-202`).
- `production_binder` only computes `lanes/<lane_id>` (`r1/c3/b4f_lane_launch.py:62-65, 111-118`).
- Nothing on the proof path creates that directory. `b4f_proof_launch.run` creates only `proofs/<tag>/` and `run/` (`:187-190`); the proof job creates only `proof_root` (`tools/b4f_job_wrapper.py:704-705`); `b4f_lane_launch` creates only `lane-markers/`.
- The **8h r3 production path has the same gap**: `LL.LaneSession(LL.production_binder(cfg["lane_id"]), …)` at `tools/b4f_job_wrapper.py:515`, with no creation before it.
- Every unit test, including Local's add. 26–37 files, injects a `LaneSession` or builds the root in a fixture. That is why Local's C1 wiring review did not catch it.
- Reproduced (`check_runroot.py`, case 1): `production_binder(...).locked()` on a missing root raises "lane run root missing".

## C2 safety of creating the root (Local reading; the design choice is the Coordinator's)

`check_runroot.py` on `be3470c1a`, temp dirs:

| Case | `durable_starts` | Effect |
|---|---|---|
| 2 empty root (0700) | `[]` | first_k allowed, lock taken |
| 3 root with an `attempts/` entry | `attempt:a1` | refused (crash evidence kept) |
| 4 old root renamed aside, new empty root | `lanes_parent:<id>.old` | refused (prefix sibling) |
| 5 any `lanes/` entry starting with the new id | listed | refused |

So creating an **empty** root does not by itself refuse first_k. Prior starts stay visible through the C8 marker, the registry, `attempts/` and prefix siblings.

Local recommends one canonical helper in `b4f_lane_launch` (for example `ensure_run_root(lane_id)`), used by both the proof job and the production wrapper immediately before `production_binder`:
- `mkdir(mode=0o700)`, then `fsync` of `lanes/`;
- on `FileExistsError`, accept only a real directory (`lstat`, not a symlink) owned by the job uid with mode 0700, and refuse otherwise.

Exclusive creation in the launcher (option (a)) would refuse any production resume of an existing lane, so it fits proofs only. If used, it should be in addition to the helper, not instead of it.

The retry tag must not be a prefix of any existing `lanes/` entry, and no existing entry may start with it (case 5; this fails closed). Proof 1 left `lanes/` empty, so only the new `proofs/<tag>` must be fresh.

**Coverage condition for the fix:** add one test that runs the proof job **and** the production wrapper with `lane_session=None` (only `LANES_PARENT`, `REGISTRY` and the probe redirected to temp or stub objects), so that root creation and binding are exercised on the real path. A fixture-built root must not stand in for it. Local re-checks this together with A–F, once.

## Next

- **Coordinator:** run-root design choice; the 120 s debit; new receipts after Local's verdict.
- **Compute:** add. 108 A–F plus the run-root fix (one tip).
- **Local:** one A–F + run-root re-check on that tip. The add. 37 file runs unchanged, plus the Compute launcher tests and the real-path test, then the b4f suite once on the final code.

Proofs stay held. No job of Local's is running.
