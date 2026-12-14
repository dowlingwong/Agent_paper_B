#!/usr/bin/env python3
"""Gate A for D.3c launch-04: static, lease-free path/hash walk plus the sidecar's own pin check.

The launch-02 STOP happened because the driver validated runtime-02 but the nested sidecar argv
still named the launch-01 `runtime.json`.  This script does not trust the driver's key checks:
it walks launch-04, runtime-04, prior-attempts-v4, the addendum, every argv and the new launch-fixture receipt, resolves each
file path they name, hashes it against every hash the binding states for that path, and then calls
`d3c_sidecar_launcher.verify()` (the exact pin check the sidecar runs at start) without starting a
service, taking a lease, loading a model, admitting a campaign or reading a protected partition.
"""
import argparse
import hashlib
import importlib.util
import json
import os
import re
import sys
from pathlib import Path

R = Path("/home/dowling/r1_tracks/d3c_smoke_20261213a")
PAPER = R / "launch-04" / "paper"
HARNESS = R / "launch-04" / "harness"
RT = R / "runtime"
LB = R / "launch-binding"
MANIFEST_SHA = "8f507a54d4b79459236667b65a15db96ba12bbf49705177c508960143f21ffcd"
LAUNCH_ID = "d3c-smoke-20261213b"

failures: list[str] = []
warnings: list[str] = []
rows: list[dict] = []


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def fail(message: str) -> None:
    failures.append(message)
    print(f"FAIL {message}")


def warn(message: str) -> None:
    warnings.append(message)
    print(f"WARN {message}")


def check(label: str, condition: bool, detail: str = "") -> None:
    if condition:
        print(f"PASS {label}{(': ' + detail) if detail else ''}")
    else:
        fail(f"{label}{(': ' + detail) if detail else ''}")


