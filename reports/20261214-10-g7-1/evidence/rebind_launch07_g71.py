#!/usr/bin/env python3
"""G7-1 rebind for the D.3c launch-07 binding on TASL-2.

Only proposer-derived fields and hashes change relative to the Gate-B-accepted
launch-07 draft: proposer_attestation_path/sha256, proposer_identity_path/sha256,
proposer_adapter.argv/path in runtime-07, notes.smoke_runtime_sha256 in
launch-07, the launch-spec hash in addendum H and the derived script hashes.
No worker lease, sidecar, campaign, model call or protected read.
"""
import copy, datetime as dt, hashlib, json, re, shutil, subprocess, sys
from pathlib import Path

R = Path("/home/dowling/r1_tracks/d3c_smoke_20261213a")
C = R / "launch-binding/launch07"
RT_DIR = R / "runtime"

OLD_RT_SHA = "f13442cc9c13a72143bc25b973ed493b2fa4c426e4cb75d26a6d5ec5c17aa93d"
OLD_LAUNCH_SHA = "8cd600a767009dd0f495447ce6ea006e8c1f4a22ff8f7d919ed2eef032258b16"
OLD_ADD_SHA = "bb7a4b6256d2173b32b4cbce1a8778a39a683037acf8813c2e394dc6b2414ec1"
OLD_RUN_SHA = "6bcd19cb680c0906ab600a56e38ff162dbf48f56cbd90bcfb2b6dce579aa9229"

FINAL_FIXTURE_SHA = "3fb8bc5a19d13093b53300704089eff97116f59faf332c9be1e5e58ee65f3ee9"
LAUNCH_FIXTURE_SHA = "b5e55caedbfea2eb60a09ed1f7e9ec236b8e60b02b6345a24d90d3e285ceb31d"
MATCHED_SUITE_SHA = "e27e7893580e53b4e5ca7803588ddf5eb1534c7acccd4ba2d824f3ec26b93d83"
PRIOR_SHA = "08fe2d6787aed2b0671d3909df9e2669f0f7c4726ef99aa695c11a84f005eddd"
SNAP_SHA = "cf5a3d383edc08243e63a86901a9d65abf1632ec8b75f1bd9a8c55df785f19d9"
LAUNCHER_SHA = "feb9e25097e7434d0c682d267d89ac37992700d6cf85c60cb89009182696622c"
DRIVER_SHA = "a222895740dd6f5c8a111a6e29c60c247e3665262ec4c2d9b0009add9cb44015"
PAPER_PINS_SHA = "d2939fe74bb794efdb676b86ed0bb5d8cf1cc1c0e6341249244e3e572ec99272"
HARNESS_PINS_SHA = "9b389949e9c219824cc0ecd06b17045a84c7073be7a4d918c9162fdbb810194d"
NOTE_SHA = "519ff57ea324680a3dac75a616ebb6a9dddc000df178e8e8347bc03f5ffb0440"
REVIEW = "d0428111995da08d6fafc04cdc984442e178591d"
LAUNCH_COMMIT = "c4a3a538d4accf47fe0251a0c954635ed9ed3747"
HARNESS_COMMIT = "51c4a1695ad04b2a0bf87f3bc017d9ffffc59b09"
PAPER_TREE = "3845db60fc0dcf433b713527497ee025a2c3b497"
HARNESS_TREE = "932aabe52a243091b8e284d0622c6fb8e632e849"
BASE_COMMIT = "8d7b1a3ebfb9b378a9dc4f162754dc1f9419c9e4"
SIDECAR_OLD = "ac192057befe2d2ebf10f6af03e02ab121bc35cdcb901f18b1fc248de0106857"
SIDECAR_MID = "d62fa66a0885fd25458c41353fc7c4ef1f55115dfce509a3868a415f52dd5851"
SIDECAR_NEW = "feb9e25097e7434d0c682d267d89ac37992700d6cf85c60cb89009182696622c"
HARNESS_BASE = "100dd560a3819853aebe2d366eca581e0bd3014a"
ROW_SIDE_OLD = "R1-D3C-PIN-SUPERSESSION-2"
ROW_NEW = "R1-D3C-ROUTE1-SUPERSESSION"

NEW_ATT = RT_DIR / "proposer_attestation.launch07.json"
NEW_ID = RT_DIR / "proposer_identity.launch07.json"
NEW_ADAPTER = RT_DIR / "adapter-argv.launch07.json"


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def dump(path, obj, indent=1):
    path.write_text(json.dumps(obj, indent=indent, sort_keys=True) + "\n")


