#!/usr/bin/env python3
"""G6-2 rebind for the D.3c launch-06 binding on TASL-2.

Only proposer-derived fields and hashes change relative to the draft binding:
proposer_attestation_path/sha256, proposer_identity_path/sha256,
proposer_adapter.argv/path in runtime-06, notes.smoke_runtime_sha256 in
launch-06, the launch-spec hash in addendum G and the derived script hashes.
No lease, sidecar, worker, model call or protected read.
"""
import copy, hashlib, json, re, shutil, subprocess, sys
from pathlib import Path

R = Path("/home/dowling/r1_tracks/d3c_smoke_20261213a")
C = R / "launch-binding/launch06"
RT_DIR = R / "runtime"

OLD_RT_SHA = "7444eebb27db544c8bfcab645f9ccd67d6dee7542829e0a18dafc01d1412902e"
OLD_LAUNCH_SHA = "c061c881db0ae7064d15e81f75d7a7592bc12ac1a56820f4b10a7be2ed1893e2"
OLD_ADD_SHA = "5a388239108b9d6fa80786d708959467a689709ae75c7ed1d480cc2596eb9631"
OLD_RUN_SHA = "d7533870975857b36c0f7758ac97f282230085d59ae7df72caf8d361bca417ca"

FINAL_FIXTURE_SHA = "e5397adb076733b920317261115187ccc00e8fc09ef433293c2b5b2cf35c2d09"
LAUNCH_FIXTURE_SHA = "b5e55caedbfea2eb60a09ed1f7e9ec236b8e60b02b6345a24d90d3e285ceb31d"
MATCHED_SUITE_SHA = "361eb8c4aea79b49b2d9dbd0574619681724c3f8c593bfcb35fea02453e579dc"
PRIOR_SHA = "425a555e3372f8aa6a57f6c5368cbcbfd1ccedef790ff42d1433ec37f7a10d6c"
SNAP_SHA = "cf5a3d383edc08243e63a86901a9d65abf1632ec8b75f1bd9a8c55df785f19d9"
LAUNCHER_SHA = "feb9e25097e7434d0c682d267d89ac37992700d6cf85c60cb89009182696622c"
DRIVER_SHA = "c03b6dd9ce2473a9304b33432557c50d93eb1649d0db2c9c01a22d6ccca80687"
PAPER_PINS_SHA = "173b09cc0c04dec260c61125dd686a9d50997ca59d3045bba7d447bfe67d2180"
HARNESS_PINS_SHA = "9b389949e9c219824cc0ecd06b17045a84c7073be7a4d918c9162fdbb810194d"
NOTE_SHA = "519ff57ea324680a3dac75a616ebb6a9dddc000df178e8e8347bc03f5ffb0440"
REVIEW = "e932351670c458f96668fba4e78504307a8fd6e8"
LAUNCH_COMMIT = "d50ef40e1d9d2dd39d7559a68fbf8d7e24f3059e"
HARNESS_COMMIT = "51c4a1695ad04b2a0bf87f3bc017d9ffffc59b09"
PAPER_TREE = "1cdc577b64c7ecdadcd6057d56a55f4dd874581c"
HARNESS_TREE = "932aabe52a243091b8e284d0622c6fb8e632e849"
BASE_COMMIT = "8d7b1a3ebfb9b378a9dc4f162754dc1f9419c9e4"
SIDECAR_OLD = "ac192057befe2d2ebf10f6af03e02ab121bc35cdcb901f18b1fc248de0106857"
SIDECAR_MID = "d62fa66a0885fd25458c41353fc7c4ef1f55115dfce509a3868a415f52dd5851"
SIDECAR_NEW = "feb9e25097e7434d0c682d267d89ac37992700d6cf85c60cb89009182696622c"
HARNESS_BASE = "100dd560a3819853aebe2d366eca581e0bd3014a"
ROW_SIDE_OLD = "R1-D3C-PIN-SUPERSESSION-2"
ROW_NEW = "R1-D3C-ROUTE1-SUPERSESSION"

