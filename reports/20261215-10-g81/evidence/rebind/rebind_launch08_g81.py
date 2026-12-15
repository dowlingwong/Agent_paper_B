#!/usr/bin/env python3
"""G8-1 rebind for the D.3c launch-08 binding on TASL-2.

Only proposer/watchdog-derived fields and the hashes derived from them change relative to the
Gate-B-accepted launch-08 draft: proposer_attestation_path/sha256, proposer_identity_path/sha256,
proposer_adapter.argv/path, proposer_release_watchdog pid/token-presence and routable .50 health
and release URLs (the bound watchdog argv still binds 100.106.74.51), notes.smoke_runtime_sha256
in launch-08, the launch-spec hash in addendum I and derived script hashes. No worker lease,
sidecar, campaign, model call or protected read.
"""
import copy, datetime as dt, hashlib, json, os, re, shutil, stat, subprocess, sys, urllib.request
from pathlib import Path

R = Path("/home/dowling/r1_tracks/d3c_smoke_20261213a")
C = R / "launch-binding/launch08"
RT_DIR = R / "runtime"

OLD_RT_SHA = "6952c2c52070e16746645a7e68615b33c87432f3cbeddab9ce014490dcf68cc1"
OLD_LAUNCH_SHA = "e0a74e78979f756b8ea5240a9c194946430b7986c3afaf4227e566cb2e5cceac"
OLD_ADD_SHA = "ee47d9d5218d43c6d72fc6cffb38f879c69145af85ff1cb456beafbea153a1f3"
OLD_RUN_SHA = "5d8a8a9e78ac56bd8f6d58918da93c852305ef80cba677d3d86c3f68afaa49d7"

FINAL_FIXTURE_SHA = "b99e3a30af4c7a783be8fd898e92a71e29d20fe6f8fa005408b8caee577f412c"
LAUNCH_FIXTURE_SHA = "b5e55caedbfea2eb60a09ed1f7e9ec236b8e60b02b6345a24d90d3e285ceb31d"
MATCHED_SUITE_SHA = "8d269e1462e6a20b817542eb7db49f924a8f3023b73a6b603a065c63a8bd0e3b"
PRIOR_SHA = "bfc53b0e2e88740caa5e662d80bbccce21b01bc966c710b27be6af2f554b87a9"
SNAP_SHA = "cf5a3d383edc08243e63a86901a9d65abf1632ec8b75f1bd9a8c55df785f19d9"
LAUNCHER_SHA = "feb9e25097e7434d0c682d267d89ac37992700d6cf85c60cb89009182696622c"
WATCHDOG_SHA = "747f7cc8cbf7b488233fefc71f95d654445cd09ba03580e616eb8d6fcea38209"
DRIVER_SHA = "5fdb57445fe7dd15359174c0fe89b590a1e432aa27b6c9be334a5ace14082df5"
PAPER_PINS_SHA = "d411440fcee4f836ffc5cc4b0c5b65b8cfea4f8a46fa71711cf30677970e145b"
HARNESS_PINS_SHA = "9b389949e9c219824cc0ecd06b17045a84c7073be7a4d918c9162fdbb810194d"
NOTE_SHA = "519ff57ea324680a3dac75a616ebb6a9dddc000df178e8e8347bc03f5ffb0440"
REVIEW = "39ce780d16c0fc7e36ecdb82440dc0d4500576e4"
LAUNCH_COMMIT = "4e023faf137e3ca1904e14f2b6714bc34e4a4b20"
HARNESS_COMMIT = "51c4a1695ad04b2a0bf87f3bc017d9ffffc59b09"
PAPER_TREE = "4661f1794054883892e3ae458dbd5d5f8e077c9a"
HARNESS_TREE = "932aabe52a243091b8e284d0622c6fb8e632e849"
BASE_COMMIT = "8d7b1a3ebfb9b378a9dc4f162754dc1f9419c9e4"
SIDECAR_OLD = "ac192057befe2d2ebf10f6af03e02ab121bc35cdcb901f18b1fc248de0106857"
SIDECAR_MID = "d62fa66a0885fd25458c41353fc7c4ef1f55115dfce509a3868a415f52dd5851"
SIDECAR_NEW = "feb9e25097e7434d0c682d267d89ac37992700d6cf85c60cb89009182696622c"
HARNESS_BASE = "100dd560a3819853aebe2d366eca581e0bd3014a"
ROW_SIDE_OLD = "R1-D3C-PIN-SUPERSESSION-2"
ROW_NEW = "R1-D3C-ROUTE1-SUPERSESSION"
ROW_DRIVER = "R1-D3C-FOREIGN-SHARE"
OLD_URL = "http://100.106.74.51:8097"
NEW_URL = "http://100.106.74.50:8097"
WATCHDOG_DIR = "/home/dowling/r1_tracks/d3c_proposer_20261215a/proposer"
TOKEN_TASL7 = WATCHDOG_DIR + "/release-token.txt"