# --- verify the Gate-B-accepted draft and unchanged non-proposer bytes before any write ---
assert sha(C / "runtime-07.json") == OLD_RT_SHA, sha(C / "runtime-07.json")
assert sha(C / "launch-07.json") == OLD_LAUNCH_SHA, sha(C / "launch-07.json")
assert sha(C / "ADDENDUM_D3C_20261214H.md") == OLD_ADD_SHA, sha(C / "ADDENDUM_D3C_20261214H.md")
assert sha(C / "run-launch-07.sh") == OLD_RUN_SHA, sha(C / "run-launch-07.sh")
assert sha(C / "final-fixture-receipt.json") == FINAL_FIXTURE_SHA
assert sha(C / "launch-fixture-receipt.json") == LAUNCH_FIXTURE_SHA
assert sha(C / "matched-suite.json") == MATCHED_SUITE_SHA
assert sha(C / "prior-attempts-v7.json") == PRIOR_SHA
assert sha(C / "snapshot-policy.json") == SNAP_SHA
assert sha(C / "d3c_sidecar_launcher.py") == LAUNCHER_SHA
for p in (NEW_ATT, NEW_ID, NEW_ADAPTER):
    assert p.is_file(), p
NEW_ATT_SHA = sha(NEW_ATT)
NEW_ID_SHA = sha(NEW_ID)
NEW_ADAPTER_SHA = sha(NEW_ADAPTER)
assert not (R / "attempts/d3c-smoke-20261213b/launch-07").exists()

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
assert adapter["argv"][1] == str(RT_DIR.parent.parent / "d3c_proposer_20261214e/runtime/d3c_health_adapter.py")
assert adapter["argv"] == [
    "python3", "/home/dowling/r1_tracks/d3c_proposer_20261214e/runtime/d3c_health_adapter.py",
    "--bind", "100.106.74.51", "--port", "8096", "--pid", str(att["pid"]),
    "--lease", "/home/dowling/r1_locks/gpu0.lock"]
assert adapter["routable_base_url"] == "http://100.106.74.50:8096/v1"
identity = json.loads(NEW_ID.read_text())
assert identity["base_url"] == "http://100.106.74.50:8096/v1"
assert identity["model"] == "gemma4_31b"

# rehearsal seal from the Gate-B-accepted draft is preserved; no non-proposer byte changed
subprocess.check_call(["sha256sum", "-c", "SHA256SUMS", "--quiet"], cwd=str(C / "rehearsal"))

# --- preserve draft files byte-for-byte before overwriting ---
backup = C / "draft-v1"
backup.mkdir(exist_ok=True)
for name in ("runtime-07.json", "launch-07.json", "ADDENDUM_D3C_20261214H.md",
             "run-launch-07.sh", "BUILD_SUMMARY.json", "gate-a-dry-07.json",
             "gate-a-07.txt", "gate-a-07.exit", "static_walk_07.py",
             "gate_a_dry_07.py", "run-gate-a-07.sh", "probe_join_07.py",
             "rehearsal-env.json"):
    src = C / name
    if src.exists():
        dst = backup / name
        if not dst.exists():
            shutil.copy2(src, dst)
        assert sha(dst) == sha(src)

# --- runtime-07: only proposer attestation/identity and adapter fields ---
old_rt = json.loads((C / "runtime-07.json").read_text())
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
changed_rt = sorted(k for k in set(old_rt) | set(new_rt) if old_rt.get(k) != new_rt.get(k))
allowed_rt = {"proposer_adapter", "proposer_attestation_path", "proposer_attestation_sha256",
              "proposer_identity_path", "proposer_identity_sha256"}
required_rt = {"proposer_adapter", "proposer_attestation_path",
               "proposer_attestation_sha256", "proposer_identity_path"}
assert set(changed_rt) <= allowed_rt and required_rt <= set(changed_rt), changed_rt
assert old_rt["proposer_adapter"]["upstream"] == "127.0.0.1:8095"
dump(C / "runtime-07.json", new_rt)
RT_SHA = sha(C / "runtime-07.json")
assert RT_SHA != OLD_RT_SHA