NEW_ATT = RT_DIR / "proposer_attestation.launch06.json"
NEW_ID = RT_DIR / "proposer_identity.launch06.json"
NEW_ADAPTER = RT_DIR / "adapter-argv.launch06.json"
NEW_ATT_SHA = "34ba30ab68ea2f8aeb270c2f30760eb4f5a892a7b2a6a9980d316943af05097d"
NEW_ID_SHA = "3ef1bbfd2319f12dcd829f08fdead5b964b428aa7545d604ca6997d35d25922d"
NEW_ADAPTER_SHA = "d8e5032bcf832b753ba5f8ee15ad7712b2e8baa9ed1375b55824e4a446c44db8"


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def dump(path, obj, indent=1):
    path.write_text(json.dumps(obj, indent=indent, sort_keys=True) + "\n")


# --- verify current draft and unchanged non-proposer bytes before any write ---
assert sha(C / "runtime-06.json") == OLD_RT_SHA
assert sha(C / "launch-06.json") == OLD_LAUNCH_SHA
assert sha(C / "ADDENDUM_D3C_20261214G.md") == OLD_ADD_SHA
assert sha(C / "run-launch-06.sh") == OLD_RUN_SHA
assert sha(C / "final-fixture-receipt.json") == FINAL_FIXTURE_SHA
assert sha(C / "launch-fixture-receipt.json") == LAUNCH_FIXTURE_SHA
assert sha(C / "matched-suite.json") == MATCHED_SUITE_SHA
assert sha(C / "prior-attempts-v6.json") == PRIOR_SHA
assert sha(C / "snapshot-policy.json") == SNAP_SHA
assert sha(C / "d3c_sidecar_launcher.py") == LAUNCHER_SHA
assert sha(NEW_ATT) == NEW_ATT_SHA, sha(NEW_ATT)
assert sha(NEW_ID) == NEW_ID_SHA, sha(NEW_ID)
assert sha(NEW_ADAPTER) == NEW_ADAPTER_SHA, sha(NEW_ADAPTER)
assert not (R / "attempts/d3c-smoke-20261213b/launch-06").exists()

att = json.loads(NEW_ATT.read_text())
assert att["schema"] == "d3c_proposer_attestation/v1"
assert att["observed_utc"] == "2026-12-14T17:32:03Z"
assert att["pid"] == 3522285
assert att["lease_path"] == "/home/dowling/r1_locks/gpu0.lock"
adapter = json.loads(NEW_ADAPTER.read_text())
assert adapter["llama_pid"] == att["pid"]
assert adapter["argv"] == [
    "python3", "/home/dowling/r1_tracks/d3c_proposer_20261214d/runtime/d3c_health_adapter.py",
    "--bind", "100.106.74.51", "--port", "8096", "--pid", "3522285",
    "--lease", "/home/dowling/r1_locks/gpu0.lock"]
assert adapter["routable_base_url"] == "http://100.106.74.50:8096/v1"

# rehearsal seal from draft is preserved; no non-proposer byte changed
subprocess.check_call(["sha256sum", "-c", "SHA256SUMS", "--quiet"], cwd=str(C / "rehearsal"))

# --- preserve draft files byte-for-byte before overwriting ---
backup = C / "draft-v1"
backup.mkdir(exist_ok=True)
for name in ("runtime-06.json", "launch-06.json", "ADDENDUM_D3C_20261214G.md",
             "run-launch-06.sh", "BUILD_SUMMARY.json", "gate-a-dry-06.json",
             "gate-a-06.txt", "gate-a-06.exit", "static_walk_06.py",
             "gate_a_dry_06.py", "probe_join_06.py", "run-gate-a-06.sh",
             "rehearsal-env.json"):
    src = C / name
    if src.exists():
        dst = backup / name
        if not dst.exists():
            shutil.copy2(src, dst)
        assert sha(dst) == sha(src)

# --- runtime-06: only proposer attestation/identity and adapter fields ---
old_rt = json.loads((C / "runtime-06.json").read_text())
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
assert changed_rt == ["proposer_adapter", "proposer_attestation_path",
                      "proposer_attestation_sha256", "proposer_identity_path"], changed_rt
assert new_rt["proposer_identity_sha256"] == old_rt["proposer_identity_sha256"] == NEW_ID_SHA
assert old_rt["proposer_adapter"]["upstream"] == "127.0.0.1:8095"
dump(C / "runtime-06.json", new_rt)
RT_SHA = sha(C / "runtime-06.json")
assert RT_SHA != OLD_RT_SHA