NEW_ATT = RT_DIR / "proposer_attestation.launch08.json"
NEW_ID = RT_DIR / "proposer_identity.launch08.json"
NEW_ADAPTER = RT_DIR / "adapter-argv.launch08.json"
WATCHDOG_HEALTH = RT_DIR / "watchdog-health.launch08.json"
TOKEN_PRESENCE = RT_DIR / "release-token-presence.launch08.json"
TOKEN_TASL2 = RT_DIR / "d3c-proposer-release-token.launch08.txt"


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def dump(path, obj, indent=1):
    path.write_text(json.dumps(obj, indent=indent, sort_keys=True) + "\n")


# --- verify the Gate-B-accepted draft and unchanged non-proposer bytes before any write ---
assert sha(C / "runtime-08.json") == OLD_RT_SHA, sha(C / "runtime-08.json")
assert sha(C / "launch-08.json") == OLD_LAUNCH_SHA, sha(C / "launch-08.json")
assert sha(C / "ADDENDUM_D3C_20261215I.md") == OLD_ADD_SHA, sha(C / "ADDENDUM_D3C_20261215I.md")
assert sha(C / "run-launch-08.sh") == OLD_RUN_SHA, sha(C / "run-launch-08.sh")
assert sha(C / "final-fixture-receipt.json") == FINAL_FIXTURE_SHA
assert sha(C / "launch-fixture-receipt.json") == LAUNCH_FIXTURE_SHA
assert sha(C / "matched-suite.json") == MATCHED_SUITE_SHA
assert sha(C / "prior-attempts-v8.json") == PRIOR_SHA
assert sha(C / "snapshot-policy.json") == SNAP_SHA
assert sha(C / "d3c_sidecar_launcher.py") == LAUNCHER_SHA
assert sha(C / "d3c_proposer_release_watchdog.py") == WATCHDOG_SHA
assert sha(R / "launch-08/paper/r1/c3/d3c_smoke.py") == DRIVER_SHA
for p in (NEW_ATT, NEW_ID, NEW_ADAPTER, WATCHDOG_HEALTH, TOKEN_PRESENCE):
    assert p.is_file(), p
NEW_ATT_SHA = sha(NEW_ATT)
NEW_ID_SHA = sha(NEW_ID)
NEW_ADAPTER_SHA = sha(NEW_ADAPTER)
assert NEW_ATT_SHA == "4c36d3f55db6f9a43b23866fa8f96b126fff10350b8dfb32d268c46193be4719"
assert NEW_ID_SHA == "3ef1bbfd2319f12dcd829f08fdead5b964b428aa7545d604ca6997d35d25922d"
assert NEW_ADAPTER_SHA == "011056d93338688d6a52bbced4289178a7a510b7958e0349aab1302347d6fadb"
assert not (R / "attempts/d3c-smoke-20261213b/launch-08").exists()