# --- launch-07: only notes.smoke_runtime_sha256 ---
old_lp = json.loads((C / "launch-07.json").read_text())
lp = copy.deepcopy(old_lp)
lp["notes"]["smoke_runtime_sha256"] = RT_SHA
assert {k: v for k, v in old_lp.items() if k != "notes"} == {k: v for k, v in lp.items() if k != "notes"}
old_notes = dict(old_lp["notes"]); new_notes = dict(lp["notes"])
old_notes.pop("smoke_runtime_sha256"); new_notes.pop("smoke_runtime_sha256")
assert old_notes == new_notes
dump(C / "launch-07.json", lp)
LAUNCH_SHA = sha(C / "launch-07.json")
assert LAUNCH_SHA != OLD_LAUNCH_SHA

# --- addendum H final draft ---
old_add = (C / "ADDENDUM_D3C_20261214H.md").read_text()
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
    "**Status.** Final draft for Gate B (G7-1 rebind); not published. A fresh TASL-7 proposer was started for this rebind "
    f"(llama-server pid `{att['pid']}`, adapter pid `{adapter_pid}`; attestation sha256 `{NEW_ATT_SHA}`, observed `{att['observed_utc']}`) "
    "and bound in `runtime-07.json` (`proposer_attestation_path`/`proposer_identity_path` and `proposer_adapter.argv`). "
    f"Relative to Gate-B-accepted draft `{OLD_ADD_SHA}` only those proposer fields and the hashes derived from them changed "
    "(`runtime-07.json`, `launch-07.json`, this addendum, `run-launch-07.sh` and the Gate A scripts). No worker lease, "
    "sidecar, campaign or protected read was used in this preparation."
)
g71_para = (
    "**G7-1 rebind.** Only the proposer attestation/identity/adapter argv and the hashes derived from them changed relative "
    f"to the Gate-B-accepted draft `{OLD_ADD_SHA}`. The fresh attestation is `{NEW_ATT_SHA}` (observed `{att['observed_utc']}`; "
    f"TASL-7 llama-server pid `{att['pid']}`, adapter pid `{adapter_pid}`); `runtime-07.json` and `launch-07.json` are rebound, "
    "`run-launch-07.sh` is regenerated, and Gate A is rerun on these final bytes (static walk, driver dry walk with the live "
    "proposer, fork/join probe); the sealed 4-arm stub rehearsal from the draft carries over and its seal is reverified. "
    "No non-proposer byte changed, so the launch-fixture receipt carries over unchanged."
)
final_binding = (
    f"**Final binding.** The launch spec is `{LAUNCH_SHA}` (attempt 7, root `launch-07`); the runtime is `{RT_SHA}`. "
    f"The fresh TASL-7 proposer attestation is `{NEW_ATT_SHA}` (observed `{att['observed_utc']}`; llama-server pid "
    f"`{att['pid']}`; adapter argv in `runtime-07.json`). The sidecar command names `launch-07.json`, `runtime-07.json`, the "
    "fresh `…-launch-07.json` intent, the clean `launch-07/paper` at `"
    f"{LAUNCH_COMMIT}`, the accepted launcher `{SIDECAR_NEW}` and a fresh ownership token. The fixed pins are "
    f"`paper_file_pins_sha256` `{PAPER_PINS_SHA}` and `harness_file_pins_sha256` `{HARNESS_PINS_SHA}`."
)
lines = text.splitlines(keepends=True)
out = []
i = 0
seen = set()
while i < len(lines):
    ln = lines[i]
    if ln.startswith("# D.3c launch-binding addendum r9"):
        out.append(ln.replace("(draft for Gate B)", "(final draft for Gate B, G7-1 rebind)")); seen.add("title"); i += 1
    elif ln.startswith("**Status.**"):
        out.append(status_line + "\n"); seen.add("status"); i += 1
    elif ln.startswith("**Preparation receipts at the launch commit.**"):
        out.append(ln); out.append("\n"); out.append(g71_para + "\n"); seen.add("prep"); i += 1
    elif ln.startswith("**Final binding.**"):
        out.append(final_binding + "\n"); seen.add("binding"); i += 1
    else:
        out.append(ln); i += 1
assert seen == {"title", "status", "prep", "binding"}, seen
new_add = "".join(out)
assert "placeholder" not in new_add
m2 = re.search(r"```json\n(.*?)\n```", new_add, re.S)
assert json.loads(m2.group(1))["launch_spec_sha256"] == LAUNCH_SHA
(C / "ADDENDUM_D3C_20261214H.md").write_text(new_add)
ADD_SHA = sha(C / "ADDENDUM_D3C_20261214H.md")

