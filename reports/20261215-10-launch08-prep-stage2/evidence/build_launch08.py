#!/usr/bin/env python3
"""Build the D.3c launch-08 binding: prior-v8, runtime-08, launch-08, addendum I draft, scripts.

Runs on TASL-2 after the fresh launch-08 checkouts and stage-1 receipts exist. No lease, no
proposer, no watchdog, no GPU worker, no model call, no protected read.
"""
import argparse, hashlib, json, os, shutil, subprocess
from pathlib import Path

R = Path("/home/dowling/r1_tracks/d3c_smoke_20261213a")
C = R / "launch-binding/launch08"
C07 = R / "launch-binding/launch07"
PREP = Path("/home/dowling/r1_tracks/d3c_launch08_prep_20261215c")
PAPER = R / "launch-08/paper"
HARNESS = R / "launch-08/harness"
ATT = R / "attempts/d3c-smoke-20261213b"
OUT_ROOT = ATT / "launch-08"
NOTE = R / "launch-binding/from-main-D3C_SMOKE_AUTHORIZATION_20261213.md"
NOTE_SHA = "519ff57ea324680a3dac75a616ebb6a9dddc000df178e8e8347bc03f5ffb0440"
LAUNCH_COMMIT = "4e023faf137e3ca1904e14f2b6714bc34e4a4b20"
PAPER_TREE = "4661f1794054883892e3ae458dbd5d5f8e077c9a"
BASE_COMMIT = "8d7b1a3ebfb9b378a9dc4f162754dc1f9419c9e4"
HARNESS_COMMIT = "51c4a1695ad04b2a0bf87f3bc017d9ffffc59b09"
HARNESS_TREE = "932aabe52a243091b8e284d0622c6fb8e632e849"
HARNESS_BASE = "100dd560a3819853aebe2d366eca581e0bd3014a"
HARNESS_STATIC = "0af0a49c4bee598231ab6f2193d3e25a93838a9b"
REVIEW = "39ce780d16c0fc7e36ecdb82440dc0d4500576e4"
SIDECAR_OLD = "ac192057befe2d2ebf10f6af03e02ab121bc35cdcb901f18b1fc248de0106857"
SIDECAR_MID = "d62fa66a0885fd25458c41353fc7c4ef1f55115dfce509a3868a415f52dd5851"
SIDECAR_NEW = "feb9e25097e7434d0c682d267d89ac37992700d6cf85c60cb89009182696622c"
DRIVER_SHA = "5fdb57445fe7dd15359174c0fe89b590a1e432aa27b6c9be334a5ace14082df5"
RUNNER_SHA = "01dbac1380350e405aeccb9c6707a2ccd800a24c387888916e2b30ee3fabecd0"
WATCHDOG_SHA = "747f7cc8cbf7b488233fefc71f95d654445cd09ba03580e616eb8d6fcea38209"
ROW_SIDE_OLD = "R1-D3C-PIN-SUPERSESSION-2"
ROW_NEW = "R1-D3C-ROUTE1-SUPERSESSION"
ROW_DRIVER = "R1-D3C-FOREIGN-SHARE"
LAUNCH07_PAPER = "c4a3a538d4accf47fe0251a0c954635ed9ed3747"
LAUNCH07_SEAL = "8529284dc12086966e061fff2a16e4c13d098ae7b29982b7f5ac0fb0970eb129"
LAUNCH07_STOP = "8ba0f7747b88a337b3ae51b756341f917d7616beec7f2c1b891d4c3400750ebd"
H_SEAL = "7d67e94da9539fa9ae62d33a1330d6fde482dada09f82f9b768cc28c1919bff5"
ATT7_SHA = "4890f2b26838e2c9031075c78b6740a0c3632894166570fd834e0c396fadcbae"
ID7_SHA = "3ef1bbfd2319f12dcd829f08fdead5b964b428aa7545d604ca6997d35d25922d"
WATCHDOG_PATH_TASL7 = "/home/dowling/r1_tracks/d3c_proposer_20261215a/runtime/d3c_proposer_release_watchdog.py"
WATCHDOG_PROPOSER_DIR = "/home/dowling/r1_tracks/d3c_proposer_20261215a/proposer"
WATCHDOG_TOKEN_TASL7 = WATCHDOG_PROPOSER_DIR + "/release-token.txt"
RELEASE_TOKEN_TASL2 = str(R / "runtime/d3c-proposer-release-token.launch08.txt")
WATCHDOG_BIND = "100.106.74.51"
WATCHDOG_PORT = 8097
WATCHDOG_ARGV = [
    "python3", WATCHDOG_PATH_TASL7, "--proposer-dir", WATCHDOG_PROPOSER_DIR,
    "--lease", "/home/dowling/r1_locks/gpu0.lock", "--bind", WATCHDOG_BIND,
    "--port", str(WATCHDOG_PORT), "--token-file", WATCHDOG_TOKEN_TASL7,
]


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def mapping_sha(m):
    return hashlib.sha256(json.dumps(m, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def dump(path, obj, indent=1):
    path.write_text(json.dumps(obj, indent=indent, sort_keys=True) + "\n")


def git(repo, *args):
    return subprocess.check_output(["git", "-C", str(repo), *args], text=True).strip()


ap = argparse.ArgumentParser()
ap.add_argument("--root", default=str(R))
ap.add_argument("--prep-root", default=str(PREP))
ap.add_argument("--final-fixture", required=True)
ap.add_argument("--matched-suite", required=True)
ap.add_argument("--note", default=str(NOTE))
ap.add_argument("--watchdog", required=True)
a = ap.parse_args()
R = Path(a.root)
C = R / "launch-binding/launch08"
C07 = R / "launch-binding/launch07"
PREP = Path(a.prep_root)
PAPER = R / "launch-08/paper"
HARNESS = R / "launch-08/harness"
ATT = R / "attempts/d3c-smoke-20261213b"
OUT_ROOT = ATT / "launch-08"
NOTE = Path(a.note)
RELEASE_TOKEN_TASL2 = str(R / "runtime/d3c-proposer-release-token.launch08.txt")
C.mkdir(parents=True, exist_ok=True)
assert sha(NOTE) == NOTE_SHA
assert git(PAPER, "rev-parse", "HEAD") == LAUNCH_COMMIT
assert git(PAPER, "rev-parse", "HEAD^{tree}") == PAPER_TREE
assert git(HARNESS, "rev-parse", "HEAD") == HARNESS_COMMIT
assert git(HARNESS, "rev-parse", "HEAD^{tree}") == HARNESS_TREE
for repo in (PAPER, HARNESS):
    assert not git(repo, "status", "--porcelain"), repo
assert sha(PAPER / "r1/c3/d3c_smoke.py") == DRIVER_SHA
assert sha(PAPER / "r1/c3/d3c_runner.py") == RUNNER_SHA
launcher_src = PAPER / "docs/r1/reports/20261214-10-consolidated/evidence/d3c_sidecar_launcher.py"
assert sha(launcher_src) == SIDECAR_NEW
shutil.copy2(launcher_src, C / "d3c_sidecar_launcher.py")
assert sha(C / "d3c_sidecar_launcher.py") == SIDECAR_NEW
watchdog_src = Path(a.watchdog)
assert sha(watchdog_src) == WATCHDOG_SHA, sha(watchdog_src)
shutil.copy2(watchdog_src, C / "d3c_proposer_release_watchdog.py")
assert sha(C / "d3c_proposer_release_watchdog.py") == WATCHDOG_SHA

# receipts and static inputs
shutil.copy2(Path(a.final_fixture), C / "final-fixture-receipt.json")
shutil.copy2(Path(a.matched_suite), C / "matched-suite.json")
shutil.copy2(C07 / "snapshot-policy.json", C / "snapshot-policy.json")
FINAL_SHA = sha(C / "final-fixture-receipt.json")
SUITE_SHA = sha(C / "matched-suite.json")
SNAP_SHA = sha(C / "snapshot-policy.json")

# prior attempts v8 (rows 1..6 from v7, row 7 = launch-07 STOP)
prior = json.loads((C07 / "prior-attempts-v7.json").read_text())
assert len(prior["attempts"]) == 6 and prior["current_attempt"] == 7
for row in prior["attempts"]:
    p = Path(row["root"]) / "SHA256SUMS"
    assert sha(p) == row["seal_sha256"], row["attempt"]
seal7 = sha(ATT / "launch-07/SHA256SUMS")
assert seal7 == LAUNCH07_SEAL, seal7
assert sha(ATT / "launch-07/STOP.json") == LAUNCH07_STOP
prior["current_attempt"] = 8
prior["attempts"].append({
    "attempt": 7, "gpu_model": "NVIDIA GeForce RTX 4090", "launch_id": "d3c-smoke-20261213b",
    "paper_commit": LAUNCH07_PAPER, "root": str(ATT / "launch-07"), "seal_sha256": seal7,
    "worker_gpu_uuid": "GPU-4d623e76-7587-ee15-a633-46f60d220d94", "worker_host": "TASL-2"})
dump(C / "prior-attempts-v8.json", prior, indent=2)
PRIOR_SHA = sha(C / "prior-attempts-v8.json")

# draft proposer attestation copies (last TASL-7 attestation from launch-07; no proposer started)
RT_DIR = R / "runtime"
att7 = RT_DIR / "proposer_attestation.launch07.json"
id7 = RT_DIR / "proposer_identity.launch07.json"
assert sha(att7) == ATT7_SHA
assert sha(id7) == ID7_SHA
att8 = RT_DIR / "proposer_attestation.launch08.draft.json"
id8 = RT_DIR / "proposer_identity.launch08.draft.json"
shutil.copy2(att7, att8)
shutil.copy2(id7, id8)

# runtime-08
rt = json.loads((C07 / "runtime-07.json").read_text())
for key in ("a5_host_config", "a5_manifest_path", "arms_record_path", "constants_path",
            "fixture_e1_record_path", "harness_root", "timeout_basis_path"):
    rt[key] = rt[key].replace(f"{R}/launch-07/", f"{R}/launch-08/")
assert all(str(v) for v in (rt["a5_host_config"], rt["harness_root"], rt["fixture_e1_record_path"]))
rt["paper_file_pins"] = {k: sha(PAPER / k) for k in rt["paper_file_pins"]}
rt["harness_file_pins"] = {k: sha(HARNESS / k) for k in rt["harness_file_pins"]}
assert rt["paper_file_pins"]["r1/c3/d3c_smoke.py"] == DRIVER_SHA
assert rt["paper_file_pins"]["r1/c3/d3c_runner.py"] == RUNNER_SHA
rt["sidecar_runtime_path"] = str(C / "d3c_sidecar_launcher.py")
owner = hashlib.sha256(b"d3c-compute/20261213-10/launch-08-owner").hexdigest()
rt["sidecar_command"] = [
    "/home/dowling/r1_trackp/venvs/trackp-gpu/bin/python3", "-I", "-B",
    str(C / "d3c_sidecar_launcher.py"),
    "--launch", str(C / "launch-08.json"),
    "--runtime", str(C / "runtime-08.json"),
    "--paper", str(PAPER),
    "--record", str(R / "runtime/intents/d3c-smoke-20261213b-launch-08.json"),
    "--owner", owner,
    "--port", "8765",
]
scope_dir = R / "runtime/launch08-scope"
worker_cgroup = (scope_dir / "worker_cgroup.txt").read_text().strip()
driver_cgroup = (scope_dir / "driver_cgroup.txt").read_text().strip()
pane_pid = int((scope_dir / "driver_pane_pid.txt").read_text().strip())
rt["worker_cgroup_parent"] = worker_cgroup
rt["own_pids"] = [pane_pid]
rt["worker_scope"] = {
    "child_cgroup_creation": "verified: mkdir in the delegated scope succeeded",
    "create_argv": ["systemd-run", "--user", "--scope", "--collect", "--unit",
                    "d3c-smoke-worker-launch08-20261215a", "-p", "Delegate=yes",
                    "-p", "MemoryMax=8G", "-p", "MemorySwapMax=0", "sleep", "86400"],
    "delegated": True,
    "driver_and_sidecar_outside": True,
    "memory_max_bytes": 8589934592,
    "memory_swap_max": "0",
    "unit": "d3c-smoke-worker-launch08-20261215a",
    "driver_scope": {
        "unit": "d3c-smoke-launch08-driver-20261215a",
        "cgroup": driver_cgroup,
        "create_argv": ["systemd-run", "--user", "--scope", "--collect", "--unit",
                        "d3c-smoke-launch08-driver-20261215a", "-p", "Delegate=yes", "--",
                        "bash", "-c", "tmux -L d3c-l08 new-session -d -s main; sleep 86400"],
        "pane_pid": pane_pid,
        "common_writable_ancestor": "app.slice",
        "placement_note": "driver scope and worker scope are siblings under app.slice; the run cgroup's common ancestor is the user-writable app.slice (why the join succeeds). Driver+sidecar remain outside the 8 GiB worker cgroup.",
    },
}
rt["proposer_attestation_path"] = str(att8)
rt["proposer_attestation_sha256"] = sha(att8)
rt["proposer_identity_path"] = str(id8)
rt["proposer_identity_sha256"] = sha(id8)
rt["proposer_release_watchdog"] = {
    "schema": "d3c_proposer_release_watchdog_binding/v1",
    "path": WATCHDOG_PATH_TASL7,
    "sha256": WATCHDOG_SHA,
    "argv": WATCHDOG_ARGV,
    "bind": WATCHDOG_BIND,
    "port": WATCHDOG_PORT,
    "health_url": f"http://{WATCHDOG_BIND}:{WATCHDOG_PORT}/health",
    "release_url": f"http://{WATCHDOG_BIND}:{WATCHDOG_PORT}/release",
    "token_file": WATCHDOG_TOKEN_TASL7,
    "token_in_bound_files": False,
}
dump(C / "runtime-08.json", rt)
RT_SHA = sha(C / "runtime-08.json")
PAPER_PINS_SHA = mapping_sha(rt["paper_file_pins"])
HARNESS_PINS_SHA = mapping_sha(rt["harness_file_pins"])

# launch-08
lp = json.loads((C07 / "launch-07.json").read_text())
lp["attempt"] = 8
lp["paper_commit"] = LAUNCH_COMMIT
lp["harness_commit"] = HARNESS_COMMIT
lp["pins"]["sidecar"] = SIDECAR_NEW
lp["notes"]["smoke_runtime_sha256"] = RT_SHA
lp["notes"]["launch_id_and_fresh_attempt_root"] = f"d3c-smoke-20261213b:{OUT_ROOT}"
lp["notes"]["independent_review_commit"] = REVIEW
lp["notes"]["driver_interpreter"] = "/home/dowling/r1_trackp/venvs/trackp-gpu/bin/python3"
dump(C / "launch-08.json", lp)
LAUNCH_SHA = sha(C / "launch-08.json")

# launch-fixture receipt built offline at launch-08 from launch-08/runtime-08
lf_out = C / "launch-fixture-receipt.json"
assert not lf_out.exists()
env = dict(os.environ)
env.update(AR_HARNESS_ROOT=str(HARNESS), PYTHONPATH=str(PAPER), PYTHONDONTWRITEBYTECODE="1")
subprocess.check_call([
    "/home/dowling/r1_tracks/d3c_smoke_20261213b/envs/torch312-np244/bin/python",
    "-m", "r1.c3.d3c_smoke", "--build-launch-fixture",
    "--launch", str(C / "launch-08.json"),
    "--runtime", str(C / "runtime-08.json"),
    "--output", str(lf_out),
], cwd=str(PAPER), env=env)
LFIX_SHA = sha(lf_out)

# addendum I draft
payload = {
    "schema": "r1_d3c_launch_binding/v1",
    "note_sha256": NOTE_SHA,
    "launch_spec_sha256": LAUNCH_SHA,
    "independent_review_commit": REVIEW,
    "launch_id_and_fresh_attempt_root": f"d3c-smoke-20261213b:{OUT_ROOT}",
    "driver_sha256": DRIVER_SHA,
    "final_fixture_receipt_path": str(C / "final-fixture-receipt.json"),
    "final_fixture_receipt_sha256": FINAL_SHA,
    "matched_suite_receipt_path": str(C / "matched-suite.json"),
    "matched_suite_receipt_sha256": SUITE_SHA,
    "launch_fixture_receipt_path": str(C / "launch-fixture-receipt.json"),
    "launch_fixture_receipt_sha256": LFIX_SHA,
    "prior_attempts_path": str(C / "prior-attempts-v8.json"),
    "prior_attempts_sha256": PRIOR_SHA,
    "paper_file_pins_sha256": PAPER_PINS_SHA,
    "harness_file_pins_sha256": HARNESS_PINS_SHA,
    "snapshot_policy_path": str(C / "snapshot-policy.json"),
    "snapshot_policy_sha256": SNAP_SHA,
    "pin_supersessions": {
        "sidecar": [
            {"from_sha256": SIDECAR_OLD, "to_sha256": SIDECAR_MID, "plan_row": ROW_SIDE_OLD},
            {"from_sha256": SIDECAR_MID, "to_sha256": SIDECAR_NEW, "plan_row": ROW_NEW},
        ],
        "harness_commit": [
            {"from_sha256": HARNESS_BASE, "to_sha256": HARNESS_COMMIT, "plan_row": ROW_NEW},
        ],
    },
}
addendum = f"""# D.3c launch-binding addendum r10 — `d3c-smoke-20261213b` attempt 8, launch-08 (draft for Gate B)

**Task.** `compute/20261213-10`. **Stage.** `d3c_smoke`, engineering only.
**Signed note.** `D3C_SMOKE_AUTHORIZATION_20261213.md`, sha256 `{NOTE_SHA}`.
**Launch commit.** `{LAUNCH_COMMIT}`; harness `{HARNESS_COMMIT}`.
**Independent review.** `review-20261213-d3c-combined-claude` @ `{REVIEW}` (foreign-share tier-E ACCEPT `4e023faf`; conditions FS-1/FS-2/FS-3; driver `{DRIVER_SHA}`, launcher `{SIDECAR_NEW}`, watchdog `{WATCHDOG_SHA}`).
**Supersedes.** `D3C_SMOKE_LAUNCH_ADDENDUM_20261214H.md` (sha256 `{H_SEAL}`). The signed note, launch id, hardware class, A2/A3/A5 pins, dataset, start_code, worker_runtime and attempt-1..7 seals are unchanged.
**Status.** Draft for Gate B; not published. No worker lease, sidecar, campaign, proposer start, watchdog start or protected read is part of this preparation. `runtime-08.json` still carries the last TASL-7 proposer attestation (`{ATT7_SHA[:8]}…`, observed `2026-12-14T21:38:13Z`, copied as `proposer_attestation.launch08.draft.json`) only so the static/dry-walk checks can run; per the coordinator card the fresh proposer and watchdog start only after Gate B, so a fresh attestation/identity/adapter argv and the matching runtime-08/launch-08/addendum I re-bind are required before publication and launch. The draft attestation is valid until `2026-12-15T21:38:13Z`.

**Basis of this retry.** `launch-07` stopped at `2026-12-14T22:28:23Z` when the co-tenancy monitor saw a transient foreign compute process during A0/`mlgym_fmnist`/s79001 run `s012` (`count=1`, `memory_mib=890`; `STOP.json` `{LAUNCH07_STOP[:8]}…`, seal `{LAUNCH07_SEAL[:8]}…`). 0/8 campaigns completed; the partial A0 campaign had 13 ok worker runs (s000–s012) and 12 ledger rows. Engineering only, no outcome; no OOM in our scopes; proposer released `2026-12-14T22:55:23Z`. All earlier attempts 1..6 remain bound in `prior-attempts-v8.json`; attempt 7 is added with its paper commit `{LAUNCH07_PAPER}` and preserved seal.

**Foreign-share rule fix (driver `{DRIVER_SHA}` at `{LAUNCH_COMMIT}`).** A mid-run foreign compute process is now recorded (sample index/time, count, memory, unknown-memory count), the run and campaign are marked `card_to_itself = false`, and the campaign continues. STOP remains for the signed/R1-CARD-SHARE infrastructure losses (foreign process together with timeout/OOM, kill, reset, lost connection) and for 3 failed monitor samples; the admission rule stays zero foreign processes at admission and at each campaign end. This withdraws `R1-D3C-MONITOR-RETRY`'s stop-on-any-foreign-process rule, as recorded in published PLAN §10 15 Dec (a) `{ROW_DRIVER}`. Driver supersession chain: `d44cb10f…` → `83d68cce…` (`R1-D3C-DRIVER-SUPERSESSION`) → `95aeb575…` (`R1-D3C-PIN-SUPERSESSION-2`) → `c03b6dd9…` (`R1-D3C-ROUTE1-SUPERSESSION`) → `a2228957…` (`R1-D3C-MONITOR-RETRY`) → `{DRIVER_SHA}` (`{ROW_DRIVER}`). Harness, sidecar launcher, runner and all other pins are unchanged from launch-07.

**Proposer auto-release watchdog (FS-2).** As immutable TASL-7 launch machinery, bound in `runtime-08.json` under `proposer_release_watchdog` and staged at `launch-binding/launch08/d3c_proposer_release_watchdog.py` (copied to `{WATCHDOG_PATH_TASL7}` before the G8-1 rebind): sha256 `{WATCHDOG_SHA}`; argv `{json.dumps(WATCHDOG_ARGV)}`; it binds `{WATCHDOG_BIND}:{WATCHDOG_PORT}` and serves `GET /health` at `http://{WATCHDOG_BIND}:{WATCHDOG_PORT}/health` and token-protected `POST /release` at `http://{WATCHDOG_BIND}:{WATCHDOG_PORT}/release`. `run-launch-08.sh` installs an `EXIT` trap plus `INT`/`TERM`/`HUP` traps that POST `/release` with the `X-D3C-Release-Token` header on any driver exit and preserve the driver's exit code; the token value is never written into any bound file (TASL-7 token file `{WATCHDOG_TOKEN_TASL7}`, host copy for the wrapper `{RELEASE_TOKEN_TASL2}`, both mode 0600, created only at G8-1). Draft Gate A verifies the bound hash, argv and wrapper trap statically; the final Gate A after G8-1 shows the watchdog armed via its `GET /health`.

**Pin supersession chains (Gate B rule).** `pin_supersessions` records the chains starting at the signed note values:
`sidecar`: `{SIDECAR_OLD}` → `{SIDECAR_MID}` (row `{ROW_SIDE_OLD}`) → `{SIDECAR_NEW}` (row `{ROW_NEW}`);
`harness_commit`: `{HARNESS_BASE}` → `{HARNESS_COMMIT}` (row `{ROW_NEW}`).
Both chains are unchanged from addendum H and end at the launch spec values.

**Preparation receipts at the launch commit.** Fresh clean checkouts at `{LAUNCH_COMMIT}` (tree `{PAPER_TREE}`) and `{HARNESS_COMMIT}` (tree `{HARNESS_TREE}`) on TASL-2. Final-fixture receipt regenerated by `tools/d3c_final_fixture_receipt.py --launch-spec` at `{LAUNCH_COMMIT}` on harness `{HARNESS_COMMIT}` (sha256 `{FINAL_SHA}`); launch-fixture receipt rebuilt offline from the launch spec/runtime (sha256 `{LFIX_SHA}`); matched full-suite receipt from paper base `{BASE_COMMIT}` / tip `{LAUNCH_COMMIT}` has 0 new FAILED/ERROR ids after the documented FS-1 one-id flake exclusion and the missing base M9 race ID (sha256 `{SUITE_SHA}`); focused lanes passed with zero skips. The checkouts `launch-08/paper` and `launch-08/harness` are clean and detached at those commits. No worker lease, GPU worker, sidecar start, campaign or protected read was used.

**History.** `launch-01` (`f65d58a1…`, seal `a1f287e1…`), `launch-02` (`5a3cadd6…`, seal `9b26a1f3…`), `launch-03` (`6c86e2f7…`, seal `19b6a505…`) on `e277cf48…`; `launch-04c` (`a22eb8f5…`, seal `5408cb73…`) and `launch-05` (`b9fa746f…`, seal `9e39a4d9…`) on `c2bdf9aa…`; `launch-06` (`dc68f287…`, seal `4445c19b…`) on `d50ef40e…`; `launch-07` (`{LAUNCH07_STOP[:8]}…`, seal `{LAUNCH07_SEAL[:8]}…`) on `{LAUNCH07_PAPER}` are bound in `prior-attempts-v8.json`. The `launch-04` and `launch-04b` preparations stopped before any attempt root was created and are not prior attempts.

**Final binding.** The launch spec is `{LAUNCH_SHA}` (attempt 8, root `launch-08`); the runtime is `{RT_SHA}`. The sidecar command names `launch-08.json`, `runtime-08.json`, the fresh `…-launch-08.json` intent, the clean `launch-08/paper` at `{LAUNCH_COMMIT}`, the accepted launcher `{SIDECAR_NEW}` and a fresh ownership token. The fixed pins are `paper_file_pins_sha256` `{PAPER_PINS_SHA}` and `harness_file_pins_sha256` `{HARNESS_PINS_SHA}`.

```json
{json.dumps(payload, indent=1, sort_keys=True)}
```
"""
(C / "ADDENDUM_D3C_20261215I.md").write_text(addendum)
ADD_SHA = sha(C / "ADDENDUM_D3C_20261215I.md")

# run-launch-08.sh
run = r"""#!/usr/bin/env bash
# compute/20261213-10 phase 8 - D.3c engineering smoke attempt 8 (launch-08), after "D.3c launch-08 go".
# Stable remote name: d3c-smoke-launch-08-20261215a. One invocation, no retry.
# On ANY driver exit or termination signal the EXIT/signal trap POSTs /release to the bound
# TASL-7 proposer watchdog (X-D3C-Release-Token), preserving the driver exit code.
set -uo pipefail
R=@R@
PAPER=$R/launch-08/paper
HARNESS=$R/launch-08/harness
PY=/home/dowling/r1_trackp/venvs/trackp-gpu/bin/python3
C=$R/launch-binding/launch08
ATT=$R/attempts/d3c-smoke-20261213b
OUT=$ATT/launch-08
LOG=$ATT/launch-08.driver.log
NOTE=$R/launch-binding/from-main-D3C_SMOKE_AUTHORIZATION_20261213.md
ADD=${ADD:-$C/ADDENDUM_D3C_20261215I.md}
NOTE_SHA=@NOTE_SHA@
LAUNCH=$C/launch-08.json
RUNTIME=$C/runtime-08.json
LAUNCH_SHA=@LAUNCH_SHA@
RUNTIME_SHA=@RT_SHA@
WATCHDOG_SHA=@WATCHDOG_SHA@
RELEASE_URL=@RELEASE_URL@
TOKEN_FILE=@TOKEN_TASL2@
release_proposer() {
  mkdir -p "$ATT" || true
  python3 - "$RELEASE_URL" "$TOKEN_FILE" "$ATT/launch-08.release-response.json" "$ATT/launch-08.release.log" <<'PY' || true
import json, sys, time, urllib.request
url, token_file, out, log = sys.argv[1:5]
def record(payload, line):
    open(out, "w").write(json.dumps(payload, sort_keys=True) + "\n")
    with open(log, "a") as fh:
        fh.write(line + "\n")
try:
    token = open(token_file, encoding="utf-8").read().strip()
except OSError as exc:
    record({"status": "FAILED", "error": f"token_file: {type(exc).__name__}: {exc}"},
           f"release error=token_file {type(exc).__name__} ts={time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}")
    raise SystemExit(1)
if not token:
    record({"status": "FAILED", "error": "empty release token"},
           f"release error=empty_token ts={time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}")
    raise SystemExit(1)
req = urllib.request.Request(url, data=b"{}", method="POST",
                             headers={"Content-Type": "application/json",
                                      "X-D3C-Release-Token": token})
try:
    with urllib.request.urlopen(req, timeout=40) as response:
        payload = response.read().decode("utf-8")
        code = response.status
    parsed = json.loads(payload)
except Exception as exc:
    record({"status": "FAILED", "error": f"{type(exc).__name__}: {exc}"},
           f"release error={type(exc).__name__} ts={time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}")
    raise SystemExit(1)
record(parsed, f"release http={code} status={parsed.get('status')} ts={time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}")
raise SystemExit(0 if code == 200 and parsed.get("status") == "RELEASED" else 1)
PY
}
on_exit() {
  local rc=$?
  trap - EXIT INT TERM HUP
  echo "[$(date -u +%FT%TZ)] wrapper exit rc=$rc; POST /release to proposer watchdog"
  release_proposer
  echo "[$(date -u +%FT%TZ)] release call finished; preserving driver rc=$rc"
  exit "$rc"
}
trap on_exit EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
trap 'exit 129' HUP
: "${ADD_SHA:?set ADD_SHA to the published addendum I sha256}"
mkdir -p "$ATT"
exec > >(tee -a "$LOG") 2>&1
echo "[$(date -u +%FT%TZ)] remote-name=d3c-smoke-launch-08-20261215a task=compute/20261213-10 phase=8 host=TASL-2 attempt=launch-08"
echo "[$(date -u +%FT%TZ)] interpreter=$PY"
sha256sum "$NOTE" "$ADD" "$LAUNCH" "$RUNTIME" || exit 2
[ "$(sha256sum "$NOTE" | cut -d' ' -f1)" = "$NOTE_SHA" ] || { echo "STOP: note hash" >&2; exit 2; }
[ "$(sha256sum "$ADD" | cut -d' ' -f1)" = "$ADD_SHA" ] || { echo "STOP: addendum hash" >&2; exit 2; }
[ "$(sha256sum "$LAUNCH" | cut -d' ' -f1)" = "$LAUNCH_SHA" ] || { echo "STOP: launch-08 hash" >&2; exit 2; }
[ "$(sha256sum "$RUNTIME" | cut -d' ' -f1)" = "$RUNTIME_SHA" ] || { echo "STOP: runtime-08 hash" >&2; exit 2; }
if [ -e "$OUT" ] || [ -L "$OUT" ]; then echo "[$(date -u +%FT%TZ)] STOP: attempt root exists" >&2; exit 2; fi
cd "$PAPER" || exit 2
AR_HARNESS_ROOT="$HARNESS" PYTHONPATH="$PAPER" PYTHONDONTWRITEBYTECODE=1 COPYFILE_DISABLE=1 \
  "$PY" -m r1.c3.d3c_smoke \
    --note "$NOTE" --note-sha256 "$NOTE_SHA" \
    --binding "$ADD" --binding-sha256 "$ADD_SHA" \
    --launch "$LAUNCH" --runtime "$RUNTIME" \
    --out-root "$OUT"
RC=$?
echo "$RC" > "$ATT/launch-08.exit"
echo "[$(date -u +%FT%TZ)] driver rc=$RC"
exit $RC
"""
for k, v in {
    "@R@": str(R), "@NOTE_SHA@": NOTE_SHA, "@LAUNCH_SHA@": LAUNCH_SHA,
    "@RT_SHA@": RT_SHA, "@WATCHDOG_SHA@": WATCHDOG_SHA,
    "@RELEASE_URL@": f"http://{WATCHDOG_BIND}:{WATCHDOG_PORT}/release",
    "@TOKEN_TASL2@": RELEASE_TOKEN_TASL2,
}.items():
    run = run.replace(k, v)
(C / "run-launch-08.sh").write_text(run)
(C / "run-launch-08.sh").chmod(0o755)

# static walk
walk = r"""#!/usr/bin/env python3
import hashlib, json, sys
from pathlib import Path
R = Path("@R@")
PAPER = R / "launch-08/paper"
C = R / "launch-binding/launch08"
NOTE = R / "launch-binding/from-main-D3C_SMOKE_AUTHORIZATION_20261213.md"
NOTE_SHA = "@NOTE_SHA@"
ADD = C / "ADDENDUM_D3C_20261215I.md"
ADD_SHA = "@ADD_SHA@"
LAUNCH = C / "launch-08.json"; RUNTIME = C / "runtime-08.json"
EXPECT_LAUNCH = "@LAUNCH_SHA@"; EXPECT_RUNTIME = "@RT_SHA@"
WATCHDOG_SHA = "@WATCHDOG_SHA@"
assert hashlib.sha256(ADD.read_bytes()).hexdigest() == ADD_SHA
assert hashlib.sha256(LAUNCH.read_bytes()).hexdigest() == EXPECT_LAUNCH
assert hashlib.sha256(RUNTIME.read_bytes()).hexdigest() == EXPECT_RUNTIME
sys.path.insert(0, str(PAPER))
from r1.c3 import d3c_smoke as S
from r1.c3 import d3c_runner as Run
note, note_sha = S.load_signed_note(NOTE, NOTE_SHA)
binding = S.load_launch_binding(ADD, ADD_SHA, note_sha)
launch_raw = LAUNCH.read_bytes(); launch_sha = hashlib.sha256(launch_raw).hexdigest()
spec = Run.LaunchSpec.from_launch(json.loads(launch_raw))
runtime, runtime_sha = S.load_runtime(RUNTIME, spec.notes["smoke_runtime_sha256"])
assert spec.notes["independent_review_commit"] == binding["independent_review_commit"]
assert binding["driver_sha256"] == S.sha256_file(Path(S.__file__))
S._check_pin_supersessions(S._pin_supersessions(binding["pin_supersessions"]), spec)
assert S._mapping_sha(runtime["paper_file_pins"]) == binding["paper_file_pins_sha256"]
assert S._mapping_sha(runtime["harness_file_pins"]) == binding["harness_file_pins_sha256"]
repo = Path(S.__file__).resolve().parents[2]
for rel, digest in runtime["paper_file_pins"].items(): S._check_file_pin(repo / rel, digest, f"paper pin {rel}")
for rel, digest in runtime["harness_file_pins"].items(): S._check_file_pin(Path(runtime["harness_root"]) / rel, digest, f"harness pin {rel}")
S._validate_final_fixture_receipt(binding, spec)
S._validate_matched_suite_receipt(binding, note, spec, harness_root=Path(runtime["harness_root"]))
S._validate_launch_fixture_receipt(binding, runtime, spec)
pre = Run.check_preconditions(spec)
out_root = spec.notes["launch_id_and_fresh_attempt_root"].split(":", 1)[1]
out = S._validate_attempt_root_binding(spec, binding, out_root)
prior = S._validate_prior_attempts(binding, spec, out, note=note, harness_root=Path(runtime["harness_root"]))
wd = runtime["proposer_release_watchdog"]
assert wd["schema"] == "d3c_proposer_release_watchdog_binding/v1"
assert wd["sha256"] == WATCHDOG_SHA
assert wd["path"] == "/home/dowling/r1_tracks/d3c_proposer_20261215a/runtime/d3c_proposer_release_watchdog.py"
assert wd["argv"] == ["python3", wd["path"], "--proposer-dir", "/home/dowling/r1_tracks/d3c_proposer_20261215a/proposer", "--lease", "/home/dowling/r1_locks/gpu0.lock", "--bind", "100.106.74.51", "--port", "8097", "--token-file", "/home/dowling/r1_tracks/d3c_proposer_20261215a/proposer/release-token.txt"]
assert wd["health_url"] == "http://100.106.74.51:8097/health"
assert wd["release_url"] == "http://100.106.74.51:8097/release"
assert wd["token_file"] == "/home/dowling/r1_tracks/d3c_proposer_20261215a/proposer/release-token.txt"
assert wd["token_in_bound_files"] is False
assert hashlib.sha256((C / "d3c_proposer_release_watchdog.py").read_bytes()).hexdigest() == WATCHDOG_SHA
wrapper = (C / "run-launch-08.sh").read_text()
for token in ("trap on_exit EXIT", "trap 'exit 130' INT", "trap 'exit 143' TERM", "trap 'exit 129' HUP",
              "X-D3C-Release-Token", "/release", 'exit "$rc"', "addendum I sha256"):
    assert token in wrapper, token
print("PASS bindings, file pins, receipts, launch fixture, preconditions, prior attempts")
print("PASS check_preconditions:", pre["verdict"], "campaigns", pre["campaigns"])
print("PASS _validate_prior_attempts (retry validator):", [r.get("attempt") for r in prior.get("attempts", [])])
print("PASS proposer_release_watchdog binding + sha256 + argv + wrapper EXIT/signal trap")
print("OUT_ROOT_ABSENT", not out.exists() and not out.is_symlink())
"""
for k, v in {
    "@R@": str(R), "@NOTE_SHA@": NOTE_SHA, "@ADD_SHA@": ADD_SHA,
    "@LAUNCH_SHA@": LAUNCH_SHA, "@RT_SHA@": RT_SHA, "@WATCHDOG_SHA@": WATCHDOG_SHA,
}.items():
    walk = walk.replace(k, v)
(C / "static_walk_08.py").write_text(walk)
(C / "static_walk_08.py").chmod(0o755)

# driver dry walk (draft: no live proposer/watchdog by card; final G8-1 sets D3C_GATE_A_LIVE=1)
live = r"""#!/usr/bin/env python3
import hashlib, json, os, subprocess, sys
from pathlib import Path
R = Path("@R@")
PAPER = R / "launch-08/paper"
C = R / "launch-binding/launch08"
NOTE = R / "launch-binding/from-main-D3C_SMOKE_AUTHORIZATION_20261213.md"
NOTE_SHA = "@NOTE_SHA@"
ADD = C / "ADDENDUM_D3C_20261215I.md"
ADD_SHA = "@ADD_SHA@"
LAUNCH = C / "launch-08.json"; RUNTIME = C / "runtime-08.json"
EXPECT_LAUNCH = "@LAUNCH_SHA@"; EXPECT_RUNTIME = "@RT_SHA@"
LIVE = os.environ.get("D3C_GATE_A_LIVE") == "1"
assert hashlib.sha256(ADD.read_bytes()).hexdigest() == ADD_SHA
assert hashlib.sha256(LAUNCH.read_bytes()).hexdigest() == EXPECT_LAUNCH
assert hashlib.sha256(RUNTIME.read_bytes()).hexdigest() == EXPECT_RUNTIME
sys.path.insert(0, str(PAPER))
from r1.c3 import d3c_smoke as S
from r1.c3 import d3c_runner as Run
note, note_sha = S.load_signed_note(NOTE, NOTE_SHA)
binding = S.load_launch_binding(ADD, ADD_SHA, note_sha)
launch_raw = LAUNCH.read_bytes(); launch_sha = hashlib.sha256(launch_raw).hexdigest()
spec = Run.LaunchSpec.from_launch(json.loads(launch_raw))
runtime, runtime_sha = S.load_runtime(RUNTIME, spec.notes["smoke_runtime_sha256"])
focused = S.validate_bindings(note, spec, runtime, launch_spec_sha256=launch_sha,
                              runtime_sha256=runtime_sha, binding=binding)
S.validate_runtime_files(spec, runtime)
launch_fixture = S._validate_launch_fixture_receipt(binding, runtime, spec)
pre = Run.check_preconditions(spec)
out_root = spec.notes["launch_id_and_fresh_attempt_root"].split(":", 1)[1]
out = S._validate_attempt_root_binding(spec, binding, out_root)
prior = S._validate_prior_attempts(binding, spec, out, note=note, harness_root=Path(runtime["harness_root"]))
repo = Path(S.__file__).resolve().parents[2]
S._validate_live_checkout(repo, spec)
S._validate_harness_checkout(runtime, spec)
wd = runtime["proposer_release_watchdog"]
assert wd["sha256"] == "@WATCHDOG_SHA@"
assert hashlib.sha256((C / "d3c_proposer_release_watchdog.py").read_bytes()).hexdigest() == wd["sha256"]
wrapper = (C / "run-launch-08.sh").read_text()
for token in ("trap on_exit EXIT", "trap 'exit 130' INT", "trap 'exit 143' TERM", "trap 'exit 129' HUP",
              "X-D3C-Release-Token", "/release", 'exit "$rc"'):
    assert token in wrapper, token
cg = Path(runtime["worker_cgroup_parent"])
assert cg.is_dir() and not cg.is_symlink(), cg
memory_max = (cg / "memory.max").read_text().strip()
swap_max = (cg / "memory.swap.max").read_text().strip()
assert memory_max == "8589934592" and swap_max == "0", (memory_max, swap_max)
affinity = sorted(os.sched_getaffinity(0))
assert set(runtime["worker_cpu_list"]) <= set(affinity)
for pid in runtime["own_pids"]:
    assert Path(f"/proc/{pid}").stat().st_uid == os.geteuid()
pane_cg = next(l.strip().split("::",1)[1] for l in Path("/proc/self/cgroup").read_text().splitlines() if l.startswith("0::"))
assert pane_cg == runtime["worker_scope"]["driver_scope"]["cgroup"].removeprefix("/sys/fs/cgroup"), pane_cg
live_proposer = None
if LIVE:
    live_proposer = S._validate_live_proposer(runtime, spec)
result = {"schema": "d3c_gate_a_dry08/v1", "pass": True, "launch_spec_sha256": launch_sha,
          "runtime_sha256": runtime_sha, "addendum_sha256": ADD_SHA,
          "driver_sha256": S.sha256_file(Path(S.__file__)),
          "watchdog_sha256": wd["sha256"], "watchdog_argv": wd["argv"],
          "watchdog_binding_static_pass": True, "wrapper_trap_static_pass": True,
          "check_preconditions": pre, "prior_attempts": [r.get("attempt") for r in prior.get("attempts", [])],
          "launch_fixture_call_index": launch_fixture["call_index"],
          "worker_cgroup_parent": str(cg), "memory_max": memory_max, "memory_swap_max": swap_max,
          "driver_cgroup": pane_cg, "own_pids": runtime["own_pids"],
          "proposer_attestation_sha256": runtime["proposer_attestation_sha256"],
          "live_proposer_checked": LIVE, "live_proposer": live_proposer,
          "live_proposer_note": ("Live proposer checked." if LIVE else "Card: fresh proposer and watchdog start only after Gate B; draft runtime-08 binds the last TASL-7 attestation (launch-07) for static checks. Fresh attestation + runtime/launch/addendum re-bind required before final Gate A."),
          "out_root": str(out), "out_root_absent": not out.exists() and not out.is_symlink()}
(C / "gate-a-dry-08.json").write_text(json.dumps(result, indent=1, sort_keys=True) + "\n")
print("PASS validate_bindings (incl. static proposer attestation)")
print("PASS validate_runtime_files")
print("PASS _validate_launch_fixture_receipt:", launch_fixture["call_index"])
print("PASS check_preconditions:", pre["verdict"], "campaigns", pre["campaigns"])
print("PASS _validate_prior_attempts (retry validator):", [r.get("attempt") for r in prior.get("attempts", [])])
print("PASS _validate_live_checkout")
print("PASS _validate_harness_checkout")
print("PASS static worker cgroup/own-pids:", json.dumps({"cgroup": str(cg), "memory_max": memory_max, "memory_swap_max": swap_max, "driver_cgroup": pane_cg, "own_pids": runtime["own_pids"]}, sort_keys=True))
print("PASS watchdog binding static + wrapper trap static")
print("LIVE_PROPOSER_CHECKED", LIVE)
print("OUT_ROOT_ABSENT", result["out_root_absent"])
"""
for k, v in {
    "@R@": str(R), "@NOTE_SHA@": NOTE_SHA, "@ADD_SHA@": ADD_SHA,
    "@LAUNCH_SHA@": LAUNCH_SHA, "@RT_SHA@": RT_SHA, "@WATCHDOG_SHA@": WATCHDOG_SHA,
}.items():
    live = live.replace(k, v)
(C / "gate_a_dry_08.py").write_text(live)
(C / "gate_a_dry_08.py").chmod(0o755)

# fork+join probe script
probe = r'''#!/usr/bin/env python3
"""launch-08 Gate A fork+join probe: child joins a run cgroup via the SAME join_cgroup_preexec path."""
import os, sys
from pathlib import Path
HARNESS = sys.argv[2]
sys.path.insert(0, HARNESS + "/src")
from autoresearch.trackg import isolation
W = Path(sys.argv[1])
def selfcg():
    for line in open("/proc/self/cgroup"):
        if line.startswith("0::"):
            return line.strip().split("::", 1)[1]
print("DRIVER_CGROUP", selfcg(), flush=True)
rc = isolation.RunCgroup.create(W, "probe-launch08")
r, w = os.pipe()
pid = os.fork()
if pid == 0:
    os.close(r)
    try:
        isolation.join_cgroup_preexec(rc)()
        msg = "CHILD_CGROUP " + selfcg()
    except OSError as exc:
        msg = "JOIN_ERR %r" % (exc,)
    os.write(w, msg.encode())
    os._exit(0)
os.close(w)
data = os.read(r, 4096).decode()
os.waitpid(pid, 0)
print(data.strip(), flush=True)
print("RUN_CGROUP", rc.path, flush=True)
print("RUN_PROCS", rc.procs(), flush=True)
child_cg = data.split("CHILD_CGROUP ", 1)[1].strip() if data.startswith("CHILD_CGROUP ") else ""
run_cg = str(rc.path).removeprefix("/sys/fs/cgroup")
ok = child_cg == run_cg
removed = rc.remove()
print("RUN_CGROUP_REMOVED", removed, flush=True)
print("PROBE", "PASS" if ok and removed else "FAIL", flush=True)
sys.exit(0 if ok and removed else 3)
'''
(C / "probe_join_08.py").write_text(probe)
(C / "probe_join_08.py").chmod(0o755)

# wrapper trap check (static + dynamic with a local dummy release server)
trapchk = r'''#!/usr/bin/env python3
import http.server, json, os, signal, stat, subprocess, sys, tempfile, threading, time
from pathlib import Path
C = Path("@C@")
ADD = C / "ADDENDUM_D3C_20261215I.md"
RUN = C / "run-launch-08.sh"
wrapper = RUN.read_text()
required = (
    "trap on_exit EXIT", "trap 'exit 130' INT", "trap 'exit 143' TERM", "trap 'exit 129' HUP",
    "local rc=$?", "exit \"$rc\"", "X-D3C-Release-Token", "$RELEASE_URL", "/release",
)
for token in required:
    assert token in wrapper, token
subprocess.check_call(["bash", "-n", str(RUN)])
tmp = Path(tempfile.mkdtemp(prefix="d3c-wrapper-trap-"))
token_value = "gate-a-dummy-release-token-not-secret"
(tmp / "token.txt").write_text(token_value + "\n")
(tmp / "token.txt").chmod(0o600)
received = []
class Handler(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    def log_message(self, *_a):
        return
    def do_POST(self):
        length = int(self.headers.get("Content-Length", "0"))
        body = self.rfile.read(length)
        received.append({"path": self.path, "token": self.headers.get("X-D3C-Release-Token"),
                         "body": body.decode("utf-8", errors="replace")})
        payload = (json.dumps({"status": "RELEASED"}) + "\n").encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)
server = http.server.HTTPServer(("127.0.0.1", 0), Handler)
port = server.server_address[1]
threading.Thread(target=server.serve_forever, daemon=True).start()
add_sha = __import__("hashlib").sha256(ADD.read_bytes()).hexdigest()

def test_copy(label, body):
    att = tmp / ("att-" + label)
    text = wrapper
    old_url = "@RELEASE_URL@"
    old_tok = "@TOKEN_TASL2@"
    old_att = "ATT=$R/attempts/d3c-smoke-20261213b"
    assert old_url in text and old_tok in text and old_att in text
    text = text.replace(old_url, f"http://127.0.0.1:{port}/release")
    text = text.replace(old_tok, str(tmp / "token.txt"))
    text = text.replace(old_att, f"ATT={att}")
    start = text.index('cd "$PAPER" || exit 2')
    end = text.index('exit $RC', start) + len('exit $RC')
    text = text[:start] + body + text[end:]
    path = tmp / ("run-" + label + ".sh")
    path.write_text(text)
    path.chmod(0o755)
    return path

env = dict(os.environ); env["ADD_SHA"] = add_sha
cases = []
# normal driver exits 0 and 7
for rc in (0, 7):
    path = test_copy(f"rc{rc}", f'RC="{rc}"\necho "$RC" > "$ATT/launch-08.exit"\nexit "$RC"')
    proc = subprocess.run(["bash", str(path)], env=env, capture_output=True, text=True, timeout=30)
    assert proc.returncode == rc, (rc, proc.returncode, proc.stdout, proc.stderr)
    cases.append({"case": f"exit_rc_{rc}", "returncode": proc.returncode})
# signal TERM -> trap releases and exits 143
path = test_copy("sigterm", 'while true; do sleep 0.1; done')
proc = subprocess.Popen(["bash", str(path)], env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
time.sleep(0.5)
proc.send_signal(signal.SIGTERM)
try:
    out, _ = proc.communicate(timeout=10)
except subprocess.TimeoutExpired:
    proc.kill(); out, _ = proc.communicate()
assert proc.returncode == 143, (proc.returncode, out)
cases.append({"case": "sigterm", "returncode": proc.returncode})
time.sleep(0.2)
assert len(received) == 3, received
assert all(row["path"] == "/release" and row["token"] == token_value for row in received), received
assert all(json.loads(row["body"]) == {} for row in received), received
result = {"schema": "d3c_gate_a_wrapper_trap/v1", "pass": True,
          "wrapper_sha256": __import__("hashlib").sha256(RUN.read_bytes()).hexdigest(),
          "static_tokens_verified": True, "bash_syntax_ok": True,
          "dynamic_cases": cases, "release_posts_received": len(received),
          "token_preserved_in_header": True, "driver_rc_preserved": True}
(C / "gate-a-wrapper-trap-08.json").write_text(json.dumps(result, indent=1, sort_keys=True) + "\n")
print("PASS wrapper trap static + bash -n + dummy dynamic (rc 0, rc 7, SIGTERM -> 143; 3 POST /release)")
'''
for k, v in {
    "@C@": str(C),
    "@RELEASE_URL@": f"http://{WATCHDOG_BIND}:{WATCHDOG_PORT}/release",
    "@TOKEN_TASL2@": RELEASE_TOKEN_TASL2,
}.items():
    trapchk = trapchk.replace(k, v)
(C / "wrapper_trap_check_08.py").write_text(trapchk)
(C / "wrapper_trap_check_08.py").chmod(0o755)

# watchdog check (static in draft; --live after G8-1 verifies GET /health and token file presence)
wdchk = r'''#!/usr/bin/env python3
import argparse, hashlib, json, os, stat, sys, urllib.request
from pathlib import Path
R = Path("@R@")
C = R / "launch-binding/launch08"
RT = C / "runtime-08.json"
WATCHDOG_SHA = "@WATCHDOG_SHA@"
TOKEN_TASL2 = Path("@TOKEN_TASL2@")
ap = argparse.ArgumentParser()
ap.add_argument("--live", action="store_true")
a = ap.parse_args()
rt = json.loads(RT.read_text())
wd = rt["proposer_release_watchdog"]
assert wd["schema"] == "d3c_proposer_release_watchdog_binding/v1"
assert wd["sha256"] == WATCHDOG_SHA
assert hashlib.sha256((C / "d3c_proposer_release_watchdog.py").read_bytes()).hexdigest() == WATCHDOG_SHA
assert wd["path"] == "/home/dowling/r1_tracks/d3c_proposer_20261215a/runtime/d3c_proposer_release_watchdog.py"
assert wd["argv"] == ["python3", wd["path"], "--proposer-dir", "/home/dowling/r1_tracks/d3c_proposer_20261215a/proposer", "--lease", "/home/dowling/r1_locks/gpu0.lock", "--bind", "100.106.74.51", "--port", "8097", "--token-file", "/home/dowling/r1_tracks/d3c_proposer_20261215a/proposer/release-token.txt"]
assert wd["health_url"] == "http://100.106.74.51:8097/health"
assert wd["release_url"] == "http://100.106.74.51:8097/release"
assert wd["token_file"] == "/home/dowling/r1_tracks/d3c_proposer_20261215a/proposer/release-token.txt"
assert wd["token_in_bound_files"] is False
health = None
if a.live:
    with urllib.request.urlopen(wd["health_url"], timeout=10) as response:
        health = json.loads(response.read().decode("utf-8"))
    assert health.get("status") == "ok", health
    assert health.get("proposer_dir") == "/home/dowling/r1_tracks/d3c_proposer_20261215a/proposer", health
    assert health.get("lease_path") == "/home/dowling/r1_locks/gpu0.lock", health
    assert isinstance(health.get("pid"), int) and health["pid"] > 0, health
    assert TOKEN_TASL2.is_file(), TOKEN_TASL2
    mode = stat.S_IMODE(TOKEN_TASL2.stat().st_mode)
    assert mode == 0o600, oct(mode)
    assert TOKEN_TASL2.read_text(encoding="utf-8").strip(), "empty token file"
    assert str(TOKEN_TASL2) not in (C / "runtime-08.json").read_text(), "token path unexpectedly in runtime"
result = {"schema": "d3c_gate_a_watchdog/v1", "pass": True, "draft": not a.live,
          "watchdog_armed": bool(a.live), "watchdog_sha256": WATCHDOG_SHA,
          "watchdog_argv": wd["argv"], "health_url": wd["health_url"],
          "health": health, "token_file_tasl2_present": TOKEN_TASL2.is_file() if a.live else False}
(C / ("gate-a-watchdog-live-08.json" if a.live else "gate-a-watchdog-08.json")).write_text(json.dumps(result, indent=1, sort_keys=True) + "\n")
print("PASS watchdog binding static" + (" + live GET /health armed + token file 0600" if a.live else " (draft: live not started before Gate B)"))
'''
for k, v in {
    "@R@": str(R), "@WATCHDOG_SHA@": WATCHDOG_SHA, "@TOKEN_TASL2@": RELEASE_TOKEN_TASL2,
}.items():
    wdchk = wdchk.replace(k, v)
(C / "watchdog_check_08.py").write_text(wdchk)
(C / "watchdog_check_08.py").chmod(0o755)

# rehearsal script (copy of the accepted launch-07 rehearsal; env passed explicitly by Gate A)
reh = (C07 / "rehearse_arms_07.py").read_text()
reh = reh.replace("launch-07", "launch-08").replace("launch-binding/launch07", "launch-binding/launch08")
(C / "rehearse_arms_08.py").write_text(reh)
(C / "rehearse_arms_08.py").chmod(0o755)

# rehearsal env
env_file = {
    "root": str(R), "paper": str(PAPER), "harness": str(HARNESS), "note": str(NOTE),
    "note_sha256": NOTE_SHA, "addendum": str(C / "ADDENDUM_D3C_20261215I.md"),
    "addendum_sha256": ADD_SHA, "launch": str(C / "launch-08.json"),
    "launch_sha256": LAUNCH_SHA, "runtime": str(C / "runtime-08.json"),
    "runtime_sha256": RT_SHA, "out_root": str(OUT_ROOT),
    "worker_cgroup": worker_cgroup, "driver_pane_pid": pane_pid,
    "driver_cgroup": driver_cgroup,
}
(C / "rehearsal-env.json").write_text(json.dumps(env_file, indent=1, sort_keys=True) + "\n")

gate = r"""#!/usr/bin/env bash
# Gate A for launch-08: static walk + driver dry walk (draft or live via D3C_GATE_A_LIVE=1)
# + live fork+join probe + full 4-arm stub rehearsal + tampered-data refusal + wrapper trap
# + watchdog binding (or live GET /health when D3C_GATE_A_LIVE=1). Runs inside the launch-08
# driver scope (tmux -L d3c-l08).
set -uo pipefail
R=@R@
C=$R/launch-binding/launch08
PY=/home/dowling/r1_trackp/venvs/trackp-gpu/bin/python3
OUT=$C/gate-a-08.txt
LIVE=${D3C_GATE_A_LIVE:-0}
: > "$OUT"
echo "[$(date -u +%FT%TZ)] Gate A launch-08: static walk (LIVE=$LIVE)" | tee -a "$OUT"
cd "$C" || exit 2
AR_HARNESS_ROOT="$R/launch-08/harness" PYTHONPATH="$R/launch-08/paper" PYTHONDONTWRITEBYTECODE=1 \
  "$PY" static_walk_08.py >> "$OUT" 2>&1
RC1=$?
echo "STATIC_RC=$RC1" | tee -a "$OUT"
echo "[$(date -u +%FT%TZ)] Gate A launch-08: driver dry walk (LIVE=$LIVE)" | tee -a "$OUT"
AR_HARNESS_ROOT="$R/launch-08/harness" PYTHONPATH="$R/launch-08/paper" PYTHONDONTWRITEBYTECODE=1 \
  D3C_GATE_A_LIVE="$LIVE" "$PY" gate_a_dry_08.py >> "$OUT" 2>&1
RC2=$?
echo "DRYWALK_RC=$RC2" | tee -a "$OUT"
echo "[$(date -u +%FT%TZ)] Gate A launch-08: live fork+join probe (same isolation.join_cgroup_preexec)" | tee -a "$OUT"
"$PY" "$C/probe_join_08.py" "$(cat $R/runtime/launch08-scope/worker_cgroup.txt)" "$R/launch-08/harness" >> "$OUT" 2>&1
RC3=$?
echo "PROBE_RC=$RC3" | tee -a "$OUT"
echo "[$(date -u +%FT%TZ)] Gate A launch-08: full 4-arm value-free stub rehearsal" | tee -a "$OUT"
test ! -e "$C/rehearsal" || { echo "STOP: rehearsal dir exists" >&2; exit 2; }
AR_HARNESS_ROOT="$R/launch-08/harness" PYTHONPATH="$R/launch-08/paper" PYTHONDONTWRITEBYTECODE=1 \
  "$PY" "$C/rehearse_arms_08.py" "$C/rehearsal" "$C/rehearsal-env.json" >> "$OUT" 2>&1
RC4=$?
echo "REHEARSAL_RC=$RC4" | tee -a "$OUT"
if [ -d "$C/rehearsal" ]; then
  (cd "$C/rehearsal" && find . -type f ! -name SHA256SUMS ! -path './tamper/*' -print0 | sort -z | xargs -0 sha256sum > SHA256SUMS)
  (cd "$C/rehearsal" && sha256sum -c SHA256SUMS --quiet) >> "$OUT" 2>&1
  RC5=$?
else
  RC5=2
fi
echo "SEAL_RC=$RC5" | tee -a "$OUT"
echo "[$(date -u +%FT%TZ)] Gate A launch-08: wrapper EXIT/signal trap check" | tee -a "$OUT"
"$PY" "$C/wrapper_trap_check_08.py" >> "$OUT" 2>&1
RC6=$?
echo "WRAPPER_TRAP_RC=$RC6" | tee -a "$OUT"
echo "[$(date -u +%FT%TZ)] Gate A launch-08: watchdog binding (LIVE=$LIVE)" | tee -a "$OUT"
if [ "$LIVE" = 1 ]; then
  "$PY" "$C/watchdog_check_08.py" --live >> "$OUT" 2>&1
else
  "$PY" "$C/watchdog_check_08.py" >> "$OUT" 2>&1
fi
RC7=$?
echo "WATCHDOG_RC=$RC7" | tee -a "$OUT"
echo "[$(date -u +%FT%TZ)] Gate A launch-08 done" | tee -a "$OUT"
echo $((RC1 + RC2 + RC3 + RC4 + RC5 + RC6 + RC7)) > "$C/gate-a-08.exit"
"""
gate = gate.replace("@R@", str(R))
(C / "run-gate-a-08.sh").write_text(gate)
(C / "run-gate-a-08.sh").chmod(0o755)

summary = {
    "schema": "d3c_launch08_prep/v1",
    "launch_commit": LAUNCH_COMMIT, "paper_tree": PAPER_TREE,
    "harness_commit": HARNESS_COMMIT, "harness_tree": HARNESS_TREE,
    "independent_review_commit": REVIEW,
    "launch_spec_sha256": LAUNCH_SHA, "runtime_sha256": RT_SHA,
    "addendum_sha256": ADD_SHA, "run_launch_sha256": sha(C / "run-launch-08.sh"),
    "prior_attempts_sha256": PRIOR_SHA,
    "final_fixture_sha256": FINAL_SHA, "launch_fixture_sha256": LFIX_SHA,
    "matched_suite_sha256": SUITE_SHA, "snapshot_policy_sha256": SNAP_SHA,
    "paper_file_pins_sha256": PAPER_PINS_SHA, "harness_file_pins_sha256": HARNESS_PINS_SHA,
    "driver_sha256": DRIVER_SHA, "runner_sha256": RUNNER_SHA,
    "sidecar_sha256": SIDECAR_NEW, "watchdog_sha256": WATCHDOG_SHA,
    "watchdog_binding": rt["proposer_release_watchdog"],
    "proposer_attestation_sha256": rt["proposer_attestation_sha256"],
    "proposer_identity_sha256": rt["proposer_identity_sha256"],
    "proposer_adapter_argv": rt["proposer_adapter"]["argv"],
    "worker_cgroup_parent": worker_cgroup, "driver_cgroup": driver_cgroup,
    "own_pids": rt["own_pids"], "attempt_root": str(OUT_ROOT),
    "attempt_root_absent": not OUT_ROOT.exists() and not OUT_ROOT.is_symlink(),
    "pin_supersessions": payload["pin_supersessions"],
    "driver_supersession_row": ROW_DRIVER,
    "draft": True,
}
dump(C / "BUILD_SUMMARY.json", summary)
print(json.dumps(summary, indent=1, sort_keys=True))