att = json.loads(NEW_ATT.read_text())
assert att["schema"] == "d3c_proposer_attestation/v1"
assert att["host"] == "TASL-7"
assert att["lease_path"] == "/home/dowling/r1_locks/gpu0.lock"
assert att["lease_held"] is True
assert att["gpu_uuid"] == "GPU-ab72fb4a-f3de-6e37-f03b-4b92654babb1"
assert att["base_url"] == "http://100.106.74.50:8096/v1"
assert att["model_file_sha256"] == "2959c1b0a4f792493bb0092846ea06aec54547e47be979c282634d938d501b75"
assert att["server_build_sha256"] == "b70f488248ba6c77c1a0750ba666e08d827fc42cfdac918726b6704aaca47d8b"
observed = dt.datetime.strptime(att["observed_utc"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)
now = dt.datetime.now(dt.timezone.utc)
assert observed >= dt.datetime(2026, 12, 13, 11, 6, 17, tzinfo=dt.timezone.utc)
assert (now - observed).total_seconds() < 24 * 3600, (observed, now)
adapter = json.loads(NEW_ADAPTER.read_text())
assert adapter["llama_pid"] == att["pid"]
assert adapter["adapter_pid"] > 0
assert adapter["argv"] == [
    "python3", "/home/dowling/r1_tracks/d3c_proposer_20261215a/runtime/d3c_health_adapter.py",
    "--bind", "100.106.74.51", "--port", "8096", "--pid", str(att["pid"]),
    "--lease", "/home/dowling/r1_locks/gpu0.lock"]
assert adapter["routable_base_url"] == "http://100.106.74.50:8096/v1"
identity = json.loads(NEW_ID.read_text())
assert identity["base_url"] == "http://100.106.74.50:8096/v1"
assert identity["model"] == "gemma4_31b"
watchdog_health = json.loads(WATCHDOG_HEALTH.read_text())
assert watchdog_health.get("status") == "ok", watchdog_health
assert watchdog_health.get("proposer_dir") == WATCHDOG_DIR, watchdog_health
assert watchdog_health.get("lease_path") == "/home/dowling/r1_locks/gpu0.lock", watchdog_health
watchdog_pid = watchdog_health.get("pid")
assert isinstance(watchdog_pid, int) and watchdog_pid > 0, watchdog_health
# verify the live watchdog health matches the copied health record from TASL-2
with urllib.request.urlopen(NEW_URL + "/health", timeout=10) as response:
    live_wd_health = json.loads(response.read().decode("utf-8"))
assert live_wd_health == watchdog_health, (live_wd_health, watchdog_health)
token_presence = json.loads(TOKEN_PRESENCE.read_text())
assert token_presence["path"] == TOKEN_TASL7
assert token_presence["present"] is True
assert token_presence["mode"] == "0o600"
assert token_presence["bytes"] == 65
assert token_presence["token_value_written_here"] is False
assert TOKEN_TASL2.is_file()
assert stat.S_IMODE(TOKEN_TASL2.stat().st_mode) == 0o600
assert TOKEN_TASL2.read_text(encoding="utf-8").strip()

# rehearsal seal from the Gate-B-accepted draft is preserved; no non-proposer byte changed
subprocess.check_call(["sha256sum", "-c", "SHA256SUMS", "--quiet"], cwd=str(C / "rehearsal"))

# --- preserve draft files byte-for-byte before overwriting ---
backup = C / "draft-v1"
backup.mkdir(exist_ok=True)
preserve = (
    "runtime-08.json", "launch-08.json", "ADDENDUM_D3C_20261215I.md",
    "run-launch-08.sh", "BUILD_SUMMARY.json", "gate-a-dry-08.json",
    "gate-a-08.txt", "gate-a-08.exit", "static_walk_08.py",
    "gate_a_dry_08.py", "run-gate-a-08.sh", "watchdog_check_08.py",
    "wrapper_trap_check_08.py", "gate-a-watchdog-08.json",
    "gate-a-wrapper-trap-08.json",
)
for name in preserve:
    src = C / name
    if src.exists():
        dst = backup / name
        if not dst.exists():
            shutil.copy2(src, dst)
        assert sha(dst) == sha(src)

# --- runtime-08: only proposer attestation/identity/adapter and watchdog-derived fields ---
old_rt = json.loads((C / "runtime-08.json").read_text())
new_rt = copy.deepcopy(old_rt)
new_adapter_argv = adapter["argv"]
new_adapter_path = new_adapter_argv[1]
new_rt["proposer_adapter"]["argv"] = new_adapter_argv
new_rt["proposer_adapter"]["path"] = new_adapter_path
assert new_rt["proposer_adapter"]["sha256"] == old_rt["proposer_adapter"]["sha256"] == "02e745223e5cc35eb64a10c9d1e103740ceb32637a55a7d8a6a61be4cce51c8d"
new_rt["proposer_attestation_path"] = str(NEW_ATT)
new_rt["proposer_attestation_sha256"] = NEW_ATT_SHA
new_rt["proposer_identity_path"] = str(NEW_ID)
new_rt["proposer_identity_sha256"] = NEW_ID_SHA
old_wd = old_rt["proposer_release_watchdog"]
new_wd = new_rt["proposer_release_watchdog"]
assert all(new_wd[k] == v for k, v in old_wd.items())
new_wd["health_url"] = NEW_URL + "/health"
new_wd["release_url"] = NEW_URL + "/release"
new_wd["pid"] = watchdog_pid
new_wd["token_file_present"] = True
new_wd["token_file_mode"] = token_presence["mode"]
changed_rt = sorted(k for k in set(old_rt) | set(new_rt) if old_rt.get(k) != new_rt.get(k))
allowed_rt = {"proposer_adapter", "proposer_attestation_path", "proposer_attestation_sha256",
              "proposer_identity_path", "proposer_identity_sha256", "proposer_release_watchdog"}
required_rt = {"proposer_adapter", "proposer_attestation_path",
               "proposer_attestation_sha256", "proposer_identity_path", "proposer_release_watchdog"}
assert set(changed_rt) <= allowed_rt and required_rt <= set(changed_rt), changed_rt
assert old_rt["proposer_adapter"]["upstream"] == "127.0.0.1:8095"
dump(C / "runtime-08.json", new_rt)
RT_SHA = sha(C / "runtime-08.json")
assert RT_SHA != OLD_RT_SHA

# --- launch-08: only notes.smoke_runtime_sha256 ---
old_lp = json.loads((C / "launch-08.json").read_text())
lp = copy.deepcopy(old_lp)
lp["notes"]["smoke_runtime_sha256"] = RT_SHA
assert {k: v for k, v in old_lp.items() if k != "notes"} == {k: v for k, v in lp.items() if k != "notes"}
old_notes = dict(old_lp["notes"]); new_notes = dict(lp["notes"])
old_notes.pop("smoke_runtime_sha256"); new_notes.pop("smoke_runtime_sha256")
assert old_notes == new_notes
dump(C / "launch-08.json", lp)
LAUNCH_SHA = sha(C / "launch-08.json")
assert LAUNCH_SHA != OLD_LAUNCH_SHA

# --- addendum I final draft ---
old_add = (C / "ADDENDUM_D3C_20261215I.md").read_text()
m = re.search(r"```json\n(.*?)\n```", old_add, re.S)
assert m is not None
payload = json.loads(m.group(1))
assert payload["launch_spec_sha256"] == OLD_LAUNCH_SHA
new_payload = copy.deepcopy(payload)
new_payload["launch_spec_sha256"] = LAUNCH_SHA
assert sorted(k for k in payload if payload[k] != new_payload[k]) == ["launch_spec_sha256"]
new_json = json.dumps(new_payload, indent=1, sort_keys=True)
text = re.sub(r"```json\n.*?\n```", lambda _m: "```json\n" + new_json + "\n```", old_add, count=1, flags=re.S)

adapter_pid = adapter.get("adapter_pid", "unknown")
status_line = (
    "**Status.** Final draft for Gate B (G8-1 rebind); not published. A fresh TASL-7 proposer, health adapter and release watchdog "
    f"were started for this rebind (llama-server pid `{att['pid']}`, adapter pid `{adapter_pid}`, watchdog pid `{watchdog_pid}`; "
    f"attestation sha256 `{NEW_ATT_SHA}`, observed `{att['observed_utc']}`; both release-token files present mode `0600`, token value "
    "never in any bound file or report) and bound in `runtime-08.json`. Relative to Gate-B-accepted draft "
    f"`{OLD_ADD_SHA}` only proposer/watchdog-derived fields and the hashes derived from them changed "
    "(`runtime-08.json`, `launch-08.json`, this addendum, `run-launch-08.sh` and the Gate A scripts): the proposer "
    "attestation/identity/adapter argv, the watchdog pid/token-presence fields, and the client health/release URLs set to the "
    "routable `100.106.74.50:8097` (draft had the non-routable `.51:8097`; the bound watchdog argv still binds `100.106.74.51`). "
    "No worker lease, sidecar, campaign or protected read was used in this preparation."
)
g81_para = (
    "**G8-1 rebind.** Only proposer/watchdog-derived fields and the hashes derived from them changed relative to the "
    f"Gate-B-accepted draft `{OLD_ADD_SHA}`. The fresh attestation is `{NEW_ATT_SHA}` (observed `{att['observed_utc']}`; "
    f"TASL-7 llama-server pid `{att['pid']}`, adapter pid `{adapter_pid}`, watchdog pid `{watchdog_pid}`); the watchdog serves "
    f"`GET /health` at `{NEW_URL}/health` and token-protected `POST /release` at `{NEW_URL}/release` (bind "
    "`100.106.74.51:8097`, reachable from TASL-2 at `.50:8097` as the `.50:8096` proposer base URL is). Both release-token "
    "files (TASL-7 and TASL-2 host copy) exist mode `0600`; the token value is not in any bound file. `runtime-08.json` and "
    "`launch-08.json` are rebound, `run-launch-08.sh` is regenerated, and Gate A is rerun on these final bytes (static walk, "
    "driver dry walk with the live proposer, fork/join probe, wrapper trap, live watchdog ARMED + token present); the sealed "
    "4-arm stub rehearsal from the draft carries over and its seal is reverified. No non-proposer byte changed, so the "
    "launch-fixture receipt carries over unchanged."
)
final_binding = (
    f"**Final binding.** The launch spec is `{LAUNCH_SHA}` (attempt 8, root `launch-08`); the runtime is `{RT_SHA}`. "
    f"The fresh TASL-7 proposer attestation is `{NEW_ATT_SHA}` (observed `{att['observed_utc']}`; llama-server pid "
    f"`{att['pid']}`; adapter argv in `runtime-08.json`); the live watchdog pid is `{watchdog_pid}` (bound argv binds "
    "`100.106.74.51:8097`; client health/release URLs use routable `100.106.74.50:8097`). The sidecar command names "
    "`launch-08.json`, `runtime-08.json`, the fresh `…-launch-08.json` intent, the clean `launch-08/paper` at "
    f"`{LAUNCH_COMMIT}`, the accepted launcher `{SIDECAR_NEW}` and a fresh ownership token. The fixed pins are "
    f"`paper_file_pins_sha256` `{PAPER_PINS_SHA}` and `harness_file_pins_sha256` `{HARNESS_PINS_SHA}`."
)
lines = text.splitlines(keepends=True)
out = []
seen = set()
for ln in lines:
    if ln.startswith("# D.3c launch-binding addendum r10"):
        out.append(ln.replace("(draft for Gate B)", "(final draft for Gate B, G8-1 rebind)")); seen.add("title")
    elif ln.startswith("**Status.**"):
        out.append(status_line + "\n"); seen.add("status")
    elif ln.startswith("**Proposer auto-release watchdog (FS-2).**"):
        wd_line = ln.replace(OLD_URL, NEW_URL)
        wd_line = wd_line.rstrip("\n") + (
            " The draft's `100.106.74.51:8097` client URLs were not reachable from TASL-2 (`network unreachable`/timeout); "
            "the bound argv still binds `100.106.74.51`, and this G8-1 rebind uses the routable `100.106.74.50:8097` for "
            "the client health/release URLs, as for the adapter's `.51` bind / `.50` base URL.\n"
        )
        out.append(wd_line); seen.add("watchdog_para")
    elif ln.startswith("**Preparation receipts at the launch commit.**"):
        out.append(ln); out.append("\n"); out.append(g81_para + "\n"); seen.add("prep")
    elif ln.startswith("**Final binding.**"):
        out.append(final_binding + "\n"); seen.add("binding")
    else:
        out.append(ln)
assert seen == {"title", "status", "watchdog_para", "prep", "binding"}, seen
new_add = "".join(out)
assert OLD_URL not in new_add, "old non-routable URL remains in addendum"
assert "placeholder" not in new_add
m2 = re.search(r"```json\n(.*?)\n```", new_add, re.S)
assert json.loads(m2.group(1))["launch_spec_sha256"] == LAUNCH_SHA
(C / "ADDENDUM_D3C_20261215I.md").write_text(new_add)
ADD_SHA = sha(C / "ADDENDUM_D3C_20261215I.md")
assert ADD_SHA != OLD_ADD_SHA

# --- run-launch-08.sh with new hashes and routable release URL ---
old_run = (C / "run-launch-08.sh").read_text()
new_run = old_run.replace(f"LAUNCH_SHA={OLD_LAUNCH_SHA}", f"LAUNCH_SHA={LAUNCH_SHA}")
new_run = new_run.replace(f"RUNTIME_SHA={OLD_RT_SHA}", f"RUNTIME_SHA={RT_SHA}")
new_run = new_run.replace(f"RELEASE_URL={OLD_URL}/release", f"RELEASE_URL={NEW_URL}/release")
assert old_run != new_run and LAUNCH_SHA in new_run and RT_SHA in new_run
assert NEW_URL + "/release" in new_run
(C / "run-launch-08.sh").write_text(new_run)
(C / "run-launch-08.sh").chmod(0o755)
RUN_SHA = sha(C / "run-launch-08.sh")

# --- final Gate A scripts (static + dry walk incl. live proposer + probe + seal + wrapper + live watchdog) ---
old_static = (C / "static_walk_08.py").read_text()
new_static = old_static.replace(OLD_ADD_SHA, ADD_SHA).replace(OLD_LAUNCH_SHA, LAUNCH_SHA).replace(OLD_RT_SHA, RT_SHA)
new_static = new_static.replace(OLD_URL, NEW_URL)
anchor = 'assert wd["token_in_bound_files"] is False\n'
assert anchor in new_static
new_static = new_static.replace(anchor, anchor + 'assert isinstance(wd["pid"], int) and wd["pid"] > 0\nassert wd["token_file_present"] is True\nassert wd["token_file_mode"] == "0o600"\n', 1)
assert all(h in new_static for h in (ADD_SHA, LAUNCH_SHA, RT_SHA)) and NEW_URL in new_static
(C / "static_walk_08_final.py").write_text(new_static)
(C / "static_walk_08_final.py").chmod(0o755)
STATIC_SHA = sha(C / "static_walk_08_final.py")

old_gate = (C / "gate_a_dry_08.py").read_text()
new_gate = old_gate.replace(OLD_ADD_SHA, ADD_SHA).replace(OLD_LAUNCH_SHA, LAUNCH_SHA).replace(OLD_RT_SHA, RT_SHA)
new_gate = new_gate.replace('(C / "gate-a-dry-08.json").write_text', '(C / "gate-a-dry-final-08.json").write_text')
new_gate = new_gate.replace('print("LIVE_PROPOSER_CHECKED", LIVE)', 'if live_proposer is not None:\n    print("PASS _validate_live_proposer:", json.dumps(live_proposer, sort_keys=True))\nprint("LIVE_PROPOSER_CHECKED", LIVE)')
assert "gate-a-dry-final-08.json" in new_gate and "LIVE_PROPOSER_CHECKED" in new_gate
(C / "gate_a_dry_08_final.py").write_text(new_gate)
(C / "gate_a_dry_08_final.py").chmod(0o755)
GATE_SHA = sha(C / "gate_a_dry_08_final.py")

old_wdchk = (C / "watchdog_check_08.py").read_text()
new_wdchk = old_wdchk.replace(OLD_URL, NEW_URL)
new_wdchk = new_wdchk.replace('assert wd["token_in_bound_files"] is False\n',
                              'assert wd["token_in_bound_files"] is False\nassert isinstance(wd.get("pid"), int) and wd["pid"] > 0\nassert wd.get("token_file_present") is True\nassert wd.get("token_file_mode") == "0o600"\n', 1)
new_wdchk = new_wdchk.replace('    assert health.get("lease_path") == "/home/dowling/r1_locks/gpu0.lock", health\n',
                              '    assert health.get("lease_path") == "/home/dowling/r1_locks/gpu0.lock", health\n    assert health.get("pid") == wd["pid"], (health, wd)\n', 1)
assert NEW_URL in new_wdchk
(C / "watchdog_check_08_final.py").write_text(new_wdchk)
(C / "watchdog_check_08_final.py").chmod(0o755)
WDCHK_SHA = sha(C / "watchdog_check_08_final.py")

old_trap = (C / "wrapper_trap_check_08.py").read_text()
new_trap = old_trap.replace(OLD_URL, NEW_URL)
assert NEW_URL in new_trap
(C / "wrapper_trap_check_08_final.py").write_text(new_trap)
(C / "wrapper_trap_check_08_final.py").chmod(0o755)
TRAP_SHA = sha(C / "wrapper_trap_check_08_final.py")

gate_sh = """#!/usr/bin/env bash
# Gate A final G8-1 for launch-08: static walk + driver dry walk incl. live proposer + live fork+join probe
# + rehearsal seal reverify + wrapper trap check + live watchdog GET /health with TASL-2 token file 0600.
# Runs inside the launch-08 driver scope (tmux -L d3c-l08). The sealed 4-arm stub rehearsal from the
# Gate-B-accepted draft carries over because no non-proposer byte changed.
set -uo pipefail
R=/home/dowling/r1_tracks/d3c_smoke_20261213a
C=$R/launch-binding/launch08
PY=/home/dowling/r1_trackp/venvs/trackp-gpu/bin/python3
OUT=$C/gate-a-final-08.txt
: > "$OUT"
echo "[$(date -u +%FT%TZ)] Gate A final G8-1 launch-08: static walk" | tee -a "$OUT"
cd "$C" || exit 2
AR_HARNESS_ROOT="$R/launch-08/harness" PYTHONPATH="$R/launch-08/paper" PYTHONDONTWRITEBYTECODE=1 \\
  "$PY" static_walk_08_final.py >> "$OUT" 2>&1
RC1=$?
echo "STATIC_RC=$RC1" | tee -a "$OUT"
echo "[$(date -u +%FT%TZ)] Gate A final G8-1 launch-08: driver dry walk incl. live proposer" | tee -a "$OUT"
AR_HARNESS_ROOT="$R/launch-08/harness" PYTHONPATH="$R/launch-08/paper" PYTHONDONTWRITEBYTECODE=1 \\
  D3C_GATE_A_LIVE=1 "$PY" gate_a_dry_08_final.py >> "$OUT" 2>&1
RC2=$?
echo "DRYWALK_RC=$RC2" | tee -a "$OUT"
echo "[$(date -u +%FT%TZ)] Gate A final G8-1 launch-08: live fork+join probe" | tee -a "$OUT"
"$PY" "$C/probe_join_08.py" "$(cat $R/runtime/launch08-scope/worker_cgroup.txt)" "$R/launch-08/harness" >> "$OUT" 2>&1
RC3=$?
echo "PROBE_RC=$RC3" | tee -a "$OUT"
echo "[$(date -u +%FT%TZ)] Gate A final G8-1 launch-08: rehearsal seal reverify" | tee -a "$OUT"
(cd "$C/rehearsal" && sha256sum -c SHA256SUMS --quiet) >> "$OUT" 2>&1
RC4=$?
echo "REHEARSAL_SEAL_RC=$RC4" | tee -a "$OUT"
echo "[$(date -u +%FT%TZ)] Gate A final G8-1 launch-08: wrapper EXIT/signal trap check" | tee -a "$OUT"
"$PY" "$C/wrapper_trap_check_08_final.py" >> "$OUT" 2>&1
RC5=$?
echo "WRAPPER_TRAP_RC=$RC5" | tee -a "$OUT"
echo "[$(date -u +%FT%TZ)] Gate A final G8-1 launch-08: live watchdog GET /health + TASL-2 token file 0600" | tee -a "$OUT"
"$PY" "$C/watchdog_check_08_final.py" --live >> "$OUT" 2>&1
RC6=$?
echo "WATCHDOG_RC=$RC6" | tee -a "$OUT"
echo "[$(date -u +%FT%TZ)] Gate A final G8-1 launch-08 done" | tee -a "$OUT"
echo $((RC1 + RC2 + RC3 + RC4 + RC5 + RC6)) > "$C/gate-a-final-08.exit"
"""
(C / "run-gate-a-final-08.sh").write_text(gate_sh)
(C / "run-gate-a-final-08.sh").chmod(0o755)
GATE_SH_SHA = sha(C / "run-gate-a-final-08.sh")

# --- summary and rebind record ---
summary = {
    "schema": "d3c_launch08_prep/v1",
    "status": "final_draft_for_gate_b_g81_rebind",
    "draft": False,
    "launch_commit": LAUNCH_COMMIT, "paper_tree": PAPER_TREE,
    "harness_commit": HARNESS_COMMIT, "harness_tree": HARNESS_TREE,
    "independent_review_commit": REVIEW,
    "launch_spec_sha256": LAUNCH_SHA, "runtime_sha256": RT_SHA,
    "addendum_sha256": ADD_SHA, "run_launch_sha256": RUN_SHA,
    "prior_attempts_sha256": PRIOR_SHA,
    "final_fixture_sha256": FINAL_FIXTURE_SHA, "launch_fixture_sha256": LAUNCH_FIXTURE_SHA,
    "matched_suite_sha256": MATCHED_SUITE_SHA, "snapshot_policy_sha256": SNAP_SHA,
    "paper_file_pins_sha256": PAPER_PINS_SHA, "harness_file_pins_sha256": HARNESS_PINS_SHA,
    "driver_sha256": DRIVER_SHA, "sidecar_sha256": SIDECAR_NEW, "watchdog_sha256": WATCHDOG_SHA,
    "watchdog_binding": new_wd,
    "proposer_attestation_sha256": NEW_ATT_SHA,
    "proposer_identity_sha256": NEW_ID_SHA,
    "proposer_adapter_argv": new_adapter_argv,
    "proposer_adapter_pid": adapter.get("adapter_pid"),
    "proposer_server_pid": att["pid"],
    "proposer_observed_utc": att["observed_utc"],
    "release_token_presence": token_presence,
    "worker_cgroup_parent": new_rt["worker_cgroup_parent"],
    "driver_cgroup": new_rt["worker_scope"]["driver_scope"]["cgroup"],
    "own_pids": new_rt["own_pids"], "attempt_root": str(R / "attempts/d3c-smoke-20261213b/launch-08"),
    "attempt_root_absent": not (R / "attempts/d3c-smoke-20261213b/launch-08").exists(),
    "pin_supersessions": payload["pin_supersessions"],
    "driver_supersession_row": ROW_DRIVER,
    "gate_scripts": {"static_walk_08_final.py": STATIC_SHA, "gate_a_dry_08_final.py": GATE_SHA,
                     "watchdog_check_08_final.py": WDCHK_SHA,
                     "wrapper_trap_check_08_final.py": TRAP_SHA,
                     "run-gate-a-final-08.sh": GATE_SH_SHA},
    "draft_v1_dir": str(backup),
    "old_draft": {"runtime_sha256": OLD_RT_SHA, "launch_spec_sha256": OLD_LAUNCH_SHA,
                  "addendum_sha256": OLD_ADD_SHA, "run_launch_sha256": OLD_RUN_SHA,
                  "addendum_review": "Gate B ACCEPT 6145db61"},
    "rebind_reason_urls": "TASL-2 reaches TASL-7 at routable 100.106.74.50; draft watchdog client URLs at .51:8097 were unreachable; bound argv unchanged (--bind 100.106.74.51 --port 8097)",
}
dump(C / "BUILD_SUMMARY.json", summary)
rebind = {"schema": "d3c_launch08_g81_rebind/v1",
          "changed_runtime_top_keys": changed_rt,
          "old_watchdog": old_wd, "new_watchdog": new_wd,
          "watchdog_pid": watchdog_pid,
          "old_hashes": {"runtime-08.json": OLD_RT_SHA, "launch-08.json": OLD_LAUNCH_SHA,
                         "ADDENDUM_D3C_20261215I.md": OLD_ADD_SHA, "run-launch-08.sh": OLD_RUN_SHA},
          "new_hashes": {"runtime-08.json": RT_SHA, "launch-08.json": LAUNCH_SHA,
                         "ADDENDUM_D3C_20261215I.md": ADD_SHA, "run-launch-08.sh": RUN_SHA,
                         "static_walk_08_final.py": STATIC_SHA, "gate_a_dry_08_final.py": GATE_SHA,
                         "watchdog_check_08_final.py": WDCHK_SHA,
                         "wrapper_trap_check_08_final.py": TRAP_SHA,
                         "run-gate-a-final-08.sh": GATE_SH_SHA},
          "preserved_draft_v1": sorted(p.name for p in backup.iterdir()),
          "proposer_attestation_sha256": NEW_ATT_SHA,
          "proposer_identity_sha256": NEW_ID_SHA,
          "proposer_adapter_argv_sha256": NEW_ADAPTER_SHA,
          "rehearsal_seal_verified": True}
dump(C / "G81_REBIND.json", rebind)
print(json.dumps({"ok": True, "runtime_sha256": RT_SHA, "launch_spec_sha256": LAUNCH_SHA,
                  "addendum_sha256": ADD_SHA, "run_launch_sha256": RUN_SHA,
                  "watchdog_pid": watchdog_pid,
                  "gate_scripts": summary["gate_scripts"]}, indent=1, sort_keys=True))