# --- run-launch-07.sh with new hashes ---
old_run = (C / "run-launch-07.sh").read_text()
new_run = old_run.replace(f"LAUNCH_SHA={OLD_LAUNCH_SHA}", f"LAUNCH_SHA={LAUNCH_SHA}")
new_run = new_run.replace(f"RUNTIME_SHA={OLD_RT_SHA}", f"RUNTIME_SHA={RT_SHA}")
assert old_run != new_run and LAUNCH_SHA in new_run and RT_SHA in new_run
(C / "run-launch-07.sh").write_text(new_run)
(C / "run-launch-07.sh").chmod(0o755)
RUN_SHA = sha(C / "run-launch-07.sh")

# --- final Gate A scripts (static + dry walk incl. live proposer + fork/join probe + seal reverify) ---
old_static = (C / "static_walk_07.py").read_text()
new_static = old_static.replace(OLD_ADD_SHA, ADD_SHA).replace(OLD_LAUNCH_SHA, LAUNCH_SHA).replace(OLD_RT_SHA, RT_SHA)
assert all(h in new_static for h in (ADD_SHA, LAUNCH_SHA, RT_SHA))
(C / "static_walk_07_final.py").write_text(new_static)
(C / "static_walk_07_final.py").chmod(0o755)
STATIC_SHA = sha(C / "static_walk_07_final.py")

old_gate = (C / "gate_a_dry_07.py").read_text()
new_gate = old_gate.replace(OLD_ADD_SHA, ADD_SHA).replace(OLD_LAUNCH_SHA, LAUNCH_SHA).replace(OLD_RT_SHA, RT_SHA)
repls = [
    ("S._validate_harness_checkout(runtime, spec)\n",
     "S._validate_harness_checkout(runtime, spec)\nlive_proposer = S._validate_live_proposer(runtime, spec)\n"),
    ("# Static cgroup / own-PID dry checks (no live proposer / no live runtime GPU job by card).",
     "# Static cgroup / own-PID dry checks (live proposer checked above)."),
    ('          "live_proposer_checked": False,\n          "live_proposer_note": "Card: proposer only after Gate B; draft runtime-07 binds the last TASL-7 attestation (launch-06) for static checks. Fresh attestation + runtime/launch/addendum re-bind required before Gate A on published bytes.",\n',
     '          "live_proposer_checked": True,\n          "live_proposer": live_proposer,\n'),
    ('(C / "gate-a-dry-07.json").write_text', '(C / "gate-a-dry-final-07.json").write_text'),
    ('print("LIVE_PROPOSER_CHECKED False (proposer only after Gate B)")',
     'print("PASS _validate_live_proposer:", json.dumps(live_proposer, sort_keys=True))\nprint("LIVE_PROPOSER_CHECKED True")'),
]
for old_s, new_s in repls:
    assert old_s in new_gate, old_s[:80]
    new_gate = new_gate.replace(old_s, new_s, 1)
assert "live_proposer = S._validate_live_proposer(runtime, spec)" in new_gate
assert "LIVE_PROPOSER_CHECKED True" in new_gate
(C / "gate_a_dry_07_final.py").write_text(new_gate)
(C / "gate_a_dry_07_final.py").chmod(0o755)
GATE_SHA = sha(C / "gate_a_dry_07_final.py")

