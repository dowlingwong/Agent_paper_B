# compute/20261219-75 add. 105 item 3 prerequisite — GPU proof launcher built; Ada CPU render PASS (8 templates)

Add. 92 item 3 listed "the proof launcher for the GPU proofs" as not yet done; a proof request needs its plan, code and bundle
digests, so it is built here. **No card, lease or GPU was touched.**

## Code — `be3470c1a3782a9901d0d13bec15f10425e213b7` (`compute-20261219-75-b4f-launch-binding`, parent d46890f54)
- `tools/b4f_proof_launch.py`:
  - `render` → `template.json`: the launch config (placement `ada_lane`, unit, lane, proof root, the hold service spec,
    containment span; **no plan digest**), the plan template (span, R, T, disabled path, `job_argv` = wrapper
    `--containment-proof`, `release_argv`/`drain_argv` = `b4f_lane_settle.py`, lane cgroup; **no t0**), the code manifest,
    the runtime paths, registry, lanes parent and frozen order. Its SHA-256 is what a receipt names.
  - `run --template T --template-sha256 X` refuses unless both the template digest and the stored code manifest match; then
    seals the plan at t0 = now, writes `launch_config.json` with the sealed digest, checks the production refusal
    (`admit(production=True)` refuses before any write), starts the enabled path (external: `launch_contained`, own scope;
    in_job: job sub-cgroup of the launcher's delegated scope, the wrapper spawned into it, which arms the in-job sentinel),
    waits for the settlement and writes `receipt.json`: plan and digest, timeline vs F, settlement, drain, release,
    **billing** (lane journal acquisition → release card-seconds), post-probe row of the bound card, leases left, hold record,
    every tree pid checked gone by start identity, and the verdicts (TERM at F, tree gone by F + 5, drain by F + 15, release by
    F + 18, within R, cgroup killed and empty, other path untouched, CUDA context held before F and cleared, workload failure
    survived, re-sessioned orphan, nothing alive after, card idle after, lease released, billed).
  - Proof lane ids must start with `proof-` (see the decision point in proof request 1).
- `tools/b4f_proof_hold/b4f_proof_hold` — the proof's only lane service, `<venv python> -B -m b4f_proof_hold` (S2/S2a/S2b
  production rules pass): CUDA init on the bound card (**failure = no readiness = STOP**), 1 MiB write/read check, zeroed and
  freed (`memory_allocated` 0), context kept; a TERM-ignoring child + grandchild, a double-fork `setsid` daemon (own session),
  a failing workload child (exit 3 after 2 s); ignores SIGTERM; `GET /ready` 200.
- Unchanged: every Local-accepted containment/wrapper/settle/lane module (59629ee80 bytes).

## Tests (Tier 2)
- New `r1/tests/test_b4f_proof_launch.py` with the proof job and lane services: **102 pass** (`launcher-tests.log`).
- Full b4f suite at be3470c1a: **605 pass, 3 skip** (Ada/Linux-only) — `b4f-all-be3470c1a.log`.

## Bundle (owner canon f9c235462)
- One allowlisted archive for be3470c1a: the static `r1.*` import closure of the chain's entry points + `b4f_busy_probe.sh`
  + the hold package; 79 files; deterministic tar. `code.tgz` sha256 **`acf19556caab6169bfd7bbd54011280fea22ec44eea798c341c832ee08b3114c`**
  (516,227 B), manifest sha256 `3a728055…f875d` (`code.manifest`, `code.json`, builder `make_proof_bundle.py`).
- Transferred once; digest and members (no absolute path, no `..`) checked; unpacked to a temp dir, manifest verified, made
  read-only, renamed to **`b4f/proof-code/acf19556caab6169/`** (Ada local `/data1`; 0 symlinks); re-verified in place. Reused
  read-only by all eight proofs; never updated in place.

## Ada CPU job r170 — `pbc-20261220-75-r170-render-be3470c1a`
- tmux, launched 09:09:25Z (pane **3396051** per the launch output), `status pass`, finished 09:10:07Z, session gone at the
  09:14:36Z read. CPU only (`CUDA_VISIBLE_DEVICES=""`).
- **Journal error (mine):** the `submitted` record for this key carries pane `3364107`, written before the launch output came
  back; the real pane is 3396051. The recorder refuses a second `submitted`, so the journal still shows the wrong pane. The key
  (the stable lookup name) is correct; the job has ended. Please correct the journal row if it matters for recovery.
- Imports of every chain entry module under the production wrapper runtime `runtime/venv-9bb4168` (3.11.12): all ok
  (`imports.json`). Hold runtime `runtime/trackp-gpu-50238e5a`: `3.12.10 2.6.0+cu124 12.4` imported on CPU (`torch_cpu.txt`).
- Production lane roots (read-only): `lanes/` and `leases/` exist and are empty; `lane-markers/` and `proofs/` absent
  (`lane_roots.txt`).
- Eight templates rendered; each re-hashed the pins and `render` refused unless the runtime site-packages digest equals the
  bound **S2a `53354e84…`** (all equal). Site-packages re-hash 4.6–4.7 s, exe and hold tree < 0.01 s, so the pin check
  before the hold service starts fits the 95 s span.

| # | Template (tag) | Span | Path enabled | R s | template sha256 |
|---|---|---|---|---|---|
| 1 | proof-01-t95-injob | control_120 | in_job | 120 | `30a302552dd4bd41559bfc94e52b2179be948b43f8ffa8ce6dc4695d26ea6f7c` |
| 2 | proof-02-t95-external | control_120 | external | 120 | `d2f2b471e4449da859d40995c9e58f16ae3e533d21e39e6c69f1968d0c56fe7c` |
| 3 | proof-03-t339-injob | short_364 | in_job | 364 | `b6571748d99be496af0adefa2dd1ed65414baf3bae1caa109d23500f9a72751a` |
| 4 | proof-04-t339-external | short_364 | external | 364 | `d581195691052fb1c3910b7ae3bf65dd8f85ee08ac464bdbc0e50c2e08ec5e8f` |
| 5 | proof-05-t501-injob | short_526 | in_job | 526 | `6a80df7b6e5409ed116bf91c5b995c865625acf2093c6aa6a67cf5134bb303f3` |
| 6 | proof-06-t501-external | short_526 | external | 526 | `9bb497977319ec5fe52e79b1a249069d354759f57f48fcfcebd3dd0a871c5f8a` |
| 7 | proof-07-t30579-injob | row_30604 | in_job | 30,604 | `809415edfc47fd194db3c2ec5a9650ce39092c592703363150229187b0fa8586` |
| 8 | proof-08-t30579-external | row_30604 | external | 30,604 | `389a10d09365636daa3add4740cf2d3534239fd23f78f79c353d5b81b6262041` |

The template files are here (`out__proof-0N-….json`) and stay on Ada (mode 444) in the r170 job directory; the digests were
re-computed on the Mac from the transferred files and match.

## Not verified yet (stated plainly)
The launcher's `run` path has Mac unit coverage only. The wrapper proof job, settle commands and containment are Local-accepted
and the containment ran on Ada (r169), but **the binder entry, lease, lane-service start on a real card, drain and release have
never run on Ada**; the first end-to-end run is proof 1. The proof increment has **no retry room** (planned R sum = 63,228 s =
the increment). See proof request 1.

wait: none
