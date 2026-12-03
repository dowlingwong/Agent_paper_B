#!/usr/bin/env python3
"""Read-only pre-check for the four G.5 addendum run-final seals.

Run on TASL-2 from the addendum's own launch checkout:

    /home/dowling/r1_tracks/t1_tasl/envs/torch312/bin/python precheck.py \
        --checkout /home/dowling/r1_tracks/t1_tasl/paper_g5_add1_20261201 \
        --spec sweep2/t1_tasl/g5_tasl_addendum_mlgym_titanic_20261128.json \
        --node mlgym_titanic

It loads the bound addendum spec (note checked on origin/main), verifies the
sealed node receipt, refuses an existing ``_run``/``_run.partial``, and runs
the same pre-conditions ``seal_run`` runs before it stages anything.  It writes
nothing on the host.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from pathlib import Path


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--checkout", required=True)
    ap.add_argument("--spec", required=True)
    ap.add_argument("--node", required=True)
    args = ap.parse_args()

    checkout = Path(args.checkout).resolve()
    tool_dir = checkout / "sweep2" / "t1_tasl"
    os.chdir(tool_dir)
    sys.path.insert(0, str(tool_dir))

    import g5_tasl as T  # noqa: PLC0415
    import g5_seal as SE  # noqa: PLC0415

    spec_path = Path(args.spec)
    spec = T.load_spec(spec_path)
    run_id = spec["run_id"]
    node = args.node
    if [n["node"] for n in spec["nodes"]] != [node]:
        raise SystemExit(f"unexpected addendum node set: {[n['node'] for n in spec['nodes']]}")
    run_root = SE.run_root(spec)
    sealed_run = SE.sealed_run(spec)
    node_dir = sealed_run / node / "_node"

    out: dict = {
        "run_id": run_id,
        "node": node,
        "checkout": str(checkout),
        "spec": str(spec_path),
        "spec_file_sha256": sha256(spec_path),
        "bound_spec_sha256": spec["_addendum"]["spec_sha256"],
        "addendum_note": spec["_addendum"]["note"],
        "addendum_note_sha256": spec["_addendum"]["note_sha256"],
        "base_run_id": spec["_addendum"]["base_run_id"],
        "run_root": str(run_root),
        "sealed_run": str(sealed_run),
        "run_root_exists": run_root.is_dir(),
        "run_seal_exists": (sealed_run / "_run").exists(),
        "run_seal_partial_exists": (sealed_run / "_run.partial").exists(),
        "node_seal_exists": node_dir.is_dir(),
        "k_lock": None,
        "access_log": None,
        "server_spans": [],
        "remote_final": None,
        "checks": {},
        "precheck_ok": False,
    }

    if not run_root.is_dir():
        raise SystemExit(f"STOP: run root missing: {run_root}")
    if out["run_seal_exists"] or out["run_seal_partial_exists"]:
        raise SystemExit("STOP: a run seal or partial already exists; this pre-check never overwrites one")

    k_lock = run_root / "_k_lock.json"
    if k_lock.is_file():
        out["k_lock"] = {
            "path": str(k_lock),
            "sha256": sha256(k_lock),
            "content": json.loads(k_lock.read_text()),
        }
    access = run_root / "_access_log.jsonl"
    if access.is_file():
        out["access_log"] = {"path": str(access), "sha256": sha256(access), "bytes": access.stat().st_size}
    spans = sorted((run_root / "_server_spans").glob("*.json")) if (run_root / "_server_spans").is_dir() else []
    out["server_spans"] = [{"name": p.name, "sha256": sha256(p)} for p in spans]

    out["checks"]["seal_mode"] = SE.check_seal_mode(spec)
    out["checks"]["remote_final"] = SE.check_remote_final(spec)
    receipt = SE.verify_sealed(node_dir)
    out["node_receipt"] = {
        "path": str(node_dir / "SEAL_RECEIPT.json"),
        "sha256": sha256(node_dir / "SEAL_RECEIPT.json"),
        "run_id": receipt.get("run_id"),
        "kind": receipt.get("kind"),
        "sealed_utc": receipt.get("sealed_utc"),
        "sealed_path": receipt.get("sealed_path"),
        "files": len(receipt.get("files") or {}),
        "spec_sha256": receipt.get("spec_sha256"),
        "addendum_note_sha256": receipt.get("addendum_note_sha256"),
    }
    out["checks"]["node_binding"] = SE.addendum_binding(spec, receipt)
    out["precheck_ok"] = True
    print(json.dumps(out, indent=1, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