def fenced_json(text: str) -> dict:
    blocks = re.findall(r"```json\s*\n(.*?)\n```", text, flags=re.S)
    if not blocks:
        raise SystemExit("no fenced json block in the addendum")
    return json.loads(blocks[-1])


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--launch", default=str(RT / "launch-04.json"))
    ap.add_argument("--runtime", default=str(RT / "runtime-04.json"))
    ap.add_argument("--prior", default=str(LB / "prior-attempts-v4.json"))
    ap.add_argument("--addendum", default=str(LB / "ADDENDUM_D3C_20261213E.md"))
    ap.add_argument("--note", default=str(LB / "from-main-D3C_SMOKE_AUTHORIZATION_20261213.md"))
    ap.add_argument("--report", default="")
    args = ap.parse_args()

    launch_p, runtime_p, prior_p = Path(args.launch), Path(args.runtime), Path(args.prior)
    addendum_p, note_p = Path(args.addendum), Path(args.note)
    launch = json.loads(launch_p.read_text())
    runtime = json.loads(runtime_p.read_text())
    prior = json.loads(prior_p.read_text())
    addendum = fenced_json(addendum_p.read_text())

    # ---------------------------------------------------------------- chain hashes
    print("\n== binding chain ==")
    l3, r3, p3 = sha(launch_p), sha(runtime_p), sha(prior_p)
    a3 = sha(addendum_p)
    check("addendum.launch_spec_sha256 == sha(launch-04)", addendum["launch_spec_sha256"] == l3,
          addendum["launch_spec_sha256"])
    check("launch-04.notes.smoke_runtime_sha256 == sha(runtime-04)",
          launch["notes"]["smoke_runtime_sha256"] == r3, launch["notes"]["smoke_runtime_sha256"])
    check("addendum.prior_attempts_sha256 == sha(prior-attempts-v4)",
          addendum["prior_attempts_sha256"] == p3, addendum["prior_attempts_sha256"])
    check("launch-04.attempt == 4 and prior current_attempt == 4",
          launch["attempt"] == 4 and prior["current_attempt"] == 4)
    check("prior attempts are exactly [1, 2, 3]",
          [row["attempt"] for row in prior["attempts"]] == [1, 2, 3],
          str([row["attempt"] for row in prior["attempts"]]))
    check("launch-04 root is launch-04 and differs from every prior root",
          launch["notes"]["launch_id_and_fresh_attempt_root"].endswith("/launch-04")
          and all(row["root"] != launch["notes"]["launch_id_and_fresh_attempt_root"].split(":", 1)[1]
                  for row in prior["attempts"]))
    check("addendum root == launch-04 root",
          addendum["launch_id_and_fresh_attempt_root"] == launch["notes"]["launch_id_and_fresh_attempt_root"])
    check("addendum.note_sha256 == sha(signed note)", addendum["note_sha256"] == sha(note_p),
          addendum["note_sha256"])

    # ---------------------------------------------------------------- expected map
    manifest = json.loads(Path(runtime["a5_manifest_path"]).read_text())
    expected: dict[str, tuple[str, str]] = {}

    def expect(path: str | Path, digest: str, label: str) -> None:
        expected[str(Path(path))] = (digest, label)

    expect(launch_p, addendum["launch_spec_sha256"], "launch-04")
    expect(runtime_p, launch["notes"]["smoke_runtime_sha256"], "runtime-04 (self-bound by launch-04)")
    expect(Path(PAPER) / "r1/c3/d3c_smoke.py", addendum["driver_sha256"], "driver")
    expect(addendum["final_fixture_receipt_path"], addendum["final_fixture_receipt_sha256"], "final fixture")
    expect(addendum["matched_suite_receipt_path"], addendum["matched_suite_receipt_sha256"], "matched suite")
    expect(addendum["prior_attempts_path"], addendum["prior_attempts_sha256"], "prior attempts")
    expect(addendum["launch_fixture_receipt_path"], addendum["launch_fixture_receipt_sha256"], "launch fixture")
    expect(addendum["snapshot_policy_path"], addendum["snapshot_policy_sha256"], "snapshot policy")
    expect(runtime["sidecar_runtime_path"], launch["pins"]["sidecar"], "sidecar launcher")
    expect(runtime["worker_runtime_path"], launch["pins"]["worker_runtime"], "worker runtime")
    expect(runtime["arms_record_path"], launch["pins"]["arms_frozen_record"], "arms frozen record")
    expect(runtime["constants_path"], launch["pins"]["a2_constants"], "A2 constants")
    expect(runtime["dataset_manifest_path"], launch["pins"]["dataset"], "dataset manifest")
    expect(Path(PAPER) / "r1/c3/d3c_outcome.py", launch["pins"]["analysis"], "C7 analysis")
    expect(runtime["timeout_basis_path"], runtime["timeout_basis_sha256"], "run-budget basis")
    expect(runtime["fixture_e1_record_path"], runtime["fixture_e1_record_sha256"], "fixed E1 fixture")
    expect(runtime["proposer_identity_path"], runtime["proposer_identity_sha256"], "proposer identity")
    expect(runtime["proposer_attestation_path"], runtime["proposer_attestation_sha256"], "proposer attestation")
    expect(runtime["a5_manifest_path"], MANIFEST_SHA, "A5 deployment manifest")
    expect(runtime["a5_host_config"], manifest["a5"]["host_config_sha256"], "A5 host config")
    expect(runtime["proposer_adapter"]["path"], runtime["proposer_adapter"]["sha256"], "proposer adapter")
    expect(runtime["proposer_server"]["binary"], runtime["proposer_server"]["binary_sha256"], "llama-server binary")
    expect(runtime["proposer_server"]["model"], runtime["proposer_server"]["model_sha256"], "proposer model")
    for name, digest in runtime["paper_file_pins"].items():
        expect(PAPER / name, digest, f"paper pin {name}")
    for name, digest in runtime["harness_file_pins"].items():
        expect(HARNESS / name, digest, f"harness pin {name}")
    for name, digest in manifest["code"].items():
        expect(PAPER / name, digest, f"A5 code {name}")
    for name, digest in manifest["a5"]["base_files"].items():
        expect(Path(runtime["a5_base"]) / name, digest, f"A5 base {name}")

    # ---------------------------------------------------------------- named paths
    named: dict[str, str] = {}

    def name(path: str, origin: str) -> None:
        named.setdefault(str(path), origin)

    for key in ("harness_root", "node_spec_path", "node_dir", "constants_path", "arms_record_path",
                "a3_artifacts", "a5_artifacts", "a5_base", "a5_host_config", "a5_manifest_path",
                "interpreter", "driver_interpreter", "timeout_basis_path", "worker_runtime_path",
                "dataset_manifest_path", "proposer_identity_path", "proposer_attestation_path",
                "sidecar_runtime_path", "fixture_e1_record_path", "worker_cgroup_parent"):
        if isinstance(runtime.get(key), str) and runtime[key].startswith("/"):
            name(runtime[key], f"runtime.{key}")
    for path in runtime.get("lease_paths", []):
        name(path, "runtime.lease_paths")
    if isinstance(runtime.get("placement"), dict):
        name(runtime["placement"]["lease_path"], "runtime.placement.lease_path")
    for i, arg in enumerate(runtime.get("sidecar_command", [])):
        if arg.startswith("/"):
            name(arg, f"runtime.sidecar_command[{i}]")
    for i, arg in enumerate(runtime.get("proposer_adapter", {}).get("argv", [])):
        if arg.startswith("/"):
            name(arg, f"runtime.proposer_adapter.argv[{i}]")
    for i, arg in enumerate(runtime.get("proposer_server", {}).get("argv", [])):
        if arg.startswith("/"):
            name(arg, f"runtime.proposer_server.argv[{i}]")
    for i, arg in enumerate(runtime.get("worker_scope", {}).get("create_argv", [])):
        if arg.startswith("/"):
            name(arg, f"runtime.worker_scope.create_argv[{i}]")
    for label, doc in (("launch", launch), ("runtime", runtime)):
        def walk(value, path):
            if isinstance(value, dict):
                for k, v in value.items():
                    walk(v, f"{path}.{k}")
            elif isinstance(value, list):
                for i, v in enumerate(value):
                    walk(v, f"{path}[{i}]")
            elif isinstance(value, str) and value.startswith("/") and " " not in value:
                name(value, path)
        walk(doc, label)
    for row in prior["attempts"]:
        name(row["root"], f"prior attempt {row['attempt']} root")

    # ---------------------------------------------------------------- resolve + hash
    print("\n== file paths ==")
    absent = {str(RT / "intents" / f"{LAUNCH_ID}-launch-04.json"),
              str(R / "attempts" / LAUNCH_ID / "launch-04")}
    executables = {runtime["interpreter"], runtime.get("driver_interpreter", "")}
    locks = set(runtime.get("lease_paths", []))
    for raw, origin in sorted(named.items()):
        if raw in absent:
            check(f"absent as required ({origin})", not Path(raw).exists() and not Path(raw).is_symlink(), raw)
            rows.append({"path": raw, "origin": origin, "kind": "absent", "resolved": "", "sha256": ""})
            continue
        target = Path(raw)
        if not target.is_absolute():
            fail(f"{origin}: not absolute: {raw}")
            continue
        if not target.exists():
            fail(f"{origin}: missing path {raw}")
            rows.append({"path": raw, "origin": origin, "kind": "missing", "resolved": "", "sha256": ""})
            continue
        resolved = str(target.resolve())
        if resolved != raw:
            print(f"INFO {origin}: path resolves through a link: {raw} -> {resolved}")
        if target.is_dir():
            rows.append({"path": raw, "origin": origin, "kind": "dir", "resolved": resolved, "sha256": ""})
            continue
        digest = sha(target)
        if raw in expected:
            want, why = expected[raw]
            check(f"hash {why}", digest == want, f"{raw} {digest} expected {want}")
            label = f"file[{why}]"
        elif raw in executables:
            check(f"executable {origin}", os.access(target, os.X_OK), raw)
            label = "executable"
        elif raw in locks:
            label = "lock"
        elif origin == "runtime.node_spec_path":
            label = "file[canonical mapping digest checked below]"
        else:
            warn(f"{origin}: named file has no bound hash: {raw}")
            label = "file[unpinned]"
        rows.append({"path": raw, "origin": origin, "kind": label, "resolved": resolved, "sha256": digest})

    # every expected path must have been named or be a pinned relative file
    print("\n== expected paths ==")
    for path, (want, why) in sorted(expected.items()):
        p = Path(path)
        if not p.exists():
            fail(f"expected {why} missing: {path}")
        elif sha(p) != want:
            fail(f"expected {why} hash mismatch: {path}")
    print(f"checked {len(expected)} expected paths")

    # A5 base must contain exactly the manifest's pinned files (launch-02 prep restored this).
    base = Path(runtime["a5_base"])
    actual = sorted(p.name for p in base.iterdir())
    check("A5 base contains exactly the 13 manifest files",
          actual == sorted(manifest["a5"]["base_files"]), f"{len(actual)} files")

    # start_code and node_spec are canonical tree/mapping digests, not raw file-byte hashes.
    sys.path.insert(0, str(PAPER))
    sys.path.insert(0, str(HARNESS / "src"))
    os.environ["AR_HARNESS_ROOT"] = str(HARNESS)
    from autoresearch.trackg.node_template import TrackGNodeSpec  # noqa: E402
    from r1.c3 import d3c_smoke as _smoke  # noqa: E402
    node_spec = TrackGNodeSpec.from_mapping(json.loads(Path(runtime["node_spec_path"]).read_text()))
    check("node spec raw_sha256 == launch-04.node_spec_sha256",
          node_spec.raw_sha256 == launch["node_spec_sha256"]["mlgym_fmnist"], node_spec.raw_sha256)
    start_code, _ = _smoke._node_code_manifest(runtime["node_dir"])
    check("node tree start_code == launch-04.pins.start_code", start_code == launch["pins"]["start_code"],
          start_code)

    # ---------------------------------------------------------------- sidecar argv
    print("\n== sidecar argv ==")
    cmd = runtime["sidecar_command"]
    def arg_after(flag: str) -> str:
        return cmd[cmd.index(flag) + 1]
    check("--launch == launch-04", arg_after("--launch") == str(launch_p), arg_after("--launch"))
    check("--runtime == runtime-04", arg_after("--runtime") == str(runtime_p), arg_after("--runtime"))
    check("--record == fresh launch-04 intent",
          arg_after("--record") == str(RT / "intents" / f"{LAUNCH_ID}-launch-04.json"),
          arg_after("--record"))
    check("--paper == live paper checkout", arg_after("--paper") == str(PAPER), arg_after("--paper"))
    check("sidecar launcher == runtime.sidecar_runtime_path",
          cmd[3] == runtime["sidecar_runtime_path"], cmd[3])
    check("sidecar argv has no earlier launch/runtime target",
          not any(arg.endswith("/runtime.json") or any(f"launch-0{n}" in arg for n in (1, 2, 3))
                  for arg in cmd),
          " ".join(cmd))
    check("sidecar owner is a fresh 64-hex token",
          bool(re.fullmatch(r"[0-9a-f]{64}", arg_after("--owner"))) and arg_after("--owner") !=
          "7a15dce3a3c69c15a68f294ee329eac11b0a007f860eea4eba83b3fa8b7d2d6f", arg_after("--owner"))
    check("worker interpreter == worker_runtime.worker_python",
          runtime["interpreter"] == json.loads(Path(runtime["worker_runtime_path"]).read_text())["worker_python"],
          runtime["interpreter"])

    # ---------------------------------------------------------------- sidecar's own pin check
    print("\n== sidecar launcher no-model pin check ==")
    spec = importlib.util.spec_from_file_location("d3c_sidecar_launcher", runtime["sidecar_runtime_path"])
    launcher = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(launcher)

    class Args:
        pass

    a = Args()
    a.launch = launch_p
    a.runtime = runtime_p
    a.paper = PAPER
    a.record = Path(arg_after("--record"))
    a.owner = arg_after("--owner")
    a.port = int(arg_after("--port"))
    try:
        spec_obj, runtime_obj = launcher.verify(a, cmd)
        check("sidecar.verify() returned the launch spec and runtime",
              spec_obj["launch_id"] == launch["launch_id"] and runtime_obj["schema"] == runtime["schema"])
        print(f"PASS sidecar.verify(): sidecar pin={spec_obj['pins']['sidecar']} "
              f"runtime={sha(runtime_p)}")
    except Exception as exc:  # noqa: BLE001
        fail(f"sidecar.verify() raised {type(exc).__name__}: {exc}")

    # ---------------------------------------------------------------- prior rows + launch fixture
    print("\n== prior rows and launch fixture ==")
    prior_keys = {"attempt", "launch_id", "root", "paper_commit", "seal_sha256", "worker_host",
                  "worker_gpu_uuid", "gpu_model"}
    for row in prior["attempts"]:
        check(f"prior attempt {row['attempt']} row keys",
              set(row) == prior_keys, str(sorted(set(row) ^ prior_keys)))
        check(f"prior attempt {row['attempt']} paper_commit format",
              bool(re.fullmatch(r"[0-9a-f]{40}", row.get("paper_commit", ""))), str(row.get("paper_commit")))
        if re.fullmatch(r"[0-9a-f]{40}", row.get("paper_commit", "")):
            rc = os.system(f"git -C {PAPER} merge-base --is-ancestor {row['paper_commit']} {launch['paper_commit']} >/dev/null 2>&1")
            check(f"prior attempt {row['attempt']} commit is an ancestor of launch-04",
                  rc == 0, row["paper_commit"])
    fixture = json.loads(Path(addendum["launch_fixture_receipt_path"]).read_text())
    check("launch fixture schema/pass",
          fixture.get("schema") == "d3c_launch_fixture/v1" and fixture.get("pass") is True)
    check("launch fixture model_digest == launch a5_model",
          fixture.get("model_digest") == launch["pins"]["a5_model"], str(fixture.get("model_digest")))
    check("launch fixture record_sha256 == runtime fixed E1 record",
          fixture.get("record_sha256") == runtime["fixture_e1_record_sha256"], str(fixture.get("record_sha256")))
    check("launch fixture call_index is the fixed E1 step",
          fixture.get("call_index") == 21, str(fixture.get("call_index")))

    # ---------------------------------------------------------------- attempt roots
    print("\n== attempt roots ==")
    out_root = Path(launch["notes"]["launch_id_and_fresh_attempt_root"].split(":", 1)[1])
    check("current launch-04 root absent", not out_root.exists() and not out_root.is_symlink(), str(out_root))
    for row in prior["attempts"]:
        root = Path(row["root"])
        check(f"prior attempt {row['attempt']} seal hash",
              sha(root / "SHA256SUMS") == row["seal_sha256"], str(root / "SHA256SUMS"))
        terminal = "STOP.json" if (root / "STOP.json").exists() else "smoke-summary.json"
        check(f"prior attempt {row['attempt']} terminal record present", (root / terminal).exists(), terminal)

    summary = {"launch_04": l3, "runtime_04": r3, "prior_attempts_v4": p3, "addendum_e": a3,
               "paths_checked": len(rows), "expected_paths": len(expected),
               "warnings": warnings, "failures": failures}
    print("\n== summary ==")
    print(json.dumps(summary, indent=1, sort_keys=True))
    if args.report:
        Path(args.report).write_text(json.dumps({"summary": summary, "rows": rows}, indent=1, sort_keys=True) + "\n")
    print(f"\nFAILURES {len(failures)}")
    for message in failures:
        print(" -", message)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
