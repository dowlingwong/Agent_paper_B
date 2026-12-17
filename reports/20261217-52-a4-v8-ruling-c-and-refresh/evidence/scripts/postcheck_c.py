#!/home/dwong/anaconda3/bin/python3
"""After-the-fact verification of the two real cutoff attempts a1 and a2 (card -52 C)."""
from __future__ import annotations
import hashlib, json, os, subprocess, sys
from pathlib import Path

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()

def rj(p): return json.loads(Path(p).read_text())

def unit_info(unit):
    st = subprocess.run(["systemctl", "--user", "is-active", unit], capture_output=True, text=True).stdout.strip()
    failed = subprocess.run(["systemctl", "--user", "is-failed", unit], capture_output=True, text=True).stdout.strip()
    cg = subprocess.run(["systemctl", "--user", "show", "-p", "ControlGroup", "--value", unit], capture_output=True, text=True).stdout.strip()
    exists = None; procs = None
    if cg:
        d = Path("/sys/fs/cgroup") / cg.lstrip("/")
        exists = d.exists()
        if exists:
            try: procs = (d / "cgroup.procs").read_bytes().strip().decode()
            except Exception as exc: procs = f"ERR:{type(exc).__name__}"
    return {"is_active": st, "is_failed": failed, "control_group": cg,
            "cgroup_exists": exists, "cgroup_procs": procs}

def post(base_name, job):
    base = Path("/var/tmp") / base_name
    root = base / "root"
    out = {"base": str(base), "job": job, "checks": {}}
    def check(name, cond, detail=None):
        out["checks"][name] = {"ok": bool(cond), "detail": detail}
    recs = []
    for r in sorted((root / "lease-records").glob("allocation-scope-*.json")):
        d = rj(r)
        if d.get("mode") == "audit" and Path(str(d.get("script") or "")).name == "run_audit.sh":
            recs.append((r, d))
    first = next(((r, d) for r, d in recs if job in d.get("args", []) and "-repeat-after" not in " ".join(d.get("args", []))), None)
    check("cutoff_scope_record_found", first is not None,
          {"record": str(first[0]) if first else None,
           "unit": first[1].get("unit") if first else None,
           "seconds": first[1].get("seconds") if first else None,
           "started_utc": first[1].get("started_utc") if first else None})
    unit = first[1]["unit"] if first else ""
    ui = unit_info(unit) if unit else {}
    check("cutoff_systemd_state_after_collect",
          bool(unit) and ui.get("is_active") in ("inactive", "failed")
          and (ui.get("is_failed") in ("inactive", "failed"))
          and not ui.get("cgroup_exists") and not ui.get("cgroup_procs"),
          {"unit": unit, "state": ui})
    audit_dir = root / "audit" / job
    files = []
    for p in sorted(root.rglob("a4-audit-*")):
        st = p.stat()
        files.append({"path": str(p), "mode": oct(st.st_mode & 0o777), "size": st.st_size,
                      "sha256": sha(p) if p.is_file() else None,
                      "parent": str(p.parent),
                      "parent_mode": oct(p.parent.stat().st_mode & 0o777),
                      "inside_audit_folder": str(p).startswith(str(audit_dir) + os.sep)})
    check("result_file_placement_and_modes",
          all(f["inside_audit_folder"] for f in files)
          and all(f["mode"] == "0o600" and f["parent_mode"] == "0o700" for f in files),
          {"files": files, "count": len(files)})
    state_path = audit_dir / "out" / "audit_fits_state.json"
    state = rj(state_path) if state_path.is_file() else None
    state_mode = oct(state_path.stat().st_mode & 0o777) if state_path.is_file() else None
    check("state_file_keeps_started_fit_charge",
          state is not None and int(state.get("fits_started", 0)) >= 1
          and float(state.get("charged_cpu_seconds", 0)) > 0 and state_mode == "0o600",
          {"state": state, "mode": state_mode,
           "sha256": sha(state_path) if state_path.is_file() else None})
    top = sorted(str(p) for base_dir in (Path("/tmp"), Path("/var/tmp"))
                 for p in base_dir.glob("a4-audit-*"))
    check("no_a4_audit_files_top_tmp_or_var_tmp", not top, {"hits": top})
    if base_name.endswith("a2"):
        after = next(((r, d) for r, d in recs if any("repeat-after" in a for a in d.get("args", []))), None)
        doc = after[1] if after else {}
        charged = float((state or {}).get("charged_cpu_seconds", 0))
        exp = max(0.0, 28.5 - charged)
        check("repeat_after_cutoff_remainder",
              after is not None and abs(float(doc.get("used_audit_cpu_seconds", -1)) - charged) < 1e-6
              and abs(float(doc.get("seconds", -1)) - exp) < 0.5 and exp > 0,
              {"record": str(after[0]) if after else None, "seconds": doc.get("seconds"),
               "used_audit_cpu_seconds": doc.get("used_audit_cpu_seconds"),
               "expected_remainder": exp})
        pub = root / "publication-list.json"
        pd = rj(pub) if pub.is_file() else None
        entries = (pd or {}).get("entries") or []
        bad = [str(e.get("relative")) for e in entries
               if any(t in str(e.get("relative", "")).lower()
                      for t in ("run_receipts.jsonl", "private_errors.jsonl", "cache.jsonl", "scratch", ".pickle"))
               or str(e.get("relative", "")).startswith("audit/")]
        check("publication_list_no_private_or_scratch",
              pd is not None and len(entries) > 0 and not bad,
              {"path": str(pub), "mode": oct(pub.stat().st_mode & 0o777) if pub.is_file() else None,
               "sha256": sha(pub) if pub.is_file() else None,
               "entry_count": len(entries), "forbidden_hits": bad})
    (base / "postcheck.json").write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    return out

res = {"a1": post("pbc-20261217-52-c-cutoff-a1", "test-job-52-c-cutoff-audit"),
       "a2": post("pbc-20261217-52-c-cutoff-a2", "test-job-52-c-cutoff-audit")}
ok = all(c["ok"] for v in res.values() for c in v["checks"].values())
Path("/var/tmp/pbc-20261217-52-c-postcheck.json").write_text(
    json.dumps({"ok": ok, "results": res}, indent=1, sort_keys=True) + "\n")
print(json.dumps({"ok": ok, "failed": [k + ":" + ck for k, v in res.items()
                                       for ck, c in v["checks"].items() if not c["ok"]]}))
raise SystemExit(0 if ok else 1)