# --- launch-06: only notes.smoke_runtime_sha256 ---
old_lp = json.loads((C / "launch-06.json").read_text())
lp = copy.deepcopy(old_lp)
lp["notes"]["smoke_runtime_sha256"] = RT_SHA
assert {k: v for k, v in old_lp.items() if k != "notes"} == {k: v for k, v in lp.items() if k != "notes"}
old_notes = dict(old_lp["notes"]); new_notes = dict(lp["notes"])
old_notes.pop("smoke_runtime_sha256"); new_notes.pop("smoke_runtime_sha256")
assert old_notes == new_notes
dump(C / "launch-06.json", lp)
LAUNCH_SHA = sha(C / "launch-06.json")
assert LAUNCH_SHA != OLD_LAUNCH_SHA

# --- addendum G final draft ---
old_add = (C / "ADDENDUM_D3C_20261214G.md").read_text()
m = re.search(r"```json\n(.*?)\n```", old_add, re.S)
assert m is not None
payload = json.loads(m.group(1))
assert payload["launch_spec_sha256"] == OLD_LAUNCH_SHA
new_payload = copy.deepcopy(payload)
new_payload["launch_spec_sha256"] = LAUNCH_SHA
assert sorted(k for k in payload if payload[k] != new_payload[k]) == ["launch_spec_sha256"]
new_json = json.dumps(new_payload, indent=1, sort_keys=True)
text = re.sub(r"```json\n.*?\n```", lambda _m: "```json\n" + new_json + "\n```", old_add, count=1, flags=re.S)

status_line = (
    "**Status.** Final draft for Gate B (G6-2 rebind); not published. A fresh TASL-7 proposer was started for this rebind "
    f"(llama-server pid `3522285`, adapter pid `3522345`; attestation sha256 `{NEW_ATT_SHA}`, observed `2026-12-14T17:32:03Z`) "
    "and bound in `runtime-06.json` (`proposer_attestation_path`/`proposer_identity_path` and `proposer_adapter.argv`). "
    f"Relative to draft `{OLD_ADD_SHA}` only those proposer fields and the hashes derived from them changed "
    "(`runtime-06.json`, `launch-06.json`, this addendum, `run-launch-06.sh` and the Gate A scripts). No worker lease, "
    "sidecar, campaign or protected read was used in this preparation."
)
g62_para = (
    "**G6-2 rebind.** Only the proposer attestation/identity/adapter argv and the hashes derived from them changed relative "
    f"to draft `{OLD_ADD_SHA}`. The fresh attestation is `{NEW_ATT_SHA}` (observed `2026-12-14T17:32:03Z`; TASL-7 "
    "llama-server pid `3522285`, adapter pid `3522345`); `runtime-06.json` and `launch-06.json` are rebound, "
    "`run-launch-06.sh` is regenerated, and Gate A is rerun on these final bytes (static walk, driver dry walk with the live "
    "proposer, fork/join probe). No non-proposer byte changed, so the launch-fixture receipt and the sealed 4-arm stub "
    "rehearsal from the draft carry over and the rehearsal seal still verifies."
)
final_binding = (
    f"**Final binding.** The launch spec is `{LAUNCH_SHA}` (attempt 6, root `launch-06`); the runtime is `{RT_SHA}`. "
    f"The fresh TASL-7 proposer attestation is `{NEW_ATT_SHA}` (observed `2026-12-14T17:32:03Z`; llama-server pid "
    "`3522285`; adapter argv in `runtime-06.json`). The sidecar command names `launch-06.json`, `runtime-06.json`, the "
    "fresh `…-launch-06.json` intent, the clean `launch-06/paper` at `"
    f"{LAUNCH_COMMIT}`, the accepted launcher `{SIDECAR_NEW}` and a fresh ownership token. The fixed pins are "
    f"`paper_file_pins_sha256` `{PAPER_PINS_SHA}` and `harness_file_pins_sha256` `{HARNESS_PINS_SHA}`."
)
chain_lines = [
    "**Pin supersession chains (Gate B rule).** `pin_supersessions` records the chains starting at the signed note values:\n",
    f"`sidecar`: `{SIDECAR_OLD}` → `{SIDECAR_MID}` (row `{ROW_SIDE_OLD}`) → `{SIDECAR_NEW}` (row `{ROW_NEW}`);\n",
    f"`harness_commit`: `{HARNESS_BASE}` → `{HARNESS_COMMIT}` (row `{ROW_NEW}`).\n",
    f"The combined row is published as `{ROW_NEW}` (PLAN §10 14 Dec (f), main `0c2258667`); every link's `plan_row` is "
    "checked as `R1-…` and the final `to` must equal the launch spec value.\n",
]
lines = text.splitlines(keepends=True)
out = []
i = 0
seen = set()
while i < len(lines):
    ln = lines[i]
    if ln.startswith("# D.3c launch-binding addendum r8"):
        out.append(ln.replace("(draft for Gate B)", "(final draft for Gate B, G6-2 rebind)")); seen.add("title"); i += 1
    elif ln.startswith("**Status.**"):
        out.append(status_line + "\n"); seen.add("status"); i += 1
    elif ln.startswith("**Pin supersession chains (Gate B rule).**"):
        j = i
        while j < len(lines) and lines[j].strip():
            j += 1
        out.extend(chain_lines); seen.add("chain"); i = j
    elif ln.startswith("**Preparation receipts at the launch commit.**"):
        out.append(ln); out.append("\n"); out.append(g62_para + "\n"); seen.add("prep"); i += 1
    elif ln.startswith("**Final binding.**"):
        out.append(final_binding + "\n"); seen.add("binding"); i += 1
    else:
        out.append(ln); i += 1