gate_sh = """#!/usr/bin/env bash
# Gate A final G7-1 for launch-07: static walk + driver dry walk incl. live proposer + live fork+join probe
# + rehearsal seal reverify. Runs inside the launch-07 driver scope (tmux -L d3c-l07). The sealed 4-arm
# stub rehearsal from the Gate-B-accepted draft carries over because no non-proposer byte changed.
set -uo pipefail
R=/home/dowling/r1_tracks/d3c_smoke_20261213a
C=$R/launch-binding/launch07
PY=/home/dowling/r1_trackp/venvs/trackp-gpu/bin/python3
OUT=$C/gate-a-final-07.txt
: > "$OUT"
echo "[$(date -u +%FT%TZ)] Gate A final G7-1 launch-07: static walk" | tee -a "$OUT"
cd "$C" || exit 2
AR_HARNESS_ROOT="$R/launch-07/harness" PYTHONPATH="$R/launch-07/paper" PYTHONDONTWRITEBYTECODE=1 \\
  "$PY" static_walk_07_final.py >> "$OUT" 2>&1
RC1=$?
echo "STATIC_RC=$RC1" | tee -a "$OUT"
echo "[$(date -u +%FT%TZ)] Gate A final G7-1 launch-07: driver dry walk incl. live proposer" | tee -a "$OUT"
AR_HARNESS_ROOT="$R/launch-07/harness" PYTHONPATH="$R/launch-07/paper" PYTHONDONTWRITEBYTECODE=1 \\
  "$PY" gate_a_dry_07_final.py >> "$OUT" 2>&1
RC2=$?
echo "DRYWALK_RC=$RC2" | tee -a "$OUT"
echo "[$(date -u +%FT%TZ)] Gate A final G7-1 launch-07: live fork+join probe" | tee -a "$OUT"
"$PY" "$C/probe_join_07.py" "$(cat $R/runtime/launch07-scope/worker_cgroup.txt)" "$R/launch-07/harness" >> "$OUT" 2>&1
RC3=$?
echo "PROBE_RC=$RC3" | tee -a "$OUT"
echo "[$(date -u +%FT%TZ)] Gate A final G7-1 launch-07: rehearsal seal reverify" | tee -a "$OUT"
(cd "$C/rehearsal" && sha256sum -c SHA256SUMS --quiet) >> "$OUT" 2>&1
RC4=$?
echo "REHEARSAL_SEAL_RC=$RC4" | tee -a "$OUT"
echo "[$(date -u +%FT%TZ)] Gate A final G7-1 launch-07 done" | tee -a "$OUT"
echo $((RC1 + RC2 + RC3 + RC4)) > "$C/gate-a-final-07.exit"
"""
(C / "run-gate-a-final-07.sh").write_text(gate_sh)
(C / "run-gate-a-final-07.sh").chmod(0o755)
GATE_SH_SHA = sha(C / "run-gate-a-final-07.sh")

summary = {
    "schema": "d3c_launch07_g71_rebind/v1",
    "rebased_from_addendum_sha256": OLD_ADD_SHA,
    "launch_spec_sha256": LAUNCH_SHA,
    "runtime_sha256": RT_SHA,
    "addendum_sha256": ADD_SHA,
    "run_launch_sha256": RUN_SHA,
    "static_walk_final_sha256": STATIC_SHA,
    "gate_a_dry_final_sha256": GATE_SHA,
    "run_gate_a_final_sha256": GATE_SH_SHA,
    "prior_attempts_sha256": PRIOR_SHA,
    "final_fixture_receipt_sha256": FINAL_FIXTURE_SHA,
    "launch_fixture_receipt_sha256": LAUNCH_FIXTURE_SHA,
    "matched_suite_sha256": MATCHED_SUITE_SHA,
    "snapshot_policy_sha256": SNAP_SHA,
    "paper_file_pins_sha256": PAPER_PINS_SHA,
    "harness_file_pins_sha256": HARNESS_PINS_SHA,
    "driver_sha256": DRIVER_SHA,
    "sidecar_sha256": SIDECAR_NEW,
    "proposer_attestation_sha256": NEW_ATT_SHA,
    "proposer_identity_sha256": NEW_ID_SHA,
    "proposer_adapter_sha256": NEW_ADAPTER_SHA,
    "proposer_observed_utc": att["observed_utc"],
    "proposer_llama_pid": att["pid"],
    "proposer_adapter_pid": adapter_pid,
    "proposer_adapter_argv": new_adapter_argv,
    "proposer_adapter_path": new_adapter_path,
    "changed_runtime_keys": changed_rt,
    "changed_launch_keys": ["notes.smoke_runtime_sha256"],
    "changed_addendum_payload_keys": ["launch_spec_sha256"],
    "worker_cgroup_parent": new_rt["worker_cgroup_parent"],
    "driver_cgroup": new_rt["worker_scope"]["driver_scope"]["cgroup"],
    "own_pids": new_rt["own_pids"],
    "attempt_root": str(R / "attempts/d3c-smoke-20261213b/launch-07"),
    "attempt_root_absent": not (R / "attempts/d3c-smoke-20261213b/launch-07").exists(),
    "pin_supersessions": new_payload["pin_supersessions"],
    "unchanged_non_proposer_bytes": True,
    "rehearsal_seal_verified": True,
}
dump(C / "BUILD_SUMMARY.json", summary)
dump(C / "G71_REBIND.json", summary)
print(json.dumps(summary, indent=1, sort_keys=True))