assert seen == {"title", "status", "chain", "prep", "binding"}, seen
new_add = "".join(out)
assert "placeholder" not in new_add
# verify embedded JSON
m2 = re.search(r"```json\n(.*?)\n```", new_add, re.S)
assert json.loads(m2.group(1))["launch_spec_sha256"] == LAUNCH_SHA
(C / "ADDENDUM_D3C_20261214G.md").write_text(new_add)
ADD_SHA = sha(C / "ADDENDUM_D3C_20261214G.md")

# --- run-launch-06.sh with new hashes ---
old_run = (C / "run-launch-06.sh").read_text()
new_run = old_run.replace(f"LAUNCH_SHA={OLD_LAUNCH_SHA}", f"LAUNCH_SHA={LAUNCH_SHA}")
new_run = new_run.replace(f"RUNTIME_SHA={OLD_RT_SHA}", f"RUNTIME_SHA={RT_SHA}")
assert old_run != new_run and LAUNCH_SHA in new_run and RT_SHA in new_run
(C / "run-launch-06.sh").write_text(new_run)
(C / "run-launch-06.sh").chmod(0o755)
RUN_SHA = sha(C / "run-launch-06.sh")

# --- final Gate A scripts (static + dry walk incl. live proposer + fork/join probe) ---
old_static = (C / "static_walk_06.py").read_text()
new_static = old_static.replace(OLD_ADD_SHA, ADD_SHA).replace(OLD_LAUNCH_SHA, LAUNCH_SHA).replace(OLD_RT_SHA, RT_SHA)
assert all(h in new_static for h in (ADD_SHA, LAUNCH_SHA, RT_SHA))
(C / "static_walk_06_final.py").write_text(new_static)
(C / "static_walk_06_final.py").chmod(0o755)
STATIC_SHA = sha(C / "static_walk_06_final.py")

old_gate = (C / "gate_a_dry_06.py").read_text()
new_gate = old_gate.replace(OLD_ADD_SHA, ADD_SHA).replace(OLD_LAUNCH_SHA, LAUNCH_SHA).replace(OLD_RT_SHA, RT_SHA)
repls = [
    ("S._validate_harness_checkout(runtime, spec)\n",
     "S._validate_harness_checkout(runtime, spec)\nlive_proposer = S._validate_live_proposer(runtime, spec)\n"),
    ("# Static cgroup / own-PID dry checks (no live proposer / no live runtime GPU job by card).",
     "# Static cgroup / own-PID dry checks (live proposer checked above)."),
    ('          "live_proposer_checked": False,\n          "live_proposer_note": "Card: proposer only after Gate B; draft runtime-06 binds the last TASL-7 attestation for static checks. Fresh attestation + runtime/launch/addendum re-bind required before Gate A on published bytes.",\n',
     '          "live_proposer_checked": True,\n          "live_proposer": live_proposer,\n'),
    ('(C / "gate-a-dry-06.json").write_text', '(C / "gate-a-dry-final-06.json").write_text'),
    ('print("LIVE_PROPOSER_CHECKED False (proposer only after Gate B)")',
     'print("PASS _validate_live_proposer:", json.dumps(live_proposer, sort_keys=True))\nprint("LIVE_PROPOSER_CHECKED True")'),
]
for old_s, new_s in repls:
    assert old_s in new_gate, old_s[:80]
    new_gate = new_gate.replace(old_s, new_s, 1)
assert "live_proposer = S._validate_live_proposer(runtime, spec)" in new_gate
assert "LIVE_PROPOSER_CHECKED True" in new_gate
(C / "gate_a_dry_06_final.py").write_text(new_gate)
(C / "gate_a_dry_06_final.py").chmod(0o755)
GATE_SHA = sha(C / "gate_a_dry_06_final.py")

gate_sh = """#!/usr/bin/env bash
# Gate A final G6-2 for launch-06: static walk + driver dry walk incl. live proposer + live fork+join probe.
# Runs inside the launch-06 driver scope (tmux -L d3c-l06). The sealed 4-arm stub rehearsal from draft
# 5a388239 carries over because no non-proposer byte changed; it is not repeated here.
set -uo pipefail
R=/home/dowling/r1_tracks/d3c_smoke_20261213a
C=$R/launch-binding/launch06
PY=/home/dowling/r1_trackp/venvs/trackp-gpu/bin/python3
OUT=$C/gate-a-final-06.txt
: > "$OUT"
echo "[$(date -u +%FT%TZ)] Gate A final G6-2 launch-06: static walk" | tee -a "$OUT"
cd "$C" || exit 2
AR_HARNESS_ROOT="$R/launch-06/harness" PYTHONPATH="$R/launch-06/paper" PYTHONDONTWRITEBYTECODE=1 \\
  "$PY" static_walk_06_final.py >> "$OUT" 2>&1
RC1=$?
echo "STATIC_RC=$RC1" | tee -a "$OUT"
echo "[$(date -u +%FT%TZ)] Gate A final G6-2 launch-06: driver dry walk incl. live proposer" | tee -a "$OUT"
AR_HARNESS_ROOT="$R/launch-06/harness" PYTHONPATH="$R/launch-06/paper" PYTHONDONTWRITEBYTECODE=1 \\
  "$PY" gate_a_dry_06_final.py >> "$OUT" 2>&1
RC2=$?
echo "DRYWALK_RC=$RC2" | tee -a "$OUT"
echo "[$(date -u +%FT%TZ)] Gate A final G6-2 launch-06: live fork+join probe" | tee -a "$OUT"
"$PY" "$C/probe_join_06.py" "$(cat $R/runtime/launch06-scope/worker_cgroup.txt)" "$R/launch-06/harness" >> "$OUT" 2>&1
RC3=$?
echo "PROBE_RC=$RC3" | tee -a "$OUT"
echo "[$(date -u +%FT%TZ)] Gate A final G6-2 launch-06 done" | tee -a "$OUT"
echo $((RC1 + RC2 + RC3)) > "$C/gate-a-final-06.exit"
"""
(C / "run-gate-a-final-06.sh").write_text(gate_sh)
(C / "run-gate-a-final-06.sh").chmod(0o755)
GATE_SH_SHA = sha(C / "run-gate-a-final-06.sh")

summary = {
    "schema": "d3c_launch06_g62_rebind/v1",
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
    "proposer_observed_utc": att["observed_utc"],
    "proposer_llama_pid": att["pid"],
    "proposer_adapter_argv": new_adapter_argv,
    "proposer_adapter_path": new_adapter_path,
    "changed_runtime_keys": changed_rt,
    "changed_launch_keys": ["notes.smoke_runtime_sha256"],
    "changed_addendum_payload_keys": ["launch_spec_sha256"],
    "worker_cgroup_parent": new_rt["worker_cgroup_parent"],
    "driver_cgroup": new_rt["worker_scope"]["driver_scope"]["cgroup"],
    "own_pids": new_rt["own_pids"],
    "attempt_root": str(R / "attempts/d3c-smoke-20261213b/launch-06"),
    "attempt_root_absent": not (R / "attempts/d3c-smoke-20261213b/launch-06").exists(),
    "pin_supersessions": new_payload["pin_supersessions"],
    "unchanged_non_proposer_bytes": True,
    "rehearsal_seal_verified": True,
}
dump(C / "BUILD_SUMMARY.json", summary)
dump(C / "G62_REBIND.json", summary)
print(json.dumps(summary, indent=1, sort_keys=True))
